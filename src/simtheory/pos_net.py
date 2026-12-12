"""Proof of Simulation with independent workers: authenticated halos, adversarial openings,
colluding duplicates and a beacon state machine.

pos.py validates the audit arithmetic, but its workers are handed the honest next state, its
duplicates are always honest and its Merkle openings come from the harness (ChatGPT review of
2026-12-12, P1 findings 6-10). This module closes those gaps for box mode:

* **Independent workers.** A worker gets only its region's coordinates, the committed parent
  root and an untrusted ``Store``. It fetches its halo (region plus the six source neighbours of
  every cell) as Merkle openings, verifies each one against the parent root, and computes the
  next values itself. In persistent mode it keeps its own region between ticks and fetches only
  the ring of source cells around it (66 openings instead of 322 for a 16 x 16 tile). It never sees the global state or anyone else's output. ``run_workers``
  can execute them in separate OS processes to make that literal.
* **Authenticated halos.** A store that serves a wrong parent value (or a bad proof) is detected
  by the worker before any compute, and the worker reports the failing cell as evidence. A store
  that withholds a cell is reported the same way (resolving that is a data-availability problem,
  not modelled here).
* **Adversarial openings.** After the challenge, each worker itself supplies (value, proof) for
  every audited leaf. The verifier checks the proof against the root the worker committed and
  recomputes the value from openings it fetches and verifies itself. Missing, malformed or
  non-verifying openings count as caught.
* **Colluding duplicates.** A duplicate worker may be part of a cartel (probability h): it then
  commits the cheater's root instead of its own. The catch rate becomes
  1 - (1 - P_spot)(1 - d (1 - h)).
* **Beacon state machine.** The beacon round is fixed when the tick opens, before any commit;
  commits close at a deadline; the beacon must be revealed after that; openings close at a second
  deadline. A worker that withholds openings after seeing the challenge (selective abort) is
  treated exactly like a caught cheater, so aborting buys nothing over cheating openly.

The parent commitment used here is the ``pos.Tree`` root over all cells of the parent layer
(same encoding as ``lightcone.layer_root``). Making that root part of the block header is a
spec change for SPEC_CoreLedger v0.3 (team decision recorded in runs/2026-12-12_pos_net.md).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from simtheory import ledger as L
from simtheory import pos as P
from simtheory.contracts import lattice_gas as lg

Cell = P.Cell


# -- untrusted state provider ----------------------------------------------------------------------

class Store:
    """Serves openings of the parent layer. Untrusted: subclasses may lie."""

    def __init__(self, parent: L.World):
        self.width, self.height = parent.width, parent.height
        self.tree = P.Tree({(q, r): parent.get(q, r)
                            for r in range(parent.height) for q in range(parent.width)})
        self.root, self.n = self.tree.root, len(self.tree.keys)

    def open(self, c: Cell) -> tuple[int, list[bytes | None]]:
        i = self.tree.index[c]
        return self.tree.values[i], self.tree.proof(i)


class LyingStore(Store):
    """Serves a wrong value for one cell (keeping the honest proof)."""

    def __init__(self, parent: L.World, bad: Cell):
        super().__init__(parent)
        self.bad = bad

    def open(self, c: Cell):
        v, proof = super().open(c)
        return (v ^ 1, proof) if c == self.bad else (v, proof)


class WithholdingStore(Store):
    """Refuses to serve one cell (data withholding)."""

    def __init__(self, parent: L.World, bad: Cell):
        super().__init__(parent)
        self.bad = bad

    def open(self, c: Cell):
        return None if c == self.bad else super().open(c)


class HaloError(Exception):
    """A served parent opening failed verification; ``cell`` is the evidence."""

    def __init__(self, cell: Cell):
        super().__init__(f"parent opening for {cell} does not verify")
        self.cell = cell


def _source(c: Cell, i: int, width: int, height: int) -> Cell:
    dq, dr = lg.OFFSETS[i]
    return (c[0] - dq) % width, (c[1] - dr) % height


def halo(cells: list[Cell], width: int, height: int) -> list[Cell]:
    """The region plus every source neighbour of its cells, sorted (r, q)."""
    need = set(cells)
    for c in cells:
        for i in range(6):
            need.add(_source(c, i, width, height))
    return sorted(need, key=lambda c: (c[1], c[0]))


def fetch_verified(store: Store, root: bytes, n: int, need: list[Cell], index_of,
                   cost: P.Cost) -> dict[Cell, int]:
    """Fetch openings for ``need`` and verify each against ``root``; raise HaloError on failure."""
    out = {}
    for c in need:
        got = store.open(c)
        if got is None:  # withheld: the worker cannot compute and reports the missing cell
            raise HaloError(c)
        v, proof = got
        cost.hashes += 1
        if not P.verify_proof(root, n, index_of(c), P.leaf_hash(c[0], c[1], v), proof, cost):
            raise HaloError(c)
        out[c] = v
    return out


def next_value(par: dict[Cell, int], c: Cell, seed: bytes, tick: int, width: int, height: int,
               tie: dict[Cell, int], cost: P.Cost) -> int:
    """Cell c at tick+1 from authenticated parent values (c and its six sources)."""
    nbs = []
    for i in range(6):
        s = _source(c, i, width, height)
        b = tie.get(s)
        if b is None:
            b = tie[s] = lg.tie_bit(seed, tick, *s)
            cost.tie_hashes += 1
        nbs.append(lg.collide(par[s], b))
    cost.cell_updates += 1
    return lg.stream_into(nbs, par[c])


def row_major_index(width: int):
    return lambda c: c[1] * width + c[0]


# -- workers ---------------------------------------------------------------------------------------

@dataclass
class Job:
    """Everything a worker is given: no parent state, no other worker's output."""
    region: int
    cells: list[Cell]
    width: int
    height: int
    parent_root: bytes
    n_parent: int
    seed: bytes
    tick: int


