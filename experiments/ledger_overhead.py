"""FHP-I ledger overhead. Run with PYTHONPATH=src python experiments/ledger_overhead.py [--quick]."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from collections.abc import Callable
from importlib import import_module
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from typing import Any, NamedTuple

import numpy as np
from numpy.typing import NDArray

from simtheory import fast
from simtheory import ledger as L

# Resolve the same sibling for both script and package entry points.
_prf = import_module(".tiebit_prf", __package__) if __package__ else import_module("tiebit_prf")
prf_bits: Callable[[int, int, int, int], NDArray[np.uint8]] = _prf.prf_bits

SEED = bytes(32)
KEY = int.from_bytes(hashlib.blake2b(SEED, digest_size=8, person=b"st-tiekey").digest(), "little")
ORDERS = ("ABDC", "BCAD", "CDBA", "DACB", "ABCD")
ARMS = "ABCD"
DEFAULT = (256, 100, 5)
QUICK = (24, 19, 2)


class Sample(NamedTuple):
    ns: int
    final: bytes
    roots: dict[int, bytes]


def replay(initial: NDArray[np.uint8], ticks: int, arm: str) -> Sample:
    cells = initial.copy()
    n = len(cells)
    roots: dict[int, bytes] = {}
    start = perf_counter_ns()
    for t in range(ticks):
        if arm == "A":
            bits = prf_bits(KEY, t, n, n)
        else:
            bits, _ = fast.tie_bits_lazy(SEED, t, cells)
        cells, _ = fast.step(cells, bits)
        h = t + 1
        if arm == "C" or (arm == "D" and h % 16 == 0):
            roots[h] = L.state_root(L.World(n, n, bytearray(cells.tobytes())))
    ns = perf_counter_ns() - start
    return Sample(ns, cells.tobytes(), roots)


def verify(genesis: L.World, ticks: int, samples: dict[str, list[Sample]]) -> dict[str, str]:
    """Independent scalar replay. Check even the last partial interval outside timing."""
    world = genesis.copy()
    expected: dict[int, bytes] = {}
    for t in range(ticks):
        _, world, _ = L.step(world, SEED, t)
        expected[t + 1] = L.state_root(world)
    sparse = {h: expected[h] for h in range(16, ticks + 1, 16)}
    schedule = {"A": {}, "B": {}, "C": expected, "D": sparse}
    finals: dict[str, str] = {}
    for arm in ARMS:
        for i, sample in enumerate(samples[arm], 1):
            if sample.roots != schedule[arm]:
                raise ValueError(f"{arm} round {i} has incorrect commitments")
            if arm == "A":
                continue
            if sample.final != world.cells:
                raise ValueError(f"{arm} round {i} has incorrect final bytes")
            root = L.state_root(L.World(world.width, world.height, bytearray(sample.final)))
            if root != expected[ticks]:
                raise ValueError(f"{arm} round {i} has incorrect final root")
            finals[arm] = root.hex()
    return finals


def benchmark(n: int, ticks: int, repeats: int, mode: str) -> dict[str, Any]:
    genesis = L.genesis_world(SEED, n, n, 1, 4)
    initial = np.frombuffer(genesis.cells, dtype=np.uint8).reshape(n, n)
    for arm in ARMS:
        replay(initial, min(ticks, 16), arm)
    orders = [ORDERS[i % len(ORDERS)] for i in range(repeats)]
    samples: dict[str, list[Sample]] = {arm: [] for arm in ARMS}
    for order in orders:
        for arm in order:
            samples[arm].append(replay(initial, ticks, arm))

    finals = verify(genesis, ticks, samples)
    rows: dict[str, dict[str, Any]] = {}
    med: dict[str, float] = {}
    scale = ticks * 1_000_000
    for arm, group in samples.items():
        ns = [s.ns for s in group]
        med[arm] = median(ns) / scale
        rows[arm] = {
            "elapsed_ns": ns,
            "commit_heights": list(group[0].roots),
            "median_ms_tick": med[arm],
            "min_ms_tick": min(ns) / scale,
            "max_ms_tick": max(ns) / scale,
        }
    return {
        "schema": "ledger_overhead.v1",
        "mode": mode, "size": n, "ticks": ticks, "repeats": repeats,
        "seed_hex": SEED.hex(), "orders": orders, "warmup_ticks": min(ticks, 16),
        "python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform(),
        "arms": rows,
        "added_pct": {x + "_over_" + y: 100 * (med[x] / med[y] - 1) for x, y in ("BA", "CB", "DB")},
        "checks": {"bytes_equal": True, "scheduled_roots_match": True, "final_roots": finals},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, help="square side (256)")
    parser.add_argument("--ticks", type=int, help="transitions per replay (100)")
    parser.add_argument("--repeats", type=int, help="rounds (5)")
    parser.add_argument("--quick", action="store_true", help="fixed CI run, 24 x 24, 19 ticks, 2 rounds")
    args = parser.parse_args()
    custom = any(v is not None for v in (args.size, args.ticks, args.repeats))
    if args.quick and custom:
        parser.error("--quick is a fixed preset and takes no overrides")
    n, ticks, repeats = QUICK if args.quick else DEFAULT
    if custom:
        n = args.size if args.size is not None else n
        ticks = args.ticks if args.ticks is not None else ticks
        repeats = args.repeats if args.repeats is not None else repeats
    if not 4 <= n <= L.MAX_SIDE or not 1 <= ticks <= L.U64_MAX or repeats < 1:
        parser.error("require side 4..65536, ticks 1..2^64-1 and positive repeats")
    mode = "quick" if args.quick else "custom" if custom else "default"
    result = benchmark(n, ticks, repeats, mode)
    path = Path("runs") / f"ledger_overhead_{mode}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"{mode} | {n} x {n} | {ticks} ticks | {repeats} repeats | ms/tick")
    print("| arm | timed roots/replay | median | min | max |")
    print("|---|---:|---:|---:|---:|")
    for arm, row in result["arms"].items():
        print(f"| {arm} | {len(row['commit_heights'])} | {row['median_ms_tick']:.6f} | "
              f"{row['min_ms_tick']:.6f} | {row['max_ms_tick']:.6f} |")
    for name, pct in result["added_pct"].items():
        print(f"{name} {pct:+.2f}%")
    print("Verified B/C/D against scalar replay. Final root", result["checks"]["final_roots"]["B"])
    print("Wrote", path)


if __name__ == "__main__":
    main()
