"""Aggregate RM-15 or RM-17, including all nonreactive launches.

python -m experiments.rm15_score PRIMARY.tsv [SUPPLEMENT.tsv]
python -m experiments.rm15_score --rm17 PAIRED.tsv PLAN.tsv
"""

from __future__ import annotations

import csv
import hashlib
import math
import sys
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from experiments.reactive_md_rm15 import CHANNELS, RAW, WAIT, WITH_DIGEST, check_digest
from simtheory import kinetics_reference as kinetics
from simtheory import qct

ROOT = Path("runs/2026-12-29_rm15")
ROOT17 = Path("runs/2026-12-30_rm17")
RANGES = tuple(kinetics.RATES[i].valid_K for i in range(1, 8))
# Common translation-only diagnostic thresholds from RM-15, independent of law.
CRESTS = (0.244, 0.590, 0.706, 0, 0.158, 0, 0)


def reference(ch: int, t: int) -> float:
    """Only the seven registered Baulch expressions, including frozen extrapolations."""
    if ch not in range(1, 8):
        raise ValueError("RM-15 channel")
    return kinetics.k(ch, t, extrapolate=True)


def reference_audit() -> None:
    """Independent comparison. Does not write or rescore any RM-15 result."""
    print("ch\tT_K\tunits\tlimit\tk\tstatus\ttrial_unverified_T\trelease_unverified_T")
    for ch, row in kinetics.RATES.items():
        for t in (1000, 1500, 2000):
            alt = (kinetics.ffcm_k(ch, t, "trial"), kinetics.ffcm_k(ch, t, "release")) if ch in (4, 5, 6) else None
            print(ch, t, row.units, row.limit, row.k(t, extrapolate=True),
                  "in_range" if row.in_range(t) else "extrap", *(alt or (".", ".")), sep="\t")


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
    if not __debug__:
        raise RuntimeError("coverage checks require assertions")
    rows: dict[tuple[int, int, int], dict[int, Observation]] = defaultdict(dict)
    digests: dict[tuple[int, int, int, int], str] = {}
    with path.open() as f:
        it = csv.reader(f, delimiter="\t")
        header = next(it)
        assert header in (RAW, WITH_DIGEST)
        for row in it:
            assert len(row) == len(header)
            law, c, t, i = map(int, row[:4])
            if header == WITH_DIGEST:
                digest = row.pop()
                check_digest(digest)
                digests[law, c, t, i] = digest
            g = rows[law, c, t]
            assert i not in g
            ob = Observation._make((float(row[4]), float(row[5]), *map(int, row[6:-1]), float(row[-1])))
            assert 0 <= c < len(CHANNELS) and 0 <= ob.impact <= qct.RADIUS[c] and ob.energy >= 0
            assert math.isfinite(ob.energy) and math.isfinite(ob.drift)
            assert not ob.seen & ~sum(1 << ch for ch in CHANNELS[c])
            assert not (ob.valid & ~ob.separated or ob.separated & ~ob.seen)
            for j, ch in enumerate(CHANNELS[c]):
                assert bool(ob.valid & (1 << ch)) == ((ob.best1, ob.best2)[j] >= WAIT)
            g[i] = ob
    expected: dict[tuple[int, int, int], set[int]] = defaultdict(set)
    for line in plan.read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        code, c, t, start, n, chunk = map(int, line.split())
        assert n > 0 and chunk > 0 and 0 <= start < start + n <= 10_000_000
        for law in {89: (8, 9), 910: (9, 10)}.get(code, (code,)):
            indices = expected[law, c, t]
            window = range(start, start + n)
            assert indices.isdisjoint(window), "overlapping plan"
            indices.update(window)
    assert rows.keys() == expected.keys(), "group coverage"
    for key, g in rows.items():
        assert g.keys() == expected[key], "index coverage"
        law, c, t = key
        if law == 10 or (law == 9 and (8, c, t) in rows):
            control = rows[law - 1, c, t]
            assert g.keys() == control.keys(), "unmatched seeds"
            for i, ob in g.items():
                twin = control[i]
                assert (ob.impact, ob.energy) == (twin.impact, twin.energy), "unmatched launches"
                if digests:
                    assert digests[law, c, t, i] == digests[law - 1, c, t, i], "unmatched starts"
                if twin.common:
                    assert ob == twin
    return {k: [v[i] for i in sorted(v)] for k, v in rows.items()}


def cell(
    g: Sequence[Observation], law: int, c: int, t: int, ch: int, pred: float | None
) -> tuple[list[object], list[object]]:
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
    ]
    if pred is not None:
        rates.extend([pred, int(0.1 <= k / pred <= 10), int(high < pred / 10 or low > 10 * pred)])
    rates.extend([sensitivity(ch, t), k / sensitivity(ch, t)])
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