@dataclass
class Commitment:
    region: int
    worker: str
    root: bytes | None           # None: the worker refused (bad halo) or missed the deadline
    evidence: Cell | None = None  # the parent cell whose opening failed, if refused
    cost: P.Cost = field(default_factory=P.Cost)


class Worker:
    """Honest independent worker. Subclasses override ``corrupt`` or ``openings``."""

    name = "honest"

    def __init__(self, wid: str):
        self.wid = wid
        self.tree: P.Tree | None = None

    def compute(self, job: Job, store: Store, known: dict[Cell, int] | None = None) -> Commitment:
        """``known``: parent values the worker already holds (persistent mode: its own region's
        output from the previous tick, which the accepted block committed). Only the rest of
        the halo is fetched, i.e. the ring around the region."""
        cost = P.Cost()
        known = known or {}
        need = [c for c in halo(job.cells, job.width, job.height) if c not in known]
        try:
            par = dict(known)
            par.update(fetch_verified(store, job.parent_root, job.n_parent, need,
                                      row_major_index(job.width), cost))
        except HaloError as e:
            return Commitment(job.region, self.wid, None, e.cell, cost)
        tie: dict[Cell, int] = {}
        vals = {c: next_value(par, c, job.seed, job.tick, job.width, job.height, tie, cost)
                for c in job.cells}
        vals = self.corrupt(job, vals)
        self.tree = P.Tree(vals)
        cost.hashes += 2 * len(vals)
        return Commitment(job.region, self.wid, self.tree.root, None, cost)

    def corrupt(self, job: Job, vals: dict[Cell, int]) -> dict[Cell, int]:
        return vals

    def openings(self, indices: list[int]) -> list[tuple[int, list[bytes | None]]] | None:
        """(value, proof) for each requested leaf index; None = withhold."""
        assert self.tree is not None
        return [(self.tree.values[i], self.tree.proof(i)) for i in indices]


class FlipCheater(Worker):
    """Flips one channel in ``bad`` cells of its region (chosen by its own salt)."""

    name = "flip"

    def __init__(self, wid: str, bad: int, salt: bytes = b"cheat"):
        super().__init__(wid)
        self.bad, self.salt = bad, salt

    def corrupt(self, job, vals):
        out = dict(vals)
        keys = sorted(vals, key=lambda c: (c[1], c[0]))
        picked: set[int] = set()
        j = 0
        while len(picked) < min(self.bad, len(keys)):
            u = int.from_bytes(L.H(b"x-cheat", self.salt + L.u64(job.tick) + L.u32(j))[:8], "little")
            picked.add(u % len(keys))
            j += 1
        for i in picked:
            out[keys[i]] ^= 1 << (i % 6)
        return out


