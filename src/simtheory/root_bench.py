"""Shared helpers for the state-root benchmarks (dirty_set_bench, sparse_root_bench)."""

from statistics import median
from typing import cast

import numpy as np

from simtheory import fast, ledger
from simtheory.contracts import lattice_gas as lg
from simtheory.incremental_root import Grid, Mask


def stream(cells: Grid, bits: Grid, toggles: bool) -> Grid:
    """Accumulate either the channel changes or the ordinary output byte."""
    post = fast._TABLE[bits, cells]
    out = cells & (lg.CHANNEL_MASK if toggles else lg.OBSTACLE)
    for i, (dq, dr) in enumerate(lg.OFFSETS):
        # Each channel arrives exactly once. XOR into a clear bit also sets it.
        out ^= np.roll(post & np.uint8(1 << i), (dr, dq), (0, 1))
    return cast(Grid, out)


def step_dirty(cells: Grid, bits: Grid) -> tuple[Grid, Mask]:
    """Return the new grid and a row-major Boolean grid of changed cells."""
    delta = stream(cells, bits, True)
    dirty = delta != 0
    return cells ^ delta, dirty


def reference(a: Grid) -> bytes:
    h, w = a.shape
    return ledger.state_root(ledger.World(w, h, bytearray(a.tobytes())))


def summarize(rows):
    totals = [[sum(column) for column in zip(*run)] for run in rows]
    report, scan = map(median, zip(*totals))
    diffs = sorted(a - b for a, b in totals)
    interval = [diffs[2], diffs[9]] if len(rows) == 12 else None
    return dict(totals_ns=totals, median_ns=[report, scan], interval_ns=interval,
                faster=None if interval is None else report < scan and interval[1] < 0)
