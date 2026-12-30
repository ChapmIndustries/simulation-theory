"""RM-16. Read the two admitted RM-13 movies and the nine common RM-14 prefixes.

Run from repo root, PYTHONPATH=src:. See run note for commands. Every fine-frame
projection is written as scratch TSV, with a digest and per-encounter extracts.
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import file_digest, sha256
from itertools import chain, product
from math import sqrt
from pathlib import Path
from time import process_time
from typing import TextIO

import numpy as np

from experiments import reactive_md_rm14 as vb
from simtheory import bond_events as be
from simtheory import encounter_census as ec
from simtheory import encounter_trials as et
from simtheory import encounters as e
from simtheory import ho2_episodes as ho
from simtheory import ignited as ref
from simtheory import rm9_trace as tr
from simtheory import water_census as wc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import ATCT
from simtheory.contracts.reactive_subcycle import Vecs
from simtheory.encounter_forces import Parts, decompose
from simtheory.ignited import check

PREFIX = "2026-12-29_rm16_"
T = 16384
PERIOD = 512
FOCUS = ((15, 180, 181), (64, 57, 66), (274, 70, 194))
TRACK = set(chain.from_iterable(FOCUS))
CASES = ["8", "9", *(f"{p}-{s}" for p, s in product(vb.PERIODS, vb.SEEDS))]
FINE = ("law", "id", "t", "side", "r_A", "closing", "b_A", "Kparallel_eV", "near_A", "i", "j",
        "Fpair", "Fbend", "Fatct", "Ftransfer", "Fdelta9on8")
SITE = ("law", "t", "O", "HH", "OH1_A", "OH2_A", "HH_A", "incidentEdges",
        "Jpair", "Jbend", "Jatct", "Jtransfer", "Jdelta9on8")


def digest(p: Path) -> str:
    with p.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def put(out: TextIO, *values: object) -> None:
    out.write(tr.line(*(f"{v:.12g}" if isinstance(v, float) else v for v in values)))


def array(frame: e.Chunk) -> Vecs:
    return tuple(map(tuple, frame.tolist()))


class Record:
    def __init__(self, folder: Path, sp: be.Elements):
        self.folder, self.sp = folder, sp
        self.data = np.memmap(folder / "frames", dtype=ec.PACKET, mode="r")
        t = np.arange(T + 1)
        self.index = t + np.maximum(0, t - 1) // PERIOD
        check(np.array_equal(self.data["t"][self.index], t), "pre-refresh clock")
        self.x = self.data["x"][self.index]
        self.timeline = tr.Timeline(e.as_rows(str(folder / "graphs")))
        self.spells = e.find(self.x, sp, self.timeline)

    def u(self, t: int, post: int = 0) -> e.Chunk:
        k = self.index[t] + post
        check(self.data["t"][k] == (-t if post else t), "redraw index")
        return self.data["u"][k]


def templates(work: Path, out: Path) -> None:
    """Build the complete registered sampling frame, including possible fallback tags."""
    sp = ref.source().species
    rows: list[tuple[int, int, e.Ids, str, int, str]] = []
    for v in (8, 9):
        data = Record(work / str(v), sp)
        print(v, Counter(s.pair.name for s in data.spells))
        for s in data.spells:
            if s.pair.channel:
                continue
            ids, t = s.pair.ids, s.start
            x, u = e.coords(data.x[t], ids), e.coords(data.u(t), ids)
            r2, v2, rv = et.incidence(x, u)
            m = e.motion(s.pair, sp, array(data.x[t]), array(data.u(t)))
            check((r2, v2, rv) == (m.r2, m.v2, m.rv) and r2 < (e.CUT * et.AB) ** 2, "entry COM")
            if s.origin == "entry":
                r0 = et.incidence(e.coords(data.x[t - 1], ids), u)[0]
                check(r0 >= (e.CUT * et.AB) ** 2, "entry was inside")
            q = et.incident_bin(r2, v2, rv)
            if q >= 0 and ATCT.forces(b.State(e.BOX, et.SP, x, u)).bonds == et.INITIAL:
                rows.append((v, t, ids, e.csv_ids(tuple(chain.from_iterable(x))), q, s.origin))
    selected = [r for r in rows if r[-1] == "entry"] or rows
    check(bool(selected), "no inward templates")
    with (out / (PREFIX + "templates.tsv")).open("x") as f:
        put(f, "template", "law", "t", "ids", "x", "bin", "origin")
        for k, (law, t, ids, pos, q, tag) in enumerate(sorted(selected)):
            put(f, k, law, t, e.csv_ids(ids), pos, q, tag)
    print("inward", Counter(r[-1] for r in rows), "selected", len(selected))


def census(work: Path, case: str) -> None:
    folder = work / case
    sp = ref.source().species
    end, period = (T, PERIOD) if case in ("8", "9") else (8192, int(case.split("-")[0]))
    summary, samples = ec.compare(folder, sp, end, period, case)
    (folder / "summary.tsv").write_text(summary)
    (folder / "sample.tsv").write_text(samples)
    print(summary, end="")


def distance(x: Vecs, i: int, j: int) -> float:
    return sqrt(sum(e.wrap(x[i][k] - x[j][k]) ** 2 for k in range(3))) / b.Q


def target(x: Vecs, i: int, j: int, h: int) -> float:
    """O-H-H cosine at the nearer incoming H."""
    a = tuple(e.wrap(x[j][k] - x[i][k]) for k in range(3))
    c = tuple(e.wrap(x[h][k] - x[i][k]) for k in range(3))
    return b.dot(a, c) / sqrt(b.dot(a, a) * b.dot(c, c))


def site_row(v: int, t: int, triple: e.Ids, x: Vecs, graph: be.Graph, parts: dict[int, Parts]) -> tuple[object, ...]:
    o, i, j = triple
    p, a, c, extra = map(e.csv_ids, parts[o])
    z = "0,0,0"
    return (v, t, o, e.csv_ids((i, j)), distance(x, o, i), distance(x, o, j), distance(x, i, j),
            be.edges_text(e.links(triple, graph)), p, a, c, extra if v == 9 else z, extra if v == 8 else z)


@dataclass
class Stats:
    n: int = 0
    min_r: float = float("inf")
    min_d: float = float("inf")
    t_min: int = -1
    first168: int = -1
    first142: int = -1
    at_min: float | str = "."
    hh: float | str = "."
    angle: float | str = "."
    peak_k: float = 0.0
    peak: list[float] = field(default_factory=lambda: [0.0] * 5)
    active: int = 0
    row: dict[str, tuple[object, ...]] = field(default_factory=dict)

    def update(self, v: int, idx: int, t: int, side: int, pair: e.Pair, sp: be.Elements, x: Vecs, u: Vecs,
               parts: dict[int, Parts], fine: TextIO, end: int) -> None:
        m = e.motion(pair, sp, x, u)
        check(0 < m.r2 < (m.ma * m.mb * e.CUT) ** 2, "strict center cut")
        pair_f, angular, coord, extra = e.radial(pair, m, parts)
        forces = (pair_f, angular, coord, extra if v == 9 else 0.0, extra if v == 8 else 0.0)
        d2, i, j = e.incoming(pair, x)
        d = sqrt(d2) / b.Q
        r, k = m.distance, m.kinetic
        row = (v, idx, t, side, r, int(m.rv < 0), m.impact, k, d, i, j, *forces)
        put(fine, *row)
        if side:
            self.row[f"post{t}"] = row
            return
        if t and t % PERIOD == 0 and t < T:
            self.row[f"pre{t}"] = row
        if not self.n:
            self.row["start"] = row
        if t == end:
            self.row["last"] = row
        self.n += 1
        self.min_r = min(self.min_r, r)
        if d < self.min_d:
            self.min_d, self.t_min, self.at_min = d, t, k
            self.row["closest"] = row
            if not pair.channel:
                other = pair.a[1] if i == pair.a[0] else pair.a[0]
                self.hh, self.angle = distance(x, i, other), target(x, i, j, other)
        if self.first168 < 0 and 10000 * d2 <= (168 * b.Q) ** 2:
            self.first168 = t
        if self.first142 < 0 and 10**10 * d2 <= (142061 * b.Q) ** 2:
            self.first142 = t
        if self.peak_k < k:
            self.peak_k = k
            self.row["maxK"] = row
        if extra:
            self.active += 1
        for index, value in enumerate(forces):
            if abs(value) > abs(self.peak[index]):
                self.peak[index] = value
                if index in (3, 4):
                    self.row["peakDelta"] = row


def summarize(data: Record, v: int, stats: list[Stats]) -> None:
    with ((data.folder / "encounters.tsv").open("x") as out, (data.folder / "anchors.tsv").open("x") as anchors):
        put(out, "law", "id", "channel", "ids", "start", "stop", "origin", "n", "redraws", "entry_r", "closing",
            "b", "K0", "maxK", "min_r", "min_near", "t_near", "K_near", "HH_near", "cosOHH_near",
            "first168", "first142061", "nonzeroDelta", "peakPair", "peakBend", "peakATCT", "peakTransfer",
            "peakDelta9on8", *e.Outcome._fields, "exitLinks")
        put(anchors, "tags", *FINE)
        for idx, (s, a) in enumerate(zip(data.spells, stats, strict=True)):
            check(a.n == s.stop - s.start, "missing phase")
            pair = s.pair
            outcome = e.follow(s, data.timeline, T)
            g = e.links(pair.ids, data.timeline.at(min(s.stop, T)))
            put(out, v, idx, pair.name, e.csv_ids(pair.ids), s.start, s.stop, s.origin, a.n,
                sum(k.startswith("post") for k in a.row), *a.row["start"][4:8],
                a.peak_k, a.min_r, a.min_d, a.t_min, a.at_min, a.hh, a.angle,
                a.first168, a.first142, a.active, *a.peak, *outcome, be.edges_text(g))
            tags: dict[tuple[object, ...], list[str]] = defaultdict(list)
            for k, row in a.row.items():
                tags[row].append(k)
            for row, labels in sorted(tags.items()):
                put(anchors, ",".join(labels), *row)


def waters(data: Record, v: int) -> None:
    """Strict full-water spells and their exact union-connected birth event, including prior HH history."""
    timeline = data.timeline
    sp = data.sp
    start_h = {i for pair in ho.components(sp, timeline.at(0))["H2"] for i in pair}
    last: dict[int, tuple[int, int]] = {}
    details: dict[wc.Water, tuple[int, str, str, str, str]] = {}
    before: be.Graph = ()
    with (data.folder / "waters.tsv").open("x") as f:
        put(f, "law", "idsOHH", "start", "stop", "lateSamples", "initialH2member",
            "birth", "lost", "made", "lastStrictHH_time:partner")
        for t, graph in chain(zip(timeline.ticks, timeline.graphs, strict=True), [(T + 1, ())]):
            present = set(wc.census(sp, graph)[1])
            for w in sorted(details.keys() - present):
                first, birth, lost, made, hh = details.pop(w)
                late = max(0, (t - 1) // 128 - max(first - 1, T // 2) // 128)
                put(f, v, e.csv_ids(w), first, t, late, int(bool(start_h.intersection(w[1:]))), birth, lost, made, hh)
            if not t:
                for w in present:
                    details[w] = (0, "initial", ".", ".", ".,.")
            else:
                adj = be._adj(set(before))
                for i, j in before:
                    if sp[i] == sp[j] == b.H and len(adj[i]) == len(adj[j]) == 1:
                        last[i], last[j] = (t - 1, j), (t - 1, i)
                for w in sorted(present - details.keys()):
                    event, = (ev for ev in be.classify(sp, before, graph) if w[0] in ev.ids)
                    hh = ",".join(f"{last[i][0]}:{last[i][1]}" if i in last else "." for i in w[1:])
                    details[w] = (t, event.reaction, be.edges_text(event.lost), be.edges_text(event.made), hh)
            before = graph


def detail(work: Path, v: int) -> None:
    clock = process_time()
    folder, sp = work / str(v), ref.source().species
    data = Record(folder, sp)
    waters(data, v)
    kicks = np.memmap(folder / "kicks", dtype="<i8", mode="r", shape=(T + 1, 384, 3))
    starts: dict[int, list[int]] = defaultdict(list)
    stops: dict[int, list[int]] = defaultdict(list)
    active: set[int] = set()
    stats = [Stats() for _ in data.spells]
    for idx, s in enumerate(data.spells):
        starts[s.start].append(idx)
        stops[s.stop].append(idx)
    count = 0
    prior: dict[int, be.Graph] = {}
    with ((folder / "fine.tsv").open("x") as fine, (folder / "sites.tsv").open("x") as sites,
          (folder / "site_detail.tsv").open("x") as full):
        put(fine, *FINE)
        put(sites, *SITE)
        put(full, *SITE)
        neighbors = chain.from_iterable(e.candidates(data.x[lo:lo + 64]) for lo in range(0, T + 1, 64))
        for t, adj in zip(range(T + 1), neighbors, strict=True):
            active.difference_update(stops[t])
            active.update(starts[t])
            ids = TRACK.union(*(data.spells[i].pair.ids for i in active))
            x = array(data.x[t])
            # Always calculate the toggle at fixed coordinates. Suppress it for the v8 native check.
            parts = decompose(sp, e.BOX, x, ids, transfer=True, edges=e.local_edges(adj, ids))
            if t % PERIOD == 0:
                check(parts == decompose(sp, e.BOX, x, ids, transfer=True), "candidate halo")
            for i in ids:
                value = parts[i][:3] if v == 8 else parts[i]
                j = tuple(map(sum, zip(*value, strict=True)))
                check(j == tuple(kicks[t, i].tolist()), f"J mismatch {v} {t} {i}")
            count += len(ids)
            graph = data.timeline.at(t)
            for triple in FOCUS:
                o = triple[0]
                incident = e.links(triple, graph)
                site = site_row(v, t, triple, x, graph, parts)
                put(full, *site)
                if t % PERIOD == 0 or incident != prior.get(o):
                    put(sites, *site)
                prior[o] = incident
            for side in range(1 + int(0 < t < T and t % PERIOD == 0)):
                u = array(data.u(t, side))
                for idx in sorted(active):
                    s = data.spells[idx]
                    stats[idx].update(v, idx, t, side, s.pair, sp, x, u, parts, fine, s.stop - 1)
            if t % 2048 == 0:
                print("law", v, "phase", t, "CPU", process_time() - clock, flush=True)
    summarize(data, v, stats)
    print("exact atom-kicks", count, "strict observations", sum(a.n for a in stats))
    for name in ("fine", "site_detail"):
        print(name, digest(folder / (name + ".tsv")))


def combine(work: Path, out: Path) -> None:
    for name, header in (("summary", ec.SUMMARY_HEADER), ("sample", ec.SAMPLE_HEADER)):
        (out / (PREFIX + name + ".tsv")).write_text(
            header + "".join((work / case / (name + ".tsv")).read_text() for case in CASES)
        )
    for name, files in [
        *((key, [work / v / (key + ".tsv") for v in ("8", "9")]) for key in ("encounters", "anchors", "sites", "waters")),
        ("trials", sorted(work.glob("batch-*.tsv"))),
    ]:
        rows = [p.read_bytes().splitlines(keepends=True) for p in files]
        check(len(rows) > 0 and all(r[0] == rows[0][0] for r in rows), "header")
        (out / (PREFIX + name + ".tsv")).write_bytes(rows[0][0] + b"".join(line for r in rows for line in r[1:]))
    with (out / (PREFIX + "trials.tsv")).open() as f:
        trials = list(csv.DictReader(f, delimiter="\t"))
    check(len(trials) == 128, "trial count")
    for i, (a, c) in enumerate(zip(trials[::2], trials[1::2], strict=True)):
        check(int(a["trial"]) == i and int(a["seed"]) == 291601 + i, "seed")
        check(a["law"] == "8" and c["law"] == "9", "matched laws")
        check(all(a[k] == c[k] for k in list(a)[:list(a).index("law")]), "matched entry")
    for t in et.HORIZONS:
        key = f"outcome{t}"
        print(t, Counter((a[key], c[key]) for a, c in zip(trials[::2], trials[1::2], strict=True)))
    print("unique templates", len({a["template"] for a in trials}))
    for p in sorted(out.glob(PREFIX + "*.tsv")):
        print(p, digest(p))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("census", "templates", "detail", "combine"))
    parser.add_argument("work", type=Path)
    parser.add_argument("case", nargs="?")
    parser.add_argument("--out", type=Path, default=Path("runs"))
    args = parser.parse_args()
    check(sha256(et.PLAN.read_bytes()).hexdigest() == et.REG, "registration")
    if args.action == "templates":
        templates(args.work, args.out)
    elif args.action == "census":
        census(args.work, args.case)
    elif args.action == "detail":
        detail(args.work, int(args.case))
    else:
        combine(args.work, args.out)


if __name__ == "__main__":
    main()
