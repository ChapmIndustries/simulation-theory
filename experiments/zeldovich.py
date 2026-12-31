"""Zeldovich campaigns. Compile experiments/zeldovich.cpp as experiments/_air.so."""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import multiprocessing as mp
from collections import Counter
from collections.abc import Sequence
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import cache
from pathlib import Path

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.zeldovich_core import (
    COUNTS as COUNTS,
    LIMIT as LIMIT,
    PIN as PIN,
    PREFIX as PREFIX,
    PROPOSAL as PROPOSAL,
    WAIT as WAIT,
    _knots,
    _library,
    check_pin as check_pin,
    launch as launch,
    native as native,
)

TEMPS = (2000, 2500, 3000)
RAW = "case index b E K gap ticks fate contact seen started pair dE root".split()
Row = tuple[int | float | str, ...]


def save(path: Path, header: list[str], rows: list[Row]) -> None:
    with path.open("x", encoding="ascii", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)
    print(path, hashlib.sha256(path.read_bytes()).hexdigest())
    print(path.read_text(), end="")


def statics(prefix: Path) -> None:
    rows: list[Row] = []
    for name, sp, re, freq, d0, zero in (
        ("N2", (2, 2), 1.097685, 2358.57, 78691.09, 1175.7037175),
        ("NO", (2, 1), 1.15077, 1904.204, 52396.92, 948.58325),
    ):

        def energy(r: int, species: tuple[int, int] = sp) -> int:
            frame = air.Frame(16 * b.Q, species, (b.ZERO, (r, 0, 0)), (b.ZERO, b.ZERO))
            return frame.forces().potential

        lo, hi = round(0.8 * b.Q), round(1.4 * b.Q)
        while hi - lo > 4096:
            a, c = lo + (hi - lo) // 3, hi - (hi - lo) // 3
            if energy(a) <= energy(c):
                hi = c
            else:
                lo = a
        radii = range(lo, hi + 1, 8)
        best = min(map(energy, radii))
        minima = [v for v in radii if energy(v) == best]
        r = (minima[0] + minima[-1]) // 2
        de = (energy(3 * b.Q) - best) / b.U
        m, n = (air.MASS[e] for e in sp)
        mu = m * n / (1024 * (m + n))

        def harmonic(h: int, center: int = r, reduced: float = mu) -> float:
            k = (energy(center + h) + energy(center - h) - 2 * energy(center)) / b.U / (h / b.Q) ** 2
            return math.sqrt(k / (qct.AMU * reduced)) * 1e15 / (math.tau * 2.99792458e10)

        ev = 100 * 6.62607015e-34 * 299792458 / 1.602176634e-19
        for label, measured, reference in (
            ("re_A", r / b.Q, re),
            ("De_eV", de, (d0 + zero) * ev),
            ("D0_proxy_eV", de - zero * ev, d0 * ev),
            ("omega_cm-1", harmonic(round(0.0005 * b.Q)), freq),
            ("omega_check_cm-1", harmonic(round(0.001 * b.Q)), freq),
        ):
            rows.append((name, label, measured, reference, 100 * (measured / reference - 1)))
    save(Path(f"{prefix}_statics.tsv"), "species quantity model reference signed_pct".split(), rows)


def one(key: tuple[int, int]) -> Row:
    c, i = key
    frame, impact, E, K, gap = launch(c, i)
    obs, end = native(c, frame)
    return c, i, impact, E, K, gap, *obs, float(end.energy() - frame.energy()), frame.root()


def campaign(path: Path, workers: int) -> None:
    keys = [(c, i) for c in COUNTS for i in range(COUNTS[c])]
    for kind in (2, 4, 5):
        _knots(kind)
    _library()
    digest = hashlib.sha256()
    with path.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(RAW)
        for n, row in enumerate(pool.imap(one, keys, chunksize=64), 1):
            out.writerow(row)
            digest.update(f"{row[0]} {row[1]} {row[-1]}\n".encode("ascii"))
            if n % 10000 == 0:
                f.flush()
                print(n, "completed", flush=True)
    print("starts", digest.hexdigest())
    print("raw", path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())


def reference(c: int, temp: int) -> float:
    if c not in COUNTS or temp not in TEMPS:
        raise ValueError("reference range")
    return 3e-10 * math.exp(-38400 / temp) if c == 6 else 9.7e-15 * temp**1.01 * math.exp(-3120 / temp)


