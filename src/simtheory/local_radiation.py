"""Exact unprojected Yee step and local measurements for JA.

A field is an object array of Python integers. Link axes are x,y, then
row, column. Only update changes a physical field. No reduction feeds back.
"""

from __future__ import annotations

from fractions import Fraction as Q
from typing import Any

import numpy as np

from simtheory.contracts.walk_radiate import curl, div, dual

UNIT = 20000
HALF = (1000, 951, 809, 588, 309, 0, -309, -588, -809, -951)
CLOCK = HALF + tuple(-x for x in HALF)
NAMES = ("E", "N", "W", "S")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ring():
    quarter = [(3, 0), (3, 1), (3, 2), (2, 2), (2, 3)]
    sites = []
    for _ in range(4):
        sites.extend(quarter)
        quarter = [(1 - y, x) for x, y in quarter]
    return tuple(sites)


SITES = ring()


def source(n, q, t, fixed=False):
    """Return mobile density at t and signed current arriving at t, divisor UNIT."""
    require(type(q) is int and q > 0 and type(t) is int and t >= 0 and n >= 10 and n % 2 == 0, "source")
    rho = np.zeros((n, n), dtype=object)
    j = np.zeros((2, n, n), dtype=object)
    k = n // 2
    for i, (x, y) in enumerate(SITES):
        rho[k + y, k + x] = q * (1000 + CLOCK[(i - (0 if fixed else t)) % 20])
        if t and not fixed:
            u, v = SITES[i - 1]
            direction = int(x == u)
            sign = x - u + y - v
            j[direction, k + min(y, v), k + min(x, u)] = sign * rho[k + y, k + x]
    require(rho.sum() == q * UNIT and rho.min() >= 0, "mobile charge")
    return rho, j


def pinned(n, q, extent=41):
    """Construct P and fixed beta from the specified local initial potential."""
    k = n // 2
    require(n % 2 == 0 and 4 <= extent <= k - 4, "electrodes")
    u = np.arange(-k, k, dtype=object)
    phi = 20 * q * (u + 2 * u[:, None])
    phi[(abs(u) > extent) | (abs(u[:, None]) > extent)] = 0
    phi[k, k] += 1000 * q
    p = np.stack([phi - np.roll(phi, -1, a) for a in (1, 0)])
    rho0, _ = source(n, q, 0)
    return p, div(p) - rho0


def grow(a):
    """Add an exact zero layer on all four sides, preserving Python ints."""
    n = a.shape[-1] + 2
    z = np.zeros((*a.shape[:-2], n, n), dtype=object)
    z[..., 1:-1, 1:-1] = a
    return z


def core(a, r):
    k = a.shape[-1] // 2
    return a[..., k - r : k + r, k - r : k + r]


def collar(*fields):
    for a in fields:
        require(a.dtype == object, "integer storage")
        for edge in (a[..., :2, :], a[..., -2:, :], a[..., :, :2], a[..., :, -2:]):
            require(not edge.any(), "guard")


def empty_shell(rho, net, j, inner, outer):
    """Include all vertices and all incident square edges, even at corners."""
    for a in (rho, net, j):
        k = a.shape[-1] // 2
        box = a[..., k - outer : k + outer + 1, k - outer : k + outer + 1]
        interior = a[..., k - inner + 1 : k + inner, k - inner + 1 : k + inner]
        require(np.count_nonzero(box) == np.count_nonzero(interior), "source in annulus")


def update(e, b, j):
    """Old numerators over D, prescribed crossing and new numerators over 4D."""
    new_b = 4 * b - curl(e)
    new_e = 4 * e + dual(new_b) - j
    return new_e, new_b


def four_edges(a):
    x, y = a
    return x + np.roll(x, -1, 0) + y + np.roll(y, -1, 1)


def density(e, b):
    """Four times the staggered face energy, divisor D²."""
    return four_edges(e * e) + 8 * b * b - 2 * b * curl(e)


def total(e, b):
    """Independent full-grid 4H, without constructing face densities."""
    flat = e.ravel()
    return 2 * (flat @ flat + b.ravel() @ (4 * b - curl(e)).ravel())


