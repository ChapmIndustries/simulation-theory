"""RM-27 campaign, scoring and isolated statics. See runs/2026-12-30_rm27.md."""

from __future__ import annotations

import argparse
import csv
import ctypes as ct
import hashlib
import math
import multiprocessing as mp
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from random import Random
from typing import Any

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon as c

PREFIX = Path("runs/2026-12-30_rm27")
PIN = "376e464943349cf7c9cafddf575245ddbfcefb057eaa29e124212de69a650637"
PLAN = {1000: 8000, 1500: 24000, 2000: 8000}
SP = (c.C, b.O, b.O, b.H)
M = tuple(c.MASS[s] for s in SP)
MA, MB = sum(M[:2]), sum(M[2:])
MU = MA * MB / (1024 * (MA + MB))
RADIUS = 4.1
WAIT, LIMIT = math.ceil(150 / qct.DT), math.floor(1200 / qct.DT)
RAW = ("T index seed b_A E_eV start_root ticks status contact occupied longest spells first "
       "running links potential_Q40 drift_Q40 delta_eV end_root").split()


def check_pin() -> None:
    if hashlib.sha256(Path(f"{PREFIX}_REGISTRATION.md").read_bytes()).hexdigest() != PIN:
        raise ValueError("RM-27 registration")


def seed(temp: int, i: int) -> int:
    if type(temp) is not int or temp not in PLAN or type(i) is not int or not 0 <= i < PLAN[temp]:
        raise ValueError("launch index")
    return 27020261230 * 10**7 + 1000 * temp + i


def _arm(g: Random, kind: int, kt: float) -> b.Vector:
    de, _, _, inner, _ = c.PARAM[kind]
    while True:
        r = b.Q * (inner / 100) * g.random() ** (1 / 3)
        z, phi = g.uniform(-1, 1), math.tau * g.random()
        rho = r * math.sqrt(1 - z * z)
        v = round(rho * math.cos(phi)), round(rho * math.sin(phi)), round(r * z)
        sq = b.dot(v, v)
        if not 0 < 10000 * sq < (inner * b.Q)**2:
            continue
        rep, att, _, _ = c.radial(kind, math.isqrt(sq))
        if qct._accept(g, (rep - att) / c.F + float(de) + 1e-6, kt):
            return v


def launch(temp: int, i: int) -> tuple[c.Frame, float, float]:
    """Two independent internal canonical pairs and flux-weighted relative motion."""
    g = Random(seed(temp, i))
    kt = qct.KB * temp
    impact = RADIUS * math.sqrt(g.random())
    energy = -kt * (math.log(1 - g.random()) + math.log(1 - g.random()))
    az = math.tau * g.random()
    mid = qct.BOX // 2
    dx = math.sqrt(RADIUS**2 - impact**2)
    origin = (mid - round(dx * b.Q), mid + round(impact * math.cos(az) * b.Q),
              mid + round(impact * math.sin(az) * b.Q))
    x: list[b.Vector] = []
    p: list[b.Vector] = []
    unit = 16 * b.Q * md.DT_FS
    beam = round(1024 * unit * math.sqrt(2 * energy * MU / qct.AMU))
    for offset, kind, center, momentum in ((0, c.CO, origin, beam), (2, 1, (mid, mid, mid), -beam)):
        a, d = M[offset:offset+2]
        arm = _arm(g, kind, kt)
        base = sub.vector(*(z - b.nearest(a * v, a + d) for z, v in zip(center, arm, strict=True)))
        x.extend((sub.vector(*(z + v for z, v in zip(base, arm, strict=True))), base))
        reduced = a * d / (a + d)
        sigma = unit * math.sqrt(1024 * kt * reduced / qct.AMU)
        first = sub.vector(*(round(g.gauss(0, sigma) + (momentum * a / (a + d) if k == 0 else 0)) for k in range(3)))
        p.extend((first, (momentum - first[0], -first[1], -first[2])))
    if any(l < 2 <= r for l, r in b.neighbours(qct.BOX, tuple(x))):
        raise ArithmeticError("launch overlap")
    full = c.Frame(qct.BOX, SP, tuple(x), tuple(p))
    return c.Frame(qct.BOX, SP, full.x, b.plus(full.p, full.forces().kick, -1)), impact, energy


