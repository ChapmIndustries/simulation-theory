"""RM-36g beam and mixed diagnostics. See runs/2027-01-01_rm36g.md."""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing
import random
import time
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import Any

from simtheory import mixed_box_core as box, mixed_sources_core as src, mixed_no_core as no
from simtheory import mixed_paths as mp, mixed_reference as ref, qct
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    DT_FS,
    activated_oxidation as ao,
    mixed,
    nitrogen_competition as nc,
    nitrogen as air,
    screened_oxidation as so,
)

PIN = "19a6b1abb2ec19b3fd00ef0e27aa3567b7b36ae2c5d3eea57fe3fe549978c902"
STEM = "2027-01-01_rm36g_"
BUDGET = "81c9426aa198c65fd3297d52af6de8228124c5fed6ea99b01f2c0f0ec4787d6b"
PLAN = ((25, "OH", 4096), (25, "H2", 12288), (25, "NH", 4096), (25, "N2", 2048), (24, "OH", 4096), (30, "NO", 4096))
PAIRS = {"OH": (1, 0), "H2": (0, 0), "NH": (2, 0), "N2": (2, 2), "NO": (2, 1)}
Q, MASS, KT = b.Q, box.MASS, box.KT
Row = dict[str, Any]
NATIVE = Path(__file__).with_name("_rm36.so")
check = box.check


def freeze() -> None:
    check(src.digest(src.ROOT / (STEM + "REGISTRATION.md")) == PIN, "RM-36g pin")


def rate(name: str) -> float:
    t = box.TEMP
    return {
        "OH": 1.8e-10 * t**-0.2,
        "H2": 2.33e14 * math.exp(-30.83 / (0.00198720425864 * t)) / 6.02214076e23,
        "NH": 7.3e-11 * (t / 300) ** 0.094,
        "NO": 3.5e-11,
    }[name]


def parameter(name: str) -> float:
    if name == "NO":
        return no.RADIUS
    return 2.8 if name == "H2" else box.BEAM


def mu(name: str) -> float:
    a, z = MASS[2], sum(MASS[i] for i in PAIRS[name])
    return a * z / (1024 * (a + z))


def diatom(rng: random.Random, pair: tuple[int, int], beam: int) -> tuple[list[b.Vector], list[b.Vector]]:
    a, z = pair
    m, n = MASS[a], MASS[z]
    mid = box.VAC // 2
    unit = 16 * Q * DT_FS
    if a == 0:
        x, p = qct._fragment(rng, KT, 9, pair, (mid, mid, mid), -beam / (unit * (m + n)))
        p[1] = (-beam - p[0][0], -p[0][1], -p[0][2])
        return x, p
    kind = air.KINDS[a][z]
    depth, _, _, inner, _ = air.PARAM[kind]
    while True:
        r = Q * inner / 100 * rng.random() ** (1 / 3)
        c, phi = rng.uniform(-1, 1), math.tau * rng.random()
        t = r * math.sqrt(1 - c * c)
        u = round(t * math.cos(phi)), round(t * math.sin(phi)), round(r * c)
        sq = b.dot(u, u)
        if not 0 < 10000 * sq < (inner * Q) ** 2:
            continue
        rep, att, _, _ = air.radial(kind, math.isqrt(sq))
        if qct._accept(rng, (rep - att) / air.F + float(depth) + 1e-6, KT):
            break
    origin = sub.vector(*(mid - b.nearest(m * d, m + n) for d in u))
    red = m * n / (1024 * (m + n))
    sigma = math.sqrt(KT / (qct.AMU * red))
    p1 = sub.vector(
        *(round(unit * 1024 * red * rng.gauss(0, sigma) - (beam * m / (m + n) if k == 0 else 0)) for k in range(3))
    )
    return [box.add(origin, u), origin], [p1, (-beam - p1[0], -p1[1], -p1[2])]


