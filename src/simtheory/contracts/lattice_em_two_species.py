"""LatticeEM v0.5. Integer electron and ion fluids on the same Yee links.

See docs/contracts/CONTRACT_LatticeEM_v0.5.md. Propose with step(), then
check with audit_block(). The equilibrium plane is immutable across a block.
"""

from __future__ import annotations

import hashlib
import math
import struct
from dataclasses import KW_ONLY, dataclass

from .lattice_em import DEN, MASS, EMState, Grid, round_half_even_div

RULESET_TWO_SPECIES = 0x454D0005
FIXED = 0


def _plane(w: int, h: int) -> Grid:
    return [[0] * w for _ in range(h)]


@dataclass
class TwoSpeciesState:
    """At integer tick n, B and both species' momenta are at n-1/2."""

    width: int
    height: int
    tick: int
    ex: Grid
    ey: Grid
    bz: Grid
    pos: Grid
    neg: Grid
    px: Grid
    py: Grid
    ix: Grid
    iy: Grid
    equilibrium: Grid
    _: KW_ONLY
    ion_mass: int = 16 * MASS
    pressure: int = 0
    ruleset: int = RULESET_TWO_SPECIES

    @classmethod
    def vacuum(cls, width: int, height: int, *, ion_mass: int = 16 * MASS, pressure: int = 0) -> TwoSpeciesState:
        if any(type(x) is not int or not 3 <= x < 2**64 for x in (width, height)):
            raise ValueError("invalid box")
        planes = [_plane(width, height) for _ in range(10)]
        s = cls(width, height, 0, *planes, ion_mass=ion_mass, pressure=pressure)
        s.validate()
        return s

    def grids(self) -> tuple[Grid, ...]:
        return (self.ex, self.ey, self.bz, self.pos, self.neg, self.px, self.py, self.ix, self.iy, self.equilibrium)

    def copy(self) -> TwoSpeciesState:
        planes = [[row[:] for row in g] for g in self.grids()]
        return TwoSpeciesState(
            self.width,
            self.height,
            self.tick,
            *planes,
            ion_mass=self.ion_mass,
            pressure=self.pressure,
            ruleset=self.ruleset,
        )

    def _header(self) -> tuple[int, ...]:
        return self.ruleset, self.width, self.height, self.tick, self.ion_mass, self.pressure

    def _fields(self) -> EMState:
        # Only the v0.1 stencils and diagnostics. Never use its law or codec.
        return EMState(self.width, self.height, 0, self.ex, self.ey, self.bz, self.pos, self.neg)

    def token_totals(self) -> tuple[int, int]:
        return self._fields().token_totals()

    def gauss_residuals(self) -> Grid:
        return self._fields().gauss_residuals()

    def link_densities(self, i: int, j: int) -> tuple[int, int]:
        n = self.equilibrium
        return min(n[j][i], n[j][(i + 1) % self.width]), min(n[j][i], n[(j + 1) % self.height][i])

    def _electron_force(self, i: int, j: int) -> tuple[int, int]:
        # Return minus the kick, including pressure on the perturbation.
        n, z = self.neg, self.equilibrium
        r, u = (i + 1) % self.width, (j + 1) % self.height
        e = n[j][i] - z[j][i]
        return (
            self.ex[j][i] + self.pressure * (n[j][r] - z[j][r] - e),
            self.ey[j][i] + self.pressure * (n[u][i] - z[u][i] - e),
        )

    def validate(self) -> None:
        if any(type(x) is not int or not 0 <= x < 2**64 for x in self._header()):
            raise ValueError("invalid unsigned header")
        if self.ruleset != RULESET_TWO_SPECIES or min(self.width, self.height) < 3:
            raise ValueError("unknown ruleset or invalid dimensions")
        if self.pressure not in (0, 1) or (self.ion_mass and self.ion_mass <= MASS):
            raise ValueError("invalid pressure or ion mass")
        for g in self.grids():
            if type(g) is not list or len(g) != self.height:
                raise ValueError("invalid plane")
            for row in g:
                if type(row) is not list or len(row) != self.width:
                    raise ValueError("invalid row")
                for x in row:
                    if type(x) is not int:
                        raise TypeError("expected Python integers")
                    if not -(1 << 63) <= x < 1 << 63:
                        raise OverflowError("outside signed int64")
        if not self.ion_mass and (self.pressure or self.pos != self.equilibrium):
            raise ValueError("fixed ions require cold law and equilibrium counts")
        limit = MASS // 4 if self.pressure else MASS
        for j in range(self.height):
            for i in range(self.width):
                if min(self.pos[j][i], self.neg[j][i]) < 0 or not 0 <= self.equilibrium[j][i] <= limit:
                    raise ValueError("invalid inventory or equilibrium density")
                nx, ny = self.link_densities(i, j)
                if (not nx and (self.px[j][i] or self.ix[j][i])) or (not ny and (self.py[j][i] or self.iy[j][i])):
                    raise ValueError("momentum on inactive link")
                if not self.ion_mass and (self.ix[j][i] or self.iy[j][i]):
                    raise ValueError("fixed ion momentum")

    def state_root(self) -> bytes:
        self.validate()
        h = hashlib.blake2b(digest_size=32, person=b"st-em-root")
        h.update(struct.pack("<6Q", *self._header()))
        for g in self.grids():
            for row in g:
                h.update(struct.pack(f"<{self.width}q", *row))
        return h.digest()

    def step(self) -> TwoSpeciesState:
        """No mutation of the predecessor, including on overflow."""
        self.validate()
        t = self.copy()
        f = self._fields()
        for j in range(self.height):
            for i in range(self.width):
                t.bz[j][i] -= round_half_even_div(f.curl_e(i, j), DEN)
                nx, ny = self.link_densities(i, j)
                ax, ay = self._electron_force(i, j)
                if nx:
                    t.px[j][i] -= ax
                    if self.ion_mass:
                        t.ix[j][i] += self.ex[j][i]
                if ny:
                    t.py[j][i] -= ay
                    if self.ion_mass:
                        t.iy[j][i] += self.ey[j][i]

        e = _grants(self, self.neg, t.px, t.py, MASS)
        p = _grants(self, self.pos, t.ix, t.iy, self.ion_mass)
        for j in range(self.height):
            for i in range(self.width):
                t.neg[j][i] -= e.div(i, j)
                t.pos[j][i] -= p.div(i, j)
                t.ex[j][i] += t.bz[j][i] - t.bz[j - 1][i] + e.x[j][i] - p.x[j][i]
                t.ey[j][i] += t.bz[j][i - 1] - t.bz[j][i] + e.y[j][i] - p.y[j][i]
        t.tick += 1
        t.validate()
        return t


