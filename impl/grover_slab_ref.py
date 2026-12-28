"""Independent row formulation of GroverSlab v0.1, fixed q=16.

Axis order is port or direction, then x, then power. Only the real
subring drops powers 4..7. All contractions are over integers. No
production import. Observation never feeds back into the stencil.
"""

from dataclasses import dataclass
from functools import cache
from math import isqrt

import numpy as np


def check(ok, what):
    if not ok:
        raise ValueError(what)


def same(x, y, what):
    check(np.array_equal(x, y), what)


def product(x, y):
    """Pointwise real-ring multiplication, e1 e3=e2 and e3²=2-e2."""
    a, b, c, d = np.moveaxis(x, -1, 0)
    w, u, v, z = np.moveaxis(y, -1, 0)
    bu, dz = b * u, d * z
    bc, cd = b * v + c * u, c * z + d * v
    return np.stack(
        (
            a * w + 2 * (bu + c * v + dz),
            a * u + b * w + bc + cd,
            a * v + c * w + bu - dz + b * z + d * u,
            a * z + d * w + bc - cd,
        ),
        axis=-1,
    ).astype(object, copy=False)


def inner(x, y):
    return product(x.reshape(-1, 4), y.reshape(-1, 4)).sum(axis=0)


@cache
def enclosure(bits):
    # Dyadic lower and upper bounds on sqrt(2+sqrt(2)), sqrt(2),
    # sqrt(2-sqrt(2)), all multiplied by 2**bits.
    u = 1 << bits
    b = isqrt(2 * u * u)
    return (
        (isqrt(u * (2 * u + b)), isqrt(u * (2 * u + b + 1)) + 1),
        (b, b + 1),
        (isqrt(u * (2 * u - b - 1)), isqrt(u * (2 * u - b)) + 1),
    )


def nearest(row, den):
    if not any(row[1:]):
        q, r = divmod(row[0], den)
        return q + int(2 * r > den or (2 * r == den and q % 2))
    bits = 32
    while True:
        lo = hi = row[0] << bits
        for value, (left, right) in zip(row[1:], enclosure(bits), strict=True):
            l, h = value * left, value * right
            lo += min(l, h)
            hi += max(l, h)
        unit = den << bits
        low = (2 * lo + unit) // (2 * unit)
        if low == (2 * hi + unit) // (2 * unit):
            return low
        bits *= 2  # A non-rational basis expansion cannot equal a half-integer.


def phase(a, den):
    rows = a.reshape(-1, 4)
    result = np.zeros(len(rows), dtype=np.int64)
    # Each nonconstant basis element has absolute value below two.
    for i in np.flatnonzero(4 * abs(rows).sum(axis=1) >= den):
        result[i] = nearest(rows[i], den) % 16
    return result.reshape(a.shape[:-1])


def turn(vectors, exponents):
    """Scatter each old power k to k+exponent, changing sign at 8."""
    out = np.empty_like(vectors)
    i = np.arange(len(vectors))
    for k in range(8):
        target = (exponents + k) % 16
        out[i, target % 8] = np.where(target < 8, vectors[:, k], -vectors[:, k])
    return out


def move(psi, links):
    # Rotate departing amplitudes at the link tail, then transport.
    departing = psi.sum(axis=0) - 2 * psi
    x, y = links
    return np.stack(
        (
            turn(np.roll(departing[2], -1, axis=0), -x),
            turn(departing[3], -y),
            np.roll(turn(departing[0], x), 1, axis=0),
            turn(departing[1], y),
        )
    )


def weights(psi):
    """Lag coefficients of |psi|², with a negative wrap."""
    cols = np.moveaxis(psi, -1, 0)
    return np.stack(
        [
            sum(cols[i] * cols[i + k] for i in range(8 - k)) - sum(cols[i] * cols[i + k - 8] for i in range(8 - k, 8))
            for k in range(4)
        ],
        axis=-1,
    )


