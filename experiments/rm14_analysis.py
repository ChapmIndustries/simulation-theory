"""Off-ledger RM-14. Deterministic per-cell analysis followed by paired scoring.

The optional --detail mode retains one TSV line for every HOO observation,
including pre/post views of real redraws. Default output retains the digest,
episode table and redraw histories instead. Binary frame p holds R+J already.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from math import sqrt
from pathlib import Path
from typing import Any, BinaryIO

from experiments import reactive_md_rm10 as base
from experiments import reactive_md_rm14 as run
from simtheory import bond_events as be
from simtheory import ho2_contacts as contacts
from simtheory import rm9_trace as tr
from simtheory import water_census as wc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.ho2_energy import energy
from simtheory.ho2_episodes import Change, Spell, Triple, spells

check = run.check
Row = dict[str, Any]
PREFIX = "2026-12-29_rm14_"
CELLS = tuple(product(run.PERIODS, run.SEEDS))
ZERO = (b.ZERO,) * 384
LABEL = ("H", "OH", "HO2")
BINS = (1, 2, 5, 17, 65, 257, 1025, 2049, 4097, 8193, 16385, 16386)
THRESHOLD = -5.213
CAP = 2048


def line(*values: object) -> str:
    return "\t".join(map(str, values)) + "\n"


def atoms(ids: tuple[int, ...]) -> str:
    return ",".join(map(str, ids))


def sides(event: Change | None) -> str:
    if event is None:
        return "."
    return "->".join(
        "+".join(name + "[" + atoms(ids) + "]" for name, ids in side) for side in (event.before, event.after)
    )


def cell(work: Path, p: int, s: int) -> Path:
    return work / f"{p}-{s}"


def audit(folder: Path) -> list[Row]:
    return [json.loads(row) for row in (folder / "audit").read_bytes().splitlines()]


def common(work: Path) -> int:
    tail = min(audit(cell(work, p, s))[-1]["t"] for p, s in CELLS)
    end = 4096 * (tail // 4096)
    check(end in (8192, 12288, run.TARGET), "incomplete experiment")
    return int(end)


def history(folder: Path, end: int, digest: str) -> list[tr.Sample]:
    rows: list[tr.Sample] = []
    h = hashlib.sha256()
    with (folder / "graphs").open("rb") as f:
        for data in f:
            t, graph = json.loads(data)
            if t > end:
                break
            h.update(data)
            rows.append((t, tuple((i, j) for i, j in graph)))
    check(h.hexdigest() == digest, "graph digest")
    return rows


def packets(folder: Path, end: int, period: int, gas: b.State, digest: str) -> Iterator[tuple[b.State, b.State | None]]:
    h = hashlib.sha256()
    with (folder / "frames").open("rb") as src:

        def read(tick: int) -> b.State:
            raw = src.read(run.PACKET.size)
            h.update(raw)
            record = run.PACKET.unpack(raw)
            check(record[0] == tick, "frame order")
            it = iter(record[1:])
            vectors = tuple(zip(it, it, it, strict=True))
            return b.State(gas.box, gas.species, vectors[:384], vectors[384:], abs(tick))

        for t in range(end + 1):
            frame = read(t)
            after = read(-t) if 0 < t < end and t % period == 0 else None
            if after is not None:
                check(frame.x == after.x, "redraw moved atoms")
            if t == 0:
                check(frame.x == gas.x, "checkpoint mismatch")
            yield frame, after
    check(h.hexdigest() == digest, "phase digest")


def endpoints(items: Sequence[Spell], end: int) -> Row:
    late = sample = long_late = initial_late = 0
    eligible: list[int] = []
    losses: Counter[str] = Counter()
    confirmed: Counter[str] = Counter()
    first: dict[Triple, str] = {}
    sources: Counter[str] = Counter()
    fresh: Counter[str] = Counter()
    for sp in sorted(items, key=lambda z: z.start):
        origin = sp.formation.reaction if sp.formation else "initial"
        if sp.ids not in first:
            first[sp.ids] = origin
            fresh[origin] += 1
        if 1 <= sp.start <= end - CAP + 1:
            eligible.append(min(sp.stop - sp.start, CAP))
        left = max(sp.start, end // 2 + 1)
        count = max(0, sp.stop - left)
        late += count
        sample += max(0, (sp.stop - 1) // 128 - (left - 1) // 128)
        sources[first[sp.ids]] += count
        if sp.stop - sp.start >= CAP:
            long_late += count
        if sp.start == 0:
            initial_late += count
        if sp.loss:
            losses[sp.loss.reaction] += 1
            if sp.confirmed(end):
                confirmed[sp.loss.reaction] += 1
    return dict(
        late=late,
        sample=sample,
        long=long_late,
        initial=initial_late,
        elig=len(eligible),
        clipped=sum(eligible),
        reached=eligible.count(CAP),
        losses=losses,
        confirmed=confirmed,
        sources=sources,
        fresh=fresh,
        returns=[sum(sp.gap is not None and sp.gap <= q for sp in items) for q in (16, 64, 256)],
        switches=sum(sp.switch for sp in items),
        censored=sum(sp.loss is None for sp in items),
        n=len(items),
        unique=len(first),
    )


def histogram(items: Sequence[Spell], period: int, seed: int) -> str:
    result = ""
    for low, high in zip(BINS[:-1], BINS[1:], strict=True):
        counts = Counter((sp.start == 0, sp.loss is None) for sp in items if low <= sp.stop - sp.start < high)
        result += line(
            period,
            seed,
            low,
            high - 1,
            counts[False, False],
            counts[False, True],
            counts[True, False],
            counts[True, True],
        )
    return result


def angle_bin(frame: b.State, key: Triple) -> str:
    """Incoming H at the nearer O, compared with the inward OO direction."""
    h, i, j = key
    x, box = frame.x, frame.box
    if contacts._distance2(x[h], x[j], box) < contacts._distance2(x[h], x[i], box):
        i, j = j, i

    def vector(k: int) -> b.Vector:
        a, c, d = ((u - v + box // 2) % box - box // 2 for u, v in zip(x[k], x[i], strict=True))
        return a, c, d

    a, d = vector(h), vector(j)
    dot = b.dot(a, d)
    return "end" if dot <= 0 and 4 * dot**2 >= b.dot(a, a) * b.dot(d, d) else "side"


@dataclass
class Record:
    sp: Spell
    n: int = 0
    potential: float = 0.0
    vib: float = 0.0
    rot: float = 0.0
    first: float = 0.0
    last: float = 0.0
    hot: int = 0
    hits: int = 0
    delta: float = 0.0
    minimum: list[int | None] = field(default_factory=lambda: [None, None, None])

    def row(self, period: int, seed: int) -> str:
        z = self.sp
        check(self.n == z.stop - z.start, "incomplete spell")
        return line(
            period,
            seed,
            atoms(z.ids),
            z.start,
            z.stop,
            self.n,
            sides(z.formation),
            sides(z.loss),
            z.previous_gap or ".",
            z.gap or ".",
            int(z.switch),
            self.first,
            self.last,
            self.hot,
            self.potential / self.n,
            self.vib / self.n,
            self.rot / self.n,
            self.hits,
            self.delta,
            *(sqrt(d) / b.Q if d is not None else "." for d in self.minimum),
        )


class Tracker:
    def __init__(self, items: list[Spell], end: int, period: int, seed: int):
        self.records = [Record(sp) for sp in items]
        self.add: dict[int, list[Record]] = defaultdict(list)
        self.live: dict[Triple, Record] = {}
        self.ends: dict[int, list[Spell]] = defaultdict(list)
        for record in self.records:
            self.add[record.sp.start].append(record)
            if record.sp.loss:
                self.ends[record.sp.stop].append(record.sp)
        self.p, self.seed, self.end = period, seed, end
        self.measure = hashlib.sha256()
        self.hits: list[str] = []
        self.stats: Counter[str] = Counter()
        self.prev: set[contacts.Contact] = set()
        self.capture: dict[Triple, str] = {}
        self.approach: set[Triple] = set()
        self.prior: sub.Vecs = ()
        self.entered: set[Triple] = set()
        self.partners: set[tuple[Triple, tuple[int, ...]]] = set()
        self.captured: set[Triple] = set()
        self.distance: dict[str, float] = defaultdict(float)
        self.meter: dict[str, float] = defaultdict(float)

    def exposure(self, frame: b.State, snap: contacts.Snapshot) -> None:
        """Directed focal contacts. Link outcomes only across the adjacent graph edit."""
        t = frame.tick
        m = self.stats
        for z in self.ends.get(t, ()):
            assert z.loss is not None
            h, c, o = z.ids
            cut = False
            for i, j, name, radius in ((h, c, "OH", 130), (c, o, "OO", 160)):
                if (min(i, j), max(i, j)) in z.loss.lost:
                    d2 = contacts._distance2(frame.x[i], frame.x[j], frame.box)
                    how = "radius" if 10000 * d2 >= (radius * b.Q) ** 2 else "order"
                    m["lost_" + name + "_" + how] += 1
                    m["return_" + name + "_" + how] += int(z.returned)
                    cut = True
            if not cut:
                m["lost_by_addition"] += 1
        for focal, partner in snap.contacts:
            k = LABEL[len(partner) - 1]
            m["frames_" + k] += 1
            if (focal, partner) not in self.prev:
                m["entries_" + k] += 1
                if (focal, partner) not in self.partners:
                    m["unique_" + k] += 1
                    self.partners.add((focal, partner))
            sp = self.live[focal].sp
            if sp.stop == t + 1 and sp.loss is not None:
                m["adjacent_" + k] += 1
                if (k, partner) in sp.loss.before:
                    m["linked_" + k] += 1
                    if sp.confirmed(self.end):
                        m["persistent_" + k] += 1
        self.prev = snap.contacts
        for r in self.add.get(t, ()):
            z = r.sp
            if z.formation and z.formation.reaction == "H+O2->HO2":
                h, i, j = z.ids
                key = h, min(i, j), max(i, j)
                m["direct"] += 1
                if key in self.capture:
                    k = self.capture[key]
                    m["hit_" + k] += 1
                    if key in self.approach:
                        m["spatial_hit_" + k] += 1
                        if z.stop - z.start >= 65:
                            m["spatial_hit65_" + k] += 1
                    if z.stop - z.start >= 65:
                        m["hit65_" + k] += 1
                    if key not in self.captured:
                        self.captured.add(key)
                        m["hit_unique"] += 1
        self.capture = {key: v for key, v in self.capture.items() if key in snap.capture}
        self.approach.intersection_update(snap.capture)
        for key in snap.capture - self.capture.keys():
            k = angle_bin(frame, key)
            self.capture[key] = k
            self.entered.add(key)
            m["tries_" + k] += 1
            # Count actual inward crossings separately from relabellings
            # or initial occupancy inside the geometric contact shell.
            h, i, j = key
            if self.prior and all(
                contacts._distance2(self.prior[h], self.prior[o], frame.box) > contacts.CUTOFF2 for o in (i, j)
            ):
                self.approach.add(key)
                m["spatial_" + k] += 1
            if t == 0:
                m["start_shell"] += 1
        m["H_O2_frames"] += len(snap.capture)
        self.prior = frame.x

    def take(self, frame: b.State, after: b.State | None, graph: be.Graph, detail: BinaryIO | None) -> None:
        t = frame.tick
        for r in self.add.get(t, ()):
            check(r.sp.ids not in self.live, "overlap")
            self.live[r.sp.ids] = r
        snap = contacts.scan(frame, graph)
        check(self.live.keys() == snap.nearest.keys(), "identity trace mismatch")
        self.exposure(frame, snap)
        for ids, near in snap.nearest.items():
            rec = self.live[ids]
            z = rec.sp
            v, vib, rot = energy(frame, ZERO, ids)
            total = v + vib + rot
            if not rec.n:
                rec.first = total
            rec.last = total
            rec.n += 1
            rec.hot += int(total >= THRESHOLD)
            rec.potential += v
            rec.vib += vib
            rec.rot += rot
            if t > self.end // 2:
                self.meter["vib"] += vib
                self.meter["rot"] += rot
                self.meter["total"] += total
                self.stats["late_hot"] += int(total >= THRESHOLD)
            sep: list[str] = []
            for i, pair in enumerate(near):
                if pair is None:
                    sep.extend((".", "."))
                else:
                    partner, d2 = pair
                    sep.extend((atoms(partner), str(d2)))
                    previous = rec.minimum[i]
                    if previous is None or d2 < previous:
                        rec.minimum[i] = d2
                    self.distance[LABEL[i]] += sqrt(d2) / b.Q
                    self.stats["available_" + LABEL[i]] += 1

            def emit(
                tag: str, a: float, k: float, focal: Triple = ids, potential: float = v, near_cells: list[str] = sep
            ) -> bytes:
                return line(t, tag, atoms(focal), potential, a, k, potential + a + k, *near_cells).encode()

            row = emit("initial" if t == 0 else ("pre" if after else "phase"), vib, rot)
            if after is not None:
                v2, u, w = energy(after, ZERO, ids)
                check(v == v2, "redraw potential")
                post = v2 + u + w
                rec.hits += 1
                rec.delta += post - total
                self.hits.append(
                    line(self.p, self.seed, t, atoms(ids), t - z.start, total, post, vib, u, rot, w, z.stop - t)
                )
                row += emit("post", u, w)
            self.measure.update(row)
            if detail is not None:
                detail.write(row)
            if z.stop == t + 1:
                del self.live[ids]


DETAIL = line("phase", "view", "H,C,T", "U", "Kv", "Kr", "Eint", "Hid", "H_d2", "OHids", "OH_d2", "HO2ids", "HO2_d2")
HEADERS = {
    "hist": line("P", "seed", "lo", "hi", "incident_closed", "incident_right", "initial_closed", "initial_right"),
    "spells": line(
        "P",
        "seed",
        "H,C,T",
        "start",
        "stop",
        "n",
        "formation",
        "loss",
        "prevGap",
        "nextGap",
        "switch",
        "firstE",
        "lastE",
        "above",
        "meanU",
        "meanKv",
        "meanKr",
        "redraws",
        "sumDelta",
        "minH",
        "minOH",
        "minHO2",
    ),
    "bath": line("P", "seed", "t", "H,C,T", "age", "preE", "postE", "preKv", "postKv", "preKr", "postKr", "framesLeft"),
}


def analyse(work: Path, period: int, seed: int, detail: bool = False, checkpoint: Path = Path("common.json")) -> None:
    from contextlib import nullcontext

    run.validate()
    end = common(work)
    folder = cell(work, period, seed)
    data = audit(folder)
    prefix = data[: end // 128]
    check([v["t"] for v in prefix] == list(range(128, end + 1, 128)), "missing sample")
    record = prefix[-1]
    check((period, seed, run.REG) == (record["period"], record["seed"], record["reg"]), "wrong experiment")
    check(
        10 * record["peak"] <= run.law.DEN and abs(record["last"] + record["heat"] - record["a0"]) <= record["peak"],
        "band",
    )
    gas = run.start(checkpoint)
    rows = history(folder, end, record["graphs"])
    trace = tr.Timeline(rows)
    items = spells(gas.species, rows, end)
    tracker = Tracker(items, end, period, seed)
    count = endpoints(items, end)
    check(sum(not z.start for z in items) == 6, "initial identities")
    edits = set(trace.ticks)
    observed: list[int] = []
    total = 0
    with (folder / "phase.tsv").open("wb") if detail else nullcontext() as out:
        if out:
            out.write(DETAIL.encode())
        for frame, after in packets(folder, end, period, gas, record["frames"]):
            t = frame.tick
            graph = trace.at(t)
            if t in (0, 1, end) or t % 2048 == 0:
                check(run.law.forces(frame).bonds == graph, "graph vs full stencil")
            if t and t % 128 == 0:
                check(list(wc.census(gas.species, graph)[0]) == prefix[t // 128 - 1]["counts"], "sample")
                kin = sum((sub.BASE // b.MASS[e]) * b.dot(u, u) for e, u in zip(frame.species, frame.p, strict=True))
                check(kin == prefix[t // 128 - 1]["kin"], "synchronization")
            tracker.take(frame, after, graph, out)
            if t in edits:
                total = wc.census(gas.species, graph)[0][6]
            observed.append(total)
    check(not tracker.live and sum(observed) == sum(z.stop - z.start for z in items), "exposure")
    check(count["late"] == sum(observed[end // 2 + 1 :]), "fine numerator")
    late = prefix[len(prefix) // 2 :]
    check(count["sample"] == sum(v["counts"][6] for v in late), "coarse numerator")
    check(count["n"] - sum(count["losses"].values()) == observed[-1] == count["censored"], "balance")
    check(len(tracker.hits) == sum(observed[period:end:period]), "redraw touches")
    check(sum(r.hits for r in tracker.records) == len(tracker.hits), "redraw ledger")
    for name, text in (
        ("hist", histogram(items, period, seed)),
        ("spells", "".join(r.row(period, seed) for r in tracker.records)),
        ("bath", "".join(tracker.hits)),
    ):
        (folder / name).write_text(text, encoding="utf8")
    result = dict(
        P=period,
        seed=seed,
        T=end,
        ran=data[-1]["t"],
        stats=tracker.stats,
        meter=tracker.meter,
        distances=tracker.distance,
        unique_capture=len(tracker.entered),
        exposure=sum(observed),
        meanT=float(base.temp(sum(d["kin"] for d in prefix), len(prefix))),
        lateT=float(base.temp(sum(d["kin"] for d in late), len(late))),
        late_water=sum(v["counts"][5] for v in late) / len(late),
        sampleN=len(late),
        hits=len(tracker.hits),
        edits=len(rows) - 1,
        observations=tracker.measure.hexdigest(),
        audit=record,
        **count,
    )
    (folder / "summary.json").write_text(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
    print(period, seed, end, len(items), sum(observed), result["observations"])


def forecast(data: list[Row]) -> Row:
    check([(r["P"], r["seed"]) for r in data] == list(CELLS), "cell order")
    check(len({r["T"] for r in data}) == 1, "duration")
    for seed in run.SEEDS:
        check(len({r["audit"]["genesis"] for r in data if r["seed"] == seed}) == 1, "unpaired")
    means: list[Fraction] = []
    life: list[Fraction] = []
    losses: Counter[str] = Counter()
    for p in run.PERIODS:
        group = [r for r in data if r["P"] == p]
        means.append(sum((Fraction(2 * r["late"], r["T"]) for r in group), Fraction()) / 3)
        if all(r["elig"] for r in group):
            life.append(sum((Fraction(r["clipped"], r["elig"]) for r in group), Fraction()) / 3)
        for r in group:
            losses.update(r["losses"])
    a = means[0] - means[2] >= 1
    btest = 10 * life[0] >= 11 * life[2] if len(life) == 3 else None
    target = "HO2->H+O2"
    c = losses[target] > max([n for k, n in losses.items() if k != target], default=0)
    return dict(
        A=a,
        B=btest,
        C=c,
        overall=bool(a and btest and c),
        late=list(map(str, means)),
        lifetime=list(map(str, life)) if len(life) == 3 else None,
        ordered_A=min(means[0], means[2]) <= means[1] <= max(means[0], means[2]),
        ordered_B=min(life[0], life[2]) <= life[1] <= max(life[0], life[2]) if len(life) == 3 else None,
        loss=losses,
    )


def score(work: Path, dest: Path) -> None:
    run.validate()
    dest.mkdir(parents=True, exist_ok=True)
    folders = [cell(work, p, s) for p, s in CELLS]
    data = [json.loads((f / "summary.json").read_bytes()) for f in folders]
    result = forecast(data)
    check(data[0]["T"] == common(work), "window")
    for name, header in HEADERS.items():
        text = header + "".join((f / name).read_text() for f in folders)
        (dest / (PREFIX + name + ".tsv")).write_text(text, encoding="utf8")
    (dest / (PREFIX + "results.json")).write_text(
        json.dumps(dict(score=result, cells=data), indent=2, sort_keys=True) + "\n"
    )
    summary = line(
        "P",
        "seed",
        "late_HO2",
        "sample_HO2",
        "sample_H2O",
        "T_K",
        "late_T_K",
        "eligible",
        "RM2048",
        "n2048",
        "unique",
        "births",
        "loss",
        "return64",
        "right",
        "touches",
        "peak_eV",
        "lateLongShare",
    )
    for r in data:
        summary += line(
            r["P"],
            r["seed"],
            r["late"] * 2 / r["T"],
            r["sample"] / r["sampleN"],
            r["late_water"],
            r["meanT"],
            r["lateT"],
            r["elig"],
            r["clipped"] / r["elig"] if r["elig"] else ".",
            r["reached"],
            r["unique"],
            r["n"] - 6,
            sum(r["losses"].values()),
            r["returns"][1],
            r["censored"],
            r["hits"],
            r["audit"]["peak"] / run.law.DEN,
            r["long"] / r["late"] if r["late"] else ".",
        )
    (dest / (PREFIX + "cells.tsv")).write_text(summary)
    print(summary, end="")
    print(json.dumps(result, sort_keys=True))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("work", type=Path)
    ap.add_argument("--cell", type=int, nargs=2)
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    ap.add_argument("--dest", type=Path, default=Path("runs"))
    args = ap.parse_args()
    if args.cell is not None:
        check(tuple(args.cell) in CELLS, "cell")
        analyse(args.work, args.cell[0], args.cell[1], detail=args.detail, checkpoint=args.checkpoint)
    else:
        score(args.work, args.dest)


if __name__ == "__main__":
    main()