def launch(name: str, seed: int, law: int) -> tuple[mixed.Frame, float, float]:
    if name == "OH":
        f, impact, ev = box.atom_launch("N+OH", seed)
        if law == 24:
            f = so.ScreenedFrame(f.box, f.species, f.x, f.p, seed=seed)
        return f, impact, ev
    rng = random.Random(seed)
    impact = parameter(name) * math.sqrt(rng.random())
    ev = -KT * (math.log1p(-rng.random()) + math.log1p(-rng.random()))
    phi = math.tau * rng.random()
    mid = box.VAC // 2
    atom = (
        mid - round(Q * math.sqrt(box.BEAM**2 - impact**2)),
        mid + round(Q * impact * math.cos(phi)),
        mid + round(Q * impact * math.sin(phi)),
    )
    beam = round(1024 * 16 * Q * DT_FS * math.sqrt(2 * ev * mu(name) / qct.AMU))
    pair = PAIRS[name]
    x, p = diatom(rng, pair, beam)
    f = ao.FluxFrame(box.VAC, (2, *pair), (atom, *x), ((beam, 0, 0), *p), seed=seed)
    return replace(f, p=b.plus(f.p, f.forces().kick, -1)), impact, ev


def fate(name: str, edge: b.Edge) -> str:
    if edge == (1, 2):
        return "return"
    if name == "N2" or (name in ("NH", "NO") and edge == (0, 2)):
        return "exchange"
    if name == "OH" and edge == (0, 2):
        return "NH+O"
    return "product"


def shot(job: tuple[int, int]) -> Row:
    stream, i = job
    law, name, _ = PLAN[stream]
    seed = 360700000000000000 + (0 if law == 24 else stream) * 10000000 + i
    f: mixed.Frame
    if name == "NO":
        old, data = no.launch(5, 1000000 + i)
        seed, impact, ev = old.seed, data["b_A"], data["E"]
        f = nc.Frame(old.box, old.species, old.x, old.p, seed=seed)
        check(old.forces() == f.forces(), "stagger correction")
    else:
        f, impact, ev = launch(name, seed, law)
    initial = f.forces()
    check(f.momentum() == b.ZERO and initial.bonds == ((1, 2),), "launch")
    check(not any(a == 0 for a, _ in mixed.neighbours(f.box, f.x)), "cross forces")
    origin = box.energy(f, initial)
    marks = mixed.marks(f.species, seed, box.TEMP)
    row = dict(
        law=law,
        partner=name,
        i=i,
        seed=seed,
        mark=marks[0],
        target_mark=marks[1],
        b_A=impact,
        E_eV=ev,
        initial=f.root(),
    )
    peak = defect = 0
    ever = False
    cutoff = 8 * math.ceil(box.DEADLINE / (8 * qct.DT))
    status = "open"
    while f.tick < cutoff:
        f, end, raw, stat = box.advance(NATIVE, f, min(box.PERIOD, cutoff - f.tick), vacuum=True)
        _, defect, local = box.vacuum_audit(NATIVE, raw, origin, defect)
        peak = max(peak, local)
        trace = box.graphs(NATIVE)
        check(trace[-1][1] == end.bonds, "graph")
        ever |= any(len(g) == 1 and g[0][0] == 0 for _, g in trace)
        if len(end.bonds) == 1 and box.outgoing(f, end.bonds[0], no.RADIUS if name == "NO" else box.BEAM):
            status = fate(name, end.bonds[0])
            break
        if stat[-1]:
            status = "guard"
            break
    check(10 * peak <= box.DEN, "drift")
    row.update(tick=f.tick, graph=int(ever), status=status, peak=peak / box.DEN, terminal=f.root(), x=f.x, p=f.p)
    return row


def beam(path: Path, stream: int, workers: int) -> None:
    freeze()
    law, name, n = PLAN[stream]
    if law == 30:
        box.freeze_g()
        no.freeze()
    path.mkdir(exist_ok=True, parents=True)
    target = path / f"beam{stream}.tsv"
    check(not target.exists(), "existing raw stream")
    rows: list[Row] = []
    box.library(NATIVE)
    start = time.monotonic()
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        for result in pool.imap(shot, ((stream, i) for i in range(n)), chunksize=8):
            rows.append(result)
            if len(rows) % 512 == 0:
                print(law, name, len(rows), round(time.monotonic() - start, 2), flush=True)
    box.write_table(target, rows)
    print(target.name, target.stat().st_size, src.digest(target), Counter(r["status"] for r in rows))


