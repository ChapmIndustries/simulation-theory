"""Independent XB-7 static transport, from the two December 26 registrations.

Sites use centred (X, Y) keys and E,N,W,S slots. The physical spinor is
the stored polynomial divided by sqrt(den2), without norm rescaling.
In particular no floating sqrt(2) or primitive root is ever constructed.
No production imports, fitted parameters, field evolution or observables.
"""

from fractions import Fraction
from math import lcm
from types import MappingProxyType
from typing import Mapping, NamedTuple

H = 0x52500004
G = 0x52500005
HOPS = ((1, 0), (0, 1), (-1, 0), (0, -1))

Point = tuple[int, int]
Poly = tuple[int, ...]  # increasing powers, z^(q/2) = -1
Spin = tuple[Poly, Poly, Poly, Poly]


class State(NamedTuple):
    q: int
    p: int
    rule: int
    gauge: str
    tick: int
    den2: int
    sites: Mapping[Point, Spin]  # missing sites are identically zero


def wrap(n, q):
    return (n + q // 2) % q - q // 2


def times_z(a, power):
    """Multiply by z**power in the signed cyclic basis, including negative powers."""
    turns, cut = divmod(power, len(a))
    if not cut:
        return tuple(-x for x in a) if turns % 2 else a
    head, tail = a[:-cut], a[-cut:]
    if turns % 2:
        return tail + tuple(-x for x in head)
    return tuple(-x for x in tail) + head


def gaussian(q, re, im=0):
    """An exact Gaussian number as a coefficient vector, i = z^(q/4)."""
    if type(q) is not int or q < 4 or q & (q - 1):
        raise ValueError("q must be a power of two >= 4")
    if type(re) not in (int, Fraction) or type(im) not in (int, Fraction):
        raise TypeError("use int or Fraction")
    a = [0] * (q // 2)
    a[0], a[q // 4] = re, im
    return tuple(a)


def start(q, p, rule, gauge, launch):
    """Prepare a sparse launch specified in gauge A, changing frame for B.

    launch maps centred points to four vectors with q/2 int or Fraction
    coefficients each. Use gaussian() for the usual two-component input.
    p is the uniform external Bz count. Its unreduced value is retained.
    """
    if type(q) is not int or q < 4 or q & (q - 1):
        raise ValueError("q must be a power of two >= 4")
    if type(p) is not int or type(rule) is not int or rule not in (H, G):
        raise ValueError("bad flux count or rule")
    if gauge not in ("A", "B"):
        raise ValueError("unknown gauge")
    d = 1
    raw = {}
    for (x, y), channels in launch.items():
        if any(type(v) is not int or wrap(v, q) != v for v in (x, y)):
            raise ValueError("site outside the centred tile")
        row = tuple(tuple(a) for a in channels)
        if len(row) != 4 or any(len(a) != q // 2 for a in row):
            raise ValueError("expected four polynomials of length q/2")
        for a in row:
            for c in a:
                if type(c) not in (int, Fraction):
                    raise TypeError("inexact coefficient")
                d = lcm(d, c.denominator)
        if any(any(a) for a in row):
            raw[x, y] = row
    if not raw:
        raise ValueError("empty launch")
    data = {}
    for (x, y), row in raw.items():
        phase = -p * x * y if gauge == "B" else 0
        data[x, y] = tuple(times_z(tuple(int(c * d) for c in a), phase) for a in row)
    return State(q, p, rule, gauge, 0, d * d, MappingProxyType(data))


def link(p, gauge, x, y, direction):
    """Oriented phase exponent from the sender. Return it before reduction.

    On either uniform chart the positive-tail component is independent
    of displacement along its own axis, even on the wrapping edge.
    """
    dx, dy = HOPS[direction]
    if gauge == "A":
        return p * x * dy
    return -p * y * dx


def coin(rule, row):
    """Numerators of the four outgoing polynomials at a single site."""
    if rule == H:
        e, n, w, s = row
        return (tuple(a + b for a, b in zip(e, n)),
                tuple(a - b for a, b in zip(e, n)),
                tuple(a + b for a, b in zip(w, s)),
                tuple(a - b for a, b in zip(w, s)))
    total = tuple(map(sum, zip(*row)))
    return tuple(tuple(t - 2 * a for t, a in zip(total, port)) for port in row)


def step(state):
    """Scatter local coin outputs to nearest neighbours in a fresh slice.

    Each destination slot has exactly one sender. Assembly never reads
    another sender's amplitude. A zero sender contributes only zeros.
    """
    q, p, rule, gauge, tick, den2, sites = state
    blank = (0,) * (q // 2)
    inbox = {}
    for (x, y), row in sites.items():
        for d, a in enumerate(coin(rule, row)):
            if not any(a):
                continue
            dx, dy = HOPS[d]
            dest = wrap(x + dx, q), wrap(y + dy, q)
            slot = d if rule == H else (d + 2) % 4
            if dest not in inbox:
                inbox[dest] = [blank] * 4
            inbox[dest][slot] = times_z(a, link(p, gauge, x, y, d))
    scale = 2 if rule == H else 4
    frozen = MappingProxyType({key: tuple(row) for key, row in inbox.items()})
    return State(q, p, rule, gauge, tick + 1, den2 * scale, frozen)