def sides(m, b, r):
    """4 times signed side flux. m is the SUM of endpoints, b the new slice."""
    k = len(b) // 2
    require(0 < r < k, "radius")
    lo, hi = k - r, k + r
    s = slice(lo, hi)
    x, y = m
    return (
        y[s, hi] @ (b[s, hi - 1] + b[s, hi]),
        -(x[hi, s] @ (b[hi - 1, s] + b[hi, s])),
        -(y[s, lo] @ (b[s, lo - 1] + b[s, lo])),
        x[lo, s] @ (b[lo - 1, s] + b[lo, s]),
    )


def probes(b, r):
    """Twice the shared magnetic field on the four cardinal crossings."""
    k = len(b) // 2
    a, z = k - r, k + r
    return (b[k, z - 1] + b[k, z], b[z - 1, k] + b[z, k], b[k, a - 1] + b[k, a], b[a - 1, k] + b[a, k])


def audit_faces(old4, new4, m, b, j, r):
    """Check every face of the outer square, including the source and both shells."""
    fx = m[1] * (b + np.roll(b, 1, 1))
    fy = -m[0] * (b + np.roll(b, 1, 0))
    outward = np.roll(fx, -1, 1) - fx + np.roll(fy, -1, 0) - fy
    defect = new4 - old4 + outward + four_edges(m * j)
    require(not core(defect, r).any(), "face balance")


def center(a):
    """Integer centring, with a common multiplicative factor len(a)."""
    s = sum(a)
    return [len(a) * x - s for x in a]


