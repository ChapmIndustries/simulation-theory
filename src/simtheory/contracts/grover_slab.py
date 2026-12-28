"""GroverSlab 0.1. Exact y-invariant XB-9 source and local cold links.

The contract operates on trusted prepared states. Global comparisons in
step verify the map and never provide a correction to it. See contract.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import walk_radiate as xb
from .lattice_em import MASS
from .walk_waves import require

RULE = 0x5250000B
Q = 16


@dataclass(frozen=True)
class Grid:
    n: int
    start: int  # signed x
    length: int
    m: int = 0  # 0 for collisionless, otherwise rate 1/m

    def __post_init__(self):
        require(all(type(v) is int for v in vars(self).values()), "integer grid")
        h = self.n // 2
        require(self.n > 0 and self.n % Q == 0, "flux bundle")
        require(0 <= self.length and -h <= self.start < h and self.start + self.length <= h, "slab")
        require(self.m >= 0 and (self.length > 0 or not self.m), "collision rate")

    @property
    def factor(self):
        return 8 * self.m if self.m else 4

    @property
    def active(self):
        x = np.arange(self.n) - self.n // 2
        ion = (x >= self.start) & (x < self.start + self.length)
        return np.stack((ion & np.roll(ion, -1), ion))[:, None, :]

    @property
    def bias(self):
        x = np.arange(self.n) - self.n // 2
        return np.stack((0 * x, x % Q))[:, None, :]


@dataclass(frozen=True)
class State:
    t: int
    d: int  # spinor norm denominator
    den: int  # fields, p and plasma charge denominator
    psi: np.ndarray
    rho: np.ndarray
    beta: np.ndarray
    j: np.ndarray
    links: np.ndarray
    k: np.ndarray  # 4 d times K, entire square
    e: np.ndarray
    b: np.ndarray
    a: np.ndarray
    p: np.ndarray
    charge: np.ndarray  # plasma charge relative to neutrality
    heat: np.ndarray  # local doubled thermal energy times 4 den^2
    support: np.ndarray  # 8 den^2 times S, entire square
    total: np.ndarray  # 8 den^2 times initial K

    def __post_init__(self):
        for x in vars(self).values():
            if isinstance(x, np.ndarray):
                x.flags.writeable = False


def same(a, b, label):
    require(np.array_equal(a, b), label)


def start(g, psi):
    """One Gaussian-integer row replicated on all n rows, gauge zero."""
    require(type(psi) is np.ndarray and psi.shape == (4, 1, g.n, 8) and psi.dtype == object, "launch")
    require(all(type(v) is int for v in psi.flat), "integer launch")
    require(not psi[..., 1:4].any() and not psi[..., 5:].any(), "Gaussian")
    d = g.n * sum(v * v for v in psi.flat)
    require(d > 0, "empty")
    rho = 4 * xb.weights(psi).sum(0)
    links = g.bias
    raw = xb.hop(psi, xb.shifts(links))
    k = g.n * xb.parts(xb.correlation(psi, raw))[1]
    b = np.zeros_like(rho)
    e = np.stack((b, b))
    s = State(0, d, d, psi.copy(), rho, -rho, e, links, k, e, b, e, e, b, e,
              np.zeros(4, object), 2 * d * k)
    audit(g, s)
    return s


def matter(g, s, e, links):
    """The frozen ON walk. e is the new field scale, not an electric value."""
    d = 4 * s.d
    psi = xb.hop(s.psi, xb.shifts(links))
    w = xb.weights(psi)
    rho = 4 * w.sum(0)
    j = xb.arrived(w)
    same(rho + xb.div(j), 4 * s.rho, "continuity")
    k = 4 * g.n * xb.parts(xb.correlation(s.psi, psi))[1]
    switch = g.n * xb.switching(s.psi, s.links, links)
    same(k - 4 * s.k, switch, "switch")
    return psi, rho, j, k, 2 * (e * e // d) * switch


def kick(g, s):
    """Return momentum and the deposited heat in new integer units."""
    mask = g.active
    p = np.zeros_like(s.p)
    heat = g.factor**2 * s.heat
    old, e = s.p[mask], s.e[mask]
    m = g.m
    if m:
        centered = 2 * old - e
        p[mask] = 4 * ((m - 1) * centered - m * e)
        heat[mask] += np.array([16 * (2 * m - 1) * xb.dot(v, v) for v in centered], dtype=object)
    else:
        p[mask] = 4 * (old - e)
    return p, heat


def propose(g, s):
    """Synchronous map on a row. Only verifier and account sums span rows."""
    f = g.factor
    den, d = f * s.den, 4 * s.d
    a = f * s.a - (f // 4) * s.e
    b = f * s.b - (f // 4) * xb.curl(s.e)
    links = (g.bias + xb.quantize(a, den)) % Q
    psi, rho, j, k, switched = matter(g, s, den, links)
    p, heat = kick(g, s)
    flux = p // 4
    charge = f * s.charge + xb.div(flux)
    scale = den // d
    e = f * s.e + xb.dual(b) - scale * j + flux
    work = 4 * g.n * scale * xb.dot(j, e + f * s.e)
    support = f * f * s.support + work - switched
    return State(s.t + 1, d, den, psi, rho, 4 * s.beta, j, links, k, e, b, a,
                 p, charge, heat, support, f * f * s.total)


def balances(g, s):
    """K, support, Yee, bare kinetic, stagger correction, thermal over 8 den²."""
    p = s.p[g.active]
    return (2 * (s.den**2 // s.d) * s.k, s.support,
            4 * g.n * xb.shadow(s.e, s.b), g.n * xb.dot(p, p),
            -g.n * xb.dot(p, s.e[g.active]), g.n * s.heat.sum((0, 1, 2)))


def audit(g, s):
    scale = s.den // s.d
    require(scale * s.d == s.den, "scale")
    same(g.n * s.rho.sum((0, 1)), [4 * s.d, 0, 0, 0], "norm")
    same(xb.div(s.e), scale * (s.rho + s.beta) + s.charge, "Gauss")
    require(not s.charge.sum((0, 1)).any() and not s.b.sum((0, 1)).any(), "net charge or flux")
    same(xb.curl(s.a), s.b, "potential curl")
    active = g.active
    require(not s.p[~active].any() and not s.heat[~active].any(), "inactive")
    require(not s.charge[~active[1]].any(), "charge outside")
    # Triangle bounds in the physical embedding ensure donor headroom.
    for a in (s.p[active], s.charge[active[1]]):
        require(all(16 * sum(map(abs, row)) < MASS * s.den for row in a), "carrier limit")
    same(sum(balances(g, s)), s.total, "energy")


def verify(g, s, t):
    """Check the field law and increments independent of the sealed sum."""
    f = g.factor
    require((t.t, t.d, t.den) == (s.t + 1, 4 * s.d, f * s.den), "clock")
    same(t.total, f**2 * s.total, "initial energy")
    same(t.beta, 4 * s.beta, "fixed charge")
    same(4 * (t.a - f * s.a), -f * s.e, "potential")
    same(4 * (t.b - f * s.b), -f * xb.curl(s.e), "Faraday")
    same(4 * (t.e - f * s.e - xb.dual(t.b) + (t.den // t.d) * t.j), t.p, "Ampere")
    same(4 * (t.charge - f * s.charge), xb.div(t.p), "plasma continuity")
    mask = g.active
    old, e, new = s.p[mask], s.e[mask], t.p[mask]
    m = g.m or 1
    l = m - int(g.m != 0)
    same(2 * m * new, f * (2 * l * old - (m + l) * e), "kick")
    if g.m:
        # Independent before/after squares of the centered momentum.
        for a, b, h in zip(f * (2 * old - e), 2 * new + f * e,
                           t.heat[mask] - f**2 * s.heat[mask], strict=True):
            same(4 * h, xb.dot(a - b, a + b), "heat")
    else:
        same(t.heat, f**2 * s.heat, "cold heat")
    audit(g, t)


def step(g, s):
    t = propose(g, s)
    verify(g, s, t)
    return t
