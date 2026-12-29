"""Reconstruct strict graphs from every RM-9 edit, and separate short returns.

Run as python -m simtheory.rm9_trace work after both 'old' simulations.
Only the historical trajectory is analyzed. No feedback to dynamics.
"""

from __future__ import annotations

import json
import sys
from bisect import bisect_right
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from hashlib import sha256
from math import exp, log, sqrt
from pathlib import Path

from simtheory import water_census as wc
from simtheory.bond_events import Elements, Event, Graph, classify, edges_text
from simtheory.contracts.reactive_bend import Edge

PREFIX = "runs/2026-12-29_rm9_"
HOLD, END = 28672, 655360
DT = sqrt((1.66053906660e-17 / 1.602176634e-19) / 16384) / 1000
RATE_PS = (END - HOLD) * DT
WINDOWS = (16, 64, 256)
Key = tuple[str, str]
Sample = tuple[int, Graph]


def check(ok: bool) -> None:
    if not ok:
        raise ValueError("inconsistent trace")


def line(*cells: object) -> str:
    return "\t".join(map(str, cells)) + "\n"


def data(side: str) -> tuple[Elements, dict[int, Graph]]:
    raw = Path(PREFIX + "receipts.json").read_bytes()
    check(sha256(raw).hexdigest() == "0a4fa5bc5b60e15b5c886f977e3117fa193b5ce8e1a8526686669cb264114138")
    movie = Path(PREFIX + side + ".json").read_bytes()
    check(sha256(movie).hexdigest() == json.loads(raw)[side]["movie_sha256"])
    doc = json.loads(movie)
    snapshots: dict[int, Graph] = {}
    for frame in doc["overview"] + doc["detail"]:
        g = tuple(sorted((i, j) for i, j in frame["bonds"]))
        check(snapshots.setdefault(frame["t"], g) == g)
    return tuple(doc["species"]), snapshots


def changes(source: Path) -> Iterator[Sample]:
    t = -1
    graph: set[Edge] = set()
    with source.open("rb") as f:
        for raw in f:
            r = json.loads(raw)
            check((t == -1 and r["t"] == 0) or 0 <= t < r["t"] <= END)
            t = r["t"]
            add = {(i, j) for i, j in r["made"]}
            drop = {(i, j) for i, j in r["lost"]}
            check(len(add) + len(drop) == len(r["made"]) + len(r["lost"]) > 0)
            check(not add & graph and drop <= graph and all(0 <= i < j < 384 for i, j in add))
            graph.difference_update(drop)
            graph.update(add)
            yield t, tuple(sorted(graph))


class Timeline:
    """Sparse graph history. Query the last changed state at or before tick t."""

    def __init__(self, rows: Iterable[Sample]):
        self.ticks: list[int] = []
        self.graphs: list[Graph] = []
        for t, g in rows:
            if self.ticks:
                check(t > self.ticks[-1])
            self.ticks.append(t)
            self.graphs.append(g)
        check(bool(self.ticks))

    def at(self, t: int) -> Graph:
        check(self.ticks[0] <= t <= END)
        return self.graphs[bisect_right(self.ticks, t) - 1]


def hold_graphs(root: Path, side: str) -> Timeline:
    path = root / ("old-" + side)
    check(json.loads((path / "blocks").read_bytes().splitlines()[-1])["tick"] == END)
    return Timeline([(HOLD, data(side)[1][HOLD]), *((t, g) for t, g in changes(path / "graphs") if t > HOLD)])


@dataclass
class Burst:
    start: int
    end: int
    ids: set[int]
    initial: set[Edge]
    final: set[Edge]
    edits: int


def group(rows: Iterable[tuple[int, Event, Graph]], gap: int) -> Iterator[Burst]:
    """Merge changes on overlapping component IDs until quiet for gap ticks.

    Every supplied event includes its complete local *before* graph. A join
    of two live groups is well-defined because live groups have disjoint IDs.
    """
    active: list[Burst] = []
    for t, e, before in rows:
        fresh = set(e.ids)
        part = set(before)
        merged = Burst(t, t, set(), set(), set(), 1)
        keep: list[Burst] = []
        for b in active:
            if t - b.end > gap:
                yield b
            elif b.ids.isdisjoint(fresh):
                keep.append(b)
            else:
                merged.ids.update(b.ids)
                merged.initial.update(b.initial)
                merged.final.update(b.final)
                merged.start = min(b.start, merged.start)
                merged.edits += b.edits
        check(
            {x for x in merged.final if x[0] in fresh or x[1] in fresh}
            == {x for x in part if x[0] in merged.ids or x[1] in merged.ids}
        )
        merged.initial.update(part - merged.final)
        merged.ids.update(fresh)
        merged.final.update(part)
        merged.final.difference_update(e.lost)
        merged.final.update(e.made)
        active = [*keep, merged]
    yield from active


def count(events: list[Event], counts: Counter[Key]) -> None:
    for ev in events:
        counts[ev.kind, ev.reaction] += 1


def projection(exposure: int) -> dict[str, float]:
    """Illustrative real-gas exposure and equal-prefactor sensitivity only."""
    # Baulch et al. 2005, preferred OH+H2 rate p.1029, cm^3 molecule^-1 s^-1.
    k = 3.6e-16 * 1500**1.52 * exp(-1740 / 1500)
    volume = 24**3 * 1e-24
    benchmark = k * exposure * DT * 1e-12 / volume
    rise = 1.06858735
    # Barone et al., JCTC 2021 Table 3 HT2, jChS classical forward barrier.
    electronic = 5.67 * 4.184 / 96.48533212
    kb = 8.617333262e-5
    factor = exp(-(rise - electronic) / (kb * 1500))
    return dict(
        k=k,
        slope_eV=kb * (1740 + 1.52 * 1500),
        benchmark_events=benchmark,
        equal_prefactor_ratio=factor,
        scaled_events=benchmark * factor,
        scaled_ps_per_event=RATE_PS / (benchmark * factor),
        scaled_ps_for_24=24 * RATE_PS / (benchmark * factor),
        zero_event_poisson_95_per_ps=-log(0.05) / RATE_PS,
        linear_gap_ps=24 * RATE_PS / 3,
    )


