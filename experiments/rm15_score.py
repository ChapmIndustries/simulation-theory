"""Aggregate an RM-15 campaign. All counts include nonreactive launches."""

from __future__ import annotations

import csv
import math
import sys
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from experiments.reactive_md_rm15 import CHANNELS, RAW, WAIT
from simtheory import qct

ROOT = Path("runs/2026-12-29_rm15")
RANGES = ((250, 2500), (298, 3300), (800, 3500), (250, 1000), (250, 1000), (1300, 2000), (298, 1500))
CRESTS = (0.244, 0.590, 0.706, 0, 0.158, 0, 0)


def reference(ch: int, t: int) -> float:
    exp = math.exp
    return (
        3.6e-16 * t**1.52 * exp(-1740 / t),
        6.34e-12 * exp(-4000 / t) + 1.46e-9 * exp(-9650 / t),
        3.43e-10 * t ** (-0.097) * exp(-7560 / t),
        7.4e-10 * exp(-700 / t),
        1.75e-10 * exp(-1030 / t),
        1.54e-8 * exp(-8810 / t),
        1e-11 * (0.32 * t**0.56 + 2.9e4 * t**-1.7),
    )[ch - 1]


def sensitivity(ch: int, t: int) -> float:
    # Independent in-range NIST cross-checks. Keep Baulch as gate.
    if ch == 4:
        return 2.81e-10 * math.exp(-3658 / (8.314472 * t))
    if ch == 5:
        return 1.10e-10 * math.exp(-8896 / (8.314472 * t))
    if ch == 6:
        return (7e12 * math.exp(550 / t) + 4.5e14 * math.exp(-5500 / t)) / 6.02214076e23
    return reference(ch, t)


def wilson(h: int, n: int) -> tuple[float, float]:
    if not 0 <= h <= n or n <= 0:
        raise ValueError("counts")
    z = 1.959963984540054
    center = h + z * z / 2
    half = z * math.sqrt(h * (1 - h / n) + z * z / 4)
    return ((center - half) / (n + z * z) if h else 0.0, (center + half) / (n + z * z) if h < n else 1.0)


def scale(c: int, t: int) -> float:
    return math.pi * qct.RADIUS[c] ** 2 * qct.mean_speed(c, t) * 1e-9


class Observation(NamedTuple):
    impact: float
    energy: float
    ticks: int
    status: int
    contact: int
    close: int
    seen: int
    separated: int
    valid: int
    best1: int
    best2: int
    runs1: int
    runs2: int
    common: int
    drift: float


def read(path: Path, plan: Path) -> dict[tuple[int, int, int], list[Observation]]:
    rows: dict[tuple[int, int, int], dict[int, Observation]] = defaultdict(dict)
    with path.open() as f:
        it = csv.reader(f, delimiter="\t")
        assert next(it) == RAW
        for row in it:
            law, c, t, i = map(int, row[:4])
            g = rows[law, c, t]
            assert i not in g
            ob = Observation._make((float(row[4]), float(row[5]), *map(int, row[6:-1]), float(row[-1])))
            assert 0 <= ob.impact <= qct.RADIUS[c] and ob.energy >= 0
            assert not (ob.valid & ~ob.separated or ob.separated & ~ob.seen)
            for j, ch in enumerate(CHANNELS[c]):
                assert bool(ob.valid & (1 << ch)) == ((ob.best1, ob.best2)[j] >= WAIT)
            if law == 9 and (8, c, t) in rows:
                twin = rows[8, c, t][i]
                assert (ob.impact, ob.energy) == (twin.impact, twin.energy)
                if twin.common:
                    assert ob == twin
            g[i] = ob
    expected: set[tuple[int, int, int]] = set()
    for line in plan.read_text().splitlines():
        if line.startswith("#") or not line:
            continue
        code, c, t, start, n, _ = map(int, line.split())
        for l in (8, 9) if code == 89 else (code,):
            key = (l, c, t)
            assert sorted(rows[key]) == list(range(start, start + n))
            expected.add(key)
    assert expected == set(rows)
    return {k: [v[i] for i in sorted(v)] for k, v in rows.items()}


