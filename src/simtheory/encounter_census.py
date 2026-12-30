"""Passive RM-16 comparison of two graph histories on identical fine frames.

The strict stream is the law's own recorded graph (radius and bond order).
For the sensitivity analysis only, seed strict edges at t=0. New edges need
32 elapsed increments with both endpoints and every intervening observation
strictly below the on radius. Confirm at t_entry+32 with no backdating.
Keep a confirmed edge through equality at the off radius. Use radial tests
alone after seeding: weakly ordered contacts can now join a component and
even move a water or HO2 into 'other'. The difference therefore includes
the order criterion as well as hysteresis and persistence. No ledger write.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from simtheory import ho2_episodes as ho2
from simtheory import rm9_trace as tr
from simtheory import water_census as wc
from simtheory.bond_events import Elements, Graph
from simtheory.contracts.reactive_bend import PARAM, Q, Edge

ON = tuple(row[3] for row in PARAM)  # HH, HO, OO in hundredths of an angstrom
OFF = (135, 160, 200)
DWELL = 32
BOX = 24 * Q
PACKET = np.dtype([("t", "<i4"), ("x", "<i8", (384, 3)), ("u", "<i8", (384, 3))])
Chunk = NDArray[np.int64]
Zones = tuple[set[Edge], set[Edge]]


def _near(a: Chunk, b: Chunk) -> Chunk:
    d = np.abs(a - b)
    return np.minimum(d, BOX - d)


def zones(x: Chunk, species: Elements) -> Iterator[Zones]:
    """Per-frame (r < on, r <= off), with exact refinement at either cut.

    Cull pairs by their first positions and each atom's maximum displacement
    in this chunk, using the periodic triangle inequality axis by axis.
    No ballistic, sampling cadence or velocity assumption enters the bound.
    """
    if x.ndim != 3 or x.shape[1:] != (len(species), 3) or np.any(x < 0) or np.any(x >= BOX):
        raise ValueError("coordinates")
    i, j = np.triu_indices(len(species), 1)
    skin = _near(x, x[0]).max(axis=0)
    possible = (_near(x[0, i], x[0, j]) <= 2 * Q + skin[i] + skin[j]).all(axis=1)
    i, j = i[possible], j[possible]
    edges = list(zip(i.tolist(), j.tolist(), strict=True))
    sp = np.asarray(species)
    kind = sp[i] + sp[j]
    d = _near(x[:, i], x[:, j])
    # 3 * (12 * 2**20 + 1)**2 * 10000 < 2**63. Exact native squares
    # would overflow. Bound the scaled squared distances from both sides.
    scale = Q >> 12
    low = d >> 12
    lo = (low**2).sum(axis=2) * 10000
    hi = ((low + 1) ** 2).sum(axis=2) * 10000
    on, off = (np.asarray(cut)[kind] * scale for cut in (ON, OFF))
    enter, keep = lo < on**2, lo <= off**2
    refine = (enter & (hi >= on**2)) | (keep & (hi > off**2))
    for t, k in zip(*np.nonzero(refine), strict=True):
        r2 = 10000 * sum(v * v for v in d[t, k].tolist())
        enter[t, k] = r2 < (ON[kind[k]] * Q) ** 2
        keep[t, k] = r2 <= (OFF[kind[k]] * Q) ** 2
    for a, b in zip(enter, keep, strict=True):
        yield {edges[k] for k in a.nonzero()[0].tolist()}, {edges[k] for k in b.nonzero()[0].tolist()}


def filter_edges(initial: Graph, stream: Iterator[Zones]) -> Iterator[tr.Sample]:
    """Sparse changes, one causal update per fine time (no redraw duplicates)."""
    active = set(initial)
    pending: dict[Edge, int] = {}
    for t, (enter, keep) in enumerate(stream):
        if t == 0:
            if not active <= enter:
                raise ValueError("strict seed outside on radius")
            yield 0, initial
        pending = {e: pending.get(e, t) for e in enter - active}
        new = (active & keep) | {e for e, start in pending.items() if t - start >= DWELL}
        if new != active:
            yield t, tuple(sorted(new))
            active = new


def _stream(folder: Path, species: Elements, end: int, period: int) -> Iterator[Zones]:
    size = end + 1 + (end - 1) // period
    movie = np.memmap(folder / "frames", dtype=PACKET, mode="r", shape=(size,))
    times = np.arange(end + 1)
    index = times + np.maximum(0, times - 1) // period
    extra = index[period:end:period]
    if (
        not np.array_equal(movie["t"][index], times)
        or not np.array_equal(movie["t"][extra + 1], -times[period:end:period])
        or not np.array_equal(movie["x"][extra + 1], movie["x"][extra])
    ):
        raise ValueError("frame order or moved redraw")
    for start in range(0, end + 1, 64):
        yield from zones(movie["x"][index[start : start + 64]], species)


def buffered(folder: Path, species: Elements, initial: Graph, end: int, period: int) -> list[tr.Sample]:
    """Read an RM-14 binary movie prefix ending on the pre-redraw frame."""
    if end <= 0 or period <= 0 or len(species) != 384:
        raise ValueError("invalid movie parameters")
    return list(filter_edges(initial, _stream(folder, species, end, period)))


SUMMARY_HEADER = tr.line(
    "run",
    "method",
    "end",
    "stride",
    "nLate",
    *("late_" + name for name in wc.LABELS),
    "late_W15",
    "late_W64",
    "late_W274",
    "late_WinitialH2",
    *("final_" + name for name in wc.LABELS),
    "HO2_initial",
    "HO2_entries",
    "HO2_losses",
    "HO2_returns",
    "HO2_splitsH_O2",
    "HO2_splitReturns",
)
SAMPLE_HEADER = tr.line("run", "method", "phase", *wc.LABELS)


def summarize(
    label: str, method: str, species: Elements, rows: Sequence[tr.Sample], end: int, stride: int
) -> tuple[str, str]:
    """Late sums use end/2 < t <= end. Spell statistics cover the full record."""
    spells = ho2.spells(species, rows, end)
    splits = [s for s in spells if s.loss and s.loss.reaction == "HO2->H+O2"]
    initial_h = {i for pair in ho2.components(species, rows[0][1])["H2"] for i in pair}
    h, o = species.count(0), species.count(1)
    samples: list[str] = []
    totals = [0] * (len(wc.LABELS) + 4)
    n = 0
    counts: wc.Counts = ()
    for k, (start, graph) in enumerate(rows):
        counts, waters, _ = wc.census(species, graph)
        if not wc.balanced(counts, h, o):
            raise ValueError("inventory")
        last = rows[k + 1][0] - 1 if k + 1 < len(rows) else end
        samples.extend(tr.line(label, method, t, *counts) for t in range(-(-start // 128) * 128, last + 1, 128))
        weight = max(0, last // stride - max(end // 2, start - 1) // stride)
        n += weight
        by_id = [sum(w[0] == target for w in waters) for target in (15, 64, 274)]
        tagged = sum(a in initial_h or b in initial_h for _, a, b in waters)
        for j, value in enumerate((*counts, *by_id, tagged)):
            totals[j] += weight * value
    if n != end // stride - (end // 2) // stride or totals[6] != sum(
        max(0, (s.stop - 1) // stride - max(end // 2, s.start - 1) // stride) for s in spells
    ):
        raise ValueError("sample count or HO2 occupancy")
    summary = tr.line(
        label,
        method,
        end,
        stride,
        n,
        *totals,
        *counts,
        sum(s.start == 0 for s in spells),
        sum(s.start > 0 for s in spells),
        sum(s.loss is not None for s in spells),
        sum(s.gap is not None for s in spells),
        len(splits),
        sum(s.gap is not None for s in splits),
    )
    return summary, "".join(samples)


def compare(folder: Path, species: Elements, end: int, period: int, label: str) -> tuple[str, str]:
    """Return summary and 128-phase sample TSV bodies from an audited movie."""
    if end not in (8192, 16384):
        raise ValueError("expected RM-14 or RM-13 horizon")
    strict: list[tr.Sample] = []
    with (folder / "graphs").open("rb") as src:
        for line in src:
            t, graph = json.loads(line)
            if t > end:
                break
            strict.append((t, tuple((i, j) for i, j in graph)))
    stride = 128 if end == 16384 else 1
    a, b = summarize(label, "strict", species, strict, end, stride)
    other = buffered(folder, species, strict[0][1], end, period)
    c, d = summarize(label, "buffered", species, other, end, stride)
    return a + c, b + d