def overlap(old, moved):
    """2 Re and -2 Im of the unnormalised row overlap."""
    # Every pair of powers contributes to exactly one signed difference.
    matrix = old.reshape(-1, 8).T @ moved.reshape(-1, 8)
    c = [0] * 8
    for i in range(8):
        for j in range(8):
            c[j - i] += matrix[i, j] if j >= i else -matrix[i, j]
    return (
        np.array([2 * c[0], c[1] - c[7], c[2] - c[6], c[3] - c[5]], object),
        np.array([-2 * c[4], -c[3] - c[5], -c[2] - c[6], -c[1] - c[7]], object),
    )


def switch_price(psi, before, after):
    """Changed links alone, both directions, using old spinors. Units 4d'."""
    n = psi.shape[1]
    cost = np.zeros(4, object)
    for axis, i in zip(*np.nonzero(before != after), strict=True):
        head = (i + (axis == 0)) % n
        for port, src, dst, sign in ((axis, i, head, 1), (axis + 2, head, i, -1)):
            departure = sum(psi[:, src]) - 2 * psi[port, src]
            change = np.zeros(8, object)
            for links, factor in ((after, 1), (before, -1)):
                power = sign * int(links[axis, i])
                for k, v in enumerate(departure):
                    j = (k + power) % 16
                    change[j % 8] += (factor if j < 8 else -factor) * v
            cost += overlap(psi[port ^ 2, dst], change)[1]
    return (4 * n) * cost


def curl(e):
    return np.roll(e[1], -1, axis=0) - e[1]


def divergence(v):
    return v[0] - np.roll(v[0], 1, axis=0)


@dataclass(frozen=True)
class Row:
    t: int
    d: int
    D: int
    psi: np.ndarray
    rho: np.ndarray
    beta: np.ndarray
    j: np.ndarray
    links: np.ndarray
    k: np.ndarray
    re: np.ndarray
    e: np.ndarray
    b: np.ndarray
    a: np.ndarray
    p: np.ndarray
    charge: np.ndarray
    heat: np.ndarray
    support: np.ndarray
    total: np.ndarray
    field: np.ndarray
    bare: np.ndarray
    stagger: np.ndarray
    thermal: np.ndarray
    work: np.ndarray
    switch: np.ndarray

    def __post_init__(self):
        for v in vars(self).values():
            if isinstance(v, np.ndarray):
                v.flags.writeable = False


