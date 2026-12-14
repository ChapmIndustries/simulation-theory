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

    def compute(self, job: Job, store: Store, known: dict[Cell, int] | None = None,
                known_root: bytes | None = None) -> Commitment:
        """``known``: parent values the worker already holds (persistent mode: its own region's
        output from the previous tick). Only the rest of the halo is fetched, i.e. the ring.

        The cache is bound to a commitment (ChatGPT review v0.7, P1-04): ``known_root`` must be the
        accepted layer root the cached values belong to, and the cache is used only if it equals
        this job's parent root. After a rollback or a rejected block the root differs, so a stale
        cache is discarded and the worker falls back to authenticated openings."""
        cost = P.Cost()
        if known and known_root != job.parent_root:
            known = None
        known = known or {}
        need = [c for c in halo(job.cells, job.width, job.height) if c not in known]
        try:
            par = dict(known)
            par.update(self.fetch(store, job, need, cost))
        except HaloError as e:
            return Commitment(job.region, self.wid, None, e.cell, cost)
        tie: dict[Cell, int] = {}
        vals = {c: next_value(par, c, job.seed, job.tick, job.width, job.height, tie, cost)
                for c in job.cells}
        vals = self.corrupt(job, vals)
        self.tree = P.Tree(vals)
        cost.hashes += 2 * len(vals)
        return Commitment(job.region, self.wid, self.tree.root, None, cost)

    def fetch(self, store: Store, job: Job, need: list[Cell], cost: P.Cost) -> dict[Cell, int]:
        """Parent values for ``need``. The honest worker verifies every opening."""
        return fetch_verified(store, job.parent_root, job.n_parent, need,
                              row_major_index(job.width), cost)

    def corrupt(self, job: Job, vals: dict[Cell, int]) -> dict[Cell, int]:
        return vals

    def openings(self, indices: list[int]) -> list[tuple[int, list[bytes | None]]] | None:
        """(value, proof) for each requested leaf index; None = withhold."""
        assert self.tree is not None
        return [(self.tree.values[i], self.tree.proof(i)) for i in indices]

    # Answers in the bisection game (see ``dispute``).
    def _committed(self) -> P.Tree:
        if self.tree is None:
            raise ProtocolError("worker has no committed tree")
        return self.tree

    def top(self) -> bytes:
        return self._committed().levels[-1][0]

    def children(self, level: int, i: int) -> tuple[bytes, bytes]:
        t = self._committed()
        return t.levels[level][i], t.levels[level][i + 1]

    def leaf(self, i: int) -> int:
        return self._committed().values[i]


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

    def compute(self, job, store, known=None, known_root=None):
        self.tree = self.partner.tree
        return Commitment(job.region, self.wid, self.tree.root if self.tree else None)


class TrustingWorker(Worker):
    """Lazy verifier: takes the store's values without checking their Merkle openings.

    Its output is right whenever the store is honest, so no audit of its output can catch it; it
    saves the halo-verification hashes, which are most of a stateless worker's cost. This is the
    verifier's dilemma inside the worker. Planted bad openings (``pos_econ`` canaries) are the
    counter-measure: an honest worker reports them, a trusting one computes on.
    ``verify_ppm`` > 0 makes it verify that fraction of openings (chosen by its own salt)."""

    name = "trusting"

    def __init__(self, wid: str, verify_ppm: int = 0, salt: bytes = b"lazy"):
        super().__init__(wid)
        self.verify_ppm, self.salt = verify_ppm, salt

    def fetch(self, store, job, need, cost):
        out = {}
        index_of = row_major_index(job.width)
        for j, c in enumerate(need):
            got = store.open(c)
            if got is None:
                raise HaloError(c)
            v, proof = got
            u = int.from_bytes(L.H(b"x-lazy", self.salt + L.u64(job.tick) + L.u32(j))[:8], "little")
            if u % 1_000_000 < self.verify_ppm:
                cost.hashes += 1
                if not P.verify_proof(job.parent_root, job.n_parent, index_of(c),
                                      P.leaf_hash(c[0], c[1], v), proof, cost):
                    raise HaloError(c)
            out[c] = v
        return out


class LazyWorker(Worker):
    """Computes all but the last ``skip`` cells of its region (row-major) and commits zero for
    the rest, fetching only the halo of the cells it computes."""

    name = "lazy"

    def __init__(self, wid: str, skip: int):
        super().__init__(wid)
        self.skip = skip

    def compute(self, job, store, known=None, known_root=None):
        cost = P.Cost()
        keys = sorted(job.cells, key=lambda c: (c[1], c[0]))
        done = keys[:max(0, len(keys) - self.skip)]
        try:
            par = self.fetch(store, job, halo(done, job.width, job.height) if done else [], cost)
        except HaloError as e:
            return Commitment(job.region, self.wid, None, e.cell, cost)
        tie: dict[Cell, int] = {}
        vals = {c: 0 for c in keys}
        for c in done:
            vals[c] = next_value(par, c, job.seed, job.tick, job.width, job.height, tie, cost)
        self.tree = P.Tree(vals)
        cost.hashes += 2 * len(vals)
        return Commitment(job.region, self.wid, self.tree.root, None, cost)


