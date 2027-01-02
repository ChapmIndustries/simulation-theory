"""RM-52 isolated nitrogen flux, RM-36g inventory and gross episode ledger."""

from __future__ import annotations

import argparse
import math
import multiprocessing
import random
import time
from collections import Counter
from dataclasses import replace
from itertools import combinations
from pathlib import Path
from typing import Any

from simtheory import mixed_box_core as box, mixed_no_core as no, mixed_paths as mp
from simtheory import mixed_sources_core as src, qct
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import DT_FS, mixed, nitrogen as air, nitrogen_competition as nc

PIN = "c12dcf0df3bf83f8b22c63d42525b24db49ded8b5adc77e3d01dc49fc4f35a4e"
STEM = "2027-01-02_rm52_"
OLD = "2027-01-01_rm36g_30_"
HISTORY = {
    "receipts": "f2ab7810289a0a88a6fead06021316ba84a0bcb2b79e960b42adc8da7b4d3ef2",
    "budget": "082cbcd5dc36f477a79a664aaf6a5323cb3643ef8ec0536288c3df66a6ba9cad",
    "transitions": "d1af4a352eae95f3fa486e24b5cc6520630ee311d5b6273499ee30a6219ef4b9",
}
NATIVE = Path(__file__).with_name("_rm36.so")
Q, KT, MASS = b.Q, box.KT, box.MASS
UNIT = 16 * Q * DT_FS
MID = box.VAC // 2
H, O, N = 0, 1, 2
NAMES = ("N+N+N", "N+H2", "H+NH", "O+NH", "OH+NH", "N+OH")
SIZES = (16384, 32768, 4096, 4096, 8192, 4096)
DISKS = (5.0, 2.8, 4.0, 4.0, 5.1, 4.0)
LEFT = ((), (N,), (H,), (O,), (O, H), (N,))
RIGHT = ((), (H, H), (N, H), (N, H), (N, H), (O, H))
HITS = (("N2+N",), ("NH+H",), ("N+H2",), ("NO+H",), ("NO+H2", "N+H2O", "H+HNO"), ("NO+H",))
UNKNOWN = ("launch_guard", "guard", "deadline")
Row = dict[str, Any]
check = box.check


def freeze() -> None:
    check(src.digest(src.ROOT / (STEM + "REGISTRATION.md")) == PIN, "RM-52 pin")
    box.freeze_g()


def target(j: int) -> float:
    t = box.TEMP
    return (
        6.5e-27 * t**-1.5,
        2.66e-10 * math.exp(-104762 / (8.314472 * t)),
        5e-11,
        1.16e-10,
        8e-11,
        1.8e-10 * t**-0.2,
    )[j]


def mu(j: int) -> float:
    if not j:
        return MASS[N] / 1024
    m, n = (sum(MASS[s] for s in sp) for sp in (LEFT[j], RIGHT[j]))
    return m * n / (1024 * (m + n))


def scale(j: int) -> float:
    v = math.sqrt(2 * KT / (qct.AMU * mu(j)))
    if not j:
        return math.sqrt(27) / 6 * (8 * math.pi**2 / 15) * DISKS[0] ** 5 * v * math.gamma(3.5) / 2 * 1e-33
    return math.pi * DISKS[j] ** 2 * 2 * v / math.sqrt(math.pi) * 1e-9


def fragment(
    rng: random.Random, sp: tuple[int, ...], center: b.Vector, px: int
) -> tuple[list[b.Vector], list[b.Vector]]:
    """Sample intramolecular phase space and close the translational momentum exactly."""
    if len(sp) == 1:
        return [center], [(px, 0, 0)]
    m, n = (MASS[s] for s in sp)
    if sp == (N, H):
        depth, _, _, inner, _ = air.PARAM[3]
        while True:
            r = Q * inner / 100 * rng.random() ** (1 / 3)
            u = tuple(round(a) for a in no.direction(rng, r))
            d = sub.vector(*u)
            sq = b.dot(d, d)
            if not 0 < 10000 * sq < (Q * inner) ** 2:
                continue
            rep, att, _, _ = air.radial(3, math.isqrt(sq))
            if qct._accept(rng, (rep - att) / air.F + float(depth) + 1e-6, KT):
                break
        tail = sub.vector(*(c - b.nearest(m * a, m + n) for c, a in zip(center, d, strict=True)))
        red = m * n / ((m + n) * 1024)
        sigma = UNIT * 1024 * math.sqrt(KT * red / qct.AMU)
        first = sub.vector(*(round(rng.gauss(0, sigma) + (px * m / (m + n) if k == 0 else 0)) for k in range(3)))
        x, p = [box.add(tail, d), tail], [first, b.ZERO]
    else:
        x, p = qct._fragment(rng, KT, 9, sp, center, px / (UNIT * (m + n)))
    p[1] = box.add((px, 0, 0), p[0], -1)
    return x, p


