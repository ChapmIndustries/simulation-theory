"""CO + OH campaigns. See runs/2026-12-30_rm27.md through runs/2027-01-01_rm27h.md."""

from __future__ import annotations

import argparse
import csv
import ctypes as ct
import hashlib
import math
import multiprocessing as mp
from collections import Counter
from collections.abc import Iterator
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import median
from typing import Any, TypeVar

from simtheory import carbon_score, qct
from simtheory.carbon_energy import FLOORS, ZPE, modes, partition
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md import hoco_escape as he
from simtheory.contracts.reactive_md import hoco_path as hp
from simtheory.contracts.reactive_md import hoco_saddle as hs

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


def launch(temp: int, i: int, *, saddle: bool = False, path: bool = False,
           fresh: bool = False, escape: bool = False) -> tuple[c.Frame, float, float]:
    """Two independent internal canonical pairs and flux-weighted relative motion."""
    if sum((path, saddle, escape)) > 1:
        raise ValueError("multiple carbon laws")
    if fresh and not path:
        raise ValueError("RM-27e requires HOCO_PATH")
    address = je_seed if escape else ge_seed if fresh else ea_seed if path else db_seed if saddle else seed
    g = Random(address(temp, i))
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
    cls = he.EscapeFrame if escape else hp.PathFrame if path else hs.HocoFrame if saddle else c.Frame
    full = cls(qct.BOX, SP, tuple(x), tuple(p))
    return cls(qct.BOX, SP, full.x, b.plus(full.p, full.forces().kick, -1)), impact, energy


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


def read_raw(path: Path, *, saddle: bool = False, ea: bool = False, ge: bool = False,
             escape: bool = False) -> dict[int, list[dict[str, str]]]:
    if sum((ea, saddle, ge, escape)) > 1:
        raise ValueError("multiple carbon laws")
    groups: dict[int, list[dict[str, str]]] = {t: [] for t in PLAN}
    roots: set[str] = set()
    with path.open(encoding="ascii", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != (GE_FIELDS if ge else RAW+EXTRA if saddle else RAW):
            raise ValueError("header")
        plan = GE_PLAN if ge else EA_PLAN if ea or escape else DB_PLAN if saddle else PLAN
        limit = math.floor(GE_STAGES[-1]/qct.DT) if ge else LIMIT
        get_seed = je_seed if escape else ge_seed if ge else ea_seed if ea else db_seed if saddle else seed
        for row, (temp, i) in zip(reader, ((t, j) for t, n in plan.items() for j in range(n)), strict=True):
            expected = get_seed(temp, i)
            if (int(row["T"]), int(row["index"]), int(row["seed"])) != (temp, i, expected):
                raise ValueError("trajectory order")
            root = row["start_root"]
            if escape and (None in row or any(not v for v in row.values())
                           or any(len(row[k]) != 64 or set(row[k])-set("0123456789abcdef")
                                  for k in ("start_root", "end_root"))):
                raise ValueError("RM-27g thermal row")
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
                or (status == 2 and (contact < 0 or ticks != contact + limit))
                or (status == 3 and (contact != -1 or ticks != 3*LIMIT))
                or drift < 0 or not abs(float(row["delta_eV"])) <= (drift + 12) / c.F <= 0.1):
                raise ValueError("invalid record")
            if ge:
                _ge_validate(row)
            if escape and (not 0 <= links < 64 or not 0 <= ticks <= 4*limit or contact > 3*limit
                           or ticks > (contact+limit if contact >= 0 else 3*limit)
                           or bool(running) != (links in (19, 35)) or total > ticks+bool(running)
                           or (spells == 1 and (first != total or running not in (0, first)))
                           or (spells and (contact < 0 or longest+spells-1 > total))
                           or abs(int(row["potential_Q40"])) >= 2**63):
                raise ValueError("RM-27g thermal endpoint")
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


DB = Path("runs/2026-12-31_rm27b")
DB_PIN = "76ca2676f903f60c97e709199972321e8d629363103facc365e4a7001071fdc5"
DIAG_PIN = "f39677e08de400dff5d0ba49b88ee9f3b51ee4256a2ca8f2707d0228e5bbe9b0"
OLD_RAW = "817b737c4f5a6b68c77d9def894150455915df0dc57eca69c7156fd4a438cfd9"
DB_PLAN = {1000: 72000, 1500: 48000, 2000: 32000}
EXTRA = "exit_tick exit_vib exit_rot exit_trans end_vib end_rot end_trans".split()


def check_db() -> None:
    check_pin()
    for stem, pin in (("rm27b", DB_PIN), ("rm27_diagnosis", DIAG_PIN)):
        if hashlib.sha256(Path(f"runs/2026-12-31_{stem}_REGISTRATION.md").read_bytes()).hexdigest() != pin:
            raise ValueError(stem)


def db_seed(temp: int, i: int) -> int:
    if type(temp) is not int or temp not in DB_PLAN or type(i) is not int or not 0 <= i < DB_PLAN[temp]:
        raise ValueError("RM-27b index")
    return 27120261231 * 10**7 + 1000 * temp + i


@cache
def _observer(ea: bool = False) -> Any:
    library = ct.CDLL(str(Path(__file__).resolve().with_name("_carbon_db.so")))
    fn = library.carbon_ea if ea else library.carbon_db
    ptr = ct.POINTER(ct.c_int64)
    fn.argtypes = [ptr, ptr, ptr, ct.c_int, ct.c_int, ct.c_int, ptr, ptr, ptr]
    fn.restype = ct.c_int
    return fn


@cache
def _coeff(ea: bool = False) -> Any:
    values = tuple(k for row in hs.COEFFICIENTS for k in row)
    if ea:
        values += hp.PATH_COEFF
    if len(values) != (70 if ea else 34) or any(type(v) is not int or abs(v) > 100*c.F for v in values):
        raise ArithmeticError("native coefficients")
    return (ct.c_int64 * len(values))(*values)


def observe(frame: c.Frame, mode: int = 0) -> tuple[tuple[int, ...], c.Frame, c.Frame | None]:
    cls = type(frame)
    if (cls not in (c.Frame, hs.HocoFrame, hp.PathFrame) or frame.species != SP or frame.box != qct.BOX
            or frame.momentum() != b.ZERO or type(mode) is not int or not -1 <= mode <= 600000):
        raise ValueError("observer input")
    x, p = ((ct.c_int64 * 12)(*(v for row in data for v in row)) for data in (frame.x, frame.p))
    out, last = (ct.c_int64 * 11)(), (ct.c_int64 * 25)()
    ea = cls is hp.PathFrame
    args = _coeff(ea) if cls is not c.Frame else None
    error = _observer(ea)(x, p, _tables(), mode, LIMIT, WAIT, out, args, last)
    if error:
        raise ArithmeticError(f"observer error {error}")

    def restore(a: Any, d: Any, t: int) -> c.Frame:
        pos, mom = (tuple((z[k], z[k+1], z[k+2]) for k in (0, 3, 6, 9)) for z in (a, d))
        return cls(qct.BOX, SP, pos, mom, frame.tick+t)

    end = restore(x, p, out[0])
    if end.momentum() != b.ZERO or out[9] << 19 != end.forces().potential:
        raise ArithmeticError("observer momentum or potential mismatch")
    exit_frame = restore(last[1:13], last[13:25], last[0]) if last[0] >= 0 else None
    return tuple(out), end, exit_frame


def _measure(job: tuple[int, int, bool]) -> tuple[tuple[object, ...], c.Frame | None, c.Frame]:
    t, i, saddle = job
    start, impact, energy = launch(t, i, saddle=saddle)
    stats, end, leaving = observe(start)
    change = float(end.energy() - start.energy())
    if abs(change) > (stats[10] + 12) / c.F or (stats[10] + 12) * 10 > c.F:
        raise ArithmeticError("energy audit")
    base = (t, i, db_seed(t, i) if saddle else seed(t, i), impact, energy, start.root(), *stats, change, end.root())
    if stats[1] != 1:
        return (*base, *("",)*7), leaving, end
    if bool(stats[5]) != (leaving is not None):
        raise ArithmeticError("exit record")
    sample = ("",)*4 if leaving is None else (leaving.tick, *partition(leaving))
    return (*base, *sample, *partition(end)), leaving, end


def detailed(job: tuple[int, int, bool]) -> tuple[object, ...]:
    return _measure(job)[0]


def db_run(folder: Path, workers: int) -> None:
    check_db()
    _run_batches(folder, workers, ea=False)


def _run_batches(folder: Path, workers: int, *, ea: bool) -> None:
    """Restart only on complete, verified 1000-launch shard boundaries."""
    plan = EA_PLAN if ea else DB_PLAN
    label = "ea-" if ea else ""
    _tables()
    folder.mkdir(parents=True, exist_ok=True)
    with mp.get_context("fork").Pool(workers) as pool:
        for t, count in plan.items():
            for first in range(0, count, 1000):
                name = folder / f"{label}{t}-{first:05d}.tsv"
                mark = name.with_suffix(".sha256")
                if mark.exists():
                    if mark.read_text().strip() != hashlib.sha256(name.read_bytes()).hexdigest():
                        raise ValueError("shard hash")
                    continue
                batch = [(t, i, True) for i in range(first, min(first+1000, count))]
                tmp = name.with_suffix(".partial")
                with tmp.open("w", encoding="ascii", newline="") as stream:
                    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
                    writer.writerows(pool.imap(_ea_row if ea else detailed, batch, chunksize=4))
                tmp.replace(name)
                digest = hashlib.sha256(name.read_bytes()).hexdigest()
                mark.write_text(digest+"\n")
                print(name, digest, flush=True)
    raw = folder / ("rm27c.tsv" if ea else "rm27b.tsv")
    with raw.open("wb") as out:
        out.write(("\t".join(RAW if ea else RAW+EXTRA)+"\n").encode("ascii"))
        for t, count in plan.items():
            for first in range(0, count, 1000):
                out.write((folder/f"{label}{t}-{first:05d}.tsv").read_bytes())
    print("raw SHA-256", hashlib.sha256(raw.read_bytes()).hexdigest())


def _recover(groups: dict[int, list[dict[str, str]]], workers: int) -> None:
    """RM-27 archived roots cannot be converted to energy partitions. Replay every hit."""
    jobs = [(t, int(r["index"]), False) for t, rows in groups.items() for r in rows if r["status"] == "1"]
    _tables()
    with mp.get_context("fork").Pool(workers) as pool:
        for (t, i, _), data in zip(jobs, pool.imap(detailed, jobs, chunksize=2), strict=True):
            row = groups[t][i]
            if tuple(str(v) for v in data[:len(RAW)]) != tuple(row[k] for k in RAW):
                raise ArithmeticError(f"replay mismatch {t} {i}")
            row.update(zip(EXTRA, (str(v) for v in data[len(RAW):]), strict=True))
    print("full product replays matched", len(jobs))


def _validate_products(products: list[dict[str, str]]) -> None:
    for row in products:
        if bool(int(row["spells"])) != bool(row["exit_tick"]):
            raise ValueError("HOCO exit")
        if row["exit_tick"] and not 0 < int(row["exit_tick"]) <= int(row["ticks"]) - WAIT:
            raise ValueError("exit tick")
        for key in EXTRA[1:]:
            if not row["exit_tick"] and key.startswith("exit"):
                if row[key]:
                    raise ValueError("unexpected exit")
            elif not 0 <= float(row[key]) < math.inf:
                raise ValueError("invalid product energy")


