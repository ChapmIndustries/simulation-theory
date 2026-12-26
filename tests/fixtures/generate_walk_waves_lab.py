"""Rebuild the four full XB-4 histories for Explorer 12. Use --check to compare without writing."""

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import chain
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from experiments import walk_plasma4 as xb
from simtheory.contracts.rational_phase_walk import FULL
from simtheory.contracts.walk_waves import Box, require

PLAN = ROOT / "runs/2026-12-26_explorer_lesson12_REGISTRATION.md"
DIGEST = "bc7eb91a02e8939c3eb5a4542245c6dab6d66b92bb3c17f40963bad382974fb9"
OUT = HERE / "walk_waves_lab.json"
TICKS = (0, 1, 2, 4)
SITES = (0, 1, 7, 16, 31)


def compact(value: object) -> bytes:
    return json.dumps(value, separators=(",", ":")).encode("ascii") + b"\n"


def site(box: Box, r: int) -> list[str]:
    """Signed hex without prefixes. The four complex arrivals are ordered E, N, W, S."""
    words = box.e[r][0], box.v[r][0], box.j[r][0], box.rho[r], *chain.from_iterable(box.psi[r].psi)
    return [format(v, "x") for v in words]


def history(m: int) -> tuple[dict, Fraction]:
    row = xb.measure((m, FULL))
    read = xb.observe(m, FULL, row.fields, row.currents)
    require(row.job == (m, FULL) and row.active and not row.constant and read.restored, f"XB-4 restoration m={m}")
    require(len(row.roots) == (xb.T + 1) * 32 and row.bits == 59494, f"XB-4 state record m={m}")
    period = read.period
    if period is None or read.count != (3, 3, 3, 4)[m]:
        raise ValueError(f"Peak count m={m}")
    n, d = period.numerator, period.denominator
    require((200 * n + d) // (2 * d) == (3750, 3780, 3593, 2896)[m], f"Period m={m}")

    # measure() records fields and currents only. Read mobile density from
    # the spinor weights on a second pass, checking every root before use.
    box = xb.launch(m, FULL)
    density: list[tuple[int, ...]] = []
    snapshots: list[list[int | str]] = []
    digests: list[list[int | str]] = []
    for t in range(xb.T + 1):
        if t:
            box = box.step()
        where = f"m={m}, t={t}"
        require(box.t == t and box.state_root() == row.roots[32 * t : 32 * (t + 1)], f"Replay {where}")
        require(row.fields[t] == tuple((x << 62) // box.B for x, _ in box.e), f"Ex {where}")
        if t:
            require(row.currents[t - 1] == tuple((x << 62) // box.B for x, _ in box.j), f"Jx {where}")
        delta = tuple(v - 9 * (box.B >> 6) for v in box.rho)
        require(len(delta) == xb.W and sum(delta) == 0, f"Total mobile charge {where}")
        samples = tuple((x << 62) // box.B for x in delta)
        if m == 0 or t < 2:
            require(not any(delta), f"Uniform mobile charge {where}")
        elif t == 2:
            require(min(samples) < 0 < max(samples), f"Density lobes {where}")
        density.append(samples)
        if t in TICKS:
            snapshots.extend([t, r, format(box.B, "x"), *site(box, r)] for r in SITES)
        if t in (*TICKS, 16, xb.T):
            words = [format(box.B, "x")]
            for r in range(xb.W):
                words.extend(site(box, r))
            digests.append([t, hashlib.sha256(compact(words)).hexdigest()])

    for values in chain(row.fields, row.currents, density):
        require(len(values) == xb.W and all(abs(x) < 1 << 53 for x in values), f"Unsafe JS samples m={m}")
    return {
        "m": m,
        "field": row.fields,
        "density": density,
        "current": row.currents,
        "count": read.count,
        "period": [str(n), str(d)],
        "rootsSha256": hashlib.sha256(row.roots).hexdigest(),
        "snapshots": snapshots,
        "digests": digests,
    }, period


def build() -> bytes:
    require(hashlib.sha256(PLAN.read_bytes()).hexdigest() == DIGEST, "Lesson 12 registration mismatch")
    xb.freeze()
    require((xb.T, xb.W, xb.BITS) == (136, 32, 48), "XB-4 geometry or precision")
    cases = []
    periods: list[Fraction | None] = []
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for case, period in pool.map(history, range(4)):
            cases.append(case)
            periods.append(period)
            print(f"m={case['m']} peaks={case['count']} ticks={xb.show(period)} roots_sha256={case['rootsSha256']}")
    require(xb.timing_order(periods), "Expected P1 > P0 > P2 > P3")
    return compact({"ticks": xb.T, "width": xb.W, "cases": cases})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="reject missing or stale fixture without writing")
    args = parser.parse_args()
    data = build()
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != data:
            parser.error(f"Missing or stale {OUT.name}. Review the histories before regeneration.")
    else:
        OUT.write_bytes(data)
    print(f"PASS {OUT.name}  {len(data)} bytes  SHA-256 {hashlib.sha256(data).hexdigest()}")