def weights(tp: int, t: int, gap: float, kinetic: float) -> tuple[float, float]:
    delta = (1 / t - 1 / tp) / qct.KB
    return math.exp(-gap * delta), (tp / t) ** 3.5 * math.exp(-kinetic * delta)


def activation(rates: list[float]) -> float | None:
    if len(rates) != 3 or any(not math.isfinite(k) or k <= 0 for k in rates):
        return None
    x = [1 / t for t in TEMPS]
    dx = [v - sum(x) / 3 for v in x]
    return -sum(d * math.log(y) for d, y in zip(dx, rates, strict=True)) / sum(d * d for d in dx)


def passes(a: float, d: float, slope: float | None) -> bool:
    return 1 / 3 <= a <= 3 and 1 / 3 <= d <= 3 and slope is not None and abs(slope - 38400) <= 5760


def jackknife(values: Sequence[float | None]) -> float | None:
    a = [v for v in values if v is not None]
    if len(a) != 30:
        return None
    mean = math.fsum(a) / 30
    return math.sqrt(29 / 30 * math.fsum((x - mean) ** 2 for x in a))


def read(path: Path) -> dict[int, list[dict[str, str]]]:
    raw: dict[int, list[dict[str, str]]] = {c: [] for c in COUNTS}
    with path.open(encoding="ascii") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != RAW:
            raise ValueError("header")
        for c, n in COUNTS.items():
            for i in range(n):
                r = next(reader, None)
                if r is None or None in r or (int(r["case"]), int(r["index"])) != (c, i):
                    raise ValueError("trajectory key")
                if len(bytes.fromhex(r["root"])) != 32 or not all(
                    math.isfinite(float(r[k])) for k in ("b", "E", "K", "gap", "dE")
                ):
                    raise ValueError("corrupt trajectory")
                t, fate, contact, seen, started, pair = (int(r[k]) for k in RAW[6:12])
                if (
                    not 0 <= float(r["b"]) <= 3
                    or min(float(r[k]) for k in ("E", "K", "gap")) < 0
                    or fate not in range(4)
                    or not -1 <= contact <= t
                    or seen not in (0, 1)
                    or started not in (0, 1)
                    or started > seen
                    or pair not in (0, 1, 2)
                    or not 0 <= t <= 10 * LIMIT + LIMIT + WAIT
                    or (
                        fate == 1
                        and (contact < 0 or not started or not pair or not WAIT <= t - contact <= LIMIT + WAIT)
                    )
                    or (fate == 2 and (contact < 0 or not LIMIT <= t - contact <= LIMIT + WAIT))
                    or (fate == 3 and (contact != -1 or t != 10 * LIMIT))
                ):
                    raise ValueError("outcome")
                raw[c].append(r)
        if next(reader, None) is not None:
            raise ValueError("trailing row")
    return raw