def inner(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def purity(a):
    require(len(a) == 80, "template window")
    x = center(a)
    c = CLOCK * 4
    s = c[-5:] + c[:-5]
    norm = inner(x, x)
    require(norm > 0, "flat probe")
    return Q(inner(x, c) ** 2 + inner(x, s) ** 2, norm * inner(c, c))


def agreement(a, b):
    x, y = center(a), center(b)
    xx, yy = inner(x, x), inner(y, y)
    require(xx > 0 and yy > 0, "flat probe")
    return Q(2 * inner(x, y), xx + yy)


def close(a, b, relative):
    """Both the absolute and the fractional ceilings must hold."""
    gap = abs(b - a)
    return gap <= Q(1, 40) and gap <= relative * a


def remove(e, p, factor):
    return e - factor * p


def validate(e, b, rho, j, p, beta, factor, inner_r, outer_r, fixed):
    collar(e, b, rho, j, p, beta)
    require(all(type(x) is int for a in (e, b, rho, j, p, beta) for x in a.flat), "non-integer state")
    net = rho + beta
    require(net.sum() == 0 and b.sum() == 0, "net charge or magnetic flux")
    require(not curl(p).any(), "electrostatic curl")
    require(np.array_equal(div(e), factor * net), "Gauss")
    empty_shell(rho, net, j, inner_r, outer_r)
    if fixed:
        require(not j.any() and not b.any() and np.array_equal(e, factor * p), "stationarity")


def check_step(e, b, new_e, new_b, j, before, after, factor):
    require(not (after - before + div(j)).any(), "continuity")
    require(np.array_equal(4 * b - new_b, curl(e)), "Faraday")
    require(np.array_equal(new_e - 4 * e + factor * j, dual(new_b)), "Ampere")


class Account:
    """Read-only energy and flux ledger, once for physical and once for E-P."""

    def __init__(self, e, b, cuts, start):
        self.cuts = cuts
        self.start = start
        self.halo = max(cuts) + 2
        self.prev = core(e, self.halo).copy()
        self.h = density(self.prev, core(b, self.halo))
        self.initial = self.energy = total(e, b)
        self.support = 0
        self.rows: dict[int, list[Any]] = {r: [] for r in cuts}
        self.work = {r: 0 for r in cuts}
        self.start_h = {}

    def push(self, t, e, b, j, fixed):
        # h, energy and support are four times energies in current numerator units.
        u, v, g = (core(a, self.halo) for a in (e, b, j))
        require(np.count_nonzero(g) == np.count_nonzero(j), "external drive")
        m = 4 * self.prev + u
        h = density(u, v)
        audit_faces(16 * self.h, h, m, v, g, max(self.cuts))
        self.energy = total(e, b)
        self.support = 16 * self.support + 2 * (m.ravel() @ g.ravel())
        require(self.energy + self.support == self.initial * 16**t, "global energy")
        w = four_edges(m * g)
        for r in self.cuts:
            side = sides(m, v, r)
            if fixed:
                require(not any(side), "null flux")
            if t == self.start:
                self.start_h[r] = 16 * core(self.h, r).sum()
            if t >= self.start:
                self.rows[r].append(side)
                self.work[r] = self.work[r] * 16 + core(w, r).sum()
        self.prev, self.h = u.copy(), h

    def finish(self, end):
        scale = 4 * (UNIT * 4**end) ** 2
        out = {}
        for r in self.cuts:
            rows = self.rows[r]
            require(len(rows) == end - self.start + 1, "window length")
            out[r] = tuple(tuple(Q(x * 16 ** (len(rows) - 1 - i), scale) for x in row) for i, row in enumerate(rows))
        changes = {}
        for a in self.cuts:
            for z in self.cuts:
                if a >= z:
                    continue
                start_h = (self.start_h[z] - self.start_h[a]) * 16 ** (end - self.start)
                delta = Q(core(self.h, z).sum() - core(self.h, a).sum() - start_h, scale)
                work = Q(self.work[z] - self.work[a], scale)
                gap = sum(map(sum, out[a])) - sum(map(sum, out[z]))
                require(work == 0 and gap == delta + work, "integrated annulus")
                changes[a, z] = delta
        return out, changes


class Receiver:
    """A single load with an independent field. Miniatures use the same audits."""

    def __init__(self, q, fixed=False, *, cuts=(22, 30, 38), extent=41, end=240, start=161, half=288):
        require(1 <= start <= end and extent + 1 + end + 2 < half, "cone guard")
        require(4 <= min(cuts) < max(cuts) <= extent - 2 and tuple(sorted(set(cuts))) == cuts, "cuts")
        self.q, self.fixed, self.cuts = q, fixed, cuts
        self.end, self.start = end, start
        n = 2 * (extent + 4)
        self.p, self.beta = pinned(n, q, extent)
        self.rho, self.j = source(n, q, 0, fixed)
        self.e, self.b = self.p.copy(), np.zeros_like(self.rho)
        self.t = 0
        validate(self.e, self.b, self.rho, self.j, self.p, self.beta, 1, min(cuts), max(cuts), fixed)
        for r in cuts:
            box = core(self.p, r + 1)
            for axis, value in enumerate((-20 * q, -40 * q)):
                for at in (1, -1):
                    edge = box[axis, at, 1:-1] if axis == 0 else box[axis, 1:-1, at]
                    require(len(edge) == 2 * r and (edge == value).all(), "static edge")
        self.raw = Account(self.e, self.b, cuts, start)
        self.ac = Account(remove(self.e, self.p, 1), self.b, cuts, start)
        require(self.raw.initial > 0 and self.ac.initial == 0, "initial energy")
        self.history: dict[tuple[int, str], list[Any]] = {
            (r, side): [] for r in cuts for side in NAMES
        }

    def step(self):
        t = self.t + 1
        require(t <= self.end, "tick")
        factor = 4**t
        self.p, self.beta = grow(self.p), grow(self.beta)
        e, b = grow(self.e), grow(self.b)
        rho, j = source(len(b), self.q, t, self.fixed)
        current = j * factor
        new_e, new_b = update(e, b, current)
        check_step(e, b, new_e, new_b, j, grow(self.rho), rho, factor)
        validate(new_e, new_b, rho, j, self.p, self.beta, factor, min(self.cuts), max(self.cuts), self.fixed)
        self.raw.push(t, new_e, new_b, current, self.fixed)
        self.ac.push(t, remove(new_e, self.p, factor), new_b, current, self.fixed)
        if t >= self.start - 16:
            for r in self.cuts:
                for name, value in zip(NAMES, probes(new_b, r), strict=True):
                    self.history[r, name].append(value * 4 ** (self.end - t))
        self.e, self.b, self.rho, self.j, self.t = new_e, new_b, rho, j, t

    def finish(self):
        require(self.t == self.end, "partial history")
        return self.raw.finish(self.end), self.ac.finish(self.end)


def shape_scores(history, cuts):
    """Return every fixed-template and delay comparison, with locations."""
    shapes, delays = {}, {}
    for r in cuts:
        for name in NAMES:
            x = history[r, name]
            require(len(x) == 96, "probe window")
            shapes[r, name] = purity(x[16:])
    for a, z in zip(cuts, cuts[1:], strict=False):
        for name in NAMES:
            x, y = history[a, name], history[z, name][16:]
            delays[a, z, name] = agreement(x[:80], y), agreement(x[16:], y)
    return shapes, delays