def binary(j: int, seed: int) -> tuple[nc.Frame, float, float]:
    rng = random.Random(seed)
    radius = 5.2 if j == 4 else 4.0
    impact = DISKS[j] * math.sqrt(rng.random())
    e = -KT * (math.log1p(-rng.random()) + math.log1p(-rng.random()))
    phi = math.tau * rng.random()
    center = (
        MID - round(Q * math.sqrt(radius**2 - impact**2)),
        MID + round(Q * impact * math.cos(phi)),
        MID + round(Q * impact * math.sin(phi)),
    )
    px = round(1024 * UNIT * math.sqrt(2 * e * mu(j) / qct.AMU))
    i = len(LEFT[j])
    x, p = fragment(rng, LEFT[j], center, px)
    y, w = fragment(rng, RIGHT[j], (MID, MID, MID), -px)
    f = nc.Frame(box.VAC, LEFT[j] + RIGHT[j], tuple(x + y), tuple(p + w), seed=seed)
    check(not any(a < i <= z for a, z in mixed.neighbours(f.box, f.x)), "cross stencil")
    ev = f.forces()
    check(ev.bonds == (((0, 1), (2, 3)) if j == 4 else ((1, 2),)), "reagents")
    return replace(f, p=b.plus(f.p, ev.kick, -1)), impact, e


def jacobi(v: list[float]) -> list[list[float]]:
    """Inverse orthogonal transform, with the center of mass at rest."""
    a = [x / math.sqrt(2) for x in v[:3]]
    c = [x / math.sqrt(6) for x in v[3:]]
    return [[s * x + y for x, y in zip(a, c, strict=True)] for s in (1, -1)] + [[-2 * y for y in c]]


def ternary(seed: int) -> tuple[nc.Frame | None, float, float, str]:
    rng = random.Random(seed)
    direction = [rng.gauss(0, 1) for _ in range(6)]
    norm = math.hypot(*direction)
    u = [x / norm for x in direction]
    e = rng.gammavariate(3.5, KT)
    g = [rng.gauss(0, 1) for _ in range(6)]
    projection = sum(a * z for a, z in zip(g, u, strict=True))
    transverse = [a - projection * z for a, z in zip(g, u, strict=True)]
    impact = DISKS[0] * rng.random() ** 0.2
    factor = impact / math.hypot(*transverse)
    r = jacobi([x * factor for x in transverse])
    v = jacobi(u)
    roots: list[float] = []
    for i, h in combinations(range(3), 2):
        dx = [r[i][k] - r[h][k] for k in range(3)]
        dv = [v[i][k] - v[h][k] for k in range(3)]
        a = sum(w * w for w in dv)
        c = sum(w * w for w in dx) - 2.55**2
        cross = sum(w * z for w, z in zip(dx, dv, strict=True))
        disc = cross**2 - a * c
        if disc >= 0:
            roots.append((-cross - math.sqrt(disc)) / a)
    if not roots:
        return None, impact, e, "miss"
    t = min(roots)
    x = tuple(sub.vector(*(MID + round(Q * (r[i][k] + t * v[i][k])) for k in range(3))) for i in range(3))
    if any(5 * min(a, box.VAC - a) <= 7 * Q for row in x for a in row):
        return None, impact, e, "launch_guard"
    amp = MASS[N] * UNIT * math.sqrt(2 * e / (qct.AMU * mu(0)))
    p = [sub.vector(*(round(amp * z) for z in row)) for row in v[:2]]
    p.append(box.add(b.ZERO, box.add(p[0], p[1]), -1))
    f = nc.Frame(box.VAC, (N, N, N), x, tuple(p), seed=seed)
    check(not mixed.neighbours(f.box, f.x), "interacting triple")
    return f, impact, e, ""


