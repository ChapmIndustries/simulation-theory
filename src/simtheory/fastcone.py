"""Vectorised cone engine (NumPy): render a region's past light cone, optionally from a checkpoint.

Same answers as simtheory.lightcone.LazyUniverse and the reference ledger, bit for bit
(tests/test_fastcone.py). It trades a little extra work for vector speed: each tick layer of the
cone is evaluated as the axial bounding rectangle of the region, grown by one cell per remaining
tick, instead of the exact hexagonal ball. For one cell the rectangle layer at depth k has
(2k + 1)^2 cells against 3k^2 + 3k + 1 for the hexagon, so the overhead tends to 4/3.

Periodic boxes are handled by evaluating the cone on the unwrapped plane and reading genesis,
tie bits and obstacles at wrapped coordinates; that is exact because the periodic universe is the
periodic tiling of the plane. When the cone would touch more cells than box mode over the same
ticks, render() runs box mode instead, so a query never costs more cell updates than box mode.

Checkpoints (white paper 3.5): a stored state layer at some tick. A query at tick T then starts
from the newest checkpoint at or before T that covers its cone, so its cost depends on T minus the
checkpoint tick, not on T. Only the cells inside the cone are read from the checkpoint.

Tie bits are hashed only for the three head-on pair states (fast.TIE_STATES), which is bit-exact.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from simtheory import fast
from simtheory import ledger as L
from simtheory.contracts import lattice_gas as lg

Cell = tuple[int, int]


@dataclass(frozen=True)
class Checkpoint:
    """State layer at `tick`. Open mode: cells[y, x] is cell (q0 + x, r0 + y).
    Box mode: the whole box, cells[r, q], with q0 = r0 = 0."""

    tick: int
    cells: np.ndarray
    q0: int = 0
    r0: int = 0


@dataclass
class Stats:
    start_tick: int = 0          # tick the evaluation started from (0 = genesis)
    genesis_cells: int = 0       # cells generated from the seed
    checkpoint_cells: int = 0    # cells read from a checkpoint
    cells_computed: int = 0      # cell states computed by stepping
    tie_hashes: int = 0          # tie-bit hashes evaluated
    layer_sizes: list[int] = field(default_factory=list)
    box_mode: bool = False       # True when the cone would have cost more than box mode, so box mode ran


class FastCone:
    def __init__(self, seed: bytes, a: int, d: int, obstacles: frozenset[Cell] = frozenset(),
                 width: int | None = None, height: int | None = None, box_switch: bool = True):
        if (width is None) != (height is None):
            raise ValueError("give both width and height, or neither")
        if len(seed) != 32 or not (0 <= a <= d and d > 0):
            raise ValueError("bad genesis parameters")
        if width is not None and height is not None and not (width >= 4 and height >= 4):
            raise ValueError("box must be at least 4 x 4")
        self.box_switch = box_switch  # False: always evaluate the unwrapped cone (for measurements)
        self.seed, self.a, self.d = seed, a, d
        self.width, self.height = width, height
        if width is not None and height is not None:
            L.check_obstacles(width, height, frozenset(obstacles))  # spec v0.3 section 6
        self.obstacles = frozenset(obstacles)
        self.checkpoints: list[Checkpoint] = []
        self.stats = Stats()

    # -- coordinates ----------------------------------------------------------------------------
    def _norm(self, c: Cell) -> Cell:
        if self.width is None or self.height is None:
            return c
        return (c[0] % self.width, c[1] % self.height)

    def _qs(self, q0: int, w: int) -> list[int]:
        qs = range(q0, q0 + w)
        return [q % self.width for q in qs] if self.width is not None else list(qs)

    def _rs(self, r0: int, h: int) -> list[int]:
        rs = range(r0, r0 + h)
        return [r % self.height for r in rs] if self.height is not None else list(rs)

    # -- checkpoints ----------------------------------------------------------------------------
    def add_checkpoint(self, cp: Checkpoint) -> None:
        if self.width is not None and cp.cells.shape != (self.height, self.width):
            raise ValueError("box-mode checkpoints hold the whole box")
        self.checkpoints.append(cp)

    def _window(self, cp: Checkpoint, q0: int, r0: int, w: int, h: int) -> np.ndarray | None:
        if self.width is not None:
            return cp.cells[np.ix_(self._rs(r0, h), self._qs(q0, w))].copy()
        x, y = q0 - cp.q0, r0 - cp.r0
        ch, cw = cp.cells.shape
        if x < 0 or y < 0 or x + w > cw or y + h > ch:
            return None
        return cp.cells[y:y + h, x:x + w].copy()

    # -- evaluation -----------------------------------------------------------------------------
    def _genesis(self, q0: int, r0: int, w: int, h: int) -> np.ndarray:
        out = np.empty((h, w), dtype=np.uint8)
        qs, rs = self._qs(q0, w), self._rs(r0, h)
        for y, r in enumerate(rs):
            for x, q in enumerate(qs):
                out[y, x] = L.genesis_cell(self.seed, q, r, self.a, self.d, self.obstacles)
        return out

    def _tie_bits(self, tick: int, arr: np.ndarray, q0: int, r0: int) -> np.ndarray:
        bits = np.zeros(arr.shape, dtype=np.uint8)
        ys, xs = np.nonzero(fast._IS_TIE[arr])
        for y, x in zip(ys.tolist(), xs.tolist()):
            q, r = self._norm((q0 + x, r0 + y))
            bits[y, x] = lg.tie_bit(self.seed, tick, q, r)
        self.stats.tie_hashes += len(ys)
        return bits

    def render(self, region, tick: int) -> dict[Cell, int]:
        """State bytes of `region` at `tick`. Keys are wrapped cells in box mode, as in LazyUniverse."""
        region = list(region)
        if not region or tick < 0:
            raise ValueError("need a non-empty region and tick >= 0")
        qmin = min(c[0] for c in region)
        qmax = max(c[0] for c in region)
        rmin = min(c[1] for c in region)
        rmax = max(c[1] for c in region)
        self.stats = st = Stats()

        w0, h0 = qmax - qmin + 1, rmax - rmin + 1
        if self.box_switch and self.width is not None and self.height is not None:
            # Box mode: every checkpoint covers every cone, so the start tick is known before any
            # window is materialised; decide cone versus box first (no oversized copy).
            starts = [c.tick for c in self.checkpoints if c.tick <= tick]
            kk = tick - max(starts, default=0)
            cone_cells = sum((w0 + 2 * j) * (h0 + 2 * j) for j in range(kk + 1))
            if cone_cells > self.width * self.height * (kk + 1):
                return self._render_box(region, tick)

        arr = None
        for cp in sorted(self.checkpoints, key=lambda c: -c.tick):
            if cp.tick > tick:
                continue
            k = tick - cp.tick
            arr = self._window(cp, qmin - k, rmin - k, w0 + 2 * k, h0 + 2 * k)
            if arr is not None:
                st.start_tick, st.checkpoint_cells = cp.tick, arr.size
                break
        k = tick - st.start_tick
        q0, r0 = qmin - k, rmin - k
        if arr is None:
            arr = self._genesis(q0, r0, w0 + 2 * k, h0 + 2 * k)
            st.genesis_cells = arr.size
        st.layer_sizes.append(arr.size)

        for t in range(st.start_tick, tick):
            post = fast._TABLE[self._tie_bits(t, arr, q0, r0), arr]
            h, w = arr.shape
            nxt = arr[1:-1, 1:-1] & np.uint8(lg.OBSTACLE)
            for i, (dq, dr) in enumerate(lg.OFFSETS):
                nxt |= post[1 - dr:h - 1 - dr, 1 - dq:w - 1 - dq] & np.uint8(1 << i)
            arr, q0, r0 = nxt, q0 + 1, r0 + 1
            st.cells_computed += arr.size
            st.layer_sizes.append(arr.size)
        return {self._norm(c): int(arr[c[1] - r0, c[0] - q0]) for c in region}


    def _render_box(self, region, tick: int) -> dict[Cell, int]:
        """Cone costlier than the box: run box mode over the same ticks instead."""
        if self.width is None or self.height is None:
            raise ValueError("box rendering needs a periodic box")
        st = self.stats = Stats(box_mode=True)
        cps = [c for c in self.checkpoints if c.tick <= tick]
        if cps:
            cp = max(cps, key=lambda c: c.tick)
            arr, st.start_tick, st.checkpoint_cells = cp.cells.copy(), cp.tick, cp.cells.size
        else:
            arr = self._genesis(0, 0, self.width, self.height)
            st.genesis_cells = arr.size
        st.layer_sizes.append(arr.size)
        for t in range(st.start_tick, tick):
            arr, _ = fast.step(arr, self._tie_bits(t, arr, 0, 0))
            st.cells_computed += arr.size
            st.layer_sizes.append(arr.size)
        return {self._norm(c): int(arr[self._norm(c)[1], self._norm(c)[0]]) for c in region}


def rect_cone_cells(p: int, tick: int) -> int:
    """Cells FastCone touches for a p x p region from genesis: sum over k of (p + 2k)^2."""
    return sum((p + 2 * k) ** 2 for k in range(tick + 1))


def box_checkpoint(seed: bytes, width: int, height: int, a: int, d: int, ticks,
                   obstacles: frozenset[Cell] = frozenset()) -> list[Checkpoint]:
    """Run box mode with the fast engine and keep the layers at the given ticks."""
    want = sorted(set(ticks))
    arr = np.frombuffer(bytes(L.genesis_world(seed, width, height, a, d, obstacles).cells),
                        dtype=np.uint8).reshape(height, width).copy()
    out, t = [], 0
    for target in want:
        while t < target:
            arr, _ = fast.step(arr, fast.tie_bits_lazy(seed, t, arr)[0])
            t += 1
        out.append(Checkpoint(t, arr.copy()))
    return out
