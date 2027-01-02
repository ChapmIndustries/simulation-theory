"""RM-36f. Read-only law-25 measurements. See runs/2027-01-01_rm36f.md."""

from __future__ import annotations

import argparse
import math
import multiprocessing
import random
import time
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import Any

from simtheory import mixed_box_core as box, mixed_sources_core as src
from simtheory import mixed_paths as mp, mixed_reference as ref, qct
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import DT_FS, activated_oxidation as ao, mixed, nitrogen as air

NATIVE = Path(__file__).with_name("_rm36.so")
PIN = "ba3c07363e2696b8f31e54a4c7f00c9bec5327ba242f35b9305038da89eb5869"
STEM = "2027-01-01_rm36f_"
RADIUS = 3.6
INCIDENT = (2, 0, 1, 0, 1, 2)
LIMITS = (0.0, 0.0, 0.0, 2.18, 1.47, 0.0)
SIZES = (8192, 2048, 2048, 32768, 81920, 8192)
SUPPLEMENT = "cc9c1de7c399ed501ff1eba1bbe2741d87bdf35cbac7e54de6071bdf9ffb9a66"
NO_DEPTH = float(air.PARAM[4][0])
Q, MASS, KT = b.Q, box.MASS, box.KT
Row = dict[str, Any]
Key = tuple[int, ...]
check = src.check


def freeze() -> None:
    path = src.ROOT / (STEM + "REGISTRATION.md")
    from hashlib import sha256

    check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == PIN, "RM-36f registration")
    path = src.ROOT / (STEM + "address_REGISTRATION.md")
    check(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == SUPPLEMENT, "address supplement")


def survival(x: float) -> float:
    """Gamma(7/2,1) upper tail via recurrence from the Gaussian."""
    if x <= 0:
        return 1.0
    return math.erfc(math.sqrt(x)) + 2 * math.sqrt(x / math.pi) * math.exp(-x) * (1 + 2 * x / 3 + 4 * x * x / 15)


def radial_gap(radius: int) -> float:
    rep, att, _, _ = air.radial(4, radius)
    return (rep - att) / air.F + NO_DEPTH


def mass(limit: float, m: int) -> float:
    """Midpoint quadrature over physical radius on the inner NO branch."""
    base, tail = 0.0, 0.0
    for i in range(m):
        r = 1.5 * (i + 0.5) / m
        gap = radial_gap(round(Q * r))
        w = r * r * math.exp(-gap / KT)
        base += w
        tail += w * survival((limit - gap) / KT)
    return tail / base


def direction(rng: random.Random, r: float) -> tuple[float, float, float]:
    z, phi = rng.uniform(-1, 1), math.tau * rng.random()
    rho = r * math.sqrt(1 - z * z)
    return rho * math.cos(phi), rho * math.sin(phi), r * z


def draw_energy(rng: random.Random, limit: float) -> tuple[b.Vector, float, float, float]:
    # For V>=0, exp(-V/kT) S((L-V)/kT) is maximal at 0 (hazard <= 1).
    # Allow 1 micro-eV for interpolation below the analytic minimum.
    envelope = math.exp(1e-6 / KT) * survival(limit / KT)
    while True:
        u = sub.vector(*(round(c) for c in direction(rng, 1.5 * Q * rng.random() ** (1 / 3))))
        sq = b.dot(u, u)
        if not 0 < 4 * sq < 9 * Q * Q:
            continue
        gap = radial_gap(math.isqrt(sq))
        minimum = max(0.0, (limit - gap) / KT)
        prob = math.exp(-gap / KT) * survival(minimum) / envelope
        check(0 <= prob <= 1, "tail envelope")
        if rng.random() < prob:
            break
    target = (1 - rng.random()) * survival(minimum)
    lo, hi = minimum, 128.0
    check(survival(hi) < target, "quantile range")
    for _ in range(55):
        mid = (lo + hi) / 2
        if survival(mid) > target:
            lo = mid
        else:
            hi = mid
    total = KT * hi
    beam = total * rng.betavariate(2, 1.5)
    return u, gap, beam, total - beam


def mu(s: int) -> float:
    a, z = MASS[s], MASS[1] + MASS[2]
    return a * z / (1024 * (a + z))