def n3_exit(f: mixed.Frame, energy: int) -> str:
    """At zero total momentum the monomer carries 2/3 of translational energy."""
    free = True
    for i, h in combinations(range(3), 2):
        d = box.add(f.x[i], f.x[h], -1)
        if b.dot(d, d) < (2 * Q) ** 2:
            free = False
            if box.outgoing(f, (i, h), 4.0):
                p = f.p[3 - i - h]
                if 2 * energy < 3 * box.FAC[N] * b.dot(p, p):
                    return "N2+N"
        elif b.dot(d, box.add(f.p[i], f.p[h], -1)) <= 0:
            free = False
    return "scatter" if free else ""


def binary_exit(j: int, f: mixed.Frame, bonds: tuple[b.Edge, ...]) -> str:
    if j != 4:
        if len(bonds) != 1 or not box.outgoing(f, bonds[0], 4.0):
            return ""
        return {
            (1, 2): "return",
            (0, 1): ("", "NH+H", "exchange", "NO+H", "", "NO+H")[j],
            (0, 2): ("", "NH+H", "N+H2", "N+OH", "", "NH+O")[j],
        }[bonds[0]]
    # Sites O,H,N,H. Require exactly two connected components.
    g: list[list[int]] = [[] for _ in range(4)]
    for a, z in bonds:
        g[a].append(z)
        g[z].append(a)
    graph = tuple(tuple(row) for row in g)
    left = src.group(graph, 0)
    right = tuple(i for i in range(4) if i not in left)
    if not right or src.group(graph, right[0]) != right or not box.outgoing(f, left, 5.2):
        return ""
    if left in ((0, 1, 2), (0, 2, 3)):
        h = 1 if 1 in left else 3
        if len(bonds) == 2 and 2 in g[0]:
            return "H+HNO" if h in g[2] else "H+HON"
        return "other"
    return {
        (0, 1): "return",
        (0, 3): "exchange",
        (0, 2): "NO+H2",
        (0,): "O+NH2",
        (0, 1, 3): "N+H2O" if len(g[0]) == 2 else "other",
    }[left]


def shot(job: tuple[int, int]) -> Row:
    j, i = job
    seed = 520000000000000000 + j * 10000000 + i
    status = ""
    f: nc.Frame | None
    if j:
        f, impact, e = binary(j, seed)
    else:
        f, impact, e, status = ternary(seed)
    row = dict(j=j, i=i, seed=seed, b_A=impact, E_eV=e, initial="-", tick=0, peak=0, terminal="-", status=status)
    if f is None:
        return row
    check(f.momentum() == b.ZERO, "momentum")
    row["initial"] = f.root()
    origin = box.energy(f, f.forces())
    peak = defect = 0
    cutoff = 8 * math.ceil(box.DEADLINE / (8 * qct.DT))
    state: mixed.Frame = f
    while state.tick < cutoff:
        state, end, raw, stat = box.advance(NATIVE, state, min(box.PERIOD, cutoff - state.tick), vacuum=True)
        energy, defect, local = box.vacuum_audit(NATIVE, raw, origin, defect)
        peak = max(peak, local)
        check(box.graphs(NATIVE)[-1][1] == end.bonds, "graph")
        status = binary_exit(j, state, end.bonds) if j else n3_exit(state, energy)
        if status:
            break
        if stat[-1]:
            status = "guard"
            break
    check(10 * peak <= box.DEN, "drift")
    row.update(tick=state.tick, peak=peak, terminal=state.root(), status=status or "deadline")
    return row


def batch(path: Path, j: int, start: int, stop: int, workers: int) -> None:
    check(0 <= start < stop <= SIZES[j] and start % 512 == stop % 512 == 0, "extent")
    path.mkdir(exist_ok=True, parents=True)
    box.library(NATIVE)
    begin = time.monotonic()
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        for a in range(start, stop, 512):
            out = path / f"j{j}_{a:05}.tsv"
            check(not out.exists(), "existing batch")
            rows = list(pool.imap(shot, ((j, i) for i in range(a, a + 512)), chunksize=8))
            box.write_table(out, rows)
            print(
                j,
                a,
                round(time.monotonic() - begin, 2),
                Counter(r["status"] for r in rows),
                src.digest(out),
                flush=True,
            )