class Model:
    """start uses signed x. Width zero means vacuum."""

    def __init__(self, n, start, width, m):
        if any(type(v) is not int for v in (n, start, width, m)):
            raise TypeError("integer parameters")
        check(n > 0 and n % 16 == 0, "torus")
        check(0 <= width <= n and -n // 2 <= start <= n // 2 - width, "interval")
        check(m >= 0, "rate")
        self.n, self.start, self.width, self.m = n, start, width, m
        self.f = 8 * m if m else 4
        x = np.arange(n) - n // 2
        self.bias = np.stack((0 * x, x % 16))
        inside = (x >= start) & (x < start + width)
        self.active = np.stack((inside & np.roll(inside, -1), inside))
        self.bias.flags.writeable = self.active.flags.writeable = False

    def prepare(self, psi):
        n = self.n
        check(type(psi) is np.ndarray and psi.dtype == object and psi.shape == (4, n, 8), "row")
        if any(type(k) is not int for k in psi.flat):
            raise TypeError("Gaussian integer coefficients")
        check(not psi[..., [1, 2, 3, 5, 6, 7]].any(), "Gaussian powers")
        check(not psi[:, [0, 1, -2, -1]].any(), "launch guard")
        d = n * sum(v * v for v in psi.flat)
        check(d > 0, "zero launch")
        rho = 4 * weights(psi).sum(axis=0)
        re, k = overlap(psi, move(psi, self.bias))
        scalar = np.zeros((n, 4), object)
        link = np.zeros((2, n, 4), object)
        zero = np.zeros(4, object)
        s = Row(
            0,
            d,
            d,
            psi.copy(),
            rho,
            -rho,
            link,
            self.bias,
            n * k,
            n * re,
            link,
            scalar,
            link,
            link,
            scalar,
            link,
            zero,
            (2 * n * d) * k,
            zero,
            zero,
            zero,
            zero,
            zero,
            zero,
        )
        self.audit(s)
        return s

    def plasma(self, s):
        """The active mask indexes independent links, never another link's heat."""
        mask, f, m = self.active, self.f, self.m
        p = np.zeros_like(s.p)
        heat = (f * f) * s.heat
        old, u = s.p[mask], s.e[mask]
        twice = 2 * old - u
        if m:
            p[mask] = 4 * ((m - 1) * twice - m * u)
            heat[mask] += (16 * (2 * m - 1)) * product(twice, twice)
        else:
            p[mask] = 4 * (old - u)
        before, after = f * twice, 2 * p[mask] + f * u
        same(
            4 * (heat[mask] - (f * f) * s.heat[mask]), product(before, before) - product(after, after), "heat identity"
        )
        check(not (p[mask] % 4).any(), "plasma current unit")
        return p, heat

    def step(self, s):
        n, f = self.n, self.f
        d, D = 4 * s.d, f * s.D
        scale, rem = divmod(D, d)
        check(rem == 0, "incommensurate units")
        a = f * s.a - (f // 4) * s.e
        b = f * s.b - (f // 4) * curl(s.e)
        links = (self.bias + phase(a, D)) % 16
        psi = move(s.psi, links)
        w = weights(psi)
        rho = 4 * w.sum(axis=0)
        j = 4 * np.stack((np.roll(w[2], -1, axis=0) - w[0], w[3] - w[1]))
        same(rho - 4 * s.rho, -divergence(j), "continuity")

        p, heat = self.plasma(s)
        current = p // 4
        charge = f * s.charge + divergence(current)
        e = f * s.e - scale * j + current
        e[1] += np.roll(b, 1, axis=0) - b

        # No account is used to generate a field, current or phase.
        re, k = overlap(s.psi, psi)
        k = (4 * n) * k
        switch = switch_price(s.psi, s.links, links)
        same(k - 4 * s.k, switch, "switch price")
        work = (4 * n * scale) * inner(j, f * s.e + e)
        support = (f * f) * s.support + work - (2 * D * scale) * switch
        field = (4 * n) * (inner(e, e) + inner(b, 4 * b - curl(e)))
        active_p = p[self.active]
        bare = n * inner(active_p, active_p)
        stagger = -n * inner(active_p, e[self.active])
        thermal = n * heat.sum(axis=(0, 1))
        out = Row(
            s.t + 1,
            d,
            D,
            psi,
            rho,
            4 * s.beta,
            j,
            links,
            k,
            (4 * n) * re,
            e,
            b,
            a,
            p,
            charge,
            heat,
            support,
            (f * f) * s.total,
            field,
            bare,
            stagger,
            thermal,
            work,
            switch,
        )
        self.audit(out)
        return out

    def audit(self, s):
        """Global postconditions on a prepared row. No global update stencil."""
        same(self.n * s.rho.sum(axis=0), [4 * s.d, 0, 0, 0], "norm")
        same(divergence(s.e), (s.D // s.d) * (s.rho + s.beta) + s.charge, "Gauss")
        same(curl(s.a), s.b, "potential curl")
        check(not s.b.sum(axis=0).any(), "flux")
        check(not s.p[~self.active].any() and not s.heat[~self.active].any(), "inactive response")
        for v in (s.charge, s.p):
            check((abs(v).sum(axis=-1) < (s.D << 28)).all(), "material bound")
        energy = (2 * s.D * (s.D // s.d)) * s.k
        same(energy + s.support + s.field + s.bare + s.stagger + s.thermal, s.total, "energy")
