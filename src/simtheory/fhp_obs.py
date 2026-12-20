"""Shared FHP-I observation layer: lattice geometry, initial-state sampling and a run loop (NumPy).

Used by the physics experiments (sound, viscosity, Green-Kubo, stress tail, staggered modes, ...). These
definitions were first written in experiments/fhp_sound_prereg.py and imported from there by about a dozen
other scripts; they moved here unchanged (2026-12-20 cleanup), so every registered seed and number is the same.
Requires the optional dependency numpy (pip install simtheory[fast]).
"""

from __future__ import annotations

import hashlib
import math
from typing import cast

import numpy as np

from simtheory import fast
from simtheory.contracts import lattice_gas as lg

C_TH = 1 / math.sqrt(2)
D = 0.25
SQ3 = math.sqrt(3)
DIRS = ("q", "r", "q+r")
KHAT = {"q": (SQ3 / 2, -0.5), "r": (0.0, 1.0), "q+r": (SQ3 / 2, 0.5)}
CVEC = [(a + b / 2, b * SQ3 / 2) for a, b in lg.OFFSETS]


def s_field(L: int, direction: str) -> np.ndarray:
    r, q = np.mgrid[0:L, 0:L]
    return {"q": q, "r": r, "q+r": (q + r) % L}[direction]


def rng_for(seed: bytes, L: int, direction: str, kind: str) -> np.random.Generator:
    h = hashlib.blake2b(seed + L.to_bytes(4, "little") + direction.encode() + kind.encode(),
                        digest_size=16, person=b"st-sound-init").digest()
    return np.random.Generator(np.random.PCG64(int.from_bytes(h, "little")))


def sample(rng, probs: list[np.ndarray]) -> np.ndarray:
    cells = np.zeros(probs[0].shape, dtype=np.uint8)
    for i, p in enumerate(probs):
        cells |= (rng.random(p.shape) < np.clip(p, 0, 1)).astype(np.uint8) << i
    return cells


def density(cells: np.ndarray) -> np.ndarray:
    return cast(np.ndarray, sum(((cells >> i) & 1).astype(np.int32) for i in range(6)))


def run(seed: bytes, cells: np.ndarray, ticks: int, observe):
    out = [observe(cells)]
    for t in range(ticks):
        bits, _ = fast.tie_bits_lazy(seed, t, cells)
        cells, _ = fast.step(cells, bits)
        out.append(observe(cells))
    return out