def launch(j: int, i: int) -> tuple[ao.FluxFrame, Row]:
    address = 360600000000000000 + j * 100000000 + i
    rng = random.Random(address)
    s = INCIDENT[j]
    sp = (s, 2, 1)
    for a in range(256):
        seed = 512 * (address % 2**54) + 2 * a if j == 5 else 256 * (address % 2**55) + a
        marks = ao.flux_marks(sp, seed, 2000)
        if marks[1] in (2, 4):
            break
    else:
        raise ValueError("mark address")
    impact = RADIUS * math.sqrt(rng.random())
    phi = math.tau * rng.random()
    mid = box.VAC // 2
    atom = (
        mid - round(Q * math.sqrt(RADIUS**2 - impact**2)),
        mid + round(Q * impact * math.cos(phi)),
        mid + round(Q * impact * math.sin(phi)),
    )
    u, gap, ev, internal = draw_energy(rng, LIMITS[j])
    n, o = MASS[2], MASS[1]
    oxygen = sub.vector(*(mid - b.nearest(n * v, n + o) for v in u))
    nitrogen = box.add(oxygen, u)
    unit = 16 * Q * DT_FS
    p = math.sqrt(2 * ev * mu(s) / qct.AMU)
    p0 = (round(1024 * unit * p), 0, 0)
    relative = direction(rng, math.sqrt(2 * internal * (n * o / (1024 * (n + o))) / qct.AMU))
    p1 = sub.vector(*(round(unit * 1024 * (v - (p * n / (n + o) if k == 0 else 0))) for k, v in enumerate(relative)))
    p2 = sub.vector(*(-v - w for v, w in zip(p0, p1, strict=True)))
    f = ao.FluxFrame(box.VAC, sp, (atom, nitrogen, oxygen), (p0, p1, p2), seed=seed)
    ev0 = f.forces()
    check(f.momentum() == b.ZERO and ev0.bonds == ((1, 2),), "launch")
    check(not any(i0 == 0 for i0, _ in mixed.neighbours(f.box, f.x)), "cross force")
    f = replace(f, p=b.plus(f.p, ev0.kick, -1))
    A = gap + internal + ev
    error = box.energy(f, ev0) / box.DEN + NO_DEPTH - A
    check(A >= LIMITS[j] - 1e-12 and abs(error) < 0.01, "incident energy")
    return f, dict(
        stream=j,
        i=i,
        address=address,
        seed=seed,
        X=mp.SYMBOLS[s],
        projectile=marks[0],
        mark=marks[1],
        b_A=impact,
        E=ev,
        K=internal,
        V=gap,
        A=A,
        offset=error,
        start=f.root(),
    )


def fate(s: int, edge: b.Edge) -> str:
    if edge == (1, 2):
        return "return"
    if edge == ((0, 1) if s == 2 else (0, 2)):
        return "product"
    return "NH+O" if s == 0 else "swap"


def shot(job: tuple[int, int]) -> tuple[float, Row]:
    start = time.process_time()
    f: mixed.Frame
    f, row = launch(*job)
    origin = box.energy(f, f.forces())
    defect = peak = 0
    cutoff = 8 * math.ceil(5000 / (8 * qct.DT))
    status = "open"
    ever = False
    while f.tick < cutoff:
        f, ev, wire, stat = box.advance(NATIVE, f, min(box.PERIOD, cutoff - f.tick), vacuum=True)
        _, defect, part = box.audit(wire, origin - defect, 0, defect, origin, partial=True)
        peak = max(peak, part)
        graphs = box.graphs(NATIVE)
        check(graphs[-1][1] == ev.bonds, "endpoint bonds")
        ever |= any(len(g) == 1 and fate(f.species[0], g[0]) == "product" for _, g in graphs)
        if len(ev.bonds) == 1 and box.outgoing(f, ev.bonds[0], RADIUS):
            status = fate(f.species[0], ev.bonds[0])
            break
        if stat[-1]:
            status = "guard"
            break
    check(10 * peak <= box.DEN, "drift")
    row.update(tick=f.tick, graph=int(ever), status=status, peak=peak / box.DEN, end=f.root())
    return time.process_time() - start, row


def campaign(raw: Path, workers: int, stage: str, cap: float) -> None:
    """Persist complete, ordered batches without putting large raw files in git."""
    check(1 <= workers <= 9 and 0 < cap <= 8800, "budget")
    raw.mkdir(exist_ok=True, parents=True)
    box.library(NATIVE)
    tail = stage == "tail"
    plan = [3, 4, 4, 3, 4, 4, 4] * 8 if tail else [5] * 4 if stage == "corrected" else [0] * 4 + [1, 2]
    numbers: Counter[int] = Counter()
    cpu = 0.0
    last = 0.0
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        for j in plan:
            if (
                tail
                and numbers[3]
                and numbers[4]
                and cpu + 1.15 * max(cpu / (numbers[3] + numbers[4]) * 2048, last) >= cap
            ):
                print("budget stop")
                break
            i = numbers[j]
            batch = raw / f"s{j}_{i:06d}.tsv"
            check(not batch.exists(), "existing batch")
            rows: list[Row] = []
            last = 0.0
            for elapsed, row in pool.imap(shot, ((j, k) for k in range(i, i + 2048)), chunksize=8):
                last += elapsed
                rows.append(row)
            cpu += last
            numbers[j] += len(rows)
            check(numbers[j] <= SIZES[j] and cpu < cap, "campaign budget")
            box.write_table(batch, rows)
            print(j, numbers[j], round(cpu, 3), src.digest(batch), flush=True)


