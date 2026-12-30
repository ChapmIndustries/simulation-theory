"""Aggregate RM-15, RM-17, RM-19 or RM-21, including all nonreactive launches.

python -m experiments.rm15_score PRIMARY.tsv [SUPPLEMENT.tsv]
python -m experiments.rm15_score --rm17 PAIRED.tsv PLAN.tsv
python -m experiments.rm15_score --rm19 PAIRED.tsv runs/2026-12-30_rm17_plan.tsv
python -m experiments.rm15_score --rm21 PAIRED.tsv runs/2026-12-30_rm21
"""

from __future__ import annotations

import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from pathlib import Path
from random import Random
from statistics import median, stdev
from typing import NamedTuple

from experiments.reactive_md_rm15 import CHANNELS, LIMIT, RAW, WAIT, WITH_DIGEST, check_digest
from simtheory import kinetics_reference as kinetics
from simtheory import qct

ROOT = Path("runs/2026-12-29_rm15")
ROOT17 = Path("runs/2026-12-30_rm17")
ROOT19 = Path("runs/2026-12-30_rm19")
PLAN17_SHA = "9d373878e0a2d40a3eb0e933ffbf067509849f4e276a9b7b763baf4814ae4733"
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
    # Independent NIST cross-checks. RM-15 and RM-17 retain the Baulch gate.
    if ch == 4:
        return 2.81e-10 * math.exp(-3658 / (8.314472 * t))
    if ch == 5:
        return 1.10e-10 * math.exp(-8896 / (8.314472 * t))
    if ch == 6:
        return (7e12 * math.exp(550 / t) + 4.5e14 * math.exp(-5500 / t)) / 6.02214076e23
    return reference(ch, t)


def reference19(ch: int, t: int) -> tuple[float, str]:
    """XB within domain, then RM-15 NIST alternatives where available.

    See runs/2026-12-29_rm15.md, Benchmarks and uncertainty. The
    H+HO2 rows in XB's FFCM comparison have unverified T validity.
    """
    if ch not in range(1, 8) or t not in (1000, 1500, 2000):
        raise ValueError("outside RM-19 grid")
    if kinetics.RATES[ch].in_range(t):
        return kinetics.k(ch, t), "XB_B05_proxy" if ch == 7 else "XB_B05"
    if ch in (4, 5):  # 300–2500 K, 1986TSA/HAM1087:218 and :217
        return sensitivity(ch, t), "NIST_TH86"
    if ch == 6:  # 1000 K, 2013HON/LAM565-571:1 combined fit
        return sensitivity(ch, t), "NIST_Hong"
    if ch == 7 and t == 2000:  # descriptive only
        return reference(ch, t), "XB_B05_proxy_extrap"
    raise ValueError("missing RM-19 reference")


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


def check19(c: int, t: int, i: int, ob: Observation) -> None:
    """Check the frozen launch prefix independently of the paired equality test."""
    rng = Random(((1520261229 * 10000 + t) * 8 + c) * 10000000 + i)
    assert ob.impact == qct.RADIUS[c] * math.sqrt(rng.random()), "wrong seed or disk"
    assert ob.energy == -qct.KB * t * (math.log(1 - rng.random()) + math.log(1 - rng.random())), "wrong energy"
    assert ob.common in (0, 1) and ob.status in range(4)
    assert 0 < ob.ticks and -1 <= ob.contact <= min(ob.ticks, 10 * LIMIT)
    assert ob.close == -1 or 0 <= ob.contact <= ob.close <= ob.ticks
    assert ob.contact >= 0 or not ob.seen
    assert (ob.status == 1) == bool(ob.valid & 126)  # #7 residence can coexist with later exchange
    if ob.status == 0:
        assert ob.ticks % 16 == 0
    elif ob.status == 3:
        assert ob.contact == -1 and ob.ticks == 10 * LIMIT
    else:
        assert ob.contact >= 0 and (WAIT if ob.status == 1 else LIMIT) <= ob.ticks - ob.contact <= LIMIT + WAIT
    if c == 3:
        assert ob.valid in (0, 1 << 4, 1 << 5), "nonexclusive branches"
    for j, (best, runs) in enumerate(((ob.best1, ob.runs1), (ob.best2, ob.runs2))):
        if j >= len(CHANNELS[c]):
            assert best == runs == 0
            continue
        ch = CHANNELS[c][j]
        assert 0 <= runs <= ob.ticks and 0 <= best <= ob.ticks
        assert ch == 7 or best <= WAIT
        assert (runs > 0) == bool(ob.separated & (1 << ch))
        assert not best or runs > 0