class FreeRider(Worker):
    """A duplicate that does no work: it repeats the primary's public root and holds no data.

    Unlike ``ColludingDuplicate`` it has no channel to the primary, so it cannot open any leaf.
    Without duplicate openings (``Tick.audit(audit_duplicates=False)``) it is indistinguishable
    from an honest duplicate that agreed."""

    name = "free-rider"

    def __init__(self, wid: str, primary_root: bytes | None = None, primary: Worker | None = None):
        super().__init__(wid)
        self.primary_root, self.primary = primary_root, primary

    def compute(self, job, store, known=None, known_root=None):
        root = self.primary_root
        if self.primary is not None and self.primary.tree is not None:
            root = self.primary.tree.root     # the root is public once committed; the data is not
        return Commitment(job.region, self.wid, root)

    def openings(self, indices):
        return None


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
    failed_dispute: bool = False    # missing or non-verifying answer during bisection
    store_fault: Cell | None = None  # the auditor's own parent fetch failed: store at fault
    unresolved: bool = False        # a required check could not run (e.g. no duplicate available)
    duplicate_worker: str | None = None     # the duplicate whose check counted
    duplicate_faults: list[str] = field(default_factory=list)  # duplicates caught not doing the work
    duplicate_costs: dict[str, P.Cost] = field(default_factory=dict)  # each duplicate's own work

    @property
    def finalizable(self) -> bool:
        """True only if every required check ran and none caught anything."""
        return not (self.caught or self.unresolved or self.store_fault or self.refused)

    @property
    def caught(self) -> bool:
        return (self.caught_by_spot or self.caught_by_duplicate or self.withheld
                or self.bad_opening or self.missed_commit or self.failed_dispute)


def well_formed_opening(op) -> bool:
    """Structure check at the untrusted boundary: (value 0..127, list of 32-byte hashes or None).

    A state byte with bit 7 set is invalid wherever it is received (SPEC_CoreLedger v0.3 section 2).
    """
    if not isinstance(op, tuple | list) or len(op) != 2:
        return False
    val, proof = op
    if type(val) is not int or not 0 <= val <= 0x7F or not isinstance(proof, list):
        return False
    return all(x is None or (isinstance(x, bytes) and len(x) == 32) for x in proof)


def _is_hash(x) -> bool:
    return isinstance(x, bytes) and len(x) == 32