def target(s: int) -> float:
    t = 2000.0
    if s == 2:
        return 3.5e-11
    forward = 1.8e-10 * t ** (-0.2) if s == 0 else 9.7e-15 * t**1.01 * math.exp(-3120 / t)
    return forward * math.exp(-(183716 if s == 0 else 159727) / (8.31446261815324 * t))


def save(folder: Path, label: str, rows: list[Row]) -> None:
    path = folder / (STEM + label + ".tsv")
    box.write_table(path, rows)
    print(path.name, len(rows), path.stat().st_size, src.digest(path))


def score(raw: Path, out: Path) -> None:
    summary: list[Row] = []
    batches: list[Row] = []
    marks: list[Row] = []
    diagnostics: list[Row] = []
    conflict: set[int] = set()
    for j, s in enumerate(INCIDENT):
        low = mass(LIMITS[j], 16384)
        probability = mass(LIMITS[j], 32768)
        check(math.isclose(low, probability, rel_tol=1e-7), "tail normalization")
        n = graph = 0
        peak = offset = 0.0
        outcomes: Counter[str] = Counter()
        by_mark: dict[tuple[str, str], Counter[str]] = {}
        attempts: dict[bool, Counter[str]] = {True: Counter(), False: Counter()}
        sum_e = sum_k = 0.0
        above = 0
        name = mp.SYMBOLS[s] + "+NO"
        for path in sorted(raw.glob(f"s{j}_*.tsv")):
            rows = src.read(path)
            check(len(rows) == 2048 and path.name == f"s{j}_{n:06d}.tsv", "batch missing")
            hit = 0
            for r in rows:
                check((int(r["stream"]), int(r["i"]), r["X"]) == (j, n, mp.SYMBOLS[s]), "order")
                check(r["mark"] in ("2", "4") and float(r["A"]) >= LIMITS[j] - 1e-12, "bad launch")
                n += 1
                peak = max(peak, float(r["peak"]))
                offset = max(offset, abs(float(r["offset"])))
                status = r["status"]
                sum_e += float(r["E"])
                sum_k += float(r["K"])
                if j in (1, 2):
                    above += int(float(r["A"]) >= LIMITS[j + 2])
                if j in (0, 5):
                    addr, seed = int(r["address"]), int(r["seed"])
                    offset0 = seed - (512 * (addr % 2**54) if j == 5 else 256 * (addr % 2**55))
                    check(0 <= offset0 < (512 if j == 5 else 256), "address range")
                    check(j != 5 or offset0 % 2 == 0, "address parity")
                    check(j != 0 or not offset0 or r["projectile"] == "6", "retry control")
                    group = attempts[offset0 == 0]
                    group["n"] += 1
                    group["closed"] += int(r["projectile"] == "6")
                    group["product"] += int(status == "product")
                check(status in ("return", "product", "swap", "NH+O", "open", "guard"), "status")
                if status == "product":
                    hit += 1
                    check(r["graph"] == "1", "missing product graph")
                    if j in (1, 2) and float(r["A"]) < LIMITS[j + 2]:
                        conflict.add(s)
                outcomes[status] += 1
                graph += int(r["graph"])
                by_mark.setdefault((r["mark"], r["projectile"]), Counter())[status] += 1
            batches.append(dict(batch=path.name, count=len(rows), hit=hit, sha256=src.digest(path)))
        check(0 < n <= SIZES[j] and (j in (3, 4) or n == SIZES[j]), "campaign extent")
        if peak > 0.01:
            conflict.add(s)
        hits = outcomes["product"]
        unresolved = outcomes["open"] + outcomes["guard"]
        flux = math.pi * RADIUS**2 * math.sqrt(8 * KT / (math.pi * qct.AMU * mu(s))) * 1e-9
        scale = probability * flux
        goal = target(s)
        for first, subcount in attempts.items():
            if subcount:
                size = subcount["n"]
                h = subcount["product"]
                low_a, high_a = box.interval(h, size)
                diagnostics.append(
                    dict(
                        stream=j,
                        first_attempt=int(first),
                        N=size,
                        closed=subcount["closed"],
                        hits=h,
                        ratio=flux * h / size / goal,
                        lo=low_a * flux / goal,
                        hi=high_a * flux / goal,
                    )
                )
        k = scale * hits / n
        lo, hi = (scale * x for x in box.interval(hits, n))
        upper = scale * box.interval(hits + unresolved, n)[1]
        summary.append(
            dict(
                stream=j,
                channel=name,
                N=n,
                mean_E_kT=sum_e / n / KT,
                mean_K_kT=sum_k / n / KT,
                above_cut=above if j in (1, 2) else "-",
                graph=graph,
                product=hits,
                returned=outcomes["return"],
                swap=outcomes["swap"],
                NH_O=outcomes["NH+O"],
                guard=outcomes["guard"],
                open=outcomes["open"],
                peak_eV=peak,
                max_offset=offset,
                cut=LIMITS[j],
                probability=probability,
                mesh_diff=abs(low - probability),
                flux=flux,
                k=k,
                lo95=lo,
                hi95=hi,
                ref=goal,
                ratio=k / goal,
                ratio_lo=lo / goal,
                ratio_hi=hi / goal,
                all_credit_ratio=scale * (hits + unresolved) / n / goal,
                all_credit_hi=upper / goal,
                gate="PASS" if 1 / 3 <= k / goal <= 3 else "FAIL",
                flag="high" if lo > 3 * goal else "low" if upper < goal / 3 else "none",
            )
        )
        for (a, x), ct in sorted(by_mark.items()):
            marks.append(
                dict(
                    stream=j,
                    channel=name,
                    target_N=a,
                    projectile_N=x,
                    N=ct.total(),
                    hits=ct["product"],
                    swaps=ct["swap"],
                    returned=ct["return"],
                    unresolved=ct["open"] + ct["guard"],
                    NH_O=ct["NH+O"],
                    conditional_ratio=scale * ct["product"] / ct.total() / goal,
                )
            )
    for j, r0 in enumerate(summary):
        r0["primary"] = int(j == 5 or (j in (1, 2) if INCIDENT[j] in conflict else j in (3, 4)))
        print(r0)
    check(sum(r0["primary"] for r0 in summary) == 3, "primary outcomes")
    save(out, "qct", summary)
    save(out, "batches", batches)
    save(out, "marks", marks)
    save(out, "address", diagnostics)


