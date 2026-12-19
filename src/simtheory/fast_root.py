"""Full rebuild for fast-engine arrays."""

from hashlib import blake2b

import numpy as np
from numpy.typing import NDArray

from simtheory.ledger import H, i64, u32

_BYTE = tuple(bytes([i]) for i in range(256))


def state_root_fast(cells: NDArray[np.generic]) -> bytes:
    if cells.ndim != 2 or not cells.size or cells.dtype != np.uint8:
        raise ValueError("expected nonempty 2D uint8 cells")
    h, w = cells.shape
    axis = [i64(i) for i in range(max(w, h))]
    columns = axis[:w]
    leaf = blake2b(digest_size=32, person=b"st-leaf").copy
    node = blake2b(digest_size=32, person=b"st-node").copy
    data = iter(cells.tobytes(order="C"))
    level: list[bytes] = []
    for r in axis[:h]:
        for q in columns:
            ctx = leaf()
            ctx.update(q + r + _BYTE[next(data)])
            level.append(ctx.digest())
    while len(level) > 1:
        parents: list[bytes] = []
        pairs = iter(level)
        for left, right in zip(pairs, pairs):
            ctx = node()
            ctx.update(left + right)
            parents.append(ctx.digest())
        if len(level) % 2:
            parents.append(level[-1])
        level = parents
    return H(b"st-root", u32(w) + u32(h) + level[0])