def dispute(root: bytes, n: int, worker, other: P.Tree, cost: P.Cost) -> tuple[int, int] | None:
    """Bisection game against a worker whose committed root differs from ``other``'s.

    The worker answers ``top()``, then ``children(level, i)`` pairs down the tree, then
    ``leaf(i)``; each answer must hash to the node above it, starting from the committed root.
    Returns (leaf index, authenticated value) of the first differing leaf, or None if the worker
    fails to answer consistently (which counts as caught).
    """
    widths = [n]
    while widths[-1] > 1:
        widths.append((widths[-1] + 1) // 2)
    try:
        h = worker.top()
        if not _is_hash(h) or L.H(b"st-cone-layer", L.u64(n) + h) != root:
            return None
        cost.hashes += 1
        i = 0
        for lvl in range(len(widths) - 1, 0, -1):
            if 2 * i + 1 < widths[lvl - 1]:
                pair = worker.children(lvl - 1, 2 * i)
                if not isinstance(pair, tuple | list) or len(pair) != 2:
                    return None
                left, right = pair
                if not (_is_hash(left) and _is_hash(right)) or L.H(b"st-node", left + right) != h:
                    return None
                cost.hashes += 1
                if left != other.levels[lvl - 1][2 * i]:
                    i, h = 2 * i, left
                else:
                    i, h = 2 * i + 1, right
            else:  # promoted node: its only child is itself
                i = 2 * i
        val = worker.leaf(i)
        key = other.keys[i]
        if type(val) is not int or not 0 <= val <= 255 or P.leaf_hash(*key, val) != h:
            return None
        cost.hashes += 1
        return i, val
    except Exception:
        return None


class Tick:
    """One tick as a state machine: open (beacon round fixed) -> commit -> beacon -> openings.

    Times are abstract integers (e.g. beacon rounds). The beacon round must be strictly after the
    commit deadline, fixed at open, so no committer can know the challenge.
    """

    def __init__(self, parent_hash: bytes, parent_root: bytes, width: int, height: int,
                 store: Store, seed: bytes, tick: int, tile: int, beacon_round: int,
                 commit_deadline: int, open_deadline: int, k: int, d_ppm: int,
                 beacon_check=None, assignment: dict[int, str] | None = None):
        """``parent_root`` comes from the accepted parent block, never from the store: every
        opening the store serves is checked against it (Codex review of PR #18, P1).

        ``beacon_check(round, bytes) -> bool`` authenticates the beacon (for drand: its BLS
        signature against the network's public key); ``assignment`` maps region -> worker id
        (ChatGPT review v0.7, P1-05)."""
        if not commit_deadline < beacon_round <= open_deadline:
            raise ProtocolError("need commit_deadline < beacon_round <= open_deadline")
        self.parent_hash, self.store, self.seed, self.tick = parent_hash, store, seed, tick
        self.width, self.height = width, height
        self.parent_root, self.n_parent = parent_root, width * height
        self.regions = P.regions(self.width, self.height, tile)
        self.beacon_round, self.commit_deadline, self.open_deadline = (
            beacon_round, commit_deadline, open_deadline)
        self.k, self.d_ppm = k, d_ppm
        self.phase = Phase.COMMIT
        self.commits: dict[int, Commitment] = {}
        self.workers: dict[int, Worker] = {}
        self.challenge: bytes | None = None
        self.audit_cost = P.Cost()
        self.beacon_check, self.assignment = beacon_check, assignment

    def _root(self, region: int) -> bytes:
        """Committed root of a region; zero bytes for a region with no commitment."""
        c = self.commits.get(region)
        if c is None:
            return bytes(32)
        assert c.root is not None  # commit() never stores a commitment without a root
        return c.root

    def job(self, region: int) -> Job:
        return Job(region, self.regions[region], self.width, self.height, self.parent_root,
                   self.n_parent, self.seed, self.tick)

    def pick(self, region: int, n: int, cost: P.Cost) -> list[int]:
        """Leaf indices of ``region`` the spot audit opens: k distinct cells, uniform. A subclass
        may weight the draw (``pos_predict.ActiveTick``); it must depend only on the challenge
        and on data every auditor can check against the accepted parent root."""
        assert self.challenge is not None
        return P.pick_cells(self.challenge, region, n, self.k, cost)

    def commit(self, now: int, worker: Worker, c: Commitment) -> bool:
        if self.phase is not Phase.COMMIT:
            raise ProtocolError("commit phase is closed")
        if now > self.commit_deadline or c.root is None:
            return False
        if c.region in self.commits:          # commitments are immutable
            return False
        if c.worker != worker.wid:
            return False                      # the commitment must name its submitter
        if self.assignment is not None and self.assignment.get(c.region) != worker.wid:
            return False                      # only the assigned worker may commit
        # (In a deployment the commitment is signed with the worker's observer key; here the
        # submitting Worker object stands in for that signature.)
        self.commits[c.region] = c
        self.workers[c.region] = worker
        return True

    def reveal_beacon(self, now: int, beacon_round: int, beacon: bytes) -> bytes:
        if self.phase is not Phase.COMMIT:
            raise ProtocolError("beacon already revealed")
        if beacon_round != self.beacon_round:
            raise ProtocolError("beacon round differs from the one fixed at open")
        if now <= self.commit_deadline or now < self.beacon_round:
            raise ProtocolError("beacon revealed before the commit deadline or its round")
        if self.beacon_check is not None and not self.beacon_check(beacon_round, beacon):
            raise ProtocolError("beacon failed authentication")
        roots = [self._root(r) for r in range(len(self.regions))]
        self.challenge = P.challenge(self.parent_hash, roots, beacon)
        self.phase = Phase.CHALLENGE
        return self.challenge

    def _duplicate_opens(self, dup: Worker, root: bytes, keys: list[Cell], idx: list[int],
                         cost: P.Cost) -> bool:
        """Did the duplicate hold the data behind the root it sent?

        A region's root is public from the commit, its data only after the audit. A duplicate
        that repeats the root without computing therefore cannot open any leaf. Only the proofs
        are checked here: if the two roots are equal, the primary's same leaves have already been
        recomputed by the spot audit; if they differ, the dispute decides who is wrong."""
        try:
            ops = dup.openings(idx)
        except Exception:
            return False
        if not isinstance(ops, list) or len(ops) != len(idx):
            return False
        n = len(keys)
        for i, op in zip(idx, ops):
            cost.hashes += 1
            if not well_formed_opening(op) or not P.verify_proof(
                    root, n, i, P.leaf_hash(*keys[i], op[0]), op[1], cost):
                return False
        return True

    def _duplicate_checks(self, ri: int, v: RegionVerdict, c: Commitment, w: Worker,
                          dups: list[Worker], keys: list[Cell], idx: list[int],
                          audit_duplicates: bool, cost: P.Cost) -> Cell | None:
        """Run duplicates in order until one check counts. Returns a cell if the store failed."""
        assert c.root is not None
        n = len(keys)
        for dup in dups:
            dc = dup.compute(self.job(ri), self.store)
            cost.add(dc.cost)
            v.duplicate_costs[dup.wid] = dc.cost
            if dc.root is None:
                continue                      # this duplicate could not compute: try the next
            if audit_duplicates and not self._duplicate_opens(dup, dc.root, keys, idx, cost):
                v.duplicate_faults.append(dup.wid)
                continue
            if dc.root == c.root:
                v.duplicate_worker = dup.wid
                return None
            if dup.tree is None:
                continue                      # disagrees but cannot take part in a dispute
            # Interactive bisection: the worker must answer from the tree it committed; every
            # answer is checked against its committed root (Codex review, P1).
            v.duplicate_worker = dup.wid
            res = dispute(c.root, n, w, dup.tree, cost)
            if res is None:
                v.failed_dispute = True
                return None
            j, val = res
            cell = keys[j]
            try:
                par = fetch_verified(self.store, self.parent_root, self.n_parent,
                                     halo([cell], self.width, self.height),
                                     row_major_index(self.width), cost)
            except HaloError as e:
                return e.cell
            truth = next_value(par, cell, self.seed, self.tick, self.width, self.height, {}, cost)
            if val != truth:
                v.caught_by_duplicate = True
                return None
            # The primary's leaf is right, so this duplicate's differing leaf is wrong. The
            # bisection looked at one leaf only: the rest of the region is still unchecked, so
            # the duplicate is at fault and the next one takes over.
            v.duplicate_worker = None
            v.duplicate_faults.append(dup.wid)
        v.unresolved = True                   # no duplicate's check counted: no silent pass
        return None

    def audit(self, now: int, duplicates: dict[int, Worker | list[Worker]] | None = None,
              refusals: dict[int, Cell] | None = None,
              audit_duplicates: bool = False) -> list[RegionVerdict]:
        """Request openings, check them, run duplicates. ``now`` past open_deadline = withheld.

        ``duplicates[region]`` is the assigned duplicate, or a list: the assigned one followed by
        replacements, used in order when an earlier one is at fault or cannot compute.
        ``audit_duplicates``: a duplicate must also open the challenged leaves against its own
        root before the primary's region data is released (see ``_duplicate_opens``)."""
        if self.phase is not Phase.CHALLENGE:
            raise ProtocolError("no challenge yet")
        self.phase = Phase.OPENINGS
        ch, cost = self.challenge, self.audit_cost
        assert ch is not None  # set together with Phase.CHALLENGE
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
            assert c.root is not None and w is not None  # commit() stores both, with a root
            n = len(cells)
            keys = sorted(cells, key=lambda x: (x[1], x[0]))
            idx = self.pick(ri, n, cost)
            try:
                ops = w.openings(idx) if now <= self.open_deadline else None
            except Exception:  # an adversarial worker may raise; that is a failure to open
                ops = None
            if ops is None or not isinstance(ops, list) or len(ops) != len(idx):
                v.withheld = True
            else:
                need = halo([keys[i] for i in idx], self.width, self.height)
                try:
                    par = fetch_verified(self.store, self.parent_root, self.n_parent, need,
                                         row_major_index(self.width), cost)
                except HaloError as e:
                    v.store_fault = e.cell
                    out.append(v)
                    continue
                tie: dict[Cell, int] = {}
                for i, op in zip(idx, ops):
                    cell = keys[i]
                    cost.hashes += 1
                    if not well_formed_opening(op) or not P.verify_proof(
                            c.root, n, i, P.leaf_hash(*cell, op[0]), op[1], cost):
                        v.bad_opening = True
                    elif op[0] != next_value(par, cell, self.seed, self.tick, self.width,
                                             self.height, tie, cost):
                        v.caught_by_spot = True
            selected = P.is_duplicated(ch, ri, self.d_ppm, cost)
            dups = (duplicates or {}).get(ri) or []
            if isinstance(dups, Worker):
                dups = [dups]
            if selected and not dups:
                # Selected for duplication but no duplicate available: never skip silently; the
                # region stays unresolved and blocks finality until reassigned (P1-06).
                v.unresolved = True
            if selected and dups:
                v.duplicated = True
                fault = self._duplicate_checks(ri, v, c, w, dups, keys, idx, audit_duplicates, cost)
                if fault is not None:
                    v.store_fault = fault
                    out.append(v)
                    continue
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