FORWARD = ("N+OH", "N+O2", "N+O", "O+N2", "swap-in", "other-in")
REVERSE = {"O+N2": "N+NO", "N+OH": "H+NO", "N+O2": "O+NO"}
LOSSES = ("N+NO", "H+NO", "O+NO", "free", "swap-out", "other-out", "censored", "unresolved")
RECEIPTS = "9fc7b432d91e8d26946068a2302023d9504a10c12dc61afa1e228877c763a95c"
RATES = "2af6bcde77d62d2c352a4dd488094121ed08e48950a7628898532096edb2407b"
PAIRS = "a7bf10b32a2ec27324f0ebaa360a616a508061695d80e2b656d3a31a3a44f331"


def partition(g: mp.Graph, key: Key) -> tuple[Key, ...]:
    return tuple(sorted({src.group(g, k) for k in key}))


def replacement(sp: Key, groups: tuple[Key, ...], key: Key) -> bool:
    return any(len(c) == 2 and set(c) != set(key) and {sp[z] for z in c} == {1, 2} for c in groups)


def spans_for(trace: mp.Trace, start: int, stop: int, key: Key, residence: int = 5) -> list[tuple[int, int, mp.Graph]]:
    """All fixed partitions lasting the requested time in [start,stop)."""
    if stop <= start:
        return []
    i = trace.at(start)
    out: list[tuple[int, int, mp.Graph]] = []
    need = math.ceil(residence / mp.DT)
    while start < stop:
        g = trace.g[i]
        groups = partition(g, key)
        i += 1
        while i < len(trace.t) and trace.t[i] < stop and partition(trace.g[i], key) == groups:
            i += 1
        end = min(stop, trace.t[i]) if i < len(trace.t) else stop
        if end - start >= need:
            out.append((start, end, g))
        start = end
    return out


def histories(
    trace: mp.Trace, start: int, stop: int, key: Key, residence: int = 5
) -> list[tuple[int, int, str, int, str]]:
    out: list[tuple[int, int, str, int, str]] = []
    for a, end, g in spans_for(trace, start, stop, key, residence):
        pair = src.reactants(trace.sp, g, key)
        if pair:
            label = REVERSE[pair.route]
        elif all(not g[k] for k in key):
            label = "free"
        elif replacement(trace.sp, partition(g, key), key):
            label = "swap-out"
        else:
            label = "other-out"
        out.append((a, end, label, pair.rest[0] if pair else -1, src.before(trace.sp, g, key)))
    return out


