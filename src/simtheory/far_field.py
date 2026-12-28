"""Finite-pulse calorimetry. All physical arrays are unbounded integers.

D_t = D 4**t. Field entries are in units 1/D_t, energy and integrated
side entries 1/(4 D_t**2). U = sum J uses fixed units 1/D. Only
nearest-neighbour substeps advance a state. Crops denote centred views.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations

import numpy as np

from simtheory import local_radiation as lr
from simtheory.contracts.walk_radiate import curl, div, dual
from simtheory.far_source import P, inside
from simtheory.local_radiation import core, require

CUTS = (144, 176, 208)
END, HALF = 768, 1024


def domain(half, end, extent, cuts):
    require(extent + end + 4 < half, "causal margin")
    require(tuple(sorted(set(cuts))) == cuts and 0 < cuts[0] and cuts[-1] + 3 < half, "geometry")


def place(x, half):
    y = np.zeros((*x.shape[:-2], 2 * half, 2 * half), dtype=object)
    core(y, x.shape[-1] // 2)[...] = x
    return y


def volt(a):
    return np.stack([a - np.roll(a, -1, axis) for axis in (1, 0)])


def local_current(j, half, inner):
    require(j.dtype == object and all(type(v) is int for v in j.flat), "plain integer J")
    require(inside(j, half - 3) and half + 1 < inner, "current support")


def fixed_step(e, b):
    z = np.zeros_like(e)
    ne, nb = lr.update(e, b, z)
    require(np.array_equal(ne, 4 * e) and np.array_equal(nb, 4 * b), "fixed point")
    return ne, nb


def controls(cuts=CUTS):
    """The control fields are compact. All omitted sites are identically zero."""
    h, q = 218, Q(4, 512)
    u = np.arange(-h, h, dtype=object)
    phi = u + 2 * u[:, None]
    phi[(abs(u) > 212) | (abs(u[:, None]) > 212)] = 0
    e = volt(phi)
    b = np.zeros_like(phi)
    rho = div(e)
    lr.collar(e, b, rho)
    require(inside(e, 213) and inside(rho, 213) and rho.any() and not curl(e).any(), "static support")
    ne, nb = fixed_step(e, b)
    energy = lr.total(e, b) * (q / 2048) ** 2 / 4
    peak = max(abs(e).flat) * q / 4096
    require(energy > 0 and peak <= Q(1, 100), "static field")
    for r in cuts:
        require(all(lr.sides(e, np.ones_like(b), r)), "empty detector field")
        require(not any(lr.sides(4 * e + ne, nb, r)), "static flux")

    # Every tick has the same compact gradient pattern. E never leaves
    # the central box. The actual exterior edge values are thus all zero.
    point = np.zeros((16, 16), dtype=object)
    point[8, 8] = 1
    gradient = -volt(point)
    d = 512 * 4 * sum(P)
    e, b = np.zeros_like(gradient), np.zeros_like(point)
    u = np.zeros_like(e)
    before = 0
    charge = b.copy()
    for t, p in enumerate(P, 1):
        j = 4 * p * gradient
        require(j.any() and inside(j, 1), "null drive")
        u += j
        next_charge = -div(u)
        require(not (next_charge - charge + div(j)).any(), "null continuity")
        charge = next_charge
        current = 4**t * j
        ne, nb = lr.update(e, b, current)
        require(not nb.any() and np.array_equal(ne, -4**t * u), "longitudinal")
        require(np.array_equal(div(ne), 4**t * charge), "null Gauss")
        lr.collar(ne, nb, j, charge)
        require(inside(ne, 1) and min(cuts) > 3, "null exterior")
        after = lr.total(ne, nb)
        require(after - 16 * before == -2 * ((4 * e + ne).ravel() @ current.ravel()), "null work")
        require(2 * after * 10000 <= 4 * (d * 4**t)**2, "null amplitude")
        e, b, before = ne, nb, after
    fixed_step(e, b)
    final = Q(before, 4 * (d * 4**len(P))**2)
    require(Q(charge[8, 8], d) == q and final == q**2 / 8, "null end")
    return energy, peak, final


def next_a(older, a, forcing, scale, h):
    """Use the full one-cell halo. Inputs represent A_(t-1), A_t.

    The result in units 1/D_(t+1) uses the four neighbour sum at scale
    D_t. forcing stores C U_t in fixed units, scale=4**t.
    """
    require(min(older.shape[0], a.shape[0]) >= 2*h + 2 and len(forcing) <= 2*h, "read halo")
    v = core(a, h + 1)
    new = v[:-2, 1:-1] + v[2:, 1:-1]
    new += v[1:-1, :-2]
    new += v[1:-1, 2:]
    new += 4 * v[1:-1, 1:-1]
    new -= 16 * core(older, h)
    core(new, len(forcing) // 2)[:] += scale * forcing
    return new


def boundary(prev, now, r):
    """Four outward sums and cardinal shared b, avoiding a full field rebuild.

    U is zero on these edges. After orienting each edge outward, the
    signed tangential electric component equals A_inside - A_outside.
    """
    def lines(a):
        k = len(a) // 2
        lo, hi = k - r, k + r
        require(0 < lo < hi < len(a), "detector halo")
        s = slice(lo, hi)
        return (
            (a[s, hi-1], a[s, hi]), (a[hi-1, s], a[hi, s]),
            (a[s, lo], a[s, lo-1]), (a[lo, s], a[lo-1, s]),
        )

    side, probe = [], []
    for (i, o), (x, y) in zip(lines(prev), lines(now), strict=True):
        bsum = x + y - 4 * (i + o)
        m = x - y + 4 * (i - o)
        side.append(m @ bsum)
        probe.append(bsum[r])
    return tuple(side), tuple(probe)


@dataclass
class Result:
    sides: dict
    traces: dict
    stored: dict
    release: Q
    peak_h: Q
    u: np.ndarray
    d: int

    def total(self, r):
        return sum(self.sides[r])

    def verify(self):
        for r, h in self.stored.items():
            require(h >= 0 and h + self.total(r) == self.release, "square balance")
        for a, z in combinations(self.stored, 2):
            delta = self.stored[z] - self.stored[a]
            require(delta == self.total(a) - self.total(z), "annulus balance")


def coast(a, prev, u, n, end, cuts, record):
    """Compute the intersection of forward support and backward dependence.

    Until the backward cone is limiting we keep exact exterior zeros.
    Thereafter the active half-width falls by one per transition. No
    retained update reads outside the preceding active set.
    """
    src = len(u[0]) // 2
    final = max(cuts) + 3
    forcing = curl(u)
    ceiling = max(min(src + t + 3, final + end - t) for t in range(n, end+1))
    half = max(final, ceiling) + 2
    p, x = (place(core(v, min(len(v)//2, half)), half) for v in (prev, a))
    active = half
    for t in range(n+1, end+1):
        forward = max(src + t + 3, final)
        h = min(forward, final + end - t)
        require(h + 1 <= active and h >= final, "cone")
        z = next_a(p, x, forcing, 4**(t-1), h)
        core(p, h)[:] = z
        del z
        if h == forward:
            lr.collar(core(p, h))
            active = half
        else:
            active = h
        for r in cuts:
            record(t, r, *boundary(x, p, r))
        p, x = x, p
    return core(x, final), core(p, final)


def receive(currents, d, n, end=END, cuts=CUTS, half=HALF, progress=None):
    """Evolve one load independently. Each incoming array is J_t times d."""
    require(type(d) is int and d > 0 and 0 < n < end, "units")
    domain(half, end, 213 if cuts == CUTS else max(cuts), cuts)
    sides = {r: [0] * 4 for r in cuts}
    traces: dict[int, list] = {r: [] for r in cuts}

    def record(t, r, side, probe):
        require(len(traces[r]) == t - 1, "clock")
        sides[r] = [16 * old + f for old, f in zip(sides[r], side, strict=True)]
        traces[r].append(tuple(v * 4**(end-t) for v in probe))
        if progress and r == cuts[-1] and t in (n, 192, 384, 576, end):
            progress(t)

    work = before = 0
    peak_h = Q(0)
    for t, j in enumerate(currents, 1):
        if t == 1:
            src = len(j[0]) // 2
            width = max(src + n + 4, max(cuts) + 3)
            require(width < half, "drive domain")
            e = np.zeros((2, 2*width, 2*width), dtype=object)
            b = np.zeros_like(e[0])
            a = b.copy()
            u = np.zeros_like(j)
            charge = np.zeros_like(j[0])
        require(t <= n and j.shape == u.shape, "driven clock")
        local_current(j, src, min(cuts))
        u += j
        rho = -div(u)
        require(not (rho - charge + div(j)).any(), "continuity")
        charge = rho
        current = place(4**t * j, width)
        ne, nb = lr.update(e, b, current)
        lr.collar(ne, nb)
        prev, a = a, 4 * a + nb
        require(np.array_equal(ne, dual(a) - place(4**t * u, width)), "reconstruction")
        require(np.array_equal(div(ne), place(4**t * rho, width)) and nb.sum() == 0, "Gauss/flux")
        m = 4 * e + ne
        after = lr.total(ne, nb)
        step = 2 * (core(m, src).ravel() @ core(current, src).ravel())
        work = 16 * work + step
        require(after - 16 * before == -step and after == -work, "energy/work")
        peak_h = max(peak_h, Q(after, 4 * (d * 4**t)**2))
        for r in cuts:
            side, probe = boundary(prev, a, r)
            require(side == lr.sides(m, nb, r) and probe == lr.probes(nb, r), "drive detectors")
            record(t, r, side, probe)
        e, b, before = ne, nb, after
    require(len(traces[cuts[0]]) == n and u.any(), "incomplete/empty source")
    release = Q(-work, 4 * (d * 4**n)**2)
    # U is compact and never changes after the last crossing.
    a, prev = coast(a, prev, u, n, end, cuts, record)
    b = a - 4 * prev
    e = dual(a) - place(4**end * u, len(a)//2)
    require(np.array_equal(div(e), place(4**end * charge, len(a)//2)), "endpoint Gauss")
    energy = lr.density(e, b)
    unit = 4 * (d * 4**end)**2
    stored = {r: Q(core(energy, r).sum(), unit) for r in cuts}
    flux = {r: tuple(Q(v, unit) for v in sides[r]) for r in cuts}
    require(all(len(rows) == end for rows in traces.values()), "partial window")
    result = Result(flux, traces, stored, release, peak_h, u, d)
    result.verify()
    return result
