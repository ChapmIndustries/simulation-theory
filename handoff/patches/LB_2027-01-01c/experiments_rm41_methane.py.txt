"""RM-41. Off-ledger sampling, scoring and diagnostics for unmodified law 27.

See runs/2027-01-01_rm41_REGISTRATION.md. Only production uses _rm36.so.
All stochastic choices are made at genesis. The subsequent state is integer.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
import resource
import statistics
import time
from bisect import bisect
from collections import Counter, defaultdict
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, mixed, valence

REG = "4f94279b66dc563b22f83e92c139c70545d168b5333fd45a25a1b6111887aa52"
BASE = Path(__file__).resolve().parents[1]
PREFIX = "2027-01-01_rm41"
H, O, C = b.H, b.O, carbon.C
Q, F, MASS = b.Q, carbon.F, carbon.MASS
BOX, MID, RADIUS, STEP = 27 * Q, 27 * Q // 2, 5.8, 1024
CH4 = (C, H, H, H, H)
STAR = tuple((0, i) for i in range(1, 5))
TEMPS = (1000, 1500, 2000)
NAMES = ("OH", "H", "O")
REAGENTS = ((O, H), (H,), (O,))
DISK = (4.5, 3.6, 3.6)
SIZE = ((128, 320, 128), (256, 768, 256), (128, 320, 128))
BAULCH = ((2.27e-18, 2.18, 1350), (1.02e-18, 2.5, 4825), (7.3e-19, 2.5, 3310))
V = tuple[int, int, int]
Group = tuple[int, ...]


def reference(j: int, t: int) -> float:
    a, n, c = BAULCH[j]
    return a * t**n * math.exp(-c / t)


def reduced(j: int) -> float:
    a, d = (sum(MASS[e] for e in group) for group in (CH4, REAGENTS[j]))
    return a * d / (1024 * (a + d))


def scale(j: int, t: int) -> float:
    return math.pi * DISK[j] ** 2 * 1e-9 * math.sqrt(8 * qct.KB * t / (math.pi * reduced(j) * qct.AMU))


def address(j: int, l: int, i: int) -> int:
    if j not in range(3) or l not in range(3) or i not in range(100000):
        raise ValueError("RM-41 address")
    return 41010127000000 + j * 1000000 + l * 100000 + i


@cache
def envelope(t: int) -> tuple[list[float], list[float]]:
    """Volume-weighted bins 0.0005 Å wide under the saturated, isolated arm.

    R and A decrease over the inner domain. Use R(right) - g_max A(left)
    with an extra micron-eV margin for fixed-point rounding. H-H > 1.40 Å
    turns off TRANSFER internally. The H-only star subtraction cannot
    increase the HH attraction relative to the full star. Check the joint
    inequality again using the actual contract before accepting.
    """
    bounds: list[float] = []
    cdf: list[float] = []
    bonus = 1 + valence.BETA[C] / F
    att = carbon.radial(carbon.CH, 0)[1]
    total = 0.0
    for k in range(1, 2801):
        rep, nxt, _, _ = carbon.radial(carbon.CH, b.nearest(k * Q, 2000))
        low = (rep - bonus * att) / F - 1e-6
        total += (k**3 - (k - 1) ** 3) * math.exp(-(low + 4.55) / (qct.KB * t))
        cdf.append(total)
        bounds.append(low)
        att = nxt
    return cdf, bounds


def methane(g: random.Random, t: int) -> sub.Vecs:
    cdf, bounds = envelope(t)
    while True:
        arms: list[V] = []
        floor = 0.0
        for _ in range(4):
            k = bisect(cdf, g.random() * cdf[-1])
            r = Q / 2000 * (k**3 + (3 * k * (k + 1) + 1) * g.random()) ** (1 / 3)
            z, phi = g.uniform(-1, 1), g.random() * math.tau
            rho = r * math.sqrt(1 - z * z)
            x, y, w = round(rho * math.cos(phi)), round(rho * math.sin(phi)), round(r * z)
            if 25 * (x * x + y * y + w * w) >= 49 * Q**2 or any(
                25 * ((x - a) ** 2 + (y - d) ** 2 + (w - c) ** 2) <= 49 * Q**2 for a, d, c in arms
            ):
                break
            arms.append((x, y, w))
            floor += bounds[k]
        else:
            xyz = (b.ZERO, *arms)
            # Wrap the isolated molecule before the same local neighbour search.
            placed = tuple(sub.vector(*(MID + v for v in p)) for p in xyz)
            ev = valence.evaluate(CH4, mixed.neighbours(BOX, placed))
            if ev.bonds == STAR and qct._accept(g, ev.potential / b.U - floor, qct.KB * t):
                return xyz


def fragment(g: random.Random, t: int, sp: Group, offset: sub.Vecs, center: V, speed: float) -> tuple[list[V], list[V]]:
    ms = [MASS[e] for e in sp]
    total = sum(ms)
    xyz: list[list[int]] = [[] for _ in sp]
    mom: list[list[int]] = [[] for _ in sp]
    for k in range(3):
        origin = b.nearest(sum(w * v[k] for w, v in zip(ms, offset, strict=True)), total)
        vs = [g.gauss(0, math.sqrt(1024 * qct.KB * t / (qct.AMU * w))) for w in ms]
        shift = (speed if k == 0 else 0.0) - sum(w * v for w, v in zip(ms, vs, strict=True)) / total
        for i, w in enumerate(ms):
            xyz[i].append(center[k] + offset[i][k] - origin)
            mom[i].append(round(16 * w * Q * md.DT_FS * (vs[i] + shift)))
    return [sub.vector(*u) for u in xyz], [sub.vector(*u) for u in mom]


def launch(j: int, l: int, i: int) -> tuple[valence.Frame, float, float, float]:
    seed = address(j, l, i)
    g, t, mu = random.Random(seed), TEMPS[l], reduced(j)
    impact = DISK[j] * math.sqrt(g.random())
    az = math.tau * g.random()
    inc = -qct.KB * t * (math.log1p(-g.random()) + math.log1p(-g.random()))
    v = math.sqrt(2 * inc / (mu * qct.AMU))
    center = (
        MID - round(Q * math.sqrt(RADIUS**2 - impact**2)),
        MID + round(Q * impact * math.cos(az)),
        MID + round(Q * impact * math.sin(az)),
    )
    sp = REAGENTS[j]
    offset = (b.ZERO, qct._arm(g, qct.KB * t, 9, 1, False)[0]) if j == 0 else (b.ZERO,)
    x, p = fragment(g, t, CH4, methane(g, t), (MID, MID, MID), -v * mu * 1024 / sum(MASS[e] for e in CH4))
    y, r = fragment(g, t, sp, offset, center, v * mu * 1024 / sum(MASS[e] for e in sp))
    pos, full = tuple(x + y), p + r
    full[-1] = sub.vector(*(-sum(u[k] for u in full[:-1]) for k in range(3)))
    f = valence.Frame(BOX, CH4 + sp, pos, tuple(full), seed=seed)
    ev = f.forces()
    if any(a < 5 <= d for a, d in mixed.neighbours(BOX, pos)) or ev.bonds != STAR + (((5, 6),) if j == 0 else ()):
        raise ArithmeticError("nonisolated or incorrect reactants")
    return replace(f, p=b.plus(f.p, ev.kick, -1)), impact, inc, v


def topology(sp: Group, bonds: tuple[b.Edge, ...]) -> tuple[str, Group] | None:
    """Only the two exact disjoint stars count. All H identities are equivalent."""
    methyl = (0, *(d for a, d in bonds if a == 0 and sp[d] == H))
    if len(methyl) not in (4, 5):
        return None
    other = [i for i in range(len(sp)) if i not in methyl]
    center = sp.index(O) if O in sp else other[0]
    want = {(0, h) for h in methyl[1:]} | {(min(center, h), max(center, h)) for h in other if h != center}
    if want != set(bonds):
        return None
    return ("hit" if len(methyl) == 4 else "back"), methyl


def separation(f: mixed.Frame, group: Group) -> tuple[int, int]:
    """Squared COM distance as numerator and denominator, in units of Q^2."""
    a = sum(MASS[f.species[i]] for i in group)
    tot = sum(MASS[s] for s in f.species)
    den = (a * (tot - a)) ** 2
    num = sum(
        sum(MASS[s] * (tot * int(i in group) - a) * p[k] for i, (s, p) in enumerate(zip(f.species, f.x, strict=True)))
        ** 2
        for k in range(3)
    )
    return num, den


@dataclass(frozen=True)
class Row:
    j: int
    l: int
    i: int
    impact: float
    inc: float
    fate: str
    ticks: int
    peak: int
    root: str

    def line(self) -> str:
        return (
            f"{self.j}\t{self.l}\t{self.i}\t{address(self.j, self.l, self.i)}\t{self.impact:.12g}\t"
            f"{self.inc:.12g}\t{self.fate}\t{self.ticks}\t{self.peak}\t{self.root}\n"
        )


def trajectory(j: int, l: int, i: int) -> Row:
    from simtheory import mixed_native as mb

    initial, impact, inc, speed = launch(j, l, i)
    f: mixed.Frame = initial
    prev = origin = mb.energy(f, f.forces())
    defect = peak = 0
    last: tuple[str, Group, int] | None = None
    fate = "timeout"
    deadline = 2 * RADIUS / speed + 500
    while f.tick * qct.DT < deadline:
        f, ev, wire, _ = mb.advance(f, STEP)
        prev, defect, high = mb.audit(wire, prev, 0, defect, origin)
        peak = max(peak, high)
        if any(max(z) - min(z) >= 12 * Q for z in zip(*f.x, strict=True)):
            fate = "span"
            break
        topo = topology(f.species, ev.bonds)
        if topo is None or any((a in topo[1]) != (d in topo[1]) for a, d in mixed.neighbours(BOX, f.x)):
            last = None
            continue
        name, group = topo
        dist, den = separation(f, group)
        if last and last[:2] == topo and dist > last[2] and 4 * dist >= 81 * Q**2 * den:
            fate = name
            break
        last = name, group, dist
    return Row(j, l, i, impact, inc, fate, f.tick, peak, f.root())


def check() -> None:
    path = BASE / "runs" / (PREFIX + "_REGISTRATION.md")
    if hashlib.sha256(path.read_bytes()).hexdigest() != REG:
        raise ArithmeticError("registration")
    if valence.Frame.identity != (b"st-chem-v26", 0x434D001A, 27):
        raise ArithmeticError("wrong law")


def parity() -> None:
    """Match Python steps at launch and at a later checkpoint, outside the kinetic seeds."""
    from simtheory import mixed_native as mb

    check()
    for j in range(3):
        f, _, _, speed = launch(j, 1, 90001)
        n = max(0, round(3.5 / (speed * qct.DT)))
        for k in (0, n):
            a: mixed.Frame = f
            while a.tick < k:
                a = mb.advance(a, min(STEP, k - a.tick))[0]
            child, ev, wire, _ = mb.advance(a, 64)
            py = a
            for i in range(65):
                if i:
                    py = py.step()
                if int.from_bytes(wire[32 * i : 32 * i + 16], "little", signed=True) != py.energy() * carbon.DEN:
                    raise ArithmeticError("Python energy")
            if child != py or ev != py.forces():
                raise ArithmeticError("Python endpoint")
            print(NAMES[j], k, child.root(), "matched")


def task(key: tuple[int, int, int]) -> tuple[Row, float]:
    start = time.process_time()
    row = trajectory(*key)
    return row, time.process_time() - start


def cpu() -> float:
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + u.ru_utime + u.ru_stime


def keys(wave: int) -> list[tuple[int, int, int]]:
    # Interleave temperatures and chemistries for load balancing.
    return [(j, l, wave * SIZE[j][l] + k) for k in range(768) for j in range(3) for l in range(3) if k < SIZE[j][l]]


def run(dest: Path, workers: int) -> None:
    check()
    dest.mkdir()
    start = cpu()
    worst = 0.0
    print("registration", REG, "workers", workers, flush=True)
    for t in TEMPS:
        envelope(t)
    from simtheory import mixed_native as mb

    mb.library()
    for wave in range(12):
        before = cpu()
        if before - start + 1.25 * worst >= 12800:
            break
        work = keys(wave)
        rows: list[Row] = []
        cost: dict[tuple[int, int], float] = defaultdict(float)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for row, used in pool.map(task, work):
                rows.append(row)
                cost[row.j, row.l] += used
                if len(rows) % 256 == 0:
                    print("wave", wave, "done", len(rows), "worker_s", round(sum(cost.values()), 2), flush=True)
                if before - start + sum(cost.values()) > 13000:
                    pool.shutdown(wait=True, cancel_futures=True)
                    print("reserve reached, discard incomplete wave", wave, flush=True)
                    return
        if len(work) != len(rows):
            raise ArithmeticError("incomplete")
        raw = "".join(r.line() for r in rows)
        (dest / f"wave{wave:02}.tsv").write_text(raw)
        (dest / f"cpu{wave:02}.txt").write_text(
            "".join(f"{j} {l} {cost[j, l]:.9f}\n" for j in range(3) for l in range(3))
        )
        now = cpu()
        worst = max(worst, now - before)
        print(
            "complete",
            wave,
            "cpu_s",
            now - before,
            "total_s",
            now - start,
            "sha256",
            hashlib.sha256(raw.encode()).hexdigest(),
            flush=True,
        )
    print("production_cpu_s", cpu() - start, flush=True)


# Exploratory constrained paths. Optimizers select geometries off ledger.
# Every reported energy, including each component calculation, is law 27.
KCAL = 23.060548
BARRIERS = (6.30, 14.82, 4925 * 1.239841984332e-4 * KCAL)
DOIS = ("10.1039/D0CP02560G", "10.1007/s00894-026-06930-1", "10.1073/pnas.1202307109")


def points(j: int, r: float, s: float, u: float) -> sub.Vecs:
    """C, transferred H on +x, three spectator H, abstractor, then OH's H."""
    xyz = [(0.0, 0.0, 0.0), (r, 0.0, 0.0)]
    for k in range(3):
        phi = k * math.tau / 3
        xyz.append((-u / 3, u * math.sqrt(8) / 3 * math.cos(phi), u * math.sqrt(8) / 3 * math.sin(phi)))
    xyz.append((r + s, 0.0, 0.0))
    if j == 0:
        # Law water angle, OH pointing away from the substrate.
        from simtheory.contracts.reactive_md.coordination import COS8

        a = math.acos(COS8 / 1e9)
        xyz.append((r + s - 0.96966 * math.cos(a), 0.96966 * math.sin(a), 0.0))
    return tuple(sub.vector(*(MID + round(Q * z) for z in p)) for p in xyz)


