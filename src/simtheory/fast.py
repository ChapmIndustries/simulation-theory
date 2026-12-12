"""Vectorised FHP-I engine (NumPy), for physics runs on large boxes.

Not a judge: it must match simtheory.ledger.step bit for bit (tests/test_fast.py checks this),
and state roots are still computed by the reference ledger. Requires the optional
dependency numpy (pip install simtheory[fast]).
"""

from __future__ import annotations

import numpy as np

from simtheory.contracts import lattice_gas as lg

_TABLE = np.zeros((2, 256), dtype=np.uint8)
for _s in range(256):
    for _b in (0, 1):
        _TABLE[_b, _s] = lg.collide(_s, _b) if _s < 128 else _s


def tie_bits(seed: bytes, tick: int, width: int, height: int) -> np.ndarray:
    """Tie bits for every cell, shape (height, width). Same hash as the reference (slow part)."""
    out = np.empty((height, width), dtype=np.uint8)
    for r in range(height):
        for q in range(width):
            out[r, q] = lg.tie_bit(seed, tick, q, r)
    return out


# The tie bit only matters for the three head-on pair states (no obstacle flag); for every other
# byte both collision outcomes are identical, so the hash can be skipped without changing a bit.
TIE_STATES = tuple(s for s in range(128) if _TABLE[0, s] != _TABLE[1, s])
_IS_TIE = np.zeros(256, dtype=bool)
_IS_TIE[list(TIE_STATES)] = True


def tie_bits_lazy(seed: bytes, tick: int, cells: np.ndarray) -> tuple[np.ndarray, int]:
    """Tie bits only where they can change the outcome (zero elsewhere). Bit-exact with tie_bits
    for the purpose of step(). Returns (bits, number of hashes computed)."""
    out = np.zeros(cells.shape, dtype=np.uint8)
    rs, qs = np.nonzero(_IS_TIE[cells])
    for r, q in zip(rs.tolist(), qs.tolist()):
        out[r, q] = lg.tie_bit(seed, tick, q, r)
    return out, len(rs)


def step(cells: np.ndarray, bits: np.ndarray) -> tuple[np.ndarray, tuple[int, int]]:
    """One tick on a (height, width) uint8 array. Returns (next cells, obstacle impulse)."""
    post = _TABLE[bits, cells]
    obst = (cells & lg.OBSTACLE) != 0
    imp1 = imp2 = 0
    if obst.any():
        for i, (a, b) in enumerate(lg.OFFSETS):
            before = ((cells >> i) & 1)[obst].sum(dtype=np.int64)
            after = ((post >> i) & 1)[obst].sum(dtype=np.int64)
            imp1 += a * int(before - after)
            imp2 += b * int(before - after)
    nxt = cells & lg.OBSTACLE
    for i, (dq, dr) in enumerate(lg.OFFSETS):
        moved = np.roll(post & np.uint8(1 << i), shift=(dr, dq), axis=(0, 1))
        nxt |= moved
    return nxt, (imp1, imp2)