def read(path: Path, plan: Path, *, coupled: bool = False) -> dict[tuple[int, int, int], list[Observation]]:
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
            if coupled:
                check19(c, t, i, ob)
            g[i] = ob
    expected: dict[tuple[int, int, int], set[int]] = defaultdict(set)
    for line in plan.read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        code, c, t, start, n, chunk = map(int, line.split())
        assert n > 0 and chunk > 0 and 0 <= start < start + n <= 10_000_000
        for law in {89: (8, 9), 910: (9, 11 if coupled else 10)}.get(code, (code,)):
            indices = expected[law, c, t]
            window = range(start, start + n)
            assert indices.isdisjoint(window), "overlapping plan"
            indices.update(window)
    assert rows.keys() == expected.keys(), "group coverage"
    for key, g in rows.items():
        assert g.keys() == expected[key], "index coverage"
        law, c, t = key
        if law in (10, 11) or (law == 9 and (8, c, t) in rows):
            control = rows[9 if law == 11 else law - 1, c, t]
            assert g.keys() == control.keys(), "unmatched seeds"
            for i, ob in g.items():
                twin = control[i]
                assert (ob.impact, ob.energy) == (twin.impact, twin.energy), "unmatched launches"
                if coupled:
                    assert ob.common == twin.common, "inconsistent shared-path flag"
                if digests:
                    assert digests[law, c, t, i] == digests[9 if law == 11 else law - 1, c, t, i], "unmatched starts"
                if twin.common:
                    assert ob == twin
    return {k: [v[i] for i in sorted(v)] for k, v in rows.items()}


def cell(
    g: Sequence[Observation], law: int, c: int, t: int, ch: int, pred: float | None, *, coupled: bool = False
) -> tuple[list[object], list[object]]:
    mask = 1 << ch
    n = len(g)
    h = sum(bool(o.valid & mask) for o in g)
    factor = scale(c, t)
    k = factor * h / n
    low, high = (v * factor for v in wilson(h, n))
    if coupled:
        ref, flag = reference19(ch, t)
        alt = reference(ch, t)
    else:
        ref = reference(ch, t)
        a, d = RANGES[ch - 1]
        flag = ("proxy" if ch == 7 else "direct") + ("" if a <= t <= d else "_extrap")
        alt = sensitivity(ch, t)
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
    rates.extend([alt, k / alt])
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


def summarize(
    data: Campaign, root: Path, pred: dict[tuple[int, int, int], float] | None = None, *, coupled: bool = False
) -> list[list[object]]:
    control, trial = (8, 9) if pred is not None else (9, 11 if coupled else 10)
    rates: list[list[object]] = []
    stats: list[list[object]] = []
    pairs: list[list[object]] = []
    for (law, c, t), g in sorted(data.items()):
        for ch in CHANNELS[c]:
            rate, stat = cell(g, law, c, t, ch, pred[law, ch, t] if pred is not None else None, coupled=coupled)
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
        + ("ref_B05 ratio_B05" if coupled else "ref_alt ratio_alt"),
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


def gate19(ratios: dict[int, float], h4: int, h5: int) -> tuple[int, bool, bool, bool]:
    """Count events, without doubling the 2OH product or excluding any zero cell."""
    if ratios.keys() != set(range(1, 8)) or any(v < 0 or not math.isfinite(v) for v in ratios.values()):
        raise ValueError("seven finite nonnegative ratios required")
    if min(h4, h5) < 0 or (h4 > 0) != (ratios[4] > 0) or (h5 > 0) != (ratios[5] > 0):
        raise ValueError("inconsistent branch counts")
    points = sum(1 / 3 <= r <= 3 for r in ratios.values())
    split = ratios[4] >= 1 / 3
    branch = h4 > 0 and h4 >= 2 * h5
    return points, split, branch, points >= 6 and split and branch