def outcome(trace: mp.Trace, e: src.Spell, next_tick: int, residence: int = 5) -> Row:
    key, t = e.key, e.exit
    info: Row = dict(
        match="live",
        after="-",
        until=-1,
        begin=-1,
        last_excl=-1,
        incoming=-1,
        free_before=-1,
        outside=-1,
        strict_out=0,
        qualifying="-",
    )
    if t > mp.END:
        return info
    stop = min(t + mp.LOOK, next_tick, mp.END)
    info.update(after=src.before(trace.sp, trace.g[trace.at(t)], key), until=stop)
    spans = histories(trace, t, stop, key, residence)
    if not spans:
        info["match"] = "censored" if stop == mp.END and stop < t + mp.LOOK else "unresolved"
        return info
    # Prefer named binary channels. Then explicit free pairs, then swaps.
    rank = {"free": 1, "swap-out": 2, "other-out": 3}
    first, last, label, third, _ = min(spans, key=lambda r: rank.get(r[2], 0))
    info.update(
        match=label,
        begin=first,
        last_excl=last,
        incoming=third,
        qualifying=";".join(f"{a}-{z}/{r}/{s}" for a, z, r, _, s in spans),
    )
    if third >= 0:
        ids = {*key, third}
        free = not trace.g[trace.at(t - 1)][third]
        outside = any(v not in ids for g in trace.g[trace.at(t) : trace.at(first)] for u in ids for v in g[u])
        info.update(free_before=int(free), outside=int(outside), strict_out=int(free and not outside))
    return info


def events(trace: mp.Trace, d: int, marks: Key) -> list[Row]:
    spells = [s for s in src.spells(trace, d) if s.product == "NO"]
    if d < 4:
        prior = [
            r for r in src.read(src.ROOT / (src.OUT + "events.tsv")) if r["product"] == "NO" and int(r["draw"]) == d
        ]
        check([{k: str(v) for k, v in e.row(trace.sp).items()} for e in spells] == prior, "old NO spells")
    following: dict[Key, src.Spell] = {}
    rows: list[Row] = []
    for e in reversed(spells):
        nxt = following.get(e.key)
        following[e.key] = e
        next_tick = nxt.tick if nxt else mp.END + 1
        info = outcome(trace, e, next_tick)
        loss = "gap" if nxt and e.episode == nxt.episode else info["match"]
        row = e.row(trace.sp)
        marks_n = marks[e.key[0]]
        check(marks_n in (2, 4), "closed N made NO")
        row.update(
            N_mark=marks_n,
            entry="new" if e.tick == e.episode else "return",
            next_tick=next_tick,
            exit_kind=loss,
            **info,
        )
        for fs in (1, 10):
            row[f"match{fs}"] = outcome(trace, e, next_tick, fs)["match"]
        rows.append(row)
    rows.reverse()
    labels: dict[tuple[str, int], str] = {}
    for r in rows:
        ident = r["ids"], r["episode"]
        if r["entry"] == "new":
            label = r["route"]
            if label == "other":
                label = "N+O" if r["free_N_O"] else "other-in"
                n, o = (int(v[1:]) for v in r["ids"].split(","))
                prior_spans = histories(trace, max(0, r["tick"] - mp.LOOK), r["tick"], (n, o))
                if label == "other-in" and any(p[2] == "swap-out" for p in prior_spans):
                    label = "swap-in"
            labels[ident] = label
        r["source"] = labels[ident]
    return rows


def nitrogen_state(trace: mp.Trace, i: int, u: int) -> tuple[str, Key]:
    group = src.group(trace.g[i], u)
    if len(group) == 1:
        return "free", group
    if len(group) == 2:
        v = next(x for x in group if x != u)
        return ("NH", "NO", "N2", "NC")[trace.sp[v]], group
    return "larger", group