def summarize(path: Path, stream: int) -> Row:
    law, name, n = PLAN[stream]
    data = path / f"beam{stream}.tsv"
    rows = src.read(data)
    check(
        len(rows) == n
        and all((int(r["law"]), r["partner"], int(r["i"])) == (law, name, i) for i, r in enumerate(rows)),
        "beam order",
    )
    counts = Counter(r["status"] for r in rows)
    check(not (counts.keys() - {"return", "product", "exchange", "NH+O", "guard", "open"}), "unknown outcome")
    hits = counts["exchange" if name == "N2" else "product"]
    extra = counts["guard"] + counts["open"]
    factor = math.pi * parameter(name) ** 2 * math.sqrt(8 * KT / (math.pi * qct.AMU * mu(name))) * 1e-9
    k = factor * hits / n
    lo, hi = (factor * v for v in box.interval(hits, n))
    upper = factor * box.interval(hits + extra, n)[1]
    kref = rate(name) if name != "N2" else 0.0
    result = (
        "exchange"
        if not kref
        else (
            "fast"
            if lo > 3 * kref
            else "slow"
            if upper < kref / 3
            else "inside"
            if lo >= kref / 3 and upper <= 3 * kref
            else "uncertain"
        )
    )
    if law == 24:
        other = src.read(path / "beam0.tsv")
        check(
            all(
                all(r[k] == t[k] for k in r if k not in ("law", "initial", "terminal"))
                for r, t in zip(rows, other, strict=True)
            ),
            "paired 24/25",
        )
    exchange_energy: list[float] = []
    if name == "N2":
        for r in rows:
            if r["status"] == "exchange":
                f, _, _ = launch(name, int(r["seed"]), law)
                check(f.root() == r["initial"], "exchange identity")
                exchange_energy.append(box.energy(f, f.forces()) / box.DEN + float(air.PARAM[5][0]))
    connected = []
    if law == 30:
        connected = [r for r in rows if nc.marks((2, 2, 1), int(r["seed"]), box.TEMP)[0] & nc.OPEN]
    return dict(
        law=law,
        T=box.TEMP,
        partner=name,
        n=n,
        bmax=parameter(name),
        flux=factor,
        product=counts["product"],
        returned=counts["return"],
        exchange=counts["exchange"],
        NH_O=counts["NH+O"],
        guard=counts["guard"],
        deadline=counts["open"],
        graph=sum(int(r["graph"]) for r in rows),
        k=k,
        lo95=lo,
        hi95=hi,
        all_hi95=upper,
        target=kref or "-",
        ratio=k / kref if kref else "-",
        screen=result,
        closed=sum(r["mark"] == "6" for r in rows),
        closed_products=sum(r["mark"] == "6" and r["status"] == "product" for r in rows),
        triplet=len(connected) if law == 30 else "-",
        triplet_products=sum(r["status"] == "product" for r in connected) if law == 30 else "-",
        below_2p05=sum(v < 2.05 for v in exchange_energy) if name == "N2" else "-",
        max_exchange_eV=max(exchange_energy, default="-"),
        outer_hits=sum(
            r["status"] in ("product", "exchange") and float(r["b_A"]) >= parameter(name) - 0.25 for r in rows
        ),
        mean_E_kT=math.fsum(float(r["E_eV"]) for r in rows) / (n * KT),
        mean_b2=math.fsum(float(r["b_A"]) ** 2 for r in rows) / (n * parameter(name) ** 2),
        peak=max(float(r["peak"]) for r in rows),
        raw_bytes=data.stat().st_size,
        raw_sha256=src.digest(data),
    )


def pairs(sp: src.Key, g: mp.Graph) -> dict[b.Edge, str]:
    names = {(0, 0): "H2", (0, 1): "OH", (0, 2): "NH", (1, 1): "O2", (1, 2): "NO", (2, 2): "N2"}
    result: dict[b.Edge, str] = {}
    for i, group in enumerate(g):
        if len(group) == 1 and i < (z := group[0]) and g[z] == (i,):
            species = min(sp[i], sp[z]), max(sp[i], sp[z])
            if species in names:
                result[i, z] = names[species]
    return result