def write(path: str, header: str, rows: list[list[object]], root: Path = ROOT) -> None:
    with Path(str(root) + path).open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header.split())
        for r in rows:
            assert len(header.split()) == len(r)
            writer.writerow([f"{x:.9g}" if isinstance(x, float) else x for x in r])


Campaign = dict[tuple[int, int, int], list[Observation]]


def summarize(data: Campaign, root: Path, pred: dict[tuple[int, int, int], float] | None = None) -> list[list[object]]:
    control, trial = (8, 9) if pred is not None else (9, 10)
    rates: list[list[object]] = []
    stats: list[list[object]] = []
    pairs: list[list[object]] = []
    for (law, c, t), g in sorted(data.items()):
        for ch in CHANNELS[c]:
            rate, stat = cell(g, law, c, t, ch, pred[law, ch, t] if pred is not None else None)
            rates.append(rate)
            stats.append(stat)
            if law == trial:
                counts = [0] * 4
                for u, v in zip(data[control, c, t], g, strict=True):
                    counts[2 * ((u.valid >> ch) & 1) + ((v.valid >> ch) & 1)] += 1
                pairs.append([ch, t, *counts])
    forecast = "forecast in10 exclude10 " if pred is not None else ""
    write(
        "_rates.tsv",
        "law T ch n hits k lo hi ref ratio ratio_lo ratio_hi status in3 wholly possible precise "
        + forecast
        + "ref_alt ratio_alt",
        rates,
        root,
    )
    write(
        "_diagnostics.tsv",
        "law T ch R n contact close formed separated kept restart limit pre_timeout outer outer_contact outer_kept outer_k95 max_hit_b inner inner_kept contact_above above_kept above_formed max_abs_dE ticks common",
        stats,
        root,
    )
    write("_pairs.tsv", f"ch T neither only{trial} only{control} both", pairs, root)
    return rates


def report(rates: list[list[object]], laws: Sequence[int]) -> None:
    for law in laws:
        rows = [r for r in rates if r[0] == law and r[1] == 1500]
        print(law, "in3 wholly possible precise", *[sum(int(str(r[k])) for r in rows) for k in range(13, 17)])
        for r in rows:
            m, lo, hi = (float(str(v)) for v in r[9:12])
            print(r[2], r[4], r[3], f"{m:.5g} [{lo:.5g},{hi:.5g}]")

        if law == 10:
            assert sorted(int(str(r[2])) for r in rows) == list(range(1, 8))
            passed = sum(r[13] == 1 for r in rows) >= 6 and sum(r[16] == 1 for r in rows) >= 4
            print("RM-17", "PASS" if passed else "FAIL")


def rm17(path: Path, plan: Path) -> None:
    data = read(path, plan)
    assert data.keys() == {(law, c, t) for law in (9, 10) for c in range(5) for t in (1000, 1500, 2000)}
    payload = path.read_bytes()
    print("rows", sum(map(len, data.values())), "max_abs_dE", max(abs(o.drift) for g in data.values() for o in g))
    print("raw_sha256", hashlib.sha256(payload).hexdigest())
    print("sorted_rows_sha256", hashlib.sha256(b"".join(sorted(payload.splitlines(True)))).hexdigest())
    report(summarize(data, ROOT17), (9, 10))


def main(path: Path, supplement: Path | None = None) -> None:
    data = read(path, Path(str(ROOT) + "_plan.tsv"))
    lines = path.read_bytes().splitlines(True)
    print("sorted_rows_sha256", hashlib.sha256(b"".join(sorted(lines))).hexdigest())
    for law in (6, 8, 9):
        group = [lines[0]] + [line for line in lines[1:] if line.startswith(f"{law}\t".encode())]
        print(law, "sorted_with_header", len(group) - 1, hashlib.sha256(b"".join(sorted(group))).hexdigest())
    reg = Path(str(ROOT) + "_REGISTRATION.md").read_text()
    pred: dict[tuple[int, int, int], float] = {}
    for line in reg.split("TRANSFER pred/ref\n")[1].split("\n\n")[0].splitlines():
        values = line.split()
        ch, t = int(values[0]), int(values[1])
        assert math.isclose(float(values[2]), reference(ch, t), rel_tol=1e-8)
        for i, law in enumerate((6, 8, 9)):
            pred[law, ch, t] = float(values[3 + 2 * i])
    rates = summarize(data, ROOT, pred)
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
    report(rates, (6, 8, 9))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--rm17"]:
        _, _, raw, plan = sys.argv
        rm17(Path(raw), Path(plan))
    elif sys.argv[1:] == ["--reference-audit"]:
        reference_audit()
    else:
        main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