def score(path: Path, prefix: Path) -> None:
    raw = read(path)
    rates: list[Row] = []
    fates: list[Row] = []
    ratios: list[float] = []
    slope = slope_se = None
    for c, data in raw.items():
        counts = Counter(int(r["fate"]) for r in data)
        outer = [r for r in data if float(r["b"]) >= 2.7]
        hits = [r for r in data if int(r["fate"]) == 1]
        fates.append(
            (
                c,
                len(data),
                *(counts[i] for i in range(4)),
                sum(int(r["contact"]) >= 0 for r in data),
                sum(int(r["seen"]) for r in data),
                sum(int(r["started"]) for r in data),
                sum(int(r["pair"]) == 1 for r in hits),
                len(outer),
                sum(int(r["contact"]) >= 0 for r in outer),
                sum(int(r["fate"]) == 1 for r in outer),
                sum(int(r["ticks"]) for r in data),
                max(abs(float(r["dE"])) for r in data),
                min((float(r["E"]) + float(r["K"]) + float(r["gap"]) - 1e-6 for r in hits), default="NA"),
                math.fsum((float(r["b"]) / 3) ** 2 for r in data) / len(data),
                *(math.fsum(float(r[k]) for r in data) / (len(data) * qct.KB * PROPOSAL[c]) for k in ("E", "K")),
            )
        )
        models: list[float] = []
        leave: list[list[float]] = [[] for _ in range(30)]
        for t in TEMPS:
            area_speed = (
                math.pi * qct.AIR_RADIUS**2 * 1e-9 * math.sqrt(8 * qct.KB * t / (math.pi * qct.AMU * qct.air_mu(c)))
            )
            den: list[float] = []
            success: list[float] = []
            total: list[float] = []
            unresolved: list[float] = []
            for row in data:
                h, g = weights(PROPOSAL[c], t, float(row["gap"]), float(row["E"]) + float(row["K"]))
                den.append(h)
                total.append(h * g)
                success.append(h * g if int(row["fate"]) == 1 else 0.0)
                if int(row["fate"]) in (2, 3):
                    unresolved.append(h * g)
            norm, y = math.fsum(den), math.fsum(success)
            rate = area_speed * y / norm
            models.append(rate)
            for j in range(30):
                leave[j].append(area_speed * max(0.0, y - math.fsum(success[j::30])) / (norm - math.fsum(den[j::30])))
            se = jackknife([s[-1] for s in leave])
            ref = reference(c, t)
            ess = y * y / math.fsum(v * v for v in success) if y else 0.0
            rates.append(
                (
                    c,
                    t,
                    PROPOSAL[c],
                    len(data),
                    len(hits),
                    y / norm,
                    rate,
                    se if se is not None else "NA",
                    ref,
                    rate / ref,
                    math.fsum(total) / norm,
                    ess,
                    max(success) / y if y else "NA",
                    rate + area_speed * math.fsum(unresolved) / norm,
                )
            )
            if t == 2500:
                ratios.append(rate / ref)
        if c == 6:
            slope = activation(models)
            slope_se = jackknife([activation(group) for group in leave])
    save(
        Path(f"{prefix}_fates.tsv"),
        (
            "case n escaped retained unresolved guard contact seen started retained_01 outer outer_contact "
            "outer_hits ticks max_abs_dE min_hit_energy mean_b2_frac mean_E_kT mean_K_kT"
        ).split(),
        fates,
    )
    save(
        Path(f"{prefix}_rates.tsv"),
        "case T proposal n proposal_hits p k se ref ratio mass_check ess_hit largest_share k_all_timeouts".split(),
        rates,
    )
    save(
        Path(f"{prefix}_gate.tsv"),
        "ratio6 ratio7 Ea_over_R_K se_K reference_K relative_error verdict".split(),
        [
            (
                *ratios,
                slope if slope is not None else "NA",
                slope_se if slope_se is not None else "NA",
                38400,
                abs(slope / 38400 - 1) if slope is not None else "NA",
                "PASS" if passes(ratios[0], ratios[1], slope) else "FAIL",
            )
        ],
    )


# RM-24. Sampling and reference functions are shared with the frozen control.
BA = Path("runs/2026-12-30_rm24")
BA_PIN = "9bd05ed9ee3839d29ed0f75ab9ee3aaa9888a4a0a214d064321881620f81fa6c"
RAW_PIN = "e13c5ba3673c02df56c206ef9408642d8d35668af0ce39c3d25840b80cd917dd"
HC = Fraction("6.62607015e-34") * 29979245800 / Fraction("1.602176634e-19")
ZPE = {k: HC * Fraction(air.PARAM[k][2]) / 2 for k in (4, 5)}
FIELDS = ("model case T n hits below raw_fraction weighted_fraction k se ref ratio ess").split()


def require(path: Path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"digest mismatch {path}")


@cache
def oxygen(t: int) -> Fraction:
    """O(3P) fine structure. Rationalize Q, not the rate or its ratio."""
    if t not in TEMPS:
        raise ValueError("temperature")
    with localcontext(Context(prec=60, rounding=ROUND_HALF_EVEN, traps=[], flags=[], Emin=-999999, Emax=999999)):
        q = 5 + 3 * (Decimal("-227.8") / t).exp() + (Decimal("-326.6") / t).exp()
        return Fraction(q.quantize(Decimal("1e-12")))


def factor(c: int, t: int, both: bool = False) -> Fraction:
    if c not in COUNTS or t not in TEMPS:
        raise ValueError("channel")
    if c == 6:
        return (6 if both else 3) / oxygen(t)
    return Fraction(6 if both else 2, 12)