def precursor(tr: mp.Trace, key: b.Edge, name: str, start: int, tick: int) -> Row:
    """Classify a pair using permanent sites, without counting an exchange as a sink."""
    start = max(start, tick - mp.LOOK)
    result = dict(route="unassigned", strict=0, source="-", begin=-1, stop=-1, third=-1)
    for left, stop, g in reversed(no.spans_for(tr, start, tick, key)):
        parts = no.partition(g, key)
        if len(parts) != 2:
            continue
        result.update(source=src.before(tr.sp, g, key), begin=left, stop=stop)
        u, v = key
        if not g[u] and not g[v]:
            result.update(route="N+N" if name == "N2" else "N+H")
            break
        if g[u]:
            u, v = v, u
        if g[u] or tr.sp[u] != 2 or len(g[v]) != 1 or g[g[v][0]] != (v,):
            break
        z = g[v][0]
        label = ("NH", "NO", "N2")[tr.sp[z]] if name == "N2" and tr.sp[z] < 3 else ""
        if name == "NH":
            label = ("H2", "OH", "NH")[tr.sp[z]] if tr.sp[z] < 3 else ""
        if not label:
            break
        sites = {u, v, z}
        end = tr.at(tick + math.ceil(5 / mp.DT) - 1)
        clean = all(all(w in sites for a in sites for w in state[a]) for state in tr.g[tr.at(stop) : tr.at(tick)])
        free = all(not state[z] for state in tr.g[tr.at(tick) : end + 1])
        result.update(route="N+" + label, strict=int(clean and free), third=z)
        break
    return result


def profile(
    tr: mp.Trace, marks: src.Key, law: int, d: int, *, through: int = mp.END
) -> tuple[list[Row], list[Row]]:
    """Measured exposures, retained pair transitions and NO episode balance."""
    begins: dict[b.Edge, int] = {}
    ends: dict[b.Edge, int] = {}
    transitions: list[Row] = []
    totals = {t: Counter[str]() for t in box.POINTS if t <= through}
    inventory: dict[int, Counter[str]] = {}
    labels = ("OH", "H2", "NH", "N2", "NO")
    spells = no.events(tr, d, marks, compare_prior=law == 25)
    for i, (a, g) in enumerate(zip(tr.t, tr.g, strict=True)):
        z = tr.t[i + 1] if i + 1 < len(tr.t) else mp.END
        bond = pairs(tr.sp, g)
        pop = Counter(bond.values())
        pop.update(mp.SYMBOLS[u] for u, row in zip(tr.sp, g, strict=True) if not row)
        n = pop["N"]
        active = sum(not g[u] and marks[u] != 6 for u in tr.nitrogen)
        for t, data in totals.items():
            if a <= t and (t < z or i == len(tr.t) - 1):
                inventory[t] = pop.copy()
                inventory[t]["capable"] = active
            dt = min(z, t) - a
            if dt <= 0:
                continue
            for label in labels:
                data[label] += dt * n * pop[label]
            data["open"] += dt * active * pop["OH"]
            data["nn2"] += dt * n * (n - 1) * pop["N2"]
            data["nox"] += dt * n * (n - 1) * (pop["O2"] + pop["O"] + pop["NO"])
            data["nnn"] += dt * n * (n - 1) * max(0, n - 2)
        current = {k for k, v in bond.items() if v in ("N2", "NH")}
        for key in sorted(begins.keys() - current):
            ends[key] = a
            del begins[key]
        for key in current - begins.keys():
            begins[key] = a
        for key in sorted(current):
            tick = begins[key]
            if tick and a < tick + math.ceil(5 / mp.DT) <= min(z, through):
                info = precursor(tr, key, bond[key], ends.get(key, 0), tick)
                transitions.append(
                    dict(law=law, draw=d, tick=tick, pair=src.atom_names(tr.sp, key), product=bond[key], **info)
                )
    result: list[Row] = []
    for t, data in totals.items():
        counts = inventory[t]
        other = len(tr.nitrogen) - counts["N"] - counts["NH"] - 2 * counts["N2"] - counts["NO"]
        votes = no.accounting(spells, t)
        check(votes["live"] == counts["NO"] and other >= 0, "inventory")
        scale = mp.DT * 1e9 / box.SIDE**3
        tertiary = (
            (
                (7.6e-32 * data["nn2"] + 3.8e-32 * data["nox"]) / math.sqrt(box.TEMP)
                + 6.5e-27 * data["nnn"] / box.TEMP**1.5
            )
            * mp.DT
            * 1e-15
            / (box.SIDE**3 * 1e-24) ** 2
        )
        result.append(
            dict(
                law=law,
                draw=d,
                tick=t,
                N=counts["N"],
                capable=counts["capable"],
                NH=counts["NH"],
                N2=counts["N2"],
                NO=counts["NO"],
                other_N=other,
                OH=counts["OH"],
                NO_from_OH=votes["N+OH"],
                NO_from_O2=votes["N+O2"],
                NO_from_atoms=votes["N+O"],
                NO_other=sum(votes[k] for k in ("O+N2", "swap-in", "other-in")),
                NO_ends=sum(votes[k] for k in no.LOSSES),
                NO_in_gap=votes["in_gap"],
                N_NO=votes["N+NO"],
                **{"ph_" + s: data[s] for s in (*labels, "open", "nn2", "nox", "nnn")},
                **{"ref_" + s: data[s] * scale * rate(s) for s in ("OH", "H2", "NH")},
                ref_NO=data["NO"] * scale * 3.5e-11,
                ref_NNM=tertiary,
            )
        )
        if law in (33, 34):
            loss = 16 - counts["N"]
            change = 2 * (counts["N2"] - 8)
            check(loss == change + counts["NH"] + counts["NO"] + other, "free N balance")
            result[-1].update(loss=loss, net_N2_atoms=change)
    return result, transitions


