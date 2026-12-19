"""Run from repository root with PYTHONPATH=src."""

import argparse
import json
import platform
from collections.abc import Callable
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from typing import TypeVar

import numpy as np

from simtheory import fast, ledger
from simtheory.fast_root import state_root_fast
from simtheory.incremental_root import Grid, IncrementalRoot

T = TypeVar("T")


def timed(fn: Callable[[], T]) -> tuple[int, T]:
    start = perf_counter_ns()
    result = fn()
    return perf_counter_ns() - start, result


def reference(a: Grid) -> bytes:
    h, w = a.shape
    return ledger.state_root(ledger.World(w, h, bytearray(a.tobytes())))


def verify(label: str, expected: bytes, *roots: bytes) -> None:
    if any(root != expected for root in roots):
        raise RuntimeError(f"root mismatch at {label}")


def run(n: int, count: int, sparse: bool) -> dict[str, object]:
    rng = np.random.default_rng(19)
    cells = rng.integers(64, size=(n, n), dtype=np.uint8)
    if sparse:
        cells[rng.random(cells.shape) >= 0.01] = 0
    initial = reference(cells)
    single = IncrementalRoot(cells)
    joint = IncrementalRoot(cells)
    verify("initial", initial, single.root, joint.root)
    rows = []
    changes = []
    for i in range(count):
        bits = rng.integers(2, size=cells.shape, dtype=np.uint8)

        def step(a: Grid = cells, b: Grid = bits) -> Grid:
            return fast.step(a, b)[0]

        def combined(tree: IncrementalRoot = joint, a: Grid = cells,
                     advance: Callable[[], Grid] = step) -> bytes:
            return tree.update(a, advance())

        if i == 0:
            warm = IncrementalRoot(cells)
            other = IncrementalRoot(cells)
            verify("warm initial", initial, warm.root, other.root)
            trial = step()
            verify("warm", reference(trial), combined(warm), state_root_fast(trial),
                   other.update(cells, trial))
            del warm, other, trial
        if i % 2:
            ct, both = timed(combined)
            st, nxt = timed(step)
        else:
            st, nxt = timed(step)
            ct, both = timed(combined)

        def full(a: Grid = nxt) -> bytes:
            return state_root_fast(a)

        def update(a: Grid = cells, b: Grid = nxt) -> bytes:
            return single.update(a, b)

        if i % 2:
            ut, updated = timed(update)
            ft, rebuilt = timed(full)
        else:
            ft, rebuilt = timed(full)
            ut, updated = timed(update)
        verify(f"sparse={sparse} tick={i}", reference(nxt), both, updated, rebuilt)
        rows.append([ft, ut, st, ct])
        changes.append(int(np.count_nonzero(cells != nxt)))
        cells = nxt
    return dict(ns=rows, changed=changes, changed_fraction=sum(changes) / (count * n * n),
                speedup=median(f / u for f, u, _, _ in rows),
                extra_steps=median(c / s - 1 for _, _, s, c in rows))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    quick = parser.parse_args().quick
    mode = "quick" if quick else "default"
    n, count = (24, 2) if quick else (256, 16)
    dense = run(n, count, False)
    sparse = run(n, count, True)
    report = dict(mode=mode, side=n, seed=19, sparse_retention=0.01,
                  python=platform.python_version(), numpy=np.__version__,
                  system=platform.platform(), columns=["full", "update", "step", "combined"],
                  dense=dense, sparse=sparse)
    path = Path(f"runs/incremental_root_{mode}.json")
    path.parent.mkdir(exist_ok=True)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(report) + "\n", encoding="utf-8")
    temp.replace(path)
    print(path)
    for name, result in (("dense", dense), ("sparse", sparse)):
        print(name, result["speedup"], result["extra_steps"])


if __name__ == "__main__":
    main()
