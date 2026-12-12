"""Cone mode: lazy light-cone rendering of the FHP-I universe (white paper 3.5 and 7.3).

To answer "what is region R at tick T?", compute only the cells that can influence R: at tick t
that is R grown by T - t neighbour steps (a hexagonal ball in axial coordinates). Genesis is
local (ledger.genesis_cell depends only on the seed and the cell), so nothing outside the cone
is ever generated. The universe can be a periodic box (must equal box mode bit for bit) or
open: an unbounded plane whose cells exist only once some query needs them.

Pure Python, integers only, deterministic. Results are cached per tick, so overlapping queries
(several observers, or one observer watching over time) share work. ``updates`` counts every
cell state computed, so costs can be compared with box mode (width * height per tick).

Layer roots: a cone claim commits a Merkle root for every tick layer of its cone (white paper
3.5). The leaf and node encoding reuses SPEC_CoreLedger_v0.2 section 3 (st-leaf, st-node) over
the layer's cells sorted by (r, q); the root tag ``st-cone-layer`` is PROVISIONAL until the
core-ledger spec defines cone claims.
"""

from __future__ import annotations

from dataclasses import dataclass

from simtheory import ledger as L
from simtheory.contracts import lattice_gas as lg

Cell = tuple[int, int]


def hex_distance(a: Cell, b: Cell) -> int:
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


@dataclass(frozen=True)
class ConeClaim:
    """Answer to a region query, with one commitment per tick layer of the cone (provisional)."""

    params_hash: bytes          # ledger.genesis_params_hash for box mode; open-mode variant otherwise
    tick: int
    region: tuple[Cell, ...]    # sorted
    states: tuple[int, ...]     # byte of each region cell at `tick`
    layer_roots: tuple[bytes, ...]  # index t = root of the cone's layer at tick t, t = 0..tick


class LazyUniverse:
    """FHP-I universe evaluated only where queries need it.

    width/height None -> open mode (unbounded plane). Otherwise a periodic box identical to
    ledger.Chain.start(seed, width, height, a, d, obstacles).
    """

    def __init__(self, seed: bytes, a: int, d: int, obstacles: frozenset[Cell] = frozenset(),
                 width: int | None = None, height: int | None = None):
        if (width is None) != (height is None):
            raise ValueError("give both width and height, or neither")
        if len(seed) != 32 or not (0 <= a <= d and d > 0):
            raise ValueError("bad genesis parameters")
        if width is not None and height is not None and not (width >= 4 and height >= 4):
            raise ValueError("box must be at least 4 x 4")
        self.seed, self.a, self.d = seed, a, d
        self.width, self.height = width, height
        # Box mode: obstacles must lie inside the box (SPEC_CoreLedger v0.3 section 6), as in
        # ledger.genesis_world; open mode accepts any cell.
        if width is not None and height is not None:
            L.check_obstacles(width, height, frozenset(obstacles))
        self.obstacles = frozenset(obstacles)
        self.layers: list[dict[Cell, int]] = [{}]   # layers[t][cell] = state byte at tick t
        self.posts: list[dict[Cell, int]] = []      # posts[t][cell] = post-collision byte at tick t
        self.updates = 0                            # cell states computed (genesis + steps)
        self.collisions = 0                         # post-collision bytes computed (one tie hash each)

    # -- geometry ---------------------------------------------------------------------------
    def _norm(self, c: Cell) -> Cell:
        if self.width is None or self.height is None:
            return c
        return (c[0] % self.width, c[1] % self.height)

    def sources(self, c: Cell) -> list[Cell]:
        """Cells at tick t that cell c at tick t+1 reads: itself, then the neighbour at -OFFSETS[i]."""
        q, r = c
        return [c] + [self._norm((q - dq, r - dr)) for dq, dr in lg.OFFSETS]

    def cone(self, region, tick: int) -> list[set[Cell]]:
        """Required cell set for every tick 0..tick (index = tick)."""
        need = {self._norm(c) for c in region}
        out = [need]
        for _ in range(tick):
            need = {s for c in need for s in self.sources(c)}
            out.append(need)
        out.reverse()
        return out

    # -- evaluation -------------------------------------------------------------------------
    def _genesis(self, c: Cell) -> int:
        return L.genesis_cell(self.seed, c[0], c[1], self.a, self.d, self.obstacles)

    def _post(self, t: int, c: Cell) -> int:
        post = self.posts[t]
        v = post.get(c)
        if v is None:
            v = lg.collide(self.layers[t][c], lg.tie_bit(self.seed, t, c[0], c[1]))
            post[c] = v
            self.collisions += 1
        return v

    def render(self, region, tick: int) -> dict[Cell, int]:
        """State bytes of `region` at `tick`, computing only the missing part of its cone."""
        region = [self._norm(c) for c in region]  # materialise once: region may be a generator
        cone = self.cone(region, tick)
        while len(self.layers) <= tick:
            self.layers.append({})
            self.posts.append({})
        layer0 = self.layers[0]
        for c in cone[0]:
            if c not in layer0:
                layer0[c] = self._genesis(c)
                self.updates += 1
        for t in range(1, tick + 1):
            prev, cur = self.layers[t - 1], self.layers[t]
            for c in cone[t]:
                if c in cur:
                    continue
                src = self.sources(c)
                nbs = [self._post(t - 1, s) for s in src[1:]]
                cur[c] = lg.stream_into(nbs, prev[c])
                self.updates += 1
        last = self.layers[tick]
        return {c: last[c] for c in region}

    def params_hash(self) -> bytes:
        if self.width is not None and self.height is not None:
            return L.genesis_params_hash(self.seed, self.width, self.height, self.a, self.d,
                                         self.obstacles)
        mask = b"".join(L.i64(q) + L.i64(r) for q, r in sorted(self.obstacles))
        return L.H(b"st-genesis-open", self.seed + L.u32(self.a) + L.u32(self.d)
                   + L.H(b"st-obstacles", mask))

    def claim(self, region, tick: int) -> ConeClaim:
        reg = tuple(sorted({self._norm(c) for c in region}, key=lambda c: (c[1], c[0])))
        states = self.render(reg, tick)
        cone = self.cone(reg, tick)
        roots = tuple(layer_root({c: self.layers[t][c] for c in cone[t]}) for t in range(tick + 1))
        return ConeClaim(self.params_hash(), tick, reg, tuple(states[c] for c in reg), roots)