def analyze(path: Path, out: Path, law: int, draws: int, *, last_prefix: bool = False) -> None:
    check(not last_prefix or (law, draws) == (33, 12), "RM-55 only")
    check(src.digest(src.ROOT / (STEM + "budget_REGISTRATION.md")) == BUDGET, "budget pin")
    box.freeze_e()
    stem = STEM + str(law) + "_"
    if law == 33:
        box.freeze_55()
        stem = "2027-01-02_rm55_"
    if law == 34:
        box.freeze_57()
        stem = "2027-01-02_rm57_"
    if law == 30:
        box.freeze_g()
    ledgers: list[Row] = []
    edges: list[Row] = []
    receipts: list[Row] = []
    ticks = list(range(0, mp.END + 1, 4096))
    for d in range(draws):
        audits: list[Row] = []
        folder = path / f"law{law}_{d}"
        if last_prefix and d == 11:
            # Only the two earlier stock reads are supported. A graph change
            # after the look-ahead window witnesses coverage beyond each read.
            tr = mp.read(folder / "links.jsonl", src.SP)
            end = box.POINTS[-2]
            check(tr.t[0] == 0 and tr.t[-1] > end + mp.LOOK, "short graph prefix")
            starts = folder / "starts.jsonl"
            with starts.open("rb") as stream:
                times = [int(line.partition(b",")[0][1:]) for line in stream]
            check(times == list(range(0, len(times) * box.PERIOD, box.PERIOD)) and times[-1] > end, "starts")
            marks = mixed.marks(tr.sp, 363233 + 1000 * d, box.TEMP)
            measured, transitions = profile(tr, marks, law, d, through=end)
            check([r["tick"] for r in measured] == list(box.POINTS[:-1]), "prefix reads")
            ledgers.extend(measured)
            edges.extend(transitions)
            print("partial", d, end, len(times), tr.t[-1], src.digest(starts), src.digest(folder / "links.jsonl"))
            del tr
            continue
        snapshots, receipt = box.read_box(path, law, d, ticks, audits, repaired=True)
        tr = mp.read(folder / "links.jsonl", src.SP)
        marks = mixed.marks(tr.sp, 363233 + 1000 * d, box.TEMP)
        for t in ticks:
            g = tr.g[tr.at(t)]
            counts = Counter(pairs(tr.sp, g).values())
            counts["N"] = sum(not g[k] for k in tr.nitrogen)
            check(all(counts[k] == snapshots[t][k] for k in ("H2", "O2", "N2", "OH", "NO", "N")), "snapshot")
        receipts.append(dict(**receipt, graphs=len(tr.t), snapshots=len(ticks), segments=len(audits)))
        measured, transitions = profile(tr, marks, law, d)
        ledgers.extend(measured)
        edges.extend(transitions)
        print(law, d, measured[-1], flush=True)
        del tr
    for name, table in (("budget", ledgers), ("transitions", edges), ("receipts", receipts)):
        box.write_table(out / (stem + name + ".tsv"), table)
    net = ref.rm36e_rates(box.box_rates(), box.INITIAL, box.SIDE)
    means, _ = ref.solve(box.INITIAL, box.SIDE, [0, *box.POINTS], net)
    gates: list[Row] = []
    panels = range(0, 12 if law == 34 else draws, 4)
    for a, z in [*((i, i + 4) for i in panels), (0, 8)]:
        for t in box.POINTS:
            sample = [r for r in ledgers if r["tick"] == t and a <= r["draw"] < z]
            missing = last_prefix and z == 12 and t == mp.END
            stop_draw = min(z, draws) if law == 34 else z - int(missing)
            check([r["draw"] for r in sample] == list(range(a, stop_draw)), "panel")
            if law == 34 and len(sample) != z - a:
                expected = means[t]["NO"] * (z - a)
                lo, hi = ref.band(expected)
                gate: dict[str, object] = dict(
                    draws=len(sample), observed=sum(r["NO"] for r in sample) if sample else "-", expected=expected,
                    band="Poisson95" if expected < 10 else "factor2", lo=lo, hi=hi, status="INCOMPLETE"
                )
            elif missing:
                # Keep the registered four-box band. No imputed fourth draw.
                expected = means[t]["NO"] * 4
                lo, hi = ref.band(expected)
                gate = dict(
                    draws=3, observed=sum(r["NO"] for r in sample), expected=expected, band="factor2",
                    lo=lo, hi=hi, status="INCOMPLETE"
                )
            else:
                gate = ref.pooled_gate(means[t]["NO"], [r["NO"] for r in sample])
            sums = {k: sum(r[k] for r in sample) for k in ledgers[0] if k not in ("law", "draw", "tick")}
            if not sample:
                sums = dict.fromkeys(sums, "-")
            line = dict(
                law=law,
                panel=f"{a}-{z - 1}",
                tick=t,
                primary=int(law in (30, 33, 34) and z - a == 4 and t == mp.END),
                **gate,
                **sums,
            )
            gates.append(line)
            if t == mp.END:
                print(line)
    box.write_table(out / (stem + "panels.tsv"), gates)


