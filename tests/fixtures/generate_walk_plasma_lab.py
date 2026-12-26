"""Build the Explorer lesson 11 fixture, or check its bytes.

The two AE-1 prediction diagnostics print their verdicts independently of
the byte check. Use --score for the strict prediction exit status.
"""

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import chain, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from simtheory.walk_plasma_xb3 import MODES, Ratio, audit, check, crossing, display, freeze, mean_interval, period_ok
from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, RationalPhaseWalk

PLAN = ROOT / "runs/2026-12-26_explorer_lesson11_REGISTRATION.md"
DIGEST = "0b3b32188f09aba63ebc988c7830056bfdbbdf93c78e955dcdebbc91e4f1e7e6"
OUT = HERE / "walk_plasma_lab.json"
TICKS, WINDOW = 1024, 256
SNAPSHOTS = (0, 1, 2, 4, 16)


def compact(value: object) -> bytes:
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def frame(w: RationalPhaseWalk, a: int) -> list[int | str]:
    """Tick, incoming bin, then unreduced signed hex, including the four complex arrivals."""
    words = (w.L, w.B, w.U, w.V, w.W, w.I, *chain.from_iterable(w.orbit.psi))
    return [w.t, a, *(format(v, "x") for v in words)]


def round_tenths(period: Ratio) -> int:
    n, d = period
    return (20 * n + d) // (2 * d)


def history(job: tuple[int, int]) -> tuple[dict, Ratio | None, str, int]:
    s, mode = job
    w = RationalPhaseWalk.start(s, 1 << 30, 17, mode)
    trace = hashlib.sha256()
    times, snapshots, plot = [], [], []
    a = first_down = first_up = 0
    peak, at_down = (0, 1), (0, 1)
    window_count, window_tenths = 0, None
    report = ""
    misses = 0
    for t in range(TICKS + 1):
        if t:
            old, w = w, w.step()
            a, before = audit(old, w, 0 if mode == PHASE_OFF else -3217)
            # 'before' and w.U are both numerators on the NEW denominator.
            if before > 0 >= w.U:
                times.append(crossing(old.t, before, w.U))
                if not first_down:
                    first_down = t
                    at_down = (w.orbit.crossing[0], sum(w.orbit.weights))
            if before < 0 <= w.U and not first_up:
                first_up = t
                check(w.orbit.crossing[0] < 0, "velocity at upward crossing")
        if t <= 64:
            speed, total = abs(w.orbit.crossing[0]), sum(w.orbit.weights)
            if speed * peak[1] > peak[0] * total:
                peak = speed, total
        if t == WINDOW and mode == FULL:
            short = mean_interval(times)
            if short is None:
                raise ValueError("no graph period")
            # Preserve the registered prediction and report its verdict even when it misses.
            target = (1133, 565, 375)[s - 1]
            window_count, window_tenths = len(times), round_tenths(short)
            verdict = "PASS" if window_tenths == target else "FAIL"
            misses += int(window_tenths != target)
            report = (
                f"AE-1 short s={s} crossings={window_count} mean={display(short)} "
                f"tenths={window_tenths} expected={target} prediction={verdict}\n"
            )
        row = frame(w, a)
        trace.update(compact(row))
        trace.update(b"\n")
        if t in SNAPSHOTS:
            snapshots.append(row)
        if t <= WINDOW:
            field = (w.U << w.p) * 10**6 // w.B
            velocity = w.orbit.crossing[0] * 10**9 // sum(w.orbit.weights)
            plot.append([field, velocity])

    period = mean_interval(times)
    tenths = digest = None
    if mode == FULL:
        if period is None or not period_ok(s, len(times), period):
            raise ValueError(f"failed XB-3 period for s={s}")
        n, d = period
        check(0 < first_down < first_up and abs(4 * first_down * d - n) <= 8 * d, "quarter period")
        r, b = at_down[0] * peak[1], peak[0] * at_down[1]
        check(r > 0 and b > 0, "velocity signs")
        verdict = "PASS" if 5 * r >= 4 * b else "FAIL"
        misses += int(5 * r < 4 * b)
        tenths = round_tenths(period)
        digest = hashlib.sha256(compact([format(n, "x"), format(d, "x")]) + b"\n").hexdigest()
        check((len(times), tenths) == ((9, 1133), (18, 565), (28, 375))[s - 1], "lesson prediction")
        report += (
            f"AE-1 full s={s} crossings={len(times)} mean={display(period)} "
            f"first_down={first_down} first_up={first_up} tenths={tenths} "
            f"down_over_peak_ppm={10**6 * r // b} expected_min=800000 prediction={verdict}"
        )
    else:
        check(not times and period is None, "control crossings")
    result = {
        "s": s,
        "mode": MODES[mode],
        "count": len(times),
        "periodTenths": tenths,
        "windowCount": window_count,
        "windowTenths": window_tenths,
        "periodSha256": digest,
        "traceSha256": trace.hexdigest(),
        "snapshots": snapshots,
        "plot": plot,
    }
    return result, period, report, misses


def build() -> tuple[bytes, int]:
    check(hashlib.sha256(PLAN.read_bytes()).hexdigest() == DIGEST, "lesson 11 registration mismatch")
    freeze()
    cases, periods = [], []
    misses = 0
    jobs = product((1, 2, 3), (FULL, FEEDBACK_OFF, PHASE_OFF))
    with ProcessPoolExecutor(max_workers=min(9, os.cpu_count() or 1)) as pool:
        for case, period, report, failed in pool.map(history, jobs):
            cases.append(case)
            misses += failed
            if period is not None:
                periods.append(period)
                print(report)
    (n1, d1), (n2, d2), (n3, d3) = periods
    check(n1 * d2 > n2 * d1 and n2 * d3 > n3 * d2, "period ordering")
    for s, (n, d) in enumerate(periods, 1):
        check(100 * abs(s * n * d1 - n1 * d) <= n1 * d, "inverse square root trend")
    print(f"AE-1 predictions={'FAIL' if misses else 'PASS'} misses={misses} (separate from file verification)")
    return compact({"ticks": TICKS, "window": WINDOW, "cases": cases}) + b"\n", misses


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--score", action="store_true", help="read only, exit 1 on any missed AE-1 prediction")
    action.add_argument("--check", action="store_true", help="reject missing or stale data without writing")
    args = parser.parse_args()
    data, misses = build()
    if args.check or args.score:
        if not OUT.is_file() or OUT.read_bytes() != data:
            parser.error(f"Missing or stale {OUT.name}. Review Python changes before regeneration.")
    else:
        OUT.write_bytes(data)
    print(f"{OUT.name}  {len(data)} bytes  SHA-256 {hashlib.sha256(data).hexdigest()}")
    if args.score and misses:
        sys.exit(1)
