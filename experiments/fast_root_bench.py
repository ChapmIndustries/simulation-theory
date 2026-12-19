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
from numpy.typing import NDArray

from simtheory import fast, ledger
from simtheory.fast_root import state_root_fast

Grid = NDArray[np.uint8]
T = TypeVar("T")


def timed(fn: Callable[[], T]) -> tuple[int, T]:
    start = perf_counter_ns()
    result = fn()
    return perf_counter_ns() - start, result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    quick = parser.parse_args().quick
    mode = "quick" if quick else "default"
    n, count = (24, 2) if quick else (256, 16)
    rng = np.random.default_rng(19)
    cells = rng.integers(64, size=(n, n), dtype=np.uint8)
    rows = []
    for i in range(count):
        bits = rng.integers(2, size=cells.shape, dtype=np.uint8)

        def step(a: Grid = cells, b: Grid = bits) -> Grid:
            return fast.step(a, b)[0]

        def combined(run: Callable[[], Grid] = step) -> bytes:
            return state_root_fast(run())

        if not i:
            step()
            combined()
        if i % 2:
            ct, actual = timed(combined)
            st, cells = timed(step)
        else:
            st, cells = timed(step)
            ct, actual = timed(combined)
        world = ledger.World(n, n, bytearray(cells.tobytes()))

        def reference(w: ledger.World = world) -> bytes:
            return ledger.state_root(w)

        def candidate(a: Grid = cells) -> bytes:
            return state_root_fast(a)

        if not i:
            reference()
            candidate()
        if i % 2:
            ft, root = timed(candidate)
            rt, expected = timed(reference)
        else:
            rt, expected = timed(reference)
            ft, root = timed(candidate)
        if actual != expected or root != expected:
            raise RuntimeError(f"root mismatch at {i}")
        rows.append([rt, ft, st, ct])
    speed = median(r / f for r, f, _, _ in rows)
    extra = median(c / s - 1 for _, _, s, c in rows)
    report = dict(mode=mode, side=n, python=platform.python_version(), numpy=np.__version__,
                  system=platform.platform(), columns=["reference", "fast", "step", "combined"],
                  ns=rows, speedup=speed, extra_steps=extra)
    path = Path(f"runs/fast_root_{mode}.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report) + "\n", encoding="utf-8")
    print(path, speed, extra)


if __name__ == "__main__":
    main()
