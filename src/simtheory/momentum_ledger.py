"""XB-16 passive momentum observer for prepared XB-15 histories.

Indices i=0,1 mean east,north, while arrays use [y,x]. All products
in Channel have denominator 2*new.F**2. Shifts are periodic. A crop
can instead be used with one guard layer and only its interior scored.
No reduction, including the checks, drives the particle or mesh.
"""

from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from .contracts.free_recoil import State, Vec

Grid = np.ndarray


def add(a: Vec, b: Vec) -> Vec:
    return a[0] + b[0], a[1] + b[1]


def sub(a: Vec, b: Vec) -> Vec:
    return a[0] - b[0], a[1] - b[1]


def forward(a: Grid, i: int) -> Grid:
    return np.roll(a, -1, axis=1-i)


def back(a: Grid, i: int) -> Grid:
    return np.roll(a, 1, axis=1-i)


def charge(e: Grid) -> Grid:
    x, y = e
    return x - back(x, 0) + y - back(y, 1)


@dataclass(frozen=True)
class Frame:
    """Prepared centred crop. J belongs to the step ending here."""

    t: int
    F: int
    P: Vec
    field_p: Vec
    e: Grid
    b: Grid
    j: Grid

    def __post_init__(self) -> None:
        n = len(self.b)
        if (type(self.F) is not int or self.F <= 0 or type(self.t) is not int or self.t < 0
                or n < 3 or n % 2 != 1 or self.b.shape != (n, n) or self.e.shape != (2, n, n)
                or self.j.shape != self.e.shape or any(type(v) is not Fraction for v in (*self.P, *self.field_p))):
            raise ValueError("counters, geometry or momentum")
        for a in (self.b, self.e, self.j):
            if a.dtype != object or any(type(v) is not int for v in a.flat):
                raise TypeError("unbounded integer mesh required")
            a.flags.writeable = False


def crop(state: State, half: int) -> Frame:
    c = len(state.b) // 2
    if not 1 <= half <= c:
        raise ValueError("crop size")
    region = slice(c - half, c + half + 1)
    e = state.e[:, region, region]
    j = np.zeros_like(e)
    for (k, x, y), v in state.j.items():
        if max(abs(x), abs(y)) > half:
            raise ValueError("missing current")
        j[k, half+y, half+x] = v
    return Frame(state.t, state.F, state.P, state.field_p, e, state.b[region, region], j)


def pivot_gradient(state: Frame) -> Vec:
    """Integrated p from just the orthogonal projection on grad(delta_0)."""
    c = len(state.b) // 2
    x, y = state.e
    rho = x[c, c] - x[c, c-1] + y[c, c] - y[c-1, c]
    b = state.b
    ne, nw, se, sw = b[c, c], b[c, c-1], b[c-1, c], b[c-1, c-1]
    z = 2 * state.F**2
    return Fraction(rho * (ne + nw - se - sw), z), Fraction(rho * (nw + sw - ne - se), z)


def density(e: Grid, b: Grid, i: int) -> Grid:
    """Numerator for the ordinary face-anchored momentum over 2 F²."""
    y = e[1-i]
    return (4 - 8*i) * b * (y + forward(y, i))


@dataclass(frozen=True)
class Channel:
    """One component. Stress is positive for input through the high side."""

    i: int
    prior: Grid
    now: Grid
    electric: Grid
    magnetic: Grid
    normal: Grid
    shear: Grid
    pressure: Grid
    gathered: Grid
    transfer: Grid

    def field_defect(self) -> Grid:
        diagonal = self.normal + self.pressure
        return (self.now - self.prior + self.electric + self.magnetic
                - (diagonal - back(diagonal, self.i)) - (self.shear - back(self.shear, 1-self.i)))

    def routing_defect(self) -> Grid:
        return (self.gathered - self.electric - self.magnetic
                + self.transfer - back(self.transfer, self.i))


def channel(old: Frame, new: Frame, i: int) -> Channel:
    """Assemble both force conventions, independently of the particle kick."""
    if i not in (0, 1) or old.b.shape != new.b.shape or new.t != old.t + 1 or new.F % old.F:
        raise ValueError("incompatible layers")
    scale = new.F // old.F
    j = 1-i
    sign4 = 4 - 8*i
    e = old.e * scale
    x, y, b, current = e[i], e[j], new.b, new.j[j]
    rho = charge(e)
    electric = x * (rho + forward(rho, i))
    magnetic = sign4 * b * (current + forward(current, i))
    normal = x * forward(x, i) - forward(y*y, i)
    shear = forward(x, j) * (y + forward(y, i))
    pressure = -4 * b * forward(b, i)
    gathered = rho * (x + back(x, i)) + sign4 * current * (b + back(b, i))
    transfer = x * forward(rho, i) + sign4 * b * forward(current, i)
    return Channel(i, density(e, old.b * scale, i), density(new.e, b, i),
                   electric, magnetic, normal, shear, pressure, gathered, transfer)


def _volume(a: Grid, c: int, r: int) -> int:
    span = slice(c-r, c+r)
    return int(a[span, span].sum())


def _surface(a: Grid, c: int, r: int, direction: int) -> int:
    # Put the face normal on the last array axis. Use only the two cuts.
    m = a if direction == 0 else a.T
    span = slice(c-r, c+r)
    return int(m[span, c+r-1].sum() - m[span, c-r-1].sum())


@dataclass(frozen=True)
class Balance:
    radius: int
    inside: Vec
    change: Vec
    kick: Vec
    electric_force: Vec
    magnetic_force: Vec
    electric_flux: Vec
    magnetic_flux: Vec
    routing: Vec

    @property
    def flux(self) -> Vec:
        return add(self.electric_flux, self.magnetic_flux)

    @property
    def source(self) -> Vec:
        return add(self.electric_force, self.magnetic_force)

    @property
    def kick_error(self) -> Vec:
        return sub(self.kick, self.source)

    @property
    def field_error(self) -> Vec:
        return sub(add(self.change, self.source), self.flux)

    @property
    def remainder(self) -> Vec:
        return sub(add(self.kick, self.change), self.flux)


def _component(a: Channel, r: int) -> tuple[int, ...]:
    c = len(a.now) // 2
    now = _volume(a.now, c, r)
    return (now, now - _volume(a.prior, c, r),
            _volume(a.electric, c, r), _volume(a.magnetic, c, r),
            _surface(a.normal, c, r, a.i) + _surface(a.shear, c, r, 1-a.i),
            _surface(a.pressure, c, r, a.i), -_surface(a.transfer, c, r, a.i))


def observe(old: Frame, new: Frame, radii: tuple[int, ...]) -> tuple[Balance, ...]:
    """Fixed XB-15 cuts enclosing the complete moving source and both routings.

    For general periodic data or a cut through a source, use channel()
    and account separately for the matter assigned to the chosen sites.
    """
    c = len(new.b) // 2
    if not radii or any(type(r) is not int or not 4 <= r < c for r in radii):
        raise ValueError("need an enclosing cut and one guard layer")
    axes = (channel(old, new, 0), channel(old, new, 1))
    z = 2 * new.F**2
    records: list[Balance] = []
    for r in radii:
        x, y = (_component(a, r) for a in axes)
        inside, change, ef, mf, es, ms, routing = (
            (Fraction(u, z), Fraction(v, z)) for u, v in zip(x, y, strict=True)
        )
        records.append(Balance(r, inside, change, sub(new.P, old.P), ef, mf, es, ms, routing))
    return tuple(records)
