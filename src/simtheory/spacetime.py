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

Skin eviction (Spacetime.evict_to_skins, runs/2026-12-12_skin_eviction.md): keeping only the
outer two distance shells of each observer's cone is enough never to recompute a cell, so memory
follows the cone's surface rather than its volume.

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
    recomputed: int | None = 0  # of those, how many had been computed before (None: audit off, unknown)


class _Seen:
    """Audit record: every cell ever computed at one tick (a growable dense bit mask)."""

    __slots__ = ("q0", "r0", "mask")

    def __init__(self) -> None:
        self.q0 = self.r0 = 0
        self.mask = np.zeros((0, 0), dtype=bool)

    def ensure(self, q0: int, r0: int, h: int, w: int) -> None:
        H, W = self.mask.shape
        if H and q0 >= self.q0 and r0 >= self.r0 and q0 + w <= self.q0 + W and r0 + h <= self.r0 + H:
            return
        if H:
            nq0, nr0 = min(q0, self.q0), min(r0, self.r0)
            nq1, nr1 = max(q0 + w, self.q0 + W), max(r0 + h, self.r0 + H)
        else:
            nq0, nr0, nq1, nr1 = q0, r0, q0 + w, r0 + h
        m = 8  # margin, so a slowly moving camera does not reallocate every tick
        nq0, nr0, nq1, nr1 = nq0 - m, nr0 - m, nq1 + m, nr1 + m
        mask = np.zeros((nr1 - nr0, nq1 - nq0), dtype=bool)
        if H:
            mask[self.r0 - nr0:self.r0 - nr0 + H, self.q0 - nq0:self.q0 - nq0 + W] = self.mask
        self.q0, self.r0, self.mask = nq0, nr0, mask

    def add(self, q0: int, r0: int, mask: np.ndarray) -> int:
        """Mark cells under mask as computed; return how many already were."""
        h, w = mask.shape
        self.ensure(q0, r0, h, w)
        view = self.mask[r0 - self.r0:r0 - self.r0 + h, q0 - self.q0:q0 - self.q0 + w]
        again = int((view & mask).sum())
        view |= mask
        return again


_OFF = 32768  # sparse keys pack coordinates relative to a per-layer base into 16 + 16 bits


def _fits(dq: np.ndarray, dr: np.ndarray) -> np.ndarray:
    """Which base-relative offsets a 16-bit key can hold."""
    return (dq >= -_OFF) & (dq < _OFF) & (dr >= -_OFF) & (dr < _OFF)


def _keys(dq: np.ndarray, dr: np.ndarray) -> np.ndarray:
    """Keys for base-relative offsets that fit (callers check _fits first); order = row-major."""
    return ((dr.astype(np.int64) + _OFF) << 16 | (dq.astype(np.int64) + _OFF)).astype(np.uint32)


