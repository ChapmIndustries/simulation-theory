"""Shared XB-3 helpers (exact period, crossing and transition audit).

Moved verbatim from experiments/walk_plasma3.py so the XB-3 runner and the
Explorer lesson 11 fixture generator share one copy (AGENTS.md: shared helpers
live in src/simtheory/). The XB-3 stdout is unchanged by the move.
"""

from __future__ import annotations

import hashlib
from itertools import product
from pathlib import Path

from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, RationalPhaseWalk

REGISTRATION = Path(__file__).resolve().parents[2] / "runs/2026-12-26_walk_plasma3_REGISTRATION.md"
DIGEST = "6dbd5f2d2b22584ad4a85b1e673eb07e3aecdfbf39bd3e11b3ee4daddc24b314"
MODES = ("full", "feedback-off", "phase-off")
PERIODS = ((113335, 113336), (56514, 56515), (37502, 37503))
Ratio = tuple[int, int]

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


def check(ok: bool, why: str) -> None:
    if not ok:
        raise ValueError(why)


def freeze(path: Path = REGISTRATION) -> None:
    check(hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST, "registration mismatch")


def crossing(t: int, old: int, new: int) -> Ratio:
    """old and new must already be in the same units."""
    check(old > 0 >= new, "crossing signs")
    den = old - new
    return t * den + old, den


def mean_interval(times: list[Ratio]) -> Ratio | None:
    if len(times) < 2:
        return None
    a, b = times[0]
    c, d = times[-1]
    return c * b - a * d, (len(times) - 1) * b * d


def period_ok(s: int, count: int, period: Ratio | None) -> bool:
    if period is None or count < 7:
        return False
    lo, hi = PERIODS[s - 1]
    n, d = period
    return n > 0 and d > 0 and 99 * hi * d <= 100000 * n <= 101 * lo * d


def display(period: Ratio | None) -> str:
    if period is None:
        return "-"
    n, d = period
    whole, frac = divmod(n * 10**9 // d, 10**9)
    return f"{whole}.{frac:09d}"


def audit(old: RationalPhaseWalk, w: RationalPhaseWalk, first: int) -> tuple[int, int]:
    """Reconstruct the kick and the signed source from the arrived channel weights."""
    s, q, p, mode = old.s, old.Q, old.p, old.mode
    check((w.s, w.Q, w.p, w.mode, w.t) == (s, q, p, mode, old.t + 1), "schedule")
    h = old.V - (0 if mode == PHASE_OFF else 355 * old.U)
    k, r = divmod(q * h, 904 * old.B)
    a = k + int(r > 452 * old.B or (r == 452 * old.B and k % 2 != 0))
    D = 4 * q**2 + a**2
    f = 2 * D**2
    check(abs(a) <= q // 256 and w.V == f * h and w.L == old.L * D and w.B == old.B * f, "kick")
    check(w.L.bit_length() == 1 + (62 if q == 2**30 else 64) * w.t, "bit growth")
    east, north, west, south = w.orbit.weights
    dx, dy = east - west, north - south
    mass = sum(w.orbit.weights)
    check(dx == -dy and mass << (p - 2) == w.B and mass == f * sum(old.orbit.weights), "norm or continuity")
    check(w.rho == -w.background == s * s * (w.B >> 6), "Gauss")
    coeff = s * s * (512 if p == 17 else 1024)
    check(w.current == (coeff * dx, coeff * dy), "charge units")
    source = 0 if mode == FEEDBACK_OFF else coeff
    before = f * old.U
    check(before - w.U == source * dx and w.U - before == source * dy, "Ampere")
    check(w.I == -coeff * dx, "impulse")
    if mode != FULL:
        check(w.U << p == w.B and w.W == 0, "control field")
    if mode == PHASE_OFF:
        check(dx == a == 0, "phase-off motion")
    if w.t == 1:
        check(a == first and dx == 0, "first hop")
    if w.t == 2:
        b, c = 4 * q**2 - first**2, 4 * q * first
        check(dx * (4 * q**2 + first**2) ** 2 == -b * c * mass, "second hop")
        check(mode == PHASE_OFF or dx > 0, "second hop sign")
    return a, before