class ForgedOpening(FlipCheater):
    """Cheats, then answers audits of corrupted cells with the honest value and a made-up proof."""

    name = "forged-opening"

    def __init__(self, wid: str, bad: int, honest: dict[Cell, int]):
        super().__init__(wid, bad)
        self.honest = honest

    def openings(self, indices):
        assert self.tree is not None
        out = []
        for i in indices:
            c = self.tree.keys[i]
            v = self.tree.values[i]
            if v != self.honest[c]:
                out.append((self.honest[c], self.tree.proof(i)))  # proof is for the wrong leaf
            else:
                out.append((v, self.tree.proof(i)))
        return out


class Withholder(FlipCheater):
    """Selective abort: cheats, then refuses to open if any corrupted cell is audited."""

    name = "withholder"

    def __init__(self, wid: str, bad: int, honest: dict[Cell, int]):
        super().__init__(wid, bad)
        self.honest = honest

    def openings(self, indices):
        assert self.tree is not None
        if any(self.tree.values[i] != self.honest[self.tree.keys[i]] for i in indices):
            return None
        return super().openings(indices)


class ColludingDuplicate(Worker):
    """A duplicate in a cartel with a cheater: commits the cheater's root (copies its tree)."""

    name = "colluding-duplicate"

    def __init__(self, wid: str, partner: Worker):
        super().__init__(wid)
        self.partner = partner

    def compute(self, job, store, known=None):
        self.tree = self.partner.tree
        return Commitment(job.region, self.wid, self.tree.root if self.tree else None)


# -- beacon state machine --------------------------------------------------------------------------

class Phase(Enum):
    COMMIT = 1
    CHALLENGE = 2
    OPENINGS = 3
    DONE = 4


class ProtocolError(Exception):
    pass


@dataclass
class RegionVerdict:
    region: int
    worker: str
    caught_by_spot: bool = False
    caught_by_duplicate: bool = False
    withheld: bool = False
    bad_opening: bool = False
    refused: Cell | None = None     # worker refused: bad halo opening at this cell (store at fault)
    missed_commit: bool = False
    duplicated: bool = False

    @property
    def caught(self) -> bool:
        return (self.caught_by_spot or self.caught_by_duplicate or self.withheld
                or self.bad_opening or self.missed_commit)