def report19(rates: list[list[object]], root: Path) -> None:
    """Decide on unrounded points. Wilson intervals and the old ratios are descriptive."""
    gates: list[list[object]] = []
    for law in (9, 11):
        rows = {int(str(r[2])): r for r in rates if r[0] == law and r[1] == 1500}
        assert rows[4][3] == rows[5][3]
        h4, h5 = (int(str(rows[ch][4])) for ch in (4, 5))
        odds = h4 / h5 if h5 else ("inf" if h4 else "NA")
        share = h4 / (h4 + h5) if h4 + h5 else "NA"
        lo, hi = wilson(h4, h4 + h5) if h4 + h5 else ("NA", "NA")
        for source, column in (("selected", 9), ("B05_extrap", -1)):
            ratios = {ch: float(str(r[column])) for ch, r in rows.items()}
            points, split, branch, passed = gate19(ratios, h4, h5)
            role = ("control" if law == 9 else "primary") if column == 9 else "sensitivity"
            verdict = "PASS" if passed else "FAIL"
            gates.append([law, 1500, role, source, points, ratios[4], int(split), h4, h5, odds, int(branch),
                          share, lo, hi, verdict])
            print("RM-19", role, law, source, points, "of 7", "ratio4", ratios[4], "hits4:5", h4, h5, verdict)
    write("_gate.tsv", "law T role reference in3 ratio4 split_ok h4 h5 odds4_5 branch_ok share4 lo hi verdict",
          gates, root)


def rm19(path: Path, plan: Path) -> None:
    if hashlib.sha256(plan.read_bytes()).hexdigest() != PLAN17_SHA:
        raise ValueError("expected the frozen RM-17 plan unchanged")
    data = read(path, plan, coupled=True)
    assert data.keys() == {(law, c, t) for law in (9, 11) for c in range(5) for t in (1000, 1500, 2000)}
    payload = path.read_bytes()
    lines = payload.splitlines(True)
    assert len(lines) - 1 == sum(map(len, data.values())) == 88460
    print("rows", len(lines) - 1, "max_abs_dE", max(abs(o.drift) for g in data.values() for o in g))
    print("raw_sha256", hashlib.sha256(payload).hexdigest())
    print("sorted_rows_sha256", hashlib.sha256(b"".join(sorted(lines))).hexdigest())
    for law in (9, 11):
        group = [lines[0]] + [line for line in lines[1:] if line.startswith(f"{law}\t".encode())]
        assert len(group) - 1 == 44230
        print(law, "sorted_with_header", len(group) - 1, hashlib.sha256(b"".join(sorted(group))).hexdigest())
    rates = summarize(data, ROOT19, coupled=True)
    report(rates, (9, 11))
    report19(rates, ROOT19)


N21 = (128, 128, 128, 3300, 128)
ARMS21 = ((9, 300), (9, 2000), (14, 300), (14, 2000))
RAW21 = "law case index deadline seed start_sha256 b E tick kind contact split formation rupture links valid spin dE"


class Window21(NamedTuple):
    tick: int
    kind: int
    contact: int
    split: int
    formation: int
    rupture: int
    links: int
    valid: int
    spin: int
    drift: float

    def chain(self) -> bool:
        # OO and opposite OH arms, using permanent H,H,O,O ordering.
        return any(self.links & m == m for m in (1 << 13 | 1 << 2 | 1 << 8, 1 << 13 | 1 << 3 | 1 << 7))

    def fate(self) -> str:
        if self.kind == 0:
            return "intact" if self.chain() else "unresolved"
        return {1: "escape", 2: "return", 4: "2OH", 5: "H2_O2", 6: "H2O_O"}[self.kind]

    def terminal_graph(self) -> bool:
        """Require the final links implied by a confirmed partition or escape."""
        hh, a, b, c, d, oo = (1 << k for k in (1, 2, 3, 7, 8, 13))
        if self.kind == 1:
            return self.links == c | oo
        if self.kind == 2:
            return self.links ^ oo in (a, b, a | b, c, d, c | d)
        if self.kind == 4:
            return self.links in (a | d, b | c)
        if self.kind == 5:
            return self.links == hh | oo
        if self.kind == 6:
            return self.links & ~hh in (a | c, b | d)
        return self.kind == 0


