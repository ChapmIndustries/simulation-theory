"""XB-3 registered experiment. From the repository root, set PYTHONPATH=src."""

from __future__ import annotations

import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import combinations, product

from simtheory.contracts.rational_phase_walk import (
    FEEDBACK_OFF,
    FULL,
    PHASE_OFF,
    RationalPhaseWalk,
    tick_cap,
)
from simtheory.walk_plasma_xb3 import (
    DIGEST,
    MODES,
    Ratio,
    audit,
    check,
    crossing,
    display,
    freeze,
    mean_interval,
    period_ok,
)

T = 1024
BITS = 80
CASES = (("base", 1 << 30, 17, -3217), ("fine", 1 << 31, 17, -6434), ("half", 1 << 30, 18, -1608))
JOBS = tuple(product(range(3), (1, 2, 3), (FULL, FEEDBACK_OFF, PHASE_OFF)))
Series = tuple[int, ...]
Job = tuple[int, int, int]


def tangent(s: int, ticks: int = T) -> tuple[Series, Series]:
    """Integer matrix for the *unit-pulse* smooth reference. Retain the fast branch."""
    e = den = 1
    x = z = delta = 0
    m = 904 * 128
    field, speed = [], []
    for _ in range(ticks):
        delta = m * delta + (355 * 128) * e
        x, z, e = 2 * delta - m * z, m * x, m * e - 904 * s * s * x
        den *= m
        field.append((e << BITS) // den)
        speed.append((z << (BITS - 1)) // den)
    return tuple(field), tuple(speed)


def bounds(actual: Series, other: Series, reference: Series) -> Ratio:
    """Upper bound on relative squared error using outward integer enclosures."""
    check(len(actual) == len(other) == len(reference) > 0, "sample count")
    power = sum(max(0, abs(r) - 1) ** 2 for r in reference)
    check(power > 0, "reference power")
    return sum((abs(a - b) + 1) ** 2 for a, b in zip(actual, other, strict=True)), power


def within(bound: Ratio, divisor: int) -> bool:
    return divisor * bound[0] <= bound[1]


def ppt(bound: Ratio) -> int:
    num, den = bound
    return (10**12 * num + den - 1) // den


def compare(a: RationalPhaseWalk, b: RationalPhaseWalk) -> bytes:
    raw = a.state_root()
    check(a == b and raw == b.state_root() and len(raw) == 32, "replay mismatch")
    return raw


@dataclass(frozen=True)
class Record:
    job: Job
    e: Series
    v: Series
    count: int
    period: Ratio | None
    peak: int
    bits: int
    roots: bytes


def measure(job: Job) -> Record:
    i, s, mode = job
    _, q, p, kick = CASES[i]
    w = RationalPhaseWalk.start(s, q, p, mode)
    twin = RationalPhaseWalk.start(s, q, p, mode)
    check((w.s, w.Q, w.p, w.mode, w.t, w.U, w.V, w.L) == (s, q, p, mode, 0, 1, 0, 1), "genesis")
    roots = bytearray(compare(w, twin))
    e, v, times = [], [], []
    peak = 0
    for _ in range(T):
        old = w
        w, twin = w.step(), twin.step()
        a, before = audit(old, w, 0 if mode == PHASE_OFF else kick)
        roots.extend(compare(w, twin))
        peak = max(peak, abs(a))
        if before > 0 >= w.U:
            times.append(crossing(old.t, before, w.U))
        e.append((w.U << (p + BITS)) // w.B)
        v.append((w.orbit.crossing[0] << (p + BITS)) // sum(w.orbit.weights))
    return Record(job, tuple(e), tuple(v), len(times), mean_interval(times), peak, w.L.bit_length(), bytes(roots))


def descending(periods: list[Ratio | None]) -> bool:
    if len(periods) != 3 or any(p is None for p in periods):
        return False
    valid = [p for p in periods if p is not None]
    return all(a * d > b * c for (a, b), (c, d) in zip(valid, valid[1:]))


def score(rows: list[Record]) -> bool:
    check(tuple(r.job for r in rows) == JOBS, "history matrix")
    records = {r.job: r for r in rows}
    reference = {s: tangent(s) for s in (1, 2, 3)}
    stream = hashlib.sha256()
    passed = True
    print(f"XB-3 registration_sha256={DIGEST}")
    print("setting s mode crossings mean_ticks e_error_ppt v_error_ppt max_abs_a L_bits restored gate")
    for row in rows:
        i, s, mode = row.job
        check(len(row.roots) == 32 * (T + 1) and len(row.e) == len(row.v) == T, "incomplete record")
        stream.update(row.roots)
        e, v = reference[s]
        er, vr = bounds(row.e, e, e), bounds(row.v, v, v)
        restored = period_ok(s, row.count, row.period) and within(er, 400) and within(vr, 400)
        if mode == FULL:
            ok = restored
        else:
            ok = (
                not restored
                and row.count == 0
                and row.period is None
                and all(x == 1 << BITS for x in row.e)
                and (mode != PHASE_OFF or not any(row.v))
                and row.v != records[i, s, FULL].v
            )
        passed &= ok
        print(
            CASES[i][0],
            s,
            MODES[mode],
            row.count,
            display(row.period),
            ppt(er),
            ppt(vr),
            row.peak,
            row.bits,
            int(restored),
            "PASS" if ok else "FAIL",
        )
    for i, (name, q, _, _) in enumerate(CASES):
        order = descending([records[i, s, FULL].period for s in (1, 2, 3)])
        cap = tick_cap(q)
        ok = order and cap == (1024 if i == 1 else 1057)
        passed &= ok
        print(name, f"L_bits_per_tick={2 * q.bit_length()} cap={cap} order_and_cost=" + ("PASS" if ok else "FAIL"))
    print("normalized_pair s e_error_ppt v_error_ppt gate")
    for i, j in combinations(range(3), 2):
        for s in (1, 2, 3):
            ra, rb = records[i, s, FULL], records[j, s, FULL]
            er = bounds(ra.e, rb.e, reference[s][0])
            vr = bounds(ra.v, rb.v, reference[s][1])
            ok = within(er, 10000) and within(vr, 10000)
            passed &= ok
            print(f"{CASES[i][0]}/{CASES[j][0]}", s, ppt(er), ppt(vr), "PASS" if ok else "FAIL")
    print(f"histories={len(rows)} ticks_each={T} replay_pairs={len(rows) * (T + 1)} integrity=PASS")
    print(f"roots_sha256={stream.hexdigest()}")
    print("XB-3=" + ("PASS" if passed else "FAIL"))
    return passed


def main() -> int:
    freeze()
    workers = min(8, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(measure, JOBS))
    return 0 if score(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
