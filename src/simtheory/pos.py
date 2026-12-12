"""Proof of Simulation: commit, post-commit challenge, spot audits, duplicates, bisection.

White paper section 6.2; roadmap Phase 3 ("audits and duplicate checks tested against deliberate
cheaters, including one that corrupts a single cell"). This module is a faithful, small-scale
simulator of that protocol for box mode, one tick at a time:

1. The box is split into square tiles ("regions"). Each region is assigned to a worker, who
   computes its cells at tick t+1 from the accepted state at tick t and commits a Merkle root
   (the same encoding as a one-tick cone layer, lightcone.layer_root).
2. Only after every root is fixed, a challenge is derived:
   H(st-challenge, parent block hash || H(all roots) || beacon). In proof of authority the beacon
   is the coordinator's next-block secret; with untrusted producers it is a public beacon such as
   drand. Because the roots are hashed in, no worker can know its audit cells while computing.
3. From the challenge each region gets k distinct spot-audit cells and, with probability d, a
   duplicate computation by a second worker.
4. A spot audit opens the cell with a Merkle proof and recomputes it from the accepted parent
   state (the cell and its six source neighbours). A duplicate compares roots; on mismatch a
   bisection walks both Merkle trees to the first differing leaf, and recomputing that one cell
   settles who is wrong.

Integers and hashes only; deterministic given (seed, parent, beacon). The ``Cost`` counters let
experiments report verification work against the honest compute it protects.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from simtheory import ledger as L
from simtheory.contracts import lattice_gas as lg

Cell = tuple[int, int]
PPM = 1_000_000


# -- Merkle trees with proofs (same encoding as lightcone.layer_root) -----------------------------

def leaf_hash(q: int, r: int, v: int) -> bytes:
    return L.H(b"st-leaf", L.i64(q) + L.i64(r) + bytes([v]))


class Tree:
    """Merkle tree over cells sorted by (r, q). Odd last nodes are promoted, never duplicated."""

    def __init__(self, cells: dict[Cell, int]):
        self.keys = sorted(cells, key=lambda c: (c[1], c[0]))
        self.index = {c: i for i, c in enumerate(self.keys)}
        self.values = [cells[c] for c in self.keys]
        level = [leaf_hash(q, r, cells[(q, r)]) for q, r in self.keys]
        self.levels = [level]
        while len(level) > 1:
            nxt = [L.H(b"st-node", level[k] + level[k + 1]) for k in range(0, len(level) - 1, 2)]
            if len(level) % 2:
                nxt.append(level[-1])
            self.levels.append(nxt)
            level = nxt
        self.root = L.H(b"st-cone-layer", L.u64(len(self.keys)) + level[0])

    def proof(self, i: int) -> list[bytes | None]:
        """Sibling hash per level (None where the node was promoted)."""
        out = []
        for level in self.levels[:-1]:
            sib = i ^ 1
            out.append(level[sib] if sib < len(level) else None)
            i //= 2
        return out


def verify_proof(root: bytes, n: int, i: int, leaf: bytes, proof: list[bytes | None],
                 cost: Cost | None = None) -> bool:
    h = leaf
    width = n
    for sib in proof:
        if i ^ 1 < width:
            if sib is None:
                return False
            h = L.H(b"st-node", h + sib) if i % 2 == 0 else L.H(b"st-node", sib + h)
            if cost:
                cost.hashes += 1
        elif sib is not None:
            return False
        i //= 2
        width = (width + 1) // 2
    if width != 1:
        return False
    if cost:
        cost.hashes += 1  # the root wrapper
    return L.H(b"st-cone-layer", L.u64(n) + h) == root


# -- costs --------------------------------------------------------------------------------------

@dataclass
class Cost:
    cell_updates: int = 0   # cells recomputed (stream step)
    tie_hashes: int = 0     # tie-bit hashes (the dominant cost of a tick, see PR #9)
    hashes: int = 0         # Merkle and selection hashes

    def add(self, other: Cost) -> None:
        self.cell_updates += other.cell_updates
        self.tie_hashes += other.tie_hashes
        self.hashes += other.hashes


# -- regions and workers --------------------------------------------------------------------------

def regions(width: int, height: int, tile: int) -> list[list[Cell]]:
    if width % tile or height % tile:
        raise ValueError("tile must divide the box")
    out = []
    for r0 in range(0, height, tile):
        for q0 in range(0, width, tile):
            out.append([(q, r) for r in range(r0, r0 + tile) for q in range(q0, q0 + tile)])
    return out


def recompute_cell(parent: L.World, seed: bytes, tick: int, c: Cell, cost: Cost | None = None) -> int:
    """Value of cell c at tick+1 from the accepted parent state: reads c and its six sources only."""
    q, r = c
    nbs = []
    for dq, dr in lg.OFFSETS:
        sq, sr = (q - dq) % parent.width, (r - dr) % parent.height
        nbs.append(lg.collide(parent.get(sq, sr), lg.tie_bit(seed, tick, sq, sr)))
    if cost:
        cost.cell_updates += 1
        cost.tie_hashes += 6
    return lg.stream_into(nbs, parent.get(q, r))


class Honest:
    name = "honest"

    def compute(self, parent: L.World, seed: bytes, tick: int, cells: list[Cell],
                honest_next: L.World) -> dict[Cell, int]:
        return {c: honest_next.get(*c) for c in cells}


@dataclass
class FlipFraction:
    """Flips one channel bit in a fraction f (ppm) of its cells, chosen by its own private seed.

    Breaks mass conservation, so even a totals check would notice in aggregate; included as the
    simplest widespread cheat.
    """
    f_ppm: int
    salt: bytes = b"cheater"
    name: str = "flip"

    def compute(self, parent, seed, tick, cells, honest_next):
        out = {c: honest_next.get(*c) for c in cells}
        for c in cells:
            u = int.from_bytes(L.H(b"x-cheat", self.salt + L.u64(tick) + L.i64(c[0]) + L.i64(c[1]))[:8], "little")
            if u % PPM < self.f_ppm:
                out[c] ^= 1 << (u >> 32) % 6
        return out


@dataclass
class SingleCell:
    """Corrupts exactly one cell of its region per tick (flips one channel)."""
    salt: bytes = b"single"
    name: str = "single"

    def compute(self, parent, seed, tick, cells, honest_next):
        out = {c: honest_next.get(*c) for c in cells}
        u = int.from_bytes(L.H(b"x-cheat", self.salt + L.u64(tick))[:8], "little")
        c = cells[u % len(cells)]
        out[c] ^= 1 << (u >> 32) % 6
        return out


class SkipHash:
    """The economically tempting cheat: skip the tie-bit hash (99% of a tick's cost) and use bit 0.

    Every cell keeps its own mass and momentum, so block totals stay exact: only recomputation
    catches it. Only head-on pairs whose true bit is 1 come out wrong; at d = 1/4 that is still
    about 12% of cells (each wrong collision misroutes two particles into two cells).
    """
    name = "skiphash"

    def compute(self, parent, seed, tick, cells, honest_next):
        out = {}
        for q, r in cells:
            nbs = []
            for dq, dr in lg.OFFSETS:
                sq, sr = (q - dq) % parent.width, (r - dr) % parent.height
                nbs.append(lg.collide(parent.get(sq, sr), 0))
            out[(q, r)] = lg.stream_into(nbs, parent.get(q, r))
        return out


@dataclass
class Adaptive:
    """Cheats (flips a channel) on every cell it predicts will NOT be spot-audited.

    It predicts audits with the challenge it can compute before committing:
    ``predict(parent_hash, region_index, cells)``. Against an insecure protocol whose challenge
    is known in advance this cheater is never caught by spot audits; against the post-commit
    challenge its guesses are worthless.
    """
    predict: Callable[[Any], Any]
    name: str = "adaptive"

    def compute(self, parent, seed, tick, cells, honest_next):
        safe = self.predict(cells)
        out = {c: honest_next.get(*c) for c in cells}
        for c in cells:
            if c not in safe:
                out[c] ^= 1
        return out


# -- the protocol ---------------------------------------------------------------------------------

def challenge(parent_hash: bytes, roots: list[bytes], beacon: bytes) -> bytes:
    return L.H(b"st-challenge", parent_hash + L.H(b"st-roots", b"".join(roots)) + beacon)


def pick_cells(ch: bytes, region: int, n: int, k: int, cost: Cost | None = None) -> list[int]:
    """k distinct leaf indices out of n by a partial Fisher-Yates shuffle driven by the challenge.

    Uses a 64-bit draw reduced mod (n - j): bias below 2^-40 for n < 2^24.
    """
    idx = list(range(n))
    k = min(k, n)
    for j in range(k):
        u = int.from_bytes(L.H(b"st-audit-pick", ch + L.u32(region) + L.u32(j))[:8], "little")
        s = j + u % (n - j)
        idx[j], idx[s] = idx[s], idx[j]
    if cost:
        cost.hashes += k
    return idx[:k]


def is_duplicated(ch: bytes, region: int, d_ppm: int, cost: Cost | None = None) -> bool:
    if cost:
        cost.hashes += 1
    u = int.from_bytes(L.H(b"st-audit-dup", ch + L.u32(region))[:8], "little")
    return u % PPM < d_ppm


def bisect(a: Tree, b: Tree, cost: Cost | None = None) -> int:
    """Index of the first differing leaf of two trees over the same keys (dispute game).

    Walks down from the root comparing children; each step is one round of the interactive game.
    """
    if a.keys != b.keys:
        raise ValueError("trees cover different cells")
    top = len(a.levels) - 1
    i = 0
    for lvl in range(top - 1, -1, -1):
        left = 2 * i
        if cost:
            cost.hashes += 2
        if a.levels[lvl][left] != b.levels[lvl][left]:
            i = left
        else:
            i = left + 1
    return i


@dataclass
class Verdict:
    region: int
    caught_by_spot: bool = False
    caught_by_duplicate: bool = False
    bad_cells: int = 0          # ground truth, for experiments only (the protocol never sees it)
    audited: list[int] = field(default_factory=list)
    duplicated: bool = False
    dispute_cell: Cell | None = None

    @property
    def caught(self) -> bool:
        return self.caught_by_spot or self.caught_by_duplicate


@dataclass
class TickResult:
    verdicts: list[Verdict]
    roots: list[bytes]
    challenge: bytes
    worker_cost: Cost
    audit_cost: Cost

    @property
    def caught(self) -> bool:
        return any(v.caught for v in self.verdicts)


class Round:
    """One tick of Proof of Simulation over a box.

    The expensive part (each worker's committed trees) is built once; ``audit`` can then be run
    under many beacons, which is how the experiments estimate detection probabilities.
    """

    def __init__(self, parent: L.World, parent_hash: bytes, seed: bytes, tick: int, tile: int,
                 workers: list, honest_next: L.World | None = None):
        self.parent, self.parent_hash, self.seed, self.tick = parent, parent_hash, seed, tick
        self.regions = regions(parent.width, parent.height, tile)
        if len(workers) != len(self.regions):
            raise ValueError("one worker per region")
        if honest_next is None:
            honest_next = L.step(parent, seed, tick)[1]
        self.honest_next = honest_next
        self.worker_cost = Cost(cell_updates=parent.width * parent.height,
                                tie_hashes=parent.width * parent.height)
        self.trees: list[Tree] = []
        self.bad: list[int] = []
        for cells, w in zip(self.regions, workers):
            vals = w.compute(parent, seed, tick, cells, honest_next)
            if sorted(vals) != sorted(cells):
                raise ValueError("worker must return exactly its region's cells")
            t = Tree(vals)
            self.worker_cost.hashes += 2 * len(cells)
            self.trees.append(t)
            self.bad.append(sum(vals[c] != honest_next.get(*c) for c in cells))
        self.roots = [t.root for t in self.trees]
        self._honest_trees: dict[int, Tree] = {}
        self._recomputed: dict[Cell, int] = {}

    def _recompute(self, c: Cell, cost: Cost) -> int:
        # The auditor's recomputation is deterministic, so caching it across beacons only saves
        # simulator time; cost is still charged every time.
        cost.cell_updates += 1
        cost.tie_hashes += 6
        v = self._recomputed.get(c)
        if v is None:
            v = recompute_cell(self.parent, self.seed, self.tick, c)
            self._recomputed[c] = v
        return v

    def audit(self, beacon: bytes, k: int, d_ppm: int, ch: bytes | None = None) -> TickResult:
        cost = Cost()
        if ch is None:
            ch = challenge(self.parent_hash, self.roots, beacon)
            cost.hashes += 2
        verdicts = []
        for ri, tree in enumerate(self.trees):
            v = Verdict(ri, bad_cells=self.bad[ri])
            n = len(tree.keys)
            v.audited = pick_cells(ch, ri, n, k, cost)
            for i in v.audited:
                c = tree.keys[i]
                ok = verify_proof(self.roots[ri], n, i, leaf_hash(c[0], c[1], tree.values[i]),
                                  tree.proof(i), cost)
                cost.hashes += 1  # the leaf hash
                if not ok or tree.values[i] != self._recompute(c, cost):
                    v.caught_by_spot = True
            if is_duplicated(ch, ri, d_ppm, cost):
                v.duplicated = True
                other = self._honest_tree(ri)
                cost.cell_updates += n
                cost.tie_hashes += n
                cost.hashes += 2 * n
                if other.root != tree.root:
                    j = bisect(tree, other, cost)
                    c = tree.keys[j]
                    truth = self._recompute(c, cost)
                    # The dispute is settled by one recomputation: whoever disagrees with it loses.
                    if tree.values[j] != truth:
                        v.caught_by_duplicate = True
                        v.dispute_cell = c
            verdicts.append(v)
        return TickResult(verdicts, self.roots, ch, self.worker_cost, cost)

    def _honest_tree(self, ri: int) -> Tree:
        t = self._honest_trees.get(ri)
        if t is None:
            t = Tree({c: self.honest_next.get(*c) for c in self.regions[ri]})
            self._honest_trees[ri] = t
        return t


# -- closed-form detection probabilities (for comparison with the simulator) -----------------------

def p_spot(n: int, bad: int, k: int) -> float:
    """Chance that k distinct cells drawn from n include at least one of `bad` (hypergeometric)."""
    if bad <= 0:
        return 0.0
    if k > n - bad:
        return 1.0
    miss = 1.0
    for j in range(k):
        miss *= (n - bad - j) / (n - j)
    return 1.0 - miss


def p_tick(n: int, bad: int, k: int, d: float) -> float:
    """Per-tick catch chance for one region with `bad` wrong cells: spot audit or duplicate."""
    if bad <= 0:
        return 0.0
    return 1.0 - (1.0 - p_spot(n, bad, k)) * (1.0 - d)