def _check21(w: Window21, c: int, deadline: int, law: int, seed: int) -> None:
    end = math.floor(deadline / qct.DT)
    if w.kind == 3:
        raise ValueError("RM-21 precontact guard exhausted")
    if not math.isfinite(w.drift) or w.tick < 0 or not -1 <= w.contact <= min(10 * LIMIT, w.tick):
        raise ValueError("RM-21 invalid clock or energy")
    if w.contact >= 0 and w.tick - w.contact > end + WAIT:
        raise ValueError("RM-21 after deadline plus hold")
    if c != 3:
        if (w.split, w.formation, w.rupture, w.links, w.spin) != (-1, -1, -1, -1, 0):
            raise ValueError("RM-21 tagged spectator")
        if w.kind not in (0, 1, 2) or w.valid & ~sum(1 << ch for ch in CHANNELS[c]):
            raise ValueError("RM-21 spectator status")
        if (w.kind == 1) != bool(w.valid & 126) or (w.valid and w.contact < 0):
            raise ValueError("RM-21 spectator bits")
        if w.kind == 0 and w.tick % 16 or w.kind == 2 and (w.contact < 0 or w.tick - w.contact < end):
            raise ValueError("RM-21 spectator stop")
        return
    spin = 0
    if law == 14 and w.contact >= 0:
        h = hashlib.blake2b(bytes(8), digest_size=32, key=seed.to_bytes(16, "little"), person=b"st-chem-v13")
        spin = 3 if h.digest()[0] & 3 else 1
    if w.spin != spin or w.valid or w.links & ~sum(1 << k for k in (1, 2, 3, 7, 8, 13)) or not w.terminal_graph():
        raise ValueError("RM-21 spin or graph")
    if w.kind in (2, 4, 5, 6):
        if w.contact < 0 or not 0 <= w.split <= end or w.contact + w.split + WAIT != w.tick:
            raise ValueError("RM-21 retained clock")
    elif w.kind == 0:
        if w.split != -1 or w.contact < 0 or w.tick - w.contact < end:
            raise ValueError("RM-21 censor")
    elif w.kind != 1 or w.tick % 16 or w.split != -1:
        raise ValueError("RM-21 escape")
    if w.formation == -1:
        if w.rupture != -1 or w.chain():
            raise ValueError("RM-21 missing formation")
    else:
        if not 0 <= w.contact <= w.formation <= w.tick:
            raise ValueError("RM-21 formation order")
        if w.rupture != -1 and not w.formation < w.rupture <= w.tick:
            raise ValueError("RM-21 rupture order")
        if w.rupture == -1 and not w.links & (1 << 13):
            raise ValueError("RM-21 missing rupture")
        if w.kind == 4 and not w.formation < w.rupture <= w.contact + w.split:
            raise ValueError("RM-21 retained fission order")