class _Layer:
    """Cells stored at one tick.

    Dense mode: a growable rectangle of value bytes plus a stored-mask (fast while a layer is
    being filled). Sparse mode: sorted 32-bit cell keys plus value bytes, five bytes per stored
    cell. Eviction switches a layer to sparse mode when that is smaller, so memory follows the
    stored set (after skin eviction, the cone's surface rather than its volume). `seen` is an
    optional audit of every cell ever computed (one byte per cell of the computed volume).
    """

    __slots__ = ("q0", "r0", "val", "known", "keys", "vals", "qb", "rb", "seen")

    def __init__(self, audit: bool) -> None:
        self.q0 = self.r0 = 0
        self.val = np.zeros((0, 0), dtype=np.uint8)
        self.known = np.zeros((0, 0), dtype=bool)
        self.keys: np.ndarray | None = None  # sparse mode when not None
        self.vals = np.zeros(0, dtype=np.uint8)
        self.qb = self.rb = 0  # sparse-mode base: keys hold (q - qb, r - rb) in 16 + 16 bits
        self.seen = _Seen() if audit else None

    @property
    def stored(self) -> int:
        return int(self.keys.size) if self.keys is not None else int(self.known.sum())

    @property
    def nbytes(self) -> int:
        if self.keys is not None:
            return int(self.keys.nbytes + self.vals.nbytes)
        return int(self.val.nbytes + self.known.nbytes)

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
        if H:
            y, x = self.r0 - nr0, self.q0 - nq0
            val[y:y + H, x:x + W] = self.val
            known[y:y + H, x:x + W] = self.known
        self.q0, self.r0, self.val, self.known = nq0, nr0, val, known

    def window(self, q0: int, r0: int, h: int, w: int,
               where: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        """Copies of (values, stored-mask) over a rectangle; cells not stored read as unknown.
        In sparse mode only cells under `where` (default: all) are looked up."""
        val = np.zeros((h, w), dtype=np.uint8)
        known = np.zeros((h, w), dtype=bool)
        if self.keys is not None:
            if self.keys.size and h > 0 and w > 0:
                ys, xs = np.nonzero(where) if where is not None else np.nonzero(np.ones((h, w), dtype=bool))
                dq, dr = xs.astype(np.int64) + (q0 - self.qb), ys.astype(np.int64) + (r0 - self.rb)
                ok = _fits(dq, dr)  # a cell out of key range cannot be stored here
                ys, xs = ys[ok], xs[ok]
                want = _keys(dq[ok], dr[ok])
                idx = np.minimum(np.searchsorted(self.keys, want), self.keys.size - 1)
                hit = self.keys[idx] == want
                known[ys[hit], xs[hit]] = True
                val[ys[hit], xs[hit]] = self.vals[idx[hit]]
            return val, known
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
        if self.keys is not None:
            ys, xs = np.nonzero(mask)
            dq, dr = xs.astype(np.int64) + (q0 - self.qb), ys.astype(np.int64) + (r0 - self.rb)
            if not _fits(dq, dr).all():
                self._densify()  # out of key range: fall back to dense storage, never alias
                return self.write(q0, r0, mask, values)
            keys = np.concatenate([self.keys, _keys(dq, dr)])
            vals = np.concatenate([self.vals, values[ys, xs]])
            order = np.argsort(keys, kind="stable")
            self.keys, self.vals = keys[order], vals[order]
        else:
            self.ensure(q0, r0, h, w)
            y, x = r0 - self.r0, q0 - self.q0
            self.val[y:y + h, x:x + w][mask] = values[mask]
            self.known[y:y + h, x:x + w] |= mask
        return self.seen.add(q0, r0, mask) if self.seen is not None else 0

    def keep_only(self, q0: int, r0: int, keep: np.ndarray) -> int:
        """Forget every stored cell outside `keep` (a mask with origin q0, r0); return how many.
        Switches to sparse mode when that takes fewer bytes."""
        h, w = keep.shape
        if self.keys is not None:
            r = (self.keys >> 16).astype(np.int64) - _OFF + self.rb - r0
            q = (self.keys & 0xFFFF).astype(np.int64) - _OFF + self.qb - q0
            inside = (r >= 0) & (r < h) & (q >= 0) & (q < w)
            hold = np.zeros(self.keys.size, dtype=bool)
            hold[inside] = keep[r[inside], q[inside]]
            evicted = int(self.keys.size - hold.sum())
            self.keys, self.vals = self.keys[hold], self.vals[hold]
            return evicted
        H, W = self.known.shape
        k = np.zeros((H, W), dtype=bool)
        ya, xa = max(r0, self.r0), max(q0, self.q0)
        yb, xb = min(r0 + h, self.r0 + H), min(q0 + w, self.q0 + W)
        if ya < yb and xa < xb:
            k[ya - self.r0:yb - self.r0, xa - self.q0:xb - self.q0] = keep[ya - r0:yb - r0, xa - q0:xb - q0]
        evicted = int((self.known & ~k).sum())
        self.known &= k
        n = int(self.known.sum())
        if H <= _OFF and W <= _OFF and 5 * n < self.val.nbytes + self.known.nbytes:
            ys, xs = np.nonzero(self.known)  # row-major order = sorted keys
            self.qb, self.rb = self.q0 + W // 2, self.r0 + H // 2  # every stored offset fits in 16 bits
            self.keys = _keys(xs.astype(np.int64) + (self.q0 - self.qb), ys.astype(np.int64) + (self.r0 - self.rb))
            self.vals = self.val[ys, xs].copy()
            self.val = np.zeros((0, 0), dtype=np.uint8)
            self.known = np.zeros((0, 0), dtype=bool)
        return evicted

    def _densify(self) -> None:
        """Switch back from sparse to dense storage (used when a write falls outside key range)."""
        assert self.keys is not None
        r = (self.keys >> 16).astype(np.int64) - _OFF + self.rb
        q = (self.keys & 0xFFFF).astype(np.int64) - _OFF + self.qb
        vals = self.vals
        self.keys, self.vals = None, np.zeros(0, dtype=np.uint8)
        self.val = np.zeros((0, 0), dtype=np.uint8)
        self.known = np.zeros((0, 0), dtype=bool)
        if r.size:
            q0, r0 = int(q.min()), int(r.min())
            self.ensure(q0, r0, int(r.max()) - r0 + 1, int(q.max()) - q0 + 1)
            self.val[r - self.r0, q - self.q0] = vals
            self.known[r - self.r0, q - self.q0] = True

    def evict_interior(self, width: int) -> int:
        """Forget stored cells more than `width` hex steps inside the ever-computed set."""
        if self.seen is None:
            raise ValueError("evict_interior needs audit=True (it measures distance to the computed set)")
        return self.keep_only(self.seen.q0, self.seen.r0, ~_erode(self.seen.mask, width))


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
    if len(region) <= reach:  # few frame cells: min of closed-form axial distances is cheaper
        rr = np.arange(h, dtype=np.int64)[:, None]  # offsets from (q0, r0): no large absolute values
        qq = np.arange(w, dtype=np.int64)[None, :]
        dist = np.full((h, w), reach + 1, dtype=np.int64)
        for a, b in region:
            dq, dr = qq - (a - q0), rr - (b - r0)
            np.minimum(dist, np.maximum(np.maximum(np.abs(dq), np.abs(dr)), np.abs(dq + dr)), out=dist)
        return q0, r0, dist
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

    def __init__(self, seed: bytes, a: int, d: int, obstacles: frozenset[Cell] = frozenset(),
                 audit: bool = True):
        """audit=True also remembers which cells were ever computed (cells_seen, Stats.recomputed),
        at one byte per cell of the computed volume; switch it off to measure true memory."""
        if len(seed) != 32 or not (0 <= a <= d and d > 0):
            raise ValueError("bad genesis parameters")
        self.seed, self.a, self.d, self.audit = seed, a, d, audit
        self.obstacles = frozenset(obstacles)
        self.layers: dict[int, _Layer] = {}
        self.stats = Stats(recomputed=0 if audit else None)
        self.total = Stats(recomputed=0 if audit else None)

    @property
    def cells_stored(self) -> int:
        """Cell states held in memory now."""
        return sum(lay.stored for lay in self.layers.values())

    @property
    def bytes_stored(self) -> int:
        """Bytes allocated for stored cells (values plus stored-mask, whole tiles), audit excluded."""
        return sum(lay.nbytes for lay in self.layers.values())

    @property
    def cells_seen(self) -> int:
        """Cell states ever computed (held or evicted): the size of the union of all queries' cones."""
        if not self.audit:
            raise ValueError("cells_seen needs audit=True")
        return sum(int(lay.seen.mask.sum()) for lay in self.layers.values() if lay.seen is not None)

    def evict_to_skins(self, frames, width: int = 2) -> int:
        """Observer-aware eviction. `frames` lists each live observer's latest (region, tick).
        Keep, in layer k, only cells whose hex distance d to some observer's region satisfies
        tick - k - width < d <= tick - k (the outer `width` distance shells of that observer's
        cone); forget everything else, and return how many cells were forgotten.

        Skin theorem (proof in runs/2026-12-12_skin_eviction.md). Assume (H2) each observer's
        consecutive frames are causally contained (`causally_contained`: every cell of a frame is
        within one hex step of the next frame), (H3) every past render was a frame of a currently
        registered observer (new observers may join anywhere; none is dropped), and (H4) all
        frames are at the same tick t (checked here), starting with nothing forgotten and evicting
        after every tick. Then with width >= 2 no query at tick >= t
        ever needs a forgotten cell: every cell state is computed exactly once, as without
        eviction, while stored cells fall from the cone's volume (order T^3) to its surface
        (order T^2). Layers switch to sparse storage when that is smaller, so allocated bytes
        follow. Width 1 is not enough. Breaking H2 or H3, or querying the past (tick < t), may
        recompute; answers stay exact in every case.
        """
        if not isinstance(width, int) or width < 1:
            raise ValueError("width must be an integer >= 1")
        frames = [(list(reg), t) for reg, t in frames]
        if not frames or any(not reg for reg, _ in frames):
            raise ValueError("need at least one observer frame, each non-empty (an empty registry would forget all)")
        ticks = {t for _, t in frames}
        if len(ticks) > 1:
            raise ValueError("all observers' frames must be at the same tick")
        if ticks and max(self.layers, default=-1) > max(ticks):
            raise ValueError("space-time holds layers newer than the observers' frames")
        dists = [(t, _hex_distance(reg, t)) for reg, t in frames]
        evicted = 0
        if not dists:
            return 0
        gq0 = min(d[1][0] for d in dists)
        gr0 = min(d[1][1] for d in dists)
        gq1 = max(d[1][0] + d[1][2].shape[1] for d in dists)
        gr1 = max(d[1][1] + d[1][2].shape[0] for d in dists)
        for k, lay in self.layers.items():
            keep = np.zeros((gr1 - gr0, gq1 - gq0), dtype=bool)
            for t, (dq0, dr0, dist) in dists:
                if k > t:
                    continue
                n = t - k
                h, w = dist.shape
                keep[dr0 - gr0:dr0 - gr0 + h, dq0 - gq0:dq0 - gq0 + w] |= (dist <= n) & (dist > n - width)
            evicted += lay.keep_only(gq0, gr0, keep)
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
            self.layers[t] = _Layer(self.audit)
        return self.layers[t]

    def _missing(self, region, tick: int):
        """Backward pass: for each tick k <= tick, oldest first, the cells a query must add, as
        (k, q0, r0, mask). Only one layer's dense mask exists at a time; the others are kept as
        coordinate lists, so the planner's workspace follows the number of new cells, not the
        volume of their bounding boxes."""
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
                _, known = lay.window(q0, r0, need.shape[0], need.shape[1], where=need)
                need = need & ~known
            q0, r0, need = _trim(q0, r0, need)
            if need.size == 0:
                break
            ys, xs = np.nonzero(need)
            out.append((k, q0, r0, need.shape, ys.astype(np.int32), xs.astype(np.int32)))
            need, q0, r0 = _dilate(need), q0 - 1, r0 - 1
        del need
        while out:
            k, q0, r0, shape, ys32, xs32 = out.pop()
            mask = np.zeros(shape, dtype=bool)
            mask[ys32, xs32] = True
            yield k, q0, r0, mask

    def plan(self, region, tick: int) -> int:
        """Cells a query would add (genesis + stepped), without computing anything."""
        return sum(int(m.sum()) for _, _, _, m in self._missing(region, tick))

    def render(self, region, tick: int) -> dict[Cell, int]:
        """State bytes of `region` at `tick`."""
        region = list(region)
        st = self.stats = Stats()
        again = 0
        for k, q0, r0, mask in self._missing(region, tick):
            h, w = mask.shape
            if k == 0:
                vals = np.zeros((h, w), dtype=np.uint8)
                for y, x in zip(*np.nonzero(mask)):
                    vals[y, x] = L.genesis_cell(self.seed, q0 + int(x), r0 + int(y), self.a, self.d, self.obstacles)
                st.genesis_cells += int(mask.sum())
            else:
                srcmask = _dilate(mask)
                src, known = self.layers[k - 1].window(q0 - 1, r0 - 1, h + 2, w + 2, where=srcmask)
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
            again += self._layer(k).write(q0, r0, mask, vals)
            st.layers += 1
        for f in ("genesis_cells", "cells_computed", "tie_hashes", "layers"):
            setattr(self.total, f, getattr(self.total, f) + getattr(st, f))
        if self.audit:
            st.recomputed = again
            self.total.recomputed = (self.total.recomputed or 0) + again
        else:
            st.recomputed = self.total.recomputed = None
        qs, rs = [c[0] for c in region], [c[1] for c in region]
        q0, r0 = min(qs), min(rs)
        val, _ = self.layers[tick].window(q0, r0, max(rs) - r0 + 1, max(qs) - q0 + 1)
        return {(q, r): int(val[r - r0, q - q0]) for q, r in region}


def causally_contained(prev, nxt) -> bool:
    """True if every cell of frame `prev` is within one hex step of frame `nxt`: the hypothesis of
    the observer and skin theorems for consecutive frames (fixed-shape moves of <= 1 step pass;
    shrinking a frame or jumping does not)."""
    nxt = list(nxt)
    if not nxt:
        return not list(prev)
    return all(min(max(abs(q - a), abs(r - b), abs(q - a + r - b)) for a, b in nxt) <= 1 for q, r in prev)


def hex_cone_cells(region, tick: int) -> int:
    """Exact size of a region's past light cone, summed over ticks 0..tick (no cache)."""
    return Spacetime(bytes(32), 1, 4).plan(region, tick)