def _energy_table(t: int, products: list[dict[str, str]]) -> list[tuple[object, ...]]:
    # Keep explicit zero bins, one boundary exactly at the harmonic cut.
    cuts = (0., .05, .10, .15, .20, .25, .30, ZPE, .35, .40, .50, .60, .70, .80,
            .90, 1., 1.25, 1.5, 1.75, 2., 2.5, 3., 4., math.inf)
    hist: list[tuple[object, ...]] = []
    for key in EXTRA[1:]:
        values = [float(r[key]) for r in products if r[key]]
        for a, d in zip(cuts, cuts[1:]):
            hist.append((t, key, a, d, sum(a <= v < d for v in values), len(values)))
    return hist


def summarize(path: Path, prefix: Path, saddle: bool, workers: int) -> None:
    check_db()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print("input SHA-256", digest)
    if not saddle and digest != OLD_RAW:
        raise ValueError("law-18 raw digest")
    groups = read_raw(path, saddle=saddle)
    if not saddle:
        _recover(groups, workers)
    totals: dict[int, carbon_score.Row] = {}
    summary: list[tuple[object, ...]] = []
    hist: list[tuple[object, ...]] = []
    rates: list[tuple[object, ...]] = []
    products: list[tuple[object, ...]] = []
    for t, rows in groups.items():
        n = len(rows)
        hits = [r for r in rows if r["status"] == "1"]
        _validate_products(hits)
        hist.extend(_energy_table(t, hits))
        products.extend((t, r["index"], r["spells"], *(r[k] for k in EXTRA)) for r in hits)
        exited = [r for r in hits if r["exit_tick"]]
        below = sum(float(r["end_vib"]) < ZPE for r in hits)
        low_exit = sum(float(r["exit_vib"]) < ZPE for r in exited)
        revived = sum(float(r["exit_vib"]) < ZPE <= float(r["end_vib"]) for r in exited)
        lost = sum(float(r["end_vib"]) < ZPE <= float(r["exit_vib"]) for r in exited)
        state = Counter(int(r["status"]) for r in rows)
        seen = [r for r in rows if int(r["spells"])]
        residents = sum(r["status"] == "2" and int(r["running"]) > 0 for r in rows)
        scale = flux(t)*electronic(t)
        totals[t] = (n, len(hits), below, len(seen), residents, scale, evaluated(t))
        events = [first_spell(r) for r in seen]
        q50 = survival(events)[0][2] if events else None
        summary.append((t, n, sum(int(r["ticks"]) for r in rows), state[0], state[1], state[2], state[3],
                        len(seen), residents, residents/n, sum(j for _, j in events), q50,
                        sum(first_spell(r)[0]*qct.DT < 50 for r in exited),
                        len(exited), low_exit, low_exit/len(exited) if exited else None, revived, lost, below,
                        median(float(r["exit_vib"]) for r in exited) if exited else None,
                        median(float(r["end_vib"]) for r in hits) if hits else None,
                        max(int(r["drift_Q40"])+12 for r in rows)/c.F,
                        max(abs(float(r["delta_eV"])) for r in rows)))
        for kind, k in (("raw", len(hits)), ("filtered", len(hits)-below)):
            lo, hi = interval(k, n)
            rates.append((t, kind, n, k, scale, k*scale/n, lo*scale, hi*scale, evaluated(t),
                          k*scale/n/evaluated(t), (k+state[2]+state[3])*scale/n/evaluated(t)))
    _tsv(Path(f"{prefix}_energy.tsv"), "T component lo_inclusive_eV hi_exclusive_eV count n", hist)
    _tsv(Path(f"{prefix}_outcomes.tsv"),
         "T N steps return hit timeout guard ever_HOCO residents residents_per_N first_censored first_KM_median_fs "
         "hits_first_lt50fs hits_with_exit low_exit low_exit_fraction low_to_high high_to_low low_end "
         "median_exit_vib_eV median_end_vib_eV max_drift_bound_eV max_endpoint_eV", summary)
    _tsv(Path(f"{prefix}_product.tsv"), "T index spells " + " ".join(EXTRA), products)
    _tsv(Path(f"{prefix}_zpe_rates.tsv"),
         "T cut N count weighted_flux k lo95 hi95 reference ratio all_unresolved_ratio", rates)
    if saddle:
        scored = carbon_score.score(totals)
        _tsv(Path(f"{prefix}_gate.tsv"), carbon_score.HEADER, scored)
        print("RM-27b", scored[0][-1])


def _mode_sample(job: tuple[int, int, bool]) -> tuple[tuple[object, ...], list[tuple[str, tuple[float, float, float]]]]:
    data, leave, end = _measure(job)
    values = [("end", modes(end))]
    if leave is not None:
        values.append(("exit", modes(leave)))
    return data, values


def mode_sensitivity(path: Path, prefix: Path, saddle: bool, workers: int) -> None:
    """Additional harmonic cut after seeing legacy total deficits, never used to score."""
    check_db()
    pin = "7ae34d52a58ffd9bf46a4eccf5584032d4f8b80c89daf311daad8ad2ab9af27f"
    if hashlib.sha256(Path("runs/2026-12-31_rm27_modes_REGISTRATION.md").read_bytes()).hexdigest() != pin:
        raise ValueError("supplement")
    if not saddle and hashlib.sha256(path.read_bytes()).hexdigest() != OLD_RAW:
        raise ValueError("legacy input")
    groups = read_raw(path, saddle=saddle)
    jobs = [(t, int(r["index"]), saddle) for t, rows in groups.items() for r in rows if r["status"] == "1"]
    samples: dict[tuple[int, str], list[tuple[float, float, float]]] = {
        (t, label): [] for t in groups for label in ("exit", "end")
    }
    _tables()
    labels = RAW+EXTRA if saddle else RAW
    with mp.get_context("fork").Pool(workers) as pool:
        for (t, i, _), (record, observations) in zip(jobs, pool.imap(_mode_sample, jobs, chunksize=2), strict=True):
            if any(str(v) != groups[t][i][k] for k, v in zip(labels, record)):
                raise ArithmeticError(f"product mismatch {t} {i}")
            for label, sample in observations:
                samples[t, label].append(sample)
    rows: list[tuple[object, ...]] = []
    for (t, label), data in samples.items():
        counts = [sum(v[j] < floor for v in data) for j, floor in enumerate(FLOORS)]
        under = sum(any(x < cut for x, cut in zip(v, FLOORS, strict=True)) for v in data)
        k = flux(t)*electronic(t)*(len(data)-under)/len(groups[t])
        rows.append((t, label, len(data), *counts, under, under/len(data) if data else None, k, k/evaluated(t)))
    print("identical full product records", len(jobs), "thresholds", FLOORS)
    _tsv(Path(f"{prefix}_modes.tsv"),
         "T sample products sym_low antisym_low bend_pair_low any_low any_fraction diagnostic_k ratio", rows)


EA = Path("runs/2026-12-31_rm27c")
EA_PIN = "0a4ce3ee5e8de96bd98e7dfb04687aec12e533fff6d72c3e29be31a5b3347873"
EA_PLAN = {1000: 24000, 1500: 16000, 2000: 12000}
EA_BAND = (100, 1000)


def check_ea() -> None:
    check_db()
    if hashlib.sha256(Path(f"{EA}_REGISTRATION.md").read_bytes()).hexdigest() != EA_PIN:
        raise ValueError("RM-27c registration")


def ea_seed(temp: int, i: int) -> int:
    if type(temp) is not int or temp not in EA_PLAN or type(i) is not int or not 0 <= i < EA_PLAN[temp]:
        raise ValueError("RM-27c index")
    return 27220261231 * 10**7 + 1000 * temp + i


def _ea_row(job: tuple[int, int, bool]) -> tuple[object, ...]:
    t, i, _ = job
    start, impact, energy = launch(t, i, path=True)
    stats, end, _ = observe(start)
    change = end.energy() - start.energy()
    if not abs(change) <= Fraction(stats[10]+12, c.F) <= Fraction(1, 10):
        raise ArithmeticError("RM-27c energy audit")
    return (t, i, ea_seed(t, i), impact, energy, start.root(), *stats, float(change), end.root())


def ea_run(folder: Path, workers: int) -> None:
    check_ea()
    _run_batches(folder, workers, ea=True)


def ea_gate(rates: dict[int, Fraction], medians: dict[int, float | None]) -> tuple[object, ...]:
    """Endpoint secant of ln(k) vs 1/T. Use exact inclusive gates on the supplied rate scales."""
    if rates.keys() != EA_PLAN.keys() or medians.keys() != EA_PLAN.keys() or any(v < 0 for v in rates.values()):
        raise ValueError("RM-27c inputs")
    ref = {t: Fraction(evaluated(t)) for t in EA_PLAN}
    rates_ok = all(ref[t] <= 3*k and k <= 3*ref[t] for t, k in rates.items())
    residence_ok = all(v is not None and EA_BAND[0] <= v <= EA_BAND[1] for v in medians.values())
    a, d = 1000, 2000
    dx = 1/d - 1/a
    q = ref[d]/ref[a]
    reference = math.log(q) / dx
    slope = error = None
    slope_ok = False
    if rates[a] and rates[d]:
        ratio = rates[d]/rates[a]
        slope = math.log(ratio) / dx
        error = abs(slope/reference - 1)
        # q>1. Squaring cancels the half-integer exponents at both cutoffs.
        slope_ok = q <= ratio**2 <= q**3
    verdict = "PASS" if rates_ok and slope_ok and residence_ok else "FAIL"
    return (a, d, slope, reference, error, *EA_BAND, int(rates_ok), int(slope_ok), int(residence_ok), verdict)


def _first_km(events: list[tuple[int, bool]]) -> Iterator[tuple[int, int, int, int, Fraction]]:
    """Risk set before the tick and exact survival after its exits, before tied censors."""
    remaining = len(events)
    survival_prob = Fraction(1)
    counts = Counter(events)
    for tick in sorted({t for t, _ in events}):
        exits = counts[tick, False]
        survival_prob *= Fraction(remaining-exits, remaining)
        yield tick, remaining, exits, counts[tick, True], survival_prob
        remaining -= exits + counts[tick, True]


def first_median(events: list[tuple[int, bool]]) -> float | None:
    """First tick with KM survival at or below one half, with exact tie handling."""
    for tick, _, _, _, survival_prob in _first_km(events):
        if 2*survival_prob <= 1:
            return tick*qct.DT
    return None