@dataclass
class _Flux:
    x: Grid
    y: Grid
    caps: int = 0

    def div(self, i: int, j: int) -> int:
        return self.x[j][i] - self.x[j][i - 1] + self.y[j][i] - self.y[j - 1][i]


def _grants(s: TwoSpeciesState, stock: Grid, px: Grid, py: Grid, mass: int) -> _Flux:
    """Allocate signed requests independently from each donor's old inventory."""
    w, h = s.width, s.height
    f = _Flux(_plane(w, h), _plane(w, h))
    if mass == FIXED:
        return f
    rx, ry = _plane(w, h), _plane(w, h)
    for j in range(h):
        for i in range(w):
            nx, ny = s.link_densities(i, j)
            rx[j][i] = round_half_even_div(nx * px[j][i], mass)
            ry[j][i] = round_half_even_div(ny * py[j][i], mass)
    for j in range(h):
        for i in range(w):
            remaining = stock[j][i]
            for request, grid, y, x, sign in (
                (rx[j][i], f.x, j, i, 1),
                (ry[j][i], f.y, j, i, 1),
                (-rx[j][i - 1], f.x, j, i - 1, -1),
                (-ry[j - 1][i], f.y, j - 1, i, -1),
            ):
                if request > 0:
                    grant = min(remaining, request)
                    grid[y][x] = sign * grant
                    remaining -= grant
                    f.caps += int(grant < request)
    return f


def _units(s: TwoSpeciesState) -> tuple[int, int, int]:
    q = math.lcm(MASS, s.ion_mass or MASS)
    return q, q // MASS, q // s.ion_mass if s.ion_mass else 0