def read21(raw: Path) -> dict[tuple[int, int, int, int], Window21]:
    """Independently check plan, sampling prefix and draw. Never filter a launch."""
    data: dict[tuple[int, int, int, int], Window21] = {}
    starts: dict[tuple[int, int], str] = {}
    with raw.open() as f:
        it = csv.reader(f, delimiter="\t")
        if next(it, []) != RAW21.split():
            raise ValueError("RM-21 header")
        for row in it:
            if len(row) != 18:
                raise ValueError("RM-21 width")
            law, c, i, d, seed = map(int, row[:5])
            if (law, d) not in ARMS21 or c not in range(5) or i not in range(N21[c]):
                raise ValueError("RM-21 unexpected key")
            key = law, d, c, i
            if key in data or seed != 2120261230000000 + 1000000 * c + i:
                raise ValueError("RM-21 duplicate or seed")
            check_digest(row[5])
            g = Random(seed)
            impact = qct.RADIUS[c] * math.sqrt(g.random())
            energy = -qct.KB * 1500 * (math.log(1 - g.random()) + math.log(1 - g.random()))
            if tuple(map(float, row[6:8])) != (impact, energy) or starts.setdefault((c, i), row[5]) != row[5]:
                raise ValueError("RM-21 launch mismatch")
            w = Window21._make((*map(int, row[8:-1]), float(row[-1])))
            _check21(w, c, d, law, seed)
            data[key] = w
    if len(data) != 4 * sum(N21) or len(set(starts.values())) != sum(N21):
        raise ValueError("RM-21 incomplete plan or repeated start")
    for c, i in starts:
        a, b, x, y = (data[law, d, c, i] for law, d in ARMS21)
        if len({w.contact for w in (a, b, x, y)}) != 1:
            raise ValueError("RM-21 first contact disagreement")
        for early, late in ((a, b), (x, y)):
            if early.tick > late.tick or (early.kind != (0 if c == 3 else 2) and early != late):
                raise ValueError("RM-21 incompatible windows")
    return data


def gate21(h4: int, h5: int, spectators_ok: bool, *, extrapolate: bool = False) -> tuple[float, float, bool, bool, bool]:
    """One decision uses the unrounded, in-range ratios. Zero denominator fails."""
    if min(h4, h5) < 0 or h4 + h5 > N21[3]:
        raise ValueError("RM-21 branch counts")
    r4, r5 = (reference(ch, 1500) if extrapolate else reference19(ch, 1500)[0] for ch in (4, 5))
    rate = scale(3, 1500) * h4 / N21[3] / r4
    branch = h4 / h5 / (r4 / r5) if h5 else (math.inf if h4 else math.nan)
    ok4, ok45 = 1 / 3 <= rate <= 3, 0.5 <= branch <= 2
    return rate, branch, ok4, ok45, ok4 and ok45 and spectators_ok


def _times21(g: list[Window21], law: int, d: int) -> list[list[object]]:
    formed = [w for w in g if w.formation >= 0]
    lost = [(w.rupture - w.formation) * qct.DT for w in formed if w.rupture >= 0]
    split = [(w.contact + w.split - w.formation) * qct.DT for w in formed if w.kind == 4]
    rows: list[list[object]] = []
    for name, times in (("OO_loss", lost), ("retained_2OH", split)):
        bins = Counter(next(u for u in (50, 100, 200, 300, 500, 1000, 2000, math.inf) if t <= u) for t in times)
        rows.append([law, d, name, len(g) - len(formed), len(formed), len(formed) - len(times), len(times),
                     median(times) if times else "NA", *(bins[u] for u in (50, 100, 200, 300, 500, 1000, 2000, math.inf))])
    return rows


