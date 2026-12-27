"""Shared XB-4 launch, exact reference and timing for the wave and spectral runners."""

from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb
from pathlib import Path

from simtheory.contracts.walk_waves import Box, Mesh, Setup, require

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-26_walk_plasma4_REGISTRATION.md"
DIGEST = "236d07dd3773705d4c0ee3762cf007e9aa4d5c97d6a4032a42b6cf4f4166059c"
MODES = ("full", "feedback-off", "phase-off")
JOBS = tuple(product(range(4), range(3)))

T, W, BITS = 136, 32, 48
PERIODS = ((37502, 37503), (37800, 37801), (35932, 35933), (28960, 28961))  # milliticks
# cos(pi*j/32) in 2^-30 units on one quadrant and cos(k) in 2^-50 units.
# Independent Taylor enclosures in test_walk_plasma4 certify the rounding.
QUADRANT = (
    1073741824,
    1068571464,
    1053110176,
    1027506862,
    992008094,
    946955747,
    892783698,
    830013654,
    759250125,
    681174602,
    596538995,
    506158392,
    410903207,
    311690799,
    209476638,
    105245103,
    0,
)
COS_K = (1125899906842624, 1104266055838614, 1040195879588265, 936151559033908)
Samples = tuple[tuple[int, ...], ...]


def freeze(path: Path = PLAN) -> None:
    require(hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST, "registration mismatch")


def pattern(m: int) -> tuple[int, ...]:
    if m not in range(4):
        raise ValueError("wave number")
    pulse = []
    for r in range(W):
        j = (2 * r + 1) * m % (2 * W)
        j = min(j, 2 * W - j)
        pulse.append(QUADRANT[j] if j <= W // 2 else -QUADRANT[W - j])
    return tuple(pulse)


def launch(m: int, mode: int, diagonal: int = 1) -> Box:
    w = pattern(m)
    mesh = Mesh(W, W, diagonal)
    pulse = []
    for i in range(len(mesh.near)):
        r = (i % W - i // W) % W
        pulse.append((w[r], -w[r - 1]))
    return Setup(mesh, 44, 3, mode, ((1, 0),) * len(pulse), 1, tuple(pulse)).start()


@cache
def reference(m: int) -> tuple[Samples, Samples]:
    """Both poles plus the static particular solution. Round only after spatial scaling."""
    w = pattern(m)
    c = Fraction(COS_K[m], 1 << 50)
    a = Fraction(355 * 9, 904 * 64) * (1 + c) / 2
    f = [Fraction(1), Fraction(1), 1 - a, 1 - a * (1 + 2 * c)]
    while len(f) <= T:
        f.append(2 * c * (f[-1] + f[-3]) - (2 * c * c + a) * f[-2] - f[-4] + 2 * (1 - c) ** 2)

    def floors(x: Fraction) -> tuple[int, ...]:
        numerator = x.numerator << (BITS - 30)
        return tuple(v * numerator // x.denominator for v in w)

    return tuple(map(floors, f)), tuple(floors(f[t - 1] - f[t]) for t in range(1, T + 1))


def timing(projection: tuple[int, ...]) -> tuple[int, Fraction | None]:
    """Centered differences at t=9..127 after a symmetric 16th-order binomial filter."""
    y = [sum(comb(16, j) * (projection[t + j - 7] - projection[t + j - 9]) for j in range(17)) for t in range(9, T - 8)]
    times = [t + Fraction(a, a - b) for t, (a, b) in enumerate(zip(y, y[1:]), 9) if a > 0 >= b]
    count = len(times)
    return count, (times[-1] - times[0]) / (count - 1) if count >= 2 else None
