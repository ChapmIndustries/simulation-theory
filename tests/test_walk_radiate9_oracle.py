"""XB-9 scalar oracle. Scatter sends and plaquette boundaries on a 16-torus."""

from fractions import Fraction
from functools import lru_cache
from math import isqrt

import pytest

np = pytest.importorskip("numpy")

from simtheory.contracts.walk_radiate import Radiator

SITES = [(y, x) for y in range(16) for x in range(16)]
MOVES = ((0, 1), (1, 0), (0, -1), (-1, 0))
ZERO = (0,) * 4


def combine(*terms):
    return tuple(sum(k * v[i] for k, v in terms) for i in range(len(terms[0][1])))


def phase(v, power):
    return tuple(v[(i - power) % 8] * (-1 if (i - power) % 16 >= 8 else 1) for i in range(8))


@lru_cache(maxsize=4096)
def charge(v):
    # Coefficient k of 4 v(z) v(1/z) is a signed cyclic autocorrelation.
    return tuple(4 * sum(a * b for a, b in zip(v, phase(v, k))) for k in range(4))


def count(v, d):
    # Independent q=16 real basis: 1, sqrt(2+sqrt(2)), sqrt(2), sqrt(2-sqrt(2)).
    if v == ZERO:
        return 0
    unit = 1 << 96
    r = isqrt(2 * unit**2)
    roots = (unit, isqrt(unit * (2 * unit + r)), r, isqrt(unit * (2 * unit - r)))
    num = sum(a * b for a, b in zip(v, roots))
    den = unit * d
    k = round(Fraction(num, den))
    # Each scaled nested root errs by <2 units. Certify every nonrational call.
    if any(v[1:]):
        assert 2 * (abs(num - k * den) + 2 * sum(map(abs, v[1:]))) < den
    return k


def boundary(y, x):
    return ((1, (0, y, x)), (1, (1, y, (x + 1) % 16)), (-1, (0, (y + 1) % 16, x)), (-1, (1, y, x)))


def scatter(p, links):
    out = dict.fromkeys(p, (0,) * 8)
    current = dict.fromkeys(links, ZERO)
    for y, x in SITES:
        slots = [p[i, y, x] for i in range(4)]
        if not any(map(any, slots)):
            continue
        for i, (dy, dx) in enumerate(MOVES):
            u, v = (y + dy) % 16, (x + dx) % 16
            edge = (i, y, x) if i < 2 else (i - 2, u, v)
            sign = dx + dy
            sent = combine(*[(-1 if i == j else 1, a) for j, a in enumerate(slots)])
            out[i ^ 2, u, v] = phase(sent, sign * links[edge])
            # Count departures, independently of the arrived-slot convention.
            current[edge] = combine((1, current[edge]), (sign, charge(sent)))
    return out, current


@pytest.mark.parametrize(("gauge", "on"), [(0, False), (1, True)])
def test_face_and_send_oracle(gauge, on):
    launch = np.zeros((4, 16, 16, 8), dtype=object)
    launch[:, 15, 15, 0] = (-5, 5, 5, 5)  # dominant +x send across seam
    launch[2, 15, 1, 4] = 2
    launch[0, 0, 14, 0] = -1
    law = Radiator(16, 16, gauge, on)
    s = law.start(launch.copy())
    d = 105
    p = {(i, y, x): phase(tuple(launch[i, y, x]), -gauge * (x - 8) * (y - 8)) for i in range(4) for y, x in SITES}
    bias = {(i, y, x): (-gauge * (y - 8) if not i else (1 - gauge) * (x - 8)) for i in range(2) for y, x in SITES}
    e = a = j = dict.fromkeys(bias, ZERO)
    b = dict.fromkeys(SITES, ZERO)
    switched = False
    for t in range(8):
        if t:
            d *= 4
            a = {h: combine((4, a[h]), (-1, e[h])) for h in bias}
            links = {h: bias[h] + (count(a[h], d) if on else 0) for h in bias}
            switched |= links != bias
            p, j = scatter(p, links)
            ep = {h: combine((4, e[h]), (-1, j[h])) for h in bias}
            for site in SITES:
                rim = boundary(*site)
                b[site] = combine((4, b[site]), *((-sign, e[h]) for sign, h in rim))
                for sign, h in rim:
                    ep[h] = combine((1, ep[h]), (sign, b[site]))
            e = ep
            s = law.step(s)
            assert all(s.links[h] == value % 16 for h, value in links.items())
        assert (s.t, s.d) == (t, d)
        for y, x in SITES:
            rho = combine(*[(1, charge(p[i, y, x])) for i in range(4)])
            assert tuple(s.rho[y, x]) == rho
        for actual, expected in ((s.psi, p), (s.a, a), (s.e, e), (s.j, j), (s.b, b)):
            for idx, value in expected.items():
                assert tuple(actual[idx]) == value, (t, idx)
    assert switched == on
    assert any(any(v[1:]) for v in j.values())  # interference reached the field