def energy(sp: Group, pts: sub.Vecs) -> int:
    return valence.evaluate(sp, mixed.neighbours(BOX, pts)).potential


def parts(j: int, r: float, s: float, u: float) -> tuple[int, int, int]:
    """Methane distortion, isolated association on H/O, residual interaction.

    The isolated H in H+X has zero reference energy. The residual is
    V(full) - V(stretched CH4) - V(H+X), sharing only that one atom.
    """
    xyz = points(j, r, s, u)
    sp = CH4 + REAGENTS[j]
    e0 = energy(CH4, points(j, u, 3.0, u)[:5])
    ex = energy(REAGENTS[j], xyz[5:])
    em = energy(CH4, xyz[:5])
    ea = energy((H,) + REAGENTS[j], (xyz[1], *xyz[5:]))
    return em - e0, ea - ex, energy(sp, xyz) - em - ea


def tab(dest: Path, name: str, header: str, rows: list[str]) -> None:
    path = dest / f"{PREFIX}_{name}.tsv"
    path.write_text(header.replace(" ", "\t") + "\n" + "\n".join(rows) + "\n")
    print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())


def paths(dest: Path) -> None:
    """Slow, native-free constrained search. Explicit paths, no global TS claim."""
    from scipy.optimize import minimize_scalar

    def minimum(fun, lo: float, hi: float) -> float:
        fit = minimize_scalar(fun, bounds=(lo, hi), method="bounded", options={"xatol": 2e-6})
        if not fit.success:
            raise ArithmeticError(fit.message)
        return float(fit.x)

    u = minimum(lambda z: energy(CH4, points(1, z, 3.0, z)[:5]) / b.U, 1.04, 1.09)
    u3 = minimum(lambda z: energy(CH4[:4], points(1, z, 3.0, z)[0:1] + points(1, z, 3.0, z)[2:5]) / b.U, 1.04, 1.09)
    summary: list[str] = []
    profiles: list[str] = []
    for j, name in enumerate(NAMES):
        sp = CH4 + REAGENTS[j]
        init = energy(sp, points(j, u, 3.0, u))

        def value(r: float, s: float, w: float = u, index: int = j, species: Group = sp, zero: int = init) -> float:
            return (energy(species, points(index, r, s, w)) - zero) / b.U

        def ingress(s: float, f=value) -> tuple[float, float, float]:
            r = minimum(lambda trial: f(trial, s), 1.00, 1.23)
            return r, s, u

        # Follow the inner CH well while X approaches. Resolve the largest
        # entrance maximum with nested scalar searches. Continue smoothly
        # to detached methyl, relaxing its three equal arms on the last leg.
        end = 1.05 if j == 1 else 1.24
        grid = [ingress(2.1 - (2.1 - end) * i / 180) for i in range(181)]
        initial_values = [value(*v) for v in grid]
        peak = initial_values.index(max(initial_values))
        if 0 < peak < len(grid) - 1:

            def negative(z: float, f=value, fn=ingress) -> float:
                return -f(*fn(z))

            s = minimum(negative, grid[peak + 1][1], grid[peak - 1][1])
            grid.insert(peak + int(s < grid[peak][1]), ingress(s))
        final = 0.74144 if j == 1 else 0.96966
        anchors = [(1.35, 0.86 if j == 1 else 1.08, u), (1.58, final, u), (2.05, final, u3), (3.2, final, u3)]
        entry = len(grid)
        for target in anchors:
            r, s, w = grid[-1]
            for i in range(1, 81):
                grid.append((r + (target[0] - r) * i / 80, s + (target[1] - s) * i / 80, w + (target[2] - w) * i / 80))
        heights = [value(*v) for v in grid]
        p = heights.index(max(heights))
        rr, ss, ww = grid[p]
        terms = parts(j, rr, ss, ww)
        if not math.isclose(sum(terms) / b.U, heights[p], abs_tol=2e-8):
            raise ArithmeticError("component sum")
        component = "\t".join(f"{a / b.U:.9f}" for a in terms)
        print(name, "path eV", heights[p], "r,s", rr, ss, "parts", component, "end eV", heights[-1])
        summary.append(
            f"{name}\t{u:.8f}\t{u3:.8f}\t{rr:.8f}\t{ss:.8f}\t{heights[p]:.9f}\t"
            f"{heights[p] * KCAL:.6f}\t{BARRIERS[j]:.6f}\t{heights[p] * KCAL - BARRIERS[j]:.6f}\t"
            f"{component}\t{min(heights[:entry]):.9f}\t{heights[-1]:.9f}\t{DOIS[j]}"
        )
        for i, ((r, s, w), v) in enumerate(zip(grid, heights, strict=True)):
            leg = "entry" if i < entry else "exit"
            profiles.append(f"{name}\t{i}\t{leg}\t{r:.9f}\t{s:.9f}\t{w:.9f}\t{v:.9f}")
    tab(
        dest,
        "barriers",
        "X CH4_A CH3_A peak_CH_A peak_HX_A peak_eV peak_kcal_mol published_kcal_mol "
        "excess_kcal_mol stretch_eV association_eV residual_eV min_entry_eV reaction_eV DOI",
        summary,
    )
    tab(dest, "paths", "X point leg CH_A HX_A spectator_CH_A delta_eV", profiles)