def gate(j: int, n: int, hits: int, unknown: int) -> Row:
    check(0 <= hits <= hits + unknown <= n and n > 0, "counts")
    factor = scale(j)
    k = factor * hits / n
    lower, upper = (p * factor for p in box.interval(hits, n))
    worst = factor * box.interval(hits + unknown, n)[1]
    ref = target(j)
    point = "slow" if k < ref / 3 else "fast" if k > 3 * ref else "inside"
    verdict = "indeterminate"
    if n != SIZES[j]:
        verdict = "incomplete"
    elif lower > 3 * ref:
        verdict = "fast"
    elif worst < ref / 3:
        verdict = "slow"
    elif lower >= ref / 3 and worst <= 3 * ref:
        verdict = "pass"
    return dict(
        hits=hits,
        unresolved=unknown,
        factor=factor,
        k=k,
        lo=lower,
        hi=upper,
        worst_hi=worst,
        ref=ref,
        ratio=k / ref,
        lo_ratio=lower / ref,
        worst_ratio=worst / ref,
        point=point,
        screen=verdict,
    )


def score(path: Path, out: Path) -> None:
    rates: list[Row] = []
    batches: list[Row] = []
    counts: list[Row] = []
    for j, name in enumerate(NAMES):
        data: list[dict[str, str]] = []
        for file in sorted(path.glob(f"j{j}_*.tsv")):
            start = len(data)
            rows = src.read(file)
            check(file.name == f"j{j}_{start:05}.tsv" and len(rows) == 512, "batch order")
            for i, row in enumerate(rows, start):
                check(
                    (int(row["j"]), int(row["i"]), int(row["seed"])) == (j, i, 520000000000000000 + j * 10000000 + i),
                    "address",
                )
                check(0 <= float(row["b_A"]) <= DISKS[j] and 0 <= 10 * int(row["peak"]) <= box.DEN, "bounds")
                check(
                    row["status"]
                    in HITS[j]
                    + UNKNOWN
                    + ("scatter", "miss", "exchange", "return", "N+OH", "NH+O", "H+HON", "O+NH2", "other"),
                    "unrecognized outcome",
                )
                if row["status"] in ("miss", "launch_guard"):
                    check(j == 0 and int(row["tick"]) == 0, "analytic")
                else:
                    check(len(row["initial"]) == len(row["terminal"]) == 64 and int(row["tick"]) > 0, "receipt")
            batches.append(
                dict(
                    stream=j,
                    file=file.name,
                    first=start,
                    n=len(rows),
                    size=file.stat().st_size,
                    sha256=src.digest(file),
                )
            )
            data.extend(rows)
        n = len(data)
        check(0 < n <= SIZES[j], "missing or excess shots")
        results = Counter(row["status"] for row in data)
        for label, count in sorted(results.items()):
            counts.append(
                dict(
                    channel=name,
                    status=label,
                    n=count,
                    hits=int(label in HITS[j]),
                    unknown=int(label in UNKNOWN),
                    k_contribution=scale(j) * count / n,
                )
            )
        good = [float(r["b_A"]) for r in data if r["status"] in HITS[j]]
        unknown = sum(results[s] for s in UNKNOWN)
        outer = sum(r >= DISKS[j] - 0.25 for r in good)
        stats = gate(j, n, len(good), unknown)
        row_out = dict(
            law=30,
            T=box.TEMP,
            channel=name,
            order=3 if j == 0 else 2,
            aperture=DISKS[j],
            n=n,
            **stats,
            outer_hits=outer,
            max_hit=max(good, default="-"),
            mean_E_kT=math.fsum(float(r["E_eV"]) for r in data) / (n * KT),
            mean_volume=math.fsum((float(r["b_A"]) / DISKS[j]) ** (5 if j == 0 else 2) for r in data) / n,
            peak_eV=max(int(r["peak"]) for r in data) / box.DEN,
        )
        rates.append(row_out)
        print(row_out)
        if j == 0:
            for cut in (3, 4, 5):
                print("cumulative", cut, sum(b0 <= cut for b0 in good), scale(j) * sum(b0 <= cut for b0 in good) / n)
    for key, table in (("rates", rates), ("outcomes", counts), ("batches", batches)):
        box.write_table(out / (STEM + key + ".tsv"), table)
    print("overall", "PASS" if all(r["screen"] == "pass" and not r["outer_hits"] for r in rates) else "FAIL")


