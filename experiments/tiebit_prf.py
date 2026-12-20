"""Experiment: the per-cell BLAKE2b tie bit dominates the fast engine. Would a vectorisable PRF fix it?

Ruleset 1 (SPEC_CoreLedger_v0.2) draws each collision tie bit from BLAKE2b(seed, tick, q, r), one
Python hash call per cell per tick. This script measures (1) how much of a ledger-faithful NumPy
tick that costs, and (2) a candidate replacement for a FUTURE ruleset: SplitMix64-style mixing of
(key, tick, q, r) in vectorised uint64 arithmetic, key = 64 bits of BLAKE2b(seed). It changes no
ruleset; see docs/PROPOSAL_TieBitPRF_v0.1.md.

Run: PYTHONPATH=src python experiments/tiebit_prf.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from pathlib import Path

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
        prf_bits(key, t, n, n)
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


OFFSETS = [(t, r, q) for t in (0, 1, 2, 4, 8)
           for d in (0, 1, 2, 4, 8)
           for r, q in ([(0, 0)] if not d else [(0, d), (d, 0), (d, -d)])
           if t or d]


def correlation_map(bits):
    """Disjoint pairs within each offset. Axes are seed, tick, r, q."""
    if bits.ndim != 4 or min(bits.shape[1:]) <= 8 or not np.isin(bits, [0, 1]).all():
        raise ValueError("expected binary cubes with sides above eight")
    rows = []
    for offset in OFFSETS:
        axis = next(i for i, x in enumerate(offset, 1) if x)
        step = offset[axis - 1]
        left = tuple(slice(max(0, -x), size - max(x, 0))
                     for x, size in zip(offset, bits.shape[1:]))
        right = tuple(slice(max(0, x), size - max(-x, 0))
                      for x, size in zip(offset, bits.shape[1:]))
        same = bits[(slice(None), *left)] == bits[(slice(None), *right)]
        keep = np.arange(same.shape[axis]) // step % 2 == 0
        pairs = np.compress(keep, same, axis=axis)
        hits = int(pairs.sum())
        excess = hits / pairs.size - 0.5
        limit = math.sqrt(math.log(2 * len(OFFSETS) / 0.05) / (2 * pairs.size))
        rows.append(dict(offset=offset, n=pairs.size, hits=hits, excess=excess,
                         limit=limit, alarm=abs(excess) > limit))
    return rows


def control():
    bits = np.random.default_rng(194204).integers(2, size=(2, 16, 16, 16), dtype=np.uint8)
    bits[:, 1::2] = bits[:, ::2]
    rows = correlation_map(bits)
    if not any(x["offset"] == (1, 0, 0) and x["alarm"] and x["excess"] == 0.5 for x in rows):
        raise RuntimeError("copied-bit control failed")
    return rows


def run_map(smoke):
    positive = control()
    tag, count, ticks, width = ("smoke", 2, 16, 16) if smoke else ("pilot", 8, 64, 64)
    seeds = [hashlib.sha256(f"BD-Q4-v1/{tag}/{i}".encode()).digest() for i in range(count)]
    bits = np.array([[fast.tie_bits(seed, t, width, width) for t in range(ticks)] for seed in seeds])
    rows = correlation_map(bits)
    alarms = sum(x["alarm"] for x in rows)
    status = "SMOKE" if smoke else "FAIL" if alarms else "PASS"
    report = dict(tag=tag, status=status, seeds=[s.hex() for s in seeds], shape=bits.shape,
                  control=positive, rows=rows)
    path = Path(__file__).resolve().parents[1] / "runs" / f"2026-12-20_tiebit_correlation_map_{tag}.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    print(status, "control PASS", len(rows), "offsets", alarms, "alarms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--correlation-map", choices=("smoke", "pilot"))
    mode = parser.parse_args().correlation_map
    if mode:
        run_map(mode == "smoke")
    else:
        main()