def vibration(f: air.Frame, j: int) -> tuple[Fraction, bool]:
    """Energy above the isolated minimum at the last hold tick, in eV."""
    if type(j) is not int or j not in (1, 2) or j >= len(f.x):
        raise ValueError("product")
    edges = b.neighbours(f.box, f.x)
    d = edges.get((0, j))
    if d is None or any(e != (0, j) and b.dot(v, v) <= (2 * b.Q) ** 2 for e, v in edges.items()):
        raise ValueError("isolation")
    a, z = f.species[0], f.species[j]
    kind = air.KINDS[a][z]
    r2 = b.dot(d, d)
    if kind not in ZPE or not 0 < r2 < (2 * b.Q) ** 2:
        raise ValueError("diatom")
    p = b.plus(f.p, f.forces().kick)
    m, n = air.MASS[a], air.MASS[z]
    proj = n * b.dot(p[0], d) - m * b.dot(p[j], d)
    radial = Fraction(proj**2, 1024 * b.U * m * n * (m + n) * r2)
    rep, att, _, _ = air.radial(kind, math.isqrt(r2))
    energy = radial + Fraction(rep - att, air.F) + Fraction(air.PARAM[kind][0])
    return energy, energy < ZPE[kind]


def endpoint(row: dict[str, str]) -> tuple[int, int, int, str, float, int]:
    c, i = int(row["case"]), int(row["index"])
    frame, impact, e, k, gap = launch(c, i)
    obs, end = native(c, frame)
    original = (c, i, impact, e, k, gap, *obs, float(end.energy() - frame.energy()), frame.root())
    if obs[1] != 1 or list(map(str, original)) != [row[col] for col in RAW]:
        raise ValueError("hit replay")
    energy, below = vibration(end, obs[5])
    return c, i, obs[5], end.root(), float(energy), int(below)


def endpoints(raw: dict[int, list[dict[str, str]]], path: Path, workers: int) -> dict[int, dict[int, bool]]:
    hits = [r for rows in raw.values() for r in rows if r["fate"] == "1"]
    flags: dict[int, dict[int, bool]] = {c: {} for c in COUNTS}
    for kind in (2, 4, 5):
        _knots(kind)
    _library()
    with path.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow("case index pair root E_vib_eV below".split())
        for result in pool.imap(endpoint, hits, chunksize=32):
            c, i, _, _, _, low = result
            flags[c][i] = bool(low)
            out.writerow(result)
    print("endpoint rows", len(hits), path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())
    return flags


def estimate(
    model: str,
    c: int,
    t: int,
    data: list[dict[str, str]],
    flags: dict[int, bool],
    factors: dict[int, Fraction],
) -> tuple[Row, float]:
    """Joint sampling of sheets. Keep all launches, group by original index."""
    if set(flags) != set(factors):
        raise ValueError("incomplete hit factors")
    mass: list[float] = []
    success: list[Fraction] = []
    leaked = Fraction(0)
    hits = low = 0
    for i, row in enumerate(data):
        h, g = weights(PROPOSAL[c], t, float(row["gap"]), float(row["E"]) + float(row["K"]))
        mass.append(h)
        if (row["fate"] == "1") != (i in flags):
            raise ValueError("missing or spurious product")
        w = factors.get(i, Fraction(0))
        if type(w) is not Fraction or not 0 <= w <= 1:
            raise ValueError("invalid electronic weight")
        term = Fraction(h * g) * w
        success.append(term)
        if w:
            hits += 1
            if flags[i]:
                leaked += term
                low += 1
    flux = math.pi * qct.AIR_RADIUS**2 * 1e-9 * math.sqrt(8 * qct.KB * t / (math.pi * qct.AMU * qct.air_mu(c)))
    y = sum(success, Fraction(0))
    den = math.fsum(mass)
    rate = flux * float(y) / den
    se = jackknife(
        [flux * float(y - sum(success[j::30], Fraction(0))) / (den - math.fsum(mass[j::30])) for j in range(30)]
    )
    ref = reference(c, t)
    ess = float(y * y / sum((v * v for v in success if v), Fraction(0))) if y else 0.0
    return (
        model,
        c,
        t,
        len(data),
        hits,
        low,
        low / hits if hits else "NA",
        float(leaked / y) if y else "NA",
        rate,
        se if se is not None else "NA",
        ref,
        rate / ref,
        ess,
    ), rate / ref


def verdict(a: float, d: float) -> str:
    return "PASS" if 1 / 3 <= a <= 3 and 1 / 3 <= d <= 3 else "FAIL"


def write_scores(prefix: Path, rows: list[Row], ratios: list[float]) -> None:
    a, d = ratios
    save(Path(f"{prefix}_rates.tsv"), FIELDS, rows)
    save(Path(f"{prefix}_gate.tsv"), ["ratio6", "ratio7", "verdict"], [(a, d, verdict(a, d))])