def nitrogen(trace: mp.Trace, d: int, marks: Key) -> tuple[list[Row], list[Row]]:
    """Track component residence by atom, including nitrogen initially in N2."""
    history: list[Row] = []
    census: list[Row] = []
    for u in trace.nitrogen:
        name, group = nitrogen_state(trace, 0, u)
        first = name
        from_t = 0
        prev = "initial"
        for i in range(1, len(trace.t) + 1):
            end = trace.t[i] if i < len(trace.t) else mp.END + 1
            new, part = nitrogen_state(trace, i, u) if i < len(trace.t) else ("end", ())
            if group != part:
                if name == "free" or prev == "free":
                    history.append(
                        dict(
                            draw=d,
                            N=u,
                            mark=marks[u],
                            initial=first,
                            start=from_t,
                            exit_excl=end,
                            observed_fs=(min(mp.END, end) - from_t) * mp.DT,
                            prior=prev,
                            state=name,
                            ids=src.atom_names(trace.sp, group),
                            after=new,
                            after_ids=src.atom_names(trace.sp, part),
                        )
                    )
                prev, name, group, from_t = name, new, part, end
        for t in box.POINTS:
            name, group = nitrogen_state(trace, trace.at(t), u)
            census.append(
                dict(draw=d, tick=t, N=u, mark=marks[u], initial=first, state=name, ids=src.atom_names(trace.sp, group))
            )
    return history, census


def exposures(trace: mp.Trace, marks: Key, net: tuple[ref.Rate, ...]) -> dict[int, Counter[str]]:
    """All vs binding-mark free N, as a diagnostic on the same histories."""
    counts = {t: Counter[str]() for t in box.POINTS}
    for i, tick in enumerate(trace.t):
        stop = trace.t[i + 1] if i + 1 < len(trace.t) else mp.END
        g = trace.g[i]
        amounts = src.populations(trace.sp, g)
        amounts["NO"] = sum(len(key) == 2 for key in src.keys(trace, i))
        amounts["H"] = sum(s == 0 and not g[k] for k, s in enumerate(trace.sp))
        capable = sum(not g[u] and marks[u] != 6 for u in trace.nitrogen)
        for t in box.POINTS:
            dt = min(stop, t) - tick
            if dt <= 0:
                continue
            for term in net:
                a, z = term.reactants
                name = a + "+" + z
                counts[t][name] += dt * amounts[a] * amounts[z]
                if name in ("N+OH", "N+O2", "N+O"):
                    counts[t]["active_" + name] += dt * capable * amounts[z]
            for x in ("H", "O"):
                counts[t][x + "+NO"] += dt * amounts[x] * amounts["NO"]
    return counts


def accounting(rows: list[Row], t: int) -> Counter[str]:
    """Gross starts/ends, temporary gaps and graph occupancy at one snapshot."""
    result: Counter[str] = Counter()
    for e in rows:
        if e["tick"] > t:
            continue
        result["entries"] += 1
        result["raw_" + e["source"]] += 1
        result["first_" + e["source"]] += int(e["first"] == e["tick"])
        if e["entry"] == "new":
            result[e["source"]] += 1
            result["strict_" + e["source"]] += e["strict"]
        else:
            result["returns"] += 1
        if e["exit_excl"] <= t:
            result["exits"] += 1
            result[e["exit_kind"]] += 1
            result["strict_" + e["exit_kind"]] += e["strict_out"]
        else:
            result["live_" + e["source"]] += 1
            result["live"] += 1
    result["in_gap"] = result["gap"] - result["returns"]
    check(result["in_gap"] >= 0, "unmatched return")
    net = sum(result[k] for k in FORWARD) - sum(result[k] for k in LOSSES) - result["in_gap"]
    check(net == result["live"] == result["entries"] - result["exits"], "NO conservation")
    return result


def n2_inventory(trace: mp.Trace, d: int) -> list[Row]:
    """Exploratory. Trace final N2 pairs back to first graph formation, by atom ID."""
    rows: list[Row] = []
    last = trace.g[-1]
    for u in trace.nitrogen:
        part = src.group(last, u)
        if len(part) != 2 or part[0] != u or trace.sp[part[1]] != 2:
            continue
        v = part[1]
        ages = [i for i, g in enumerate(trace.g) if g[u] == (v,) and g[v] == (u,)]
        i = ages[0]
        t = trace.t[i]
        old = spans_for(trace, max(0, t - mp.LOOK), t, part)
        label = "initial" if i == 0 else "unknown"
        evidence = "-"
        # Most recent fixed disjoint partition.
        for a, z, g0 in reversed(old):
            if len(partition(g0, part)) == 2:
                names = sorted(nitrogen_state(trace, trace.at(a), k)[0] for k in part)
                label = "+".join(names)
                evidence = f"{a}-{z}/{src.before(trace.sp, g0, part)}"
                break
        rows.append(
            dict(
                draw=d,
                N1=u,
                N2=v,
                first=t,
                first_fs=t * mp.DT,
                initial_free=int(not trace.g[0][u]) + int(not trace.g[0][v]),
                prior=src.before(trace.sp, trace.g[i - 1], part) if i else "-",
                precursor=label,
                evidence=evidence,
                never_left=int(len(ages) == len(trace.t) - i),
            )
        )
    return rows