@cache
def _library() -> Any:
    fn = ct.CDLL(str(Path(__file__).resolve().with_name("_carbon.so"))).carbon
    ptr = ct.POINTER(ct.c_int64)
    fn.argtypes = [ptr, ptr, ptr, ct.c_int, ct.c_int, ct.c_int, ptr]
    fn.restype = ct.c_int
    return fn


@cache
def _tables() -> Any:
    values: list[int] = []
    for i, j in combinations(SP, 2):
        knots = c.table(c.KINDS[i][j])
        values.extend(v for row in knots for v in row)
        values.extend([0] * (4 * (401 - len(knots))))
    if len(values) != 6 * 401 * 4 or any(abs(v) >= 2**55 for v in values):
        raise ArithmeticError("native table")
    return (ct.c_int64 * len(values))(*values)


def native(frame: c.Frame, mode: int = 0, limit: int = LIMIT, wait: int = WAIT) -> tuple[tuple[int, ...], c.Frame]:
    """Mode −1 returns J in p. Positive modes take exactly that many steps."""
    if (type(frame) is not c.Frame or frame.species != SP or frame.box != qct.BOX
        or frame.momentum() != b.ZERO or type(mode) is not int or not -1 <= mode <= 600000
        or any(type(x) is not int or not 1 <= x <= 600000 for x in (limit, wait))):
        raise ValueError("native input")
    x, p = ((ct.c_int64 * 12)(*(v for row in data for v in row)) for data in (frame.x, frame.p))
    out = (ct.c_int64 * 11)()
    error = _library()(x, p, _tables(), mode, limit, wait, out)
    if error:
        raise ArithmeticError(f"native error {error}")
    pos, mom = (tuple((z[k], z[k+1], z[k+2]) for k in (0, 3, 6, 9)) for z in (x, p))
    end = c.Frame(qct.BOX, SP, pos, mom, frame.tick + out[0])
    if end.momentum() != b.ZERO or out[9] << 19 != end.forces().potential:
        raise ArithmeticError("momentum or potential mismatch")
    return tuple(out), end


def _row(job: tuple[int, int]) -> tuple[object, ...]:
    temp, i = job
    frame, impact, energy = launch(temp, i)
    stats, end = native(frame)
    change = float(end.energy() - frame.energy())
    if abs(change) > (stats[10] + 12) / c.F or (stats[10] + 12) * 10 > c.F:
        raise ArithmeticError("energy audit")
    return (temp, i, seed(temp, i), impact, energy, frame.root(), *stats, change, end.root())


def jobs() -> list[tuple[int, int]]:
    return [(t, i) for t, n in PLAN.items() for i in range(n)]


