"""Memoised light-cone renderer (NumPy): a growing patch of space-time that queries share.

simtheory.fastcone answers each query from scratch (or from a stored checkpoint).
This engine keeps every cell it has ever computed, tick by tick, and computes only
the cells a new query needs that no earlier query computed. It suits an observer who
watches over time (a camera following a path) or several observers in one universe.

Exact cost accounting: cells are tracked one by one with a mask per tick layer, and a
query's dependency set grows by the exact hexagonal neighbourhood (the six FHP-I
streaming offsets plus the cell itself), not by a bounding rectangle. So
``stats.cells_computed + stats.genesis_cells`` is the exact number of cell states the
query added to space-time.

Open (unbounded) universes only. Answers equal simtheory.lightcone.LazyUniverse and the
reference ledger bit for bit (tests/test_spacetime.py).

Observer theorem (tested, runs/2026-12-12_observer_flight.md): if a camera moves at
most one hex step per tick (no faster than light on this lattice) and shows a region
of fixed shape every tick, then the union of the past light cones of all its frames
is exactly the past light cone of its last frame. Watching the whole flight costs the
same as one glance at the end; a faster-than-light camera (one that jumps) pays more.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from simtheory import fast
from simtheory import ledger as L
from simtheory.contracts import lattice_gas as lg

Cell = tuple[int, int]

# A cell's state at t + 1 depends on itself (obstacle flag) and on the neighbour at
# -OFFSETS[i] for each channel i.
_SOURCES = ((0, 0),) + tuple(lg.OFFSETS)


@dataclass
class Stats:
    genesis_cells: int = 0    # cells generated from the seed by this query
    cells_computed: int = 0   # cell states computed by stepping
    tie_hashes: int = 0       # tie-bit hashes evaluated
    layers: int = 0           # tick layers this query added cells to
    recomputed: int = 0       # of the cells above, how many had been computed before and evicted


class _Layer:
    """Cells known at one tick: a growable rectangle of values with a known-mask."""

    __slots__ = ("q0", "r0", "val", "known", "seen")

    def __init__(self) -> None:
        self.q0 = self.r0 = 0
        self.val = np.zeros((0, 0), dtype=np.uint8)
        self.known = np.zeros((0, 0), dtype=bool)  # stored now
        self.seen = np.zeros((0, 0), dtype=bool)   # ever computed (stored or evicted)

    def ensure(self, q0: int, r0: int, h: int, w: int) -> None:
        H, W = self.val.shape
        if H and q0 >= self.q0 and r0 >= self.r0 and q0 + w <= self.q0 + W and r0 + h <= self.r0 + H:
            return
        if H:
            nq0, nr0 = min(q0, self.q0), min(r0, self.r0)
            nq1, nr1 = max(q0 + w, self.q0 + W), max(r0 + h, self.r0 + H)
        else:
            nq0, nr0, nq1, nr1 = q0, r0, q0 + w, r0 + h
        m = 8  # margin, so a slowly moving camera does not reallocate every tick
        nq0, nr0, nq1, nr1 = nq0 - m, nr0 - m, nq1 + m, nr1 + m
        val = np.zeros((nr1 - nr0, nq1 - nq0), dtype=np.uint8)
        known = np.zeros(val.shape, dtype=bool)
        seen = np.zeros(val.shape, dtype=bool)
        if H:
            y, x = self.r0 - nr0, self.q0 - nq0
            val[y:y + H, x:x + W] = self.val
            known[y:y + H, x:x + W] = self.known
            seen[y:y + H, x:x + W] = self.seen
        self.q0, self.r0, self.val, self.known, self.seen = nq0, nr0, val, known, seen

    def window(self, q0: int, r0: int, h: int, w: int) -> tuple[np.ndarray, np.ndarray]:
        """Copies of (values, known) over a rectangle; cells outside the layer are unknown."""
        val = np.zeros((h, w), dtype=np.uint8)
        known = np.zeros((h, w), dtype=bool)
        H, W = self.val.shape
        ya, xa = max(r0, self.r0), max(q0, self.q0)
        yb, xb = min(r0 + h, self.r0 + H), min(q0 + w, self.q0 + W)
        if ya < yb and xa < xb:
            val[ya - r0:yb - r0, xa - q0:xb - q0] = self.val[ya - self.r0:yb - self.r0, xa - self.q0:xb - self.q0]
            known[ya - r0:yb - r0, xa - q0:xb - q0] = self.known[ya - self.r0:yb - self.r0,
                                                                 xa - self.q0:xb - self.q0]
        return val, known

    def write(self, q0: int, r0: int, mask: np.ndarray, values: np.ndarray) -> int:
        """Store values under mask; return how many of those cells had been computed before."""
        h, w = mask.shape
        self.ensure(q0, r0, h, w)
        y, x = r0 - self.r0, q0 - self.q0
        again = int((self.seen[y:y + h, x:x + w] & mask).sum())
        self.val[y:y + h, x:x + w][mask] = values[mask]
        self.known[y:y + h, x:x + w] |= mask
        self.seen[y:y + h, x:x + w] |= mask
        return again

    def keep_only(self, q0: int, r0: int, keep: np.ndarray) -> int:
        """Forget every stored cell outside `keep` (a mask with origin q0, r0); return how many."""
        H, W = self.known.shape
        k = np.zeros((H, W), dtype=bool)
        h, w = keep.shape
        ya, xa = max(r0, self.r0), max(q0, self.q0)
        yb, xb = min(r0 + h, self.r0 + H), min(q0 + w, self.q0 + W)
        if ya < yb and xa < xb:
            k[ya - self.r0:yb - self.r0, xa - self.q0:xb - self.q0] = keep[ya - r0:yb - r0, xa - q0:xb - q0]
        evicted = int((self.known & ~k).sum())
        self.known &= k
        return evicted

    def evict_interior(self, width: int) -> int:
        """Forget stored cells more than `width` hex steps inside the ever-computed set."""
        inner = _erode(self.seen, width)
        evicted = int((self.known & inner).sum())
        self.known &= ~inner
        return evicted


def _dilate(mask: np.ndarray) -> np.ndarray:
    """Sources of a set of cells: window grown by one cell on every side (origin moves by -1)."""
    h, w = mask.shape
    out = np.zeros((h + 2, w + 2), dtype=bool)
    for dq, dr in _SOURCES:
        out[1 - dr:1 - dr + h, 1 - dq:1 - dq + w] |= mask
    return out


def _hex_distance(region, reach: int) -> tuple[int, int, np.ndarray]:
    """Hex distance from `region`, capped at reach + 1, over its reach-neighbourhood: (q0, r0, dist)."""
    qs, rs = [c[0] for c in region], [c[1] for c in region]
    q0, r0 = min(qs) - reach, min(rs) - reach
    h, w = max(rs) - min(rs) + 1 + 2 * reach, max(qs) - min(qs) + 1 + 2 * reach
    dist = np.full((h, w), reach + 1, dtype=np.int32)
    cur = np.zeros((h, w), dtype=bool)
    cur[np.array(rs) - r0, np.array(qs) - q0] = True
    dist[cur] = 0
    for n in range(1, reach + 1):
        grown = _dilate(cur)[1:-1, 1:-1]
        dist[grown & ~cur] = n
        cur = grown
    return q0, r0, dist


def _erode(mask: np.ndarray, width: int) -> np.ndarray:
    """Cells of mask whose whole hex ball of radius `width` lies in mask (outside = False)."""
    out = mask.copy()
    h, w = mask.shape
    for _ in range(width):
        if not out.any():
            break
        pad = np.zeros((h + 2, w + 2), dtype=bool)
        pad[1:-1, 1:-1] = out
        for dq, dr in _SOURCES[1:]:
            out &= pad[1 + dr:1 + dr + h, 1 + dq:1 + dq + w]
    return out


def _trim(q0: int, r0: int, mask: np.ndarray) -> tuple[int, int, np.ndarray]:
    """Shrink a mask to the bounding rectangle of its True cells (empty -> 0 x 0)."""
    rows, cols = np.nonzero(mask.any(axis=1))[0], np.nonzero(mask.any(axis=0))[0]
    if rows.size == 0:
        return q0, r0, mask[:0, :0]
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
    return q0 + int(x0), r0 + int(y0), mask[y0:y1, x0:x1]


class Spacetime:
    """Open FHP-I universe whose computed cells persist across queries."""

    def __init__(self, seed: bytes, a: int, d: int, obstacles: frozenset[Cell] = frozenset()):
        if len(seed) != 32 or not (0 <= a <= d and d > 0):
            raise ValueError("bad genesis parameters")
        self.seed, self.a, self.d = seed, a, d
        self.obstacles = frozenset(obstacles)
        self.layers: dict[int, _Layer] = {}
        self.stats = Stats()
        self.total = Stats()

    @property
    def cells_stored(self) -> int:
        """Cell states held in memory now."""
        return sum(int(lay.known.sum()) for lay in self.layers.values())

    @property
    def cells_seen(self) -> int:
        """Cell states ever computed (held or evicted): the size of the union of all queries' cones."""
        return sum(int(lay.seen.sum()) for lay in self.layers.values())

    def evict_to_skins(self, frames, width: int = 2) -> int:
        """Observer-aware eviction. `frames` lists each live observer's latest (region, tick).
        Keep, in layer k, only cells whose hex distance d to some observer's region satisfies
        tick - k - width < d <= tick - k (the outer `width` distance shells of that observer's
        cone); forget everything else, and return how many cells were forgotten.

        Skin theorem (proof in runs/2026-12-12_skin_eviction.md): take width >= 2, all
        observers' latest frames at the same tick t, and every observer having moved at most one
        hex step per tick (new observers may join anywhere). Then no query at tick >= t ever needs
        a forgotten cell, whatever the frame shapes. The two kept shells shield the cone's
        interior: a cell outside the cone at layer k + 1 has hex distance >= t - k from the frame,
        so its sources have distance >= t - k - 1 and are either kept or outside every cone, and
        (by the observer theorem) nothing outside every cone was ever computed. So every cell is
        computed exactly once, as without eviction, while memory falls from the cone's volume
        (order T^3) to its surface (order T^2). Width 1 is not enough. A camera that jumps faster
        than light leaves computed cells outside its cone and may recompute them if it returns;
        so may a query into the past (tick < t).
        """
        if width < 1:
            raise ValueError("width must be >= 1")
        frames = [(list(reg), t) for reg, t in frames]
        dists = [(t, _hex_distance(reg, t)) for reg, t in frames]
        evicted = 0
        for k, lay in self.layers.items():
            H, W = lay.known.shape
            keep = np.zeros((H, W), dtype=bool)
            for t, (dq0, dr0, dist) in dists:
                if k > t:
                    continue
                n = t - k
                ring = (dist <= n) & (dist > n - width)
                y0, x0 = dr0 - lay.r0, dq0 - lay.q0
                h, w = ring.shape
                ya, xa, yb, xb = max(0, y0), max(0, x0), min(H, y0 + h), min(W, x0 + w)
                if ya < yb and xa < xb:
                    keep[ya:yb, xa:xb] |= ring[ya - y0:yb - y0, xa - x0:xb - x0]
            evicted += lay.keep_only(lay.q0, lay.r0, keep)
        return evicted

    def evict_interior(self, width: int, keep_latest: bool = True) -> int:
        """Skin eviction: in every tick layer (except the newest, if keep_latest), forget cells more than `width` hex steps from the
        edge of the computed region, and return how many were forgotten.

        Observer-blind: it needs no frames, but it measures distance to the edge of everything
        computed, not to each observer's frame, so non-convex frames and merging cones make it
        recompute (runs/2026-12-12_skin_eviction.md). Prefer evict_to_skins. Answers stay exact
        whatever is evicted: a later query that needs a forgotten cell recomputes it (counted in
        Stats.recomputed).
        """
        if width < 0:
            raise ValueError("width must be >= 0")
        top = max(self.layers, default=-1) if keep_latest else None
        return sum(lay.evict_interior(width) for k, lay in self.layers.items() if k != top)

    def _layer(self, t: int) -> _Layer:
        if t not in self.layers:
            self.layers[t] = _Layer()
        return self.layers[t]

    def _missing(self, region, tick: int) -> list[tuple[int, int, int, np.ndarray]]:
        """Backward pass: for each tick k <= tick, the cells a query must add, as (k, q0, r0, mask)."""
        region = list(region)
        if not region or tick < 0:
            raise ValueError("need a non-empty region and tick >= 0")
        qs, rs = [c[0] for c in region], [c[1] for c in region]
        q0, r0 = min(qs), min(rs)
        need = np.zeros((max(rs) - r0 + 1, max(qs) - q0 + 1), dtype=bool)
        need[np.array(rs) - r0, np.array(qs) - q0] = True
        out = []
        for k in range(tick, -1, -1):
            lay = self.layers.get(k)
            if lay is not None:
                _, known = lay.window(q0, r0, *need.shape)
                need = need & ~known
            q0, r0, need = _trim(q0, r0, need)
            if need.size == 0:
                break
            out.append((k, q0, r0, need))
            need, q0, r0 = _dilate(need), q0 - 1, r0 - 1
        out.reverse()
        return out

    def plan(self, region, tick: int) -> int:
        """Cells a query would add (genesis + stepped), without computing anything."""
        return sum(int(m.sum()) for _, _, _, m in self._missing(region, tick))

    def render(self, region, tick: int) -> dict[Cell, int]:
        """State bytes of `region` at `tick`."""
        region = list(region)
        st = self.stats = Stats()
        for k, q0, r0, mask in self._missing(region, tick):
            h, w = mask.shape
            if k == 0:
                vals = np.zeros((h, w), dtype=np.uint8)
                for y, x in zip(*np.nonzero(mask)):
                    vals[y, x] = L.genesis_cell(self.seed, q0 + int(x), r0 + int(y), self.a, self.d, self.obstacles)
                st.genesis_cells += int(mask.sum())
            else:
                src, known = self.layers[k - 1].window(q0 - 1, r0 - 1, h + 2, w + 2)
                srcmask = _dilate(mask)
                if not known[srcmask].all():  # pragma: no cover - would be an engine bug
                    raise AssertionError("dependency not computed")
                bits = np.zeros(src.shape, dtype=np.uint8)
                ys, xs = np.nonzero(fast._IS_TIE[src] & srcmask)
                for y, x in zip(ys.tolist(), xs.tolist()):
                    bits[y, x] = lg.tie_bit(self.seed, k - 1, q0 - 1 + x, r0 - 1 + y)
                st.tie_hashes += len(ys)
                post = fast._TABLE[bits, src]
                vals = src[1:-1, 1:-1] & np.uint8(lg.OBSTACLE)
                for i, (dq, dr) in enumerate(lg.OFFSETS):
                    vals |= post[1 - dr:1 - dr + h, 1 - dq:1 - dq + w] & np.uint8(1 << i)
                st.cells_computed += int(mask.sum())
            st.recomputed += self._layer(k).write(q0, r0, mask, vals)
            st.layers += 1
        for f in ("genesis_cells", "cells_computed", "tie_hashes", "layers", "recomputed"):
            setattr(self.total, f, getattr(self.total, f) + getattr(st, f))
        lay = self.layers[tick]
        return {(q, r): int(lay.val[r - lay.r0, q - lay.q0]) for q, r in region}


def hex_cone_cells(region, tick: int) -> int:
    """Exact size of a region's past light cone, summed over ticks 0..tick (no cache)."""
    return Spacetime(bytes(32), 1, 4).plan(region, tick)