def endings(spells: list[Row]) -> list[Row]:
    """After scoring, identify repeated claims on an identical isolated outlet."""
    heads = {(r["draw"], r["ids"], r["tick"]): r for r in spells if r["entry"] == "new"}
    result: list[Row] = []
    for e in spells:
        label = e["exit_kind"]
        if label in ("live", "gap"):
            continue
        d = e["draw"]
        start = heads[d, e["ids"], e["episode"]]
        product = "-"
        if label in REVERSE.values():
            n, o = e["ids"].split(",")
            extra = label[0] + str(e["incoming"])
            if label == "N+NO":
                product = ",".join(sorted((n, extra))) + "|" + o
            else:
                product = n + "|" + ",".join(sorted((o, extra)))
        result.append(
            dict(
                draw=d,
                ids=e["ids"],
                source=e["source"],
                cofragment=start["rest"],
                start=e["episode"],
                last_entry=e["tick"],
                lost=e["exit_excl"],
                age_fs=(e["exit_excl"] - e["episode"]) * mp.DT,
                last_spell_fs=(e["exit_excl"] - e["tick"]) * mp.DT,
                match=label,
                strict=e["strict_out"],
                product=product,
                outlet_tick=e["begin"],
                outlet_fs=(e["last_excl"] - e["begin"]) * mp.DT,
                threshold1=e["match1"],
                threshold10=e["match10"],
                next_tick=e["next_tick"],
            )
        )
    multiplicity = Counter((r["draw"], r["product"], r["outlet_tick"]) for r in result if r["product"] != "-")
    for r in result:
        r["claims"] = multiplicity[r["draw"], r["product"], r["outlet_tick"]] if r["product"] != "-" else "-"
    return result