def score21(raw: Path, output_base: Path) -> None:
    data = read21(raw)
    print("RM-21 rows", len(data), "sha256", hashlib.sha256(raw.read_bytes()).hexdigest())
    tables: dict[str, list[list[object]]] = defaultdict(list)
    spectators_ok = True
    for d in (300, 2000):
        for c in (0, 1, 2, 4):
            pairs = [(data[9, d, c, i], data[14, d, c, i]) for i in range(N21[c])]
            for ch in CHANNELS[c]:
                mismatch = sum(bool((a.valid ^ b.valid) & (1 << ch)) for a, b in pairs)
                spectators_ok &= mismatch == 0
                tables["controls"].append([d, ch, N21[c], mismatch, sum(a != b for a, b in pairs)])

    flags: dict[tuple[int, int], list[int]] = {}
    for law, d in ARMS21:
        for c, n in enumerate(N21):
            group = [data[law, d, c, i] for i in range(n)]
            factor = scale(c, 1500)
            for ch in CHANNELS[c]:
                hits = sum(w.kind == ch if c == 3 else bool(w.valid & (1 << ch)) for w in group)
                lo, hi = wilson(hits, n)
                k = factor * hits / n
                ref, label = reference19(ch, 1500)
                b05 = reference(ch, 1500)
                tables["rates"].append([law, d, ch, n, hits, k, lo*factor, hi*factor, label, ref, k/ref,
                                        b05, k/b05, max(abs(w.drift) for w in group)])
        g = [data[law, d, 3, i] for i in range(N21[3])]
        flags[law, d] = [int(w.kind == 4) for w in g]
        tables["times"].extend(_times21(g, law, d))
        for tag in ([-1, 0, 1, 3] if law == 14 else [-1]):
            sub = [w for w in g if tag == -1 or w.spin == tag]
            cnt = Counter(w.fate() for w in sub)
            tables["fates"].append([law, d, "all" if tag == -1 else tag, len(sub), sum(w.contact >= 0 for w in sub),
                                    cnt["2OH"], cnt["H2_O2"], cnt["H2O_O"], cnt["escape"] + cnt["return"],
                                    cnt["escape"], cnt["return"], cnt["intact"], cnt["unresolved"],
                                    sum(w.kind == 4 and w.formation < 0 for w in sub)])
        h4, h5 = sum(flags[law, d]), sum(w.kind == 5 for w in g)
        odds = h4 / h5 if h5 else (math.inf if h4 else math.nan)
        interval = wilson(h4, h4 + h5) if h4 + h5 else (math.nan, math.nan)
        for extrapolated in (False, True):
            r, b, ok4, ok45, passed = gate21(h4, h5, spectators_ok, extrapolate=extrapolated)
            role = "primary" if (law, d) == (14, 2000) and not extrapolated else "descriptive"
            ref4, ref5 = (reference(ch, 1500) if extrapolated else reference19(ch, 1500)[0] for ch in (4, 5))
            tables["gate"].append([law, d, role, "B05_extrap" if extrapolated else "TH86", h4, h5, r, odds,
                                   *(p / (1 - p) if p != 1 else math.inf for p in interval), ref4/ref5, b,
                                   int(ok4), int(ok45), int(spectators_ok), "PASS" if passed else "FAIL"])

    a, b0, x, y = (flags[arm] for arm in ARMS21)
    for contrast, v, u in (("spin_300", x, a), ("spin_2000", y, b0), ("time_9", b0, a), ("time_14", y, x)):
        delta = [j - i for i, j in zip(u, v, strict=True)]
        tables["pairs"].append([contrast, len(delta), delta.count(1), delta.count(-1), sum(delta)/len(delta),
                                stdev(delta)/math.sqrt(len(delta))])
    dd = [(s2 - s1) - (t2 - t1) for t1, t2, s1, s2 in zip(a, b0, x, y, strict=True)]
    tables["pairs"].append(["interaction", len(dd), "-", "-", sum(dd)/len(dd), stdev(dd)/math.sqrt(len(dd))])

    headers = {
        "rates": "law fs ch n hits k k_lo k_hi reference ref ratio B05 ratio_B05 max_abs_dE",
        "controls": "fs ch n event_mismatches record_mismatches",
        "fates": "law fs spin n contacts twoOH H2_O2 water_O back escape confirmed_back intact unresolved direct_twoOH",
        "times": "law fs endpoint no_formation formed missing_given_formed n median_fs le50 le100 le200 le300 le500 le1000 le2000 gt2000",
        "gate": "law fs role reference h4 h5 ratio4 odds lo hi ref_odds ratio_odds rate_ok odds_ok spectators_ok criteria",
        "pairs": "contrast n gains4 losses4 difference paired_SE",
    }
    for name, header in headers.items():
        suffix = "_" + name + ".tsv"
        write(suffix, header, tables[name], output_base)
        print(Path(str(output_base) + suffix).read_text(), end="")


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
    elif sys.argv[1:2] == ["--rm19"]:
        _, _, raw, plan = sys.argv
        rm19(Path(raw), Path(plan))
    elif sys.argv[1:2] == ["--rm21"]:
        _, _, raw, base = sys.argv
        score21(Path(raw), Path(base))
    elif sys.argv[1:] == ["--reference-audit"]:
        reference_audit()
    else:
        main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