def activation(rates: Sequence[float]) -> float | None:
    if len(rates) != 3 or any(x <= 0 or not math.isfinite(x) for x in rates):
        return None
    slope = statistics.linear_regression([1 / t for t in TEMPS], [math.log(x) for x in rates]).slope
    return -0.00831446261815324 * slope


def decide(ratio: float, ea: float | None, target: float) -> tuple[bool, bool]:
    return 1 / 3 <= ratio <= 3, ea is not None and abs(ea / target - 1) <= 0.5


def interval(n: int, h: int) -> tuple[float, float, float | None]:
    """Two-sided 95% Wilson and, only at zero hits, exact one-sided upper."""
    if not 0 <= h <= n or n == 0:
        raise ValueError("binomial counts")
    z = 1.959963984540054
    p = h / n
    mid = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    width = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n * n)) / (1 + z**2 / n)
    return (
        0.0 if h == 0 else mid - width,
        1.0 if h == n else mid + width,
        None if h else -math.expm1(math.log(0.05) / n),
    )


def read(raw: Path) -> tuple[list[Row], dict[tuple[int, int], float]]:
    files = sorted(raw.glob("wave*.tsv"))
    if not 1 <= len(files) <= 12:
        raise ValueError("wave count")
    digest = hashlib.sha256()
    rows: list[Row] = []
    cost: dict[tuple[int, int], float] = defaultdict(float)
    for w, path in enumerate(files):
        if path.name != f"wave{w:02}.tsv":
            raise ValueError("noncontiguous waves")
        data = path.read_bytes()
        digest.update(data)
        for key, line in zip(keys(w), data.decode().splitlines(), strict=True):
            j, l, i = key
            jj, ll, ii, seed, impact, inc, fate, ticks, peak, root = line.split("\t")
            if (int(jj), int(ll), int(ii)) != key or address(*key) != int(seed):
                raise ValueError("row identity")
            if fate not in ("back", "hit", "span", "timeout") or not 0 <= float(impact) <= DISK[j]:
                raise ValueError("outcome")
            rows.append(Row(j, l, i, float(impact), float(inc), fate, int(ticks), int(peak), root))
        for line in (raw / f"cpu{w:02}.txt").read_text().splitlines():
            jj, ll, value = line.split()
            cost[int(jj), int(ll)] += float(value)
    print(
        "waves",
        len(files),
        "launches",
        len(rows),
        "ticks",
        sum(r.ticks for r in rows),
        "kinetics_worker_s",
        sum(cost.values()),
        "raw_sha256",
        digest.hexdigest(),
    )
    return rows, cost