def paths(source: Path, out: Path) -> None:
    box.freeze_e()
    receipts = src.read(src.ROOT / (box.STEM_E + "receipts.tsv"), RECEIPTS)
    old = src.read(src.ROOT / (box.STEM_E + "rates.tsv"), RATES)
    saved = src.read(src.ROOT / (box.STEM_E + "exposure.tsv"), PAIRS)
    net = ref.rm36e_rates(box.box_rates())
    check(len(net) == len(old) == 17, "network")
    means, extents = ref.solve(box.INITIAL, box.SIDE, [0, *box.POINTS], net)
    idx = {"+".join(r.reactants): j for j, r in enumerate(net) if "NO" in r.products + r.reactants}
    check(set(idx) == {"N+OH", "N+O2", "N+O", "O+N2", "N+NO"}, "NO coverage")
    for t in box.POINTS:
        for k, r in enumerate(old):
            check(math.isclose(float(r[f"extent4_{t}"]), 4 * extents[t][k], rel_tol=1e-10), "frozen extent")
    pairdata: list[dict[int, Counter[str]]] = []
    checks: list[Row] = []
    spells: list[Row] = []
    states: list[Row] = []
    flows: list[Row] = []
    inventory: list[Row] = []
    draws: list[Row] = []
    for d in range(8):
        (rec,) = (r for r in receipts if r["law"] == "25" and int(r["draw"]) == d)
        folder, audit = src.authenticate(source, rec, d)
        trace = mp.read(folder / "links.jsonl", src.SP)
        marks = mixed.marks(trace.sp, int(rec["preparation"]), 2000)
        draw = events(trace, d, marks)
        spells.extend(draw)
        snapshots = src.read(folder / "census.tsv")
        check([int(v["tick"]) for v in snapshots] == list(range(0, mp.END + 1, 4096)), "snapshot times")
        for v in snapshots:
            t = int(v["tick"])
            ids = {e["ids"] for e in draw if e["tick"] <= t < e["exit_excl"]}
            truth = {src.atom_names(trace.sp, key) for key in src.keys(trace, trace.at(t)) if len(key) == 2}
            check(ids == truth and accounting(draw, t)["live"] == len(ids) == int(v["NO"]), "NO occupancy")
        pairdata.append(exposures(trace, marks, net))
        h, census = nitrogen(trace, d, marks)
        states.extend(census)
        flows.extend(h)
        retained = n2_inventory(trace, d)
        check(len(retained) == int(snapshots[-1]["N2"]), "final N2")
        inventory.extend(retained)
        checks.append(dict(**audit, snapshots=len(snapshots), graphs=len(trace.t), NO_entries=len(draw)))
        for t in box.POINTS:
            acc = accounting(draw, t)
            counts = Counter(e["state"] for e in census if e["tick"] == t)
            check(counts["NO"] == acc["live"] and counts.total() == 32, "N inventory")
            draws.append(
                dict(
                    draw=d,
                    tick=t,
                    **{k: acc[k] for k in (*FORWARD, *LOSSES, "entries", "exits", "gap", "returns", "in_gap", "live")},
                    **{"Natoms_" + k: counts[k] for k in ("N2", "NH", "NO", "NC", "larger", "free")},
                )
            )
        print("draw", d, len(snapshots), len(trace.t), len(draw), audit["peak_eV"], flush=True)
    routes: list[Row] = []
    sums: list[Row] = []
    for arm, start in (("replay25", 0), ("held25", 4)):
        chosen = [e for e in spells if start <= e["draw"] < start + 4]
        for t in box.POINTS:
            tally = accounting(chosen, t)
            modeled = conditioned = 0.0
            residual = 0.0
            pp = sum((v[t] for v in pairdata[start : start + 4]), Counter[str]())
            for name in (*FORWARD, *LOSSES, "in_gap"):
                sign = 1 if name in FORWARD else -1
                expected = exposed = 0.0
                scale = qct.DT * 1e9 / box.SIDE**3
                if name in idx:
                    j = idx[name]
                    expected = 4 * extents[t][j]
                    scale *= net[j].k
                    exposed = pp[name] * scale
                    (prior,) = (v for v in saved if v["arm"] == arm and int(v["tick"]) == t and v["reactants"] == name)
                    for k in range(4):
                        check(int(prior[f"box{k}"]) == pairdata[start + k][t][name], "historical exposure")
                    check(math.isclose(exposed, float(prior["conditioned"]), rel_tol=1e-10), "exposed source")
                modeled += sign * expected
                conditioned += sign * exposed
                diff = sign * (tally[name] - expected)
                residual += diff
                active = name in ("N+OH", "N+O2", "N+O")
                diagnostic: str | float = "-"
                if name in ("O+NO", "H+NO"):
                    diagnostic = pp[name] * scale * target(mp.SYMBOLS.index(name[0]))
                routes.append(
                    dict(
                        arm=arm,
                        tick=t,
                        route=name,
                        sign=sign,
                        modeled=int(name in idx),
                        entries=tally["raw_" + name],
                        first=tally["first_" + name],
                        live_by_source=tally["live_" + name],
                        count=tally[name],
                        strict=tally["strict_" + name],
                        extent4=expected,
                        pair_phases=pp[name],
                        conditioned=exposed,
                        gap_signed=diff,
                        exposure_part=sign * (exposed - expected),
                        remainder=sign * (tally[name] - exposed),
                        capable_phases=pp["active_" + name] if active else "-",
                        capable_with_same_k=pp["active_" + name] * scale if active else "-",
                        absent_lit_on_pairs=diagnostic,
                    )
                )
            check(math.isclose(modeled, 4 * means[t]["NO"], abs_tol=1e-9), "reference closure")
            check(math.isclose(residual, tally["live"] - modeled, abs_tol=1e-9), "residual closure")
            totals = dict(
                arm=arm,
                tick=t,
                **{k: tally[k] for k in ("entries", "exits", "gap", "returns", "in_gap")},
                births=sum(tally[k] for k in FORWARD),
                losses=sum(tally[k] for k in LOSSES),
                live=tally["live"],
                reference=modeled,
                conditioned=conditioned,
                gap_signed=residual,
                exposure_part=conditioned - modeled,
                remainder=tally["live"] - conditioned,
                N_ref=4 * means[t]["N"],
                N2_ref=4 * means[t]["N2"],
            )
            sums.append(totals)
            print(totals)
    for label, table in (
        ("receipts", checks),
        ("events", spells),
        ("endings", endings(spells)),
        ("draws", draws),
        ("routes", routes),
        ("balance", sums),
        ("nitrogen", states),
        ("free", flows),
        ("n2", inventory),
    ):
        save(out, label, table)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("ordinary", "corrected", "tail", "score", "paths"))
    parser.add_argument("source", type=Path)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--cap", type=float, default=8800.0)
    parser.add_argument("--out", type=Path, default=src.ROOT)
    args = parser.parse_args()
    freeze()
    if args.stage in ("ordinary", "corrected", "tail"):
        campaign(args.source, args.workers, args.stage, args.cap)
    elif args.stage == "score":
        score(args.source, args.out)
    else:
        paths(args.source, args.out)


if __name__ == "__main__":
    main()