def cell(g: Sequence[Observation], law: int, c: int, t: int, ch: int, pred: float) -> tuple[list[object], list[object]]:
    mask = 1 << ch
    n = len(g)
    h = sum(bool(o.valid & mask) for o in g)
    factor = scale(c, t)
    k = factor * h / n
    low, high = (v * factor for v in wilson(h, n))
    ref = reference(ch, t)
    a, d = RANGES[ch - 1]
    flag = ("proxy" if ch == 7 else "direct") + ("" if a <= t <= d else "_extrap")
    ratio = k / ref
    precise = int(h > 0 and low >= 0.7 * k and high <= 1.3 * k)
    rates: list[object] = [
        law,
        t,
        ch,
        n,
        h,
        k,
        low,
        high,
        ref,
        ratio,
        low / ref,
        high / ref,
        flag,
        int(1 / 3 <= ratio <= 3),
        int(low / ref >= 1 / 3 and high / ref <= 3),
        int(low / ref <= 3 and high / ref >= 1 / 3),
        precise,
        pred,
        int(0.1 <= k / pred <= 10),
        int(high < pred / 10 or low > 10 * pred),
        sensitivity(ch, t),
        k / sensitivity(ch, t),
    ]
    outer = [o for o in g if o.impact >= 0.9 * qct.RADIUS[c]]
    entry = [o for o in g if o.contact >= 0]
    formed = [o for o in g if o.seen & mask]
    separated = [o for o in g if o.separated & mask]
    seen_limit = sum(o.status == 2 and not o.valid for o in g)

    def hits(seq: Sequence[Observation]) -> int:
        return sum(bool(o.valid & mask) for o in seq)

    inner = [o for o in g if o.impact < 0.5 * qct.RADIUS[c]]
    above = [o for o in entry if o.energy >= CRESTS[ch - 1]]
    upper = wilson(hits(outer), len(outer))[1] * factor * 0.19 if outer else factor * 0.19
    j = CHANNELS[c].index(ch)
    stats: list[object] = [
        law,
        t,
        ch,
        qct.RADIUS[c],
        n,
        len(entry),
        sum(o.close >= 0 for o in g),
        len(formed),
        len(separated),
        h,
        sum((o.runs1, o.runs2)[j] > 1 for o in g),
        seen_limit,
        sum(o.status == 3 for o in g),
        len(outer),
        sum(o.contact >= 0 for o in outer),
        hits(outer),
        upper,
        max((o.impact for o in g if o.valid & mask), default=-1.0),
        len(inner),
        hits(inner),
        len(above),
        hits(above),
        sum(bool(o.seen & mask) for o in above),
        max(abs(o.drift) for o in g),
        sum(o.ticks for o in g),
        sum(o.common for o in g),
    ]
    return rates, stats


def write(path: str, header: str, rows: list[list[object]]) -> None:
    with Path(str(ROOT) + path).open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header.split())
        for r in rows:
            assert len(header.split()) == len(r)
            writer.writerow([f"{x:.9g}" if isinstance(x, float) else x for x in r])


def main(path: Path, supplement: Path | None = None) -> None:
    data = read(path, Path(str(ROOT) + "_plan.tsv"))
    reg = Path(str(ROOT) + "_REGISTRATION.md").read_text()
    pred: dict[tuple[int, int, int], float] = {}
    for line in reg.split("TRANSFER pred/ref\n")[1].split("\n\n")[0].splitlines():
        values = line.split()
        ch, t = int(values[0]), int(values[1])
        assert math.isclose(float(values[2]), reference(ch, t), rel_tol=1e-8)
        for i, law in enumerate((6, 8, 9)):
            pred[law, ch, t] = float(values[3 + 2 * i])
    rates: list[list[object]] = []
    stats: list[list[object]] = []
    pairs: list[list[object]] = []
    for (law, c, t), g in sorted(data.items()):
        for ch in CHANNELS[c]:
            rate, stat = cell(g, law, c, t, ch, pred[law, ch, t])
            rates.append(rate)
            stats.append(stat)
            if law == 9:
                counts = [0] * 4
                for u, v in zip(data[8, c, t], g, strict=True):
                    counts[2 * ((u.valid >> ch) & 1) + ((v.valid >> ch) & 1)] += 1
                pairs.append([ch, t, *counts])
    write(
        "_rates.tsv",
        "law T ch n hits k lo hi ref ratio ratio_lo ratio_hi status in3 wholly possible precise forecast in10 exclude10 ref_alt ratio_alt",
        rates,
    )
    write(
        "_diagnostics.tsv",
        "law T ch R n contact close formed separated kept restart limit pre_timeout outer outer_contact outer_kept outer_k95 max_hit_b inner inner_kept contact_above above_kept above_formed max_abs_dE ticks common",
        stats,
    )
    write("_pairs.tsv", "ch T neither only9 only8 both", pairs)
    if supplement:
        audit = read(supplement, Path(str(ROOT) + "_precision.tsv"))
        out: list[list[object]] = []
        for (law, c, t), g in sorted(audit.items()):
            assert len(CHANNELS[c]) == 1
            ch = CHANNELS[c][0]
            for desc, draw in [("audit", g), ("combined", data[law, c, t] + g)]:
                score, summary = cell(draw, law, c, t, ch, pred[law, ch, t])
                out.append([desc, *score[:12], score[16], *summary[13:18], summary[23], summary[25]])
        write(
            "_precision_results.tsv",
            "set law T ch n hits k lo hi ref ratio ratio_lo ratio_hi precise outer outer_contact outer_kept outer_k95 max_hit_b max_abs_dE common",
            out,
        )
    print(
        "rows",
        sum(map(len, data.values())),
        "common",
        sum(o.common for (l, _, _), g in data.items() if l == 8 for o in g),
    )
    print("max_abs_dE", max(abs(o.drift) for g in data.values() for o in g))
    for law in (6, 8, 9):
        rows = [r for r in rates if r[0] == law and r[1] == 1500]
        print(law, "in3 wholly possible precise", *[sum(int(str(r[k])) for r in rows) for k in range(13, 17)])
        for r in rows:
            m, lo, hi = (float(str(v)) for v in r[9:12])
            print(r[2], r[4], r[3], f"{m:.5g} [{lo:.5g},{hi:.5g}]")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
