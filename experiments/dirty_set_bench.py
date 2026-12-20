"""From the repository root use PYTHONPATH=src and --smoke or --registered."""

import argparse
import json
import platform
from pathlib import Path
from statistics import median
from tempfile import NamedTemporaryFile
from time import perf_counter_ns

import numpy as np

from simtheory import fast, ledger
from simtheory.contracts import lattice_gas as lg
from simtheory.incremental_root import Grid, IncrementalRoot, Mask, _snapshot


def stream(cells: Grid, bits: Grid, toggles: bool) -> Grid:
    """Accumulate either the channel changes or the ordinary output byte."""
    post = fast._TABLE[bits, cells]
    out = cells & (lg.CHANNEL_MASK if toggles else lg.OBSTACLE)
    for i, (dq, dr) in enumerate(lg.OFFSETS):
        # Each channel arrives exactly once. XOR into a clear bit also sets it.
        out ^= np.roll(post & np.uint8(1 << i), (dr, dq), (0, 1))
    return out


def step_dirty(cells: Grid, bits: Grid) -> tuple[Grid, Mask]:
    """Return the new grid and a row-major Boolean grid of changed cells."""
    delta = stream(cells, bits, True)
    dirty = delta != 0
    return cells ^ delta, dirty


class ReportTree(IncrementalRoot):
    """Benchmark adapter for trusted masks. Discard after any failed check."""

    def reported(self, old: Grid, new: Grid, dirty: Mask) -> bytes:
        if old.shape != self._shape or new.shape != self._shape:
            raise ValueError("grid shape changed")
        if dirty.shape != self._shape or dirty.dtype != np.bool_:
            raise ValueError("invalid dirty mask")
        if _snapshot(old) != self._data:
            raise ValueError("stale state")
        self._apply(_snapshot(new), dirty.ravel())
        return self.root


def reference(a: Grid) -> bytes:
    h, w = a.shape
    return ledger.state_root(ledger.World(w, h, bytearray(a.tobytes())))


def control(old, new, dirty, expected):
    indices = np.flatnonzero(dirty)
    if not indices.size:
        raise RuntimeError("no change to omit")
    index = int(indices[0])
    broken = dirty.copy()
    broken.flat[index] = False
    good = ReportTree(old).reported(old, new, dirty)
    bad = ReportTree(old).reported(old, new, broken)
    if good != expected or bad == expected:
        raise RuntimeError("omission control failed")
    return dict(index=index, intact=good.hex(), omitted=bad.hex())


def pair(trees, frame, first, label):
    old, bits, expected, mask, root = frame
    ns = [0, 0]
    results = []
    for path in (first, 1 - first):
        tree = trees[path]
        start = perf_counter_ns()
        if path == 0:
            new, dirty = step_dirty(old, bits)
            actual = tree.reported(old, new, dirty)
        else:
            new = stream(old, bits, False)
            actual = tree.update(old, new)
        ns[path] = perf_counter_ns() - start
        results.append((new, actual))
    if not np.array_equal(dirty, mask):
        raise RuntimeError(f"{label} dirty mismatch at {np.flatnonzero(dirty != mask)[0]}")
    for new, actual in results:
        if not np.array_equal(new, expected) or actual != root:
            raise RuntimeError(f"{label} state or root mismatch")
    return ns


def summarize(rows):
    totals = [[sum(column) for column in zip(*run)] for run in rows]
    report, scan = map(median, zip(*totals))
    diffs = sorted(a - b for a, b in totals)
    interval = [diffs[2], diffs[9]] if len(rows) == 12 else None
    return dict(totals_ns=totals, median_ns=[report, scan], interval_ns=interval,
                faster=None if interval is None else report < scan and interval[1] < 0)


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
        mask = cells != new
        changed.append(int(mask.sum()))
        frames.append((cells, bits, new, mask, reference(new)))
        cells = new
    if counts is not None and changed != counts:
        raise RuntimeError(f"{name} input mismatch {changed}")

    def fresh():
        trees = ReportTree(frames[0][0]), IncrementalRoot(frames[0][0])
        if any(tree.root != initial for tree in trees):
            raise RuntimeError(f"{name} initial root mismatch")
        return trees

    pair(fresh(), frames[0], 0, name + " warm")
    old, bits, _, _, expected = frames[0]
    omission = control(old, *step_dirty(old, bits), expected)
    rows = []
    for rep in range(repeats):
        trees = fresh()
        times = []
        for tick, frame in enumerate(frames):
            label = f"{name} repeat={rep} tick={tick}"
            times.append(pair(trees, frame, (tick + rep) % 2, label))
        rows.append(times)
        del trees
    return dict(changed=changed, initial=initial.hex(), roots=[f[-1].hex() for f in frames],
                control=omission, pairs_checked=ticks * repeats, ns=rows, **summarize(rows))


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
    prior = {}
    if registered:
        prior = json.loads((runs / "incremental_root_default.json").read_text())
    report: dict = dict(mode=mode, side=n, ticks=ticks, repeats=repeats, seed=19,
                  sparse_retention=0.01, columns=["report", "scan"],
                  python=platform.python_version(), numpy=np.__version__, system=platform.platform())
    for name in ("dense", "sparse"):
        counts = prior[name]["changed"] if registered else None
        report[name] = run(name, n, ticks, repeats, counts)
    report["passed"] = report["sparse"]["faster"]
    path = runs / f"2026-12-20_dirty_set_{mode}.json"
    with NamedTemporaryFile("w", dir=runs, delete=False, encoding="utf-8") as out:
        json.dump(report, out, indent=2)
        out.write("\n")
    Path(out.name).replace(path)
    print(path, report["passed"] if registered else "unscored")


if __name__ == "__main__":
    main()
