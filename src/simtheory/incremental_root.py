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


class IncrementalRoot:
    """Own all levels and a byte snapshot. Use one writer per tree."""

    def __init__(self, cells: NDArray[np.generic]) -> None:
        data = _snapshot(cells)
        h, w = cells.shape
        self._shape = (h, w)
        self._header = u32(w) + u32(h)
        axis = [i64(i) for i in range(max(w, h))]
        self._prefix = [axis[q] + axis[r] for r in range(h) for q in range(w)]
        self._levels: list[list[bytes]] = []
        n = len(data)
        while True:
            self._levels.append([b""] * n)
            if n == 1:
                break
            n = (n + 1) // 2
        self._data: bytes | None = None
        self._apply(data, np.ones(len(data), dtype=np.bool_))

    @property
    def root(self) -> bytes:
        if self._data is None:
            raise RuntimeError("interrupted update, rebuild tree")
        return self._root

    def update(self, old_cells: NDArray[np.generic], new_cells: NDArray[np.generic]) -> bytes:
        if old_cells.shape != self._shape or new_cells.shape != self._shape:
            raise ValueError("grid shape changed")
        old = _snapshot(old_cells)
        if old != self._data:
            raise ValueError("old cells do not match cached state")
        data = _snapshot(new_cells)
        if old != data:
            dirty = np.frombuffer(old, np.uint8) != np.frombuffer(data, np.uint8)
            self._apply(data, dirty)
        return self.root

    def _parents(self, dirty: Mask) -> Mask:
        parents = dirty[::2].copy()
        right = dirty[1::2]
        parents[:right.size] |= right
        return parents

    def _promote(self, tail: bytes) -> bytes:
        return tail

    def _apply(self, data: bytes, dirty: Mask) -> None:
        self._data = None  # Fail closed if interrupted during mutation.
        level = self._levels[0]
        prefix = self._prefix
        for i in np.flatnonzero(dirty).tolist():
            ctx = _LEAF()
            ctx.update(prefix[i] + _BYTE[data[i]])
            level[i] = ctx.digest()
        for parents in self._levels[1:]:
            dirty = self._parents(dirty)
            if len(level) % 2 and dirty[-1]:
                parents[-1] = self._promote(level[-1])
            for i in np.flatnonzero(dirty[:len(level) // 2]).tolist():
                j = i * 2
                ctx = _NODE()
                ctx.update(level[j] + level[j + 1])
                parents[i] = ctx.digest()
            level = parents
        self._root = H(b"st-root", self._header + level[0])
        self._data = data
