"""Exact v0.3 translation quotient for the DB undriven 32-square experiment."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import cache
from math import gcd, isqrt

from simtheory.contracts.rational_phase_walk import FULL, PHASE_OFF, REST, Orbit, nearest_even, rotate
from simtheory.contracts.walk_light import dot
from simtheory.contracts.walk_waves import (
    CAP,
    D,
    Edges,
    Ints,
    Mesh,
    flux,
    integers,
    phase,
    require,
    shaped,
    transport,
    vectors,
)

SIDE = 32
P = 44
F = 2 * D**2  # Growth of the field denominator per arrival. Gauge frames are all 1.


@cache
def _cos_bounds(i: int) -> tuple[int, int]:
    """Enclose 2^96 cos(2 pi i / 32) by folding and taking positive half-angle roots."""
    scale = 1 << 96
    if i > 16:
        return _cos_bounds(32 - i)
    if i > 8:
        lo, hi = _cos_bounds(16 - i)
        return -hi, -lo
    if i in (0, 8):
        value = scale if i == 0 else 0
        return value, value
    lo, hi = _cos_bounds(2 * i)
    return isqrt((scale + lo) << 95), isqrt((scale + hi) << 95) + 1


def _plaquette(i: int, size: int) -> int:
    lo, hi = _cos_bounds(i * (SIDE // size))
    value = nearest_even(lo, 1 << 64)
    require(value == nearest_even(hi, 1 << 64), "ambiguous cosine rounding")
    return value


@dataclass(frozen=True, slots=True)
class _Cycle(Mesh):
    """The image of the torus under the bin homomorphism. Reuse all three Yee stencils."""

    a: int = 0
    b: int = 0
    size: int = field(init=False)

    def __post_init__(self) -> None:
        integers(self.a, self.b)
        require(self.w == self.h == SIDE and not self.diagonal, "DB mesh")
        d = gcd(self.a, self.b, SIDE)
        require(d < SIDE, "zero spatial bin")
        size, dx, dy = SIDE // d, self.a // d, self.b // d
        near = tuple(((i + dx) % size, (i + dy) % size, (i - dx) % size, (i - dy) % size) for i in range(size))
        object.__setattr__(self, "size", size)
        object.__setattr__(self, "near", near)

    def index(self, x: int, y: int) -> int:
        integers(x, y)
        return (self.a * x + self.b * y) % SIDE // (SIDE // self.size)


@cache
def _scales(t: int) -> tuple[int, int]:
    """Field denominator and squared pulse rescaling, independent of the history."""
    factor = F**t
    return factor << P, factor**2


@dataclass(frozen=True, slots=True)
class Slice:
    """Store i^(-(x-y)) times each spinor. Energy and work count the complete torus."""

    mesh: _Cycle
    s: int
    mode: int
    pulse: Edges
    t: int
    B: int
    psi: tuple[Orbit, ...]
    e: Edges
    b: Ints
    v: Edges
    work: int
    j: Edges = field(init=False)
    rho: Ints = field(init=False)
    energy: int = field(init=False)

    @property
    def size(self) -> int:
        return self.mesh.size

    @property
    def copies(self) -> int:
        return SIDE**2 // self.size

    def index(self, x: int, y: int) -> int:
        return self.mesh.index(x, y)

    def lift(self, x: int, y: int) -> Orbit:
        e, n, w, s = self.psi[self.index(x, y)].psi
        q = x - y
        return Orbit((rotate(e, q), rotate(n, q), rotate(w, q), rotate(s, q)))

    def __post_init__(self) -> None:
        integers(self.t, self.s, self.mode, self.B, self.work)
        require(0 <= self.t <= CAP and self.s in (1, 2, 3) and self.mode in (FULL, PHASE_OFF), "DB settings")
        scale, square = _scales(self.t)
        require(self.B == scale, "field scale")
        m, size = self.mesh, self.size
        shaped(self.psi, size)
        require(all(type(o) is Orbit for o in self.psi), "spinors")
        vectors(self.e, size)
        vectors(self.v, size)
        vectors(self.pulse, size)
        shaped(self.b, size)
        integers(*self.b)
        unit = self.s**2 << (P - 8)
        rho = tuple(unit * sum(o.weights) for o in self.psi)
        j = flux(self.psi, m, unit)
        object.__setattr__(self, "rho", rho)
        object.__setattr__(self, "j", j)
        mobile = self.s**2 * (self.B >> 6)
        require(sum(rho) == size * mobile and sum(self.b) == 0, "charge or flux")
        if self.t == 0:
            require(self.e == self.pulse and all(o.psi == REST for o in self.psi), "initial state")
            require(not any(self.b) and not self.work and not any(x or y for x, y in self.v), "genesis")
        px = py = 0
        for i, (x, y) in enumerate(j):
            require(m.div(self.e, i) == rho[i] - mobile, "Gauss")
            if self.mode == PHASE_OFF:
                require(self.v[i] == (0, 0) and x == y == 0, "phase disabled")
                require(self.psi[i] == self.psi[0], "uniform disconnected walk")
            else:
                require(m.curl(self.v, i) == 1420 * self.b[i], "link circulation")
            e, n, w, s = self.psi[i].weights
            px += x - unit * (e - w)
            py += y - unit * (n - s)
        require(px == py == 0, "streaming momentum")
        energy = self._field_energy(square)
        object.__setattr__(self, "energy", energy)
        require(energy + self.work == self.copies * dot(self.pulse, self.pulse) * square, "signed energy")

    def _field_energy(self, square: int) -> int:
        e, b, factor = self.e, self.b, self.copies
        if self.mode == PHASE_OFF:
            # Vacuum introduces only a /4 per step. Cancel a proven common factor
            # for this diagnostic only, then restore it to keep full-scale integers.
            common = self.B >> (P + 2 * self.t)

            def reduce_exact(x: int) -> int:
                q, r = divmod(x, common)
                require(r == 0, "vacuum denominator")
                return q

            e = tuple((reduce_exact(x), reduce_exact(y)) for x, y in e)
            b = tuple(reduce_exact(z) for z in b)
            factor *= square >> (4 * self.t)
        magnetic = sum(z * (4 * z - self.mesh.curl(e, i)) for i, z in enumerate(b))
        return factor * (dot(e, e) + magnetic)

    def step(self) -> Slice:
        require(self.t < CAP, "tick budget")
        m = self.mesh
        gain = 355 if self.mode == FULL else 0
        links, v, b = [], [], []
        for i, (x, y) in enumerate(self.e):
            hx, hy = self.v[i][0] - gain * x, self.v[i][1] - gain * y
            v.append((F * hx, F * hy))
            # h/B = v'/B', so these calls also validate terminal angles.
            zx, zy = phase(0, hx, self.B)[0], phase(0, hy, self.B)[0]
            links.append((rotate(zx, -1), rotate(zy, 1)))
            b.append(F * self.b[i] - (F // 4) * m.curl(self.e, i))
        hops, mag = tuple(links), tuple(b)
        if self.mode == PHASE_OFF:
            # The carrier-stripped walk stays spatially constant by induction.
            psi = (transport(self.psi, hops, m.near[0], 0),) * self.size
        else:
            psi = tuple(transport(self.psi, hops, adj, i) for i, adj in enumerate(m.near))
        j = flux(psi, m, self.s**2 << (P - 8))
        e = []
        work = 0
        for i, (jx, jy) in enumerate(j):
            x, y = F * self.e[i][0], F * self.e[i][1]
            dx, dy = m.dual(mag, i)
            nx, ny = x + dx - jx, y + dy - jy
            e.append((nx, ny))
            work += (x + nx) * jx + (y + ny) * jy
        out = Slice(
            m,
            self.s,
            self.mode,
            self.pulse,
            self.t + 1,
            F * self.B,
            psi,
            tuple(e),
            mag,
            tuple(v),
            F**2 * self.work + self.copies * work,
        )
        for i, (_, _, left, down) in enumerate(m.near):
            require(out.rho[i] + m.div(out.j, i) == F * self.rho[i], "continuity")
            require(4 * (out.b[i] - F * self.b[i]) == -F * m.curl(self.e, i), "Faraday")
            for axis, inc in enumerate((out.b[i] - out.b[down], out.b[left] - out.b[i])):
                require(out.e[i][axis] - F * self.e[i][axis] == inc - out.j[i][axis], "Ampere")
                require(out.v[i][axis] == F * (self.v[i][axis] - gain * self.e[i][axis]), "kick")
        return out


def start(a: int, b: int, s: int, mode: int) -> Slice:
    mesh = _Cycle(SIDE, SIDE, a=a, b=b)
    size = mesh.size
    plaquettes = tuple(_plaquette(i, size) for i in range(size))
    pulse = tuple(mesh.dual(plaquettes, i) for i in range(size))
    return Slice(mesh, s, mode, pulse, 0, 1 << P, (Orbit(REST),) * size, pulse, (0,) * size, ((0, 0),) * size, 0)
