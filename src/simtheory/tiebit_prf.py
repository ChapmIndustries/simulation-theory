"""Vectorized, counter-based tie bits for off-ledger FHP benchmarks."""

from __future__ import annotations

from typing import overload

import numpy as np

M1 = np.uint64(0xBF58476D1CE4E5B9)
M2 = np.uint64(0x94D049BB133111EB)

G = np.uint64(0x9E3779B97F4A7C15)


@overload
def mix64(z: np.uint64) -> np.uint64: ...


@overload
def mix64(z: np.ndarray) -> np.ndarray: ...


def mix64(z: np.ndarray | np.uint64) -> np.ndarray | np.uint64:
    z = (z ^ (z >> np.uint64(30))) * M1
    z = (z ^ (z >> np.uint64(27))) * M2
    return z ^ (z >> np.uint64(31))


def prf_bits(key: int, tick: int, width: int, height: int) -> np.ndarray:
    """Tie bits for a box, shape (height, width). Counter-based: any cell computable alone."""
    q = np.arange(width, dtype=np.uint64)[None, :]
    r = np.arange(height, dtype=np.uint64)[:, None]
    with np.errstate(over="ignore"):
        initial = mix64(np.uint64(key) ^ (np.uint64(tick) * G))
        z = mix64(initial ^ (q * M1))
        z = mix64(z ^ (r * M2))
    return (z >> np.uint64(63)).astype(np.uint8)