def layer_root(cells: dict[Cell, int]) -> bytes:
    """Merkle root of one cone layer (provisional encoding, see module docstring)."""
    keys = sorted(cells, key=lambda c: (c[1], c[0]))
    level = [L.H(b"st-leaf", L.i64(q) + L.i64(r) + bytes([cells[(q, r)]])) for q, r in keys]
    if not level:
        return L.H(b"st-cone-layer", L.u64(0))
    while len(level) > 1:
        nxt = [L.H(b"st-node", level[k] + level[k + 1]) for k in range(0, len(level) - 1, 2)]
        if len(level) % 2:
            nxt.append(level[-1])
        level = nxt
    return L.H(b"st-cone-layer", L.u64(len(keys)) + level[0])


def verify_layer(u: LazyUniverse, claim: ConeClaim, t: int, cells: dict[Cell, int],
                 prev_cells: dict[Cell, int]) -> bool:
    """Spot audit of one layer: recompute layer t from the claimed layer t-1 and compare roots.

    `cells` and `prev_cells` are the claimed contents of layers t and t-1. Local: needs only
    those two layers, never the cone back to genesis.
    """
    if layer_root(cells) != claim.layer_roots[t] or layer_root(prev_cells) != claim.layer_roots[t - 1]:
        return False
    for c, v in cells.items():
        src = u.sources(c)
        if any(s not in prev_cells for s in src):
            return False
        nbs = [lg.collide(prev_cells[s], lg.tie_bit(u.seed, t - 1, s[0], s[1])) for s in src[1:]]
        if lg.stream_into(nbs, prev_cells[c]) != v:
            return False
    return True


def single_cell_cone_cost(tick: int) -> int:
    """Exact cell-state count of one cell's cone in open mode: sum of centred hexagonal numbers
    3k^2 + 3k + 1 for k = 0..tick, which is (tick + 1)^3."""
    return (tick + 1) ** 3