def inventory(tr: mp.Trace, tick: int) -> tuple[Counter[str], dict[str, tuple[str, int]]]:
    """Track N atom IDs from genesis. Keep live pair IDs and their exact entry ticks."""
    index = tr.at(tick)
    graph = tr.g[index]
    totals: Counter[str] = Counter()
    live: dict[str, tuple[str, int]] = {}
    for i in tr.nitrogen:
        origin = "bound" if tr.g[0][i] else "free"
        label = "N" if not graph[i] else "other"
        if len(graph[i]) == 1 and graph[graph[i][0]] == (i,):
            h = graph[i][0]
            label = ("NH", "NO", "N2", "other")[tr.sp[h]]
            if label in ("NH", "N2"):
                ids = src.atom_names(tr.sp, sorted((i, h)))
                first = index
                while first and tr.g[first - 1][i] == (h,) and tr.g[first - 1][h] == (i,):
                    first -= 1
                live[ids] = (label, tr.t[first])
        totals[origin + "_to_" + label] += 1
        totals[label] += 1
    return totals, live


def exposures(tr: mp.Trace, tick: int) -> list[int]:
    """Integrate six reactant populations per box, before pooling."""
    result = [0] * 6
    for i, a in enumerate(tr.t):
        if a >= tick:
            break
        z = tr.t[i + 1] if i + 1 < len(tr.t) else mp.END
        g = tr.g[i]
        p = Counter(tr.sp[k] for k, near in enumerate(g) if not near)
        pairs = Counter(
            tuple(sorted((tr.sp[k], tr.sp[v[0]])))
            for k, v in enumerate(g)
            if len(v) == 1 and k < v[0] and g[v[0]] == (k,)
        )
        n, nh, oh = p[N], pairs[H, N], pairs[H, O]
        factors = (n * (n - 1) * (n - 2), n * pairs[H, H], p[H] * nh, p[O] * nh, oh * nh, n * oh)
        for j, number in enumerate(factors):
            result[j] += number * (min(tick, z) - a)
    return result


def stock(tr: mp.Trace, snap: dict[str, str], phases: list[int]) -> Row:
    tick = int(snap["tick"])
    pop, _ = inventory(tr, tick)
    check(
        all(pop[s] == int(snap[s]) for s in ("N", "NH", "NO"))
        and pop["N2"] == 2 * int(snap["N2"])
        and pop["other"] == int(snap["other_N"]),
        "archived census",
    )
    check([phases[j] for j in (0, 1, 5)] == [int(snap["ph_" + s]) for s in ("nnn", "H2", "OH")], "exposure")
    loss = 16 - pop["N"]
    n2 = pop["N2"] - 16
    check(
        loss == n2 + pop["NH"] + pop["NO"] + pop["other"] == 16 - pop["free_to_N"] - pop["bound_to_N"], "free N balance"
    )
    row: Row = dict(free_N=pop["N"], loss=loss, net_N2_atoms=n2, NH=pop["NH"], NO=pop["NO"], other=pop["other"])
    for origin in ("free", "bound"):
        keys = [origin + "_to_" + s for s in ("N", "N2", "NH", "NO", "other")]
        check(sum(pop[k] for k in keys) == 16, "genesis cohort")
        row.update({k: pop[k] for k in keys})
    for j, name in enumerate(NAMES):
        row["ph_" + name] = phases[j]
        row["ref_" + name] = phases[j] * mp.DT * 1e-15 * target(j) / (box.SIDE**3 * 1e-24) ** (2 if j == 0 else 1)
    row["ref_NNM_all_listed"] = float(snap["ref_NNM"])
    return row


