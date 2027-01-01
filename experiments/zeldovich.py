"""Zeldovich campaigns. Compile experiments/zeldovich.cpp as experiments/_air.so."""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import multiprocessing as mp
import sys
from collections import Counter
from collections.abc import Sequence
from dataclasses import replace
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import cache, partial
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, NamedTuple, overload

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_saddle as saddle
from simtheory.contracts.reactive_md import zeldovich_surfaces as surfaces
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

if TYPE_CHECKING:
    from impl import zeldovich_saddle_ref as ref
    from impl import zeldovich_surfaces_ref as sr
    from simtheory.contracts.reactive_md import carbon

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


def read(
    path: Path, *, reverse: bool = False, law21: bool = False, law22: bool = False,
) -> dict[int, list[dict[str, str]]]:
    if sum((reverse, law21, law22)) > 1:
        raise ValueError("signed cases and entry masks are exclusive")
    counts = SURFACE_N if law22 else SADDLE_N if law21 else REVERSE_N if reverse else COUNTS
    raw: dict[int, list[dict[str, str]]] = {c: [] for c in counts}
    with path.open(encoding="ascii") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != (SURFACE_FIELDS if law22 else REVERSE_FIELDS if reverse else RAW):
            raise ValueError("header")
        for c, n in counts.items():
            backwards = reverse or c < 0
            for i in range(n):
                r = next(reader, None)
                if r is None or None in r or None in r.values() or (int(r["case"]), int(r["index"])) != (c, i):
                    raise ValueError("trajectory key")
                if len(bytes.fromhex(r["root"])) != 32 or not all(
                    math.isfinite(float(r[k])) for k in ("b", "E", "K", "gap", "dE")
                ):
                    raise ValueError("corrupt trajectory")
                t, fate, contact, seen, started, pair = (int(r[k]) for k in RAW[6:12])
                if reverse:
                    allowed = (3,) if c == 6 else (0, 2, 6)
                    mask, literal = int(r["mask"]), int(r["literal"])
                    if mask not in allowed or literal not in allowed or mask & literal != mask:
                        raise ValueError("reverse admission")
                if law22:
                    validate_surface(r, c, i)
                if backwards and ((fate == 1 and pair != 1) or (fate == 4 and pair != 2)):
                    raise ValueError("reverse product")
                if (
                    not 0 <= float(r["b"]) <= 3
                    or min(float(r[k]) for k in ("E", "K", "gap")) < 0
                    or (fate not in range(5 if backwards else 4) and not (law22 and fate == 5))
                    or not -1 <= contact <= t
                    or seen not in (0, 1)
                    or started not in (0, 1)
                    or started > seen
                    or pair not in (0, 1, 2)
                    or not 0 <= t <= 10 * LIMIT + LIMIT + WAIT
                    or (
                        fate in (1, 4)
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


class EntryRate(NamedTuple):
    model: str
    case: int
    T: int
    n: int
    hits: int
    below: int
    raw_fraction: float | str
    weighted_fraction: float | str
    k: float
    se: float | str
    ref: float
    ratio: float
    ess: float


FIELDS = list(EntryRate._fields)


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
    *,
    product: dict[int, Fraction] | None = None,
    deletions: list[float] | None = None,
) -> tuple[EntryRate, float]:
    """Count admitted hits before product weighting. Optionally return paired leave-out rates."""
    if set(flags) != set(factors):
        raise ValueError("incomplete hit factors")
    if product is not None and (
        product.keys() != flags.keys() or any(type(d) is not Fraction or d < 0 for d in product.values())
    ):
        raise ValueError("invalid product weights")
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
        if w and product is not None:
            term *= product[i]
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
    leave = [flux * float(y - sum(success[j::30], Fraction(0))) / (den - math.fsum(mass[j::30])) for j in range(30)]
    if deletions is not None:
        deletions[:] = leave
    se = jackknife(leave)
    ref = reference(c, t)
    ess = float(y * y / sum((v * v for v in success if v), Fraction(0))) if y else 0.0
    return EntryRate(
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


def entry_inputs(path: Path) -> tuple[dict[int, list[dict[str, str]]], dict[int, tuple[int, ...]], list[Row]]:
    check_pin()
    require(Path(f"{BA}_REGISTRATION.md"), BA_PIN)
    require(Path(f"{BAB}_REGISTRATION.md"), BAB_PIN)
    require(path, RAW_PIN)
    end = path.with_suffix(".no.tsv")
    require(end, END_PIN)
    data = read(path)
    masks, summary = classified(data[7])
    return data, masks, summary


def restricted(path: Path, prefix: Path) -> None:
    data, masks, summary = entry_inputs(path)
    save(Path(f"{prefix}_admission.tsv"), "mask n old_escaped old_hits old_unresolved old_guard".split(), summary)
    flags: dict[int, dict[int, bool]] = {c: {} for c in COUNTS}
    with path.with_suffix(".no.tsv").open(encoding="ascii") as f:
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


RM28 = Path("runs/2026-12-31_rm28")
RM28_PIN = "5d0b5a2279f5cfe79f4bc3ccee35e7ba9269d221d264699a8e871afeca0b7eae"
ENTRY_RATES_PIN = "bb2f890151e9fba5ef79e36db70807f5f6a1699d729aacb799c0b924bb3a1b0e"
METHODS = ("raw", "hard", "gb", "hard_gb")
METRICS = ("k", "ratio", "se", "ess")
GB_ALPHA = 2 * math.sqrt(math.log(2)) / 0.10


def gaussian_no(energy: float) -> Fraction:
    """Nearest nonnegative harmonic level, unit-area Gaussian of FWHM 0.10 quantum."""
    if not math.isfinite(energy):
        raise ValueError("invalid NO vibrational energy")
    v = energy / float(2 * ZPE[4]) - 0.5
    n = max(0, math.floor(v + 0.5))
    return Fraction(GB_ALPHA / math.sqrt(math.pi) * math.exp(-((GB_ALPHA * (v - n)) ** 2)))


def product_weights(flags: dict[int, bool], energies: dict[int, float]) -> dict[str, dict[int, Fraction] | None]:
    """The exact below-threshold bit is authoritative even at a binary64 tie."""
    if flags.keys() != energies.keys():
        raise ValueError("endpoint keys")
    hard = {i: Fraction(int(not low)) for i, low in flags.items()}
    gb = {i: gaussian_no(e) for i, e in energies.items()}
    return {"raw": None, "hard": hard, "gb": gb, "hard_gb": {i: hard[i] * gb[i] for i in flags}}


def signed_slope(rates: list[float]) -> float | None:
    value = activation(rates)
    return -value if value is not None else None


def slope_se(deleted: list[list[float]]) -> float | None:
    """Transpose T x deletion so the same 1/30 of the launches is absent at every T."""
    if len(deleted) != len(TEMPS) or any(len(row) != 30 for row in deleted):
        raise ValueError("paired deletions")
    return jackknife([signed_slope(list(series)) for series in zip(*deleted, strict=True)])


def raw_gates(ratios: list[float], slope: float | None, target: float) -> tuple[bool, ...]:
    if len(ratios) != len(TEMPS):
        raise ValueError("incomplete temperatures")
    points = tuple(1 / 3 <= r <= 3 for r in ratios)
    slope_ok = slope is not None and math.isfinite(target) and abs(slope - target) <= 0.25 * abs(target)
    return (*points, slope_ok)


def verified_entry(row: EntryRate, prior: dict[str, str]) -> EntryRate:
    """Require exact textual identity, including sampling diagnostics, before central-row reuse."""
    if [str(x) for x in row] != [prior[key] for key in FIELDS]:
        raise ValueError(f"RM-24b entry mismatch at {row.case}, {row.T} K")
    return row._replace(k=float(prior["k"])) if row.T == 2500 else row


def channel_scan(
    c: int,
    launches: list[dict[str, str]],
    masks: dict[int, tuple[int, ...]],
    flags: dict[int, bool],
    energies: dict[int, float],
    prior: dict[tuple[int, int], dict[str, str]],
) -> tuple[list[Row], list[Row], tuple[bool, ...]]:
    products = product_weights(flags, energies)
    scores: dict[str, list[EntryRate]] = {m: [] for m in METHODS}
    deleted: dict[str, list[list[float]]] = {m: [] for m in METHODS}
    for t in TEMPS:
        factors = dict.fromkeys(flags, factor(6, t)) if c == 6 else {i: branch(masks[i], "entry") for i in flags}
        for m in METHODS:
            leave: list[float] = []
            row, _ = estimate("entry", c, t, launches, flags, factors, product=products[m], deletions=leave)
            scores[m].append(verified_entry(row, prior[c, t]) if m == "raw" else row)
            deleted[m].append(leave)

    raw = scores["raw"]
    target = signed_slope([r.ref for r in raw])
    if target is None or not target:
        raise ValueError("undefined reference slope")
    slopes = {m: signed_slope([r.k for r in scores[m]]) for m in METHODS}
    gates = raw_gates([r.ratio for r in raw], slopes["raw"], target)
    rates: list[Row] = []
    for i, r in enumerate(raw):
        rates.append(
            (
                c,
                r.T,
                r.n,
                r.hits,
                r.below,
                r.raw_fraction,
                r.weighted_fraction,
                r.ref,
                *(getattr(scores[m][i], field) for field in METRICS for m in METHODS),
            )
        )
    fits: list[Row] = []
    for m, s in slopes.items():
        se = slope_se(deleted[m])
        relative = abs(s - target) / abs(target) if s is not None else "NA"
        fits.append((c, m, s if s is not None else "NA", se if se is not None else "NA", target, relative))
    return rates, fits, gates


def gate_rows(results: dict[int, tuple[bool, ...]]) -> list[Row]:
    if set(results) != {6, 7} or any(len(r) != 4 for r in results.values()):
        raise ValueError("incomplete gates")
    both = tuple(a and b for a, b in zip(results[6], results[7], strict=True))
    return [
        (c, *("PASS" if flag else "FAIL" for flag in (*checks, all(checks))))
        for c, checks in ((6, results[6]), (7, results[7]), ("both", both))
    ]


def rm28(path: Path, prefix: Path) -> None:
    require(Path(f"{RM28}_REGISTRATION.md"), RM28_PIN)
    old = Path(f"{BAB}_rates.tsv")
    require(old, ENTRY_RATES_PIN)
    data, masks, _ = entry_inputs(path)
    with old.open(encoding="ascii") as f:
        prior = {(int(r["case"]), int(r["T"])): r for r in csv.DictReader(f, delimiter="\t") if r["model"] == "entry"}
    flags: dict[int, dict[int, bool]] = {c: {} for c in COUNTS}
    energies: dict[int, dict[int, float]] = {c: {} for c in COUNTS}
    with path.with_suffix(".no.tsv").open(encoding="ascii") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            c, i = int(r["case"]), int(r["index"])
            flags[c][i] = r["below"] == "1"
            energies[c][i] = float(r["E_vib_eV"])
    rates: list[Row] = []
    fits: list[Row] = []
    gates: dict[int, tuple[bool, ...]] = {}
    for c, launches in data.items():
        rows, slopes, gates[c] = channel_scan(c, launches, masks, flags[c], energies[c], prior)
        rates.extend(rows)
        fits.extend(slopes)
    fields = "case T n hits below raw_fraction weighted_fraction ref".split()
    fields.extend(f"{field}_{m}" for field in METRICS for m in METHODS)
    save(Path(f"{prefix}_rates.tsv"), fields, rates)
    save(Path(f"{prefix}_slopes.tsv"), "case method slope_K se_K reference_K abs_relative_error".split(), fits)
    save(Path(f"{prefix}_gate.tsv"), "case raw_2000 raw_2500 raw_3000 raw_slope verdict".split(), gate_rows(gates))


RM30 = Path("runs/2026-12-31_rm30")
RM30_PIN = "4d221bc8566129e74c5ee37c53234075fca973ec48daf8d28ccad968a999ec86"
FWD28_PIN = "ea1d4f43737fbc4039ada8b1075e8bee40a48f561ea6484d99d4bcf5ee29f041"
FWD23_PIN = "a1fd8f3a9f135735223e01d558eb63e55f2073889a19c5cf12ee3fa38ba5baed"
REVERSE_N = {6: 30000, 7: 150000}
REVERSE_TP = {6: 3000, 7: 9000}
RM30_T = (2500, 3000)
REVERSE_FIELDS = [*RAW, "mask", "literal"]
TS_FORWARD = (air.DOUBLE, air.QUARTET)
NO_OFFSET = Fraction(air.PARAM[4][0]) - Fraction(air.PARAM[2][0])
TS_REVERSE = (
    (Fraction("3.043363958"), air.DOUBLE[1] + NO_OFFSET),
    (Fraction("2.877211753"), air.QUARTET[1] + NO_OFFSET),
)


def rm30_pins() -> None:
    check_pin()
    for base, pin in ((RM30, RM30_PIN), (BA, BA_PIN), (BAB, BAB_PIN), (RM28, RM28_PIN)):
        require(Path(f"{base}_REGISTRATION.md"), pin)
    require(Path(f"{RM28}_rates.tsv"), FWD28_PIN)
    require(Path(f"{PREFIX}_rates.tsv"), FWD23_PIN)


def reverse_launch(c: int, i: int) -> tuple[air.Frame, float, float, float, float]:
    if type(c) is not int or c not in REVERSE_N or type(i) is not int or not 0 <= i < REVERSE_N[c]:
        raise ValueError("reverse index")
    seed = 30020261231 * 10000000 + c * 1000000 + i
    return qct.sample_air(c, REVERSE_TP[c], seed, reverse=True)


def reverse_entry(c: int, f: air.Frame) -> tuple[Fraction, Fraction]:
    """Incident E and b² for a centered, isolated NO launch in the RM-23 box."""
    if (type(f) is not air.Frame or f.tick or f.box != qct.BOX or c not in REVERSE_N
            or f.species != qct.REVERSE_AIR[c] or f.momentum() != b.ZERO):
        raise ValueError("reverse preparation")
    x, y, z = f.x
    m, n, r = (air.MASS[j] for j in f.species)
    total = n + r
    # Only centered, non-wrapping launches are prepared here.
    cells = f.box // (7 * b.Q)
    for site in (y, z):
        if any(abs(a * cells // f.box - d * cells // f.box) > 1 for a, d in zip(x, site, strict=True)):
            raise ValueError("nonlocal launch")
    def diff(a: b.Vector, h: b.Vector) -> b.Vector:
        return a[0]-h[0], a[1]-h[1], a[2]-h[2]

    u, v = diff(x, y), diff(x, z)
    d = tuple(n * a + r * h for a, h in zip(u, v, strict=True))
    p = f.p[0]
    size, psq, dot = sum(a * a for a in d), b.dot(p, p), sum(a * h for a, h in zip(d, p, strict=True))
    arm = diff(y, z)
    if (not ((3*b.Q-2) * total)**2 <= size <= ((3*b.Q+2) * total)**2 or dot >= 0
            or min(b.dot(u, u), b.dot(v, v)) <= (2*b.Q)**2
            or not 0 < 10000*b.dot(arm, arm) < (150*b.Q)**2):
        raise ValueError("reverse geometry")
    energy = Fraction(psq * (m + total), 1024 * b.U * m * total)
    impact_sq = Fraction(size * psq - dot * dot, (total * b.Q)**2 * psq)
    return energy, impact_sq


def reverse_masks(c: int, f: air.Frame) -> tuple[int, int]:
    energy, b2 = reverse_entry(c, f)
    if c == 6:
        return 3, 3

    def mask(barriers: tuple[tuple[Fraction, Fraction], ...]) -> int:
        return sum(s for s, ts in zip((2, 4), barriers, strict=True) if air._opens(energy, b2, ts))

    return mask(TS_REVERSE), mask(TS_FORWARD)


def reverse_one(key: tuple[int, int]) -> Row:
    c, i = key
    start, impact, energy, kinetic, gap = reverse_launch(c, i)
    mask, literal = reverse_masks(c, start)
    obs, end = native(c, start, reverse=True)
    err = float(end.energy() - start.energy())
    return c, i, impact, energy, kinetic, gap, *obs, err, start.root(), mask, literal


def reverse_campaign(path: Path, workers: int) -> None:
    rm30_pins()
    keys = ((c, i) for c, n in REVERSE_N.items() for i in range(n))
    for kind in (2, 4, 5):
        _knots(kind)
    _library()
    digest = hashlib.sha256()
    with path.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(REVERSE_FIELDS)
        for n, row in enumerate(pool.imap(reverse_one, keys, chunksize=64), 1):
            out.writerow(row)
            digest.update(f"{row[0]} {row[1]} {row[-3]} {row[-2]} {row[-1]}\n".encode("ascii"))
            if n % 10000 == 0:
                f.flush()
                print(n, "completed", flush=True)
    print("starts + masks", digest.hexdigest())
    print("raw", path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())


# Pin the complete ordered scratch stream after production, like RM-28.
REVERSE_PIN = "b3db3269ba8e8bccd28e50818339cd7cf4c0eda7d07fe42066f654afa8e48884"
# NIST-JANAF gas Gibbs formation energies (kJ/mol), N-005, N-002, O-001.
JANAF_G = {2500: (58.720, 312.770, 88.012), 3000: (52.439, 278.946, 54.327)}


@cache
def nitric_oxide(t: int) -> Fraction:
    """Two spin-orbit ladders. RM-24's forward convention needs only O, N and D."""
    if t not in RM30_T:
        raise ValueError("reverse temperature")
    with localcontext(Context(prec=60, rounding=ROUND_HALF_EVEN, traps=[], flags=[], Emin=-999999, Emax=999999)):
        q = 2 + 2 * (Decimal("-177.1") / t).exp()
        return Fraction(q.quantize(Decimal("1e-12")))


def electronic_denominator(c: int, t: int) -> Fraction:
    if c not in REVERSE_N:
        raise ValueError("reverse channel")
    return nitric_oxide(t) * (4 if c == 6 else oxygen(t))


class Equilibrium(NamedTuple):
    QO: float
    QNO: float
    translation: float
    rotor: float
    vibration: float
    electronic: float
    delta_De_eV: float
    well: float
    Kmodel: float
    delta_G_kJ_mol: float
    Kjanaf: float


def equilibrium(c: int, t: int) -> Equilibrium:
    """Forward A + B2 -> AB + B. The two sides have equal total molecule count."""
    denom = electronic_denominator(c, t)
    a, atom, _ = qct.AIR_SPECIES[c]
    ma, mb = air.MASS[a], air.MASS[atom]
    de, re, nu = map(float, air.PARAM[air.KINDS[atom][atom]][:3])
    no_de, no_re, no_nu = map(float, air.PARAM[4][:3])
    tr = ((ma + mb) * mb / (ma * 2 * mb))**1.5
    rotor = 2 * (ma * mb / (ma + mb)) * no_re**2 / ((mb / 2) * re**2)
    vib = nu / no_nu
    elec = float(denom / (oxygen(t) if c == 6 else 12))
    well = math.exp((no_de - de) / (qct.KB * t))
    model = tr * rotor * vib * elec * well
    no, n, o = JANAF_G[t]
    dg = no + (n - o if c == 6 else o - n)
    janaf = math.exp(-1000 * dg / (8.31446261815324 * t))
    return Equilibrium(float(oxygen(t)), float(nitric_oxide(t)), tr, rotor, vib, elec, no_de-de, well, model, dg, janaf)


class ReverseRate(NamedTuple):
    kr: float
    se_r: float
    ess_r: float
    hits: int
    largest: float
    mass_check: float
    k_triplet: float
    k_doublet: float
    k_quartet: float
    k_literal: float
    k_open: float
    k_all_timeouts: float


def reverse_rate(c: int, t: int, data: list[dict[str, str]]) -> ReverseRate:
    """Sum multiplicities per launch before squaring or deleting a group."""
    denom = electronic_denominator(c, t)
    if len(data) < 30 or len(data) % 30:
        raise ValueError("unequal groups")
    mass: list[float] = []
    thermal: list[float] = []
    groups = [Fraction(0) for _ in range(30)]
    square = largest = literal = opened = timed = Fraction(0)
    parts = {j: Fraction(0) for j in (2, 3, 4)}
    hits = 0
    for i, r in enumerate(data):
        h, g = weights(REVERSE_TP[c], t, float(r["gap"]), float(r["E"]) + float(r["K"]))
        mass.append(h)
        thermal.append(h * g)
        fate, mask = int(r["fate"]), int(r["mask"])
        if fate in (2, 3):
            timed += Fraction(h * g) * mask
        if fate != 1:
            continue
        w = Fraction(h * g)
        literal += w * int(r["literal"])
        opened += w * (3 if c == 6 else 6)
        if not mask:
            continue
        hits += 1
        y = w * mask
        groups[i % 30] += y
        square += y * y
        largest = max(largest, y)
        if c == 6:
            parts[3] += y
        else:
            parts[2] += w * (mask & 2)
            parts[4] += w * (mask & 4)
    total = sum(groups, Fraction(0))
    normalizer = math.fsum(mass)
    mu = qct.air_mu(c, reverse=True)
    flux = math.pi * qct.AIR_RADIUS**2 * 1e-9 * math.sqrt(8 * qct.KB * t / (math.pi * qct.AMU * mu))

    def rate(value: Fraction, omit: float = 0.0) -> float:
        return flux * float(value / denom) / (normalizer - omit)

    leave = [rate(total - y, math.fsum(mass[j::30])) for j, y in enumerate(groups)]
    se = jackknife(leave)
    if se is None or sum(parts.values(), Fraction(0)) != total:
        raise ArithmeticError("reverse accounting")
    return ReverseRate(
        rate(total), se, float(total**2 / square) if total else 0.0, hits,
        float(largest / total) if total else 0.0, math.fsum(thermal) / normalizer,
        rate(parts[3]), rate(parts[2]), rate(parts[4]), rate(literal), rate(opened), rate(total + timed),
    )


class Comparison(NamedTuple):
    ratio: float | str
    se_ratio: float | str
    over_model: float | str
    se_over_model: float | str
    over_janaf: float | str
    se_over_janaf: float | str
    verdict: str


def compare_rates(kf: float, se_f: float, kr: float, se_r: float, eq: Equilibrium) -> Comparison:
    if not (math.isfinite(kf) and math.isfinite(kr) and kf > 0 and kr > 0):
        return Comparison("NA", "NA", "NA", "NA", "NA", "NA", "FAIL")
    ratio = kf / kr
    se = ratio * math.hypot(se_f / kf, se_r / kr)
    scaled = ratio / eq.Kmodel
    return Comparison(ratio, se, scaled, se / eq.Kmodel, ratio / eq.Kjanaf, se / eq.Kjanaf,
                      "PASS" if 0.5 <= scaled <= 2.0 else "FAIL")


def forward_table(prefix: Path) -> dict[tuple[int, int], dict[str, str]]:
    with Path(f"{prefix}_rates.tsv").open(encoding="ascii") as f:
        return {(int(r["case"]), int(r["T"])): r for r in csv.DictReader(f, delimiter="\t")}


def rm30(path: Path, prefix: Path) -> None:
    rm30_pins()
    require(path, REVERSE_PIN)
    samples = read(path, reverse=True)
    primary, bare = forward_table(RM28), forward_table(PREFIX)
    rates: list[Row] = []
    controls: list[Row] = []
    thermo: list[Row] = []
    fates: list[Row] = []
    decisions: list[str] = []
    for c, data in samples.items():
        for mask in ((3,) if c == 6 else (0, 2, 6)):
            subset = [r for r in data if int(r["mask"]) == mask]
            counts = Counter(int(r["fate"]) for r in subset)
            errors = [abs(float(r["dE"])) for r in subset]
            fates.append((c, mask, len(subset), *(counts[j] for j in range(5)),
                          sum(int(r["ticks"]) for r in subset), max(errors, default=0.0)))
        for t in RM30_T:
            eq = equilibrium(c, t)
            thermo.append((c, t, *eq))
            result = reverse_rate(c, t, data)
            fwd = primary[c, t]
            kf, se_f = float(fwd["k_raw"]), float(fwd["se_raw"])
            comp = compare_rates(kf, se_f, result.kr, result.se_r, eq)
            decisions.append(comp.verdict)
            rates.append((c, t, REVERSE_TP[c], len(data), kf, se_f, float(fwd["ess_raw"]),
                          *result, eq.Kmodel, eq.Kjanaf, *comp))
            kf_open = float(bare[c, t]["k"]) * float(factor(c, t, both=c == 7))
            for name, f, rev in (
                ("same_saddle", kf, result.kr),
                ("literal_forward_cut", kf, result.k_literal),
                ("open_reverse", kf, result.k_open),
                ("open_both", kf_open, result.k_open),
            ):
                controls.append((c, t, name, f, rev, f / rev / eq.Kmodel if rev else "NA",
                                 f / rev / eq.Kjanaf if rev else "NA"))
    fields = ["case", "T", "Tp", "n", "kf", "se_f", "ess_f", *ReverseRate._fields, "Kmodel", "Kjanaf", *Comparison._fields]
    save(Path(f"{prefix}_rates.tsv"), fields, rates)
    save(Path(f"{prefix}_thermo.tsv"), ["case", "T", *Equilibrium._fields], thermo)
    save(Path(f"{prefix}_controls.tsv"), "case T rule kf kr over_model over_janaf".split(), controls)
    save(Path(f"{prefix}_fates.tsv"), "case mask n escaped hit unresolved guard identity ticks max_abs_dE_eV".split(), fates)
    print("RM-30", "PASS" if decisions == ["PASS"] * 4 else "FAIL", decisions.count("PASS"), "/ 4")


RM31 = Path("runs/2026-12-31_rm31")
RM31_PIN = "bdc497109cc6e2cb4564bf725301d8874e88774c91a067066df41c893876a16d"
# Pinned after generation, solely to identify the stream for replay.
SADDLE_RAW = "ea8f6695880f403ac97ccebbddbf3facce4bad2eda98d712b5735295d2184638"
SADDLE_N = {6: 180000, 7: 30000, -6: 30000, -7: 150000}
SADDLE_TP = {**PROPOSAL, **{-c: t for c, t in REVERSE_TP.items()}}


def saddle_pins() -> None:
    require(Path(f"{RM31}_REGISTRATION.md"), RM31_PIN)
    rm30_pins()


def saddle_launch(c: int, i: int) -> tuple[saddle.Frame, float, float, float, float]:
    if type(c) is not int or c not in SADDLE_N or type(i) is not int or not 0 <= i < SADDLE_N[c]:
        raise ValueError("saddle launch")
    seed = 31020261231 * 10000000 + tuple(SADDLE_N).index(c) * 1000000 + i
    f, impact, e, k, gap = qct.sample_air(abs(c), SADDLE_TP[c], seed, reverse=c < 0)
    # The third atom is outside the pair cutoff, so the half kick is unchanged.
    return saddle.Frame(f.box, f.species, f.x, f.p), impact, e, k, gap


def saddle_one(key: tuple[int, int]) -> Row:
    c, i = key
    frame, impact, e, k, gap = saddle_launch(c, i)
    obs, end = native(abs(c), frame, reverse=c < 0)
    return c, i, impact, e, k, gap, *obs, float(end.energy() - frame.energy()), frame.root()


RM34 = Path("runs/2026-12-31_rm34")
RM34_PIN = "d2539daeda39d89bd10cd4f4fd553d83e650b4d0add7e531b2e3ab06bb5e8d77"
ADDRESS_PIN = "c14f8fe55b348fc09764d32af159f9454db1ee2deca7eacd7b1f9b7ddfc371c2"
SURFACE_N = {6: 240000, 7: 36000, -6: 12000, -7: 180000}
SURFACE_FIELDS = [*RAW, "nonce", "sheet", "m"]


def surface_pins() -> None:
    require(Path(f"{RM34}_REGISTRATION.md"), RM34_PIN)
    require(Path(f"{RM34}_ADDRESS.md"), ADDRESS_PIN)
    saddle_pins()


def surface_seed(c: int, i: int, mirror: bool = False) -> int:
    if type(c) is not int or c not in SURFACE_N or type(i) is not int or not 0 <= i < (16 if mirror else SURFACE_N[c]):
        raise ValueError("RM-34 launch")
    return 34020261231 * 10000000 + tuple(SURFACE_N).index(c) * 1000000 + i + (500000 if mirror else 0)


def surface_launch(c: int, i: int, mirror: bool = False) -> tuple[surfaces.Frame, float, float, float, float]:
    seed = surface_seed(c, i, mirror)
    f, impact, e, k, gap = qct.sample_air(abs(c), SADDLE_TP[c], seed, reverse=c < 0)
    tag = 2500 if mirror else 0
    nonce, _ = surface_mark(c, i, mirror)
    return surfaces.prepare(f, tag, nonce), impact, e, k, gap


def surface_mark(c: int, i: int, mirror: bool) -> tuple[int, int]:
    seed = surface_seed(c, i, mirror)
    sp = (qct.REVERSE_AIR if c < 0 else qct.AIR_SPECIES)[abs(c)]
    cycle = (3, 0) if abs(c) == 6 else (2, 4, 6 if c > 0 else 0)
    allowed = (cycle[i % len(cycle)],) if mirror else (2, 3, 4)
    # Conditional simulation. Closed masses are retained analytically.
    for a in range(1 << 32):
        nonce = (256 * seed + (a >> 8) * (1 << 40) + (a & 255)) % (1 << 64)
        sheet = surfaces.draw(sp, 2500 if mirror else 0, nonce)
        if sheet in allowed:
            return nonce, sheet
    raise ArithmeticError("RM-34 nonce exhausted")


def inclusion(c: int, i: int, impact: float, energy: float) -> tuple[int, bool]:
    """Return inverse inclusion probability and the pre-outcome sampling decision."""
    seed = surface_seed(c, i)
    if c not in (6, -7):
        return 1, True
    low, high = (3.24, 5.0) if c == 6 else (1.37, 3.6)
    m = 32 if energy < low else 8 if impact > 1.8 or energy > high else 1
    token = hashlib.blake2b(seed.to_bytes(8, "little"), digest_size=8, person=b"st-rm34-sample")
    return m, int.from_bytes(token.digest(), "little") % m == 0


def validate_surface(r: dict[str, str], c: int, i: int) -> None:
    if (int(r["nonce"]), int(r["sheet"])) != surface_mark(c, i, False):
        raise ValueError("RM-34 mark")
    energy = float(r["E"]) + float(r["K"]) + float(r["gap"])
    m, include = inclusion(c, i, float(r["b"]), energy)
    if int(r["m"]) != m or (int(r["fate"]) != 5) != include:
        raise ValueError("RM-34 inclusion")
    if not include and tuple(r[k] for k in RAW[6:13]) != ("0", "5", "-1", "0", "0", "0", "0.0"):
        raise ValueError("RM-34 skipped outcome")


def surface_one(key: tuple[int, int]) -> Row:
    c, i = key
    f, impact, e, k, gap = surface_launch(c, i)
    m, include = inclusion(c, i, impact, e + k + gap)
    if include:
        obs, end = native(abs(c), f, reverse=c < 0)
        if type(end) is not surfaces.Frame or (f.sheet, f.nonce, f.temperature) != (end.sheet, end.nonce, end.temperature):
            raise ArithmeticError("lost mark")
        delta = float(end.energy() - f.energy())
    else:
        obs, delta = (0, 5, -1, 0, 0, 0), 0.0
    return c, i, impact, e, k, gap, *obs, delta, f.root(), f.nonce, f.sheet, m


def saddle_campaign(path: Path, workers: int, *, law22: bool = False) -> None:
    if law22:
        surface_pins()
        _library(law22=True)
    else:
        saddle_pins()
        _library(True)
    for kind in (2, 4, 5):
        _knots(kind)
    counts = SURFACE_N if law22 else SADDLE_N
    keys = ((c, i) for c, n in counts.items() for i in range(n))
    digest = hashlib.sha256()
    with path.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(SURFACE_FIELDS if law22 else RAW)
        for n, row in enumerate(pool.imap(surface_one if law22 else saddle_one, keys, chunksize=32), 1):
            out.writerow(row)
            digest.update(f"{row[0]} {row[1]} {row[13]}\n".encode("ascii"))
            if n % 10000 == 0:
                f.flush()
                print(n, "completed", flush=True)
    print("starts", digest.hexdigest())
    print("raw", path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())


class SaddleRate(NamedTuple):
    k: float
    se: float
    ess: float
    mass: float
    share: float
    k_all_timeouts: float


class RateDetails(NamedTuple):
    total: SaddleRate
    deleted: list[float]
    components: dict[int, float]


def saddle_rate(c: int, t: int, data: list[dict[str, str]]) -> SaddleRate:
    return rate_details(c, t, data).total


def rate_details(c: int, t: int, data: list[dict[str, str]], *, law22: bool = False) -> RateDetails:
    """The conditional sampler already draws the relative active multiplicities."""
    if not data or len(data) % 30:
        raise ValueError("unequal groups")
    weight = factor(c, t, both=c == 7) if c > 0 else (3 if c == -6 else 6) / electronic_denominator(-c, t)
    mu = qct.air_mu(abs(c), reverse=c < 0)
    flux = math.pi * qct.AIR_RADIUS**2 * 1e-9 * math.sqrt(8 * qct.KB * t / (math.pi * qct.AMU * mu))
    mass: list[float] = []
    thermal: list[float] = []
    hits: list[float] = []
    timeouts: list[float] = []
    sheets: dict[int, list[float]] = {}
    if law22:
        sp = (qct.REVERSE_AIR if c < 0 else qct.AIR_SPECIES)[abs(c)]
        prob = surfaces.probabilities(sp, t)
        sheets = {s: [] for s in prob if s in (2, 3, 4)}
        if sum(prob[s] for s in sheets) != weight:
            raise ArithmeticError("electronic partition mismatch")
    for r in data:
        h, g = weights(SADDLE_TP[c], t, float(r["gap"]), float(r["E"]) + float(r["K"]))
        mass.append(h)
        thermal.append(h * g)
        weighted = h * g * (int(r["m"]) if law22 else 1)
        hits.append(weighted if r["fate"] == "1" else 0.0)
        if law22 and r["fate"] == "1":
            sheets[int(r["sheet"])].append(weighted)
        if r["fate"] in ("2", "3"):
            timeouts.append(weighted)
    total, norm = math.fsum(hits), math.fsum(mass)
    scale = flux * float(weight)
    leave = [scale * (total - math.fsum(hits[j::30])) / (norm - math.fsum(mass[j::30])) for j in range(30)]
    se = jackknife(leave)
    if se is None:
        raise ArithmeticError("jackknife")
    ess = total**2 / math.fsum(y*y for y in hits) if total else 0.0
    result = SaddleRate(scale * total / norm, se, ess, math.fsum(thermal) / norm,
                        max(hits) / total if total else 0.0, scale * (total + math.fsum(timeouts)) / norm)
    return RateDetails(result, leave, {s: scale * math.fsum(v) / norm for s, v in sheets.items()})


def forward_test(ratio: float) -> str:
    return "PASS" if 1/3 <= ratio <= 3 else "FAIL"


def saddle_cuts(prefix: Path, *, law22: bool = False) -> None:
    """Diagnostic frozen-O2 approach cuts. No optimization or rate inputs."""
    half = round(Fraction(air.PARAM[2][1]) * b.Q / 2)
    o1, o2 = (-half, 0, 0), (half, 0, 0)
    ground = air.ZELDOVICH.potential((b.O, b.O), {(0, 1): (-2*half, 0, 0)})
    rows: list[Row] = []
    sheets = (2, 4) if law22 else (0,)
    for sheet, geometry in ((d, g) for d in sheets for g in ("linear", "bisector")):
        scan: list[tuple[int, int, int]] = []
        for milli in range(1500, 2001):
            r = b.nearest(milli * b.Q, 1000)
            n = (-half-r, 0, 0) if geometry == "linear" else (0, math.isqrt(r*r - half*half), 0)
            points = tuple(tuple(x + 8*b.Q for x in p) for p in (n, o1, o2))
            edges = b.neighbours(16*b.Q, points)
            old = air.ZELDOVICH.potential(air.NOO, edges)
            new = (surfaces.ZELDOVICH_SURFACES.potential(air.NOO, edges, sheet=sheet)
                   if law22 else saddle.ZELDOVICH_SADDLE.potential(air.NOO, edges))
            scan.append((new-ground, old-ground, milli))
        peak, bare, r_peak = max(scan)
        label_fields = (sheet,) if law22 else ()
        rows.append((*label_fields, geometry, r_peak/1000, peak/b.U, bare/b.U, (peak-bare)/b.U, max(v[1] for v in scan)/b.U))
    fields = "geometry r_NO_at_max_A max_eV base_at_max_eV added_at_max_eV max_base_eV"
    if law22:
        fields = "sheet " + fields
    save(Path(f"{prefix}_cuts.tsv"), fields.split(), rows)


def rm31(path: Path, prefix: Path) -> None:
    saddle_pins()
    require(path, SADDLE_RAW)
    saddle_summary(read(path, law21=True), prefix, law22=False)


# Post-generation integrity pin, separate from the prospective decision.
SURFACE_RAW = "48ade0792d6b31694843f6bd9055f98843939c45c5557f306bce5090e20ae104"


def rm34(path: Path, prefix: Path) -> None:
    surface_pins()
    require(path, SURFACE_RAW)
    raw = read(path, law22=True)
    if len({r["root"] for data in raw.values() for r in data}) != sum(SURFACE_N.values()):
        raise ValueError("duplicate launch")
    saddle_summary(raw, prefix, law22=True)


def saddle_summary(raw: dict[int, list[dict[str, str]]], prefix: Path, *, law22: bool) -> None:
    rates: list[Row] = []
    balance: list[Row] = []
    fates: list[Row] = []
    estimates: dict[tuple[int, int], SaddleRate] = {}
    decisions: list[str] = []
    slopes: list[Row] = []
    components: list[Row] = []
    samples: list[Row] = []
    for c, data in raw.items():
        tally = Counter(int(r["fate"]) for r in data)
        fates.append((c, len(data), *(tally[i] for i in range(6 if law22 else 5)), sum(int(r["ticks"]) for r in data),
                      max(abs(float(r["dE"])) for r in data)))
        deleted: list[list[float]] = []
        if law22:
            strata = Counter((int(r["sheet"]), int(r["m"]), int(r["fate"])) for r in data)
            for s, m in sorted({(s, m) for s, m, _ in strata}):
                observed = sum(strata[s, m, fate] for fate in range(5))
                samples.append((c, s, m, observed + strata[s, m, 5], observed, strata[s, m, 1]))
        for t in TEMPS if c > 0 else RM30_T:
            details = rate_details(c, t, data, law22=law22)
            result = details.total
            estimates[c, t] = result
            deleted.append(details.deleted)
            for sheet, contribution in details.components.items():
                share = contribution / result.k if result.k else 0.0
                components.append((c, t, sheet, contribution, share))
            if c > 0:
                ref = reference(c, t)
                ratio = result.k / ref
                verdict = forward_test(ratio)
                decisions.append(verdict)
                score: Row = (ref, ratio, result.se / ref, verdict)
            else:
                score = ("NA",) * 4
            rates.append((c, t, SADDLE_TP[c], len(data), tally[1], *result, *score))
        if law22 and c > 0:
            predicted = [estimates[c, t].k for t in TEMPS]
            ref_values = [reference(c, t) for t in TEMPS]
            target = signed_slope(ref_values)
            if target is None or not target:
                raise ArithmeticError("reference slope")
            slope = signed_slope(predicted)
            ratios = [k / k0 for k, k0 in zip(predicted, ref_values, strict=True)]
            status = "PASS" if raw_gates(ratios, slope, target)[-1] else "FAIL"
            decisions.append(status)
            error = abs(slope / target - 1) if slope is not None else "NA"
            uncertainty = slope_se(deleted)
            slopes.append((c, slope if slope is not None else "NA", uncertainty if uncertainty is not None else "NA",
                           target, error, status))
    for c in COUNTS:
        for t in RM30_T:
            f, r = estimates[c, t], estimates[-c, t]
            eq = equilibrium(c, t)
            comp = compare_rates(f.k, f.se, r.k, r.se, eq)
            decisions.append(comp.verdict)
            balance.append((c, t, f.k, f.se, r.k, r.se, eq.Kmodel, eq.Kjanaf, *comp))
    fields = ["case", "T", "Tp", "n", "hits", *SaddleRate._fields, "ref", "ratio", "se_relative_to_ref", "verdict"]
    save(Path(f"{prefix}_rates.tsv"), fields, rates)
    fields = ["case", "T", "kf", "se_f", "kr", "se_r", "Kmodel", "Kjanaf", *Comparison._fields]
    save(Path(f"{prefix}_balance.tsv"), fields, balance)
    fate_names = "case n escaped hit unresolved guard identity ticks max_abs_dE_eV"
    if law22:
        fate_names = fate_names.replace(" ticks", " skipped ticks")
        save(Path(f"{prefix}_slopes.tsv"), "case slope_K se_K reference_K relative_error verdict".split(), slopes)
        save(Path(f"{prefix}_sheets.tsv"), "case T sheet contribution fraction".split(), components)
        save(Path(f"{prefix}_sampling.tsv"), "case sheet m candidates integrated hits".split(), samples)
    save(Path(f"{prefix}_fates.tsv"), fate_names.split(), fates)
    label, n = ("RM-34", 12) if law22 else ("RM-31", 10)
    print(label, "kinetics", "PASS" if decisions == ["PASS"] * n else "FAIL", decisions.count("PASS"), "/", n)


MIRROR_BLOCKS = 512


def _reflect(f: air.Frame) -> saddle.Frame | surfaces.Frame:
    """Time reflection about the turn, including the staggered half kick."""
    if not (type(f) is saddle.Frame or type(f) is surfaces.Frame):
        raise TypeError("expected law 21 or 22")
    return replace(f.flip(), tick=2 * MIRROR_BLOCKS * saddle.ZELDOVICH_SADDLE.N - f.tick)


def mirror_one(key: tuple[int, int], *, law22: bool = False) -> Row:
    c, i = key
    law = surfaces.ZELDOVICH_SURFACES if law22 else saddle.ZELDOVICH_SADDLE
    launch_frame = surface_launch(c, i, True)[0] if law22 else saddle_launch(c, i)[0]
    mark = (launch_frame.sheet, launch_frame.nonce) if type(launch_frame) is surfaces.Frame else ()
    start = law.genesis(launch_frame, Fraction(1, 100))
    path = [start]
    energies: list[tuple[int, ...]] = []
    peak = drift = checked = 0
    root = "NA"
    try:
        for _ in range(MIRROR_BLOCKS):
            out = law.audit_block(path[-1])
            path.append(out.state)
            energies.append(out.energies)
            drift = max(drift, *(abs(v - start.reference) for v in out.energies))
            # Quantify exposure at outbound boundaries only, off the dynamics.
            f = out.state.frame
            if abs(c) == 7:
                bare = air.Frame(f.box, f.species, f.x, f.p, f.tick)
                peak = max(peak, f.forces().potential - bare.forces().potential)
        # The return uses only the current state. History is for comparison.
        back = replace(path[-1], frame=_reflect(path[-1].frame))
        for j in range(MIRROR_BLOCKS, -1, -1):
            reflected = replace(back, frame=_reflect(back.frame))
            if reflected != path[j] or reflected.root() != path[j].root():
                raise ArithmeticError(f"mirror boundary {j}")
            checked += 1
            if j == 0:
                root = reflected.root()
                break
            step = law.audit_block(back)
            if step.energies != energies[j - 1][::-1]:
                raise ArithmeticError(f"mirror energies {j}")
            back = step.state
        status = "PASS"
    except (ArithmeticError, ValueError) as exc:
        print("mirror failure", c, i, exc, flush=True)
        status = "FAIL"
    return c, i, checked, peak / b.U, drift / law.DEN, start.root(), root, *mark, status


def mirror_campaign(prefix: Path, workers: int, *, law22: bool = False) -> None:
    keys = [(c, i) for c in (6, 7, -6, -7) for i in range(16)]
    with mp.get_context("fork").Pool(workers) as pool:
        rows = pool.map(partial(mirror_one, law22=law22), keys, chunksize=1)
    fields = "case index boundaries peak_correction_at_boundary_eV max_abs_dE_eV start_root return_root status"
    if law22:
        fields = fields.replace(" status", " sheet nonce status")
    tag = "RM-34" if law22 else "RM-31"
    save(Path(f"{prefix}_mirror.tsv"), fields.split(), rows)
    passed = sum(row[-1] == "PASS" for row in rows)
    print(tag, "mirror", passed, "/ 64, positive correction at a boundary", sum(row[3] != 0 for row in rows))
    if passed != 64:
        raise ArithmeticError(f"{tag} mirror failed")


# GC. Keep the independent module optional for the older modes.
GC = Path("runs/2026-12-31_gc_clean_room")
GC_PIN = "61f1f09ad5b0e33b0f6fa291c2a4c999d694cb883a0bfb7a09255f8afc087025"
GC_TEXT = "78bf8be364bbc8874db15573834e50297a5f2d56bd1312c9defdeed00e1db0f6"
GC_REF = "15f9394c60e47c8a29bc104998e0f334b06245cd82eeccf7d00196c7cc7403a3"
GC_MIRROR = "9f9f8e94fcbc762583cbabae6651f82d6e313eaadfe5a150dba1a5c738380fb3"
GC_PANELS = ("window", "edges", "competition", "clusters", "controls")


def gc_local(index: int) -> saddle.Frame:
    """An indexed draw, with no dynamics-dependent selection."""
    rng = Random(210031000 + index)
    group, kind = divmod(index, 5)
    q = b.Q
    box = rng.choice((7 * q, 19 * q, 28 * q - 2, 28 * q, 35 * q + 2, 70 * q))
    points: list[tuple[int, b.Vector]] = []

    def put(species: int, x: int, y: int = 0, z: int = 0) -> None:
        points.append((species, (x, y, z)))

    def jitter() -> int:
        return rng.randint(-q // 12, q // 12)

    def arm() -> int:
        return rng.randrange(3 * q // 2 + 1, 2 * q)

    if kind == 0:
        put(air.N, -arm(), jitter(), jitter())
        put(b.O, 0)
        put(b.O, jitter(), rng.randrange(9 * q // 8, 2 * q), jitter())
    elif kind == 1:
        # Include radius-floor neighbors, the fold and its small-tail regime.
        knots = (3 * q // 2, 7 * q // 4, 2 * q)
        units = (-1024, -1, 0, 1, 1024)
        put(air.N, -knots[group % 3] - rng.choice(units))
        put(b.O, 0)
        put(b.O, knots[(group // 3) % 3] + rng.choice(units))
    elif kind == 2:
        put(b.O, 0)
        put(air.N, arm(), jitter(), jitter())
        put(air.N, -arm(), jitter(), jitter())
        put(b.O, jitter(), rng.randrange(5 * q // 4, 2 * q), jitter())
        put(b.H, jitter(), jitter(), q + jitter())
        put(rng.randrange(3), jitter(), -5 * q // 4, jitter())
    elif kind == 3:
        box = 70 * q
        for origin in (0, box // 2):
            put(air.N, origin - arm(), jitter(), jitter())
            put(b.O, origin)
            put(b.O, origin + arm(), jitter(), jitter())
            put(b.H, origin + jitter(), -q, jitter())
    else:
        put(rng.randrange(3), 0)
        if group % 4:
            put(rng.randrange(3), rng.randrange(q, 3 * q), jitter(), jitter())

    rng.shuffle(points)
    axes = rng.sample(range(3), 3)
    # Even groups lie on or near a periodic seam. Odd groups translate freely.
    shift = tuple(rng.randrange(box) if group % 2 else jitter() for _ in range(3))

    def translate(v: b.Vector) -> b.Vector:
        a, c, d = ((v[j] + shift[k]) % box for k, j in enumerate(axes))
        return a, c, d

    def component() -> int:
        return rng.randint(-(1 << 38), 1 << 38)

    x = tuple(translate(v) for _, v in points)
    p = tuple((component(), component(), component()) for _ in points)
    return saddle.Frame(box, tuple(s for s, _ in points), x, p)


def _gc_equal(where: str, left: object, right: object) -> None:
    if left != right:
        raise ArithmeticError(f"{where}: left={left!r} right={right!r}")


def _gc_state(where: str, a: carbon.Boundary, z: ref.Boundary | sr.Boundary) -> int:
    f, g = a.frame, z.frame
    if type(f) is surfaces.Frame:
        from impl import zeldovich_surfaces_ref as sr

        if type(g) is not sr.Frame:
            raise ArithmeticError(f"{where}: missing reference mark")
        _gc_equal(where + " mark", (f.sheet, f.temperature, f.nonce), (g.sheet, g.temperature, g.nonce))
    _gc_equal(where + " frame", (f.box, f.species, f.x, f.p, f.tick), (g.box, g.species, g.x, g.p, g.tick))
    _gc_equal(where + " policy", (a.reference, a.band, a.height), (z.reference, z.band, z.height))
    u, v = f.forces(), g.forces()
    _gc_equal(where + " potential", u.potential, v.potential)
    _gc_equal(where + " kick", u.kick, v.kick)
    _gc_equal(where + " bonds", u.bonds, v.bonds)
    _gc_equal(where + " energy", f.energy(), g.energy())
    _gc_equal(where + " frame root", f.root(), g.root())
    _gc_equal(where + " state root", a.root(), z.root())
    return u.potential


def _gc_start(where: str, f: saddle.Frame, band: Fraction) -> tuple[carbon.Boundary, ref.Boundary]:
    from impl import zeldovich_saddle_ref as ref

    a = saddle.ZELDOVICH_SADDLE.genesis(f, band)
    z = ref.genesis(ref.Frame(f.box, f.species, f.x, f.p, f.tick), band)
    _gc_state(where, a, z)
    return a, z


@overload
def _gc_block(
    where: str, a: carbon.Boundary, z: ref.Boundary, *, local: bool = False,
) -> tuple[carbon.CarbonReceipt, ref.Receipt, int] | None: ...


@overload
def _gc_block(
    where: str, a: carbon.Boundary, z: sr.Boundary, *, local: bool = False,
) -> tuple[carbon.CarbonReceipt, sr.Receipt, int] | None: ...


def _gc_block(
    where: str,
    a: carbon.Boundary,
    z: ref.Boundary | sr.Boundary,
    *,
    local: bool = False,
) -> tuple[carbon.CarbonReceipt, ref.Receipt | sr.Receipt, int] | None:
    """Check each implementation's decision and compare all committed fields."""
    law = surfaces.ZELDOVICH_SURFACES if type(a.frame) is surfaces.Frame else saddle.ZELDOVICH_SADDLE
    try:
        out = law.audit_block(a)
    except ValueError as exc:
        print(where, "production rejected", exc, flush=True)
        out = None
    check: ref.Receipt | sr.Receipt | None
    try:
        if type(a.frame) is surfaces.Frame:
            from impl import zeldovich_surfaces_ref as sr

            if type(z) is not sr.Boundary:
                raise ArithmeticError(f"{where}: reference law")
            check = sr.ZELDOVICH_SURFACES.audit_block(z)
        else:
            from impl import zeldovich_saddle_ref as ref

            if type(z) is not ref.Boundary:
                raise ArithmeticError(f"{where}: reference law")
            check = ref.audit_block(z)
    except ValueError as exc:
        print(where, "reference rejected", exc, flush=True)
        check = None
    if out is None or check is None:
        _gc_equal(where + " accepted", out is not None, check is not None)
        if local:
            return None
        raise ArithmeticError(f"{where}: rejected mirror block")
    _gc_equal(where + " parent", out.parent, check.parent)
    _gc_equal(where + " counts", out.counts, check.counts)
    _gc_equal(where + " energy vector", out.energies, check.energies)
    f, g = a.frame, out.state.frame
    if type(f) is surfaces.Frame:
        if type(g) is not surfaces.Frame:
            raise ArithmeticError(f"{where}: lost mark")
        _gc_equal(where + " carried", (f.sheet, f.temperature, f.nonce), (g.sheet, g.temperature, g.nonce))
    potential = _gc_state(where, out.state, check.state)
    _gc_equal(where + " receipt root", out.root(), check.root())
    return out, check, potential


def _gc_panel(kind: int) -> Row:
    accepted = exposed = 0
    digest = hashlib.sha256()
    for index in range(kind, 320, 5):
        where = f"local {index}"
        f = gc_local(index)
        a, z = _gc_start(where, f, Fraction(1, 10))
        exposed += f.forces().potential > air.Frame(f.box, f.species, f.x, f.p).forces().potential
        digest.update(bytes.fromhex(a.root()))
        result = _gc_block(where, a, z, local=True)
        if result is None:
            digest.update(b"R")
        else:
            accepted += 1
            digest.update(b"A" + bytes.fromhex(result[0].root()))
    return GC_PANELS[kind], kind, 64, accepted, 64 - accepted, 0, exposed, digest.hexdigest()


def _gc_flip(z: ref.Boundary | sr.Boundary, marked: bool = False) -> ref.Boundary | sr.Boundary:
    tick = 8192 - z.frame.tick
    if marked:
        from impl import zeldovich_surfaces_ref as sr

        if type(z) is sr.Boundary:
            return replace(z, frame=replace(z.frame.flip(), tick=tick))
    else:
        from impl import zeldovich_saddle_ref as ref

        if type(z) is ref.Boundary:
            return replace(z, frame=replace(z.frame.flip(), tick=tick))
    raise ArithmeticError("incompatible mirror boundary")


def _gc_mirror(key: tuple[int, int, str, str]) -> Row:
    c, i, start, end = key
    label = f"mirror {c}/{i}"
    a, z = _gc_start(label, saddle_launch(c, i)[0], Fraction(1, 100))
    return _clean_mirror(key, a, z)


def _clean_mirror(
    key: tuple[int, int, str, str], a: carbon.Boundary, z: ref.Boundary | sr.Boundary,
) -> Row:
    """Same complete outbound and return checks for RM-31 and RM-34."""
    c, i, start, end = key
    label = f"mirror {c}/{i}"
    _gc_equal(label + " archived start", a.root(), start)
    digest = hashlib.sha256(bytes.fromhex(a.root()))
    # Save history to check symmetry. Only a and z feed the next integration.
    path_a, path_z = [a], [z]
    energy_a: list[tuple[int, ...]] = []
    energy_z: list[tuple[int, ...]] = []
    exposed = False
    for j in range(MIRROR_BLOCKS):
        result = _gc_block(f"{label} outbound {j}", a, z)
        if result is None:
            raise ArithmeticError(label)
        left, right, potential = result
        digest.update(bytes.fromhex(left.root()))
        a, z = left.state, right.state
        path_a.append(a)
        path_z.append(z)
        energy_a.append(left.energies)
        energy_z.append(right.energies)
        f = a.frame
        if not exposed and (abs(c) == 7 or type(f) is surfaces.Frame):
            exposed = potential > air.Frame(f.box, f.species, f.x, f.p, f.tick).forces().potential

    marked = type(a.frame) is surfaces.Frame
    a, z = replace(a, frame=_reflect(a.frame)), _gc_flip(z, marked)
    _gc_state(label + " turn", a, z)
    digest.update(bytes.fromhex(a.root()))
    for j in range(MIRROR_BLOCKS, -1, -1):
        where = f"{label} return {j}"
        x, y = replace(a, frame=_reflect(a.frame)), _gc_flip(z, marked)
        _gc_equal(where + " production symmetry", x, path_a[j])
        _gc_equal(where + " reference symmetry", y, path_z[j])
        _gc_equal(where + " production root", x.root(), path_a[j].root())
        _gc_equal(where + " reference root", y.root(), path_z[j].root())
        if not j:
            _gc_equal(where + " archived return", (x.root(), y.root()), (end, end))
            digest.update(bytes.fromhex(x.root()))
            break
        result = _gc_block(where, a, z)
        if result is None:
            raise ArithmeticError(label)
        left, right, _ = result
        _gc_equal(where + " production reversal", left.energies, energy_a[j - 1][::-1])
        _gc_equal(where + " reference reversal", right.energies, energy_z[j - 1][::-1])
        digest.update(bytes.fromhex(left.root()))
        a, z = left.state, right.state
    return f"mirror_{c}", i, 1, 2 * MIRROR_BLOCKS, 0, MIRROR_BLOCKS + 1, int(exposed), digest.hexdigest()


def rm31_clean(prefix: Path, workers: int) -> None:
    """Compare the two law-21 implementations. Run from the repository root."""
    saddle_pins()
    require(Path(f"{GC}_REGISTRATION.md"), GC_PIN)
    require(Path("docs/contracts/CONTRACT_ZeldovichSaddle_v0.1.md"), GC_TEXT)
    require(Path("impl/zeldovich_saddle_ref.py"), GC_REF)
    archive = Path(f"{RM31}_mirror.tsv")
    require(archive, GC_MIRROR)
    with archive.open(encoding="ascii", newline="") as stream:
        past = list(csv.DictReader(stream, delimiter="\t"))
    keys = [(int(r["case"]), int(r["index"]), r["start_root"], r["return_root"]) for r in past]
    expected = [(c, i) for c in (6, 7, -6, -7) for i in range(16)]
    _gc_equal("RM-31 keys", [k[:2] for k in keys], expected)
    _gc_equal("mirror length", MIRROR_BLOCKS, 512)
    print("GC registration", GC_PIN, "contract", GC_TEXT, "reference", GC_REF, flush=True)
    panels = [_gc_panel(k) for k in range(5)]
    accepted = sum(int(row[3]) for row in panels)
    print("local", accepted, "/ 320 accepted, exposed", sum(int(row[6]) for row in panels), flush=True)
    with mp.get_context("fork").Pool(workers) as pool:
        mirrors = pool.map(_gc_mirror, keys, chunksize=1)
    rows = panels + mirrors
    save(
        Path(f"{prefix}_summary.tsv"),
        "panel index cases accepted_blocks rejected_blocks reflected_boundaries exposed_cases sha256".split(),
        rows,
    )
    if accepted < 256 or len(mirrors) != 64:
        raise ArithmeticError("GC sample gate")
    print(
        "GC PASS, zero differences, 64/64 mirrors, exposed",
        sum(int(row[6]) for row in mirrors),
        "blocks",
        accepted + 65536,
        "reflected boundaries",
        64 * 513,
    )


# HB. Keep the law-22 implementation optional for every earlier mode.
HB = Path("runs/2026-12-31_hb_clean_room")
HB_PIN = "087f57af2a1a44c04192342da45a8c5ad41d6b601794f6c21f925cdd17bed543"
HB_TEXT = "2c39304ca18a73fbd8c173460eedb61518b2d8444a7e255ad11ce04a08edd488"
HB_REF = "61d1d568611f2a3dfcbb1e34b01420ab1c5f0c39b4a92bad5f0a32e615970be0"
HB_MIRROR = "66c8b2d44d679164fa3a3dabc2cfd1d96c05ed22cfc9abfd72b74af3a178187d"
HB_PANELS = ("forward", "reverse", "NO_edge", "OO_edge", "two_arms", "controls")


def hb_local(index: int) -> tuple[air.Frame, int, tuple[int, ...]]:
    """One unmarked encounter. Geometry and momentum are fixed across label changes."""
    if type(index) is not int or not 0 <= index < 384:
        raise ValueError("HB index")
    rng = Random(220034000 + index)
    group, kind = divmod(index, 6)
    q = b.Q
    box = rng.choice((7*q, 19*q, 28*q - 2, 28*q, 28*q + 2, 70*q))
    temp = (0, *TEMPS)[group % 4]
    reverse = kind == 1 or (kind >= 2 and group % 8 >= 4)
    sp = air.ONN if kind == 5 else air.NOO
    labels = (3, 0) if kind == 5 else (2, 4, 0 if reverse else 6)

    def jitter() -> int:
        return rng.randint(-q // 16, q // 16)

    def edge() -> int:
        return (6 + group % 3) * q // 4 + (-1024, -1, 0, 1, 1024)[group // 3 % 5]

    r = edge() if kind == 2 else rng.randrange(25*q//16, 31*q//16)
    s = edge() if kind == 3 else rng.randrange(9*q//8, 31*q//16)
    if kind == 4:
        h = rng.randrange(9*q//16, 3*q//4)
        points = ((jitter(), jitter(), rng.randrange(3*q//2, 7*q//4)), (0, h, 0), (0, -h, 0))
    elif kind in (2, 3):
        # Axial displacements preserve every +/-1 edge after wrapping.
        points = ((-r, 0, 0), b.ZERO, (s, 0, 0))
    else:
        points = ((-r, jitter(), jitter()), b.ZERO, (jitter(), s, jitter()))
    if reverse:
        sp, points = sp[::-1], points[::-1]
    axes = rng.sample(range(3), 3)
    shift = tuple(rng.randrange(box) if group % 2 else jitter() for _ in axes)

    def site(v: b.Vector) -> b.Vector:
        x, y, z = ((v[k] + d) % box for k, d in zip(axes, shift, strict=True))
        return x, y, z

    def component() -> int:
        return rng.randint(-(1 << 38), 1 << 38)

    p = tuple((component(), component(), component()) for _ in points)
    return air.Frame(box, sp, tuple(site(v) for v in points), p), temp, labels


def _hb_start(
    where: str, raw: air.Frame, temp: int, nonce: int, sheet: int, band: Fraction,
) -> tuple[carbon.Boundary, sr.Boundary]:
    from impl import zeldovich_surfaces_ref as sr

    launch = sr.Launch(raw.box, raw.species, raw.x, raw.p, raw.tick)
    f = surfaces.prepare(raw, temp, nonce)
    g = sr.prepare(launch, temp, nonce)
    _gc_equal(where + " selected", (f.sheet, f.nonce, f.temperature), (sheet, nonce, temp))
    a = surfaces.ZELDOVICH_SURFACES.genesis(f, band)
    z = sr.ZELDOVICH_SURFACES.genesis(g, band)
    _gc_state(where, a, z)
    return a, z


def _hb_panel(kind: int) -> Row:
    from impl import zeldovich_surfaces_ref as sr

    cases = accepted = changed = exposed = draws = 0
    digest = hashlib.sha256()
    for i in range(kind, 384, 6):
        raw, temp, labels = hb_local(i)
        bare = raw.forces().potential
        addresses: dict[int, int] = {}
        for nonce in range(i * 4096, (i + 1) * 4096):
            sheet = surfaces.draw(raw.species, temp, nonce)
            _gc_equal(f"local {i}/{nonce} draw", sheet, sr.draw(raw.species, temp, nonce))
            draws += 1
            addresses.setdefault(sheet, nonce)
            if addresses.keys() == set(labels):
                break
        _gc_equal(f"local {i} labels", set(addresses), set(labels))
        roots: set[str] = set()
        potentials: dict[int, int] = {}
        for j, sheet in enumerate(labels):
            cases += 1
            where = f"local {i} sheet {sheet}"
            a, z = _hb_start(where, raw, temp, addresses[sheet], sheet, Fraction(1, 10))
            roots.add(a.root())
            digest.update(bytes.fromhex(a.root()))
            potentials[sheet] = a.frame.forces().potential
            exposed += potentials[sheet] > bare
            # Change only the sheet. Both engines must reject the unchanged address.
            for frame in (a.frame, z.frame):
                try:
                    replace(frame, sheet=labels[j - 1])
                except ValueError:
                    continue
                raise ArithmeticError(f"{where}: {type(frame)} accepted a forged sheet")
            out = _gc_block(where, a, z, local=True)
            if out is None:
                digest.update(b"R")
            else:
                accepted += 1
                digest.update(b"A" + bytes.fromhex(out[0].root()))
        _gc_equal(f"local {i} distinct roots", len(roots), len(labels))
        changed += 2 in potentials and potentials[2] != potentials[4]
    return (HB_PANELS[kind], kind, cases, accepted, cases - accepted, 0, exposed, digest.hexdigest(),
            "mixed", "-", draws, changed, cases)


def _hb_mirror(row: dict[str, str]) -> Row:
    from impl import zeldovich_surfaces_ref as sr

    c, i = int(row["case"]), int(row["index"])
    where = f"mirror {c}/{i}"
    seed = surface_seed(c, i, True)
    raw = qct.sample_air(abs(c), SADDLE_TP[c], seed, reverse=c < 0)[0]
    nonce, sheet = surface_mark(c, i, True)
    _gc_equal(where + " archive", (sheet, nonce, MIRROR_BLOCKS + 1, "PASS"),
              (int(row["sheet"]), int(row["nonce"]), int(row["boundaries"]), row["status"]))
    _gc_equal(where + " draw", sr.draw(raw.species, 2500, nonce), sheet)
    a, z = _hb_start(where, raw, 2500, nonce, sheet, Fraction(1, 100))
    values = _clean_mirror((c, i, row["start_root"], row["return_root"]), a, z)
    return (*values, sheet, str(nonce), 1, 0, 0)


def rm34_clean(prefix: Path, workers: int) -> None:
    """Run registered HB from the project root, writing a new summary only."""
    from impl import zeldovich_surfaces_ref as sr

    surface_pins()
    require(Path(f"{HB}_REGISTRATION.md"), HB_PIN)
    require(Path("docs/contracts/CONTRACT_ZeldovichSurfaces_v0.1.md"), HB_TEXT)
    require(Path(sr.__file__), HB_REF)
    require(Path(surfaces.__file__), "78e98c8d8b28ca41c83d2c1cac4a8b480474932b3567ae7f951f811773d1d2c2")
    archive = Path(f"{RM34}_mirror.tsv")
    require(archive, HB_MIRROR)
    with archive.open(encoding="ascii", newline="") as stream:
        past = list(csv.DictReader(stream, delimiter="\t"))
    expected = [(c, i) for c in (6, 7, -6, -7) for i in range(16)]
    _gc_equal("RM-34 keys", [(int(r["case"]), int(r["index"])) for r in past], expected)
    _gc_equal("mirror length", MIRROR_BLOCKS, 512)
    print("HB registration", HB_PIN, "contract", HB_TEXT, "reference", HB_REF, flush=True)
    panels = [_hb_panel(k) for k in range(6)]
    accepted = sum(int(row[3]) for row in panels)
    changed = sum(int(row[11]) for row in panels)
    _gc_equal("HB labelled cases", sum(int(row[2]) for row in panels), 1088)
    print("local", accepted, "/ 1088 accepted, doublet/quartet potential changes", changed, flush=True)
    if accepted * 10 < 9 * 1088 or not changed:
        raise ArithmeticError("HB local gate")
    with mp.get_context("fork").Pool(workers) as pool:
        mirrors = list(pool.imap(_hb_mirror, past, chunksize=1))
    _gc_equal("HB mirrors", len(mirrors), 64)
    _gc_equal("HB mirror blocks", sum(int(row[3]) for row in mirrors), 65536)
    _gc_equal("HB reflected checks", sum(int(row[5]) for row in mirrors), 32832)
    save(
        Path(f"{prefix}_summary.tsv"),
        ("panel index cases accepted_blocks rejected_blocks reflected_boundaries positive_vs_law15 sha256 "
         "sheet nonce draws_compared changed_2_to_4 rejected_switches_per_engine").split(),
        panels + mirrors,
    )
    print("HB PASS, zero differences, 64/64 mirrors, blocks", accepted + 65536, "reflected boundaries", 32832)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=(
        "statics", "run", "score", "electronic", "entry", "rm28", "rm30-run", "rm30",
        "rm31-run", "rm31-mirror", "rm31", "rm31-clean",
        "rm31-cuts", "rm34-run", "rm34-mirror", "rm34-cuts", "rm34", "rm34-clean",
    ))
    parser.add_argument("--raw", type=Path)
    parser.add_argument("--prefix", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    if args.raw is None:
        stem = args.mode.split("-")[0]
        args.raw = Path(f"{stem}.tsv" if stem in ("rm30", "rm31", "rm34") else "rm23.tsv")
    check_pin()
    if args.mode == "rm34-run":
        saddle_campaign(args.raw, args.workers, law22=True)
    elif args.mode == "rm34":
        rm34(args.raw, args.prefix or RM34)
    elif args.mode == "rm34-mirror":
        surface_pins()
        mirror_campaign(args.prefix or RM34, args.workers, law22=True)
    elif args.mode == "rm34-cuts":
        surface_pins()
        saddle_cuts(args.prefix or RM34, law22=True)
    elif args.mode == "rm34-clean":
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        rm34_clean(args.prefix or HB, args.workers)
    elif args.mode == "rm31-clean":
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        rm31_clean(args.prefix or GC, args.workers)
    elif args.mode == "rm31-run":
        saddle_campaign(args.raw, args.workers)
    elif args.mode == "rm31":
        rm31(args.raw, args.prefix or RM31)
    elif args.mode == "rm31-cuts":
        saddle_pins()
        saddle_cuts(args.prefix or RM31)
    elif args.mode == "rm31-mirror":
        saddle_pins()
        mirror_campaign(args.prefix or RM31, args.workers)
    elif args.mode == "statics":
        statics(args.prefix or PREFIX)
    elif args.mode == "run":
        campaign(args.raw, args.workers)
    elif args.mode == "score":
        score(args.raw, args.prefix or PREFIX)
    elif args.mode == "electronic":
        electronic(args.raw, args.prefix or BA, args.workers)
    elif args.mode == "entry":
        restricted(args.raw, args.prefix or BAB)
    elif args.mode == "rm30-run":
        reverse_campaign(args.raw, args.workers)
    elif args.mode == "rm30":
        rm30(args.raw, args.prefix or RM30)
    else:
        rm28(args.raw, args.prefix or RM28)