def fmt(v: float | None) -> str:
    return "NA" if v is None else f"{v:.10g}"


def result(flag: bool) -> str:
    return "PASS" if flag else "FAIL"


def analyze(raw: Path, dest: Path) -> None:
    check()
    rows, cost = read(raw)
    rates: list[str] = []
    scores: list[str] = []
    waves: list[str] = []
    for j, name in enumerate(NAMES):
        ks: list[float] = []
        refs = [reference(j, t) for t in TEMPS]
        for l, t in enumerate(TEMPS):
            subset = [r for r in rows if (r.j, r.l) == (j, l)]
            n = len(subset)
            size = SIZE[j][l]
            for offset in range(0, n, size):
                block = subset[offset : offset + size]
                count = Counter(r.fate for r in block)
                values_in_block = (
                    offset // size,
                    name,
                    t,
                    offset,
                    size,
                    count["hit"],
                    count["back"],
                    count["span"],
                    count["timeout"],
                    sum(r.ticks for r in block),
                    max(r.peak for r in block),
                )
                waves.append("\t".join(map(str, values_in_block)))
            c = Counter(r.fate for r in subset)
            a, h = scale(j, t), c["hit"]
            lo, hi, up = interval(n, h)
            tail = [r for r in subset if r.impact >= DISK[j] - 0.5]
            ks.append(a * h / n)
            values = (
                a,
                refs[l],
                ks[l],
                ks[l] / refs[l],
                a * lo,
                a * hi,
                a * up if up is not None else None,
                a * (h + c["span"] + c["timeout"]) / n,
                max(r.peak for r in subset) / carbon.DEN,
                cost[j, l],
            )
            counts = (
                name,
                t,
                n,
                h,
                c["back"],
                c["span"],
                c["timeout"],
                len(tail),
                sum(r.fate == "hit" for r in tail),
                sum(r.ticks for r in subset),
                sum(100 * r.peak > carbon.DEN for r in subset),
            )
            rates.append("\t".join([*map(str, counts), *map(fmt, values)]))
            print(rates[-1])
        ea, target = activation(ks), activation(refs)
        if target is None:
            raise ArithmeticError("reference slope")
        ratio = ks[1] / refs[1]
        rate, slope = decide(ratio, ea, target)
        scores.append(
            "\t".join(
                (
                    name,
                    fmt(ratio),
                    result(rate),
                    fmt(ea),
                    fmt(target),
                    fmt(None if ea is None else abs(ea / target - 1)),
                    result(slope),
                    result(rate and slope),
                    fmt(sum(cost[j, l] for l in range(3))),
                )
            )
        )
        print(scores[-1])
    tab(
        dest,
        "rates",
        "X T_K n hits returns span timeout tail_n tail_hits ticks drift_gt_0.01 "
        "scale k_ref k ratio wilson_lo wilson_hi zero_upper95 k_if_all_unresolved peak_eV worker_cpu_s",
        rates,
    )
    tab(
        dest,
        "scores",
        "X ratio1500 rate_gate Ea_kJ_mol ref_Ea_kJ_mol relative_error slope_gate joint worker_cpu_s",
        scores,
    )
    tab(dest, "waves", "wave X T_K first_i n hits returns span timeout ticks max_abs_energy_numerator", waves)