def campaign(path: Path, workers: int) -> None:
    check_pin()
    _tables()
    with path.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(RAW)
        for k, row in enumerate(pool.imap(_row, jobs(), chunksize=8), 1):
            writer.writerow(row)
            if not k % 1000:
                f.flush()
                print(k, "completed", flush=True)
    print("raw SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())


def _tsv(path: Path, labels: str, rows: list[tuple[object, ...]]) -> None:
    with path.open("w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(labels.split())
        writer.writerows(rows)
    print(path, hashlib.sha256(path.read_bytes()).hexdigest())


def _well(r: float, s: float = 0, angle: float = 180) -> float:
    """Integer surface, evaluated in an isolated open cluster. Energy in eV."""
    theta = math.radians(angle)
    x = [(0, 0, 0), (round(b.Q * r), 0, 0)]
    if s:
        x.append((round(b.Q * s * math.cos(theta)), round(b.Q * s * math.sin(theta)), 0))
    # Compute minimum-image differences as in the ledger after translating off the seam.
    box = 16 * b.Q
    pos = tuple(sub.vector(*(box // 2 + v for v in row)) for row in x)
    return md.CARBON.potential(SP[:len(x)], b.neighbours(box, pos)) / b.U


def statics(prefix: Path) -> None:
    check_pin()
    rows: list[tuple[object, ...]] = []
    def add(label: str, value: float, ref: float | None = None) -> None:
        rows.append((label, value, ref, (value / ref - 1) * 100 if ref else None))

    r = min((k / 100 for k in range(80, 201)), key=_well)
    for step in (1e-3, 1e-4, 1e-5, 1e-6, 1e-7):
        r = min((r + j * step for j in range(-10, 11)), key=_well)
    co = -_well(r)
    ref_co = (1072.041 + (2169.81358 / 2 - 13.28831 / 4) * 0.01196265656) / 96.48533212331
    ref_oco = (1598.191 + 7.24 * 4.184) / 96.48533212331
    add("CO_re_A", r, 1.128323)
    add("CO_De_eV", co, ref_co)
    red = M[0] * M[1] / (1024 * MA)
    for h in (0.0005, 0.001):
        curvature = (_well(r+h) + _well(r-h) + 2 * co) / h**2
        freq = math.sqrt(curvature / (red * qct.AMU)) * 1e15 / (math.tau * 2.99792458e10)
        add(f"CO_omega_cm-1_h{h}", freq, 2169.81358)

    # Coarse independent arms and angle, then refine all three coordinates.
    grid = [k / 20 for k in range(16, 41)]
    v, r, s, a = min((_well(u, w, angle), u, w, float(angle)) for u in grid for w in grid
                     if u <= w for angle in range(0, 181, 10))
    for dr, da in ((0.01, 2.), (0.002, 0.4), (0.0004, 0.08), (0.00008, 0.016),
                   (0.000016, 0.0032), (0.0000032, 0.00064), (0.00000064, 0.000128)):
        v, r, s, a = min((_well(u, w, theta), u, w, theta)
                         for u in (r + i * dr for i in range(-4, 5))
                         for w in (s + j * dr for j in range(-4, 5))
                         for theta in (a + l * da for l in range(-4, 5)) if 0 <= theta <= 180)
    add("CO2_r1_A", r, 1.1600)
    add("CO2_r2_A", s, 1.1600)
    add("CO2_angle_deg", a, 180)
    add("CO2_De_eV", -v, ref_oco)
    add("OC-O_De_eV", -v - co, ref_oco - ref_co)
    add("CO_plus_OH_exo_eV", -v - co - float(c.PARAM[1][0]))
    for sign, label in ((1, "symmetric"), (-1, "asymmetric")):
        add(f"CO2_{label}_curvature_eV_per_A2",
            (_well(r+0.001, s+sign*0.001, a) + _well(r-0.001, s-sign*0.001, a) - 2*v) / 1e-6)
    curvature = 2*(_well(r, s, 179) - _well(r, s)) / math.radians(1)**2
    add("CO2_bend_curvature_eV_per_rad2", curvature)
    # Exploratory, independent of calibration. Linear triatomic bend G matrix.
    inv = 1024 * (2/M[1] + 4/M[0]) / ((r+s)/2)**2
    add("CO2_bend_cm-1_exploratory", math.sqrt(curvature*inv/qct.AMU) * 1e15 / (math.tau*2.99792458e10), 672)
    _tsv(Path(f"{prefix}_statics.tsv"), "quantity measured reference pct_error", rows)


def evaluated(temp: int) -> float:
    if not 120 <= temp <= 2500:
        raise ValueError("outside Joshi-Wang range")
    return (1.17e-19 * temp**2.053 * math.exp(139 / temp)
            + 9.56e-12 * temp**(-0.664) * math.exp(-167 / temp))


def electronic(temp: int) -> float:
    return 1 / (1 + math.exp(-139.2 * 1.4387768775 / temp))


def flux(temp: int) -> float:
    mean_speed = math.sqrt(8 * qct.KB * temp / (math.pi * qct.AMU * MU))
    return math.pi * RADIUS**2 * mean_speed * 1e-9


def interval(k: int, n: int) -> tuple[float, float]:
    z = 1.959963984540054
    center = (k + z**2/2) / (n + z**2)
    half = z * math.sqrt(k * (1-k/n) + z**2/4) / (n + z**2)
    return max(0., center - half) if k else 0., min(1., center + half) if k < n else 1.


def gate(ratios: dict[int, float]) -> str:
    return "PASS" if 1 / 3 <= ratios[1500] <= 3 else "FAIL"


def first_spell(row: dict[str, str]) -> tuple[int, bool]:
    """Duration until first off sample, censor at the last ON sample if needed."""
    censored = int(row["spells"]) == 1 and int(row["running"]) > 0
    return int(row["first"]) - int(censored), censored


def survival(events: list[tuple[int, bool]]) -> tuple[list[float | None], list[float | None]]:
    """Product-limit duration quantiles and P(duration >= t), events before tied censors."""
    probs = (0.1, 0.25, 0.5, 0.75, 0.9, 0.99)
    thresholds = (10, 25, 50, 100, 250, 500, 1000)
    quantiles: list[float | None] = [None] * len(probs)
    tails: list[float | None] = [None] * len(thresholds)
    at_risk = len(events)
    counts = Counter(events)
    prob = 1.
    for tick in sorted({t for t, _ in events}):
        for i, t in enumerate(thresholds):
            if tick * qct.DT >= t and tails[i] is None:
                tails[i] = prob
        prob *= 1 - counts[tick, False] / at_risk
        for i, p in enumerate(probs):
            if 1 - prob >= p and quantiles[i] is None:
                quantiles[i] = tick * qct.DT
        at_risk -= counts[tick, True] + counts[tick, False]
    if prob == 0:
        tails = [v or 0. for v in tails]
    return quantiles, tails


def read_raw(path: Path) -> dict[int, list[dict[str, str]]]:
    groups: dict[int, list[dict[str, str]]] = {t: [] for t in PLAN}
    roots: set[str] = set()
    with path.open(encoding="ascii", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != RAW:
            raise ValueError("header")
        for row, (temp, i) in zip(reader, jobs(), strict=True):
            if (int(row["T"]), int(row["index"]), int(row["seed"])) != (temp, i, seed(temp, i)):
                raise ValueError("trajectory order")
            root = row["start_root"]
            if root in roots or any(len(bytes.fromhex(row[key])) != 32 for key in ("start_root", "end_root")):
                raise ValueError("launch digest")
            roots.add(root)
            status, ticks, contact, total, longest, spells, first, running, links, drift = (
                int(row[k]) for k in "status ticks contact occupied longest spells first running links drift_Q40".split()
            )
            if (status not in (0, 1, 2, 3) or not 0 <= float(row["b_A"]) <= RADIUS
                or not 0 < float(row["E_eV"]) < math.inf or not -1 <= contact <= ticks
                or not 0 <= first <= longest <= total <= ticks + 1 or not 0 <= running <= longest
                or not 0 <= spells <= total or bool(spells) != bool(first) or bool(first) != bool(total)
                or (status == 1 and (links != 3 or contact < 0 or ticks < contact + WAIT))
                or (status == 0 and links not in (18, 33))
                or (status == 2 and (contact < 0 or ticks != contact + LIMIT))
                or (status == 3 and (contact != -1 or ticks != 3*LIMIT))
                or drift < 0 or not abs(float(row["delta_eV"])) <= (drift + 12) / c.F <= 0.1):
                raise ValueError("invalid record")
            groups[temp].append(row)
    return groups


def score(path: Path, prefix: Path) -> None:
    check_pin()
    groups = read_raw(path)
    print("raw SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())
    rates: list[tuple[object, ...]] = []
    life: list[tuple[object, ...]] = []
    hist: list[tuple[object, ...]] = []
    annuli: list[tuple[object, ...]] = []
    ratios: dict[int, float] = {}
    for t, rows in groups.items():
        counts = Counter(int(row["status"]) for row in rows)
        n, k = len(rows), counts[1]
        lo, hi = interval(k, n)
        ref = evaluated(t)
        coef = flux(t) * electronic(t)
        rate = coef * k / n
        ratios[t] = rate / ref
        rates.append((t, n, k, counts[0], counts[2], counts[3], sum(int(r["contact"]) >= 0 for r in rows),
                      flux(t), electronic(t), rate, coef*lo, coef*hi, ref, ratios[t],
                      coef*(n-counts[0])/n/ref, max(int(r["drift_Q40"]) + 12 for r in rows)/c.F,
                      max(abs(float(r["delta_eV"])) for r in rows)))
        for label, subset in (("all", rows), ("hit", [r for r in rows if r["status"] == "1"]),
                              ("miss", [r for r in rows if r["status"] == "0"]),
                              ("unresolved", [r for r in rows if int(r["status"]) >= 2])):
            seen = [r for r in subset if int(r["spells"])]
            events = [first_spell(r) for r in seen]
            quantiles, tails = survival(events)
            life.append((t, label, len(subset), len(seen), sum(flag for _, flag in events),
                         sum(int(r["spells"]) for r in seen), sum(int(r["spells"]) > 1 for r in seen),
                         sum(tick*qct.DT >= 50 for tick, _ in events),
                         max((tick*qct.DT for tick, _ in events), default=None),
                         max((int(r["longest"])*qct.DT for r in seen), default=None), *quantiles, *tails))
            if label == "all":
                bins = (0, 5, 10, 25, 50, 100, 250, 500, 1000, math.inf)
                for left, right in zip(bins, bins[1:]):
                    sample = [flag for tick, flag in events if left <= tick*qct.DT < right]
                    hist.append((t, left, right, len(sample)-sum(sample), sum(sample)))
        radii = (0., 1., 1.5, 2., 2.5, 3., 3.5, 4.1)
        for l, h in zip(radii, radii[1:]):
            ring = [r for r in rows if l <= float(r["b_A"]) < h or h == RADIUS == float(r["b_A"])]
            annuli.append((t, l, h, len(ring), sum(int(r["contact"]) >= 0 for r in ring),
                           sum(int(r["spells"]) > 0 for r in ring), sum(r["status"] == "1" for r in ring),
                           sum(int(r["status"]) >= 2 for r in ring)))
    _tsv(Path(f"{prefix}_rates.tsv"),
         "T n hit miss timeout guard contact flux electronic k lo95 hi95 reference ratio all_open_ratio max_drift_bound_eV max_endpoint_eV",
         rates)
    _tsv(Path(f"{prefix}_lifetimes.tsv"),
         "T status n seen censored spells repeated first_ge50 max_first_fs max_run_samples_fs q10 q25 q50 q75 q90 q99 S10 S25 S50 S100 S250 S500 S1000",
         life)
    _tsv(Path(f"{prefix}_durations.tsv"), "T lower_fs upper_fs ended censored", hist)
    _tsv(Path(f"{prefix}_impact.tsv"), "T b_min b_max n contacts HOCO hits unresolved", annuli)
    _tsv(Path(f"{prefix}_gate.tsv"), "T ratio lower upper verdict", [(1500, ratios[1500], 1/3, 3, gate(ratios))])
    print(gate(ratios), ratios)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("statics", "run", "score"))
    parser.add_argument("--raw", type=Path, default=Path("rm27.tsv"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--prefix", type=Path, default=PREFIX)
    args = parser.parse_args()
    if args.action == "statics":
        statics(args.prefix)
    elif args.action == "run":
        campaign(args.raw, args.workers)
    else:
        score(args.raw, args.prefix)