def shadow_energy(s: TwoSpeciesState) -> int:
    """Single-state quadratic shadow in units of 2 lcm(M,I) times physical energy."""
    s.validate()
    q, me, mi = _units(s)
    f = s._fields()
    total = 0
    for j in range(s.height):
        for i in range(s.width):
            x, y, b = s.ex[j][i], s.ey[j][i], s.bz[j][i]
            e = s.neg[j][i] - s.equilibrium[j][i]
            total += q * (DEN * b * b + x * x + y * y + s.pressure * e * e - b * f.curl_e(i, j))
            nx, ny = s.link_densities(i, j)
            ax, ay = s._electron_force(i, j)
            for n, pe, pi, a, field in ((nx, s.px[j][i], s.ix[j][i], ax, x), (ny, s.py[j][i], s.iy[j][i], ay, y)):
                total += n * (me * pe * (pe - a) + mi * pi * (pi + field))
    return total


@dataclass(frozen=True)
class BlockAudit:
    before: int
    after: int
    faraday: int
    electron_work: int
    ion_work: int
    electron_caps: int
    ion_caps: int
    impulse: tuple[int, int]


def audit_block(s: TwoSpeciesState, t: TwoSpeciesState) -> BlockAudit:
    """Verify a proposed block against its parent, including local signed equations."""
    s.validate()
    t.validate()
    if (s.width, s.height, s.tick + 1, s.ion_mass, s.pressure) != (
        t.width,
        t.height,
        t.tick,
        t.ion_mass,
        t.pressure,
    ) or t.equilibrium != s.equilibrium:
        raise ValueError("block parameters or clock changed")
    if s.token_totals() != t.token_totals() or s.gauss_residuals() != t.gauss_residuals():
        raise ValueError("token or Gauss mismatch")
    f = s._fields()
    e = _grants(s, s.neg, t.px, t.py, MASS)
    p = _grants(s, s.pos, t.ix, t.iy, s.ion_mass)
    q, me, mi = _units(s)
    faraday = we = wi = 0
    impulse = [0, 0]
    change = [0, 0]
    for j in range(s.height):
        for i in range(s.width):
            b, c = s.bz[j][i], t.bz[j][i]
            curl = f.curl_e(i, j)
            if c != b - round_half_even_div(curl, DEN):
                raise ValueError("Faraday mismatch")
            faraday += q * (b + c) * (curl + DEN * (c - b))
            if t.neg[j][i] + e.div(i, j) != s.neg[j][i] or t.pos[j][i] + p.div(i, j) != s.pos[j][i]:
                raise ValueError("arrival mismatch")
            a, a1 = s._electron_force(i, j), t._electron_force(i, j)
            ct = c - t.bz[j - 1][i], t.bz[j][i - 1] - c
            for d, n in enumerate(s.link_densities(i, j)):
                field, new = (s.ex, s.ey)[d][j][i], (t.ex, t.ey)[d][j][i]
                pe, pe1 = (s.px, s.py)[d][j][i], (t.px, t.py)[d][j][i]
                pi, pi1 = (s.ix, s.iy)[d][j][i], (t.ix, t.iy)[d][j][i]
                fe, fi = (e.x, e.y)[d][j][i], (p.x, p.y)[d][j][i]
                if n and (pe1 - pe != -a[d] or pi1 - pi != (field if s.ion_mass else 0)):
                    raise ValueError("kick mismatch")
                if new - field - ct[d] != fe - fi:
                    raise ValueError("Ampere mismatch")
                change[d] += n * (pe1 + pi1 - pe - pi)
                impulse[d] += n * ((field if s.ion_mass else 0) - a[d])
                we += (a[d] + a1[d]) * (q * fe - me * n * pe1)
                wi -= (field + new) * (q * fi - mi * n * pi1)
    if change != impulse:
        raise ValueError("matter impulse mismatch")
    before, after = shadow_energy(s), shadow_energy(t)
    if after - before != faraday + we + wi:
        raise ValueError("shadow balance mismatch")
    return BlockAudit(before, after, faraday, we, wi, e.caps, p.caps, (impulse[0], impulse[1]))