EXPOSURE = "961b1034234a2ba88ec24213d61cb21ce866f066ab78d4935f59ec9baca00c74"


def integral(values: list[float], step: int, tick: int, cumulative: list[float]) -> float:
    """Primitive of a linearly interpolated census on a regular grid."""
    i, rem = divmod(tick, step)
    if not rem:
        return cumulative[i]
    return cumulative[i] + rem * (values[i] + 0.5 * (values[i + 1] - values[i]) * rem / step)


def observed(path: Path) -> list[tuple[int, int, int]]:
    """Independent degree-count reconstruction of free N and isolated OH."""
    sp = src.SP
    nitrogen = tuple(i for i, s in enumerate(sp) if s == air.N)
    records: list[tuple[int, int, int]] = []
    with path.open() as stream:
        for line in stream:
            t, edges = json.loads(line)
            degree = [0] * len(sp)
            for a, z in edges:
                degree[a] += 1
                degree[z] += 1
            n = sum(not degree[i] for i in nitrogen)
            oh = sum(degree[a] == degree[z] == 1 and sp[a] + sp[z] == 1 for a, z in edges)
            if not records or records[-1][1:] != (n, oh):
                records.append((t, n, oh))
    check(records[0][0] == 0 and records[-1][0] <= mp.END, "exposure time")
    if records[-1][0] != mp.END:
        records.append((mp.END, 0, 0))
    return records


