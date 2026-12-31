"""Registered RM-26 and RM-26b runs. Only analysis and the clock use floats."""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import time
from fractions import Fraction
from itertools import product
from pathlib import Path
from random import Random
from typing import Any

from simtheory import hot_air as h
from simtheory import qct
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air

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


def geometry(replica: int | None = None) -> air.Frame:
    """Rejection on a periodic Cartesian grid. Axes from uniform integer balls."""
    if replica is None:
        rng, sp = Random(30261230), SP
        kinds = (5,) * N2 + (2,) * O2 + (0,) * O
    else:
        dd_seed(replica)
        rng, sp = Random(31260000 + replica), DD_SP
        kinds = (5,) * DD_N2 + (0,) * DD_N + (2,) * DD_O2 + (0,) * DD_O
    cells: dict[tuple[int, ...], list[tuple[b.Vector, int]]] = {}
    positions: list[b.Vector] = []
    width = 8 * b.Q
    limits = (2 * b.Q, 3 * b.Q, 7 * b.Q // 2)
    for kind in kinds:
        while True:
            x = (rng.randrange(SIDE), rng.randrange(SIDE), rng.randrange(SIDE))
            key = tuple(v // width for v in x)
            near = product(*[[(u - 1) % 8, u, (u + 1) % 8] for u in key])
            if all(
                sum(((a - c + SIDE // 2) % SIDE - SIDE // 2) ** 2 for a, c in zip(x, y, strict=True))
                > limits[2 if replica is None else int(bool(kind)) + int(bool(other))] ** 2
                for cell in near
                for y, other in cells.get(cell, ())
            ):
                cells.setdefault(key, []).append((x, kind))
                break
        if not kind:
            positions.append(x)
            continue
        while True:
            d = tuple(rng.randrange(-b.Q, b.Q + 1) for _ in range(3))
            r2 = sum(u * u for u in d)
            if 0 < r2 <= b.Q * b.Q:
                break
        length = round(b.Q * Fraction(air.PARAM[kind][1]))
        r = math.isqrt(r2 << 64)
        dx = tuple(b.nearest(u * length * b.Q, 2 * r) for u in d)
        for sign in (-1, 1):
            positions.append(((x[0] + sign * dx[0]) % SIDE, (x[1] + sign * dx[1]) % SIDE, (x[2] + sign * dx[2]) % SIDE))
    return air.Frame(SIDE, sp, tuple(positions), (b.ZERO,) * len(sp))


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
    temp: int, raw: Path, tape: Path | None = None, *, replica: int | None = None
) -> tuple[list[Record], list[Record], Record]:
    require_pins()
    if temp not in TEMPS or (replica is not None and temp != DD_TEMP):
        raise ValueError("registered targets only")
    t0 = time.process_time()
    if replica is None:
        seed, pin, steps, interval = 30260000 + temp, PIN, STEPS, 256
        n2, o2, n, o = N2, O2, 0, O
    else:
        seed, pin, steps, interval = dd_seed(replica), DD_PIN, DD_STEPS, 2048
        n2, o2, n, o = DD_N2, DD_O2, DD_N, DD_O
    rule = bath.SpeciesRadialLaw(seed, 4096, temp, temp)
    initial = geometry(replica)
    sp = initial.species
    cached = tape.read_bytes() if tape else None
    width = len(sp) * 24
    if cached is not None:
        expected = TAPES[temp] if replica is None else DD_TAPES[replica]
        h.check(len(cached) == width * (steps // 16) and hashlib.sha256(cached).hexdigest() == expected, "bath tape")
    engine = h.Engine(initial, temp, seed)
    snap = engine.run(0)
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
            if tick % 16 == 0:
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
                print(temp if replica is None else seed, end, chain.hex(), round(time.process_time() - t0, 3), flush=True)
    engine.close()
    nlate = Fraction(late_n, steps // 2)
    predictions = [forecast(temp, source, snap.end[9], nlate) for source in ("k", "ref")] if replica is None else []
    entries = [e for e in events if e[1] == 0]
    c6 = [e for e in entries if e[5] == 6]
    evidence = dict(
        T=temp,
        blocks=steps // 8,
        contacts=steps // 16,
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
        evidence.update(dd_endpoint(snap, entries), replica=replica, seed=seed, late_N=float(nlate))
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



def dd_endpoint(snap: h.Snapshot, entries: list[h.Row]) -> Record:
    """Post-run ID co-occurrence, independent of which edges remain marked."""
    pairs = h.isolated_pairs(snap, DD_SP)
    products = [(a, c) for a, c in pairs if DD_SP[a] != DD_SP[c]]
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
        N2=sum(DD_SP[a] == DD_SP[c] == air.N for a, c in pairs),
        O2=sum(DD_SP[a] == DD_SP[c] == b.O for a, c in pairs),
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--rm26b", action="store_true")
    args = parser.parse_args()
    root = args.directory
    root.mkdir(parents=True, exist_ok=True)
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