def electronic(path: Path, prefix: Path, workers: int) -> None:
    check_pin()
    require(Path(f"{BA}_REGISTRATION.md"), BA_PIN)
    require(path, RAW_PIN)
    data = read(path)
    flags = endpoints(data, path.with_suffix(".no.tsv"), workers)
    rows: list[Row] = []
    ratios: list[float] = []
    for c, launches in data.items():
        for t in TEMPS:
            print("factors", c, t, oxygen(t) if c == 6 else 12, factor(c, t), factor(c, t, True))
            for both in (False, True):
                w = factor(c, t, both)
                model = "common" if both else "single"
                row, ratio = estimate(model, c, t, launches, flags[c], dict.fromkeys(flags[c], w))
                rows.append(row)
                if t == 2500 and not both:
                    ratios.append(ratio)
    write_scores(prefix, rows, ratios)


BAB = Path("runs/2026-12-30_rm24b")
BAB_PIN = "d88d50da56335c8e57414be92207e9864cc0e361d49df34f33c4407c47ebf191"


END_PIN = "f064a3e0ade8603dcff07d28ad710c443c00934235784d51285366e445d0d96f"
ADMISSION_PIN = "d2ab30e9082599c3c651e515650b53761e4ae116cf08b6b504501af9b14458af"


def classified(data: list[dict[str, str]]) -> tuple[dict[int, tuple[int, ...]], list[Row]]:
    """Define admission from each prepared start before consulting any fate."""
    masks: dict[int, tuple[int, ...]] = {}
    seq = hashlib.sha256()
    for i, row in enumerate(data):
        frame = launch(7, i)[0]
        root = frame.root()
        if root != row["root"]:
            raise ValueError("entry launch changed")
        masks[i] = air.ZELDOVICH_ENTRY.channels(frame)
        seq.update(f"{i} {root} {sum(masks[i])}\n".encode("ascii"))
    print("admission stream", seq.hexdigest())
    if seq.hexdigest() != ADMISSION_PIN:
        raise ValueError("entry classification mismatch")
    summary: list[Row] = []
    for sheet in ((), (2,), (4,), (2, 4)):
        hist = Counter(int(data[i]["fate"]) for i, mask in masks.items() if mask == sheet)
        summary.append((sum(sheet), sum(hist.values()), *(hist[j] for j in range(4))))
    return masks, summary


def branch(sheets: tuple[int, ...], model: str) -> Fraction:
    if model == "entry":
        return Fraction(sum(sheets), 12)
    if model == "doublet":
        return Fraction(int(2 in sheets), 6)
    if model == "quartet":
        return Fraction(int(4 in sheets), 3)
    raise ValueError("model")


def restricted(path: Path, prefix: Path) -> None:
    check_pin()
    require(Path(f"{BA}_REGISTRATION.md"), BA_PIN)
    require(Path(f"{BAB}_REGISTRATION.md"), BAB_PIN)
    require(path, RAW_PIN)
    end = path.with_suffix(".no.tsv")
    require(end, END_PIN)
    data = read(path)
    masks, summary = classified(data[7])
    save(Path(f"{prefix}_admission.tsv"), "mask n old_escaped old_hits old_unresolved old_guard".split(), summary)
    flags: dict[int, dict[int, bool]] = {c: {} for c in COUNTS}
    with end.open(encoding="ascii") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            flags[int(r["case"])][int(r["index"])] = r["below"] == "1"
    rows: list[Row] = []
    ratios: list[float] = []
    for c, launches in data.items():
        for t in TEMPS:
            for model in ("entry",) if c == 6 else ("entry", "doublet", "quartet"):
                if c == 6:
                    factors = dict.fromkeys(flags[c], factor(c, t))
                else:
                    factors = {i: branch(masks[i], model) for i in flags[c]}
                row, ratio = estimate(model, c, t, launches, flags[c], factors)
                rows.append(row)
                if t == 2500 and model == "entry":
                    ratios.append(ratio)
    write_scores(prefix, rows, ratios)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("statics", "run", "score", "electronic", "entry"))
    parser.add_argument("--raw", type=Path, default=Path("rm23.tsv"))
    parser.add_argument("--prefix", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    check_pin()
    if args.mode == "statics":
        statics(args.prefix or PREFIX)
    elif args.mode == "run":
        campaign(args.raw, args.workers)
    elif args.mode == "score":
        score(args.raw, args.prefix or PREFIX)
    elif args.mode == "electronic":
        electronic(args.raw, args.prefix or BA, args.workers)
    else:
        restricted(args.raw, args.prefix or BAB)
