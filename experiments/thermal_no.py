"""Registered RM-26 runs. Only statistics and the continuous clock use floats."""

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


def geometry() -> air.Frame:
    """Rejection on a periodic Cartesian grid. Axes from uniform integer balls."""
    rng = Random(30261230)
    cells: dict[tuple[int, ...], list[b.Vector]] = {}
    positions: list[b.Vector] = []
    width = 8 * b.Q
    for i in range(N2 + O2 + O):
        while True:
            x = (rng.randrange(SIDE), rng.randrange(SIDE), rng.randrange(SIDE))
            key = tuple(v // width for v in x)
            near = product(*[[(u - 1) % 8, u, (u + 1) % 8] for u in key])
            if all(
                sum(((a - c + SIDE // 2) % SIDE - SIDE // 2) ** 2 for a, c in zip(x, y, strict=True))
                > (7 * b.Q // 2) ** 2
                for cell in near
                for y in cells.get(cell, ())
            ):
                cells.setdefault(key, []).append(x)
                break
        if i >= N2 + O2:
            positions.append(x)
            continue
        while True:
            d = tuple(rng.randrange(-b.Q, b.Q + 1) for _ in range(3))
            r2 = sum(u * u for u in d)
            if 0 < r2 <= b.Q * b.Q:
                break
        length = round(b.Q * Fraction(air.PARAM[5 if i < N2 else 2][1]))
        r = math.isqrt(r2 << 64)
        dx = tuple(b.nearest(u * length * b.Q, 2 * r) for u in d)
        for sign in (-1, 1):
            positions.append(((x[0] + sign * dx[0]) % SIDE, (x[1] + sign * dx[1]) % SIDE, (x[2] + sign * dx[2]) % SIDE))
    return air.Frame(SIDE, SP, tuple(positions), (b.ZERO,) * len(SP))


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


def run(temp: int, raw: Path, tape: Path | None = None) -> tuple[list[Record], list[Record], Record]:
    require_pins()
    if temp not in TEMPS:
        raise ValueError("registered targets only")
    t0 = time.process_time()
    seed = 30260000 + temp
    rule = bath.SpeciesRadialLaw(seed, 4096, temp, temp)
    initial = geometry()
    engine = h.Engine(initial, temp, seed)
    snap = engine.run(0)
    h.check(snap.end[9:] == (0, 0, 0, 0, O), "entry census")
    chain = hashlib.sha256(
        h.DOMAIN + bytes.fromhex(PIN) + bytes.fromhex(initial.root()) + h.canonical((temp, seed))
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
    # Optional exact cache of independent radial vectors, verified before use.
    cached = tape.read_bytes() if tape else None
    width = len(SP) * 24
    if cached is not None:
        h.check(len(cached) == width * (STEPS // 16) and hashlib.sha256(cached).hexdigest() == TAPES[temp], "bath tape")
    with raw.open("xb") as stream:
        for tick in range(0, STEPS, 8):
            change: h.Row = ()
            new_p = None
            if tick % 16 == 0:
                k = tick // 16
                d = cached[k * width : (k + 1) * width] if cached is not None else h.draw_row(rule, SP, tick, temp)
                dh.update(d)
                new_p, change = h.contact(snap, SP, d, tick % rule.period == 0)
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
                        N=0,
                        strict_NO=0,
                        strict_N=0,
                        O=O,
                        mean_NO=0.0,
                        mean_N=0.0,
                        T_O=temperature(origin[1], 1, 2 * O2 + O),
                        T_N=temperature(origin[2], 1, 2 * N2),
                        peak_eV=0.0,
                        entries=0,
                    )
                )
            defects = tuple(h.audit(row, origin, account) for row in snap.rows)
            peak = max(peak, max(map(abs, defects)))
            events.extend(engine.events)
            for t, row in enumerate(snap.rows[1:], tick + 1):
                if t > STEPS // 2:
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
            if end % 256 == 0:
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
                        mean_NO=bin_sum[9] / 256,
                        mean_N=bin_sum[10] / 256,
                        T_O=temperature(bin_sum[1], 256, 2 * O2 + O),
                        T_N=temperature(bin_sum[2], 256, 2 * N2),
                        peak_eV=peak / air.DEN,
                        entries=sum(e[1] == 0 for e in events),
                    )
                )
                bin_sum = [0] * 14
            if end % 1024 == 0:
                print(temp, end, chain.hex(), round(time.process_time() - t0, 3), flush=True)
    engine.close()
    nlate = Fraction(late_n, STEPS // 2)
    predictions = [forecast(temp, source, snap.end[9], nlate) for source in ("k", "ref")]
    entries = [e for e in events if e[1] == 0]
    c6 = [e for e in entries if e[5] == 6]
    evidence = dict(
        T=temp,
        blocks=STEPS // 8,
        contacts=STEPS // 16,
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
        T_O=temperature(totals[1], STEPS, 2 * O2 + O),
        T_N=temperature(totals[2], STEPS, 2 * N2),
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
        * N2
        * O
        * float(TICK * STEPS / V),
    )
    print(h.canonical(evidence).decode(), flush=True)
    return history, predictions, evidence


TAPES: dict[int, str] = {
    2500: "dfb9c47cf2866faecbfbe783c5308358332592111cea72915723e5e492653c5d",
    3000: "855e05e7ee34515b076ebd5ae4567fd6a7f6244a97fd993f17b2553ebe8e6bdc",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    root = args.directory
    root.mkdir(parents=True, exist_ok=True)
    for t in TEMPS:
        rows, rates, summary = run(t, root / f"trace_{t}.jsonl", args.cache / f"{t}.tape" if args.cache else None)
        save(root / f"series_{t}.tsv", rows)
        save(root / f"rates_{t}.tsv", rates)
        save(root / f"audit_{t}.tsv", [summary])
        print(t, rates[0]["decision"])


if __name__ == "__main__":
    main()
