"""XB-9f drive construction, spectral measurements and gates."""

from fractions import Fraction as Q
from functools import cache

import numpy as np

from simtheory import far_source as fs
from simtheory.contracts.walk_radiate import cosine
from simtheory.far_field import END
from simtheory.local_radiation import require

LOADS = (1, 3, 4)
V = Q(48028533, 100000000)
ORDER, BITS = 1024, 64


def drives(rows, label):
    """Integer currents and their fixed denominator. Mean matches U on every link."""
    require(len(rows) == fs.N, "source count")
    unit = 512 * fs.PEAK * fs.UNIT
    if label == "mean":
        total = sum(p * row for p, row in zip(fs.P, rows, strict=True))
        require(total.any(), "mean drive")
        return (4 * p * total for p in fs.P), unit * sum(fs.P)
    require(label in LOADS, "load")
    return (label * p * row for p, row in zip(fs.P, rows, strict=True)), unit


def centroid(x):
    power = [s*s for s in x]
    return Q(sum(t * b for t, b in enumerate(power, 1)), sum(power)) if sum(power) else None


@cache
def phases():
    def c(k):
        k %= ORDER
        lo, hi = cosine(min(k, ORDER-k), ORDER, BITS)
        return lo + hi

    return [(c(k), c(ORDER//4 - k)) for k in range(ORDER)]


def spectral(rows, d):
    """Return absolute pooled two-sided band power and fraction. t=1 for first sample."""
    require(len(rows) == END, "trace length")
    x = np.array(rows, dtype=object)
    c = phases()
    amp = 0
    for k in range(36, 69):
        basis = np.array([c[t*k % ORDER] for t in range(1, END+1)], dtype=object)
        projections = basis.T @ x
        amp += 2 * sum(z*z for z in projections.flat)
    num = Q(amp, ORDER * (2 << BITS)**2)
    norm = sum(z*z for z in x.flat)
    return num / (d * 4**END)**2, num / norm if norm else Q(0)


def limits(q, side):
    return min(side) > 0 and sum(side) > q*q / 200


def radial(a, z, delta):
    return abs(a-z) * 100 <= a, abs(delta) * 200 < a


def on_time(ta, tz, distance):
    if ta is None or tz is None:
        return False
    return 25 * abs((tz-ta) * V - distance) <= 2 * distance


def scaled(i, m, ref):
    return 16 * i == m*m * ref


def contrast(signal, mean):
    return signal > 0 and 0 <= 4 * mean <= signal
