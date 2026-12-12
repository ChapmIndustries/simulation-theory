"""Experiment: the per-cell BLAKE2b tie bit dominates the fast engine. Would a vectorisable PRF fix it?

Ruleset 1 (SPEC_CoreLedger_v0.2) draws each collision tie bit from BLAKE2b(seed, tick, q, r), one
Python hash call per cell per tick. This script measures (1) how much of a ledger-faithful NumPy
tick that costs, and (2) a candidate replacement for a FUTURE ruleset: SplitMix64-style mixing of
(key, tick, q, r) in vectorised uint64 arithmetic, key = 64 bits of BLAKE2b(seed). It changes no
ruleset; see docs/PROPOSAL_TieBitPRF_v0.1.md.

Run: PYTHONPATH=src python experiments/tiebit_prf.py
"""

from __future__ import annotations

import hashlib
import time

import numpy as np

from simtheory import fast
from simtheory import ledger as L

M1 = np.uint64(0xBF58476D1CE4E5B9)
M2 = np.uint64(0x94D049BB133111EB)
G = np.uint64(0x9E3779B97F4A7C15)


def mix64(z: np.ndarray) -> np.ndarray:
    z = (z ^ (z >> np.uint64(30))) * M1
    z = (z ^ (z >> np.uint64(27))) * M2
    return z ^ (z >> np.uint64(31))


def prf_bits(key: int, tick: int, width: int, height: int) -> np.ndarray:
    """Tie bits for a box, shape (height, width). Counter-based: any cell computable alone."""
    q = np.arange(width, dtype=np.uint64)[None, :]
    r = np.arange(height, dtype=np.uint64)[:, None]
    with np.errstate(over="ignore"):
        z = mix64(np.uint64(key) ^ (np.uint64(tick) * G))
        z = mix64(z ^ (q * M1))
        z = mix64(z ^ (r * M2))
    return (z >> np.uint64(63)).astype(np.uint8)


def main() -> None:
    seed = bytes(32)
    n = 256
    t0 = time.perf_counter()
    bits = fast.tie_bits(seed, 0, n, n)
    t_hash = time.perf_counter() - t0
    arr = np.frombuffer(bytes(L.genesis_world(seed, n, n, 1, 4).cells), dtype=np.uint8).reshape(n, n).copy()
    t0 = time.perf_counter()
    for _ in range(50):
        arr, _ = fast.step(arr, bits)
    t_step = (time.perf_counter() - t0) / 50
    key = int.from_bytes(hashlib.blake2b(seed, digest_size=8, person=b"st-tiekey").digest(), "little")
    t0 = time.perf_counter()
    for t in range(50):
        pb = prf_bits(key, t, n, n)
    t_prf = (time.perf_counter() - t0) / 50
    # Quality smoke test only (not a cryptographic claim): bit balance and lag-1 correlation.
    many = np.stack([prf_bits(key, t, n, n) for t in range(64)]).astype(np.int8)
    balance = many.mean()
    corr_q = np.corrcoef(many[:, :, :-1].ravel(), many[:, :, 1:].ravel())[0, 1]
    corr_t = np.corrcoef(many[:-1].ravel(), many[1:].ravel())[0, 1]
    print(f"Box {n}x{n}, per tick:")
    print(f"  BLAKE2b tie bits (ruleset 1): {t_hash * 1e3:.1f} ms")
    print(f"  collide+stream (NumPy):        {t_step * 1e3:.2f} ms")
    print(f"  -> hashing share of a faithful tick: {t_hash / (t_hash + t_step):.1%}")
    print(f"  SplitMix64 PRF tie bits:       {t_prf * 1e3:.2f} ms  ({t_hash / t_prf:.0f}x faster)")
    print(f"  faithful tick now {1 / (t_hash + t_step) * n * n:,.0f} cells/s; with PRF {1 / (t_prf + t_step) * n * n:,.0f} cells/s")
    print(f"Quality smoke test over 64 ticks: mean bit {balance:.4f}, lag-1 corr along q {corr_q:+.4f}, along t {corr_t:+.4f}")


if __name__ == "__main__":
    main()