def labels(tr: mp.Trace, tick: int, edges: list[dict[str, str]], rows: list[Row]) -> Counter[tuple[str, str, str]]:
    """Reuse the exact RM-36g transition keys and NO episode accounting."""
    c: Counter[tuple[str, str, str]] = Counter()
    pop, live = inventory(tr, tick)
    retained: dict[tuple[str, int], str] = {}
    for rec in edges:
        t = int(rec["tick"])
        if t > tick:
            continue
        key = rec["pair"], t
        check(key not in retained, "duplicate pair start")
        name, route = rec["product"], rec["route"]
        retained[key] = route
        c[name, "starts", route] += 1
        c[name, "strict_starts", route] += int(rec["strict"])
    for ids, (name, t) in live.items():
        route = "genesis" if not t else retained.get((ids, t), "short")
        check(route != "short" or tick - t < math.ceil(5 / mp.DT), "missing retained entry")
        c[name, "live", route] += 1
    votes = no.accounting(rows, tick)
    for s in no.FORWARD:
        c["NO", "starts", s] = votes[s]
        c["NO", "strict_starts", s] = votes["strict_" + s]
        c["NO", "live", s] = votes["live_" + s]
    for s in no.LOSSES:
        c["NO", "ends", s] = votes[s]
        c["NO", "strict_ends", s] = votes["strict_" + s]
    for s in ("gap", "returns", "in_gap"):
        c["NO", "tracking", s] = votes[s]
    for name in ("N2", "NH", "NO"):
        check(
            sum(v for (p, k, _), v in c.items() if p == name and k == "live") * (2 if name == "N2" else 1) == pop[name],
            "live labels",
        )
    return c


def budget(path: Path, out: Path) -> None:
    receipts, census, transitions = (
        src.read(src.ROOT / (OLD + s + ".tsv"), HISTORY[s]) for s in ("receipts", "budget", "transitions")
    )
    records: list[Row] = []
    panels: list[Row] = []
    channels: list[Row] = []
    for start in range(0, 12, 4):
        name = f"{start}-{start + 3}"
        by_tick = {t: Counter[tuple[str, str, str]]() for t in box.POINTS}
        for d in range(start, start + 4):
            folder = path / f"law30_{d}"
            check(
                int(receipts[d]["draw"]) == d and all(receipts[d][k] == v for k, v in box.hashes(folder).items()),
                "historical stream",
            )
            tr = mp.read(folder / "links.jsonl", src.SP)
            marks = mixed.marks(tr.sp, 363233 + 1000 * d, box.TEMP)
            rows = no.events(tr, d, marks, compare_prior=False)
            edges = [r for r in transitions if int(r["draw"]) == d]
            for t in box.POINTS:
                (snap,) = (r for r in census if int(r["draw"]) == d and int(r["tick"]) == t)
                records.append(dict(panel=name, draw=d, tick=t, **stock(tr, snap, exposures(tr, t))))
                by_tick[t].update(labels(tr, t, edges, rows))
            del tr
        for t, c in by_tick.items():
            selected = [r for r in records if r["tick"] == t and r["panel"] == name]
            check(len(selected) == 4, "panel")
            pooled = {k: sum(r[k] for r in selected) for k in selected[0] if k not in ("panel", "draw", "tick")}
            panels.append(dict(panel=name, tick=t, **pooled))
            for (product, category, route), count in sorted(c.items()):
                channels.append(dict(panel=name, tick=t, product=product, category=category, route=route, count=count))
            if t == mp.END:
                print(name, pooled)
                print(sorted((k, v) for k, v in c.items() if v))
    for key, table in (("draws", records), ("panels", panels), ("channels", channels)):
        box.write_table(out / (STEM + key + ".tsv"), table)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("beam", "score", "budget"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--stream", type=int, choices=range(6), default=0)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out", type=Path, default=src.ROOT)
    args = parser.parse_args()
    freeze()
    if args.mode == "beam":
        stop = SIZES[args.stream] if args.stop is None else args.stop
        batch(args.path, args.stream, args.start, stop, args.workers)
    elif args.mode == "score":
        score(args.path, args.out)
    else:
        budget(args.path, args.out)


if __name__ == "__main__":
    main()