class Tick:
    """One tick as a state machine: open (beacon round fixed) -> commit -> beacon -> openings.

    Times are abstract integers (e.g. beacon rounds). The beacon round must be strictly after the
    commit deadline, fixed at open, so no committer can know the challenge.
    """

    def __init__(self, parent_hash: bytes, store: Store, seed: bytes, tick: int, tile: int,
                 beacon_round: int, commit_deadline: int, open_deadline: int, k: int, d_ppm: int):
        if not commit_deadline < beacon_round <= open_deadline:
            raise ProtocolError("need commit_deadline < beacon_round <= open_deadline")
        self.parent_hash, self.store, self.seed, self.tick = parent_hash, store, seed, tick
        self.width, self.height = store.width, store.height
        self.parent_root, self.n_parent = store.root, store.n
        self.regions = P.regions(self.width, self.height, tile)
        self.beacon_round, self.commit_deadline, self.open_deadline = (
            beacon_round, commit_deadline, open_deadline)
        self.k, self.d_ppm = k, d_ppm
        self.phase = Phase.COMMIT
        self.commits: dict[int, Commitment] = {}
        self.workers: dict[int, Worker] = {}
        self.challenge: bytes | None = None
        self.audit_cost = P.Cost()

    def job(self, region: int) -> Job:
        return Job(region, self.regions[region], self.width, self.height, self.parent_root,
                   self.n_parent, self.seed, self.tick)

    def commit(self, now: int, worker: Worker, c: Commitment) -> bool:
        if self.phase is not Phase.COMMIT:
            raise ProtocolError("commit phase is closed")
        if now > self.commit_deadline or c.root is None:
            return False
        self.commits[c.region] = c
        self.workers[c.region] = worker
        return True

    def reveal_beacon(self, now: int, beacon_round: int, beacon: bytes) -> bytes:
        if self.phase is not Phase.COMMIT:
            raise ProtocolError("beacon already revealed")
        if beacon_round != self.beacon_round:
            raise ProtocolError("beacon round differs from the one fixed at open")
        if now <= self.commit_deadline:
            raise ProtocolError("beacon revealed before the commit deadline")
        roots = [self.commits[r].root if r in self.commits else bytes(32)
                 for r in range(len(self.regions))]
        self.challenge = P.challenge(self.parent_hash, roots, beacon)
        self.phase = Phase.CHALLENGE
        return self.challenge

    def audit(self, now: int, duplicates: dict[int, Worker] | None = None,
              refusals: dict[int, Cell] | None = None) -> list[RegionVerdict]:
        """Request openings, check them, run duplicates. ``now`` past open_deadline = withheld."""
        if self.phase is not Phase.CHALLENGE:
            raise ProtocolError("no challenge yet")
        self.phase = Phase.OPENINGS
        ch, cost = self.challenge, self.audit_cost
        out = []
        for ri, cells in enumerate(self.regions):
            c = self.commits.get(ri)
            w = self.workers.get(ri)
            v = RegionVerdict(ri, c.worker if c else "-")
            if c is None:
                v.refused = (refusals or {}).get(ri)
                v.missed_commit = v.refused is None
                out.append(v)
                continue
            n = len(cells)
            keys = sorted(cells, key=lambda x: (x[1], x[0]))
            idx = P.pick_cells(ch, ri, n, self.k, cost)
            ops = w.openings(idx) if now <= self.open_deadline else None
            if ops is None or len(ops) != len(idx):
                v.withheld = True
            else:
                need = halo([keys[i] for i in idx], self.width, self.height)
                par = fetch_verified(self.store, self.parent_root, self.n_parent, need,
                                     row_major_index(self.width), cost)
                tie: dict[Cell, int] = {}
                for i, (val, proof) in zip(idx, ops):
                    cell = keys[i]
                    cost.hashes += 1
                    if not P.verify_proof(c.root, n, i, P.leaf_hash(*cell, val), proof, cost):
                        v.bad_opening = True
                    elif val != next_value(par, cell, self.seed, self.tick, self.width,
                                           self.height, tie, cost):
                        v.caught_by_spot = True
            if P.is_duplicated(ch, ri, self.d_ppm, cost) and duplicates and ri in duplicates:
                v.duplicated = True
                dup = duplicates[ri]
                dc = dup.compute(self.job(ri), self.store)
                cost.add(dc.cost)
                if dc.root is not None and dc.root != c.root and w.tree and dup.tree:
                    j = P.bisect(w.tree, dup.tree, cost)
                    cell = w.tree.keys[j]
                    par = fetch_verified(self.store, self.parent_root, self.n_parent,
                                         halo([cell], self.width, self.height),
                                         row_major_index(self.width), cost)
                    truth = next_value(par, cell, self.seed, self.tick, self.width, self.height,
                                       {}, cost)
                    if w.tree.values[j] != truth:
                        v.caught_by_duplicate = True
            out.append(v)
        self.phase = Phase.DONE
        return out


# -- running workers in separate processes ---------------------------------------------------------

def _run_one(args):
    worker, job, store = args
    c = worker.compute(job, store)
    return worker, c


def run_workers(pairs: list[tuple[Worker, Job]], store: Store, processes: int = 0):
    """Compute every (worker, job); with processes > 0, each in a separate OS process.

    Workers are pickled into the child and returned (with their trees) afterwards, so nothing but
    the Job and the Store crosses into a worker.
    """
    args = [(w, j, store) for w, j in pairs]
    if processes <= 0:
        return [_run_one(a) for a in args]
    from multiprocessing import get_context
    with get_context("spawn").Pool(processes) as pool:
        return pool.map(_run_one, args)
