"""Registered thermal NO experiments. Geometry, clock and analysis are off ledger."""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import time
from dataclasses import dataclass, replace
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cache
from itertools import product
from pathlib import Path
from random import Random
from typing import Any

from simtheory import hot_air as h
from simtheory import qct
from simtheory import zeldovich_core as zc
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_saddle as law21
from simtheory.contracts.reactive_md import zeldovich_surfaces as law22

PIN = "4737b30f96c91cdacc92a681a30db57fa555102140b19fdf04ecc43558417d62"
RATES = "bb2f890151e9fba5ef79e36db70807f5f6a1699d729aacb799c0b924bb3a1b0e"
REG = Path("runs/2026-12-30_rm26_REGISTRATION.md")
TABLE = Path("runs/2026-12-30_rm24b_rates.tsv")
SIDE = 64 * b.Q
N2, O2, O = 790, 210, 240
STEPS = 8192
TICK = Fraction(str(qct.DT)) / 10**15
V = Fraction(64**3, 10**24)
TEMPS = (2500, 3000)
SP = (air.N,) * (2 * N2) + (b.O,) * (2 * O2 + O)
Record = dict[str, Any]


def require_pins() -> None:
    for path, pin in ((REG, PIN), (TABLE, RATES)):
        h.check(hashlib.sha256(path.read_bytes()).hexdigest() == pin, str(path))