def explain(path: Path, out: Path) -> None:
    """Descriptive decomposition only. Read completed controls and candidate tables."""
    check(src.digest(src.ROOT / (STEM + "exposure_REGISTRATION.md")) == EXPOSURE, "exposure pin")
    box.freeze_e()
    box.freeze_g()
    check(src.digest(src.ROOT / (STEM + "budget_REGISTRATION.md")) == BUDGET, "budget pin")
    net = ref.rm36e_rates(box.box_rates(), box.INITIAL, box.SIDE)
    ticks = list(range(0, mp.END + 1, 32))
    y, flows = ref.solve(box.INITIAL, box.SIDE, ticks, net)
    (idx,) = (i for i, r in enumerate(net) if r.reactants == ("N", "OH"))
    target = flows[mp.END][idx]
    factor = rate("OH") * mp.DT * 1e9 / box.SIDE**3
    grids: dict[tuple[str, int], tuple[list[float], list[float]]] = {}
    for step in (32, 64):
        for name in ("N", "OH"):
            values = [y[t][name] for t in ticks if t % step == 0]
            cumulative = [0.0]
            for a, z in zip(values[:-1], values[1:], strict=True):
                cumulative.append(cumulative[-1] + (a + z) * step / 2)
            grids[name, step] = values, cumulative
    results: list[Row] = []
    for law, draws in ((25, 8), (30, 12)):
        prefix = STEM + str(law)
        measured = src.read(out / (prefix + "_budget.tsv"))
        transitions = src.read(out / (prefix + "_transitions.tsv"))
        receipts = src.read(out / (prefix + "_receipts.tsv"))
        for d in range(draws):
            links = path / f"law{law}_{d}/links.jsonl"
            check(src.digest(links) == receipts[d]["links_sha256"], "exposure graph hash")
            data = observed(links)
            phases = sum((z[0] - t) * n * oh for (t, n, oh), z in zip(data[:-1], data[1:], strict=True))
            (expected,) = (r for r in measured if int(r["draw"]) == d and int(r["tick"]) == mp.END)
            check(phases == int(expected["ph_OH"]), "independent exposure")
            actual = phases * factor
            counts: Counter[int] = Counter()
            marks = mixed.marks(src.SP, 363233 + 1000 * d, box.TEMP)
            for r in transitions:
                if int(r["draw"]) == d and r["route"] == "N+N2" and r["strict"] == "1":
                    (free,) = (int(s[1:]) for s in r["source"].split("|") if "," not in s)
                    third = int(r["third"])
                    counts[int(marks[third] != 6) - int(marks[free] != 6)] += 1
            row = dict(law=law, draw=d, reference=target, actual=actual, gain=counts[1], loss=counts[-1], tie=counts[0])
            for step in (32, 64):
                crossed: list[float] = []
                for name, column in (("OH", 1), ("N", 2)):
                    values, cumulative = grids[name, step]
                    primitive = [integral(values, step, t, cumulative) for t, _, _ in data]
                    crossed.append(
                        factor
                        * math.fsum(v[column] * (primitive[i + 1] - primitive[i]) for i, v in enumerate(data[:-1]))
                    )
                u, v0 = crossed
                row[f"observed_N_{step}"] = u
                row[f"observed_OH_{step}"] = v0
                row[f"delta_N_{step}"] = (u - target + actual - v0) / 2
                row[f"delta_OH_{step}"] = (v0 - target + actual - u) / 2
            results.append(row)
        for a in range(0, draws, 4):
            panel = [v for v in results if v["law"] == law and a <= v["draw"] < a + 4]
            print(law, a, {k: sum(r[k] for r in panel) for k in row if k not in ("law", "draw")}, flush=True)
    box.write_table(out / (STEM + "exposure.tsv"), results)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode", choices=("beam", "score", "control", "candidate", "validate", "explain", "recombination", "three-body")
    )
    parser.add_argument("path", type=Path)
    parser.add_argument("--out", type=Path, default=src.ROOT)
    parser.add_argument("--stream", type=int, choices=range(len(PLAN)), default=0)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--last-prefix", action="store_true", help="RM-55 draw 11 through the second read only")
    args = parser.parse_args()
    check(not args.last_prefix or args.mode == "recombination", "RM-55 prefix")
    freeze()
    if args.mode == "beam":
        beam(args.path, args.stream, args.workers)
    elif args.mode == "three-body":
        draws = [d for d in range(12) if (args.path / f"law34_{d}/metadata.json").is_file()]
        check(bool(draws) and draws == list(range(len(draws))), "need nonempty contiguous completed draws")
        analyze(args.path, args.out, 34, len(draws))
    elif args.mode == "recombination":
        analyze(args.path, args.out, 33, 12, last_prefix=args.last_prefix)
    elif args.mode == "explain":
        explain(args.path, args.out)
    elif args.mode in ("control", "candidate"):
        analyze(args.path, args.out, 25 if args.mode == "control" else 30, 8 if args.mode == "control" else 12)
    elif args.mode == "validate":
        box.freeze_g()
        row = summarize(args.path, 5)
        box.write_table(args.out / (STEM + "validation.tsv"), [row])
        print(row)
    else:
        rows = [summarize(args.path, j) for j in range(5)]
        box.write_table(args.out / (STEM + "qct.tsv"), rows)
        for r in rows:
            print(r)


if __name__ == "__main__":
    main()