def ea_score(path: Path, prefix: Path) -> None:
    check_ea()
    groups = read_raw(path, ea=True)
    print("input SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())
    _ea_results(groups, prefix, "RM-27c")


def _ea_results(groups: dict[int, list[dict[str, str]]], prefix: Path, label: str) -> tuple[object, ...]:
    rates: dict[int, Fraction] = {}
    medians: dict[int, float | None] = {}
    outcomes: list[tuple[object, ...]] = []
    for t, rows in groups.items():
        counts = Counter(int(r["status"]) for r in rows)
        n, k = len(rows), counts[1]
        events = [first_spell(r) for r in rows if int(r["spells"])]
        q50 = first_median(events)
        medians[t] = q50
        # Diagnostic bounds on the empirical lower median of the finite
        # sample. Complete every censor at its observation time or at infinity.
        rank = (len(events)-1)//2
        exits = sorted(tick for tick, censored in events if not censored)
        earliest = sorted(tick for tick, _ in events)[rank]*qct.DT if events else None
        latest = exits[rank]*qct.DT if events and rank < len(exits) else None
        residents = sum(r["status"] == "2" and int(r["running"]) > 0 for r in rows)
        scale, ref = flux(t)*electronic(t), Fraction(evaluated(t))
        rates[t] = Fraction(scale)*k/n
        ratio = rates[t]/ref
        lo, hi = interval(k, n)
        outcomes.append((
            t, n, sum(int(r["ticks"]) for r in rows), counts[0], k, counts[2], counts[3],
            sum(int(r["contact"]) >= 0 for r in rows), len(events), residents,
            residents/len(events) if events else None, sum(flag for _, flag in events), q50,
            int(q50 is not None and EA_BAND[0] <= q50 <= EA_BAND[1]), scale,
            float(rates[t]), scale*lo, scale*hi, float(ref), float(ratio), int(1 <= 3*ratio and ratio <= 3),
            math.sqrt((n-k)/(n*k)) if k else None, (k+counts[2]+counts[3])*scale/n/float(ref),
            max(int(r["drift_Q40"])+12 for r in rows)/c.F, max(abs(float(r["delta_eV"])) for r in rows),
            earliest, latest, sum(r["status"] == "1" and int(r["spells"]) > 0 for r in rows),
        ))
    decision = ea_gate(rates, medians)
    _tsv(Path(f"{prefix}_outcomes.tsv"),
         "T N steps return hit timeout guard contact ever_HOCO residents residents_per_ever first_censored "
         "first_KM_median_fs residence_ok weighted_flux k_raw lo95 hi95 k_ref ratio rate_ok MC_rel_sigma "
         "all_unresolved_ratio max_drift_bound_eV max_endpoint_eV empirical_min_fs empirical_max_fs hits_via_HOCO", outcomes)
    _tsv(Path(f"{prefix}_gate.tsv"),
         "T1 T2 slope_K ref_slope_K relative_error median_min_fs median_max_fs rates_ok slope_ok residence_ok verdict",
         [decision])
    print(label, decision)
    return decision


FA = Path("runs/2026-12-31_rm27d")
FA_PIN = "341ed3b7e5464e3a734a598c556d8ebe49c55a1bbb9bb769096b7bc71bed74be"
EA_RAW = "44c952fbf405f3d096b5f493d14f4a559eac558348664896f0f24baa4ad08557"
FA_STAGES = (1200, 20000, 100000, 500000, 2000000, 5000000)  # fs after original contact
FA_COUNTS = {1000: (224, 223), 1500: (98, 98), 2000: (30, 30)}
FA_AUX = ["since", "initial_Q40"]
FA_XP = [f"{name}{j}" for name in ("x", "p") for j in range(12)]
FA_FIELDS = RAW + FA_AUX + FA_XP
Row = dict[str, str]


def check_fa() -> None:
    check_ea()
    if hashlib.sha256(Path(f"{FA}_REGISTRATION.md").read_bytes()).hexdigest() != FA_PIN:
        raise ValueError("RM-27d registration")


def fa_cohort(groups: dict[int, list[Row]]) -> list[Row]:
    selected: list[Row] = []
    for t, rows in groups.items():
        keep = [r for r in rows if r["status"] == "2" and int(r["running"])]
        if (len(keep), sum(first_spell(r)[1] for r in keep)) != FA_COUNTS[t]:
            raise ValueError("RM-27d cohort")
        selected.extend(keep)
    return selected


@cache
def _fa_native() -> Any:
    fn = ct.CDLL(str(Path(__file__).resolve().with_name("_carbon_fa.so"))).carbon_fa
    ptr = ct.POINTER(ct.c_int64)
    fn.argtypes = [ptr, ptr, ptr, ct.c_int, ct.c_int, ct.c_int, ptr, ptr]
    fn.restype = ct.c_int
    return fn


def fa_segment(frame: c.Frame, limit: int, previous: tuple[int, ...] = (),
               wait: int = WAIT) -> tuple[tuple[int, ...], hp.PathFrame]:
    """Take an absolute post-contact deadline. The saved tick has already been observed."""
    if (type(frame) is not hp.PathFrame or frame.species != SP or frame.box != qct.BOX
            or frame.momentum() != b.ZERO or type(limit) is not int or not 1 <= limit <= 510000000
            or type(wait) is not int or not 1 <= wait <= 600000
            or (not previous and frame.tick) or (previous and (len(previous) != 13 or previous[0] != frame.tick
                or any(type(v) is not int or not -(1 << 63) <= v < 1 << 63 for v in previous)))):
        raise ValueError("FA checkpoint")
    x, p = ((ct.c_int64 * 12)(*(v for row in data for v in row)) for data in (frame.x, frame.p))
    out = (ct.c_int64 * 13)(*previous)
    error = _fa_native()(x, p, _tables(), int(bool(previous)), limit, wait, out, _coeff(True))
    if error:
        raise ArithmeticError(f"FA observer error {error}")
    pos, mom = (tuple((z[k], z[k+1], z[k+2]) for k in (0, 3, 6, 9)) for z in (x, p))
    end = hp.PathFrame(qct.BOX, SP, pos, mom, out[0])
    if end.momentum() != b.ZERO or out[9] << 19 != end.forces().potential:
        raise ArithmeticError("FA momentum or potential mismatch")
    return tuple(out), end


def _fa_restore(row: Row) -> tuple[tuple[int, ...], hp.PathFrame]:
    vectors = [sub.vector(*(int(row[k]) for k in FA_XP[j:j+3])) for j in range(0, 24, 3)]
    stats = tuple(int(row[k]) for k in RAW[6:17] + FA_AUX)
    frame = hp.PathFrame(qct.BOX, SP, tuple(vectors[:4]), tuple(vectors[4:]), stats[0])
    if frame.root() != row["end_root"] or stats[9] << 19 != frame.forces().potential:
        raise ValueError("FA frame mismatch")
    return stats, frame


def _fa_job(job: tuple[Row, int]) -> Row:
    row, horizon = job
    if row["status"] != "2":
        return row
    t, i = int(row["T"]), int(row["index"])
    start, impact, energy = launch(t, i, path=True)
    if horizon == FA_STAGES[0]:
        stats, end = fa_segment(start, LIMIT)
    else:
        old, saved = _fa_restore(row)
        stats, end = fa_segment(saved, math.floor(horizon/qct.DT), old)
        if stats[2] != old[2] or stats[10] < old[10] or stats[12] != old[12]:
            raise ArithmeticError("FA history reset")
        if not first_spell(row)[1] and stats[6] != old[6]:
            raise ArithmeticError("overwrote completed first spell")
    change = end.energy() - start.energy()
    if not abs(change) <= Fraction(stats[10]+12, c.F) <= Fraction(1, 10):
        raise ArithmeticError("FA energy audit")
    raw = (t, i, ea_seed(t, i), impact, energy, start.root(), *stats[:11], float(change), end.root())
    if horizon == FA_STAGES[0] and (tuple(map(str, raw)) != tuple(row[k] for k in RAW) or stats[11] != -1):
        raise ValueError(f"RM-27c mismatch at {t} {i}")
    state = (*raw, *stats[11:], *(v for arr in (end.x, end.p) for vec in arr for v in vec))
    return dict(zip(FA_FIELDS, map(str, state), strict=True))


def _fa_stage(path: Path, records: list[Row], horizon: int, pool: Any) -> list[Row]:
    """Commit a complete scratch table, then reload it, including the 1.2 ps anchors."""
    tmp = path.with_suffix(".partial")
    with tmp.open("w", encoding="ascii", newline="") as out:
        writer = csv.DictWriter(out, FA_FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for idx, row in enumerate(pool.imap(_fa_job, [(r, horizon) for r in records]), 1):
            writer.writerow(row)
            if idx % 32 == 0:
                out.flush()
                print(horizon, idx, flush=True)
    tmp.replace(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(path, digest, flush=True)
    with path.open(encoding="ascii", newline="") as stream:
        saved = list(csv.DictReader(stream, delimiter="\t"))
    for old, new in zip(records, saved, strict=True):
        if (any(old[k] != new[k] for k in RAW[:6]) or (old["status"] != "2" and old != new)
                or new["status"] not in ("0", "1", "2") or new["contact"] != old["contact"]
                or (new["status"] == "2" and int(new["ticks"])-int(new["contact"]) != math.floor(horizon/qct.DT))):
            raise ValueError("FA checkpoint identity or deadline")
    return saved


def _fa_summary(groups: dict[int, list[Row]], records: list[Row], horizon: int) -> list[tuple[object, ...]]:
    """Update just the selected rows. Counts are cumulative within the frozen cohort."""
    summary: list[tuple[object, ...]] = []
    for t, rows in groups.items():
        subset = [r for r in records if int(r["T"]) == t]
        counts = Counter(r["status"] for r in subset)
        f, bck, u = (counts[s] for s in ("1", "0", "2"))
        n = len(subset)
        if f + bck + u != n or n != FA_COUNTS[t][0] or len({r["index"] for r in subset}) != n:
            raise ValueError("FA branch count")
        extra = 0
        for r in subset:
            i = int(r["index"])
            if rows[i]["start_root"] != r["start_root"]:
                raise ValueError("FA launch identity")
            rows[i] = r
            extra += int(r["ticks"]) - int(r["contact"]) - LIMIT
        events = [first_spell(r) for r in rows if int(r["spells"])]
        censored = sum(c for _, c in events)
        q50 = first_median(events)
        if not censored and q50 != sorted(events)[(len(events)-1)//2][0]*qct.DT:
            raise ArithmeticError("inconsistent uncensored KM")
        summary.append((horizon, t, n, f, bck, u, (f+bck)/n, f/n, bck/n,
                        f/(f+bck) if f+bck else None, len(events), censored, q50, extra))
    return summary


def fa_score(groups: dict[int, list[Row]], stages: list[tuple[object, ...]], prefix: Path) -> None:
    _tsv(Path(f"{prefix}_branches.tsv"),
         "horizon_fs T selected forward back open resolved_fraction forward_fraction back_fraction "
         "forward_given_resolved ever_HOCO first_censored first_KM_median_fs extra_ticks", stages)
    _ea_results(groups, prefix, "RM-27d")
    # The two adjacent secants are descriptive only. Reuse the original
    # Wilson routine for the dimensionless success probability as well.
    rates: dict[int, float] = {}
    probs: list[tuple[object, ...]] = []
    curve: list[tuple[object, ...]] = []
    for t, rows in groups.items():
        k = sum(r["status"] == "1" for r in rows)
        n = len(rows)
        rates[t] = flux(t)*electronic(t)*k/n
        probs.append((t, n, k, k/n, *interval(k, n)))
        events = [first_spell(r) for r in rows if int(r["spells"])]
        for tick, risk, exits, censors, s in _first_km(events):
            curve.append((t, tick, tick*qct.DT, risk, exits, censors, s.numerator, s.denominator, float(s)))
    _tsv(Path(f"{prefix}_km.tsv"), "T ticks fs at_risk exits censored S_num S_den survival", curve)
    _tsv(Path(f"{prefix}_fractions.tsv"), "T N hits probability lo95 hi95", probs)
    for a, d in ((1000, 1500), (1500, 2000)):
        dx = 1/d - 1/a
        slope = math.log(rates[d]/rates[a])/dx
        ref = math.log(evaluated(d)/evaluated(a))/dx
        print("diagnostic only", a, d, slope, ref, abs(slope/ref - 1))


def fa_extend(path: Path, prefix: Path, workers: int) -> None:
    """Pass the original raw file. Keep exact state checkpoints next to that file, outside git."""
    check_fa()
    if hashlib.sha256(path.read_bytes()).hexdigest() != EA_RAW:
        raise ValueError("RM-27c raw digest")
    print("verified RM-27c", EA_RAW, flush=True)
    groups = read_raw(path, ea=True)
    records = fa_cohort(groups)
    stages: list[tuple[object, ...]] = []
    _tables()
    with mp.get_context("fork").Pool(workers) as pool:
        for horizon in FA_STAGES:
            dest = path.with_name(f"rm27d-{horizon}.tsv")
            records = _fa_stage(dest, records, horizon, pool)
            step = _fa_summary(groups, records, horizon)
            print("stage", step, flush=True)
            stages.extend(step)
            if not any(r["status"] == "2" for r in records):
                break
    fa_score(groups, stages, prefix)


GE = Path("runs/2026-12-31_rm27e")
GE_PIN = "75a99b8517501bef92b4298e1ce58e97e43843389895e7006bc444a968fa7760"
GE_BRANCH_PIN = "aff742a17ad94d8a6e5b16280892caad559de685e9a5aac413b777ed48d22d94"
GE_STAGES = FA_STAGES[:4]
GE_PLAN = {1000: 24000, 1500: 16000, 2000: 12000}
GE_FIELDS = RAW + ["deadline_fs", "timeout_mask", "resident_mask"]


def check_ge() -> None:
    check_fa()
    for path, pin in (
        (Path(f"{GE}_REGISTRATION.md"), GE_PIN),
        (Path(f"{GE}_branch_REGISTRATION.md"), GE_BRANCH_PIN),
        (Path("experiments/carbon.cpp"), "f698ccb0a9daa5613d7ac7ffc595153426a4b446dcfdb474382e22b52259f39a"),
        (Path("src/simtheory/contracts/reactive_md/hoco_path.py"),
         "7598f33cc6b6358a38f35486d08891646cf6a3d469a93fcd5ad6ae57a6a4e13b"),
    ):
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f"RM-27e pin mismatch: {path}")


def ge_seed(temp: int, i: int) -> int:
    if type(temp) is not int or temp not in GE_PLAN or type(i) is not int or not 0 <= i < GE_PLAN[temp]:
        raise ValueError("RM-27e index")
    return 27420261231 * 10**7 + 1000 * temp + i


def _ge_job(job: tuple[int, int]) -> tuple[object, ...]:
    """Follow all contact timeouts. Preserve observer, absolute clock and staggered state."""
    t, i = job
    start, impact, energy = launch(t, i, path=True, fresh=True)
    frame = start
    initial = start.energy()
    prior: tuple[int, ...] = ()
    timeouts = residents = 0
    for j, deadline in enumerate(GE_STAGES):
        limit = math.floor(deadline/qct.DT)
        stats, frame = fa_segment(frame, limit, prior)
        if prior and (stats[2] != prior[2] or stats[10] < prior[10] or stats[12] != prior[12]
                      or stats[3] < prior[3] or stats[5] < prior[5]
                      or (prior[5] and (prior[5] > 1 or not prior[7]) and stats[6] != prior[6])):
            raise ArithmeticError("RM-27e history")
        change = frame.energy() - initial
        if not abs(change) <= Fraction(stats[10]+12, c.F) <= Fraction(1, 10):
            raise ArithmeticError("RM-27e energy")
        if stats[1] != 2:
            break
        if stats[2] < 0 or stats[0]-stats[2] != limit:
            raise ArithmeticError("RM-27e timeout")
        prior = stats
        timeouts |= 1 << j
        if stats[7]:
            residents |= 1 << j
    return (t, i, ge_seed(t, i), impact, energy, start.root(), *stats[:11],
            float(change), frame.root(), deadline, timeouts, residents)


def ge_run(path: Path, workers: int) -> None:
    """Produce canonical ordered raw rows, with a scratch journal in completion order."""
    check_ge()
    if path.exists() or not 1 <= workers <= 32:
        raise ValueError("use a new RM-27e path and 1..32 workers")
    _tables()
    tasks = [(t, i) for i in range(max(GE_PLAN.values())) for t, n in GE_PLAN.items() if i < n]
    journal = path.with_suffix(".partial")
    records: dict[tuple[int, int], tuple[object, ...]] = {}
    with journal.open("x", encoding="ascii", newline="") as stream, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(GE_FIELDS)
        for row in pool.imap_unordered(_ge_job, tasks, chunksize=4):
            writer.writerow(row)
            records[int(str(row[0])), int(str(row[1]))] = row
            if len(records) % 1000 == 0:
                stream.flush()
                print("completed", len(records), flush=True)
        pool.close()
        pool.join()
    _tsv(path, " ".join(GE_FIELDS), [records[key] for key in sorted(tasks)])
    journal.unlink()


def _ge_counts(origin: int, frequencies: tuple[float, ...], rotor: tuple[float, float, float],
               well: bool) -> Iterator[tuple[int, list[int]]]:
    """Yield energy origin and a reused array of state counts for J = 0,...,420."""
    # Preserve decimal ties such as TS1 at K=50 (8610.5 cm^-1).
    a, rb, rc = (Fraction(str(x)) for x in rotor)
    mean = (rb+rc)/2
    # Well index i represents an upper window edge, 50 above the bin centre.
    origin -= 50 if well else 0
    size = 40000-origin
    vib = [0]*size
    vib[0] = 1
    for frequency in frequencies:
        step = round(frequency)
        for i in range(step, size):
            vib[i] += vib[i-step]
    for i in range(1, size):
        vib[i] += vib[i-1]
    if well:
        for i in range(size-1, 100, -1):
            vib[i] -= vib[i-101]
    # At J=0 only K=0 contributes. Each subsequent J admits K=±J.
    counts = vib.copy()
    for j in range(421):
        if j:
            shift = round((a-mean)*j*j)
            for i in range(size-shift):
                counts[i+shift] += 2*vib[i]
        yield origin+round(mean*j*(j+1)), counts


def _ge_mixture(cells: list[tuple[int, int, float, float]], temp: int) -> tuple[float, float]:
    """Median of the mixture of exponential survivals and eventual product probability."""
    weights = [w*math.exp(-1.4387768775*e/temp) for e, w, _, _ in cells]
    total = math.fsum(weights)
    kinetics = [(w, cell[2]) for w, cell in zip(weights, cells, strict=True)]
    branch = math.fsum(w*cell[3] for w, cell in zip(weights, cells, strict=True))/total
    lo, hi = 0.0, 1e9
    if math.fsum(w*math.exp(-k*hi) for w, k in kinetics) > total/2:
        raise ArithmeticError("unbracketed RRKM median")
    for _ in range(60):
        mid = (lo+hi)/2
        if math.fsum(w*math.exp(-k*mid) for w, k in kinetics) > total/2:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2, branch


def ge_proxy() -> dict[int, tuple[float, float]]:
    """Secondary RRKM estimate (fs, H+CO2 fraction). Never a published observation."""
    # Nguyen et al., doi:10.1021/jz300443a SI, rovibrational data and Table S1.
    # Order: trans, cis, TS1, TS2. Omit imaginary modes. Energies in kJ/mol.
    modes_cm = (
        (536.0050, 620.9276, 1085.7326, 1257.8806, 1894.8421, 3828.9101),
        (577.6555, 603.9571, 1079.5105, 1313.4618, 1854.7858, 3664.1719),
        (200.6920, 202.0826, 642.6287, 2143.4310, 3752.7140),
        (519.4919, 648.6065, 947.4748, 1305.4485, 2165.8350),
    )
    rotors = ((5.5298, .3826, .3578), (4.6928, .3931, .3627),
              (3.6640, .2264, .2132), (7.4417, .3689, .3515))
    heat = (-123.24, -116.08, -2.63, 10.45)
    zeros = [v/0.0119626565638697 + sum(freq)/2 for v, freq in zip(heat, modes_cm, strict=True)]
    sources = [_ge_counts(round(zeros[i]-zeros[2]), modes_cm[i], rotors[i], i < 2) for i in range(4)]
    cells: list[tuple[int, int, float, float]] = []
    for j, ((xt, dt), (xc, dc), (x1, n1), (x2, n2)) in enumerate(zip(*sources, strict=True)):
        for e in range(10, 40000, 20):
            if e < x1:
                continue
            back = n1[e-x1]
            forward = n2[e-x2] if e >= x2 else 0
            pooled = (dt[e-xt] if e >= xt else 0) + (dc[e-xc] if e >= xc else 0)
            if back and pooled:
                k_fs = 2.99792458e-5*(back+forward)/(pooled/101)
                cells.append((e, (2*j+1)*back, k_fs, forward/(back+forward)))
    return {t: _ge_mixture(cells, t) for t in (1000, 1500, 2000)}


def _ge_validate(row: Row) -> None:
    if None in row or any(row[k] is None for k in GE_FIELDS):
        raise ValueError("RM-27e fields")
    status, tick, contact, links, first, spells, running, deadline, mask, on = (
        int(row[k]) for k in "status ticks contact links first spells running deadline_fs timeout_mask resident_mask".split()
    )
    j = GE_STAGES.index(deadline)
    expected = (1 << (j + int(status == 2))) - 1
    elapsed = tick-contact
    if (mask != expected or on < 0 or on & ~mask or not 0 <= links < 64
            or bool(running) != (links in (19, 35)) or (running and status != 2)
            or (status == 2 and bool(running) != bool(on & (1 << j)))
            or (spells == 1 and running and first != running)
            or (on and not spells) or (spells and contact < 0)
            or (contact == -1 and (j or tick > 3*LIMIT))
            or (contact >= 0 and (contact > 3*LIMIT or elapsed > math.floor(deadline/qct.DT)))
            or (j and elapsed <= math.floor(GE_STAGES[j-1]/qct.DT))):
        raise ValueError("RM-27e observer")


def ge_association(t: int) -> float:
    """High-pressure association fit in Jaziri et al., Table A1, p. 2437."""
    return 1.52e-17*t**1.858*math.exp(28.8/t) + 4.78e-8*t**(-1.851)*math.exp(-318/t)


def _ge_band(ratio: Fraction | None) -> str:
    if ratio is None:
        return "UNKNOWN"
    return "PASS" if 1 <= 3*ratio and ratio <= 3 else "FAIL"


def _ge_joint(*statuses: str) -> str:
    if not statuses or not set(statuses) <= {"PASS", "FAIL", "UNKNOWN", "INCONCLUSIVE"}:
        raise ValueError("RM-27e components")
    if "FAIL" in statuses:
        return "FAIL"
    return "PASS" if all(s == "PASS" for s in statuses) else "INCONCLUSIVE"


def _ge_deadlines(t: int, rows: list[Row]) -> Iterator[tuple[object, ...]]:
    """Cumulative outcomes, with all timeouts included at each horizon."""
    for j, horizon in enumerate(GE_STAGES):
        counts = Counter(2 if int(r["timeout_mask"]) & (1 << j) else int(r["status"]) for r in rows)
        resident = sum(bool(int(r["resident_mask"]) & (1 << j)) for r in rows)
        yield horizon, t, len(rows), counts[0], counts[1], counts[2], counts[3], resident


def _ge_ratio(value: Fraction | None, ref: float) -> float | None:
    return float(value/ref) if value is not None else None


def ge_tables(groups: dict[int, list[Row]], proxy: dict[int, tuple[float, float]], prefix: Path) -> None:
    """Score a validated ensemble. No proxy can fill a missing primary reference."""
    rates: dict[int, Fraction] = {}
    medians: dict[int, float | None] = {}
    outcomes: list[tuple[object, ...]] = []
    branches: list[tuple[object, ...]] = []
    references: list[tuple[object, ...]] = []
    km: list[tuple[object, ...]] = []
    stages: list[tuple[object, ...]] = []
    life_gates: list[str] = []
    branch_gates: list[str] = []
    capture_gates: list[str] = []
    for t in GE_PLAN:
        rows = groups[t]
        n = len(rows)
        if not n:
            raise ValueError("empty RM-27e group")
        counts = Counter(int(r["status"]) for r in rows)
        k, u = counts[1], counts[2]+counts[3]
        stages.extend(_ge_deadlines(t, rows))
        scale, ref = flux(t)*electronic(t), Fraction(evaluated(t))
        rates[t] = Fraction(scale)*k/n
        lo, hi = interval(k, n)
        outcomes.append((t, n, sum(int(r["ticks"]) for r in rows), sum(int(r["contact"]) >= 0 for r in rows),
                         counts[0], k, counts[2], counts[3], k/n, scale, float(rates[t]), lo*scale, hi*scale,
                         float(ref), float(rates[t]/ref), _ge_band(rates[t]/ref), scale*(k+u)/n/float(ref),
                         max(int(r["drift_Q40"])+12 for r in rows)/c.F, max(abs(float(r["delta_eV"])) for r in rows)))
        cohort = [r for r in rows if int(r["spells"])]
        events = [first_spell(r) for r in cohort]
        for tick, risk, exits, censored, s in _first_km(events):
            km.append((t, tick, tick*qct.DT, risk, exits, censored, s.numerator, s.denominator, float(s)))
        med = medians[t] = first_median(events)
        m = len(cohort)
        f, back, unresolved = (sum(r["status"] == str(j) for r in cohort) for j in (1, 0, 2))
        if f+back+unresolved != m:
            raise ValueError("guard in HOCO cohort")
        frac = Fraction(f, m) if m else None
        rank = (m-1)//2
        complete = sorted(tick for tick, cens in events if not cens)
        early = sorted(events)[rank][0]*qct.DT if m else None
        late = complete[rank]*qct.DT if 0 <= rank < len(complete) else None
        branches.append((t, m, f, back, unresolved, k-f, f/m if m else None,
                         *(interval(f, m) if m else (None, None)), (f+unresolved)/m if m else None,
                         back/m if m else None, sum(int(r["spells"]) > 1 for r in cohort),
                         m-len(complete), med, early, late, scale*m/n))
        lifetime, product = proxy[t]
        capture = ge_association(t)
        model = ref/Fraction(capture)
        time_ratio = Fraction(med)/Fraction(lifetime) if med is not None else None
        life_gates.append(_ge_band(time_ratio))
        branch_gates.append(_ge_band(frac/Fraction(product) if frac is not None else None))
        capture_gates.append(_ge_band(frac/model if frac is not None else None))
        references.append((t, "NA", "UNKNOWN", "NA", "UNKNOWN", lifetime,
                           float(time_ratio) if time_ratio is not None else None, life_gates[-1],
                           product, _ge_ratio(frac, product), branch_gates[-1], capture, float(model),
                           float(frac/model) if frac is not None else None, capture_gates[-1],
                           med/3 if med is not None else None, 3*med if med is not None else None,
                           f/(3*m) if m else None, min(1., 3*f/m) if m else None))
    # Share the old rate and endpoint tests only. Never reuse its lifetime decision.
    a, d, slope, jw, error, _, _, rok, sok, _, _ = ea_gate(rates, medians)
    rate_test = "PASS" if rok else "FAIL"
    slope_test = "PASS" if sok else "FAIL"
    rr_life = _ge_joint(*life_gates)
    rr_branch = _ge_joint(*branch_gates)
    jw_branch = _ge_joint(*capture_gates)
    decisions: list[tuple[object, ...]] = []
    for name, life, branch in (("published", "UNKNOWN", "UNKNOWN"),
                               ("RRKM", rr_life, rr_branch), ("RRKM_JW", rr_life, jw_branch)):
        verdict = _ge_joint(rate_test, slope_test, life, branch)
        decisions.append((name, a, d, slope, jw, error, rate_test, slope_test, life, branch, verdict))
        print("RM-27e", decisions[-1])
    _tsv(Path(f"{prefix}_gate.tsv"),
         "reference T1 T2 slope_K JW_slope_K relative_error rates slope lifetime branch joint", decisions)
    _tsv(Path(f"{prefix}_outcomes.tsv"),
         "T N ticks contact return hit timeout guard hit_per_N weighted_flux k lo95 hi95 JW ratio rate_gate "
         "ratio_all_open_hit max_drift_bound_eV max_endpoint_eV", outcomes)
    _tsv(Path(f"{prefix}_branches.tsv"),
         "T ever_HOCO forward back open bypass B lo95 hi95 B_all_open_hit back_fraction reentries "
         "first_censored KM_median_fs min_median_fs max_median_fs k_ever_HOCO", branches)
    _tsv(Path(f"{prefix}_references.tsv"),
         "T published_median_fs lifetime_gate published_B branch_gate RRKM_fs median_over_RRKM RRKM_time_gate "
         "RRKM_B B_over_RRKM RRKM_branch_gate JW_capture JW_B B_over_JW JW_branch_gate "
         "compatible_median_low_fs compatible_median_high_fs compatible_B_low compatible_B_high", references)
    _tsv(Path(f"{prefix}_km.tsv"), "T ticks fs at_risk exits censored S_num S_den survival", km)
    _tsv(Path(f"{prefix}_deadlines.tsv"), "deadline_fs T N return hit timeout guard resident", stages)


def ge_score(path: Path, prefix: Path) -> None:
    check_ge()
    print("input SHA-256", hashlib.sha256(path.read_bytes()).hexdigest(), flush=True)
    groups = read_raw(path, ge=True)
    ge_tables(groups, ge_proxy(), prefix)


# RM-27f. Everything below is preparation, observation or scoring, off-ledger.
IE = Path("runs/2026-12-31_rm27f")
IE_PIN = "96bfa0526238b02ab9c8edcc7289f3a4ba7bf51d6d978227dd3a873f8a4bb203"
# Frozen output of the two published-input MESMER runs, separate from the prospective pin.
IE_RATES_PIN = "6e8d0e25e1b857e63f013431df3181e78bd7d6d262990ca1a3bb6ada1e2060fe"
IE_GRAINS = (315, 370, 425)
IE_N = 320
IE_LIMIT = math.floor(8000 / qct.DT)
IE_ZERO = -15.86602142
IE_FIELDS = ("grain index seed draws start_root energy_eV L_hbar ticks status contact occupied longest "
             "spells first running links potential_Q40 drift_Q40 since initial_Q40 delta_eV end_root").split()


def check_ie() -> None:
    if hashlib.sha256(Path(f"{IE}_REGISTRATION.md").read_bytes()).hexdigest() != IE_PIN:
        raise ValueError("RM-27f registration")


def ie_seed(grain: int, index: int) -> int:
    if type(grain) is not int or grain not in IE_GRAINS or type(index) is not int or not 0 <= index < IE_N:
        raise ValueError("RM-27f address")
    return 27520261231 * 10**7 + 1000 * grain + index


def ie_energy(grain: int) -> float:
    """Align the CO + OH opening, not the two different well bottoms."""
    return IE_ZERO + (35 * grain + 17.5) * 0.00012398419843320026 - 104.62 / 96.48533212331002


def _ie_core(g: Random) -> sub.Vecs | None:
    """Uniform radial volume, two direction cosines and the torsion."""
    r, s, h = (g.uniform(lo**3, hi**3)**(1/3) for lo, hi in ((.96, 1.41), (1.01, 1.499), (.71, 1.099)))
    co, d, phi = g.uniform(-1, 1), g.uniform(-1, 1), math.tau*g.random()
    w = h*math.sqrt(1-d*d)
    points = ((0., 0., 0.), (r*co, r*math.sqrt(1-co*co), 0.), (s, 0., 0.),
              (s+h*d, w*math.cos(phi), w*math.sin(phi)))
    x = tuple(sub.vector(*(qct.BOX//2 + round(t*b.Q) for t in row)) for row in points)
    for i, j, floor in ((0, 3, 1611), (1, 2, 1981), (1, 3, 1651)):
        if 10**6 * sum((x[i][k] - x[j][k])**2 for k in range(3)) < (floor*b.Q)**2:
            return None
    return x


def _ie_momenta(g: Random, kinetic: float, kick: sub.Vecs) -> sub.Vecs:
    """Sample the zero-P sphere. Leapfrog energy uses (p+J)^2 - J^2."""
    raw = [[g.gauss(0, math.sqrt(m)) for _ in range(3)] for m in M]
    com = [sum(row[k] for row in raw)/sum(M) for k in range(3)]
    projected = [[u - m*v for u, v in zip(row, com, strict=True)] for row, m in zip(raw, M, strict=True)]
    norm = sum(sum(v*v for v in row)/m for row, m in zip(projected, M, strict=True))
    offset = sum(b.dot(j, j)/m for j, m in zip(kick, M, strict=True))
    scale = math.sqrt((kinetic * 1024*b.U + offset)/norm)
    center = [sub.vector(*(round(v*scale) for v in row)) for row in projected[:3]]
    center.append(sub.vector(*(-sum(row[k] for row in center) for k in range(3))))
    return b.plus(tuple(center), kick, -1)


def ie_angular(frame: c.Frame) -> float:
    """Orbital L of all four sites. The origin drops out at exactly zero P."""
    center = b.plus(frame.p, frame.forces().kick)
    cross = [sum(x[i]*p[j]-x[j]*p[i] for x, p in zip(frame.x, center, strict=True))
             for i, j in ((1, 2), (2, 0), (0, 1))]
    return math.hypot(*cross) * qct.AMU / (16*b.Q**2 * 1024 * md.DT_FS * .6582119569)


def ie_launch(grain: int, index: int) -> tuple[hp.PathFrame, int]:
    """One draw from the core-conditioned shell, with nine free momentum components."""
    return _shell(grain, ie_seed(grain, index), hp.PathFrame)


_Well = TypeVar("_Well", bound=c.Frame)


def _shell(grain: int, address: int, cls: type[_Well]) -> tuple[_Well, int]:
    g = Random(address)
    target = ie_energy(grain)
    draws = 0
    while True:
        draws += 1
        x = _ie_core(g)
        if x is None:
            continue
        f = cls(qct.BOX, SP, x, (b.ZERO,)*4).forces()
        kinetic = target - f.potential/b.U
        if kinetic <= 0:
            continue
        if kinetic > target + 17.2:
            raise ArithmeticError("HOCO envelope")
        if g.random() < (kinetic / (target + 17.2))**3.5:
            frame = cls(qct.BOX, SP, x, _ie_momenta(g, kinetic, f.kick))
            if frame.momentum() != b.ZERO or abs(float(frame.energy()) - target) > .0001:
                raise ArithmeticError("HOCO launch")
            return frame, draws


def _ie_job(job: tuple[int, int]) -> tuple[object, ...]:
    frame, draws = ie_launch(*job)
    start = frame.energy()
    stats, end = fa_segment(frame, IE_LIMIT)
    delta = end.energy() - start
    if (stats[2] or stats[1] not in (0, 1, 2) or not stats[6]
            or not abs(delta) <= Fraction(stats[10]+12, c.F) <= Fraction(1, 10)):
        raise ArithmeticError("RM-27f trajectory")
    return (*job, ie_seed(*job), draws, frame.root(), float(start), ie_angular(frame), *stats, float(delta), end.root())


def ie_run(path: Path, workers: int) -> None:
    check_ie()
    print("registration SHA-256", IE_PIN, flush=True)
    _tables()
    _fa_native()
    tasks = [(grain, i) for i in range(IE_N) for grain in IE_GRAINS]
    seen: set[str] = set()
    with path.open("x", encoding="ascii", newline="") as f, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(IE_FIELDS)
        for k, row in enumerate(pool.imap(_ie_job, tasks), 1):
            if str(row[4]) in seen:
                raise ArithmeticError("duplicate start")
            seen.add(str(row[4]))
            writer.writerow(row)
            if k % 60 == 0:
                f.flush()
                print(k, "completed", flush=True)
    print("raw SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())



IE_REF_FIELDS = "grain E_cm1 R5_s R6_s check_E_cm1 check_R5_s check_R6_s"
IE_SUMMARY = ("n OH_CO H_CO2 unresolved ticks exposure_ps first_ps reentries k_per_ps k_SE "
              "H_per_exit Wilson_lo Wilson_hi H_floor H_ceiling U_per_launch")


def _ie_extract(path: Path, grains: tuple[int, ...] = IE_GRAINS) -> dict[int, tuple[str, str, str]]:
    """Parse two forward micro-rate blocks from MESMER's test output."""
    data: dict[str, dict[int, tuple[str, str]]] = {}
    lines = iter(path.read_text(encoding="utf-8").splitlines())
    for line in lines:
        if not line.strip().startswith("k_f(e) grains for "):
            continue
        channel = line.strip().removeprefix("k_f(e) grains for ").removesuffix(":")
        if channel not in ("R5", "R6") or channel in data or next(lines, "").strip() != "{":
            raise ValueError("unexpected MESMER channel")
        data[channel] = {}
        for pair in lines:
            if pair.strip() == "}":
                break
            e, rate = pair.split()
            g = int(float(e)//35)
            if g in grains:
                if g in data[channel] or not 0 < float(rate) < math.inf:
                    raise ValueError("invalid MESMER grain")
                data[channel][g] = e, rate
        else:
            raise ValueError("unterminated MESMER output")
        if set(data[channel]) != set(grains):
            raise ValueError("missing MESMER grain")
    if set(data) != {"R5", "R6"} or any(data["R5"][g][0] != data["R6"][g][0] for g in grains):
        raise ValueError("inconsistent MESMER channels")
    return {g: (*data["R5"][g], data["R6"][g][1]) for g in grains}


def ie_reference(primary: Path, check: Path, prefix: Path) -> None:
    check_ie()
    a, z = _ie_extract(primary), _ie_extract(check)
    rows: list[tuple[object, ...]] = [(g, *a[g], *z[g]) for g in IE_GRAINS]
    _tsv(Path(f"{prefix}_reference.tsv"), IE_REF_FIELDS, rows)


def _ie_targets(path: Path) -> dict[int, tuple[Fraction, Fraction]]:
    """Convert the two sink rates to total decay per ps and H probability."""
    rates: dict[int, tuple[Fraction, Fraction]] = {}
    with path.open(encoding="ascii", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", strict=True)
        if reader.fieldnames != IE_REF_FIELDS.split():
            raise ValueError("RM-27f reference schema")
        for row, g in zip(reader, IE_GRAINS, strict=True):
            if (None in row or int(row["grain"]) != g
                    or any(Fraction(row[key])//35 != g for key in ("E_cm1", "check_E_cm1"))):
                raise ValueError("RM-27f reference grid")
            a, h, b5, b6 = (Fraction(row[key]) for key in ("R5_s", "R6_s", "check_R5_s", "check_R6_s"))
            if min(a, h, b5, b6) <= 0 or 100*abs(b5-a) > a or 100*abs(b6-h) > h:
                raise ValueError("RM-27f reference consistency")
            rates[g] = (a+h)/10**12, h/(a+h)
    return rates


def _ie_validate(row: Row, grain: int, index: int, *, escape: bool = False, kb: bool = False) -> None:
    if kb and not escape:
        raise ValueError("RM-27h requires law 26")
    limit = JE_LIMIT if escape else IE_LIMIT
    address = kb_seed if kb else (je_seed if escape else ie_seed)
    if (None in row or any(not v for v in row.values()) or int(row["grain"]) != grain
            or int(row["index"]) != index or int(row["seed"]) != address(grain, index) or int(row["draws"]) < 1):
        raise ValueError("RM-27f launch address")
    for key in ("start_root", "end_root"):
        if len(row[key]) != 64 or any(ch not in "0123456789abcdef" for ch in row[key]):
            raise ValueError("RM-27f root")
    (t, status, contact, occupied, longest, spells, first, running, links, potential, drift, since,
     initial) = (int(row[k]) for k in IE_FIELDS[7:20])
    if (contact or not 0 < t <= limit or row["status"] not in ("0", "1", "2") or not 0 <= links <= 63
            or (status == 2 and t != limit) or not -1 <= since <= t
            or (status == 0 and (links not in (18, 33) or since != -1))
            or (status == 1 and (links != 3 or since < 0 or t-since != WAIT))
            or (status != 1 and since >= 0 and (links != 3 or t-since >= WAIT))):
        raise ValueError("RM-27f endpoint")
    if (not 1 <= first <= longest <= occupied <= t+bool(running)
            or not 0 <= running <= longest or bool(running) != (links in (19, 35))
            or not 1 <= spells <= min(occupied, t+2-occupied)
            or (spells == 1 and first != occupied) or longest+spells-1 > occupied
            or (spells == 1 and running and running != first)):
        raise ValueError("RM-27f occupancy")
    if (not 0 <= float(row["L_hbar"]) < math.inf or not abs(potential) < 2**63
            or not abs(float(row["energy_eV"]) - ie_energy(grain)) <= .0001
            or not abs(float(row["energy_eV"]) - initial/c.F) <= 6.01/c.F
            or drift < 0 or not abs(float(row["delta_eV"])) <= (drift+12)/c.F <= .1):
        raise ValueError("RM-27f energy or angular momentum")


def ie_read(path: Path, *, escape: bool = False, kb: bool = False) -> dict[int, list[Row]]:
    seen: set[str] = set()
    groups: dict[int, list[Row]] = {g: [] for g in IE_GRAINS}
    tasks = ((g, i) for i in range(KB_N if kb else IE_N) for g in IE_GRAINS)
    with path.open(encoding="ascii", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", strict=True)
        if reader.fieldnames != IE_FIELDS:
            raise ValueError("RM-27f schema")
        for row, (g, i) in zip(reader, tasks, strict=True):
            _ie_validate(row, g, i, escape=escape, kb=kb)
            if row["start_root"] in seen:
                raise ValueError("RM-27f duplicate start")
            seen.add(row["start_root"])
            groups[g].append(row)
    return groups


def ie_branch(h: int, unresolved: int, n: int, ref: Fraction) -> str:
    """Both branches are complements. Compare the entire completion interval."""
    if not (0 <= h <= h+unresolved <= n and n and 0 <= ref <= 1):
        raise ValueError("RM-27f branch")
    lo, hi = Fraction(h, n), Fraction(h+unresolved, n)
    a, z = ref - Fraction(1, 20), ref + Fraction(1, 20)
    if a <= lo and hi <= z:
        return "PASS"
    return "FAIL" if hi < a or lo > z else "INCONCLUSIVE"


def _ie_summary(rows: list[Row]) -> tuple[tuple[object, ...], Fraction]:
    """Ratio estimate with a trajectory-level delta-method standard error."""
    n = len(rows)
    counts = Counter(int(row["status"]) for row in rows)
    h, u = counts[1], counts[2]
    dt = Fraction(str(qct.DT))/1000
    occupied = [int(row["occupied"]) for row in rows]
    total = sum(occupied)*dt
    rate = (n-u)/total
    residual = [int(row["status"] != "2") - float(rate*dt*t) for row, t in zip(rows, occupied, strict=True)]
    se = math.sqrt(n/(n-1)*math.fsum(x*x for x in residual))/float(total) if n > 1 else None
    ci = interval(h, n-u) if n > u else (None, None)
    return (n, counts[0], h, u, sum(int(row["ticks"]) for row in rows), float(total),
            float(sum(int(row["first"]) for row in rows)*dt), sum(int(row["spells"]) > 1 for row in rows),
            float(rate), se, h/(n-u) if n > u else None, *ci, h/n, (h+u)/n, u/n), rate


def ie_score(path: Path, prefix: Path, reference: Path) -> str:
    check_ie()
    print("registration SHA-256", IE_PIN)
    print("raw SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())
    digest = hashlib.sha256(reference.read_bytes()).hexdigest()
    print("reference SHA-256", digest)
    if digest != IE_RATES_PIN:
        raise ValueError("RM-27f reference digest")
    return _decay_tables(ie_read(path), prefix, _ie_targets(reference))


def _decay_tables(groups: dict[int, list[Row]], prefix: Path, targets: dict[int, tuple[Fraction, Fraction]],
                  *, escape: bool = False, kb: bool = False) -> str:
    if kb and not escape:
        raise ValueError("RM-27h requires law 26")
    horizon = 16 if escape else 8
    depth = (104.62 if escape else 29.59*4.184)/96.48533212331002
    scores: list[tuple[object, ...]] = []
    angular: list[tuple[object, ...]] = []
    decisions: list[str] = []
    for g, rows in groups.items():
        k, prob = targets[g]
        summary, rate = _ie_summary(rows)
        counts = Counter(row["status"] for row in rows)
        branch = ie_branch(counts["1"], counts["2"], len(rows), prob)
        kgate = _ge_band(rate/k)
        decisions.append(kgate)
        if not kb:
            decisions.append(branch)
        excess = ie_energy(g) - IE_ZERO
        scores.append((g, excess, excess+depth, *summary,
                       float(k), float(rate/k), float(prob), math.exp(-horizon*float(k)), kgate, branch))
        for low, high in ((0, 40.), (40, 80.), (80, math.inf)):
            cohort = [r for r in rows if low <= float(r["L_hbar"]) < high]
            if cohort:
                angular.append((g, low, high, *_ie_summary(cohort)[0]))
    branch_label = "branch_diagnostic" if kb else "branch_gate"
    _tsv(Path(f"{prefix}_gate.tsv"), "grain excess_eV above_trans_eV " + IE_SUMMARY +
         f" k_ref_per_ps ratio H_ref P_ref_{horizon}ps k_gate {branch_label}", scores)
    _tsv(Path(f"{prefix}_angular.tsv"), "grain L_lo L_hi " + IE_SUMMARY, angular)
    result = _ge_joint(*decisions)
    print("RM-27h rates" if kb else ("RM-27g micro" if escape else "RM-27f"), result)
    return result



# RM-27g. Only the new field uses the new native entry point.
JE = Path("runs/2027-01-01_rm27g")
JE_PIN = "165ae8973ea720b750bffafe5a23a8e2b4fd4da66e49014514829a486c19b719"
JE_LIMIT = math.floor(16000/qct.DT)


def check_je() -> None:
    check_ge()
    check_ie()
    if hashlib.sha256(Path(f"{JE}_REGISTRATION.md").read_bytes()).hexdigest() != JE_PIN:
        raise ValueError("RM-27g registration")
    if hashlib.sha256(Path(f"{IE}_reference.tsv").read_bytes()).hexdigest() != IE_RATES_PIN:
        raise ValueError("RM-27g reference")


def je_seed(key: int, index: int) -> int:
    if key in IE_GRAINS:
        ie_seed(key, index)
        series = 27620270101
    else:
        ea_seed(key, index)
        series = 27720270101
    return series*10**7 + 1000*key + index


@cache
def _je_native(reference: bool = False) -> Any:
    name = "_escape_ref.so" if reference else "_escape.so"
    fn = ct.CDLL(str(Path(__file__).resolve().with_name(name))).carbon26
    ptr = ct.POINTER(ct.c_int64)
    fn.argtypes = [ptr, ptr, ptr, ct.c_int, ct.c_int, ct.c_int, ptr, ptr]
    fn.restype = ct.c_int
    return fn


def je_segment(frame: he.EscapeFrame, limit: int, mode: int = 0,
               reference: bool = False) -> tuple[tuple[int, ...], he.EscapeFrame]:
    if (type(frame) is not he.EscapeFrame or frame.species != SP or frame.box != qct.BOX
            or frame.momentum() != b.ZERO or frame.tick or type(mode) is not int or not 0 <= mode <= 600000
            or type(limit) is not int or limit not in (JE_LIMIT, LIMIT)):
        raise ValueError("RM-27g start")
    x, p = ((ct.c_int64 * 12)(*(v for row in data for v in row)) for data in (frame.x, frame.p))
    out = (ct.c_int64 * 13)()
    error = _je_native(reference)(x, p, _tables(), mode, limit, WAIT, out, _coeff(True))
    if error:
        raise ArithmeticError(f"RM-27g observer error {error}")
    pos, mom = (tuple((z[k], z[k+1], z[k+2]) for k in (0, 3, 6, 9)) for z in (x, p))
    end = he.EscapeFrame(qct.BOX, SP, pos, mom, out[0])
    if end.momentum() != b.ZERO or out[9] << 19 != end.forces().potential:
        raise ArithmeticError("RM-27g momentum or potential mismatch")
    return tuple(out), end


def je_job(job: tuple[int, int], reference: bool = False, *, kb: bool = False) -> tuple[object, ...]:
    key, i = job
    address = kb_seed(key, i) if kb else je_seed(key, i)
    micro = key in IE_GRAINS
    if micro:
        start, draws = _shell(key, address, he.EscapeFrame)
        prefix: tuple[object, ...] = (key, i, address, draws, start.root(), float(start.energy()), ie_angular(start))
    else:
        pair, impact, energy = launch(key, i, escape=True)
        if type(pair) is not he.EscapeFrame:
            raise TypeError("wrong thermal law")
        start = pair
        prefix = (key, i, address, impact, energy, start.root())
    stats, end = je_segment(start, JE_LIMIT if micro else LIMIT, reference=reference)
    delta = end.energy() - start.energy()
    if ((micro and (stats[2] or stats[1] not in (0, 1, 2) or not stats[6]))
            or not abs(delta) <= Fraction(stats[10]+12, c.F) <= Fraction(1, 10)):
        raise ArithmeticError("RM-27g trajectory")
    return (*prefix, *(stats if micro else stats[:11]), float(delta), end.root())


def je_run(path: Path, workers: int, micro: bool, *, kb: bool = False) -> None:
    if kb:
        if not micro:
            raise ValueError("RM-27h isolated only")
        kb_targets()
    else:
        check_je()
    print("registration SHA-256", KB_PIN if kb else JE_PIN, flush=True)
    _tables()
    _je_native()
    tasks = ([(g, i) for i in range(KB_N if kb else IE_N) for g in IE_GRAINS] if micro else
             [(t, i) for t, n in EA_PLAN.items() for i in range(n)])
    seen: set[str] = set()
    with path.open("x", encoding="ascii", newline="") as stream, mp.get_context("fork").Pool(workers) as pool:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(IE_FIELDS if micro else RAW)
        for k, row in enumerate(pool.imap(kb_job if kb else je_job, tasks, 1 if micro else 8), 1):
            root = str(row[4 if micro else 5])
            if root in seen:
                raise ArithmeticError("duplicate start")
            seen.add(root)
            writer.writerow(row)
            if k % (30 if micro else 1000) == 0:
                stream.flush()
                print(k, "completed", flush=True)
    print("raw SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())


def je_score(micro_path: Path, thermal_path: Path, prefix: Path) -> str:
    """Only the endpoint slope votes from the full EA diagnostic."""
    check_je()
    print("registration SHA-256", JE_PIN)
    print("micro SHA-256", hashlib.sha256(micro_path.read_bytes()).hexdigest())
    print("thermal SHA-256", hashlib.sha256(thermal_path.read_bytes()).hexdigest())
    groups = ie_read(micro_path, escape=True)
    thermal = read_raw(thermal_path, escape=True)
    starts = {row["start_root"] for cohort in groups.values() for row in cohort}
    if any(row["start_root"] in starts for cohort in thermal.values() for row in cohort):
        raise ValueError("RM-27g repeated start across campaigns")
    decay = _decay_tables(groups, prefix, _ie_targets(Path(f"{IE}_reference.tsv")), escape=True)
    score = _ea_results(thermal, Path(f"{prefix}_thermal"), "thermal diagnostic")
    slope = "PASS" if score[8] else "FAIL"
    decision = _ge_joint(decay, slope)
    precision = [sum(r["status"] == "2" for r in group)*10 < len(group) for group in groups.values()]
    _tsv(Path(f"{prefix}_joint.tsv"), "micro slope target315 target370 target425 verdict",
         [(decay, slope, *map(int, precision), decision)])
    print("RM-27g", decision)
    return decision


def je_elapsed(micro_path: Path, prefix: Path) -> None:
    """Post hoc. Use time to confirmation so both cohorts can be censored identically."""
    check_je()
    old = Path(f"{IE}_raw.tsv")
    if hashlib.sha256(old.read_bytes()).hexdigest() != "657b2d5e18bc71c0320f40548a52b0f096782f3c6d4c90e77f53fde9972d9540":
        raise ValueError("RM-27f raw file")
    rows: list[tuple[object, ...]] = []
    for law, groups in ((20, ie_read(old)), (26, ie_read(micro_path, escape=True))):
        for g, cohort in groups.items():
            for low, high in ((0, math.inf), (0, 40.), (40, 80.), (80, math.inf)):
                part = [r for r in cohort if low <= float(r["L_hbar"]) < high]
                if not part:
                    continue
                for target in ((8,) if law == 20 else (8, 16)):
                    deadline = IE_LIMIT if target == 8 else JE_LIMIT
                    ticks = sum(min(int(r["ticks"]), deadline) for r in part)
                    counts = Counter(r["status"] for r in part if int(r["ticks"]) <= deadline)
                    d = counts["0"] + counts["1"]
                    ps = ticks*qct.DT/1000
                    rows.append((law, g, low, high, target, len(part), counts["0"], counts["1"],
                                 len(part)-d, ps, d/ps, d/len(part), *interval(d, len(part))))
    _tsv(Path(f"{prefix}_elapsed.tsv"), "law grain L_lo L_hi deadline_ps n OH_CO H_CO2 unresolved "
         "elapsed_ps k_elapsed resolved Wilson_lo Wilson_hi", rows)


def je_sections(prefix: Path) -> None:
    """Restricted, positive, classical flux. Requires the optional quadrature accelerator."""
    import numpy as np
    from scipy.stats import qmc

    check_je()
    fn = ct.CDLL(str(Path(__file__).resolve().with_name("_escape.so"))).sections26
    ptr = ct.POINTER(ct.c_int64)
    fn.argtypes = [ct.c_int, ptr, ptr, ptr, ptr, ct.c_int]
    fn.restype = ct.c_int
    mu = M[0]*M[2]/(M[0]+M[2])/1024
    velocity = 1000*math.sqrt(2/(qct.AMU*mu))*math.gamma(4.5)/(2*math.sqrt(math.pi)*math.gamma(5))
    sections = [0., 1.65, 1.75, 1.8, 1.85, 1.9, 1.95, 2., 2.04, 2.13, 2.25, 2.5]

    def section(s_fixed: float, draw: np.ndarray, law: int) -> np.ndarray:
        r, h, co, d, phi, s = draw.T
        r = .88 + .57*r
        h = .65 + .67*h
        co, d, phi = 2*co-1, 2*d-1, math.tau*phi
        s = np.full_like(s, s_fixed) if s_fixed else .95+.85*s
        points = np.zeros((len(s), 4, 3))
        points[:, 1, 0], points[:, 1, 1] = r*co, r*np.sqrt(1-co*co)
        points[:, 2, 0], points[:, 3, 0] = s, s+h*d
        transverse = h*np.sqrt(1-d*d)
        points[:, 3, 1] = transverse*np.cos(phi)
        points[:, 3, 2] = transverse*np.sin(phi)
        pos = np.rint(points*b.Q).astype(np.int64)
        values = np.empty(len(s), dtype=np.int64)
        if fn(len(s), pos.ctypes.data_as(ptr), _tables(), _coeff(True), values.ctypes.data_as(ptr), law):
            raise ArithmeticError("section integral")
        weight = (r*s*h)**2
        answer: list[float] = []
        for g in IE_GRAINS:
            k = np.maximum(0, ie_energy(g)-values/c.F)
            answer.append(float(np.mean(weight*k**(4 if s_fixed else 3.5))))
        return np.array(answer)

    rows: list[tuple[object, ...]] = []
    for law in (20, 26):
        ratios: list[np.ndarray] = []
        for seed in range(4):
            sample = qmc.Sobol(6, scramble=True, seed=27001+seed).random_base2(17)
            integrals = np.stack([section(s, sample, law) for s in sections])
            ratios.append(velocity*integrals[1:]/(.85*integrals[0]))
        mean, se = np.mean(ratios, axis=0), np.std(ratios, axis=0, ddof=1)/math.sqrt(len(ratios))
        for s, m, sd in zip(sections[1:], mean, se, strict=True):
            rows.append((law, s, *np.column_stack((m, sd)).ravel()))
    _tsv(Path(f"{prefix}_sections.tsv"), "law s_A k315 se315 k370 se370 k425 se425", rows)


KB = Path("runs/2027-01-01_rm27h")
KB_SHIFT = Fraction("1606.11321") / 35  # see hoco_reference.origins
KB_N = 960
KB_PIN = "d1bb6d362566008876432e19cdde3053b8d9d02ccbcc70dcc7fe6cc2493a0d68"
KB_REF = "d1d9a816a79031dd21412362d359d1b2e3c366f55f90edfaf016073b1f85b66a"


def kb_seed(g: int, i: int) -> int:
    if type(g) is not int or g not in IE_GRAINS or type(i) is not int or not 0 <= i < KB_N:
        raise ValueError("RM-27h address")
    return 27820270101*10**7 + 1000*g + i


def kb_job(job: tuple[int, int]) -> tuple[object, ...]:
    return je_job(job, kb=True)


def _kb_interp(data: dict[int, tuple[str, str, str]], g: int) -> tuple[Fraction, Fraction]:
    """Interpolate each channel between nominal 35 cm^-1 grain midpoints."""
    lo = g+math.floor(KB_SHIFT)
    alpha = KB_SHIFT % 1
    def blend(i: int) -> Fraction:
        return (1-alpha)*Fraction(data[lo][i])+alpha*Fraction(data[lo+1][i])
    return blend(1), blend(2)


def kb_targets() -> dict[int, tuple[Fraction, Fraction]]:
    check_je()
    file = Path(f"{KB}_mesmer.tsv")
    for path, digest in (
        (file, KB_REF), (Path(f"{KB}_REGISTRATION.md"), KB_PIN),
        (Path(f"{KB}_diagnosis_REGISTRATION.md"), "a15e2ce7df26f2cfd9e598dbcc3597e3225a9c47bd566d4b4d45eafd8e472a31"),
        (Path("experiments/hoco_escape.cpp"), "a72c0881fbe6c78ab38b1218060dc6861daa82006e4074b48f08cc452e264398"),
        (Path("src/simtheory/contracts/reactive_md/hoco_escape.py"),
         "05e07ce80fa5bd98e91789c9e8e9a051d1daf3b37fd647930dcb57c4daeb7232"),
    ):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"RM-27h pin mismatch: {path}")
    data: dict[int, tuple[str, str, str]] = {}
    with file.open(encoding="ascii") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["model"] != "bare":
                continue
            for key in ("R5_s", "R6_s"):
                k = Fraction(row[key])
                if k <= 0 or 100*abs(k-Fraction(row["check_"+key])) > k:
                    raise ValueError("RM-27h reference")
            data[int(row["grain"])] = row["E_cm1"], row["R5_s"], row["R6_s"]
    rates: dict[int, tuple[Fraction, Fraction]] = {}
    for g in IE_GRAINS:
        a, h = _kb_interp(data, g)
        rates[g] = (a+h)/10**12, h/(a+h)
    return rates


def kb_compare(folder: Path, prefix: Path) -> None:
    """Keep the two-bath printouts and compare to the actual archived samples."""
    check_je()
    if hashlib.sha256(Path(f"{JE}_raw.tsv").read_bytes()).hexdigest() != (
            "f7612532292d9570d8369637d55fa6244fa1173191fe0721e786e5f20ed142cb"):
        raise ValueError("law 26 raw")
    groups = ie_read(Path(f"{JE}_raw.tsv"), escape=True)
    older = ie_read(Path(f"{IE}_raw.tsv"))
    target = _ie_targets(Path(f"{IE}_reference.tsv"))
    raw: list[tuple[object, ...]] = []
    totals: list[tuple[object, ...]] = []
    for tag in ("on", "off", "external", "rotors", "continuum", "bare"):
        grains = tuple(g+i for g in IE_GRAINS for i in (45, 46)) if tag == "bare" else IE_GRAINS
        a, z = (_ie_extract(folder / f"{tag}_{bath}.test", grains) for bath in "ab")
        for g in grains:
            if any(abs(Fraction(a[g][i])-Fraction(z[g][i]))*100 > Fraction(a[g][i]) for i in (1, 2)):
                raise ValueError("KB bath dependence")
            raw.append((tag, g, *a[g], *z[g]))
        for g in IE_GRAINS:
            on, p = target[g]
            x, y = (_kb_interp(a, g) if tag == "bare" else (Fraction(a[g][1]), Fraction(a[g][2])))
            u, v = (_kb_interp(z, g) if tag == "bare" else (Fraction(z[g][1]), Fraction(z[g][2])))
            if tag in ("on", "off") and (x != (1-p)*on*10**12 or u != x):
                raise ValueError("R5 mismatch")
            if tag == "on" and (y != p*on*10**12 or v != y):
                raise ValueError("R6 mismatch")
            k = (x+y)/10**12
            law = _ie_summary(groups[g])[1]
            old = _ie_summary(older[g])[1]
            totals.append((g, tag, float(x/10**12), float(y/10**12), float(k), float(y/(x+y)),
                           float(on), float(k/on), float(old), float(old/k), float(law), float(law/k),
                           math.log(float(on/k))/math.log(float(on/law))))
    _tsv(Path(f"{prefix}_mesmer.tsv"), "model "+IE_REF_FIELDS, raw)
    _tsv(Path(f"{prefix}_comparison.tsv"), "grain model R5 R6 total B_H ME total_over_ME k20 k20_over_total "
         "k26 k26_over_total log_fraction", totals)


def kb_score(path: Path, prefix: Path) -> str:
    targets = kb_targets()
    groups = ie_read(path, escape=True, kb=True)
    print("registration SHA-256", KB_PIN)
    print("raw SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())
    with Path(f"{KB}_mesmer.tsv").open(encoding="ascii") as f:
        rates = {(r["model"], int(r["grain"])): (Fraction(r["R5_s"])+Fraction(r["R6_s"]))/10**12
                 for r in csv.DictReader(f, delimiter="\t")}
    rows: list[tuple[object, ...]] = []
    for g, cohort in groups.items():
        summary, k = _ie_summary(cohort)
        err = float(str(summary[9]))
        value = float(targets[g][0])
        rows.append((g, float(k), err, float(k)/value, (float(k)-1.96*err)/value, (float(k)+1.96*err)/value,
                     *(float(k/rates[tag, g]) for tag in ("continuum", "off", "on")),
                     max(abs(float(r["energy_eV"])-ie_energy(g)) for r in cohort),
                     max(int(r["drift_Q40"])+12 for r in cohort)/c.F,
                     max(abs(float(r["delta_eV"])) for r in cohort)))
    _tsv(Path(f"{prefix}_sensitivity.tsv"), "grain k SE ratio approx_lo approx_hi fixed_0K_ratio "
         "off_ratio on_ratio max_launch_eV max_bound_eV max_abs_delta_eV", rows)
    return _decay_tables(groups, prefix, targets, escape=True, kb=True)


def kb_replay(path: Path) -> None:
    """Replay sampled rows without the native fast-path shortcuts."""
    kb_targets()
    groups = ie_read(path, escape=True, kb=True)
    for g, cohort in groups.items():
        chosen: dict[str, int] = {}
        for i, row in enumerate(cohort):
            chosen.setdefault(row["status"], i)
        for i in sorted({0, KB_N-1, *chosen.values()}):
            data = je_job((g, i), reference=True, kb=True)
            if dict(zip(IE_FIELDS, map(str, data), strict=True)) != cohort[i]:
                raise ArithmeticError(f"reference mismatch at {g},{i}")
            print("reference matched", g, i, cohort[i]["status"], flush=True)
        start, _ = _shell(g, kb_seed(g, 0), he.EscapeFrame)
        current = start
        for tick in range(1, 17):
            current = current.step()
            if current != je_segment(start, JE_LIMIT, tick)[1]:
                raise ArithmeticError(f"Python mismatch at {g},{tick}")
        print("Python parity through", tick, "ticks", g)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("statics", "run", "score", "db-run", "diagnose", "db-score", "modes",
                                           "db-modes", "ea-run", "ea-score", "fa-extend", "ge-run", "ge-score",
                                           "ie-run", "ie-score", "ie-reference", "je-micro", "je-thermal",
                                           "je-score", "je-sections", "je-elapsed", "kb-compare", "kb-run",
                                           "kb-score", "kb-replay"))
    parser.add_argument("--raw", type=Path, default=Path("rm27.tsv"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--prefix", type=Path, default=PREFIX)
    parser.add_argument("--reference", type=Path, default=Path(f"{IE}_reference.tsv"))
    parser.add_argument("--thermal", type=Path)
    parser.add_argument("--mesmer", nargs=2, type=Path, metavar=("PRIMARY", "CHECK"))
    args = parser.parse_args()
    if args.action == "kb-score":
        kb_score(args.raw, args.prefix if args.prefix != PREFIX else KB)
    elif args.action == "kb-replay":
        kb_replay(args.raw)
    elif args.action == "kb-run":
        je_run(args.raw, args.workers, True, kb=True)
    elif args.action == "kb-compare":
        kb_compare(args.raw, args.prefix if args.prefix != PREFIX else KB)
    elif args.action == "je-elapsed":
        je_elapsed(args.raw, args.prefix if args.prefix != PREFIX else JE)
    elif args.action == "je-sections":
        je_sections(args.prefix if args.prefix != PREFIX else JE)
    elif args.action == "je-score":
        if not args.thermal:
            parser.error("provide --thermal for RM-27g")
        je_score(args.raw, args.thermal, args.prefix if args.prefix != PREFIX else JE)
    elif args.action in ("je-micro", "je-thermal"):
        je_run(args.raw, args.workers, args.action == "je-micro")
    elif args.action == "ie-reference":
        if not args.mesmer:
            parser.error("provide --mesmer PRIMARY CHECK")
        ie_reference(args.mesmer[0], args.mesmer[1], args.prefix if args.prefix != PREFIX else IE)
    elif args.action == "ie-score":
        ie_score(args.raw, args.prefix if args.prefix != PREFIX else IE, args.reference)
    elif args.action == "ie-run":
        ie_run(args.raw, args.workers)
    elif args.action == "ge-score":
        ge_score(args.raw, args.prefix if args.prefix != PREFIX else GE)
    elif args.action == "ge-run":
        ge_run(args.raw, args.workers)
    elif args.action == "fa-extend":
        fa_extend(args.raw, args.prefix if args.prefix != PREFIX else FA, args.workers)
    elif args.action == "ea-run":
        ea_run(args.raw, args.workers)
    elif args.action == "ea-score":
        ea_score(args.raw, args.prefix if args.prefix != PREFIX else EA)
    elif args.action == "db-run":
        db_run(args.raw, args.workers)
    elif args.action in ("modes", "db-modes"):
        mode_sensitivity(args.raw, args.prefix, args.action == "db-modes", args.workers)
    elif args.action in ("diagnose", "db-score"):
        summarize(args.raw, args.prefix, args.action == "db-score", args.workers)
    elif args.action == "statics":
        statics(args.prefix)
    elif args.action == "run":
        campaign(args.raw, args.workers)
    else:
        score(args.raw, args.prefix)
