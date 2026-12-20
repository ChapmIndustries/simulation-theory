"""Persistent exact tree for sequential updates of one fixed grid."""

from hashlib import blake2b

import numpy as np
from numpy.typing import NDArray

from simtheory.ledger import H, i64, u32

Grid = NDArray[np.uint8]
Mask = NDArray[np.bool_]
_BYTE = tuple(bytes([i]) for i in range(256))
_LEAF = blake2b(digest_size=32, person=b"st-leaf").copy
_NODE = blake2b(digest_size=32, person=b"st-node").copy


def _snapshot(cells: NDArray[np.generic]) -> bytes:
    if cells.ndim != 2 or not cells.size or cells.dtype != np.uint8:
        raise ValueError("expected nonempty 2D uint8 cells")
    return cells.tobytes(order="C")


Indices = NDArray[np.int64]


class _Dirty:
    """Sparse level with logical size and point edits for the legacy parent hook."""

    def __init__(self, size: int, indices: Indices) -> None:
        self.size = size
        self.indices = indices

    def __setitem__(self, i: int, value: bool) -> None:
        if not 0 <= i < self.size:
            raise IndexError(i)
        k = int(self.indices.searchsorted(i))
        present = k < self.indices.size and self.indices[k] == i
        if present and not value:
            self.indices = np.delete(self.indices, k)
        elif value and not present:
            self.indices = np.insert(self.indices, k, i)


class IncrementalRoot:
    """One writer. Rebuild after an interrupted mutation."""

    def __init__(self, cells: NDArray[np.generic]) -> None:
        self._data = bytearray(_snapshot(cells))
        h, w = self._shape = cells.shape
        self._header = u32(w) + u32(h)
        axis = [i64(i) for i in range(max(w, h))]
        self._prefix = [axis[q] + axis[r] for r in range(h) for q in range(w)]
        self._levels: list[list[bytes]] = []
        n = cells.size
        while True:
            self._levels.append([b""] * n)
            if n == 1:
                break
            n = (n + 1) // 2
        self._valid = True
        self.update_indices(cells, np.arange(cells.size, dtype=np.int64))

    @property
    def root(self) -> bytes:
        if not self._valid:
            raise RuntimeError("interrupted update, rebuild tree")
        return self._root

    def update(self, old_cells: NDArray[np.generic], new_cells: NDArray[np.generic]) -> bytes:
        if old_cells.shape != self._shape or new_cells.shape != self._shape:
            raise ValueError("grid shape changed")
        if _snapshot(old_cells) != self._data:
            raise ValueError("old cells do not match cached state")
        if new_cells.dtype != np.uint8:
            raise ValueError("expected uint8 cells")
        old = np.frombuffer(self._data, np.uint8)
        parts = [np.flatnonzero(old[i:i+8192] != new_cells.flat[i:i+8192]) + i
                 for i in range(0, old.size, 8192)]
        return self.update_indices(new_cells, np.concatenate(parts, dtype=np.int64))

    def _apply(self, data: bytes, dirty: Mask) -> None:
        """Adapter for dirty_set_bench.ReportTree's existing mask interface."""
        cells = np.frombuffer(data, np.uint8).reshape(self._shape)
        self.update_indices(cells, np.flatnonzero(dirty).astype(np.int64, copy=False))

    def _parents(self, dirty: _Dirty) -> _Dirty:
        p = dirty.indices >> 1
        # Monotone, so keep the last entry of each equal run.
        if p.size > 1:
            keep = np.empty(p.size, dtype=np.bool_)
            np.not_equal(p[1:], p[:-1], out=keep[:-1])
            keep[-1] = True
            p = p[keep]
        return _Dirty((dirty.size + 1) // 2, p)

    def _promote(self, tail: bytes) -> bytes:
        return tail

    def update_indices(self, new_cells: NDArray[np.generic], changed: Indices) -> bytes:
        """Trust a complete C-order change report. Unlisted cells are never read."""
        if not self._valid:
            raise RuntimeError("interrupted update, rebuild tree")
        if new_cells.shape != self._shape or new_cells.dtype != np.uint8:
            raise ValueError("expected same-shape uint8 grid")
        if not isinstance(changed, np.ndarray) or changed.ndim != 1 or changed.dtype != np.int64:
            raise ValueError("expected 1D int64 indices")
        if not changed.size:
            return self.root
        if changed[0] < 0 or changed[-1] >= new_cells.size or np.any(changed[1:] <= changed[:-1]):
            raise ValueError("indices must be in range and strictly increasing")

        values = new_cells.flat[changed]
        dirty = _Dirty(new_cells.size, changed)
        level = self._levels[0]
        prefix = self._prefix
        self._valid = False
        data = self._data
        np.frombuffer(data, np.uint8)[changed] = values
        for i in changed.tolist():
            ctx = _LEAF()
            ctx.update(prefix[i] + _BYTE[data[i]])
            level[i] = ctx.digest()
        for parents in self._levels[1:]:
            dirty = self._parents(dirty)
            indices = dirty.indices
            if len(level) % 2 and indices.size and indices[-1] == len(parents) - 1:
                parents[-1] = self._promote(level[-1])
                indices = indices[:-1]
            for i in indices.tolist():
                j = i * 2
                ctx = _NODE()
                ctx.update(level[j] + level[j + 1])
                parents[i] = ctx.digest()
            level = parents
        self._root = H(b"st-root", self._header + level[0])
        self._valid = True
        return self.root