def snapshots(raw: Path, dest: Path) -> None:
    """Explore censored events without prolonging or reclassifying any run."""
    from simtheory import mixed_native as mb

    check()
    rows, _ = read(raw)
    table: list[str] = []
    for j, name in enumerate(NAMES):
        mid = [x for x in rows if x.j == j and x.l == 1]
        selected = [x for x in mid if x.fate in ("span", "timeout")][:8]
        selected += [x for x in mid if x.fate == "hit"][:2]
        for row in selected:
            f: mixed.Frame = launch(j, row.l, row.i)[0]
            while f.tick < row.ticks:
                f = mb.advance(f, STEP)[0]
            if f.root() != row.root:
                raise ArithmeticError("replay")
            ev = f.forces()

            # At the guard use the same minimum images as the contract.
            def distance(a: int, d: int, xs=f.x) -> float:
                return math.sqrt(sum(((x - y + MID) % BOX - MID) ** 2 for x, y in zip(xs[a], xs[d], strict=True))) / Q

            _, hh = min((distance(i, 5), i) for i in range(1, 5))
            delta = ev.potential - energy(CH4, f.x[:5]) - energy(REAGENTS[j], f.x[5:])
            bonds = ",".join(f"{a}-{d}" for a, d in ev.bonds)
            table.append(
                f"{name}\t{row.i}\t{row.fate}\t{f.tick}\t{hh}\t{distance(0, hh):.7f}\t"
                f"{distance(hh, 5):.7f}\t{distance(0, 5):.7f}\t{delta / b.U:.8f}\t{bonds}\t{row.root}"
            )
    tab(dest, "snapshots", "X i fate ticks nearest_H CH_A HX_A CX_A cross_eV bonds root", table)


def contrast(dest: Path) -> None:
    """Matched entrance distances disentangle strain and partner effects."""
    table: list[str] = []
    for j, name in enumerate(NAMES):
        for s in (1.66, 1.50, 1.30, 1.25):
            # Same tetrahedral CH4 across all cases, outside direct C-X support.
            terms = parts(j, 1.063, s, 1.063)
            table.append("\t".join([name, str(s), *[f"{x / b.U:.9f}" for x in (*terms, sum(terms))]]))
    tab(dest, "contrast", "X HX_A stretch_eV association_eV residual_eV net_eV", table)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["parity", "run", "analyze", "paths", "snapshots"])
    parser.add_argument("--raw", type=Path, default=Path("../qct41"))
    parser.add_argument("--dest", type=Path, default=BASE / "runs")
    parser.add_argument("--workers", type=int, default=9)
    args = parser.parse_args()
    check()
    if args.action == "parity":
        parity()
    elif args.action == "run":
        run(args.raw, args.workers)
    elif args.action == "analyze":
        analyze(args.raw, args.dest)
    elif args.action == "paths":
        paths(args.dest)
        contrast(args.dest)
    else:
        snapshots(args.raw, args.dest)


if __name__ == "__main__":
    main()