def geometry(replica: int | None = None, ensemble_temp: int | None = None, *, rm33: bool = False) -> air.Frame:
    """Rejection on a periodic Cartesian grid. Axes from uniform integer balls."""
    kinds: tuple[int, ...]
    side, cells_per_axis = SIDE, 8
    if rm33:
        if replica not in GA_REPS or replica is None or ensemble_temp is None:
            raise ValueError("RM-33 arm")
        rng, sp = Random(eb_seed(ensemble_temp, replica) - 10000), GA_SP
        kinds = (5,) * 75 + (0,) * 8 + (2,) * 19 + (0,) * 4
        side, cells_per_axis = GA_SIDE * b.Q, 4
    elif ensemble_temp is not None:
        if replica is None:
            raise ValueError("missing replica")
        rng, sp = Random(eb_seed(ensemble_temp, replica) - 10000), EB_SP
        kinds = (0,) * EB_N + (2,) * EB_O2
    elif replica is None:
        rng, sp = Random(30261230), SP
        kinds = (5,) * N2 + (2,) * O2 + (0,) * O
    else:
        dd_seed(replica)
        rng, sp = Random(31260000 + replica), DD_SP
        kinds = (5,) * DD_N2 + (0,) * DD_N + (2,) * DD_O2 + (0,) * DD_O
    cells: dict[tuple[int, ...], list[tuple[b.Vector, int]]] = {}
    positions: list[b.Vector] = []
    width = side // cells_per_axis
    limits = (2 * b.Q, 3 * b.Q, 7 * b.Q // 2 if ensemble_temp is None else 29 * b.Q // 8)
    for kind in kinds:
        while True:
            x = (rng.randrange(side), rng.randrange(side), rng.randrange(side))
            key = tuple(v // width for v in x)
            near = product(*[[(u - 1) % cells_per_axis, u, (u + 1) % cells_per_axis] for u in key])
            if all(
                sum(((a - c + side // 2) % side - side // 2) ** 2 for a, c in zip(x, y, strict=True))
                > limits[2 if replica is None else int(bool(kind)) + int(bool(other))] ** 2
                for cell in near
                for y, other in cells.get(cell, ())
            ):
                cells.setdefault(key, []).append((x, kind))
                break
        if not kind:
            positions.append(x)
            continue
        if ensemble_temp is not None and not rm33:
            dx = h.oxygen_stretch(rng, ensemble_temp)
            for sign in (-1, 1):
                positions.append(
                    ((x[0] + sign * dx[0]) % side, (x[1] + sign * dx[1]) % side, (x[2] + sign * dx[2]) % side)
                )
            continue
        while True:
            d = tuple(rng.randrange(-b.Q, b.Q + 1) for _ in range(3))
            r2 = sum(u * u for u in d)
            if 0 < r2 <= b.Q * b.Q:
                break
        length = round(b.Q * Fraction(air.PARAM[kind][1]))
        r = math.isqrt(r2 << 64)
        axis = tuple(b.nearest(u * length * b.Q, 2 * r) for u in d)
        for sign in (-1, 1):
            positions.append(
                ((x[0] + sign * axis[0]) % side, (x[1] + sign * axis[1]) % side, (x[2] + sign * axis[2]) % side)
            )
    cls = law21.Frame if rm33 else air.Frame
    return cls(side, sp, tuple(positions), (b.ZERO,) * len(sp))


def forecast(temp: int, source: str, count: int, mean_n: Fraction) -> Record:
    with TABLE.open() as f:
        data = {
            r["case"]: Fraction(r[source])
            for r in csv.DictReader(f, delimiter="\t")
            if r["model"] == "entry" and int(r["T"]) == temp
        }
    a = data["6"] * O * N2 / V
    lam = data["7"] * O2 / V
    duration = TICK * STEPS
    ss = a / lam
    transient = -float(ss) * math.expm1(-float(lam * duration))
    late = -float(ss) * sum(math.expm1(-float(lam * TICK) * i) for i in range(STEPS // 2 + 1, STEPS + 1)) / (STEPS // 2)
    predicted = 2 * float(a * duration) - transient
    ratio = count / (duration * a)
    return dict(
        T=temp,
        source=source,
        k6=float(data["6"]),
        k7=float(data["7"]),
        initial_per_s=float(a),
        initial_per_cm3_s=float(a / V),
        expected_first=float(a * duration),
        expected_NO=predicted,
        observed_NO=count,
        measured_per_cm3_s=float(count / (duration * V)),
        ratio=float(ratio),
        window_ratio=count / predicted,
        decision=decision(ratio) if source == "k" else "comparison",
        tau_ps=float(10**12 / lam),
        Nss=float(ss),
        Nss_per_cm3=float(ss / V),
        expected_N=transient,
        expected_late_N=late,
        late_N=float(mean_n),
        late_N_per_cm3=float(mean_n / V),
        late_over_ss=float(mean_n / ss),
        p_zero=math.exp(-float(a * duration)),
        t95_ns=-math.log(0.05) * 1e9 / float(a),
        one_count_ratio=float(1 / (a * duration)),
    )


def decision(ratio: Fraction) -> str:
    return "PASS" if Fraction(1, 2) <= ratio <= 2 else "FAIL"


def temperature(kin: int, steps: int, atoms: int) -> float:
    return float(Fraction(2 * kin * bath.KB_DEN, 3 * air.DEN * steps * atoms * bath.KB_NUM))


def save(path: Path, rows: list[Record]) -> None:
    with path.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(
    temp: int,
    raw: Path,
    tape: Path | None = None,
    *,
    replica: int | None = None,
    monitor: Path | None = None,
    ensemble: bool = False,
) -> tuple[list[Record], list[Record], Record]:
    require_pins()
    if temp not in TEMPS or (replica is not None and not ensemble and temp != DD_TEMP):
        raise ValueError("registered targets only")
    t0 = time.process_time()
    if ensemble:
        if replica is None or tape is not None or monitor is None:
            raise ValueError("ensemble needs replica and monitor, uses no tape")
        seed, pin, steps, interval = eb_seed(temp, replica), EB_PIN, EB_STEPS, EB_STEPS // 8
        n2, o2, n, o = 0, EB_O2, EB_N, 0
    elif replica is None:
        seed, pin, steps, interval = 30260000 + temp, PIN, STEPS, 256
        n2, o2, n, o = N2, O2, 0, O
    else:
        seed, pin, steps, interval = dd_seed(replica), DD_PIN, DD_STEPS, 2048
        n2, o2, n, o = DD_N2, DD_O2, DD_N, DD_O
    rule = bath.SpeciesRadialLaw(seed, 4096, temp, temp)
    initial = geometry(replica, temp if ensemble else None)
    sp = initial.species
    cached = tape.read_bytes() if tape else None
    width = len(sp) * 24
    if cached is not None:
        expected = TAPES[temp] if replica is None else DD_TAPES[replica]
        h.check(len(cached) == width * (steps // 16) and hashlib.sha256(cached).hexdigest() == expected, "bath tape")
    engine = h.Engine(initial, temp, seed)
    snap = engine.run(0)
    observations = bytearray()
    if monitor is not None:
        h.check(not engine.observe(), "initial observer")
    h.check(snap.end[9:] == (0, n, 0, n, o), "entry census")
    chain = hashlib.sha256(
        h.DOMAIN + bytes.fromhex(pin) + bytes.fromhex(initial.root()) + h.canonical((temp, seed))
    ).digest()
    dh = hashlib.sha256()
    history: list[Record] = []
    account: h.Row = (0,) * 8
    origin: h.Row = ()
    initial_exchange: h.Row = ()
    events: list[h.Row] = []
    peak = 0
    late_n = 0
    totals = [0] * 14
    maxima = [0] * 4
    bin_sum = [0] * 14
    wire_hash = hashlib.sha256()
    with raw.open("xb") as stream:
        for tick in range(0, steps, 8):
            change: h.Row = ()
            new_p = None
            if tick == 0 or (not ensemble and tick % 16 == 0):
                k = tick // 16
                d = cached[k * width : (k + 1) * width] if cached is not None else h.draw_row(rule, sp, tick, temp)
                dh.update(d)
                new_p, change = h.contact(snap, sp, d, tick % rule.period == 0)
                if tick:
                    account = tuple(x + y for x, y in zip(account, change, strict=True))
                else:
                    initial_exchange = change
            prev = snap.end
            snap = engine.run(8, new_p)
            if monitor is not None:
                observations.extend(engine.observe())
            if change:
                h.check_contact(prev, snap.rows[0], change)
            else:
                h.check(prev == snap.rows[0], "boundary continuity")
            if not tick:
                origin = snap.rows[0]
                history.append(
                    dict(
                        T=temp,
                        tick=0,
                        fs=0.0,
                        NO=0,
                        N=n,
                        strict_NO=0,
                        strict_N=n,
                        O=o,
                        mean_NO=0.0,
                        mean_N=float(n),
                        T_O=temperature(origin[1], 1, 2 * o2 + o),
                        T_N=temperature(origin[2], 1, 2 * n2 + n),
                        peak_eV=0.0,
                        entries=0,
                    )
                )
            defects = tuple(h.audit(row, origin, account) for row in snap.rows)
            peak = max(peak, max(map(abs, defects)))
            events.extend(engine.events)
            for t, row in enumerate(snap.rows[1:], tick + 1):
                if t > steps // 2:
                    late_n += row[10]
                for i in (1, 2, 9, 10, 11, 12, 13):
                    totals[i] += row[i]
                    bin_sum[i] += row[i]
                for i in range(4):
                    maxima[i] = max(maxima[i], row[9 + i])
            chain = h.commit(chain, tick + 8, snap, engine.events, account, change)
            line = h.canonical((tick + 8, chain.hex(), snap.rows, engine.events, account, change, defects)) + b"\n"
            stream.write(line)
            wire_hash.update(line)
            end = tick + 8
            if end % interval == 0:
                s = snap.end
                history.append(
                    dict(
                        T=temp,
                        tick=end,
                        fs=end * qct.DT,
                        NO=s[9],
                        N=s[10],
                        strict_NO=s[11],
                        strict_N=s[12],
                        O=s[13],
                        mean_NO=bin_sum[9] / interval,
                        mean_N=bin_sum[10] / interval,
                        T_O=temperature(bin_sum[1], interval, 2 * o2 + o),
                        T_N=temperature(bin_sum[2], interval, 2 * n2 + n),
                        peak_eV=peak / air.DEN,
                        entries=sum(e[1] == 0 for e in events),
                    )
                )
                bin_sum = [0] * 14
            if end % (steps // 8) == 0:
                print(
                    temp if replica is None else seed, end, chain.hex(), round(time.process_time() - t0, 3), flush=True
                )
    engine.close()
    if monitor is not None:
        with monitor.open("xb") as dst:
            dst.write(observations)
    nlate = Fraction(late_n, steps // 2)
    predictions = [forecast(temp, source, snap.end[9], nlate) for source in ("k", "ref")] if replica is None else []
    entries = [e for e in events if e[1] == 0]
    c6 = [e for e in entries if e[5] == 6]
    evidence = dict(
        T=temp,
        blocks=steps // 8,
        contacts=1 if ensemble else steps // 16,
        initial=initial.root(),
        final=chain.hex(),
        raw_sha256=wire_hash.hexdigest(),
        raw_bytes=raw.stat().st_size,
        bath_sha256=dh.hexdigest(),
        peak_eV=peak / air.DEN,
        peak_numerator=peak,
        final_defect=defects[-1],
        denominator=air.DEN,
        init=initial_exchange,
        exchange=account,
        kinetic_O=totals[1],
        kinetic_N=totals[2],
        T_O=temperature(totals[1], steps, 2 * o2 + o),
        T_N=temperature(totals[2], steps, 2 * n2 + n),
        maxima=maxima,
        occupancy_sums=totals[9:],
        n6=len(c6),
        n7=len(entries) - len(c6),
        triplets=sum(e[6] == 3 for e in c6),
        admitted=sum(e[8] for e in entries),
        touches=sum(e[1] == 1 for e in events),
        exits=sum(e[1] == 2 for e in events),
        max_E6=max((e[9] / e[10] for e in c6), default=None),
        ideal6=math.pi
        * 9
        * math.sqrt(8 * qct.KB * temp / (math.pi * qct.AMU * qct.air_mu(6)))
        * 1e-9
        * n2
        * o
        * float(TICK * steps / V),
    )
    if replica is not None:
        for point in history:
            point["replica"] = replica
        evidence.update(dd_endpoint(snap, entries, sp), replica=replica, seed=seed, late_N=float(nlate))
    else:
        print(h.canonical(evidence).decode(), flush=True)
    return history, predictions, evidence


TAPES: dict[int, str] = {
    2500: "dfb9c47cf2866faecbfbe783c5308358332592111cea72915723e5e492653c5d",
    3000: "855e05e7ee34515b076ebd5ae4567fd6a7f6244a97fd993f17b2553ebe8e6bdc",
}


DD_REG = Path("runs/2026-12-31_rm26b_REGISTRATION.md")
DD_PIN = "9c181ffd041d102eb18bb14b2b229bde9f57d59172ef71bedca389257866ac79"
DD_N2, DD_N, DD_O2, DD_O = 94, 256, 288, 2
DD_STEPS, DD_BOXES, DD_TEMP = 65536, 8, 3000
DD_SP = (air.N,) * (2 * DD_N2 + DD_N) + (b.O,) * (2 * DD_O2 + DD_O)
DD_WIDTH = 24 * len(DD_SP)
DD_TAPES = (
    "893efe6c281fea1ac38f018df5199118a18fbbd8f50e75e5c4d100a72355805e",
    "6189c4af139a41e6ede885b5698119d9db7cfe97fdf395accc829a452d8c7599",
    "71ef7f6083bd39e71bdc000fd8086aedb21408912f0e35f6356f4cc0826229ef",
    "c5aa7e609bb7ed381b78f33408fa03f3d5f85ccd0f1f91cdf0ef8d6683db9528",
    "6e79422b00e354545482b9483043f0421e97930dfdf79b32f1f9a243b0de1a77",
    "05a04972c556787a14991f5e810543372ea181e0f5f2152b7f1ae86bc75daa1a",
    "d974bb828042b452b7ce0f552581c276134e96bec550b1b55fa726d5fd36ed51",
    "400fa4126e271aa02bbddf3d522c1bb454942a4d237280401eed7cb93cf80a7d",
)


def dd_seed(i: int) -> int:
    require_pins()
    h.check(hashlib.sha256(DD_REG.read_bytes()).hexdigest() == DD_PIN, "RM-26b registration")
    if type(i) is not int or i not in range(DD_BOXES):
        raise ValueError("RM-26b replica")
    return 31261000 + i


def dd_tape(i: int, directory: Path) -> None:
    """Optional bulk sampler. Verify complete rows against the Python bath."""
    import ctypes as ct
    import sys

    seed = dd_seed(i)
    h.check(sys.byteorder == "little", "tape byte order")
    law = bath.SpeciesRadialLaw(seed, 4096, DD_TEMP, DD_TEMP)
    draw = ct.CDLL(str(Path(__file__).with_name("_air_draw.so").resolve())).air_draw_batch
    draw.argtypes = [ct.c_uint64] * 6 + [ct.c_void_p]
    draw.restype = ct.c_int
    buf = ct.create_string_buffer(DD_WIDTH * (DD_STEPS // 16))
    rc = draw(DD_TEMP, seed, DD_STEPS, len(DD_SP), DD_SP.count(air.N), len(buf) // 8, buf)
    h.check(rc == 0, "bulk draw")
    raw = buf.raw
    for tick in (0, DD_STEPS // 2 + 16, DD_STEPS - 16):
        off = tick // 16 * DD_WIDTH
        h.check(raw[off : off + DD_WIDTH] == h.draw_row(law, DD_SP, tick, DD_TEMP), "RA02 row")
    with (directory / f"{i}.tape").open("xb") as out:
        out.write(raw)
    print(i, len(raw), hashlib.sha256(raw).hexdigest(), time.process_time(), flush=True)


def dd_endpoint(snap: h.Snapshot, entries: list[h.Row], sp: air.Species = DD_SP) -> Record:
    """Post-run ID co-occurrence, independent of which edges remain marked."""
    pairs = h.isolated_pairs(snap, sp)
    products = [(a, c) for a, c in pairs if sp[a] != sp[c]]
    # One record per terminal pair, possibly no corresponding admission.
    matches = [
        [a, c, [[e[0], e[5], e[6]] for e in entries if e[8] and e[2] in (a, c) and a + c - e[2] in e[3:5]]]
        for a, c in products
    ]
    return dict(
        NO=snap.end[9],
        strict_NO=snap.end[11],
        N=snap.end[10],
        O=snap.end[13],
        N2=sum(sp[a] == sp[c] == air.N for a, c in pairs),
        O2=sum(sp[a] == sp[c] == b.O for a, c in pairs),
        complex_atoms=snap.n - 2 * len(pairs) - snap.end[10] - snap.end[13],
        admitted6=sum(e[8] for e in entries if e[5] == 6),
        admitted7=sum(e[8] for e in entries if e[5] == 7),
        doublet=sum(e[6] == 2 for e in entries),
        quartet=sum(e[6] == 4 for e in entries),
        NO_with_admission=sum(bool(item[2]) for item in matches),
        pair_history=h.canonical(matches).decode(),
    )


def dd_score(counts: tuple[int, ...]) -> Record:
    """Registered pooled comparison. The reference column plays no role."""
    dd_seed(0)
    if len(counts) != DD_BOXES or any(type(c) is not int or not 0 <= c <= DD_SP.count(air.N) for c in counts):
        raise ValueError("expected one physical NO count per replica")
    with TABLE.open() as f:
        data = {
            int(r["case"]): Fraction(r["k"])
            for r in csv.DictReader(f, delimiter="\t")
            if r["model"] == "entry" and int(r["T"]) == DD_TEMP
        }
    s6 = data[6] * DD_O * DD_N2 / V**2
    s7 = data[7] * DD_N * DD_O2 / V**2
    exposure = TICK * DD_STEPS * V * DD_BOXES
    mu = exposure * (s6 + s7)
    h.check(mu >= 30, "unresolvable exposure")
    count = sum(counts)
    lo, hi = h.poisson_2sigma(count)
    return dict(
        T=DD_TEMP,
        boxes=DD_BOXES,
        steps=DD_STEPS,
        seconds=float(TICK * DD_STEPS),
        cm3=float(V),
        exposure_cm3_s=float(exposure),
        k6=float(data[6]),
        k7=float(data[7]),
        s6=float(s6),
        s7=float(s7),
        model_per_cm3_s=float(s6 + s7),
        expected_NO=float(mu),
        observed_NO=count,
        sample_variance=sum((c - count / DD_BOXES) ** 2 for c in counts) / (DD_BOXES - 1),
        measured_per_cm3_s=float(count / exposure),
        low_count=lo,
        high_count=hi,
        low_per_cm3_s=lo / float(exposure),
        high_per_cm3_s=hi / float(exposure),
        ratio=float(count / mu),
        low_ratio=lo / float(mu),
        high_ratio=hi / float(mu),
        decision=decision(count / mu),
    )


def dd_box(i: int, root: Path, cache: Path | None) -> tuple[list[Record], Record]:
    rows, _, audit = run(DD_TEMP, root / f"trace_{i}.jsonl", cache / f"{i}.tape" if cache else None, replica=i)
    return rows, audit


def dd_arm(root: Path, cache: Path | None, jobs: int) -> None:
    from concurrent.futures import ProcessPoolExecutor
    from itertools import repeat

    dd_seed(0)
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(dd_box, range(DD_BOXES), repeat(root), repeat(cache)))
    audits = [audit for _, audit in results]
    score = dd_score(tuple(a["NO"] for a in audits))
    for name, table in (("series", [r for rows, _ in results for r in rows]), ("audit", audits), ("rates", [score])):
        save(root / f"2026-12-31_rm26b_{name}.tsv", table)
    print(h.canonical(score).decode(), flush=True)


EB_REG = Path("runs/2026-12-31_rm26c_REGISTRATION.md")
EB_PIN = "5c4c2f6577afbce6a22d40d79a58646552d899aa0fced81de6fe3161d595bb13"
EB_N, EB_O2, EB_STEPS = 384, 512, 32768
EB_BOXES = {3000: 8, 2500: 12}
EB_SP = (air.N,) * EB_N + (b.O,) * (2 * EB_O2)
EB_NAME = "2026-12-31_rm26c"


def eb_seed(temp: int, replica: int) -> int:
    require_pins()
    h.check(hashlib.sha256(EB_REG.read_bytes()).hexdigest() == EB_PIN, "RM-26c registration")
    if (
        type(temp) is not int
        or temp not in EB_BOXES
        or type(replica) is not int
        or replica not in range(EB_BOXES[temp])
    ):
        raise ValueError("RM-26c arm")
    return 31272000 + temp + replica


def eb_box(task: tuple[Path, Path | None, int, int]) -> None:
    """Zero target code selects the historical DD control, with unchanged commitment."""
    root, cache, target, i = task
    eb_seed(DD_TEMP, 0)
    tag = f"{target}_{i}"
    tape = cache / f"{i}.tape" if not target and cache else None
    rows, _, audit = run(
        target or DD_TEMP,
        root / f"{tag}.jsonl",
        tape,
        replica=i,
        monitor=root / f"{tag}.obs",
        ensemble=bool(target),
    )
    if not target:
        for kind, data in (("audit", [audit]), ("series", rows)):
            with Path(f"runs/2026-12-31_rm26b_{kind}.tsv").open() as source:
                expected = [r for r in csv.DictReader(source, delimiter="\t") if int(r["replica"]) == i]
            h.check(expected == [{k: "" if v is None else str(v) for k, v in row.items()} for row in data], "historical " + kind)
    save(root / f"{tag}_series.tsv", rows)
    save(root / f"{tag}_audit.tsv", [audit])
    print("complete", tag, audit["raw_sha256"], flush=True)


def eb_arm(root: Path, cache: Path | None, jobs: int, stage: str) -> None:
    from concurrent.futures import ProcessPoolExecutor

    eb_seed(DD_TEMP, 0)
    tasks: list[tuple[Path, Path | None, int, int]] = []
    if stage in ("all", "reproduce"):
        tasks.extend((root, cache, 0, i) for i in range(DD_BOXES))
    if stage in ("all", "simulate"):
        tasks.extend((root, cache, t, i) for t, n in EB_BOXES.items() for i in range(n))
    if tasks:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(eb_box, tasks))
    if stage in ("all", "analyze"):
        eb_analyze(root, cache)


def eb_score(temp: int, counts: tuple[int, ...], small: tuple[bool, ...]) -> Record:
    """Net zero-intercept Poisson rate on the entire initial window."""
    from statistics import variance

    eb_seed(temp, 0)
    boxes = EB_BOXES[temp]
    if (
        len(counts) != boxes
        or len(small) != boxes
        or any(type(x) is not bool for x in small)
        or any(type(c) is not int or not 0 <= c <= EB_N for c in counts)
    ):
        raise ValueError("one physical count and conversion flag per box")
    with TABLE.open() as f:
        (row,) = (
            r
            for r in csv.DictReader(f, delimiter="\t")
            if r["model"] == "entry" and int(r["T"]) == temp and r["case"] == "7"
        )
    model, ref = Fraction(row["k"]), Fraction(row["ref"])
    h.check(math.isclose(float(ref), 9.7e-15 * temp**1.01 * math.exp(-3120 / temp), rel_tol=1e-14), "Baulch")
    duration = EB_STEPS * TICK
    exposure = boxes * duration * EB_N * EB_O2 / V
    mu = model * exposure
    count = sum(counts)
    k = count / exposure
    lo, hi = h.poisson_2sigma(count)
    model_ok = Fraction(1, 2) <= k / model <= 2
    ref_ok = Fraction(1, 3) <= k / ref <= 3
    conv = all(small) and 10 * max(counts) < min(EB_N, EB_O2)
    ok = mu >= 40 and model_ok and ref_ok and conv
    return dict(
        T=temp,
        boxes=boxes,
        steps=EB_STEPS,
        seconds=float(duration),
        V=float(V),
        X=float(exposure),
        model=float(model),
        model_se=float(row["se"]),
        ref=float(ref),
        expected=float(mu),
        observed=count,
        box_counts=h.canonical(counts).decode(),
        rate=float(count / (boxes * duration * V)),
        k=float(k),
        count_lo=lo,
        count_hi=hi,
        k_lo=lo / float(exposure),
        k_hi=hi / float(exposure),
        box_se=math.sqrt(boxes * variance(counts)) / float(exposure),
        over_model=float(k / model),
        model_lo=lo / float(mu),
        model_hi=hi / float(mu),
        over_ref=float(k / ref),
        ref_lo=lo / float(exposure * ref),
        ref_hi=hi / float(exposure * ref),
        exposure_ok=mu >= 40,
        conversion_ok=conv,
        model_ok=model_ok,
        ref_ok=ref_ok,
        decision="PASS" if ok else "FAIL",
    )


def eb_read(path: Path) -> list[Record]:
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def eb_graph(target: int, records: tuple[h.Row, ...]) -> list[h.Census]:
    first, start, count = (0, EB_N, EB_O2) if target else (2 * DD_N2, 2 * DD_N2 + DD_N, DD_O2)
    ids = (*range(0, first, 2), *range(start, start + 2 * count, 2))
    return list(h.census_changes(EB_SP if target else DD_SP, tuple((i, i + 1) for i in ids), records))


def eb_inventory(states: list[h.Census], steps: int) -> Record:
    """Integrate constant graph intervals at all positive phases, inclusive of the cut."""
    first, last = states[0], states[-1]
    n0, o20 = len(first.free_n), len(first.o2)
    low_n = min(len(s.free_n) for s in states)
    low_o2 = min(len(s.o2) for s in states)
    high_no = max(len(s.no) for s in states)
    h.check(first.tick == 0 and last.tick <= steps, "observation range")
    sums = [0] * 5
    for s, stop in zip(states, [v.tick for v in states[1:]] + [steps + 1], strict=True):
        n, o2 = len(s.free_n), len(s.o2)
        width = stop - max(1, s.tick)
        for j, value in enumerate((n, o2, len(s.no), n * o2, len(s.free_o))):
            sums[j] += width * value
    return dict(
        min_N=low_n,
        min_O2=low_o2,
        max_NO=high_no,
        low_conversion=h.low_conversion(n0, o20, low_n, low_o2, high_no),
        N_sum=sums[0],
        O2_sum=sums[1],
        NO_sum=sums[2],
        pair_exposure_sum=sums[3],
        O_sum=sums[4],
        exposure_fraction=sums[3] / (steps * n0 * o20),
        first_NO=next((s.tick for s in states if s.no), None),
        gains=sum(len(v.no - u.no) for u, v in zip(states, states[1:])),
        losses=sum(len(u.no - v.no) for u, v in zip(states, states[1:])),
    )


def eb_losses(states: list[h.Census], box: str) -> list[Record]:
    """Distinguish loss of isolated status, actual bond release and possible reverse products."""
    losses: list[Record] = []
    for j, (old, now) in enumerate(zip(states, states[1:]), 1):
        for n, o in sorted(old.no - now.no):
            pair = n, o
            future = states[j:]
            release = next((s.tick for s in future if pair not in s.no_links), None)
            recovered = next((s.tick for s in future if pair in s.no), None)
            # Follow permanent IDs through the cut, even across a later recovery.
            # Any later O2 and free N is an intentionally loose upper bound.
            reverse = next(((s.tick, sum(oo) - o) for s in future if n in s.free_n for oo in s.o2 if o in oo), None)
            both = next((s.tick for s in future if n in s.free_n and o in s.free_o), None)
            losses.append(
                dict(
                    box=box,
                    tick=now.tick,
                    N=n,
                    O=o,
                    link_intact=pair in now.no_links,
                    release=release,
                    both_free=both,
                    N_plus_O2=reverse[0] if reverse else None,
                    other_O=reverse[1] if reverse else None,
                    restored=recovered,
                    at_cut=pair in states[-1].no,
                    link_at_cut=pair in states[-1].no_links,
                )
            )
    return losses


def eb_breaks(states: list[h.Census], box: str, events: list[Record]) -> list[Record]:
    """All saturated NO link releases, including pairs never counted as isolated."""
    rows: list[Record] = []
    starts: dict[b.Edge, int] = {}
    isolated: set[b.Edge] = set()
    for a, (old, now) in enumerate(zip(states, states[1:]), 1):
        isolated.update(old.no)
        for pair in now.no_links - old.no_links:
            starts[pair] = now.tick
        for n, o in sorted(old.no_links - now.no_links):
            born = starts.pop((n, o))
            match = next(
                (
                    e
                    for e in reversed(events)
                    if e["case"] == 7 and e["admitted"] and e["tick"] <= born and e["i"] == n and o in (e["j"], e["k"])
                ),
                None,
            )
            other = match["j"] + match["k"] - o if match else None
            future = states[a:]
            recovery = next((s.tick for s in future if (n, o) in s.no_links), None)
            both = next((s.tick for s in future if n in s.free_n and o in s.free_o), None)
            reversals = [(s.tick, sum(oo) - o) for s in future if n in s.free_n for oo in s.o2 if o in oo]
            rows.append(
                dict(
                    box=box,
                    N=n,
                    O=o,
                    formed=born,
                    released=now.tick,
                    ever_isolated=(n, o) in isolated,
                    free_at_release=both == now.tick,
                    first_free=both,
                    link_restored=recovery,
                    original_O=other,
                    N_plus_O2=reversals[0][0] if reversals else None,
                    original_target_restored=next((t for t, p in reversals if p == other), None),
                )
            )
            isolated.discard((n, o))
    h.check(set(starts) == set(states[-1].no_links), "link balance")
    return rows


def eb_entries(path: Path, states: list[h.Census], seed: int, temp: int, steps: int) -> list[Record]:
    """Link each notice to its live entrance, including closed geometric contacts."""
    import json

    live: dict[h.Row, Record] = {}
    events: list[Record] = []
    previous = 0
    with path.open("rb") as stream:
        for line in stream:
            end, _, _, block, _, _, _ = json.loads(line)
            h.check(end == previous + 8, "trace order")
            for event in block:
                tick, kind, i, j, k = event[:5]
                ids = (i, j, k)
                h.check(previous < tick <= end, "event clock")
                if kind:
                    row = live[ids]
                    if kind == 1:
                        h.check(row["touch"] is None, "duplicate touch")
                        row["touch"] = tick
                    else:
                        h.check(kind == 2, "notice")
                        row["exit"] = tick
                        del live[ids]
                    continue
                case, sheet, retry, admitted, num, den, bnum, bden = event[5:]
                sp = air.NOO if case == 7 else air.ONN
                h.check(ids not in live and air.crossing_draw(seed, tick, ids, sp, temp) == (sheet, retry), "label")
                energy, impact = Fraction(num, den), Fraction(bnum, bden)
                open2 = case == 7 and air._opens(energy, impact, air.DOUBLE)
                open4 = case == 7 and air._opens(energy, impact, air.QUARTET)
                h.check(admitted == ((sheet == 2 and open2) or (sheet == 4 and open4) or sheet == 3), "entry")
                row = dict(
                    box=path.stem,
                    tick=tick,
                    i=i,
                    j=j,
                    k=k,
                    case=case,
                    sheet=sheet,
                    E=float(energy),
                    b2=float(impact),
                    open2=int(open2),
                    open4=int(open4),
                    admitted=admitted,
                    touch=None,
                    exit=None,
                    matched=0,
                )
                live[ids] = row
                events.append(row)
            previous = end
    h.check(previous == steps, "trace extent")
    # One attribution at most per terminal product. Most recent compatible admission.
    for pair in sorted(states[-1].no):
        for row in reversed(events):
            if row["admitted"] and row["i"] in pair and sum(pair) - row["i"] in (row["j"], row["k"]):
                row["matched"] += 1
                break
    return events


def eb_flux(
    temp: int, boxes: int, steps: int, n: int, o2: int, data: list[Record], inventories: list[Record], label: str
) -> list[Record]:
    """Convert each RM-24b sheet rate to a yield per ideal disk entry or admission."""
    rates = {r["model"]: float(r["k"]) for r in eb_read(TABLE) if int(r["T"]) == temp and r["case"] == "7"}
    exposure = float(boxes * steps * TICK * n * o2 / V)
    disk = math.pi * 9 * math.sqrt(8 * qct.KB * temp / (math.pi * qct.AMU * qct.air_mu(7))) * 1e-9
    ideal = disk * exposure
    depletion = sum(r["exposure_fraction"] for r in inventories) / boxes
    rows: list[Record] = []
    arrivals = [r for r in data if r["case"] == 7]
    for name, sheet, weight, saddle in (
        ("doublet", 2, 1 / 6, air.DOUBLE),
        ("quartet", 4, 1 / 3, air.QUARTET),
        ("inactive", 0, 1 / 2, None),
        ("entry", -1, 1.0, None),
    ):
        flux = [r for r in arrivals if sheet < 0 or r["sheet"] == sheet]
        admitted = [r for r in flux if r["admitted"]]
        touch = [r for r in admitted if r["touch"] is not None]
        hits = sum(r["matched"] for r in admitted)
        ideal_a = (
            ideal * weight * float(saddle[0]) / 9 * math.exp(-float(saddle[1]) / (qct.KB * temp)) if saddle else 0.0
        )
        if sheet < 0:
            ideal_a = sum(r["ideal_admitted"] for r in rows)
        expected = rates.get(name, 0.0) * exposure
        rows.append(
            dict(
                arm=label,
                T=temp,
                sheet=name,
                ideal_entries=ideal * weight,
                depletion=depletion,
                entries=len(flux),
                entry_ratio=len(flux) / (ideal * weight * depletion),
                mean_E_eV=sum(r["E"] for r in flux) / len(flux) if flux else None,
                flux_K=sum(r["E"] for r in flux) / (2 * qct.KB * len(flux)) if flux else None,
                mean_b2=sum(r["b2"] for r in flux) / len(flux) if flux else None,
                ideal_admitted=ideal_a,
                admitted=len(admitted),
                touched=len(touch),
                closed_touch=sum(not r["admitted"] and r["touch"] is not None for r in flux),
                expected=expected,
                matched=hits,
                model_per_entry=expected / (ideal * weight),
                observed_per_entry=hits / len(flux) if flux else None,
                model_per_admission=expected / ideal_a if ideal_a else None,
                observed_per_admission=hits / len(admitted) if admitted else None,
                weighted_admissions=sum(r["open2"] + 2 * r["open4"] for r in flux) / 6 if sheet < 0 else None,
            )
        )
    return rows


class _ReleasedTriad(h.Engine):
    """An already admitted triad on its common open surface. No second draw."""

    original_code: int

    def _decide(self, tick: int, i: int, j: int, k: int, d: Any, p: Any) -> int:
        self.events.append((tick, 0, i, j, k))
        return self.original_code  # stay on the original sheet through any inward return


def eb_branch(rec: h.Row, replica: int, mode: str, tape: bytes | None) -> Record:
    """Follow the actual admitted triad under a matched DD bath, radial control or free flight."""
    tick, kind, i, j, k = rec[:5]
    if kind != 2 or tick + 8192 > DD_STEPS or mode not in ("DD", "radial", "free"):
        raise ValueError("branch")

    def triples(start: int) -> h.Vecs:
        return tuple((rec[u], rec[u + 1], rec[u + 2]) for u in range(start, start + 9, 3))

    frame = air.Frame(SIDE, air.NOO, triples(5), triples(14))
    law = bath.SpeciesRadialLaw(dd_seed(replica), 4096, DD_TEMP, DD_TEMP)
    engine = _ReleasedTriad(frame, DD_TEMP, law.seed)
    sheet, _ = air.crossing_draw(law.seed, tick, (i, j, k), air.NOO, DD_TEMP)
    engine.original_code = {2: 3, 4: 7}[sheet]
    chain = hashlib.sha256(bytes.fromhex(EB_PIN) + h.canonical((replica, rec, mode))).digest()
    exchange: h.Row = (0,) * 8
    touched = peak = redraws = blocks = returns = 0
    try:
        snap = engine.run(0)
        engine.observe()
        origin = snap.end
        now = tick
        while now < tick + 8192:
            length = min(8 - now % 8, tick + 8192 - now)
            prev = snap.end
            change: h.Row = ()
            new_p = None
            if mode != "free" and now % 16 == 0:
                if tape is not None:
                    off = (now // 16) * DD_WIDTH
                    d = b"".join(tape[off + 24 * a : off + 24 * (a + 1)] for a in (i, j, k))
                else:
                    d = b"".join(
                        h.Axes.pack(*law.synced_mass(now, a, air.MASS[DD_SP[a]], DD_TEMP, b.ZERO)) for a in (i, j, k)
                    )
                full = mode == "DD" and now % 4096 == 0
                redraws += full
                new_p, change = h.contact(snap, air.NOO, d, full)
                exchange = tuple(x + y for x, y in zip(exchange, change, strict=True))
            snap = engine.run(length, new_p)
            if change:
                h.check_contact(prev, snap.rows[0], change)
            else:
                h.check(prev == snap.rows[0], "branch boundary")
            for row in snap.rows:
                peak = max(peak, abs(h.audit(row, origin, exchange)))
            for obs in h.observations(engine.observe()):
                if obs[1] == 3:
                    touched = obs[0]
            returns += sum(e[1] == 0 for e in engine.events)
            blocks += 1
            now += length
            chain = h.commit(chain, now, snap, engine.events, exchange, change)
        return dict(
            mode=mode,
            contact_phase=touched or None,
            NO=snap.end[9],
            redraws=redraws,
            recrossings=returns,
            blocks=blocks,
            peak_numerator=peak,
            final=chain.hex(),
        )
    finally:
        engine.close()


def eb_diagnose(
    root: Path, target: int, replica: int, cache: Path | None
) -> tuple[Record, list[Record], list[Record], list[Record], list[Record]]:
    import json

    tag = f"{target}_{replica}"
    temp, steps = (target, EB_STEPS) if target else (DD_TEMP, DD_STEPS)
    (audit,) = eb_read(root / f"{tag}_audit.tsv")
    obs = (root / f"{tag}.obs").read_bytes()
    raw = root / f"{tag}.jsonl"
    h.check(hashlib.sha256(raw.read_bytes()).hexdigest() == audit["raw_sha256"], "trace hash")
    records = tuple(h.observations(obs))
    states = eb_graph(target, records)
    inv = eb_inventory(states, steps)
    losses = eb_losses(states, tag)
    actual = states[-1]
    h.check(
        (len(actual.no), len(actual.o2), actual.n2, len(actual.free_n), len(actual.free_o))
        == tuple(int(audit[col]) for col in ("NO", "O2", "N2", "N", "O")),
        "final observer",
    )
    totals = json.loads(audit["occupancy_sums"])
    h.check([inv["NO_sum"], inv["N_sum"], inv["O_sum"]] == [totals[0], totals[1], totals[4]], "occupancy integral")
    h.check(len(losses) == inv["losses"] and inv["gains"] - len(losses) == len(actual.no), "NO balance")
    events = eb_entries(raw, states, int(audit["seed"]), temp, steps)
    h.check(sum(r["matched"] for r in events) == int(audit["NO_with_admission"]), "pair attribution")
    snaps = {(r[0], *r[2:5]): r for r in records if r[1] == 2}
    h.check(len(snaps) == sum(e["admitted"] for e in events), "captured admissions")
    branches: list[Record] = []
    tape = (cache / f"{replica}.tape").read_bytes() if not target and cache else None
    if tape is not None:
        h.check(hashlib.sha256(tape).hexdigest() == DD_TAPES[replica], "diagnostic tape")
    for event in events:
        if not event["admitted"]:
            continue
        t, i, j, k = (event[key] for key in ("tick", "i", "j", "k"))
        rec = snaps.pop((t, i, j, k))
        if target or t + 8192 > steps or event["case"] != 7:
            continue
        ref = next(s for s in reversed(states) if s.tick <= t + 8192)
        for mode in ("DD", "radial", "free"):
            branch = eb_branch(rec, replica, mode, tape)
            branches.append(
                dict(
                    box=tag,
                    tick=t,
                    i=i,
                    j=j,
                    k=k,
                    sheet=event["sheet"],
                    parent_touch=int(event["touch"] is not None and event["touch"] <= t + 8192),
                    parent_NO=int(bool({(i, j), (i, k)} & ref.no)),
                    **branch,
                )
            )
    breaks = eb_breaks(states, tag, events)
    return (
        dict(
            box=tag,
            **audit,
            link_breaks=len(breaks),
            final_NO_links=len(actual.no_links),
            obs_bytes=len(obs),
            obs_sha256=hashlib.sha256(obs).hexdigest(),
            **inv,
        ),
        events,
        losses,
        branches,
        breaks,
    )


def eb_analyze(root: Path, cache: Path | None) -> None:
    eb_seed(DD_TEMP, 0)
    tables: dict[str, list[Record]] = {
        k: [] for k in ("rates", "audit", "series", "flux", "entries", "losses", "branches", "breaks")
    }
    for target, boxes in ((0, DD_BOXES), *EB_BOXES.items()):
        summaries: list[Record] = []
        events: list[Record] = []
        for i in range(boxes):
            audit, entry, losses, branches, breaks = eb_diagnose(root, target, i, cache)
            summaries.append(audit)
            events.extend(entry)
            tables["losses"].extend(losses)
            tables["breaks"].extend(breaks)
            tables["branches"].extend(branches)
            if target:
                tables["series"].extend(eb_read(root / f"{target}_{i}_series.tsv"))
        tables["entries"].extend(events)
        tables["audit"].extend(summaries)
        tables["flux"].extend(
            eb_flux(
                target or DD_TEMP,
                boxes,
                EB_STEPS if target else DD_STEPS,
                EB_N if target else DD_N,
                EB_O2 if target else DD_O2,
                events,
                summaries,
                "RM-26c" if target else "RM-26b",
            )
        )
        if target:
            score = eb_score(
                target, tuple(int(a["NO"]) for a in summaries), tuple(a["low_conversion"] for a in summaries)
            )
            tables["rates"].append(score)
            print(h.canonical(score).decode(), flush=True)
    for name, rows in tables.items():
        save(root / f"{EB_NAME}_{name}.tsv", rows)
    print("RM-26c", "PASS" if all(s["decision"] == "PASS" for s in tables["rates"]) else "FAIL")


FE_NAME = "2026-12-31_rm32"
FE_PIN = "9ac44ec784bd9a1bbfa0a83db230fb0d8b2a70f8ac42bdcae60cc7b7ed2b9dc5"
FE_OLD = "b97e608b0ab8d8b6d8d3398be6e64e1b7d6dfc1ead85e9270f48159d10b00ea9"
FE_RATES = "b15c1aa5f27dd6cefb4774b3d18c879dac44bfa68e9a5f85aea600b9614fceea"
FE_FIELDS = ("N", "O", "N2", "O2", "NO", "other_N", "other_O")
FE_SUMS = (*FE_FIELDS, "NO_N", "O_N2", "NO_O", "N_O2", "NO_NO", "N2_O2", "kin_O", "kin_N")
FE_LOOKS = range(32, 161, 16)
FE_SECONDS = 6550


def fe_pins() -> None:
    eb_seed(2500, 0)
    for name, pin in (
        ("rm32_REGISTRATION.md", FE_PIN),
        ("rm26c_audit.tsv", FE_OLD),
        ("rm30_rates.tsv", FE_RATES),
    ):
        path = Path("runs/2026-12-31_" + name)
        h.check(hashlib.sha256(path.read_bytes()).hexdigest() == pin, name)
    h.check(air.ENTRY_ID == 16, "RM-32 dry run requires law 16")


def fe_inventory(n: int, o: int, n2: int, o2: int, no: int) -> h.Row:
    """Two independent element ledgers. No rounding or unassigned dissociations."""
    values = (n, o, n2, o2, no, EB_N - n - 2 * n2 - no, 2 * EB_O2 - o - 2 * o2 - no)
    h.check(all(type(v) is int and v >= 0 for v in values), "atom inventory")
    return (*values, no * n, o * n2, no * o, n * o2, no * (no - 1), n2 * o2)


def fe_turnover(bins: list[Record]) -> bool:
    if len(bins) not in FE_LOOKS:
        return False
    cut = 3 * len(bins) // 4
    best = max(row["sum_NO"] for row in bins[:cut])
    return best > 0 and 10 * max(row["sum_NO"] for row in bins[cut:]) <= 9 * best


def fe_block(
    graph: set[b.Edge],
    inventory: h.Row,
    raw: bytes,
    tick: int,
    snap: h.Snapshot,
) -> tuple[h.Row, list[h.Row]]:
    """Apply simultaneous saturated edge changes before each positive phase census."""
    updates = tuple(r for r in h.observations(raw) if r[1] < 2)
    changed: dict[int, h.Row] = {}
    if updates:
        it = h.census_changes(EB_SP, tuple(graph), updates)
        next(it)
        for c in it:
            h.check(tick < c.tick <= tick + 8, "observer outside block")
            changed[c.tick] = fe_inventory(len(c.free_n), len(c.free_o), c.n2, len(c.o2), len(c.no))
        for _, added, i, j in updates:
            if added:
                graph.add((i, j))
            else:
                graph.remove((i, j))
    phases: list[h.Row] = []
    for t, row in enumerate(snap.rows[1:], tick + 1):
        inventory = changed.get(t, inventory)
        h.check((row[10], row[13], row[9]) == (inventory[0], inventory[1], inventory[4]), "phase census")
        phases.append((*inventory, row[1], row[2]))
    pairs = h.isolated_pairs(snap, EB_SP)
    n2 = sum(j < EB_N for _, j in pairs)
    h.check((n2, len(pairs) - n2 - snap.end[9]) == inventory[2:4], "wire dimers")
    return inventory, phases


def fe_run(task: tuple[Path, int]) -> list[Record]:
    root, temp = task
    started = time.process_time()
    fe_pins()
    seed = eb_seed(temp, 0)
    tag = f"{temp}_0"
    (old,) = (r for r in eb_read(Path("runs/2026-12-31_rm26c_audit.tsv")) if r["box"] == tag)
    initial = geometry(0, temp)
    draw = h.draw_row(bath.SpeciesRadialLaw(seed, 4096, temp, temp), EB_SP, 0, temp)
    h.check(initial.root() == old["initial"] and hashlib.sha256(draw).hexdigest() == old["bath_sha256"], "genesis")
    engine = h.Engine(initial, temp, seed)
    try:
        return fe_integrate(root, temp, seed, engine, draw, old, started)
    finally:
        engine.close()


def fe_integrate(
    root: Path,
    temp: int,
    seed: int,
    engine: h.Engine,
    draw: bytes,
    old: Record,
    started: float,
) -> list[Record]:
    snap = engine.run(0)
    h.check(not engine.observe(), "initial observer")
    momentum, init = h.contact(snap, EB_SP, draw, True)
    graph = {(i, i + 1) for i in range(EB_N, len(EB_SP), 2)}
    h.check(set(h.isolated_pairs(snap, EB_SP)) == graph, "prepared O2")
    counts = fe_inventory(EB_N, 0, 0, EB_O2, 0)
    account: h.Row = (0,) * 8
    origin: h.Row = ()

    def genesis(pin: str) -> bytes:
        return hashlib.sha256(
            h.DOMAIN + bytes.fromhex(pin) + bytes.fromhex(old["initial"]) + h.canonical((temp, seed))
        ).digest()

    chain, legacy = genesis(FE_PIN), genesis(EB_PIN)
    receipt, observer = hashlib.sha256(), hashlib.sha256()
    rows: list[Record] = []
    stop = False
    path = root / f"{temp}.jsonl"
    with path.open("xb") as dst:
        for index in range(1, FE_LOOKS.stop):
            sums = [0] * len(FE_SUMS)
            peak, first, defect, entries6, entries7 = -1, 0, 0, 0, 0
            for tick in range((index - 1) * EB_STEPS, index * EB_STEPS, 8):
                if time.process_time() - started >= FE_SECONDS:
                    print(temp, "censored at", tick, "including partial bin", receipt.hexdigest(), flush=True)
                    stop = True
                    break
                prev = snap.end
                snap = engine.run(8, None if tick else momentum)
                raw = engine.observe()
                observer.update(raw)
                if not tick:
                    origin = snap.rows[0]
                    h.check_contact(prev, origin, init)
                else:
                    h.check(prev == snap.rows[0], "boundary")
                errors = tuple(h.audit(row, origin, account) for row in snap.rows)
                defect = max(defect, *map(abs, errors))
                change = () if tick else init
                chain = h.commit(chain, tick + 8, snap, engine.events, account, change)
                if index == 1:
                    legacy = h.commit(legacy, tick + 8, snap, engine.events, account, change)
                entries6 += sum(e[1] == 0 and e[5] == 6 for e in engine.events)
                entries7 += sum(e[1] == 0 and e[5] == 7 for e in engine.events)
                counts, phases = fe_block(graph, counts, raw, tick, snap)
                for t, phase in enumerate(phases, tick + 1):
                    if phase[4] > peak:
                        peak, first = phase[4], t
                totals = tuple(map(sum, zip(*phases, strict=True)))
                for j, v in enumerate(totals):
                    sums[j] += v
                line = h.canonical((tick + 8, chain.hex(), errors, counts[:7], totals, engine.events, change)) + b"\n"
                dst.write(line)
                receipt.update(line)
            if stop:
                break
            if index == 1:
                h.check(legacy.hex() == old["final"] and observer.hexdigest() == old["obs_sha256"], "prefix")
                h.check(all(int(old[k]) == counts[j] for j, k in enumerate(FE_FIELDS[:5])), "prefix inventory")
            point = dict(
                T=temp,
                seed=seed,
                bin=index,
                tick=index * EB_STEPS,
                ps=index * EB_STEPS * qct.DT / 1000,
                peak_NO=peak,
                first_tick=first,
                max_defect=defect,
                last_defect=errors[-1],
                entries6=entries6,
                entries7=entries7,
                T_N=temperature(sums[-1], EB_STEPS, EB_N),
                T_O=temperature(sums[-2], EB_STEPS, 2 * EB_O2),
                chain=chain.hex(),
                obs_sha256=observer.hexdigest(),
                receipt_sha256=receipt.hexdigest(),
                raw_bytes=dst.tell(),
            )
            point.update(zip(FE_FIELDS, counts[:7], strict=True))
            point.update(("sum_" + k, v) for k, v in zip(FE_SUMS, sums, strict=True))
            rows.append(point)
            dst.flush()
            if index == 1 or index % 4 == 0:
                print(temp, index, "NO", counts[4], "cpu_s", round(time.process_time() - started, 3), flush=True)
            if fe_turnover(rows):
                break
    h.check(bool(rows), "no completed bin")
    save(root / f"{temp}_bins.tsv", rows)
    print(temp, "complete bins", len(rows), "cpu_s", round(time.process_time() - started, 3), flush=True)
    return rows


def fe_simulate(root: Path, jobs: int) -> list[list[Record]]:
    from concurrent.futures import ProcessPoolExecutor

    fe_pins()
    with ProcessPoolExecutor(max_workers=min(2, jobs)) as pool:
        return list(pool.map(fe_run, [(root, temp) for temp in TEMPS]))


# RM-32 off-ledger ideal gas references. Counts here are continuous means.
FE_THERMO = Path("runs/2026-12-31_rm30_thermo.tsv")
FE_THERMO_PIN = "2e94b858d4e46188b86047a8182d966b0ed41418ee756892c82b88d631d958ec"
FE_KB_SI = 1.380649e-23
FE_VOLUME_M3 = float(V) * 1e-6
# Gas formation free energies (kJ/mol, 1 bar). N-002, O-001, N-005.
# Reference elements N-023 and O-029 have zero formation free energy.
FE_JANAF = {2500: (312.770, 88.012, 58.720), 3000: (278.946, 54.327, 52.439)}


def fe_constants(temp: int, source: str, *, rm35: bool = False) -> tuple[float, float, float, float, float]:
    """RM-30 K6,K7 plus three absolute count ratios n_AB/(n_A n_B)."""
    if type(temp) is not int or temp not in (HA_G if rm35 else TEMPS) or source not in ("model", "JANAF"):
        raise ValueError("RM-32 reference")
    h.check(hashlib.sha256(FE_THERMO.read_bytes()).hexdigest() == FE_THERMO_PIN, "RM-30 thermodynamics")
    rows = {int(r["case"]): r for r in eb_read(FE_THERMO) if int(r["T"]) == temp}
    col = "Kmodel" if source == "model" else "Kjanaf"
    kt = FE_KB_SI * temp
    if source == "model":
        if rm35:
            qo, qno = map(float, ha_q(temp))
        else:
            qo, qno = float(rows[6]["QO"]), float(rows[6]["QNO"])

        def rrho(i: int, j: int, electronic: float) -> float:
            # Classical vibration, rigid rotation, no zero-point correction.
            # Translational, rotor and oscillator powers of h cancel exactly.
            mi, mj = air.MASS[i], air.MASS[j]
            mu = mi * mj / (mi + mj) / 1024 * 1.66053906660e-27
            de, re, nu = map(float, air.PARAM[air.KINDS[i][j]][:3])
            geom = math.sqrt(8 * math.pi * kt / mu) * (re * 1e-10) ** 2
            frequency = 29979245800 * nu  # c [cm/s] times wavenumber [1/cm]
            sigma = 2 if i == j else 1
            return geom * electronic * math.exp(de / (qct.KB * temp)) / (sigma * FE_VOLUME_M3 * frequency)

        nn = rrho(air.N, air.N, 1 / 16)
        oo = rrho(b.O, b.O, 3 / qo**2)
        no = rrho(air.N, b.O, qno / (4 * qo))
    else:
        gn, go, gno = (HA_G if rm35 else FE_JANAF)[temp]
        unit = kt / (1e5 * FE_VOLUME_M3)  # partial pressure of one particle divided by p°
        scale = 1000 / (8.31446261815324 * temp)
        nn = unit * math.exp(2 * gn * scale)
        oo = unit * math.exp(2 * go * scale)
        no = unit * math.exp((gn + go - gno) * scale)
    if rm35:
        scale_v = (64 / 14) ** 3
        return no / nn, no / oo, nn * scale_v, oo * scale_v, no * scale_v
    k6, k7 = float(rows[6][col]), float(rows[7][col])
    h.check(math.isclose(no / nn, k6, rel_tol=1e-12), "RM-30 K6")
    h.check(math.isclose(no / oo, k7, rel_tol=1e-12), "RM-30 K7")
    return k6, k7, no / k6, no / k7, no


def fe_exchange(k6: float, k7: float) -> tuple[float, float, float, float, float]:
    """Exchange alone preserves free-atom and diatom counts. Solve for u = N/(N+O)."""
    lo, hi = 0.0, 1.0
    for _ in range(100):
        u = (lo + hi) / 2
        wnn, woo, wno = u**2 / k6, (1 - u) ** 2 / k7, u * (1 - u)
        scale = EB_O2 / (wnn + woo + wno)
        n, o = EB_N * u, EB_N * (1 - u)
        n2, o2, no = scale * wnn, scale * woo, scale * wno
        if n + 2 * n2 + no < EB_N:
            lo = u
        else:
            hi = u
    return n, o, n2, o2, no


def _air_solution(total_n: int, total_o: int, bnn: float, boo: float, bno: float) -> tuple[float, ...]:
    # For fixed x = NO, free atom a solves a + 2 b_aa a² = remaining.
    # Both free populations decrease as x increases, so the root is unique.
    def free(remaining: float, assoc: float) -> float:
        return 2 * remaining / (1 + math.sqrt(1 + 8 * assoc * remaining))

    lo, hi = 0.0, float(min(total_n, total_o))
    for _ in range(100):
        no = (lo + hi) / 2
        n, o = free(total_n - no, bnn), free(total_o - no, boo)
        if no < bno * n * o:
            lo = no
        else:
            hi = no
    n2, o2 = bnn * n**2, boo * o**2
    return n, o, n2, o2, no


def fe_equilibrium(temp: int, source: str, *, exchange: bool = False) -> Record:
    """Fixed T,V. Default permits net association. Exchange is a separate constrained comparison."""
    k6, k7, bnn, boo, bno = fe_constants(temp, source)
    if exchange:
        n, o, n2, o2, no = fe_exchange(k6, k7)
    else:
        n, o, n2, o2, no = _air_solution(EB_N, 2 * EB_O2, bnn, boo, bno)
    h.check(abs(n + 2 * n2 + no - EB_N) < 1e-9, "N reference residual")
    h.check(abs(o + 2 * o2 + no - 2 * EB_O2) < 1e-9, "O reference residual")
    h.check(math.isclose(no * n / (o * n2), k6, rel_tol=1e-12), "K6 reference residual")
    h.check(math.isclose(no * o / (n * o2), k7, rel_tol=1e-12), "K7 reference residual")
    counts = dict(N=n, O=o, N2=n2, O2=o2, NO=no)
    total = sum(counts.values())
    return dict(
        T=temp,
        source=source,
        closure="exchange" if exchange else "full",
        **counts,
        K6=k6,
        K7=k7,
        bN2=None if exchange else bnn,
        bO2=None if exchange else boo,
        bNO=None if exchange else bno,
        p_bar=total * FE_KB_SI * temp / (1e5 * FE_VOLUME_M3),
        **{f"x_{s}": v / total for s, v in counts.items()},
    )


def fe_references() -> list[Record]:
    return [
        fe_equilibrium(temp, source, exchange=exchange)
        for temp in TEMPS
        for exchange in (False, True)
        for source in ("model", "JANAF")
    ]


def _fe_moments(n: int, o: int, nn: float, oo: float, no: float) -> dict[str, float]:
    """Diagnostic only. Canonical means conditioned on two integer element totals."""
    if min(n, o) < 2 or not all(x > 0 and math.isfinite(x) for x in (nn, oo, no)):
        raise ValueError("pair moments require two atoms of each element and positive weights")

    def homonuclear(total: int, weight: float) -> list[tuple[float, float, float]]:
        # H[k] = [z^k] exp(z + weight*z²). Store log H, E[atoms], E[dimers].
        rows = [(0.0, 0.0, 0.0), (0.0, 1.0, 0.0)]
        for k in range(2, total + 1):
            a, d = rows[-1][0], rows[-2][0] + math.log(weight)
            peak = max(a, d)
            log_h = peak + math.log((math.exp(a - peak) + 2 * math.exp(d - peak)) / k)
            rows.append((log_h, math.exp(a - log_h), math.exp(d - log_h)))
        return rows

    hn, ho = homonuclear(n, nn), homonuclear(o, oo)
    # Given x NO molecules, the two residual homonuclear systems are independent.
    terms: list[tuple[float, tuple[float, ...]]] = []
    for x in range(min(n, o) + 1):
        ln, a, d = hn[n - x]
        lo, b1, e = ho[o - x]
        log_w = ln + lo + x * math.log(no) - math.lgamma(x + 1)
        terms.append((log_w, (a, b1, d, e, x, x * a, b1 * d, x * b1, a * e, x * (x - 1), d * e)))
    offset = max(t for t, _ in terms)
    weights = [math.exp(t - offset) for t, _ in terms]
    z = math.fsum(weights)
    keys = "N O N2 O2 NO NO_N O_N2 NO_O N_O2 NO_falling2 N2_O2".split()
    out: dict[str, float] = {}
    for i, key in enumerate(keys):
        out[key] = math.fsum(w * row[i] for w, (_, row) in zip(weights, terms, strict=True)) / z
    return out


def fe_canonical(temp: int, source: str) -> Record:
    """Finite ideal gas diagnostic, off ledger. No kinetics or box data enter."""
    eq = fe_equilibrium(temp, source)
    n, o = EB_N, 2 * EB_O2
    m = _fe_moments(n, o, eq["bN2"], eq["bO2"], eq["bNO"])
    q6 = m["NO_N"] / m["O_N2"]
    q7 = m["NO_O"] / m["N_O2"]
    q67 = m["NO_falling2"] / m["N2_O2"]
    checks = (
        (m["N"] + m["NO"] + 2 * m["N2"], n),
        (m["O"] + m["NO"] + 2 * m["O2"], o),
        (q6, eq["K6"]),
        (q7, eq["K7"]),
        (q67, eq["K6"] * eq["K7"]),
    )
    h.check(all(math.isclose(u, v, rel_tol=1e-9) for u, v in checks), "canonical inventory or moments")
    return dict(T=temp, source=source, **m, Q6=q6, Q7=q7, Q67=q67)


def fe_span(n: int) -> int:
    return max((i for i in FE_LOOKS if i <= n), default=n - n % 8)


def fe_score(temp: int, rows: list[Record]) -> Record:
    """Point comparisons are descriptive unless the separate feasibility screens pass."""
    n = fe_span(len(rows))
    if not n:
        raise ValueError("less than eight complete bins")
    use = rows[:n]
    late = use[3 * n // 4 :]
    m = len(late) * EB_STEPS
    total = {k: sum(row["sum_" + k] for row in late) for k in FE_SUMS}
    rates = {int(r["case"]): r for r in eb_read(Path("runs/2026-12-31_rm30_rates.tsv")) if int(r["T"]) == temp}
    k6, k7 = (Fraction(rates[c]["Kmodel"]) for c in (6, 7))
    target = Fraction(rates[7]["over_model"])
    out: Record = dict(T=temp, bins=len(rows), used=n, late_start_bin=3 * n // 4 + 1, ps=n * EB_STEPS * qct.DT / 1000)
    for key in FE_FIELDS:
        out["mean_" + key] = total[key] / m
        out["end_" + key] = use[-1][key]
    for key in FE_SUMS[7:]:
        out["late_" + key] = total[key]
    out.update(T_N=temperature(total["kin_N"], m, EB_N), T_O=temperature(total["kin_O"], m, 2 * EB_O2))
    peak = max(use, key=lambda r: r["peak_NO"])
    best = max(use, key=lambda r: r["sum_NO"])
    out.update(
        peak_NO=peak["peak_NO"],
        first_peak_tick=peak["first_tick"],
        best_bin=best["bin"],
        best_mean=best["sum_NO"] / EB_STEPS,
        tail_max=max(r["sum_NO"] for r in late) / EB_STEPS,
        peak_defect=max(r["max_defect"] for r in use),
    )
    for label, a, d, k, goal in (
        ("6", "NO_N", "O_N2", k6, Fraction(1)),
        ("7", "NO_O", "N_O2", k7, target),
        ("joint", "NO_NO", "N2_O2", k6 * k7, None),
    ):
        q = Fraction(total[a], total[d]) if total[d] else None
        out["Q" + label] = None if q is None else float(q)
        out["D" + label] = None if q is None else float(q / k)
        if goal is not None:
            out["point" + label] = "NA" if q is None else decision(q / (goal * k))
    out["turnover"] = fe_turnover(use)
    out["positive"] = all(total[k] > 0 for k in FE_SUMS[7:11])
    out["thermal"] = all(
        abs(2 * total["kin_" + element] * bath.KB_DEN - ref) * 10 <= ref
        for element, atoms in (("N", EB_N), ("O", 2 * EB_O2))
        for ref in (3 * air.DEN * m * atoms * bath.KB_NUM * temp,)
    )
    out["five_species"] = 20 * (total["other_N"] + total["other_O"]) <= m * len(EB_SP)
    # Difference of half-window means divided by max(1, whole mean).
    drift = {
        k: Fraction(2 * abs(2 * sum(r["sum_" + k] for r in late[: len(late) // 2]) - total[k]), max(m, total[k]))
        for k in FE_FIELDS[:5]
    }
    out.update(("drift_" + k, float(v)) for k, v in drift.items())
    out["stable"] = max(drift.values()) <= Fraction(1, 10)
    failures = [key for key in ("turnover", "positive", "thermal", "five_species", "stable") if not out[key]]
    out["failed_screens"] = ",".join(failures)
    out["result"] = "INCONCLUSIVE" if failures else "PASS" if out["point6"] == out["point7"] == "PASS" else "FAIL"
    return out


def fe_read_bins(path: Path) -> list[Record]:
    text_fields = ("chain", "obs_sha256", "receipt_sha256")
    floats = ("ps", "T_N", "T_O")
    return [
        {k: v if k in text_fields else float(v) if k in floats else int(v) for k, v in row.items()}
        for row in eb_read(path)
    ]


def fe_verify(root: Path, temp: int, bins: list[Record], ledger: Any) -> None:
    """Stream all block receipts. Emit only changes or nonconstant occupancy totals.

    Every omitted block repeats the previous endpoint eight times for accounting.
    The omitted pair sums must also exactly equal eight times its pair products.
    No statement about sub-block paths follows from those equal sums.
    """
    import json

    seed = eb_seed(temp, 0)
    receipt = hashlib.sha256()
    prev = fe_inventory(EB_N, 0, 0, EB_O2, 0)
    previous_error = 0
    with (root / f"{temp}.jsonl").open("rb") as src:
        for i, row in enumerate(bins, 1):
            h.check((row["T"], row["seed"], row["bin"], row["tick"]) == (temp, seed, i, i * EB_STEPS), "bin keys")
            sums = [0] * len(FE_SUMS)
            peak = 0
            entries = {6: 0, 7: 0}
            for tick in range((i - 1) * EB_STEPS + 8, i * EB_STEPS + 1, 8):
                raw = src.readline()
                receipt.update(raw)
                end, chain, errors, counts, totals, events, exchange = json.loads(raw)
                h.check(end == tick and len(errors) == 9 and errors[0] == previous_error, "receipt sequence")
                h.check(len(exchange) == (8 if tick == 8 else 0), "contact count")
                previous_error = errors[-1]
                peak = max(peak, *map(abs, errors))
                h.check(peak * 10 <= air.DEN, "receipt defect")
                for event in events:
                    if event[1] == 0:
                        entries[event[5]] += 1
                state = fe_inventory(*counts[:5])
                h.check(state[:7] == tuple(counts), "endpoint tokens")
                h.check(all(type(v) is int and v >= 0 for v in totals), "integer phase totals")
                h.check(
                    totals[0] + 2 * totals[2] + totals[4] + totals[5] == EB_N * 8
                    and totals[1] + 2 * totals[3] + totals[4] + totals[6] == 2 * EB_O2 * 8,
                    "phase tokens",
                )
                if state != prev or any(8 * v != t for v, t in zip(prev, totals[:-2], strict=True)):
                    ledger.writerow((tick, *counts[:5], *totals[:5]))
                prev = state
                for j, v in enumerate(totals):
                    sums[j] += v
            h.check(
                row["chain"] == chain
                and row["raw_bytes"] == src.tell()
                and row["receipt_sha256"] == receipt.hexdigest(),
                "receipt hash",
            )
            h.check(row["max_defect"] == peak and row["last_defect"] == previous_error, "defect summary")
            h.check(all(row[f"entries{c}"] == v for c, v in entries.items()), "crossing summary")
            h.check(tuple(row[k] for k in FE_FIELDS) == prev[:7], "last state")
            h.check([row["sum_" + k] for k in FE_SUMS] == sums, "occupancy summary")
            h.check(
                row["T_N"] == temperature(sums[-1], EB_STEPS, EB_N)
                and row["T_O"] == temperature(sums[-2], EB_STEPS, 2 * EB_O2),
                "kinetic summary",
            )
            h.check(i == len(bins) or i not in FE_LOOKS or not fe_turnover(bins[:i]), "stop rule")
        if len(bins) == FE_LOOKS[-1] or fe_turnover(bins):
            h.check(not src.read(1), "unexpected tail")


def fe_analyze(root: Path) -> None:
    fe_pins()
    data: list[Record] = []
    scores: list[Record] = []
    for temp in TEMPS:
        rows = fe_read_bins(root / f"{temp}_bins.tsv")
        path = root / f"{FE_NAME}_blocks_{temp}.tsv"
        with path.open("x", newline="") as stream:
            ledger = csv.writer(stream, delimiter="\t", lineterminator="\n")
            ledger.writerow(("tick", *FE_FIELDS[:5], *("sum_" + k for k in FE_FIELDS[:5])))
            fe_verify(root, temp, rows, ledger)
        scores.append(fe_score(temp, rows))
        data.extend(rows)
        print(h.canonical(scores[-1]).decode())
        print(path.name, path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())
    save(root / f"{FE_NAME}_series.tsv", data)
    save(root / f"{FE_NAME}_scores.tsv", scores)
    verdicts = {s["result"] for s in scores}
    print("RM-32 law 16 dry run", "FAIL" if "FAIL" in verdicts else "PASS" if verdicts == {"PASS"} else "INCONCLUSIVE")


GA_NAME = "2026-12-31_rm33"
GA_PIN = "96cceaaebd651320b01903e165971399afbf7c35123c677410a29466f17e7b17"
GA_SIDE, GA_N, GA_O = 28, 158, 42
GA_SP = (air.N,) * GA_N + (b.O,) * GA_O
GA_PAIRS = tuple((i, i + 1) for i in (*range(0, 150, 2), *range(158, 196, 2)))
GA_SPECIES = FE_FIELDS[:5]
GA_PERIOD, GA_BINS, GA_CPU = 1024, 192, 1480
GA_REPS = range(4)
GA_MASSES = (air.MASS[air.N], air.MASS[b.O])
GA_MOL_MASS = (*GA_MASSES, 2 * GA_MASSES[0], 2 * GA_MASSES[1], sum(GA_MASSES))


def ga_pins() -> None:
    fe_pins()
    for suffix, pin in (
        ("rm33_REGISTRATION.md", GA_PIN),
        ("rm30_thermo.tsv", FE_THERMO_PIN),
        ("rm31_rates.tsv", "6d853407d5ef9d3e88f4d8996a492fc933ec9805ca8463094a79d3b2bae81f16"),
        ("rm32_series.tsv", "07fa00f61394069e34332b86e156e9a3d959556c9ee1ee660a8fd3655219e16e"),
        ("rm32_scores.tsv", "b757e9e37856776db5146bc3aa3a51d80cd6e0b3ad13fb28770d9b84b6fdbd54"),
    ):
        h.check(hashlib.sha256(Path("runs/2026-12-31_" + suffix).read_bytes()).hexdigest() == pin, suffix)
    h.check((law21.LAW, law21.RULESET) == (21, 0x434D0014), "wrong surface")


def ga_reference(temp: int, source: str) -> Record:
    """Absolute association constants close the two exchange equations."""
    k6, k7, nn, oo, no = fe_constants(temp, "model" if source == "bare" else source)
    if source == "bare":
        row = next(r for r in eb_read(FE_THERMO) if int(r["T"]) == temp)
        qo = float(row["QO"])
        nn, oo, no = nn * 16, oo * qo**2 / 3, no * 4 * qo / float(row["QNO"])
        k6, k7 = no / nn, no / oo
    nn, oo, no = (v * (64 / GA_SIDE) ** 3 for v in (nn, oo, no))
    counts = _air_solution(GA_N, GA_O, nn, oo, no)
    m = _fe_moments(GA_N, GA_O, nn, oo, no)
    n, o, n2, o2, x = counts
    for left, right in (
        (n + 2 * n2 + x, GA_N),
        (o + 2 * o2 + x, GA_O),
        (x * n / (n2 * o), k6),
        (x * o / (n * o2), k7),
        (m["NO_N"] / m["O_N2"], k6),
        (m["NO_O"] / m["N_O2"], k7),
    ):
        h.check(math.isclose(left, right, rel_tol=1e-9), "RM-33 mass action")
    out = dict(T=temp, source=source, K6=k6, K7=k7, Bnn=nn, Boo=oo, Bno=no)
    out.update(zip(GA_SPECIES, counts, strict=True))
    out.update(("finite_" + k, v) for k, v in m.items())
    rates = {
        int(r["case"]): float(r["k"]) for r in eb_read(Path("runs/2026-12-31_rm31_rates.tsv")) if int(r["T"]) == temp
    }
    for case, key in ((6, "O_N2"), (7, "N_O2"), (-7, "NO_O")):
        out[f"per_ps_{case}"] = rates[case] * m[key] * 1e12 / GA_SIDE**3 if source == "model" else None
    return out


def ga_references() -> list[Record]:
    ga_pins()
    return [ga_reference(t, src) for t in TEMPS for src in ("model", "JANAF", "bare")]


def ga_inventory(c: h.Census) -> h.Row:
    n, o, n2, o2, no = len(c.free_n), len(c.free_o), c.n2, len(c.o2), len(c.no)
    other_n, other_o = GA_N - n - 2 * n2 - no, GA_O - o - 2 * o2 - no
    h.check(min(other_n, other_o) >= 0, "RM-33 residuals")
    return n, o, n2, o2, no, other_n, other_o, n * o2, no * o


GA_SUMS = (*FE_FIELDS, "N_O2", "NO_O", "K_N", "K_O")
GA_COM = tuple(f"{name}_{s}" for name in ("samples", "p2") for s in GA_SPECIES)
GA_ACCOUNT = ("heat_O", "heat_N", "Px_O", "Py_O", "Pz_O", "Px_N", "Py_N", "Pz_N")


def ga_sample(snap: h.Snapshot, graph: set[b.Edge], inventory: h.Row) -> h.Row:
    """Exact pre-contact particle counts and squared total centered momenta."""
    pairs = h.isolated_pairs(snap, GA_SP)
    u = b.plus(tuple(snap.vectors(1)), tuple(snap.vectors(2)))
    used = {v for edge in graph for v in edge}
    counts, p2 = [0] * 5, [0] * 5
    for i, vec in enumerate(u):
        if i not in used:
            k = int(i >= GA_N)
            counts[k] += 1
            p2[k] += b.dot(vec, vec)
    for i, j in pairs:
        k = 2 if j < GA_N else 3 if i >= GA_N else 4
        counts[k] += 1
        p2[k] += sum((a + c) ** 2 for a, c in zip(u[i], u[j], strict=True))
    h.check(tuple(counts) == inventory[:5], "RM-33 endpoint census")
    return *counts, *p2


def ga_boundary(snap: h.Snapshot, tick: int) -> None:
    f = law21.Frame(GA_SIDE * b.Q, GA_SP, tuple(snap.vectors(0)), tuple(snap.vectors(1)), tick)
    h.check(f.forces().kick == tuple(snap.vectors(2)), "RM-33 kick")
    h.check(air._numerator(f) == snap.end[0] and f.momentum() == h.total_p(snap.end), "RM-33 E,P")


def ga_counts(
    graph: set[b.Edge],
    counts: h.Row,
    edits: tuple[h.Row, ...],
    snap: h.Snapshot,
    tick: int,
) -> tuple[h.Row, h.Row]:
    if not edits:
        h.check(all((r[10], r[13], r[9]) == (counts[0], counts[1], counts[4]) for r in snap.rows[1:]), "census")
        return counts, tuple(v * 8 for v in counts)
    changes = iter(h.census_changes(GA_SP, tuple(graph), edits))
    next(changes)
    updated = {c.tick: ga_inventory(c) for c in changes}
    for t, add, i, j in edits:
        h.check(tick < t <= tick + 8 and add in (0, 1), "law 21 observer")
        (graph.add if add else graph.remove)((i, j))
    phases: list[h.Row] = []
    for t, row in enumerate(snap.rows[1:], tick + 1):
        counts = updated.get(t, counts)
        h.check((row[10], row[13], row[9]) == (counts[0], counts[1], counts[4]), "change census")
        phases.append(counts)
    return counts, tuple(map(sum, zip(*phases, strict=True)))


def ga_run(task: tuple[Path, int, int]) -> None:
    root, temp, rep = task
    started = time.process_time()
    ga_pins()
    seed = eb_seed(temp, rep)
    initial = geometry(rep, temp, rm33=True)
    h.check(isinstance(initial, law21.Frame), "RM-33 requires saddle")
    engine = h.Engine(initial, temp, seed)
    try:
        ga_integrate(root, temp, rep, seed, initial, engine, started)
    finally:
        engine.close()


def ga_integrate(
    root: Path,
    temp: int,
    rep: int,
    seed: int,
    initial: air.Frame,
    engine: h.Engine,
    started: float,
) -> None:
    stem = f"{temp}_{rep}"
    rule = bath.SpeciesRadialLaw(seed, GA_PERIOD, temp, temp)
    snap = engine.run(0)
    ga_boundary(snap, 0)
    graph = set(GA_PAIRS)
    h.check(not engine.observe() and set(h.isolated_pairs(snap, GA_SP)) == graph, "RM-33 genesis")
    counts = ga_inventory(next(h.census_changes(GA_SP, GA_PAIRS, ())))
    chain = hashlib.sha256(
        b"st-rm33-law21" + bytes.fromhex(GA_PIN) + bytes.fromhex(initial.root()) + h.canonical((temp, seed))
    ).digest()
    origin: h.Row = ()
    account: h.Row = (0,) * 8
    init: h.Row = ()
    tick = 0
    bins: list[Record] = []
    path = root / f"{stem}_raw.tsv"
    with path.open("xb") as dst, (root / f"{stem}_edits.tsv").open("x") as changes:
        dst.write(b"tick\tchain\tdefect\tmax_abs\tphase_sums\tend\theat_recoil_delta\tcom\tedits\n")
        changes.write("tick\tadd\ti\tj\n")
        for index in range(1, GA_BINS + 1):
            sums = [0] * len(GA_SUMS)
            moments = [0] * len(GA_COM)
            peak = 0
            for _ in range(EB_STEPS // 8):
                if time.process_time() - started >= GA_CPU:
                    break
                prev = snap.end
                delta: h.Row = ()
                sample: h.Row = ()
                momentum = None
                if tick % GA_PERIOD == 0:
                    draw = h.draw_row(rule, GA_SP, tick, temp)
                    momentum, delta = h.contact(snap, GA_SP, draw, True)
                    if tick:
                        account = tuple(a + d for a, d in zip(account, delta, strict=True))
                    else:
                        init = delta
                snap = engine.run(8, momentum)
                h.check(not engine.events, "entry on saddle")
                if delta:
                    h.check_contact(prev, snap.rows[0], delta)
                else:
                    h.check(prev == snap.rows[0], "boundary")
                if not tick:
                    origin = snap.rows[0]
                errors = tuple(h.audit(row, origin, account) for row in snap.rows)
                high = max(map(abs, errors))
                peak = max(peak, high)
                edits = tuple(h.observations(engine.observe()))
                for e in edits:
                    changes.write("\t".join(map(str, e)) + "\n")
                counts, occ = ga_counts(graph, counts, edits, snap, tick)
                tick += 8
                total = (*occ, sum(r[2] for r in snap.rows[1:]), sum(r[1] for r in snap.rows[1:]))
                for j, v in enumerate(total):
                    sums[j] += v
                if tick % GA_PERIOD == 0:
                    sample = ga_sample(snap, graph, counts)
                    for j, v in enumerate(sample):
                        moments[j] += v
                chain = h.commit(chain, tick, snap, list(edits), account, delta)
                dst.write(
                    b"\t".join(
                        (
                            str(tick).encode(),
                            chain.hex().encode(),
                            str(errors[-1]).encode(),
                            str(high).encode(),
                            h.canonical(total),
                            h.canonical(counts[:7]),
                            h.canonical(delta),
                            h.canonical(sample),
                            h.canonical(edits),
                        )
                    )
                    + b"\n"
                )
            else:
                if index == 1 or index % 32 == 0:
                    ga_boundary(snap, tick)
                data: Record = dict(
                    T=temp,
                    rep=rep,
                    seed=seed,
                    bin=index,
                    tick=tick,
                    chain=chain.hex(),
                    max_defect=peak,
                    defect=errors[-1],
                    raw_bytes=dst.tell(),
                )
                data.update(zip(FE_FIELDS, counts[:7], strict=True))
                data.update(zip(GA_ACCOUNT, account, strict=True))
                data.update(zip(GA_COM, moments, strict=True))
                data.update(("sum_" + k, v) for k, v in zip(GA_SUMS, sums, strict=True))
                bins.append(data)
                dst.flush()
                if index == 1 or index % 16 == 0:
                    print(stem, index, "cpu_s", round(time.process_time() - started, 3), flush=True)
                continue
            break
    h.check(bool(bins), "no bins")
    ga_boundary(snap, tick)
    save(root / f"{stem}_bins.tsv", bins)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    summary = dict(
        T=temp,
        rep=rep,
        seed=seed,
        genesis=initial.root(),
        initial_delta=h.canonical(init).decode(),
        bins=len(bins),
        ticks=tick,
        chain=chain.hex(),
        raw_bytes=path.stat().st_size,
        raw_sha256=digest,
        cpu_seconds=round(time.process_time() - started, 6),
    )
    save(root / f"{stem}_audit.tsv", [summary])
    print(stem, "complete", h.canonical(summary).decode(), flush=True)


def ga_events(sp: air.Species, initial: tuple[b.Edge, ...], edits: list[h.Row], start: int, stop: int) -> list[h.Row]:
    """Only the registered 2048-phase window decides RM-33."""
    return [e for e in _ga_replacements(sp, initial, edits, start, stop) if e[1] - e[0] <= 2048]


def _ga_replacements(
    sp: air.Species, initial: tuple[b.Edge, ...], edits: list[h.Row], start: int, stop: int
) -> list[h.Row]:
    """Same-ID replacements wholly in (start, stop], including quiet margins.

    Replay from genesis even for a late window. Each history entry holds
    (tick, gain, partner, prior degree). Histories are ordered by tick only.
    """
    from bisect import bisect_left, bisect_right
    from itertools import pairwise
    from operator import itemgetter

    h.check(0 <= start < stop and set(sp) <= {air.N, b.O}, "event window or species")
    graph = set(initial)
    degree = [0] * len(sp)
    h.check(len(graph) == len(initial), "duplicate initial edge")
    for i, j in initial:
        h.check(0 <= i < j < len(sp) and not degree[i] and not degree[j], "initial dimers")
        degree[i] = degree[j] = 1
    history: list[list[h.Row]] = [[] for _ in sp]
    previous = 0
    seen: set[b.Edge] = set()
    for tick, gain, i, j in edits:
        h.check(0 < tick >= previous and gain in (0, 1) and 0 <= i < j < len(sp), "event edit")
        if tick != previous:
            seen.clear()
        previous = tick
        edge = i, j
        h.check(edge not in seen and (edge in graph) != bool(gain), "event transition")
        seen.add(edge)
        if gain:
            graph.add(edge)
        else:
            graph.remove(edge)
        for u, v in ((i, j), (j, i)):
            history[u].append((tick, gain, v, degree[u]))
            degree[u] += 2 * gain - 1

    events: list[h.Row] = []
    by_tick = itemgetter(0)
    for center, changes in enumerate(history):
        if sp[center] != b.O:
            continue
        for (first, gain, i, _), (last, added, j, _) in pairwise(changes):
            lo, hi = first - 128, last + 128
            if lo <= start or hi > stop or gain == added or sp[i] == sp[j]:
                continue
            # The only permitted edits in the padded interval are this pair.
            # Valid replay plus these initial degrees imply the exact incoming
            # and outgoing isolated species, even if gain precedes loss.
            for atom, count, before in ((center, 2, 1), (i, 1, 1 - gain), (j, 1, 1 - added)):
                rows = history[atom]
                left = bisect_left(rows, lo, key=by_tick)
                right = bisect_right(rows, hi, key=by_tick)
                if right - left != count or rows[left][3] != before:
                    break
            else:
                n, o, forward = (i, j, gain) if sp[i] == air.N else (j, i, added)
                events.append((first, last, forward, n, center, o))
    return sorted(events)


def ga_gap_audit(path: Path, edits: dict[tuple[int, int], list[h.Row]], start: int, end: int) -> None:
    """Post hoc description of candidates excluded by lag alone. Never used for scoring."""
    with path.open("x") as dst:
        dst.write("T\trep\tfirst\tlast\tforward\tN\tshared_O\tother_O\tlate\tgap\tgap_fs\toverlap\tcontacts\n")
        for (temp, rep), changes in sorted(edits.items()):
            for e in _ga_replacements(GA_SP, GA_PAIRS, changes, 0, end):
                first, last, _, _, center, _ = e
                gap = last - first
                if gap <= 2048:
                    continue
                # A gain before a release leaves both buffered links present.
                (overlap,) = (gain for t, gain, i, j in changes if t == first and center in (i, j))
                contacts = (last - 1) // GA_PERIOD - (first - 1) // GA_PERIOD
                row = (temp, rep, *e, int(first - 128 > start), gap, gap * qct.DT, overlap, contacts)
                dst.write("\t".join(map(str, row)) + "\n")


def ga_simulate(root: Path, jobs: int) -> None:
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(max_workers=min(2 * len(GA_REPS), jobs)) as pool:
        list(pool.map(ga_run, [(root, t, i) for i in GA_REPS for t in TEMPS]))


def ga_rows(path: Path) -> list[Record]:
    return [{k: v if k == "chain" else int(v) for k, v in row.items()} for row in eb_read(path)]


def ga_verify(root: Path, stem: str, rows: list[Record], audit: Record) -> list[h.Row]:
    """Read the raw table again, independently of the native engine and the bin accumulator."""
    import json

    edits: list[h.Row] = []
    account = [0] * 8
    digest = hashlib.sha256()
    n = 0
    with (root / f"{stem}_raw.tsv").open("rb") as stream:
        digest.update(stream.readline())
        for n, line in enumerate(stream, 1):
            digest.update(line)
            tick, chain, defect, peak, phase_raw, end_raw, delta_raw, sample_raw, edits_raw = line.split(b"\t")
            t = n * 8
            if n == 1:
                audit["first_chain"] = chain.decode()
            if (t - 8) % EB_STEPS == 0:
                sums = [0] * len(GA_SUMS)
                moments = [0] * len(GA_COM)
                high = 0
            h.check(int(tick) == t and abs(int(defect)) <= int(peak) <= air.DEN // 10, "block audit")
            high = max(high, int(peak))
            phase, end = json.loads(phase_raw), json.loads(end_raw)
            h.check(all(type(v) is int and v >= 0 for v in phase + end), "phase integers")
            for values, duration in ((phase, 8), (end, 1)):
                h.check(values[0] + 2 * values[2] + values[4] + values[5] == GA_N * duration, "N supply")
                h.check(values[1] + 2 * values[3] + values[4] + values[6] == GA_O * duration, "O supply")
            for j, amount in enumerate(phase):
                sums[j] += amount
            if (t - 8) % GA_PERIOD == 0:
                delta = json.loads(delta_raw)
                if t == 8:
                    h.check(delta == json.loads(audit["initial_delta"]), "initial delta")
                else:
                    account = [v + d for v, d in zip(account, delta, strict=True)]
            else:
                h.check(delta_raw == b"[]", "extra bath")
            if t % GA_PERIOD == 0:
                sample = json.loads(sample_raw)
                h.check(sample[:5] == end[:5] and all(v >= 0 for v in sample), "particle sample")
                moments = [u + v for u, v in zip(moments, sample, strict=True)]
            else:
                h.check(sample_raw == b"[]", "extra sample")
            if edits_raw != b"[]\n":
                for change in json.loads(edits_raw):
                    h.check(t - 8 < change[0] <= t, "edit time")
                    edits.append(tuple(change))
            if t % EB_STEPS == 0:
                row = rows[t // EB_STEPS - 1]
                h.check(row["tick"] == t and row["raw_bytes"] == stream.tell(), "bin extent")
                h.check(row["defect"] == int(defect) and row["max_defect"] == high, "bin energy")
                h.check(row["chain"] == chain.decode(), "bin chain")
                for keys, values in ((GA_ACCOUNT, account), (GA_COM, moments), (FE_FIELDS, end)):
                    h.check([row[k] for k in keys] == values, "bin ledger")
                h.check([row["sum_" + k] for k in GA_SUMS] == sums, "bin phase sums")
        h.check(audit["raw_sha256"] == digest.hexdigest() and stream.tell() == int(audit["raw_bytes"]), "raw hash")
    h.check(n * 8 == int(audit["ticks"]) and len(rows) == n * 8 // EB_STEPS == int(audit["bins"]), "length")
    h.check(n > 0 and chain.decode() == audit["chain"], "final chain")
    sidecar = [tuple(map(int, x.values())) for x in eb_read(root / f"{stem}_edits.tsv")]
    h.check(edits == sidecar, "buffered edge edits")
    return edits


def ga_thermal(total_p2: int, mass: int, observations: int) -> float | None:
    """COM kinetic temperature, in the same cross units as temperature()."""
    if not observations:
        return None
    return float(Fraction(2 * total_p2 * bath.KB_DEN, 3 * 1024 * b.U * mass * observations * bath.KB_NUM))


def ga_window(rows: list[Record]) -> Record:
    """Combine sums before ratios. Missing particle samples have no temperature."""
    out: Record = {}
    steps = len(rows) * EB_STEPS
    for k in FE_FIELDS:
        out["mean_" + k] = sum(p["sum_" + k] for p in rows) / steps
    for k in ("N_O2", "NO_O"):
        out["pairs_" + k] = sum(p["sum_" + k] for p in rows)
    for k, count in (("N", GA_N), ("O", GA_O)):
        out["element_" + k] = temperature(sum(p["sum_K_" + k] for p in rows), steps, count)
    for k, mass in zip(GA_SPECIES, GA_MOL_MASS, strict=True):
        samples = sum(p["samples_" + k] for p in rows)
        out["samples_" + k] = samples
        out["T_" + k] = ga_thermal(sum(p["p2_" + k] for p in rows), mass, samples)
    return out


def ga_balance(counts: list[tuple[int, int]]) -> Record:
    """SE conditional on the number of exchanges. Replica SE estimates dispersion of the sum."""
    import statistics

    if len(counts) < 2 or any(type(v) is not int or v < 0 for pair in counts for v in pair):
        raise ValueError("independent count pairs")
    f, r = map(sum, zip(*counts, strict=True))
    n = f + r
    se = math.sqrt(n)
    replica_se = statistics.stdev([a - c for a, c in counts]) * math.sqrt(len(counts))
    contributors = sum(a + c > 0 for a, c in counts)
    gate = "NA" if not n else "PASS" if (f - r) ** 2 <= 9 * n else "FAIL"
    return dict(
        F=f,
        R=r,
        SE=se,
        z=(f - r) / se if n else None,
        replica_SE=replica_se,
        contributors=contributors,
        balance_gate=gate,
        powered=n >= 20 and contributors >= 2,
    )


def ga_classify(temp: int, row: Record) -> str:
    temps = [row["T_" + s] for s in GA_SPECIES] + [row["element_N"], row["element_O"]]
    row["thermal"] = all(v is not None and 97 * temp <= 100 * v <= 103 * temp for v in temps)
    row["inventory"] = row["mean_other_N"] + row["mean_other_O"] <= 0.05 * len(GA_SP)
    row["exposed"] = min(row["pairs_N_O2"], row["pairs_NO_O"]) > 0
    row["plateau"] = row["drift_NO"] <= 0.2
    row["NO_ratio"] = row["mean_NO"] / row["model_NO"]
    row["NO_gate"] = "PASS" if 0.5 <= row["NO_ratio"] <= 2 else "FAIL"
    if not all(row[k] for k in ("powered", "thermal", "inventory", "exposed", "plateau")):
        return "INCONCLUSIVE"
    return "PASS" if row["NO_gate"] == row["balance_gate"] == "PASS" else "FAIL"


def ga_score(temp: int, bins: int, rows: list[Record], counts: list[tuple[int, int]]) -> Record:
    import statistics

    h.check(bins >= 8 and bins % 8 == 0 and len(counts) == len(GA_REPS), "insufficient RM-33 bins or replicas")
    late = [p for p in rows if 3 * bins // 4 < p["bin"] <= bins]
    h.check(
        sorted((p["rep"], p["bin"]) for p in late) == list(product(GA_REPS, range(3 * bins // 4 + 1, bins + 1))),
        "incomplete window",
    )
    a, c = (ga_window([p for p in late if (p["bin"] > 7 * bins // 8) == second]) for second in (False, True))
    row = dict(
        T=temp,
        bins=bins,
        late_ps=bins * EB_STEPS * qct.DT / 4000,
        model_NO=ga_reference(temp, "model")["NO"],
        **ga_window(late),
        **ga_balance(counts),
    )
    for key in ("N", "O", "NO"):
        x, y = a["mean_" + key], c["mean_" + key]
        row["first_" + key], row["second_" + key] = x, y
        row["drift_" + key] = abs(x - y) * 2 / (x + y) if x + y else 0
    no = [ga_window([p for p in late if p["rep"] == i])["mean_NO"] for i in GA_REPS]
    row["NO_replica_SE"] = statistics.stdev(no) / math.sqrt(len(no))
    row["result"] = ga_classify(temp, row)
    return row


def ga_analyze(root: Path) -> None:
    ga_pins()
    audits: list[Record] = []
    edits: dict[tuple[int, int], list[h.Row]] = {}
    series: dict[int, list[Record]] = {t: [] for t in TEMPS}
    for temp, rep in product(TEMPS, GA_REPS):
        stem = f"{temp}_{rep}"
        (audit,) = eb_read(root / f"{stem}_audit.tsv")
        rows = ga_rows(root / f"{stem}_bins.tsv")
        h.check(audit["genesis"] == geometry(rep, temp, rm33=True).root(), "genesis hash")
        h.check(
            all(
                (r["T"], r["rep"], r["seed"], r["bin"]) == (temp, rep, eb_seed(temp, rep), i)
                for i, r in enumerate(rows, 1)
            ),
            "series identity",
        )
        edits[temp, rep] = ga_verify(root, stem, rows, audit)
        series[temp].extend(rows)
        audits.append(audit)
        print("verified", stem, audit["raw_sha256"], flush=True)
    span = min(int(p["bins"]) for p in audits) // 8 * 8
    h.check(span >= 8, "INCONCLUSIVE: fewer than eight complete common bins")
    end = span * EB_STEPS
    start = end * 3 // 4
    prefix = root / GA_NAME
    scores: list[Record] = []
    replicas: list[Record] = []
    approach: list[Record] = []
    with Path(f"{prefix}_edits.tsv").open("x") as dst, Path(f"{prefix}_events.tsv").open("x") as log:
        dst.write("T\trep\ttick\tadd\ti\tj\n")
        log.write("T\trep\tfirst\tlast\tforward\tN\tshared_O\tother_O\tlate\n")
        for temp in TEMPS:
            data = series[temp]
            save(Path(f"{prefix}_series_{temp}.tsv"), data)
            counts: list[tuple[int, int]] = []
            for rep in GA_REPS:
                history = edits[temp, rep]
                for change in history:
                    dst.write("\t".join(map(str, (temp, rep, *change))) + "\n")
                events = ga_events(GA_SP, GA_PAIRS, history, 0, end)
                late = ga_events(GA_SP, GA_PAIRS, history, start, end)
                for e in events:
                    log.write("\t".join(map(str, (temp, rep, *e, int(e in late)))) + "\n")
                f = sum(e[2] for e in late)
                counts.append((f, len(late) - f))
                r = [p for p in data if p["rep"] == rep and p["bin"] <= span]
                obs = ga_window(r[3 * span // 4 :])
                all_f = sum(e[2] for e in events)
                replicas.append(
                    dict(
                        T=temp,
                        rep=rep,
                        full_F=all_f,
                        full_R=len(events) - all_f,
                        F=f,
                        R=len(late) - f,
                        max_defect_eV=max(p["max_defect"] for p in r) / air.DEN,
                        heat_eV=(r[-1]["heat_N"] + r[-1]["heat_O"]) / air.DEN,
                        **obs,
                    )
                )
            for index in range(1, span + 1):
                points = [p for p in data if p["bin"] == index]
                obs = ga_window(points)
                approach.append(
                    dict(T=temp, bin=index, end_ps=index * EB_STEPS * qct.DT / 1000, late=index > 3 * span // 4, **obs)
                )
            scores.append(ga_score(temp, span, data, counts))
            print(h.canonical(scores[-1]).decode())
    for name, table in (("audit", audits), ("replicas", replicas), ("approach", approach), ("scores", scores)):
        save(Path(f"{prefix}_{name}.tsv"), table)
    ga_gap_audit(Path(f"{prefix}_excluded.tsv"), edits, start, end)
    print("RM-33", ga_verdict(scores))


def ga_verdict(scores: list[Record]) -> str:
    h.check(tuple(s["T"] for s in scores) == TEMPS, "both temperatures required")
    results = {r["result"] for r in scores}
    return "INCONCLUSIVE" if "INCONCLUSIVE" in results else "PASS" if results == {"PASS"} else "FAIL"


# RM-35. A single local collision cell. Never feed forecast rates or K to a trial.
HA_NAME = "2026-12-31_rm35"
HA_PIN = "8b68ebb2a237403922fc81045869255461ef082a6c7d6ba1c4a4f6aa51733667"
HA_RATES = "a6bae05f9bb043a5fae0d69ea232a6da04a20ea21d6e69085684566a108db5dd"
HA_G = {
    **FE_JANAF,  # 1 bar, kJ/mol, NIST-JANAF N-002, O-001 and N-005
    3500: (244.915, 20.555, 46.239), 4000: (210.695, -13.270, 40.132),
    4500: (176.285, -47.133, 34.124), 5000: (141.670, -81.025, 28.218),
    5500: (106.829, -114.940, 22.416), 6000: (71.742, -148.869, 16.724),
}
HA_CASES = (6, 7, -6, -7)
HA_LIMIT = 1 << 30
HA_SPEED = HA_LIMIT / (16 * b.Q * 8 * qct.DT)
HA_C = math.pi * 9e-9 * HA_SPEED
HA_TOT = 16
HA_GRID = 8192


@cache
def ha_q(t: int) -> tuple[Fraction, Fraction]:
    with localcontext() as ctx:
        ctx.prec = 50
        qo = 5 + 3 * (Decimal("-227.8") / t).exp() + (Decimal("-326.6") / t).exp()
        qno = 2 + 2 * (Decimal("-177.1") / t).exp()
        return Fraction(round(qo * 10**12), 10**12), Fraction(round(qno * 10**12), 10**12)


def ha_active(t: int) -> dict[int, Fraction]:
    o, no = ha_q(t)
    return {6: 3 / o, 7: Fraction(1, 2), -6: 3 / (4 * no), -7: 6 / (o * no)}


def ha_counts(x: int) -> tuple[int, int, int, int, int]:
    if not 0 <= x <= 9:
        raise ValueError("NO count")
    n = x % 2
    nn = (32 - n - x) // 2
    return n, 1 - n, nn, 20 - nn - x, x


def ha_ref(t: int, source: str) -> Record:
    k6, k7, nn, oo, no = fe_constants(t, source, rm35=True)
    full = _air_solution(32, 9, nn, oo, no)
    terms: list[tuple[float, tuple[int, ...]]] = []
    for x in range(10):
        n, o, y, z, _ = ha_counts(x)
        w = nn**y * oo**z * no**x / (math.factorial(y) * math.factorial(z) * math.factorial(x))
        terms.append((w, (n, o, y, z, x, o * y, n * z, n * x, o * x)))
    denom = math.fsum(v for v, _ in terms)
    names = (*GA_SPECIES, "O_N2", "N_O2", "N_NO", "O_NO")
    mom = {s: math.fsum(v * a[i] for v, a in terms) / denom for i, s in enumerate(names)}
    h.check(math.isclose(mom["N_NO"], k6 * mom["O_N2"], rel_tol=1e-10), "conditional K6")
    h.check(math.isclose(mom["O_NO"], k7 * mom["N_O2"], rel_tol=1e-10), "conditional K7")
    return dict(T=t, source=source, K6=k6, K7=k7, bN2=nn, bO2=oo, bNO=no,
                **dict(zip(GA_SPECIES, full, strict=True)), p_bar=sum(full) * FE_KB_SI * t / (1e5 * 14**3 * 1e-30),
                **{f"cell_{s}": v for s, v in mom.items()})


def ha_plan() -> tuple[list[Record], list[Record], Record]:
    rates = Path("runs/2026-12-31_rm34_rates.tsv")
    for p, pin in ((Path(f"runs/{HA_NAME}_REGISTRATION.md"), HA_PIN), (rates, HA_RATES), (FE_THERMO, FE_THERMO_PIN)):
        h.check(hashlib.sha256(p.read_bytes()).hexdigest() == pin, str(p))
    measured = {(int(r["case"]), int(r["T"])): float(r["k"]) for r in eb_read(rates)}
    refs = [ha_ref(t, src) for t in HA_G for src in ("model", "JANAF")]
    plan: list[Record] = []
    for ref in refs[::2]:
        t = ref["T"]
        active = ha_active(t)
        prob: dict[int, float] = {}
        project: Record = {}
        draws = paths = 0.0
        for c, pair in zip(HA_CASES, ("O_N2", "N_O2", "N_NO", "O_NO"), strict=True):
            a, d = measured[c, 2500], measured[c, 3000]
            k = a * (d / a) ** ((1 / t - 1 / 2500) / (1 / 3000 - 1 / 2500))
            project[f"k{c}"] = k
            chance = ref["cell_" + pair] / 20
            prob[c] = chance * k / HA_C
            draws += chance * float(active[c])
            speed = math.sqrt(8 * qct.KB * t / (math.pi * qct.AMU * qct.air_mu(abs(c), reverse=c < 0)))
            z = max(0, ({6: 3.280519, -7: 1.411661}.get(c, 0.0) - 0.10) / (qct.KB * t))
            survive = min(1.0, 1.5 * math.exp(-z) * (1 + z + z**2 / 2 + z**3 / 6))
            paths += chance * float(active[c]) * speed / HA_SPEED * survive
        cost = 8e-6 + 350e-6 * draws + 0.020 * paths
        cap = HA_GRID * math.floor(12000 / (cost * HA_TOT * HA_GRID))
        p6, p7 = prob[6] + prob[-6], prob[7] + prob[-7]
        limit = cap * HA_TOT / 4
        length = min(cap, HA_GRID * math.ceil(280 * 4 / (HA_TOT * HA_GRID * (p6 + p7))))
        late = length * HA_TOT / 4
        eligible = (limit * (p6 + p7) >= 200 and limit * min(p6, p7) >= 20
                    and 0 < ref["NO"] < 8 and 0 < ref["cell_NO"] < 8)
        plan.append(dict(T=t, **project, C=HA_C, connections=draws, integrated=paths, seconds_per_trial=cost,
                         cap_L=cap, cap_events=limit * (p6 + p7), L=length, CPU_s=cost * length * HA_TOT,
                         late6=late * p6, late7=late * p7, late_total=late * (p6 + p7), eligible=eligible))
    return refs, plan, next((r for r in plan if r["eligible"]), {})


def ha_arm(root: Path, stage: str, jobs: int) -> None:
    refs, plan, pick = ha_plan()
    if stage in ("all", "references"):
        save(root / f"{HA_NAME}_equilibrium.tsv", refs)
        save(root / f"{HA_NAME}_plan.tsv", plan)
        print("RM-35 selection", pick)
    if not pick:
        raise ValueError("RM-35 infeasible")
    if stage in ("all", "simulate"):
        ha_simulate(root, pick["T"], pick["L"], jobs)
    if stage in ("all", "analyze"):
        ha_analyze(root, pick["T"], pick["L"])


HA_DEPTH = {k: int(Fraction(air.PARAM[k][0]) * 10**6) for k in (2, 4, 5)}
HA_KINDS = {6: (5, 4), 7: (2, 4), -6: (4, 5), -7: (4, 2)}
HA_ID = tuple[int, int, int]


@cache
def ha_sampler() -> Any:
    import ctypes as ct
    import sys

    if sys.byteorder != "little":
        return None
    try:
        fn = ct.CDLL(str(Path(__file__).with_name("_air_draw.so"))).air_draw_triad
    except (OSError, AttributeError):
        return None
    fn.argtypes = [ct.c_uint64] * 5 + [ct.c_uint, h.LP]
    fn.restype = ct.c_int
    return fn


def ha_draw(rule: bath.SpeciesRadialLaw, t: int, tick: int, ids: HA_ID, sp: air.Species,
            fast: bool = True) -> h.Vecs:
    # Full branch is independent of the previous U. Never replace a radial contact.
    if tick % 16 or rule.period != 16 or len(set(ids)) != 3 or min(ids) < 0 or max(ids) >= 41:
        raise ValueError("RM-35 contact")
    fn = ha_sampler() if fast and t == 4500 else None
    if fn is None:
        return tuple(rule.synced_mass(tick, i, air.MASS[e], t, b.ZERO) for i, e in zip(ids, sp, strict=True))
    out = (h.L * 9)()
    mask = sum((e == air.N) << j for j, e in enumerate(sp))
    h.check(fn(rule.seed, tick, *ids, mask, out) == 0, "native RA02")
    return tuple((out[j], out[j+1], out[j+2]) for j in (0, 3, 6))


def ha_sheet(sp: air.Species, rep: int, trial: int) -> tuple[int, int]:
    if not 0 <= rep < HA_TOT or not 0 < trial < 2**36:
        raise ValueError("RM-35 address")
    first = 256 * ((rep << 36) + trial)
    for nonce in range(first, first + 256):
        sheet = law22.draw(sp, 0, nonce)
        if sheet in (2, 3, 4):
            return nonce, sheet
    raise ArithmeticError("RM-35 mark exhaustion")


def ha_start(rep: int) -> tuple[air.Species, list[b.Edge], int]:
    if not 0 <= rep < HA_TOT:
        raise ValueError("replica")
    n, o = air.N, b.O
    sp = (n, n) * 16 + (o, o) * 4 if rep < 8 else (n, n) * 12 + (n, o) * 8
    return (*sp, o), [(i, i + 1) for i in range(0, 40, 2)], 40


def ha_order(sp: air.Species, atom: int, pair: b.Edge) -> tuple[int, HA_ID]:
    i, j = pair
    if sp[i] == sp[j]:
        c = 0 if sp[atom] == sp[i] else 6 if sp[atom] == b.O else 7
        return c, (atom, i, j)
    if sp[i] != sp[atom]:
        i, j = j, i
    return (-6 if sp[atom] == air.N else -7), (atom, i, j)


def ha_partner(c: int, ids: HA_ID, pair: int) -> tuple[int, b.Edge]:
    if c not in HA_CASES or pair not in (1, 2) or (c < 0 and pair == 2) or len(set(ids)) != 3:
        raise ValueError("invalid RM-35 product")
    return ids[3-pair], (ids[0], ids[pair])


def ha_speed(u: h.Vecs, masses: h.Row) -> int:
    a, d, e = masses
    r2 = sum((u[0][k] * (d + e) - (u[1][k] + u[2][k]) * a)**2 for k in range(3))
    speed = math.isqrt(r2) // (a * (d + e))
    h.check(speed <= HA_LIMIT, "speed ceiling")
    return speed


def ha_com(u: h.Vecs, masses: h.Row) -> h.Vecs:
    total = tuple(sum(row[k] for row in u) for k in range(3))
    rows = [tuple(v - b.nearest(total[k] * m, sum(masses)) for k, v in enumerate(row))
            for row, m in zip(u[:2], masses[:2], strict=True)]
    rows.append(tuple(-a - d for a, d in zip(*rows, strict=True)))
    return tuple((x, y, z) for x, y, z in rows)


def ha_disk(g: Random, p: b.Vector) -> b.Vector:
    # Uniform area perpendicular to the projectile velocity in the COM frame.
    norm = math.sqrt(b.dot(p, p))
    x, y, z = (q / norm for q in p)
    xy = math.hypot(x, y)
    a, d = (x / xy, y / xy) if xy else (1.0, 0.0)
    r, phi = 3 * math.sqrt(g.random()), math.tau * g.random()
    f, s, w = -math.sqrt(9 - r*r), r * math.cos(phi), r * math.sin(phi)
    mid = qct.BOX // 2
    return (mid + round(b.Q * (f*x - s*d - w*z*a)), mid + round(b.Q * (f*y + s*a - w*z*d)),
            mid + round(b.Q * (f*z + w*xy)))


def ha_bond(g: Random, t: int, kind: int) -> tuple[b.Vector, int, int]:
    depth, _, _, inner, _ = air.PARAM[kind]
    while True:
        r = (inner / 100) * g.random() ** (1 / 3)
        z, phi = g.uniform(-1, 1), math.tau * g.random()
        rho = r * math.sqrt(1 - z*z)
        u = round(rho*math.cos(phi)*b.Q), round(rho*math.sin(phi)*b.Q), round(r*z*b.Q)
        sq = b.dot(u, u)
        if not 0 < 10000*sq < (inner*b.Q)**2:
            continue
        length = math.isqrt(sq)
        rep, att, dr, da = air.radial(kind, length)
        if qct._accept(g, (rep - att) / air.F + float(depth) + 1e-6, qct.KB * t):
            # Exact singleton kick and energy. Dimer points are <=0.81 Å from COM.
            return u, rep - att, dr - da


def ha_launch(c: int, sp: air.Species, u: h.Vecs, t: int, nonce: int, g: Random,
              *, prepared: b.Vector | None = None) -> law22.Frame | None:
    mass = tuple(air.MASS[e] for e in sp)
    v = ha_com(u, mass)
    atom = ha_disk(g, v[0])
    kind, product_kind = HA_KINDS[c]
    if prepared is None:
        arm, potential, slope = ha_bond(g, t, kind)
    else:
        arm = prepared
        rep, att, dr, da = air.radial(kind, math.isqrt(b.dot(arm, arm)))
        potential, slope = rep - att, dr - da
    length = math.isqrt(b.dot(arm, arm))
    j = tuple(b.nearest(-slope * q, length << 12) for q in arm)
    p: h.Vecs = (v[0], (v[1][0]-j[0], v[1][1]-j[1], v[1][2]-j[2]),
                 (v[2][0]+j[0], v[2][1]+j[1], v[2][2]+j[2]))
    # The two external separations exceed 2 Å. Compute incoming cross energy
    # before allocating a frame, using J^2 correction for both dimer sites.
    e0 = ((potential << 19) * 1024 * h.BASE
          + sum(b.dot(q, q)*h.FACTOR[k] for q, k in zip(v, sp, strict=True))
          - b.dot(j, j)*(h.FACTOR[sp[1]] + h.FACTOR[sp[2]]))
    if 10**6 * e0 < -(HA_DEPTH[product_kind] + 100000) * air.DEN:
        return None
    origin = tuple(qct.BOX // 2 - b.nearest(mass[1] * a, mass[1] + mass[2]) for a in arm)
    x1 = tuple(a + j0 for a, j0 in zip(origin, arm, strict=True))
    x = atom, (x1[0], x1[1], x1[2]), (origin[0], origin[1], origin[2])
    frame = law22.prepare(air.Frame(qct.BOX, sp, x, p), 0, nonce)
    h.check(frame.momentum() == b.ZERO and frame.energy() * air.DEN == e0, "RM-35 launch")
    return frame


def ha_fly(c: int, frame: law22.Frame) -> tuple[h.Row, law22.Frame, int]:
    out, end = zc.native(abs(c), frame, reverse=c < 0)
    if not isinstance(end, law22.Frame) or (end.nonce, end.sheet) != (frame.nonce, frame.sheet):
        raise ArithmeticError("changed surface")
    after = end.energy()
    defect = (after - frame.energy()) * air.DEN
    h.check(defect.denominator == 1 and 100 * abs(defect) <= air.DEN, "RM-35 endpoint")
    if out[1] == 1:
        h.check(after * 10**6 >= -HA_DEPTH[HA_KINDS[c][1]] - 50000, "product floor")
        ha_partner(c, (0, 1, 2), out[5])
    return out, end, int(defect)


HA_FLIGHT = ("trial", "slot", "a", "b", "c", "case", "nonce", "sheet", "ticks", "fate", "contact",
             "seen", "hold", "pair", "defect", "launch", "end")
HA_SUMS = ("connected", "admitted", "skipped", "integrated", "ticks", "contacts", "inert",
           *(f"fate{i}" for i in range(5)), *(f"at{x}" for x in range(10)), *GA_COM,
           *(f"{s}{c}" for c in HA_CASES for s in ("try", "active", "flux", "run", "rxn")),
           "dF", "qF", "dR", "qR")


class _HACell:
    def __init__(self, rep: int, t: int):
        self.sp, self.slots, self.atom = ha_start(rep)
        self.x = 8 * (rep // 8)
        self.u = [b.ZERO] * 41
        self.heat = self.binding = 0
        self.recoil = [0, 0, 0]
        self.seed = 350000000 + 100 * t + rep
        self.rule = bath.SpeciesRadialLaw(self.seed, 16)
        self.t = t
        self.root = hashlib.sha256(h.canonical([HA_PIN, self.seed, self.sp, self.slots, self.atom]))
        self.initial = self.wells()

    def wells(self) -> int:
        return -sum(HA_DEPTH[air.KINDS[self.sp[i]][self.sp[j]]] for i, j in self.slots)

    def refresh(self, ids: HA_ID, sp: air.Species, tick: int, stats: dict[str, int]) -> h.Vecs:
        atom = "N" if sp[0] == air.N else "O"
        dimer = "NO" if sp[1] != sp[2] else "O2" if sp[1] == b.O else "N2"
        for j in range(8 if atom == "N" else 1):
            u = ha_draw(self.rule, self.t, 16 * (8*tick + j), ids, sp)
            stats["contacts"] += 1
            stats["samples_" + atom] += 1
            stats["samples_" + dimer] += 1
            stats["p2_" + atom] += b.dot(u[0], u[0])
            stats["p2_" + dimer] += b.dot(u[1], u[1]) + b.dot(u[2], u[2]) + 2*b.dot(u[1], u[2])
            for i, q in zip(ids, u, strict=True):
                old = self.u[i]
                self.heat += h.FACTOR[self.sp[i]] * (b.dot(old, old) - b.dot(q, q))
                for k in range(3):
                    self.recoil[k] += old[k] - q[k]
                self.u[i] = q
                self.root.update(h.Axes.pack(*q))
        return u

    def exchange(self, c: int, slot: int, ids: HA_ID, pair: int) -> None:
        h.check(ha_order(self.sp, self.atom, self.slots[slot]) == (c, ids), "wrong reactants")
        self.atom, self.slots[slot] = ha_partner(c, ids, pair)
        old, new = HA_KINDS[c]
        self.binding += HA_DEPTH[new] - HA_DEPTH[old]
        self.x += 1 if c > 0 else -1
        self.check()

    def check(self) -> None:
        h.check(sorted([self.atom, *(i for pair in self.slots for i in pair)]) == list(range(41)), "IDs")
        h.check(self.x == sum(self.sp[i] != self.sp[j] for i, j in self.slots), "NO count")
        h.check((self.sp[self.atom] == air.N) == bool(self.x % 2), "radical")
        h.check(self.wells() + self.binding == self.initial, "binding")
        kin = sum(h.FACTOR[e]*b.dot(v, v) for e, v in zip(self.sp, self.u, strict=True))
        h.check(kin + self.heat == 0, "heat")
        h.check(all(sum(q[k] for q in self.u) + self.recoil[k] == 0 for k in range(3)), "recoil")


def ha_run(task: tuple[Path, int, int, int]) -> Record:
    import struct

    root, t, rep, length = task
    start = time.process_time()
    cell = _HACell(rep, t)
    rng, flux, geom = (Random(cell.seed * 4 + i) for i in range(3))
    active = ha_active(t)
    species = {c: (qct.AIR_SPECIES if c > 0 else qct.REVERSE_AIR)[abs(c)] for c in HA_CASES}
    masses = {c: tuple(air.MASS[e] for e in s) for c, s in species.items()}
    prefix = root / f"cell{rep:02d}"
    raw = prefix.with_suffix(".tsv")
    series: list[Record] = []
    events = 0
    with raw.open("x", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(HA_FLIGHT)
        for part in range(8):
            stats = dict.fromkeys(HA_SUMS, 0)
            worst = 0
            first = cell.x
            for trial in range(part * (length // 8) + 1, (part + 1) * (length // 8) + 1):
                if (trial-1) % 256 == 0 and time.process_time() - start >= 805:
                    raise TimeoutError(f"RM-35 incomplete r={rep} trial={trial}")
                slot = rng.randrange(20)
                c, ids = ha_order(cell.sp, cell.atom, cell.slots[slot])
                if not c:
                    stats["inert"] += 1
                else:
                    stats[f"try{c}"] += 1
                    p = active[c]
                    if rng.randrange(p.denominator) < p.numerator:
                        stats["connected"] += 1
                        stats[f"active{c}"] += 1
                        sp = species[c]
                        cell.root.update(struct.pack("<IBbBBB", trial, slot, c, *ids))
                        u = cell.refresh(ids, sp, trial, stats)
                        speed = ha_speed(u, masses[c])
                        if flux.getrandbits(30) < speed:
                            stats["admitted"] += 1
                            stats[f"flux{c}"] += 1
                            nonce, sheet = ha_sheet(sp, rep, trial)
                            cell.root.update(struct.pack("<QB", nonce, sheet))
                            frame = ha_launch(c, sp, u, t, nonce, geom)
                            if frame is None:
                                stats["skipped"] += 1
                            else:
                                out, end, defect = ha_fly(c, frame)
                                h.check(frame.sheet == sheet, "sheet")
                                row = (trial, slot, *ids, c, nonce, sheet, *out, defect, frame.root(), end.root())
                                writer.writerow(row)
                                cell.root.update(h.canonical(row))
                                worst = max(worst, abs(defect))
                                stats["integrated"] += 1
                                stats[f"run{c}"] += 1
                                stats["ticks"] += out[0]
                                stats[f"fate{out[1]}"] += 1
                                if out[1] == 1:
                                    cell.exchange(c, slot, ids, out[5])
                                    stats[f"rxn{c}"] += 1
                                    events += 1
                                    if abs(c) == 7:
                                        stats[("d" if sheet == 2 else "q") + ("F" if c > 0 else "R")] += 1
                stats[f"at{cell.x}"] += 1
            cell.check()
            cell.root.update(h.canonical([cell.u, cell.slots, cell.atom, cell.heat, cell.binding, cell.recoil, stats]))
            series.append(dict(T=t, rep=rep, eighth=part+1, start_NO=first, end_NO=cell.x,
                               **stats, max_defect=worst, heat=cell.heat, binding_ueV=cell.binding,
                               Px=cell.recoil[0], Py=cell.recoil[1], Pz=cell.recoil[2], chain=cell.root.hexdigest()))
            f.flush()
            print("rep", rep, "eighth", part+1, "cpu", round(time.process_time()-start, 3), flush=True)
    bins = prefix.with_suffix(".bins")
    save(bins, series)
    return dict(rep=rep, seed=cell.seed, raw=raw.name, bytes=raw.stat().st_size,
                sha256=hashlib.sha256(raw.read_bytes()).hexdigest(), bins=hashlib.sha256(bins.read_bytes()).hexdigest(),
                chain=cell.root.hexdigest(), events=events, cpu_s=time.process_time()-start)


def ha_simulate(root: Path, t: int, length: int, jobs: int) -> None:
    from concurrent.futures import ProcessPoolExecutor

    if length <= 0 or length % HA_GRID or jobs < 1:
        raise ValueError("RM-35 schedule")
    tasks = [(root, t, r, length) for r in range(HA_TOT)]
    with ProcessPoolExecutor(max_workers=min(HA_TOT, jobs)) as pool:
        rows = list(pool.map(ha_run, tasks))
    save(root / f"{HA_NAME}_audit.tsv", rows)
    print("RM-35 complete", len(rows), "CPU s", sum(r["cpu_s"] for r in rows))


def ha_parse(row: Record) -> Record:
    return {k: v if k in ("chain", "launch", "end") else int(v) for k, v in row.items()}


def ha_check_bin(row: Record, span: int) -> None:
    h.check(all(row[k] >= 0 for k in HA_SUMS), "negative tally")
    h.check(sum(row[f"at{x}"] for x in range(10)) == span, "residence")
    for prefix, total in (("try", span - row["inert"]), ("active", row["connected"]),
                          ("flux", row["admitted"]), ("run", row["integrated"]), ("rxn", row["fate1"])):
        h.check(sum(row[f"{prefix}{c}"] for c in HA_CASES) == total, "RM-35 stage total")
    for c in HA_CASES:
        h.check(row[f"try{c}"] >= row[f"active{c}"] >= row[f"flux{c}"] >= row[f"run{c}"] >= row[f"rxn{c}"],
                "stage order")
    h.check(row["admitted"] == row["integrated"] + row["skipped"], "energy exclusions")
    h.check(sum(row[f"fate{i}"] for i in range(5)) == row["integrated"], "observer totals")
    h.check(row["rxn7"] == row["dF"] + row["qF"] and row["rxn-7"] == row["dR"] + row["qR"], "sheets")
    h.check(row["max_defect"] * 100 <= air.DEN and row["max_defect"] >= 0, "energy band")
    contacts = tuple(row[f"samples_{s}"] for s in GA_SPECIES)
    a, d, e, f = (row[f"active{c}"] for c in HA_CASES)
    h.check(contacts == (8*(d+e), a+f, a, 8*d, 8*e+f) and sum(contacts) == 2*row["contacts"], "bath counts")
    before, after = ha_counts(row["start_NO"]), ha_counts(row["end_NO"])
    for i, c in enumerate((6, 7), start=2):
        h.check(before[i] - after[i] == row[f"rxn{c}"] - row[f"rxn{-c}"], "net identity")
    origin = ha_counts(8 * (row["rep"] // 8))
    change = sum((after[k] - origin[k]) * HA_DEPTH[kind] for k, kind in enumerate((5, 2, 4), start=2))
    h.check(change == row["binding_ueV"], "well ledger")


def ha_replay(rows: list[Record], flights: list[Record], length: int, *, sparse: bool = False,
              split: bool = False, plan: _CellPlan | None = None) -> None:
    """Check raw encounters, or reproduce species and exchanges from just the archived events."""
    h.check(len(rows) == 8 and length > 0 and length % 8 == 0, "RM-35 duration")
    rep, t = rows[0]["rep"], rows[0]["T"]
    cell = _HACell(rep, t)
    span = length // 8
    index = 0
    for j, row in enumerate(rows, 1):
        lo, hi = (j-1)*span, j*span
        h.check((row["rep"], row["T"], row["eighth"], row["start_NO"]) == (rep, t, j, cell.x), "bin order")
        ha_check_bin(row, span)
        hist = [0]*10
        last, prev = lo+1, lo
        tally = dict.fromkeys(HA_SUMS, 0)
        worst = 0
        while index < len(flights) and flights[index]["trial"] <= hi:
            ev = flights[index]
            trial, slot, c, fate = (ev[k] for k in ("trial", "slot", "case", "fate"))
            h.check(prev < trial and 0 <= slot < 20 and c in HA_CASES and 0 <= fate <= 4, "flight order")
            prev = trial
            ids = ev["a"], ev["b"], ev["c"]
            h.check(ha_order(cell.sp, cell.atom, cell.slots[slot]) == (c, ids), "flight reactants")
            sp = tuple(cell.sp[i] for i in ids)
            mark = (ia_sheet(sp, t, rep, row["branch"], trial, plan or IA_PLAN) if split
                    else ha_sheet(sp, rep, trial))
            h.check(mark == (ev["nonce"], ev["sheet"]), "flight mark")
            if split:
                h.check(all(ev[k] == row[k] for k in IA_AUDIT), "flight weight or branch")
            h.check(100 * abs(ev["defect"]) <= air.DEN and ev["ticks"] >= 0, "flight endpoints")
            worst = max(worst, abs(ev["defect"]))
            tally[f"run{c}"] += 1
            tally["ticks"] += ev["ticks"]
            tally[f"fate{fate}"] += 1
            if fate == 1:
                h.check(0 <= ev["contact"] <= ev["ticks"] - zc.WAIT and ev["seen"] == ev["hold"] == 1,
                        "premature product")
                hist[cell.x] += trial - last
                last = trial
                cell.exchange(c, slot, ids, ev["pair"])
                tally[f"rxn{c}"] += 1
                if abs(c) == 7:
                    tally[("d" if ev["sheet"] == 2 else "q") + ("F" if c > 0 else "R")] += 1
            else:
                h.check(not sparse, "not an event")
            index += 1
        hist[cell.x] += hi + 1 - last
        h.check(hist == [row[f"at{x}"] for x in range(10)] and cell.x == row["end_NO"], "occupation replay")
        for key in ("dF", "qF", "dR", "qR", *(f"rxn{c}" for c in HA_CASES)):
            h.check(tally[key] == row[key], "reaction replay")
        if not sparse:
            h.check(worst == row["max_defect"], "peak defect")
            for key in ("ticks", *(f"run{c}" for c in HA_CASES), *(f"fate{i}" for i in range(5))):
                h.check(tally[key] == row[key], "flight replay")
    h.check(index == len(flights), "trailing flights")


def ha_window(rows: list[Record]) -> Record:
    counts = [sum(r[f"at{x}"] for r in rows) for x in range(10)]
    trials = sum(counts)
    h.check(trials > 0, "empty window")
    result: Record = dict(trials=trials)
    for k, (s, mass) in enumerate(zip(GA_SPECIES, GA_MOL_MASS, strict=True)):
        result[s] = sum(v * ha_counts(x)[k] for x, v in enumerate(counts)) / trials
        n = sum(r[f"samples_{s}"] for r in rows)
        result[f"samples_{s}"] = n
        result[f"T_{s}"] = ga_thermal(sum(r[f"p2_{s}"] for r in rows), mass, n)
    for name in ("rxn6", "rxn-6", "rxn7", "rxn-7", "dF", "qF", "dR", "qR", "integrated", "contacts"):
        result[name] = sum(r[name] for r in rows)
    return result


def ha_score(t: int, replicas: list[Record], pooled: Record) -> Record:
    import statistics as st

    h.check(len(replicas) == 16 and [r["rep"] for r in replicas] == list(range(16)), "replica order")
    h.check(len({r["trials"] for r in replicas}) == 1 and pooled["trials"] == 16*replicas[0]["trials"], "exposure")
    groups = [[r["NO"] for r in group] for group in (replicas[:8], replicas[8:])]
    lo, hi = map(st.mean, groups)
    lo_se, hi_se = (math.sqrt(st.variance(g)/8) for g in groups)
    se = math.hypot(lo_se, hi_se)
    target = ha_ref(t, "model")["NO"]
    ratio = pooled["NO"] / target
    h.check(math.isclose((lo+hi)/2, pooled["NO"], abs_tol=1e-12), "pooled NO")
    result = dict(T=t, low=lo, low_SE=lo_se, high=hi, high_SE=hi_se, gap=abs(lo-hi), combined_SE=se,
                  converged=abs(lo-hi) <= 3*se, model_NO=target, ratio=ratio, abundance=0.5 <= ratio <= 2, **pooled)
    sufficient = True
    for c in (6, 7):
        f, r = pooled[f"rxn{c}"], pooled[f"rxn{-c}"]
        net = [a[f"rxn{c}"]-a[f"rxn{-c}"] for a in replicas]
        contributors = sum(a[f"rxn{c}"]+a[f"rxn{-c}"] > 0 for a in replicas)
        h.check(sum(net) == f-r, "count aggregate")
        sufficient &= f+r >= 20 and contributors >= 2
        result[f"contributors{c}"] = contributors
        result[f"net{c}"] = f-r
        result[f"count_SE{c}"] = math.sqrt(f+r)
        result[f"replica_net_SD{c}"] = st.stdev(net)
        result[f"balance{c}"] = (f-r)**2 <= 9*(f+r)
    err = []
    for s in GA_SPECIES:
        v = pooled[f"T_{s}"]
        if pooled[f"samples_{s}"] < 1000 or v is None or not math.isfinite(v) or v <= 0:
            sufficient = False
        else:
            err.append(abs(v - t) / t)
    result["max_relative_error"] = max(err, default=None)
    result["thermal"] = len(err) == 5 and max(err) <= 0.03
    passed = all(result[key] for key in ("converged", "abundance", "balance6", "balance7", "thermal"))
    result["result"] = "INCONCLUSIVE" if not sufficient else "PASS" if passed else "FAIL"
    return result


def ha_analyze(root: Path, t: int, length: int) -> None:
    prefix = root / HA_NAME
    audits = eb_read(Path(f"{prefix}_audit.tsv"))
    h.check(len(audits) == HA_TOT, "missing replica")
    series: list[Record] = []
    events: list[Record] = []
    replicas: list[Record] = []
    for rep, audit in enumerate(audits):
        raw = root / f"cell{rep:02d}.tsv"
        bins = raw.with_suffix(".bins")
        h.check(int(audit["rep"]) == rep and int(audit["seed"]) == 350000000+100*t+rep, "cell identity")
        h.check(raw.name == audit["raw"] and raw.stat().st_size == int(audit["bytes"]), "stream size")
        for path, field in ((raw, "sha256"), (bins, "bins")):
            h.check(hashlib.sha256(path.read_bytes()).hexdigest() == audit[field], f"RM-35 raw {path}")
        rows = [ha_parse(r) for r in eb_read(bins)]
        flights = [ha_parse(r) for r in eb_read(raw)]
        h.check(rows[0]["rep"] == rep and rows[0]["T"] == t and rows[-1]["chain"] == audit["chain"], "cell pin")
        ha_replay(rows, flights, length)
        products = [e for e in flights if e["fate"] == 1]
        h.check(len(products) == int(audit["events"]), "number of products")
        events.extend(dict(rep=rep, **ev) for ev in products)
        series.extend(rows)
        replicas.append(dict(rep=rep, group=rep//8, **ha_window(rows[6:])))
    late = [r for r in series if r["eighth"] >= 7]
    score = ha_score(t, replicas, ha_window(late))
    approach: list[Record] = []
    for a in (0, 1):
        group = [r for r in series if r["rep"]//8 == a]
        for part in range(1, 9):
            approach.append(dict(group=a, eighth=part, **ha_window([r for r in group if r["eighth"] == part])))
        approach.append(dict(group=a, eighth="late", **ha_window([r for r in group if r["eighth"] >= 7])))
    for name, data in (("bins", series), ("events", events), ("replicas", replicas),
                       ("approach", approach), ("scores", [score])):
        if data:
            save(Path(f"{prefix}_{name}.tsv"), data)
        else:
            Path(f"{prefix}_{name}.tsv").write_text("\t".join(("rep", *HA_FLIGHT))+"\n")
    print("RM-35", score)


HA_CONTACT_PIN = "84b0b365a277e77057b6f0f0f9b0ed5bbcd75ee6b890a0034cf1130d55567dcb"


def ha_refresh_flight(f: law22.Frame, ids: HA_ID, seed: int) -> tuple[law22.Frame, int, b.Vector]:
    """A supplementary RM-33-style contact, including the original stagger."""
    if not f.tick or f.tick % 1024 or len(set(ids)) != 3:
        raise ValueError("flight contact")
    rule = bath.SpeciesRadialLaw(seed, 1024)
    j = f.forces().kick
    old = b.plus(f.p, j)
    new = tuple(rule.synced_mass(f.tick, i, air.MASS[e], 4500, u)
                for i, e, u in zip(ids, f.species, old, strict=True))
    child = replace(f, p=b.plus(new, j, -1))
    heat = sum(h.FACTOR[e] * (b.dot(u, u) - b.dot(v, v)) for e, u, v in zip(f.species, old, new, strict=True))
    h.check((f.energy()-child.energy()) * air.DEN == heat, "contact heat transfer")
    recoil = b.plus((f.momentum(),), (child.momentum(),), -1)[0]
    return child, heat, recoil


def ha_branch(f: law22.Frame, ids: HA_ID, event: Record) -> Record:
    h.check(event["launch"] == f.root() and f.tick == 0, "paired launch")
    seed = 351000000 + event["trial"]
    ref = int(f.energy() * air.DEN)
    heat = worst = contacts = 0
    recoil = b.ZERO
    for tick in range(1, event["ticks"]+1):
        f = f.step()
        if tick % 1024 == 0 and tick < event["ticks"]:
            f, q, dp = ha_refresh_flight(f, ids, seed)
            heat += q
            recoil = b.plus((recoil,), (dp,))[0]
            contacts += 1
        if tick % 8 == 0 or tick == event["ticks"]:
            h.check(b.plus((recoil,), (f.momentum(),))[0] == b.ZERO, "branch momentum")
            worst = max(worst, abs(int(f.energy()*air.DEN) + heat - ref))
            h.check(worst * 100 <= air.DEN and (f.nonce, f.sheet) == (event["nonce"], event["sheet"]),
                    "branch energy or mark")
    sq = [sum((min(abs(x-y), f.box-abs(x-y)))**2 for x, y in zip(f.x[i], f.x[j], strict=True))
          for i, j in ((0, 1), (0, 2), (1, 2))]
    prod = event["pair"] - 1
    same = sq[prod] < (2*b.Q)**2 and all(s > (2*b.Q)**2 for k, s in enumerate(sq) if k != prod)
    return dict(trial=event["trial"], case=event["case"], sheet=f.sheet, pair=event["pair"], ticks=f.tick,
                seed=seed, contacts=contacts, heat=heat, Px=recoil[0], Py=recoil[1], Pz=recoil[2],
                max_defect=worst, sq01=sq[0], sq02=sq[1], sq12=sq[2], same=same, launch=event["launch"], end=f.root())


def ha_contacts(root: Path) -> None:
    """Post-registration diagnostic. Only needs the archived event file, no accelerator required."""
    pin = Path(f"runs/{HA_NAME}_CONTACT_REGISTRATION.md")
    h.check(hashlib.sha256(pin.read_bytes()).hexdigest() == HA_CONTACT_PIN, "contact registration")
    source = Path(f"{root / HA_NAME}_events.tsv")
    events = {int(e["trial"]): ha_parse(e) for e in eb_read(source) if int(e["rep"]) == 0}
    selected: dict[tuple[int, int], int] = {}
    for trial, ev in sorted(events.items()):
        selected.setdefault((ev["case"], ev["sheet"]), trial)
    cell = _HACell(0, 4500)
    rng, flux, geom = (Random(cell.seed * 4 + i) for i in range(3))
    act = ha_active(4500)
    rows: list[Record] = []
    for trial in range(1, max(selected.values(), default=0)+1):
        slot = rng.randrange(20)
        c, ids = ha_order(cell.sp, cell.atom, cell.slots[slot])
        if not c or rng.randrange(act[c].denominator) >= act[c].numerator:
            continue
        sp = tuple(cell.sp[i] for i in ids)
        # Only the final independent full draw affects the velocity test.
        u = ha_draw(cell.rule, 4500, 16*(8*trial + (7 if sp[0] == air.N else 0)), ids, sp)
        if flux.getrandbits(30) >= ha_speed(u, tuple(air.MASS[e] for e in sp)):
            continue
        nonce, sheet = ha_sheet(sp, 0, trial)
        frame = ha_launch(c, sp, u, 4500, nonce, geom)
        if trial in events:
            ev = events[trial]
            if frame is None or frame.root() != ev["launch"]:
                raise ArithmeticError("contact replay")
            if selected[c, sheet] == trial:
                rows.append(ha_branch(frame, ids, ev))
            cell.exchange(c, slot, ids, ev["pair"])
    h.check(len(rows) == len(selected), "missing paired launch")
    if rows:
        save(root / f"{HA_NAME}_contacts.tsv", rows)
    print("paired endpoint agreements", sum(r["same"] for r in rows), "of", len(rows))


# RM-38. Same cell and observer, stratified continuation by NO bond count.
IA_NAME = "2026-12-31_rm38"
IA_PIN = "a28cf5ebd7f57af2e1ce5b17cbbcc3fe44d023b93e4e2b813e63519a9d2b95cb"
IA_CONTROL = "6d55f471b55052130db761b65b9ca6817e995c69051df687957d575778d3bf0d"
IA_LENGTH = {3000: 50331648, 3500: 8388608, 4500: 2719744}
IA_BLOCK = 65536
IA_MASS = {3000: 3, 3500: 3, 4500: 2}
IA_AUDIT = ("T", "rep", "branch", "num", "den")
IA_BUDGET: Any = None


@dataclass(frozen=True)
class _CellPlan:
    name: str
    pin: str
    lengths: dict[int, int]
    mass: dict[int, int]
    seed_base: int
    stride: int
    offset: int
    stem: str

    def seed(self, t: int, rep: int) -> int:
        return self.seed_base + 100*t + rep

    def children(self, t: int, x: int) -> int:
        ha_counts(x)
        if t == 2500:
            return 6 if x else 8
        return ia_split(t, x)


IA_PLAN = _CellPlan(IA_NAME, IA_PIN, IA_LENGTH, IA_MASS, 380000000, 8, 0, "ia")
JB_PLAN = _CellPlan("2027-01-01_rm38b", "f75a8a304a21bbc0dba01dd908da9236bbc5221c1c70bff54a60e337b488f990",
                    {2500: 268435456, 4500: 2719744}, {2500: 8, 4500: 2}, 381000000, 16, 1 << 23, "jb")


def jb_pins() -> None:
    ia_pins()
    for path, digest in (
        (Path(f"runs/{JB_PLAN.name}_REGISTRATION.md"), JB_PLAN.pin),
        (Path(f"runs/{IA_NAME}_bins.tsv"), "c0b3d67fa5e52b82625e6197ff83285a684a53816fd0371746da09a3d86acb36"),
        (Path("src/simtheory/contracts/reactive_md/zeldovich_surfaces.py"),
         "ef957c522b9f9b88574ea8b7cfc41a7b2b870dd9259c95c941e932ab5fcec90a"),
    ):
        h.check(hashlib.sha256(path.read_bytes()).hexdigest() == digest, str(path))



def ia_pins() -> None:
    for p, pin in ((Path(f"runs/{IA_NAME}_REGISTRATION.md"), IA_PIN),
                   (Path(f"runs/{HA_NAME}_scores.tsv"), IA_CONTROL), (FE_THERMO, FE_THERMO_PIN)):
        h.check(hashlib.sha256(p.read_bytes()).hexdigest() == pin, str(p))


def ia_split(t: int, x: int) -> int:
    ha_counts(x)
    return 2 if x else 3 if t == 4500 else 4


def ia_sheet(sp: air.Species, t: int, rep: int, branch: int, trial: int,
             plan: _CellPlan = IA_PLAN) -> tuple[int, int]:
    if (t not in plan.lengths or not 0 <= rep < 16 or not 0 <= branch <= (8 if t == 2500 else 4)
            or not 0 < trial <= plan.lengths[t]):
        raise ValueError("RM-38 address")
    key = (plan.offset + (t * 16 + rep) * plan.stride + branch) << 32
    return _connected_mark(sp, (key + trial) << 8)


def _connected_mark(sp: air.Species, first: int) -> tuple[int, int]:
    for nonce in range(first, first+256):
        s = law22.draw(sp, 0, nonce)
        if s in (2, 3, 4):
            return nonce, s
    raise ArithmeticError("RM-38 mark exhaustion")


@cache
def ia_arm_kernel() -> Any:
    import ctypes as ct

    try:
        fn = ct.CDLL(str(Path(__file__).with_name("_air.so"))).air_ia_arms
    except (AttributeError, OSError):
        return None
    fn.argtypes = [h.INT, ct.c_double, ct.c_uint64, h.LP, h.L, h.LP, h.INT, ct.c_double, h.INT, h.INT, h.LP]
    fn.restype = h.INT
    return fn


def ia_arms(c: int, t: int, seed: int, draws: Any, n: int, *, all_arms: bool = False) -> Any:
    """One Q32 bond vector per flux admission, or zeros below the RM-35 energy floor."""
    if c not in HA_CASES or t not in (2500, 3000, 3500, 4500) or not 0 <= seed < 2**64 or not 0 <= n <= 65536:
        raise ValueError("RM-38 bond batch")
    if len(draws) < 9*n:
        raise ValueError("short RM-38 batch")
    fn = ia_arm_kernel()
    if fn is None:
        raise RuntimeError("compile experiments/zeldovich.cpp as experiments/_air.so")
    out = (h.L * (3*n))()
    kind, product_kind = HA_KINDS[c]
    depth, _, _, inner, _ = air.PARAM[kind]
    err = fn(c, qct.KB*t, seed, draws, n, zc._knots(kind), inner, float(depth),
             HA_DEPTH[product_kind], int(all_arms), out)
    h.check(err == 0, f"RM-38 bond error {err}")
    return out


@cache
def ia_kernel() -> Any:
    import ctypes as ct

    try:
        fn = ct.CDLL(str(Path(__file__).with_name("_air_draw.so"))).air_ia_prepare
    except (AttributeError, OSError):
        return None
    fn.argtypes = [ct.c_uint64]*3 + [ct.c_void_p]*8
    fn.restype = ct.c_int
    return fn


@cache
def ia_prob(t: int) -> Any:
    import ctypes as ct

    p = ha_active(t)
    parts = [v for c in HA_CASES for v in (p[c].numerator, p[c].denominator)]
    h.check(all(0 < x < 2**128 for x in parts), "RM-38 probability")
    return (ct.c_uint64 * 16)(*(y for x in parts for y in divmod(x, 1 << 64)))


class _IABatch:
    """Speculate until the next exchange. All draws after it are discarded."""

    def __init__(self) -> None:
        import ctypes as ct

        self.flux = [(h.L * (IA_BLOCK*9))() for _ in range(2)]
        self.index = [(h.L * IA_BLOCK)() for _ in range(2)]
        self.sums = (ct.c_uint64 * 27)()
        self.fn = ia_kernel()
        if self.fn is None:
            raise RuntimeError("compile experiments/air_draw.cpp as experiments/_air_draw.so")

    def prepare(self, cell: _HACell, seed: int, n: int) -> None:
        order = [ha_order(cell.sp, cell.atom, edges) for edges in cell.slots]
        self.meta = (h.L * 80)(*(v for c, ids in order for v in (HA_CASES.index(c) if c else -1, *ids)))
        self.u = (h.L * 123)(*(v for row in cell.u for v in row))
        self.draw(cell.t, seed, n)

    def draw(self, t: int, seed: int, n: int) -> None:
        code = self.fn(t, seed, n, self.meta, ia_prob(t), self.u, self.sums, *self.flux, *self.index)
        h.check(code == 0, f"RM-38 proposal error {code}")

    def candidates(self, t: int, seeds: list[int]) -> list[tuple[int, int, h.Vecs, b.Vector]]:
        out: list[tuple[int, int, h.Vecs, b.Vector]] = []
        for j, c in enumerate(HA_CASES):
            count = self.sums[8+j]
            if not count:
                continue
            data, tags = self.flux[j//2], self.index[j//2]
            arms = ia_arms(c, t, seeds[j], data, count)
            for k in range(count):
                x, y, z = arms[3*k:3*k+3]
                if x or y or z:
                    u = tuple((data[i], data[i+1], data[i+2]) for i in (9*k, 9*k+3, 9*k+6))
                    out.append((tags[k], c, u, (x, y, z)))
        return sorted(out)

    def commit(self, cell: _HACell, n: int, stats: dict[str, int]) -> None:
        s = self.sums
        stats["inert"] += n-sum(s[:4])
        stats["connected"] += sum(s[4:8])
        stats["admitted"] += sum(s[8:12])
        stats["contacts"] += s[12]+s[13]
        for j, c in enumerate(HA_CASES):
            for i, key in enumerate(("try", "active", "flux")):
                stats[f"{key}{c}"] += s[4*i+j]
        for j, name in enumerate(GA_SPECIES):
            stats["samples_"+name] += s[12+j]
            stats["p2_"+name] += (s[17+2*j] << 64) + s[18+2*j]
        for i, old in enumerate(cell.u):
            q = self.u[3*i], self.u[3*i+1], self.u[3*i+2]
            cell.heat += h.FACTOR[cell.sp[i]] * (b.dot(old, old)-b.dot(q, q))
            for axis in range(3):
                cell.recoil[axis] += old[axis]-q[axis]
            cell.u[i] = q
        cell.root.update(h.canonical([n, list(s), cell.u]))


def ia_budget(token: float, limit: float = 13000) -> float:
    now = time.process_time()
    if IA_BUDGET is not None:
        with IA_BUDGET.get_lock():
            IA_BUDGET.value += now-token
            if IA_BUDGET.value > limit:
                raise TimeoutError("RM-38 CPU reserve")
    return now


def ia_init(budget: Any) -> None:
    global IA_BUDGET
    IA_BUDGET = budget


def ia_segment(cell: _HACell, rep: int, branch: int, weight: Fraction, batch: _IABatch,
               writer: Any, bins: list[Record], token: float, plan: _CellPlan = IA_PLAN) -> float:
    t = cell.t
    span = plan.lengths[t]//8
    key = cell.seed*plan.stride + branch
    subkey, geom = Random(2*key), Random(2*key+1)
    info = dict(T=t, rep=rep, branch=branch, num=weight.numerator, den=weight.denominator)
    cell.root.update(h.canonical([info, key]))
    for part in (range(6, 8) if branch else range(6)):
        stats = dict.fromkeys(HA_SUMS, 0)
        worst = 0
        first = cell.x
        done, stop = part*span, (part+1)*span
        while done < stop:
            token = ia_budget(token)
            n = min(stop-done, 2048 if cell.x % 2 else IA_BLOCK)
            seed, *seeds = (subkey.getrandbits(64) for _ in range(5))
            batch.prepare(cell, seed, n)
            cell.root.update(h.canonical([done, n, seed, seeds]))
            used, hit = n, None
            for tag, c, u, arm in batch.candidates(t, seeds):
                offset, slot = divmod(tag, 20)
                trial = done + offset + 1
                actual, ids = ha_order(cell.sp, cell.atom, cell.slots[slot])
                h.check(c == actual and offset < n, "batch order")
                sp = tuple(cell.sp[i] for i in ids)
                nonce, sheet = ia_sheet(sp, t, rep, branch, trial, plan)
                f = ha_launch(c, sp, u, t, nonce, geom, prepared=arm)
                if f is None or f.sheet != sheet:
                    raise ArithmeticError("RM-38 launch mismatch")
                out, end, defect = ha_fly(c, f)
                row = (*info.values(), trial, slot, *ids, c, nonce, sheet, *out, defect, f.root(), end.root())
                writer.writerow(row)
                cell.root.update(h.canonical(row))
                worst = max(worst, abs(defect))
                stats["integrated"] += 1
                stats[f"run{c}"] += 1
                stats["ticks"] += out[0]
                stats[f"fate{out[1]}"] += 1
                if out[1] == 1:
                    stats[f"rxn{c}"] += 1
                    if abs(c) == 7:
                        stats[("d" if sheet == 2 else "q") + ("F" if c > 0 else "R")] += 1
                    hit = c, slot, ids, out[5], u
                    used = offset+1
                    break
            if used < n:
                batch.prepare(cell, seed, used)
            batch.commit(cell, used, stats)
            stats[f"at{cell.x}"] += used
            if hit is not None:
                c, slot, ids, pair, accepted = hit
                h.check(tuple(cell.u[i] for i in ids) == accepted, "truncated batch")
                stats[f"at{cell.x}"] -= 1
                cell.exchange(c, slot, ids, pair)
                stats[f"at{cell.x}"] += 1
            done += used
        stats["skipped"] = stats["admitted"]-stats["integrated"]
        cell.check()
        cell.root.update(h.canonical([cell.u, cell.slots, cell.atom, cell.heat, cell.binding, cell.recoil, stats]))
        bins.append(dict(**info, key=key, eighth=part+1, start_NO=first, end_NO=cell.x, **stats,
                         max_defect=worst, heat=cell.heat, binding_ueV=cell.binding,
                         Px=cell.recoil[0], Py=cell.recoil[1], Pz=cell.recoil[2], chain=cell.root.hexdigest()))
    return ia_budget(token)


def ia_run(task: tuple[Path, int, int, _CellPlan]) -> Record:
    from copy import copy

    root, t, rep, plan = task
    start = time.process_time()
    cell = _HACell(rep, t)
    cell.seed = plan.seed(t, rep)
    cell.root = hashlib.sha256(h.canonical([plan.pin, cell.seed, cell.sp, cell.slots, cell.atom]))
    batch = _IABatch()
    raw = root / f"{plan.stem}{t}_{rep:02d}.tsv"
    bins = raw.with_suffix(".bins")
    rows: list[Record] = []
    mass = plan.mass[t]
    with raw.open("x", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow((*IA_AUDIT, *HA_FLIGHT))
        token = ia_segment(cell, rep, 0, Fraction(mass), batch, writer, rows, start, plan)
        m = plan.children(t, cell.x)
        for j in range(1, m+1):
            child = copy(cell)
            child.u, child.slots, child.recoil = cell.u.copy(), cell.slots.copy(), cell.recoil.copy()
            child.root = cell.root.copy()
            token = ia_segment(child, rep, j, Fraction(mass, m), batch, writer, rows, token, plan)
    save(bins, rows)
    audit = dict(T=t, rep=rep, seed=cell.seed, split=cell.x, m=m, raw=raw.name, bytes=raw.stat().st_size,
                 sha256=hashlib.sha256(raw.read_bytes()).hexdigest(), bins=hashlib.sha256(bins.read_bytes()).hexdigest(),
                 chain=hashlib.sha256(h.canonical([r["chain"] for r in rows])).hexdigest(),
                 cpu_s=round(time.process_time()-start, 6))
    print("completed", t, rep, audit["cpu_s"], "CPU s", flush=True)
    return audit


def ia_simulate(root: Path, jobs: int, plan: _CellPlan = IA_PLAN) -> None:
    import multiprocessing as mp

    ctx = mp.get_context("fork")
    budget = ctx.Value("d", 0.0)
    tasks = [(root, t, rep, plan) for rep in range(16) for t in plan.lengths]
    with ctx.Pool(jobs, initializer=ia_init, initargs=(budget,)) as pool:
        records = pool.map(ia_run, tasks, chunksize=1)
    save(root / f"{plan.name}_audit.tsv", records)
    print("RM-38 process CPU s", sum(r["cpu_s"] for r in records))



def ia_master(p: dict[int, Fraction]) -> tuple[Fraction, ...]:
    """Stationary law by adjacent fluxes. The common 1/20 cancels."""
    if set(p) != set(HA_CASES) or not all(0 < x <= 1 for x in p.values()):
        raise ValueError("four nonzero conditional probabilities required")
    weights = [Fraction(1)]
    for x in range(9):
        _, _, nn, oo, _ = ha_counts(x)
        up = oo*p[7] if x % 2 else nn*p[6]
        down = (x+1)*p[-7 if x % 2 else -6]
        weights.append(weights[-1]*up/down)
    return tuple(v/sum(weights) for v in weights)


def ia_fit(rows: list[Record]) -> tuple[dict[int, Fraction], tuple[Fraction, ...]]:
    h.check(all(r["branch"] == 0 and 1 <= r["eighth"] <= 6 for r in rows), "training leak")
    def count(key: str) -> int:
        return sum(int(r[key]) for r in rows)
    if any(count(f"try{c}") <= 0 for c in HA_CASES):
        raise ValueError("no training exposure")
    p = {c: Fraction(count(f"rxn{c}"), count(f"try{c}")) for c in HA_CASES}
    return p, ia_master(p)


def ia_predict(t: int, rows: list[Record]) -> tuple[Record, list[Record]]:
    h.check(len(rows) == 96 and {r["T"] for r in rows} == {t}, "training length")
    prediction: Record = dict(T=t, C=HA_C)
    rates: list[Record] = []
    for c in HA_CASES:
        n = sum(r[f"try{c}"] for r in rows)
        hits = sum(r[f"rxn{c}"] for r in rows)
        h.check(0 <= hits <= n, "training counts")
        prob = Fraction(hits, n) if n else None
        rates.append(dict(T=t, case=c, selections=n, hits=hits, probability=str(prob) if n else None,
                          k=HA_C*float(prob) if prob is not None else None,
                          binomial_SE=HA_C*math.sqrt(float(prob*(1-prob)/n)) if prob is not None else None))
    if any(not r["hits"] for r in rates):
        h.check(all(r["branch"] == 0 and 1 <= r["eighth"] <= 6 for r in rows), "training leak")
        prediction.update(dict.fromkeys(("K6", "K7", "Knet", "NO", "root_jackknife_SE"), math.nan))
        prediction.update({f"p{i}": math.nan for i in range(10)})
        return prediction, rates
    p, dist = ia_fit(rows)
    k6, k7 = p[6]/p[-6], p[7]/p[-7]
    mean = sum(x*v for x, v in enumerate(dist))
    prediction.update(K6=float(k6), K7=float(k7), Knet=float(k6*k7), NO=float(mean))
    # Prefix-only stratified delete-one jackknife. Each start retains weight 1/2
    # in the original sampling design. Rescale the seven retained blocks.
    variance = 0.0
    for side in (0, 1):
        estimates: list[float] = []
        for omit in range(side*8, side*8+8):
            def tally(key: str, omitted: int = omit, group: int = side) -> int:
                return sum((8 if r["rep"]//8 == group else 7)*r[key] for r in rows if r["rep"] != omitted)
            if any(tally(f"try{c}") <= 0 or tally(f"rxn{c}") <= 0 for c in HA_CASES):
                variance = math.nan
                break
            leave_p = {c: Fraction(tally(f"rxn{c}"), tally(f"try{c}")) for c in HA_CASES}
            estimates.append(float(sum(x*v for x, v in enumerate(ia_master(leave_p)))))
        if estimates:
            avg = sum(estimates)/len(estimates)
            variance += 7/8 * sum((v-avg)**2 for v in estimates)
    prediction["root_jackknife_SE"] = math.sqrt(variance)
    for source in ("model", "JANAF"):
        ref = ha_ref(t, source)
        for name in ("K6", "K7", "NO", "cell_NO"):
            prediction[f"{source}_{name}"] = ref[name]
        prediction[f"{source}_Knet"] = ref["K6"]*ref["K7"]
        for name in ("K6", "K7", "Knet"):
            prediction[f"{name}_over_{source}"] = prediction[name]/prediction[f"{source}_{name}"]
    prediction.update({f"p{x}": float(v) for x, v in enumerate(dist)})
    return prediction, rates


def ia_weight(row: Record) -> Fraction:
    return Fraction(row["num"], row["den"])


def ia_window(rows: list[Record]) -> Record:
    """Keep exposure, moment sums and counting variances exact up to display."""
    if not rows:
        raise ValueError("empty RM-38 window")
    weights = [ia_weight(r) for r in rows]

    def total(name: str, power: int = 1) -> Fraction:
        return sum((w**power * r[name] for r, w in zip(rows, weights, strict=True)), Fraction(0))

    hist = [total(f"at{x}") for x in range(10)]
    trials = sum(hist)
    h.check(trials > 0, "RM-38 empty time")
    out: Record = dict(exposure=trials, raw=sum(r["fate1"] for r in rows), weighted=total("fate1"),
                       w2=total("fate1", 2), integrated=sum(r["integrated"] for r in rows))
    out["ess"] = float(out["weighted"]**2/out["w2"]) if out["w2"] else 0.0
    for x, v in enumerate(hist):
        out[f"p{x}"] = float(v/trials)
    for i, (s, mass) in enumerate(zip(GA_SPECIES, GA_MOL_MASS, strict=True)):
        out[s] = float(sum(v*ha_counts(x)[i] for x, v in enumerate(hist))/trials)
        contacts = total(f"samples_{s}")
        out[f"raw_{s}"] = sum(r[f"samples_{s}"] for r in rows)
        out[f"n_{s}"] = contacts
        moment = total(f"p2_{s}")
        out[f"T_{s}"] = ga_thermal(moment.numerator*contacts.denominator, mass, contacts.numerator*moment.denominator)
    for c in (6, 7):
        a, b_ = f"rxn{c}", f"rxn{-c}"
        f, rcount = total(a), total(b_)
        rf, rr = (sum(d[k] for d in rows) for k in (a, b_))
        out[f"rawF{c}"], out[f"rawR{c}"] = rf, rr
        out[f"F{c}"], out[f"R{c}"] = f, rcount
        out[f"roots{c}"] = len({r["rep"] for r in rows if r[a]+r[b_]})
        v = total(a, 2)+total(b_, 2)
        out[f"w2_{c}"] = v
        out[f"band{c}"] = 3*math.sqrt(v)
        out[f"raw_band{c}"] = 3*math.sqrt(rf+rr)
        out[f"balance{c}"] = (f-rcount)**2 <= 9*v
        out[f"raw_balance{c}"] = (rf-rr)**2 <= 9*(rf+rr)
    for key in ("dF", "dR", "qF", "qR"):
        out[key] = total(key)
    return out


def ia_local(t: int, roots: list[Record], late: Record, plan: _CellPlan = IA_PLAN) -> Record:
    from statistics import mean, stdev

    h.check([r["rep"] for r in roots] == list(range(16)), "RM-38 roots")
    h.check(all(r["exposure"] == plan.mass[t]*plan.lengths[t]//4 for r in roots)
            and sum(r["exposure"] for r in roots) == late["exposure"], "RM-38 time")
    groups = [[r["NO"] for r in group] for group in (roots[:8], roots[8:])]
    lo, hi = map(mean, groups)
    lo_se, hi_se = (stdev(g)/math.sqrt(8) for g in groups)
    h.check(math.isclose(late["NO"], (lo+hi)/2, abs_tol=1e-12), "RM-38 equal starts")
    model = ha_ref(t, "model")["NO"]
    ratio = late["NO"]/model
    info = late["raw"] >= 150 and late["weighted"] >= 150 and all(
        late[f"rawF{c}"]+late[f"rawR{c}"] >= 20 and late[f"roots{c}"] >= 2 for c in (6, 7))
    errors: list[float] = []
    for s in GA_SPECIES:
        v = late[f"T_{s}"]
        if v is None or not math.isfinite(v) or v <= 0 or late[f"raw_{s}"] < 1000:
            info = False
        else:
            errors.append(abs(v-t)/t)
    converged = min(lo, hi) > 0 and max(lo, hi) <= 1.5*min(lo, hi)
    abundance = 0.5 <= ratio <= 2
    thermal = len(errors) == 5 and max(errors) <= 0.03
    passed = converged and abundance and late["balance6"] and late["balance7"] and thermal
    return dict(T=t, low=lo, high=hi, low_SE=lo_se, high_SE=hi_se, pooled_SE=math.hypot(lo_se, hi_se)/2,
                start_factor=max(lo, hi)/min(lo, hi) if min(lo, hi) else math.inf, converged=converged,
                model=model, ratio=ratio, abundance=abundance, max_error=max(errors, default=None), thermal=thermal,
                information=info, local="INCONCLUSIVE" if not info else "PASS" if passed else "FAIL", **late)


def ia_control(score: Record) -> Record:
    h.check(score["T"] == 4500, "RM-38 control T")
    ref = eb_read(Path(f"runs/{HA_NAME}_scores.tsv"))[0]
    mean = float(ref["NO"])
    se = math.hypot(float(ref["low_SE"]), float(ref["high_SE"]))/2
    band = 3*math.hypot(se, score["pooled_SE"])
    ratio = score["NO"]/mean
    agrees = 2/3 <= ratio <= 1.5 and abs(score["NO"]-mean) <= band
    return dict(control_NO=mean, control_SE=se, enhanced_over_control=ratio, control_band=band,
                control="INCONCLUSIVE" if not score["information"] else "PASS" if agrees else "FAIL")


def ia_verdict(local: str, control: str) -> str:
    if "INCONCLUSIVE" in (local, control):
        return "INCONCLUSIVE"
    return "PASS" if local == control == "PASS" else "FAIL"



def ia_replay(rows: list[Record], flights: list[Record], *, sparse: bool = False,
              plan: _CellPlan = IA_PLAN) -> None:
    """Rebuild each leaf from the common prefix, including identity changes."""
    t, rep = rows[0]["T"], rows[0]["rep"]
    h.check(t in plan.lengths and 0 <= rep < 16 and len(rows) >= 6, "RM-38 header")
    m = plan.children(t, rows[5]["end_NO"])
    branches = [0]*6 + [j for j in range(1, m+1) for _ in range(2)]
    h.check([r["branch"] for r in rows] == branches, "RM-38 split")
    h.check(all(0 <= e["branch"] <= m for e in flights), "unknown leaf")
    h.check(all(a["branch"] <= b_["branch"] for a, b_ in zip(flights, flights[1:])), "leaf order")
    prefix = [e for e in flights if not e["branch"]]
    for r in rows:
        j = r["branch"]
        w = Fraction(plan.mass[t], m if j else 1)
        h.check((r["num"], r["den"]) == (w.numerator, w.denominator), "RM-38 split weight")
        h.check(r["key"] == plan.seed(t, rep)*plan.stride+j, "stream domain")
    for j in range(1, m+1):
        path = [r for r in rows if r["branch"] in (0, j)]
        events = prefix + [e for e in flights if e["branch"] == j]
        ha_replay(path, events, plan.lengths[t], sparse=sparse, split=True, plan=plan)


def ia_load(root: Path, plan: _CellPlan = IA_PLAN) -> tuple[list[Record], list[Record]]:
    audits = eb_read(root / f"{plan.name}_audit.tsv")
    h.check([(int(r["T"]), int(r["rep"])) for r in audits] ==
            [(t, rep) for rep in range(16) for t in plan.lengths], "RM-38 census")
    series: list[Record] = []
    events: list[Record] = []
    for audit in audits:
        t, rep = int(audit["T"]), int(audit["rep"])
        raw = root / f"{plan.stem}{t}_{rep:02d}.tsv"
        bins = raw.with_suffix(".bins")
        h.check(audit["raw"] == raw.name and int(audit["bytes"]) == raw.stat().st_size, "RM-38 size")
        for path, name in ((raw, "sha256"), (bins, "bins")):
            h.check(hashlib.sha256(path.read_bytes()).hexdigest() == audit[name], str(path))
        rows = [ha_parse(r) for r in eb_read(bins)]
        flights = [ha_parse(e) for e in eb_read(raw)]
        h.check(rows[0]["T"] == t and rows[0]["rep"] == rep and int(audit["seed"]) == plan.seed(t, rep),
                "RM-38 identity")
        h.check(rows[5]["end_NO"] == int(audit["split"]) and plan.children(t, int(audit["split"])) == int(audit["m"]),
                "RM-38 clone count")
        h.check(hashlib.sha256(h.canonical([r["chain"] for r in rows])).hexdigest() == audit["chain"], "chain")
        ia_replay(rows, flights, plan=plan)
        series.extend(rows)
        events.extend(e for e in flights if e["fate"] == 1)
    return series, events


def jb_gate(score: Record, master: float | None) -> Record:
    """The master is an additional gate. Missing directions cannot pass."""
    valid = master is not None and math.isfinite(master) and master > 0
    ratio = master/score["NO"] if valid and master is not None and score["NO"] > 0 else math.inf
    agrees = 2/3 <= ratio <= 1.5
    info = score["information"] and valid
    complete = ia_verdict(score["local"], "PASS" if agrees else "FAIL") if info else "INCONCLUSIVE"
    return dict(master_NO=master, master_over_late=ratio, master_agrees=agrees, information=info,
                with_master=complete)


def ia_tables(series: list[Record], plan: _CellPlan = IA_PLAN) -> dict[str, list[Record]]:
    master: list[Record] = []
    rates: list[Record] = []
    for t in plan.lengths:
        training = [r for r in series if r["T"] == t and r["branch"] == 0]
        h.check(sorted((r["rep"], r["eighth"]) for r in training)
                == list(product(range(16), range(1, 7))), "RM-38 training census")
        prediction, directions = ia_predict(t, training)
        if plan == JB_PLAN:
            if math.isfinite(prediction["NO"]):
                p, _ = ia_fit(training)
                low, high = jb_transient(p, plan.lengths[t])
            else:
                low = high = math.nan
            prediction.update(transient_0=low, transient_8=high)
        else:
            h.check(math.isfinite(prediction["NO"]), "missing RM-38 training direction")
        master.append(prediction)
        rates.extend(directions)

    roots: list[Record] = []
    scores: list[Record] = []
    approach: list[Record] = []
    for t, prediction in zip(plan.lengths, master, strict=True):
        data = [r for r in series if r["T"] == t]
        late = [r for r in data if r["branch"]]
        replicas = [dict(T=t, rep=i, start=8*(i//8), **ia_window([r for r in late if r["rep"] == i]))
                    for i in range(16)]
        roots.extend(replicas)
        pooled = ia_window(late)
        score = ia_local(t, replicas, pooled, plan)
        if plan == JB_PLAN:
            score.update(jb_gate(score, prediction["NO"]))
        scores.append(score)
        for start in (0, 8):
            selected = [r for r in data if 8*(r["rep"]//8) == start]
            for j in range(1, 10):
                window = ia_window([r for r in selected if (r["branch"] > 0 if j == 9 else r["eighth"] == j)])
                approach.append(dict(T=t, start=start, eighth="late" if j == 9 else str(j), **window))
            prediction[f"late_{start}"] = window["NO"]
            prediction[f"delta_{start}"] = window["NO"]-prediction["NO"]
            prediction[f"TV_{start}"] = 0.5*sum(abs(window[f"p{x}"]-prediction[f"p{x}"]) for x in range(10))
        prediction["late"] = score["NO"]
        prediction["late_over_master"] = score["NO"]/prediction["NO"]
        prediction["TV_pooled"] = 0.5*sum(abs(score[f"p{x}"]-prediction[f"p{x}"]) for x in range(10))
    check = ia_control(scores[-1])
    for score in scores:
        score.update(check)
        score["verdict"] = ia_verdict(score["with_master"] if plan == JB_PLAN else score["local"], score["control"])
    # Keep rectangular output if one arm could not estimate a master.
    fields = dict.fromkeys(k for row in master for k in row)
    master = [{**fields, **row} for row in master]
    return dict(rates=rates, master=master, replicas=roots, approach=approach, scores=scores)


# RM-38b. Thermodynamic, finite-population and rate diagnostics only.
JB_TEMPS = (2500, 3000, 3500, 4500)


def jb_volume(t: int, kind: int, points: int) -> float:
    """Inner-well integral divided by the classical harmonic approximation.

    Midpoint quadrature in angstroms on the actual isolated Q40 potential.
    This estimates continuum phase volume, not the flux observer's acceptance.
    """
    de, re, nu = map(float, air.PARAM[kind][:3])
    dx = (air.PARAM[kind][3]/100) / points
    a, d = {5: (air.N, air.N), 4: (air.N, b.O), 2: (b.O, b.O)}[kind]
    mu = air.MASS[a]*air.MASS[d]/(air.MASS[a]+air.MASS[d]) / 1024 * 1.66053906660e-27
    sigma = 1e10 * math.sqrt(FE_KB_SI*t/mu)/(math.tau*29979245800*nu)

    def term(r: float) -> float:
        rep, att, _, _ = air.radial(kind, round(r*b.Q))
        return r*r*math.exp(-((rep-att)/air.F+de)/(qct.KB*t))

    return dx*math.fsum(term((i+0.5)*dx) for i in range(points))/(re*re*sigma*math.sqrt(math.tau))


def jb_terms(t: int) -> list[Record]:
    """Resolve the model into factors and JANAF into origin and thermal factors."""
    if t not in JB_TEMPS:
        raise ValueError("RM-38b temperature")
    o, no = ha_q(t)
    active = ha_active(t)
    coarse, fine = ({k: jb_volume(t, k, n) for k in (5, 4, 2)} for n in (4096, 8192))
    h.check(max(abs(fine[k]-coarse[k]) for k in fine) < 1e-6, "radial quadrature")
    dn, rn, nun = map(float, air.PARAM[4][:3])
    model, janaf = (ha_ref(t, src) for src in ("model", "JANAF"))
    gn, go, gno = HA_G[t]
    rows: list[Record] = []
    for c in (6, 7):
        a, d, _ = qct.AIR_SPECIES[c]
        ma, md = air.MASS[a], air.MASS[d]
        kind = HA_KINDS[c][0]
        de, re, nu = map(float, air.PARAM[kind][:3])
        fac = dict(translation=((ma+md)/(2*ma))**1.5, rotation=4*ma/(ma+md)*(rn/re)**2,
                   vibration=nu/nun, electronic=float(active[c]/active[-c]),
                   well=math.exp((dn-de)/(qct.KB*t)))
        sign = 1 if c == 6 else -1
        dg = gno + sign*(gn-go)
        dh0 = 89.775 + sign*(470.820-246.790)
        # Planck*c/k_B in cm K, same frequencies as the classical model.
        theta = 6.62607015e-34*29979245800/FE_KB_SI
        zpe = math.exp(theta*(nu-nun)/(2*t))
        pop = math.expm1(-theta*nu/t)/math.expm1(-theta*nun/t)/fac["vibration"]
        rows.append(dict(case=c, delta_De_eV=dn-de, **fac, ZPE=zpe, population=pop, inner=fine[4]/fine[kind],
                         H0_kJ_mol=dh0, G_kJ_mol=dg))
    sums = {"delta_De_eV", "H0_kJ_mol", "G_kJ_mol"}
    rows.append(dict(case=67, **{k: (sum if k in sums else math.prod)(r[k] for r in rows)
                                  for k in rows[0] if k != "case"}))
    for row in rows:
        keys = ("K6", "K7") if row["case"] == 67 else (f"K{row['case']}",)
        km = math.prod(row[k] for k in ("translation", "rotation", "vibration", "electronic", "well"))
        scale = 1000/(8.31446261815324*t)
        origin = math.exp(-scale*row["H0_kJ_mol"])
        thermal = math.exp(scale*(row["H0_kJ_mol"]-row["G_kJ_mol"]))
        kj = origin*thermal
        for val, ref in ((km, model), (kj, janaf)):
            h.check(math.isclose(val, math.prod(ref[k] for k in keys), rel_tol=1e-12), "partition mismatch")
        row.update(T=t, QO=float(o), QNO=float(no), model=km, JANAF_origin=origin, JANAF_thermal=thermal,
                   JANAF=kj, model_over_JANAF=km/kj, quantum_over_JANAF=km*row["ZPE"]*row["population"]/kj,
                   inner_over_JANAF=km*row["inner"]/kj)
    return rows


def jb_cell(t: int, source: str) -> Record:
    ref = ha_ref(t, source)
    mom = _fe_moments(32, 9, ref["bN2"], ref["bO2"], ref["bNO"])
    net = ref["K6"]*ref["K7"]
    full = mom["NO_falling2"]/mom["N2_O2"]
    cell = ref["cell_N_NO"]*ref["cell_O_NO"]/(ref["cell_O_N2"]*ref["cell_N_O2"])
    h.check(all(math.isclose(net, k, rel_tol=1e-10) for k in (full, cell)), "finite moments")
    return dict(T=t, source=source, continuous=ref["NO"], finite=mom["NO"], one_radical=ref["cell_NO"],
                finite_minus_continuous=mom["NO"]-ref["NO"], restriction=ref["cell_NO"]-mom["NO"],
                Knet=net, K_finite=full, K_one=cell)


def jb_transient(p: dict[int, Fraction], length: int) -> tuple[float, float]:
    """Expected post-trial NO over the last quarter, from each initial state."""
    if length <= 0 or length % 4:
        raise ValueError("whole quarters required")
    ia_master(p)
    matrix: list[list[float]] = []
    for x in range(10):
        _, _, y, z, _ = ha_counts(x)
        up = float((z*p[7] if x % 2 else y*p[6])/20)
        down = float(x*p[-6 if x % 2 else -7]/20)
        row = [0.0]*10
        row[(x+1) % 10], row[x-1], row[x] = up, down, 1-up-down
        matrix.append(row)

    def scale(a: list[list[float]], v: list[float]) -> list[float]:
        return [math.fsum(x*y for x, y in zip(row, v, strict=True)) for row in a]

    def compose(a: list[list[float]], d: list[list[float]]) -> list[list[float]]:
        cols = [scale(a, list(col)) for col in zip(*d, strict=True)]
        return [[v/math.fsum(row) for v in row] for row in zip(*cols, strict=True)]

    # Store (P^n, sum_{i=1}^n P^i x). Binary doubling avoids slow convergence.
    power = [[float(i == j) for j in range(10)] for i in range(10)]
    total = [0.0]*10
    block = scale(matrix, list(map(float, range(10))))
    n = length//4
    while n:
        if n & 1:
            total = [u+v for u, v in zip(total, scale(power, block), strict=True)]
            power = compose(power, matrix)
        block = [u+v for u, v in zip(block, scale(matrix, block), strict=True)]
        matrix = compose(matrix, matrix)
        n //= 2
    for _ in range(3):
        total = scale(power, total)
    return total[0]/(length//4), total[8]/(length//4)


def _jb_fit(counts: list[dict[str, Fraction]], omit: int = -1) -> dict[int, Fraction]:
    def tally(key: str) -> Fraction:
        return sum((d[key]*(8 if i//8 == omit//8 else 7)
                    for i, d in enumerate(counts) if i != omit), Fraction())
    return {c: tally(f"rxn{c}")/tally(f"try{c}") for c in HA_CASES}


def jb_windows(t: int, bins: list[Record]) -> list[Record]:
    """Retrospective cuts. Retain the design mass of both hits and exposures."""
    ref = ha_ref(t, "JANAF")
    model = ha_ref(t, "model")
    net = ref["K6"]*ref["K7"]
    out: list[Record] = []
    for lo, hi in ((1, 2), (1, 4), (1, 6), (2, 6), (4, 6), (7, 8), (1, 8)):
        rows = [r for r in bins if r["T"] == t and lo <= r["eighth"] <= hi]
        by_root = [[r for r in rows if r["rep"] == i] for i in range(16)]
        keys = [f"{s}{c}" for c in HA_CASES for s in ("rxn", "try")]
        counts = [{k: sum((ia_weight(r)*r[k] for r in group), Fraction()) for k in keys} for group in by_root]

        p = _jb_fit(counts)
        k6, k7 = float(p[6]/p[-6]), float(p[7]/p[-7])
        pi = ia_master(p)
        mean_no = float(sum(x*w for x, w in enumerate(pi)))
        variance = 0.0
        for side in (0, 8):
            logs: list[float] = []
            for i in range(side, side+8):
                q = _jb_fit(counts, i)
                logs.append(math.log(q[6]*q[7]/(q[-6]*q[-7])))
            mean = math.fsum(logs)/8
            variance += 7/8*math.fsum((v-mean)**2 for v in logs)
        low, high = jb_transient(p, IA_LENGTH[t])
        out.append(dict(T=t, first=lo, last=hi, K6=k6, K7=k7, Knet=k6*k7, over_JANAF=k6*k7/net,
                        transient_0=low, transient_8=high,
                        K6_over_model=k6/model["K6"], K7_over_model=k7/model["K7"],
                        log_K_jackknife_SE=math.sqrt(variance), stationary_NO=mean_no,
                        **{f"p{c}": float(p[c]) for c in HA_CASES}))
    return out



JB_RATE_PIN = "bfec96d4017cb69c8a868d3fcd6a7e7d3ad29f5c7f8a1387300aa968abd587c2"
JB_BATCHES = {6: 320, 7: 1, -6: 1, -7: 16}


def jb_block(task: tuple[Path, int, int, float]) -> Record:
    """Independent eligible selections for one direction. No persistent cell."""
    root, c, index, cap = task
    start = token = time.process_time()
    d = HA_CASES.index(c)
    address = 32*d+index
    key = 7100000000+address
    rng, geom = Random(2*key), Random(2*key+1)
    sp = (qct.AIR_SPECIES if c > 0 else qct.REVERSE_AIR)[abs(c)]
    batch = _IABatch()
    batch.meta = (h.L * 80)(*([d, 0, 1, 2]*20))
    batch.u = (h.L * 123)()
    active = admitted = ticks = peak = 0
    fates = [0]*5
    sheets = {2: 0, 3: 0, 4: 0}
    raw = root / f"rate_{address:03d}.tsv"
    with raw.open("x", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(HA_FLIGHT)
        for j in range(JB_BATCHES[c]):
            token = ia_budget(token, cap)
            seed, *seeds = (rng.getrandbits(64) for _ in range(5))
            batch.draw(3500, seed, IA_BLOCK)
            h.check(batch.sums[d] == IA_BLOCK, "fixed exposure")
            active += batch.sums[4+d]
            admitted += batch.sums[8+d]
            for i, (tag, direction, u, arm) in enumerate(batch.candidates(3500, seeds)):
                if i % 64 == 0:
                    token = ia_budget(token, cap)
                offset, slot = divmod(tag, 20)
                trial = j*IA_BLOCK+offset+1
                h.check(direction == c and offset < IA_BLOCK, "fixed direction")
                first = (((12582912+address) << 32)+trial) << 8
                nonce, sheet = _connected_mark(sp, first)
                f = ha_launch(c, sp, u, 3500, nonce, geom, prepared=arm)
                if f is None or f.sheet != sheet:
                    raise ArithmeticError("fixed launch mismatch")
                obs, end, defect = ha_fly(c, f)
                writer.writerow((trial, slot, 0, 1, 2, c, nonce, sheet, *obs, defect, f.root(), end.root()))
                ticks += obs[0]
                fates[obs[1]] += 1
                peak = max(peak, abs(defect))
                sheets[sheet] += int(obs[1] == 1)
    result = dict(case=c, block=index, key=key, selections=JB_BATCHES[c]*IA_BLOCK, active=active,
                  admitted=admitted, integrated=sum(fates), ticks=ticks, peak=peak,
                  **{f"fate{i}": v for i, v in enumerate(fates)}, **{f"hits{s}": n for s, n in sheets.items()},
                  raw=raw.name, bytes=raw.stat().st_size, sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),
                  cpu_s=round(time.process_time()-start, 6))
    ia_budget(token, cap)
    return result


def jb_rates(blocks: list[Record]) -> tuple[list[Record], Record]:
    """Independent Bernoulli counting errors, with no ancestral clustering."""
    h.check([(r["case"], r["block"]) for r in blocks] == list(product(HA_CASES, range(32))), "block census")
    for r in blocks:
        c = r["case"]
        h.check(r["selections"] == JB_BATCHES[c]*IA_BLOCK and
                r["selections"] >= r["active"] >= r["admitted"] >= r["integrated"] >= r["fate1"] > -1 and
                r["integrated"] == sum(r[f"fate{i}"] for i in range(5)) and
                r["fate1"] == sum(r[f"hits{s}"] for s in (2, 3, 4)) and
                r["hits3"] == (r["fate1"] if abs(c) == 6 else 0) and 0 <= r["peak"]*100 <= air.DEN,
                "block counts")
    p: dict[int, Fraction] = {}
    errors: dict[int, float] = {}
    rates: list[Record] = []
    for c in HA_CASES:
        rows = [r for r in blocks if r["case"] == c]
        totals = {k: sum(r[k] for r in rows) for k in ("selections", "active", "admitted", "integrated",
                                                      "ticks", "fate0", "fate1", "fate2", "fate3", "fate4",
                                                      "hits2", "hits3", "hits4")}
        p[c] = Fraction(totals["fate1"], totals["selections"])
        h.check(p[c] > 0, "empty independent rate")
        k = HA_C*float(p[c])
        errors[c] = math.sqrt((1-p[c])/totals["fate1"])
        rates.append(dict(T=3500, case=c, **totals, probability=str(p[c]), k=k, se=k*errors[c],
                          max_defect_eV=max(r["peak"] for r in rows)/air.DEN))
    pi = ia_master(p)
    result: Record = dict(T=3500, stationary_NO=float(sum(x*w for x, w in enumerate(pi))))
    for cases, label in (((6,), "K6"), ((7,), "K7"), ((6, 7), "Knet")):
        ratio = float(math.prod(p[c]/p[-c] for c in cases))
        result[label] = ratio
        result[label+"_log_SE"] = math.hypot(*(errors[i] for c in cases for i in (c, -c)))
        for source in ("model", "JANAF"):
            ref = ha_ref(3500, source)
            result[label+"_over_"+source] = ratio/math.prod(ref[f"K{c}"] for c in cases)
    return rates, result


def jb_contacts(root: Path, jobs: int, cap: float) -> None:
    import multiprocessing as mp

    plan = Path(f"runs/{JB_PLAN.name}_RATE_PLAN.md")
    h.check(hashlib.sha256(plan.read_bytes()).hexdigest() == JB_RATE_PIN, "fixed rate registration")
    if not 0 < cap <= 13000:
        raise ValueError("fixed rate CPU allowance")
    ctx = mp.get_context("fork")
    budget = ctx.Value("d", 0.0)
    tasks = [(root, c, i, cap) for c in HA_CASES for i in range(32)]
    with ctx.Pool(jobs, initializer=ia_init, initargs=(budget,)) as pool:
        blocks = pool.map(jb_block, tasks, chunksize=1)
    for r in blocks:
        data = (root / r["raw"]).read_bytes()
        h.check(hashlib.sha256(data).hexdigest() == r["sha256"] and len(data) == r["bytes"]
                and data.count(b"\n") == r["integrated"]+1, "independent flight file")
    rates, comparison = jb_rates(blocks)
    for name, table in (("blocks", blocks), ("fixed", rates), ("comparison", [comparison])):
        save(root / f"{JB_PLAN.name}_{name}.tsv", table)
    print("Fixed exposure CPU s", sum(r["cpu_s"] for r in blocks))
    print(comparison)



def jb_sampling(bins: list[Record], draws: int = 20000) -> Record:
    """Parametric check of finite-prefix bias under a stationary collision kernel.

    Off-ledger Monte Carlo, optional NumPy. Keep the two observed exothermic
    probabilities and impose the classical ratios for the other two. Each
    replicate starts eight roots per side. Skip nulls geometrically but count
    their actual selection types conditional on no reaction.
    """
    import numpy as np

    t, seed = 3500, 38003500
    ref = ha_ref(t, "model")
    p, _ = ia_fit([r for r in bins if r["T"] == t and not r["branch"]])
    observed = float(p[6]*p[7]/(p[-6]*p[-7]))
    target = ref["K6"]*ref["K7"]
    rates = np.array([ref["K6"]*float(p[-6]), float(p[7]), float(p[-6]), float(p[7])/ref["K7"]])
    rng = np.random.default_rng(seed)
    remaining = np.full(16*draws, IA_LENGTH[t]*3//4, dtype=np.int64)
    x = np.tile([0]*8+[8]*8, draws)
    slots = np.array([ha_counts(i)[2+i % 2] for i in range(10)])
    tries = np.zeros((4, len(x)), dtype=np.int64)
    hits = np.zeros_like(tries)
    while (idx := np.flatnonzero(remaining)).size:
        state = x[idx]
        f, r = state % 2, 3-state % 2
        up, down = slots[state]*rates[f], state*rates[r]
        wait = rng.geometric((up+down)/20)
        event = wait <= remaining[idx]
        used = np.minimum(wait, remaining[idx])
        remaining[idx] -= used
        misses = used-event
        # Conditional multinomial in two binomial draws. There may be
        # zero inert slots. No risks beyond the end of the window.
        inert = 20-slots[state]-state
        other = rng.binomial(misses, inert/(20-up-down))
        eligible = misses-other
        nf = rng.binomial(eligible, (slots[state]-up)/((slots[state]-up)+(state-down)))
        forward = event & (rng.random(len(idx)) < up/(up+down))
        reverse = event & ~forward
        tries[f, idx] += nf+forward
        tries[r, idx] += eligible-nf+reverse
        hits[f, idx] += forward
        hits[r, idx] += reverse
        x[idx] += forward.astype(np.int64)-reverse
    totals = hits.reshape(4, draws, 16).sum(axis=2)
    good = np.all(totals > 0, axis=0)
    fit = totals[:, good]/tries.reshape(4, draws, 16).sum(axis=2)[:, good]
    k6, k7 = fit[0]/fit[2], fit[1]/fit[3]
    net = k6*k7
    weights = [np.ones(len(net))]
    for i in range(9):
        weights.append(weights[-1]*slots[i]*(k7 if i % 2 else k6)/(i+1))
    means = np.asarray(sum(i*w for i, w in enumerate(weights))/sum(weights))
    return dict(T=t, seed=seed, draws=draws, valid=len(net), true_K=target,
                mean_K=float(net.mean()), mean_log_error=float(np.log(net/target).mean()),
                median_K=float(np.median(net)), q025=float(np.quantile(net, .025)),
                q975=float(np.quantile(net, .975)), observed_K=observed,
                at_least_observed=int((net >= observed).sum()), true_NO=ref["cell_NO"],
                mean_fitted_NO=float(means.mean()), sd_fitted_NO=float(means.std(ddof=1)))


def jb_references(root: Path) -> None:
    archive = [ha_parse(r) for r in eb_read(Path(f"runs/{IA_NAME}_bins.tsv"))]
    static = [row for t in JB_TEMPS for row in jb_terms(t)]
    cells = [jb_cell(t, source) for t in JB_TEMPS for source in ("model", "JANAF")]
    windows = [row for t in IA_LENGTH for row in jb_windows(t, archive)]
    sampling = jb_sampling(archive)
    for name, table in (("thermo", static), ("cells", cells), ("windows", windows), ("sampling", [sampling])):
        save(root / f"{JB_PLAN.name}_{name}.tsv", table)
    print("Historical RM-38 sensitivity", sampling)



def ia_analyze(root: Path, plan: _CellPlan = IA_PLAN) -> None:
    series, events = ia_load(root, plan)
    tables = ia_tables(series, plan)
    for name, data in dict(bins=series, events=events, **tables).items():
        save(root / f"{plan.name}_{name}.tsv", data)
    for s in tables["scores"]:
        print(plan.name, s["T"], s["verdict"], s["low"], s["high"], s["NO"], s["raw"], s["weighted"])



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rm26b", action="store_true")
    mode.add_argument("--rm26c", action="store_true")
    mode.add_argument("--rm32", action="store_true")
    mode.add_argument("--rm33", action="store_true")
    mode.add_argument("--rm35", action="store_true")
    mode.add_argument("--rm38", action="store_true")
    mode.add_argument("--rm38b", action="store_true")
    parser.add_argument("--stage", choices=("all", "reproduce", "simulate", "analyze", "references", "contacts"),
                        default="all")
    parser.add_argument("--cpu-limit", type=float, default=3000, help="CPU seconds for RM-38b fixed-rate check")
    args = parser.parse_args()
    if args.stage == "contacts" and not (args.rm35 or args.rm38b):
        parser.error("contacts requires --rm35 or --rm38b")
    if args.stage == "references" and not (args.rm32 or args.rm33 or args.rm35 or args.rm38b):
        parser.error("references requires --rm32, --rm33, --rm35 or --rm38b")
    root = args.directory
    root.mkdir(parents=True, exist_ok=True)
    if args.rm38b and args.stage == "references":
        jb_pins()
        jb_references(root)
        return
    if args.rm38b and args.stage == "contacts":
        if args.jobs < 1 or args.cache:
            parser.error("use positive jobs and no cache")
        jb_pins()
        jb_contacts(root, args.jobs, args.cpu_limit)
        return
    if args.rm38 or args.rm38b:
        if args.stage not in ("simulate", "analyze", "all") or args.jobs < 1 or args.cache:
            parser.error("use --rm38 or --rm38b with simulate, analyze or all, positive jobs and no cache")
        plan = JB_PLAN if args.rm38b else IA_PLAN
        if args.rm38b:
            jb_pins()
        else:
            ia_pins()
        if args.stage in ("simulate", "all"):
            ia_simulate(root, args.jobs, plan)
        if args.stage in ("analyze", "all"):
            ia_analyze(root, plan)
        return
    if args.rm35:
        if args.stage == "reproduce" or args.cache or args.jobs < 1:
            parser.error("use --rm35 with positive jobs and no cache or reproduce stage")
        ha_arm(root, args.stage, args.jobs)
        if args.stage in ("all", "contacts"):
            ha_contacts(root)
        return
    if args.rm33:
        if args.stage == "reproduce" or args.cache or args.jobs < 1:
            parser.error("use --rm33 with positive jobs and no cache or reproduce stage")
        ga_pins()
        if args.stage in ("all", "references"):
            save(root / f"{GA_NAME}_equilibrium.tsv", ga_references())
        if args.stage in ("simulate", "all"):
            ga_simulate(root, args.jobs)
        if args.stage in ("analyze", "all"):
            ga_analyze(root)
        return
    if args.rm32:
        if args.stage == "reproduce" or args.cache or args.jobs < 1:
            parser.error("use --rm32 with a positive job count, no cache and no historical control")
        if args.stage in ("all", "references"):
            fe_pins()
            save(root / f"{FE_NAME}_equilibrium.tsv", fe_references())
            save(root / f"{FE_NAME}_canonical.tsv", [fe_canonical(t, ref) for t in TEMPS for ref in ("model", "JANAF")])
        if args.stage in ("simulate", "all"):
            fe_simulate(root, args.jobs)
        if args.stage in ("analyze", "all"):
            fe_analyze(root)
        return
    if args.rm26c:
        eb_arm(root, args.cache, args.jobs, args.stage)
        return
    if args.rm26b:
        dd_arm(root, args.cache, args.jobs)
        return
    for t in TEMPS:
        rows, rates, summary = run(t, root / f"trace_{t}.jsonl", args.cache / f"{t}.tape" if args.cache else None)
        save(root / f"series_{t}.tsv", rows)
        save(root / f"rates_{t}.tsv", rates)
        save(root / f"audit_{t}.tsv", [summary])
        print(t, rates[0]["decision"])


if __name__ == "__main__":
    main()
