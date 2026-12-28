"""XB-11. Exact cold pair response on the live XB-9 links.

Trusted prepared states. The sums in the verifier and the extensive
accounts never enter a local proposal. See CONTRACT_WalkerMagnetizedPlasma.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import walk_radiate as xb
from .lattice_em import MASS
from .walk_waves import require

RULE = 0x5250000C


def same(a, b, label):
    require(np.array_equal(a, b), label)


def turn(a):
    return np.stack((-a[1], a[0]))


@dataclass(frozen=True)
class Grid:
    n: int
    density: int  # inverse u
    guide: int  # inverse t or 0 for no guide
    first: int
    length: int
    diagonal: bool = False

    def __post_init__(self):
        require(all(type(x) is int for x in (self.n, self.density, self.guide, self.first, self.length)), "integers")
        require(type(self.diagonal) is bool and self.n > 0 and self.n % 16 == 0, "square")
        require(self.density in (4, 8) and self.guide in (0, 4, 8), "material")
        h = self.n // 2
        require(-h <= self.first < h and 0 <= self.length <= h - self.first, "layers")
        x = np.arange(-h, h)[None, :]
        l = (x + x.T + h) % self.n - h if self.diagonal else x
        ion = (l >= self.first) & (l < self.first + self.length)
        active = np.stack((ion & np.roll(ion, -1, 1), ion & np.roll(ion, -1, 0)))
        bias = np.stack((np.zeros_like(l), (x + np.zeros_like(l)) % 16))
        same(xb.curl(bias) % 16, np.ones_like(l), "flux")
        for name, a in (("bias", bias), ("ion", ion), ("active", active), ("paired", active[0] & active[1])):
            a.flags.writeable = False
            object.__setattr__(self, name, a)

    @property
    def copies(self):
        return 1 if self.diagonal else self.n

    @property
    def factor(self):
        return self.density * (1 + self.guide**2)


@dataclass(frozen=True)
class State:
    t: int
    d: int
    den: int
    psi: np.ndarray
    rho: np.ndarray
    beta: np.ndarray
    j: np.ndarray
    links: np.ndarray
    k: np.ndarray
    e: np.ndarray
    b: np.ndarray
    a: np.ndarray
    p: np.ndarray
    charge: np.ndarray
    support: np.ndarray
    total: np.ndarray

    def __post_init__(self):
        for a in vars(self).values():
            if isinstance(a, np.ndarray):
                a.flags.writeable = False


def start(g, psi):
    shape = (4, *g.ion.shape, 8)
    require(type(psi) is np.ndarray and psi.dtype == object and psi.shape == shape, "launch")
    require(all(type(v) is int for v in psi.flat), "integer spinor")
    require(not psi[..., 1:4].any() and not psi[..., 5:].any(), "Gaussian")
    d = g.copies * sum(v * v for v in psi.flat)
    require(d > 0, "empty")
    rho = 4 * xb.weights(psi).sum(0)
    k = g.copies * xb.parts(xb.correlation(psi, xb.hop(psi, xb.shifts(g.bias))))[1]
    b = np.zeros_like(rho)
    e = np.stack((b, b))
    s = State(0, d, d, psi.copy(), rho, -rho, e, g.bias, k, e, b, e, e, b, np.zeros(4, object), 4 * d * k)
    audit(g, s)
    return s


def kick(g, s):
    """Solve (I-tR)p'=(I+tR)p-E by the adjugate, with D'/D=f."""
    p = np.zeros_like(s.p)
    mask = g.active
    p[mask] = g.factor * (s.p[mask] - s.e[mask])
    if g.guide:
        m, q = g.guide, g.paired
        old, e = s.p[:, q], s.e[:, q]
        p[:, q] = g.density * ((m * m - 1) * old - m * m * e + m * turn(2 * old - e))
    return p


def propose(g, s):
    f = g.factor
    d, den = 4 * s.d, f * s.den
    a = f * s.a - (f // 4) * s.e
    b = f * s.b - (f // 4) * xb.curl(s.e)
    links = (g.bias + xb.quantize(a, den)) % 16
    psi = xb.hop(s.psi, xb.shifts(links))
    w = xb.weights(psi)
    rho, j = 4 * w.sum(0), xb.arrived(w)
    k = 4 * g.copies * xb.parts(xb.correlation(s.psi, psi))[1]
    switch = g.copies * xb.switching(s.psi, s.links, links)
    same(k - 4 * s.k, switch, "switch price")

    p = kick(g, s)
    flow = p // g.density
    charge = f * s.charge + xb.div(flow)
    e = f * s.e + xb.dual(b) - (den // d) * j + flow
    work = 8 * g.copies * (den // d) * xb.dot(j, e + f * s.e)
    support = f * f * s.support + work - 4 * (den**2 // d) * switch
    return State(s.t + 1, d, den, psi, rho, 4 * s.beta, j, links, k, e, b, a, p, charge, support, f * f * s.total)


def balances(g, s):
    """K, S, field, bare kinetic, kinetic stagger, in units of 1/(16 D²)."""
    p = s.p[g.active]
    c = (8 // g.density) * g.copies
    return (
        4 * (s.den**2 // s.d) * s.k,
        s.support,
        8 * g.copies * xb.shadow(s.e, s.b),
        c * xb.dot(p, p),
        -c * xb.dot(p, s.e[g.active]),
    )


def audit(g, s):
    scale = s.den // s.d
    require(scale * s.d == s.den, "scale")
    same(g.copies * s.rho.sum((0, 1)), [4 * s.d, 0, 0, 0], "norm")
    same(xb.div(s.e), scale * (s.rho + s.beta) + s.charge, "Gauss")
    same(xb.curl(s.a), s.b, "curl a")
    require(not s.charge.sum((0, 1)).any() and not s.b.sum((0, 1)).any(), "net charge or flux")
    require(not s.p[~g.active].any() and not s.charge[~g.ion].any(), "outside material")
    for a in (s.p[g.active], s.charge[g.ion]):
        require(all(64 * sum(map(abs, row)) < MASS * s.den for row in a), "stock")
    ac = balances(g, s)
    same(sum(ac), s.total, "energy")
    return ac


def zero_work(impulse, momentum):
    """A separate product at each pair. No reduction across cells.

    Check every coefficient of the ordinary polynomial before reducing
    to the real ring. Antisymmetry gives this stronger zero as well.
    """
    for k in range(7):
        a = slice(max(0, k - 3), min(4, k + 1))
        b = slice(max(0, 3 - k), min(4, 7 - k))
        products = impulse[..., a] * momentum[..., ::-1][..., b]
        require(not products.sum((0, 2)).any(), "magnetic work")


def verify(g, s, t):
    f = g.factor
    require((t.t, t.d, t.den) == (s.t + 1, 4 * s.d, f * s.den), "clock")
    same(t.total, f * f * s.total, "genesis")
    same(t.beta, 4 * s.beta, "neutralizer")
    same(t.rho + xb.div(t.j), 4 * s.rho, "walk continuity")
    same(4 * (t.a - f * s.a), -f * s.e, "potential")
    same(4 * (t.b - f * s.b), -f * xb.curl(s.e), "Faraday")
    same(g.density * (t.e - f * s.e - xb.dual(t.b) + (t.den // t.d) * t.j), t.p, "Ampere")
    same(g.density * (t.charge - f * s.charge), xb.div(t.p), "plasma continuity")
    impulse = t.p - f * s.p
    impulse[g.active] += f * s.e[g.active]
    if g.guide:
        q = g.paired
        v = t.p[:, q] + f * s.p[:, q]
        same(g.guide * impulse[:, q], turn(v), "signed Cayley")
        zero_work(impulse[:, q], v)
        require(not impulse[:, ~q].any(), "unpaired")
    else:
        require(not impulse.any(), "cold")
    ac = audit(g, t)
    # The first two accounts were priced independently of the shadows.
    work = 8 * g.copies * (t.den // t.d) * xb.dot(t.j, t.e + f * s.e)
    old_k = 4 * (s.den**2 // s.d) * s.k
    same(sum(ac[2:]) - f * f * (s.total - old_k - s.support), -work, "field plus plasma")
    same(ac[0] + t.support - f * f * (old_k + s.support), work, "mechanical work")


def step(g, s):
    t = propose(g, s)
    verify(g, s, t)
    return t
