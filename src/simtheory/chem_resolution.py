"""A1-A3 trajectory analysis. No ledger writes."""

from __future__ import annotations

from itertools import product
from math import log2, sqrt
from random import Random
from statistics import median
from time import process_time
from typing import Any

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_subcycle import Subcycle, Vecs, bound8

HOT_END = "ca59eea7af40a7bc0f8354bf07767ac2321c63a14ad7ce3de4bdd0a3cdbe6a81"
CASES = ("H0", "H5", "H11", "water")
GRID = tuple((c, n) for n in (8, 4, 2, 1) for c in CASES if n != 8 or c != "water")
TICKS = 65536


def genesis(case: str, n: int) -> Subcycle:
    if case not in CASES:
        raise ValueError("unknown case")
    h = 8 * b.Q
    if case == "water":
        x, y = 2549675538, 3292951572
        d, e = b.nearest(b.Q, 250), b.nearest(b.Q, 500)
        pos = ((h, h, h), (h + x + d, h + y + e, h), (h + x, h - y, h))
        return Subcycle.start(b.State(2 * h, (1, 0, 0), pos, (b.ZERO,) * 3), n)
    pts: list[b.Vector] = []
    for k, (i, j, z) in enumerate(list(product((2, 7, 12), repeat=3))[:12]):
        pts.append((i * b.Q, j * b.Q, z * b.Q))
        if k < 4:
            pts.append((i * b.Q + b.nearest(74144 * b.Q, 100000), j * b.Q, z * b.Q))
    rng = Random(581)
    v = [[rng.randint(-70000000, 70000000) for _ in range(3)] for _ in pts]
    for axis in range(3):
        mean = sum(r[axis] for r in v) // 16
        for r in v:
            r[axis] -= mean
        v[0][axis] -= sum(r[axis] for r in v)
    p = tuple((4096 * a, 4096 * c, 4096 * d) for a, c, d in v)
    return Subcycle.start(b.State(15 * b.Q, (0,) * 16, tuple(pts), p), n, int(case[1:]))


def within(span: int, diff: int, window: int, den: int, water: bool) -> bool:
    k = 1000000 if water else 100
    return span * k <= 10 * den and abs(diff) * k <= den * window


def track(job: tuple[str, int]) -> dict[str, Any]:
    start = process_time()
    case, n = job
    s = initial = genesis(case, n)
    count = TICKS * n
    window = count // 8
    den = s.factor * b.U
    momentum = s.frame.momentum()
    ok = True
    previous: b.Evaluation | None = None
    shifts: Vecs = ()
    first = last = peak = peak_t = prev_e = bound_max = 0
    low = high = short = 0
    d2 = initial.frame.box**2
    closest = -1
    for t in range(count):
        frame = s.frame
        f = frame.forces()
        value = s.numerator(f)
        if previous is None:
            low = high = value
        else:
            jump = abs(value - prev_e)
            if jump > peak:
                peak, peak_t = jump, t - 1
            bound = bound8(f.potential - previous.potential, shifts, previous.kick, f.kick)
            bound_max = max(bound_max, bound)
            ok &= 8 * jump <= s.factor * bound
        low = min(low, value)
        high = max(high, value)
        if t == 64 * n - 1:
            short = high - low
        if t < window:
            first += value
        if t >= count - window:
            last += value
        # Any distance below the initial minimum is inside the neighbour list.
        for d in b.neighbours(frame.box, frame.x).values():
            sq = b.dot(d, d)
            if sq < d2:
                d2, closest = sq, t
        prev_e, previous = value, f
        s, shifts = s._advance(f)
        ok &= s.frame.momentum() == momentum and s.frame.species == initial.frame.species
        if t == 255:
            copy = s
            for _ in range(256):
                copy = copy.unstep()
            ok &= copy == initial
    old = s.original().root().hex() if n == 1 else None
    if case == "H0" and n == 1:
        ok &= old == HOT_END
    return dict(
        case=case,
        n=n,
        steps=count,
        root0=initial.root(),
        root_end=s.root(),
        original_end=old,
        sync0=str(initial.energy(True)),
        E0=float(initial.energy()),
        short=short / den,
        span=(high - low) / den,
        shift=(last - first) / (window * den),
        peak=peak / den,
        peak_from=peak_t,
        bound_max=bound_max / (8 * b.U),
        min_r=sqrt(d2) / b.Q,
        min_tick=closest,
        audit=ok,
        band=within(high - low, last - first, window, den, case == "water"),
        cpu_s=process_time() - start,
    )


def resolution(rows: list[dict[str, Any]]) -> dict[str, Any]:
    data = {(r["case"], r["n"]): r for r in rows}
    if set(data) != set(GRID) or len(rows) != len(GRID):
        raise ValueError("incomplete ladder")
    slopes: dict[str, float] = {}
    monotone = True
    for case in CASES:
        a, b1, c = (data[case, n]["short"] for n in (1, 2, 4))
        monotone &= a > b1 > c > 0
        slopes[case] = log2(a / c) / 2 if min(a, c) > 0 else 0.0
    hp = median(slopes[k] for k in CASES[:-1])
    a1 = monotone and all(1.5 <= p <= 2.5 for p in (hp, slopes["water"]))
    a2 = all(data[k, 4 if k == "water" else 8]["band"] for k in CASES)
    a3 = all(r["audit"] and r["steps"] == TICKS * r["n"] for r in rows)
    for water in (True, False):
        a3 &= len({r["sync0"] for r in rows if (r["case"] == "water") == water}) == 1
    return dict(order=slopes, H_median=hp, monotone=monotone, A1=a1, A2=a2, A3=a3)