def process(root: Path, side: str) -> dict[str, Counter[Key]]:
    sp, snaps = data(side)
    receipts = json.loads(Path(PREFIX + "receipts.json").read_bytes())[side]
    base = root / ("old-" + side)
    blocks = [json.loads(s) for s in (base / "blocks").read_bytes().splitlines()]
    check(len(blocks) == 160)
    for ref, r in zip(receipts["checkpoints"][1:], blocks, strict=True):
        check(all(r[k] == v for k, v in ref.items()))
    rates: dict[str, Counter[Key]] = {w: Counter() for w in ["all", "hold", *(str(k) for k in WINDOWS)]}
    sums = [0] * 10
    start = 0
    exposure = 0
    old: Graph = ()
    c: wc.Counts = ()
    touched: list[tuple[int, Event, Graph]] = []
    ticks = sorted(snaps)
    it = iter(changes(base / "graphs"))
    edit = next(it, None)
    check(edit is not None and edit[0] == 0)
    with (root / f"{side}.edits").open("w") as out:
        for stop in ticks:
            while edit is not None and edit[0] <= stop:
                t, new = edit
                after = wc.census(sp, new)[0]
                if t:
                    span = t - 1 - start
                    for k, u in enumerate(c):
                        sums[k] += u * span
                    if start >= HOLD:
                        exposure += c[2] * c[4] * span
                    events = classify(sp, old, new)
                    check(all(after[k] - u == sum(e.delta[k] for e in events) for k, u in enumerate(c)))
                    check({x for e in events for x in e.lost} == set(old) - set(new))
                    check({x for e in events for x in e.made} == set(new) - set(old))
                    count(events, rates["all"])
                    if t > HOLD:
                        count(events, rates["hold"])
                        exposure += after[2] * after[4]
                        for e in events:
                            touched.append((t, e, tuple(x for x in old if x[0] in e.ids)))
                    for e in events:
                        out.write(line(side, t, edges_text(e.lost), edges_text(e.made), e.kind, e.reaction))
                    for k, u in enumerate(after):
                        sums[k] += u
                start, old, c = t, new, after
                edit = next(it, None)
            check(snaps[stop] == old)
            for k, u in enumerate(c):
                sums[k] += u * (stop - start)
            if start >= HOLD:
                exposure += c[2] * c[4] * (stop - start)
            start = stop
            if stop and stop % 4096 == 0:
                check(sums == blocks[stop // 4096 - 1]["sums"][:10])
                sums = [0] * 10
    check(edit is None and start == END)
    print(side, "frames", len(snaps), "sum(H2*OH) hold", exposure, "pair ps", exposure * DT)
    print(side, "illustrative constant exposure", projection(exposure))
    print(side, "tick groups", rates["all"].total(), "hold", rates["hold"].total())
    for gap in WINDOWS:
        summary = rates[str(gap)]
        returned = closed = used = 0
        delta = [0] * 10
        with (root / f"{side}.{gap}").open("w") as out:
            for batch in group(touched, gap):
                used += batch.edits
                net = classify(sp, batch.initial, batch.final)
                count(net, summary)
                if not net:
                    returned += 1
                elif batch.start > HOLD + gap and batch.end + gap <= END:
                    closed += 1
                for e in net:
                    for k, u in enumerate(e.delta):
                        delta[k] += u
                    out.write(
                        line(
                            side,
                            batch.start,
                            batch.end,
                            batch.edits,
                            edges_text(e.lost),
                            edges_text(e.made),
                            e.kind,
                            e.reaction,
                            int(batch.start <= HOLD + gap or batch.end + gap > END),
                        )
                    )
        check(used == len(touched))
        check(delta == [y - x for x, y in zip(wc.census(sp, snaps[HOLD])[0], c, strict=True)])
        print(
            side,
            gap,
            "exact returns",
            returned,
            "internal changed groups",
            closed,
            "net events",
            summary.total(),
            "water, H2 changes",
            delta[5],
            delta[2],
        )
    return rates


def main(root: Path) -> None:
    rates = {s: process(root, s) for s in "RP"}
    keys = sorted({k for table in rates.values() for counter in table.values() for k in counter})
    with Path(PREFIX + "tick_rates.tsv").open("w") as out:
        out.write(line("window", "kind", "equation", "R", "R_per_ps", "P", "P_per_ps"))
        for w in rates["R"]:
            duration = END * DT if w == "all" else RATE_PS
            for k in [("*", "*"), *keys]:
                r, p = (rates[s][w].total() if k[0] == "*" else rates[s][w][k] for s in "RP")
                if r + p:
                    out.write(line(w, *k, r, f"{r / duration:.6f}", p, f"{p / duration:.6f}"))
    for label, name, fields in (
        ("edits", "ticks", "side tick lost made kind equation"),
        ("64", "net64", "side first last groups lost made kind equation censored"),
    ):
        with Path(PREFIX + name + ".tsv").open("wb") as dst:
            dst.write(line(*fields.split()).encode())
            for s in "RP":
                dst.write((root / f"{s}.{label}").read_bytes())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
