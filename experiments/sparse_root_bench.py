"""Run from the repository root with PYTHONPATH=src. Push registration first."""

import argparse
import json
import platform
from fractions import Fraction
from pathlib import Path
from statistics import median
from tempfile import NamedTemporaryFile
from time import perf_counter_ns

import hashlib
import subprocess
from functools import cache
from types import ModuleType

import numpy as np

from simtheory import fast
from simtheory.incremental_root import IncrementalRoot
from simtheory.root_bench import reference, step_dirty, stream, summarize

# Frozen v1 baseline: the incremental root as it was on main at 4df834e, read from git
# (AGENTS.md "Replace, don't pile up"; listed in docs/ARCHIVE.md). The registered run of
# 2026-12-20 used a byte-identical copy (experiments/_root_v1.py, since removed).
V1_COMMIT = "4df834e3325c83b444f16a06d3c370119848b2b9"
V1_PATH = "src/simtheory/incremental_root.py"
V1_SHA256 = "b06dafccf0441689746e8c7c16d9277d87e40bb5093bc983c3ecace5974dfee8"


@cache
def v1_class():
    root = Path(__file__).resolve().parent.parent
    source = subprocess.run(["git", "show", f"{V1_COMMIT}:{V1_PATH}"], cwd=root,
                            check=True, capture_output=True).stdout
    if hashlib.sha256(source).hexdigest() != V1_SHA256:
        raise RuntimeError("v1 baseline source does not match its pinned SHA-256")
    module = ModuleType("incremental_root_v1")
    exec(compile(source, f"{V1_COMMIT}:{V1_PATH}", "exec"), vars(module))
    return module.IncrementalRoot


def indices(mask):
    return np.flatnonzero(mask).astype(np.int64, copy=False)


def pair(trees, frame, first, label):
    old, bits, expected, mask, root = frame
    ns = [0, 0]
    results = []
    for path in (first, 1 - first):
        tree = trees[path]
        start = perf_counter_ns()
        if path == 0:
            new, dirty = step_dirty(old, bits)
            changed = indices(dirty)
            actual = tree.update_indices(new, changed)
        else:
            new = stream(old, bits, False)
            actual = tree.update(old, new)
        ns[path] = perf_counter_ns() - start
        results.append((new, actual))
    if dirty.dtype != np.bool_ or not np.array_equal(dirty, mask):
        raise RuntimeError(f"{label} dirty mismatch")
    if not np.array_equal(changed, np.flatnonzero(mask)):
        raise RuntimeError(f"{label} index mismatch")
    for new, actual in results:
        if not np.array_equal(new, expected) or actual != root:
            raise RuntimeError(f"{label} state or root mismatch")
    return ns


def score(rows):
    result = summarize(rows)
    if len(rows) != 12:
        return result
    totals = result["totals_ns"]
    ratio = median(Fraction(b, a) for a, b in totals)
    margin = sorted(20*a - 21*b for a, b in totals)
    a, b = result["median_ns"]
    return dict(**result, median_speedup=float(ratio),
                in_range=Fraction(101, 100) <= ratio <= Fraction(115, 100),
                margin_20a_minus_21b_ns=[margin[2], margin[9]],
                within_5pct=20*a <= 21*b and margin[9] <= 0)


def run(name, n, ticks, repeats, counts):
    rng = np.random.default_rng(19)
    cells = rng.integers(64, size=(n, n), dtype=np.uint8)
    if name == "sparse":
        cells[rng.random(cells.shape) >= 0.01] = 0
    initial = reference(cells)
    frames = []
    changed = []
    for _ in range(ticks):
        bits = rng.integers(2, size=cells.shape, dtype=np.uint8)
        cells.flags.writeable = bits.flags.writeable = False
        new = fast.step(cells, bits)[0]
        new.flags.writeable = False
        mask = cells != new
        changed.append(int(mask.sum()))
        frames.append((cells, bits, new, mask, reference(new)))
        cells = new
    if counts is not None and changed != counts:
        raise RuntimeError(f"{name} input mismatch {changed}")

    old, bits, _, mask, expected = frames[0]

    def fresh(cls):
        tree = cls(old)
        if tree.root != initial:
            raise RuntimeError(f"{name} initial root mismatch")
        return tree

    pair((fresh(IncrementalRoot), fresh(v1_class())), frames[0], 0, name + " warm")
    new, dirty = step_dirty(old, bits)
    idx = indices(dirty)
    if not idx.size or not np.array_equal(idx, np.flatnonzero(mask)):
        raise RuntimeError("invalid omission input")
    good = fresh(IncrementalRoot).update_indices(new, idx)
    bad = fresh(IncrementalRoot).update_indices(new, idx[1:])
    if good != expected or bad == expected:
        raise RuntimeError("omission control failed")
    control = dict(index=int(idx[0]), intact=good.hex(), omitted=bad.hex())

    rows = []
    for rep in range(repeats):
        trees = fresh(IncrementalRoot), fresh(v1_class())
        times = []
        for tick, frame in enumerate(frames):
            label = f"{name} repeat={rep} tick={tick}"
            times.append(pair(trees, frame, (tick + rep) % 2, label))
        rows.append(times)
        del trees
    return dict(changed=changed, initial=initial.hex(), roots=[f[-1].hex() for f in frames],
                control=control, pairs_checked=ticks * repeats, ns=rows, **score(rows))


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    for mode in ("smoke", "registered"):
        modes.add_argument("--" + mode, dest="mode", action="store_const", const=mode)
    mode = parser.parse_args().mode
    registered = mode == "registered"
    n, ticks, repeats = (256, 16, 12) if registered else (24, 2, 2)
    runs = Path("runs")
    runs.mkdir(exist_ok=True)
    if registered:
        prior = json.loads((runs / "incremental_root_default.json").read_text())
    report = dict(mode=mode, side=n, ticks=ticks, repeats=repeats, seed=19,
                  sparse_retention=0.01, columns=["indices", "v1_scan"], passed=None,
                  python=platform.python_version(), numpy=np.__version__, system=platform.platform())
    for name, total in (("dense", 1032198), ("sparse", 60642)):
        counts = prior[name]["changed"] if registered else None
        if registered and (len(counts) != ticks or sum(counts) != total):
            raise RuntimeError(f"{name} invalid reference trace")
        report[name] = run(name, n, ticks, repeats, counts)
    if registered:
        sparse = report["sparse"]
        report["passed"] = sparse["faster"] and sparse["in_range"] and report["dense"]["within_5pct"]
    path = runs / f"2026-12-20_sparse_root_{mode}.json"
    with NamedTemporaryFile("w", dir=runs, delete=False, encoding="utf-8") as out:
        json.dump(report, out, indent=2)
        out.write("\n")
    Path(out.name).replace(path)
    print(path, report["passed"] if registered else "unscored")


if __name__ == "__main__":
    main()
