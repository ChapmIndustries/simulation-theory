"""How much of a faithful NumPy tick is saved by hashing tie bits only for head-on pair states?

Ruleset unchanged (bit-exact, tests/test_fast.py). Suggested by ChatGPT's review of PR #10/#11
(2026-12-12): evaluate the collision class before computing the tie hash.
Usage: python experiments/lazy_tiebits.py
"""

from __future__ import annotations

import time

import numpy as np

from simtheory import fast
from simtheory import ledger as L

SEED = L.H(b"lazy-tie-seed", b"v1")


def main() -> None:
    for n in (128, 256):
        arr = np.frombuffer(bytes(L.genesis_world(SEED, n, n, 1, 4).cells), dtype=np.uint8).reshape(n, n).copy()
        for t in range(20):  # thermalise a little
            arr, _ = fast.step(arr, fast.tie_bits_lazy(SEED, t, arr)[0])
        ticks = 5
        t0 = time.perf_counter()
        a = arr.copy()
        for t in range(ticks):
            a, _ = fast.step(a, fast.tie_bits(SEED, 100 + t, n, n))
        full = (time.perf_counter() - t0) / ticks
        t0 = time.perf_counter()
        b = arr.copy()
        hashes = 0
        for t in range(ticks):
            bits, h = fast.tie_bits_lazy(SEED, 100 + t, b)
            hashes += h
            b, _ = fast.step(b, bits)
        lazy = (time.perf_counter() - t0) / ticks
        assert a.tobytes() == b.tobytes()
        frac = hashes / (ticks * n * n)
        print(f"| {n}x{n} | {full * 1e3:.1f} ms | {lazy * 1e3:.1f} ms | {full / lazy:.1f}x | {frac:.2%} |")
    d = 0.25
    print(f"\nTheory: fraction of cells in a head-on pair state at density {d} = 3 d^2 (1-d)^4 = "
          f"{3 * d * d * (1 - d) ** 4:.2%}")


if __name__ == "__main__":
    print("| box | faithful tick, all tie hashes | faithful tick, lazy tie hashes | speed-up | cells hashed |")
    print("|---|---|---|---|---|")
    main()
