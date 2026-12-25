"""LatticeEM v0.4. Exact local Lorentz rotation and integer crossing grants.

The transition and codec use only integers. Fraction is used exclusively in
the verifier for reporting energy. See CONTRACT_LatticeEM_v0.4.md.
"""

from __future__ import annotations

import hashlib
import math
import struct
from dataclasses import dataclass
from fractions import Fraction

from .lattice_em import DEN, MASS, EMState, Grid, round_half_even_div

RULESET_MAGNETIZED = 0x454D0004
FREE, RETURN_Y, RETURN_XY = 0, 2, 3
MAX_BITS = 65536
Momentum = tuple[int, int, int]


def _plane(w: int, h: int, value: int = 0) -> Grid:
    return [[value] * w for _ in range(h)]


def push(p: Momentum, ex: int, ey: int, nx: int, ny: int, b8: int) -> Momentum:
    """Solve the centered kick for a validated pair. b8 is eight times local B.

    Write (x,y,q) for integer numerators and scale. Invert the 2x2
    midpoint system by its adjugate, then subtract the old vector from
    twice the midpoint. No division until the common gcd is removed.
    """
    x, y, q = p
    m = 16 * MASS
    g = DEN * b8 * min(nx, ny)
    if not g:
        return x - (ex * q if nx else 0), y - (ey * q if ny else 0), q
    base = m * m * nx * ny
    det = base + g * g
    u, v = 2 * x - q * ex, 2 * y - q * ey
    a = base * u - m * g * ny * v - det * x
    b = base * v + m * g * nx * u - det * y
    d = q * det
    k = math.gcd(a, b, d)
    return a // k, b // k, d // k


@dataclass
class MagnetizedState:
    """Planes [j][i]. The two outgoing momenta are (px,py) / scale."""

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
    scale: Grid
    bz0: int = 0
    circuit: int = FREE
    ruleset: int = RULESET_MAGNETIZED

    @classmethod
    def vacuum(cls, width: int, height: int, *, bz0: int = 0, circuit: int = FREE) -> MagnetizedState:
        if type(width) is not int or type(height) is not int or min(width, height) < 3 or max(width, height) >= 2**63:
            raise ValueError("invalid dimensions")
        ex, ey, bz, pos, neg, px, py = (_plane(width, height) for _ in range(7))
        s = cls(width, height, 0, ex, ey, bz, pos, neg, px, py, _plane(width, height, 1), bz0, circuit)
        s.validate()
        return s

    def grids(self) -> tuple[Grid, ...]:
        return self.ex, self.ey, self.bz, self.pos, self.neg, self.px, self.py, self.scale

    def copy(self) -> MagnetizedState:
        ex, ey, bz, pos, neg, px, py, scale = ([list(row) for row in g] for g in self.grids())
        return MagnetizedState(
            self.width,
            self.height,
            self.tick,
            ex,
            ey,
            bz,
            pos,
            neg,
            px,
            py,
            scale,
            bz0=self.bz0,
            circuit=self.circuit,
            ruleset=self.ruleset,
        )

    def _fields(self) -> EMState:
        # A read-only view for the original field stencils and five-plane
        # validation. v0.4 validates its own uint64 clock and has its own codec.
        return EMState(self.width, self.height, 0, self.ex, self.ey, self.bz, self.pos, self.neg)

    def token_totals(self) -> tuple[int, int]:
        return self._fields().token_totals()

    def gauss_residuals(self) -> Grid:
        return self._fields().gauss_residuals()

    def validate(self) -> None:
        header = (self.ruleset, self.width, self.height, self.tick, self.circuit)
        if any(type(n) is not int or not 0 <= n < 2**64 for n in header):
            raise ValueError("invalid unsigned header")
        if self.ruleset != RULESET_MAGNETIZED or self.circuit not in (FREE, RETURN_Y, RETURN_XY):
            raise ValueError("unknown v0.4 ruleset or circuit")
        if type(self.bz0) is not int or not -(2**63) <= self.bz0 < 2**63:
            raise ValueError("invalid guide")
        # A slice of a buffer view could share storage with the predecessor.
        if any(type(g) is not list or any(type(row) is not list for row in g) for g in self.grids()):
            raise TypeError("expected list planes with list rows")
        f = self._fields()
        f.validate()
        for plane in (self.px, self.py, self.scale):
            if len(plane) != self.height or any(len(row) != self.width for row in plane):
                raise ValueError("invalid momentum shape")
            for row in plane:
                for v in row:
                    if type(v) is not int:
                        raise TypeError("expected integer momentum codec")
                    if v.bit_length() > MAX_BITS:
                        raise OverflowError("momentum codec limit")
        for j in range(self.height):
            for i in range(self.width):
                if self.pos[j][i] > MASS:
                    raise ValueError("ion density exceeds MASS")
                x, y, q = self.px[j][i], self.py[j][i], self.scale[j][i]
                if q <= 0 or math.gcd(x, y, q) != 1:
                    raise ValueError("noncanonical momentum")
                nx, ny = f.link_densities(i, j)
                if (not nx and x) or (not ny and y):
                    raise ValueError("inactive component")

    def state_root(self) -> bytes:
        self.validate()
        h = hashlib.blake2b(digest_size=32, person=b"st-em-root")
        h.update(struct.pack("<4QqQ", self.ruleset, self.width, self.height, self.tick, self.bz0, self.circuit))
        for g in self.grids()[:5]:
            for row in g:
                for v in row:
                    h.update(v.to_bytes(8, "little", signed=True))
        for g in self.grids()[5:]:
            for row in g:
                for v in row:
                    length = (v.bit_length() + 7) // 8
                    h.update(struct.pack("<BI", int(v < 0), length))
                    h.update(abs(v).to_bytes(length, "little"))
        return h.digest()

    def step(self) -> MagnetizedState:
        """Synchronous local proposal, with no global reduction in the force."""
        self.validate()
        f, t = self._fields(), self.copy()
        w, h = self.width, self.height
        pair = _plane(w, h)
        for j in range(h):
            for i in range(w):
                t.bz[j][i] -= round_half_even_div(f.curl_e(i, j), DEN)
                pair[j][i] = self.bz[j][i] + t.bz[j][i]
        for j in range(h):
            for i in range(w):
                b8 = 8 * self.bz0 + 2 * pair[j][i] + pair[j][i - 1] + pair[j - 1][i]
                p = self.px[j][i], self.py[j][i], self.scale[j][i]
                nx, ny = f.link_densities(i, j)
                t.px[j][i], t.py[j][i], t.scale[j][i] = push(p, self.ex[j][i], self.ey[j][i], nx, ny, b8)

        fx, fy, _ = _grants(self, t)
        for j in range(h):
            for i in range(w):
                sx, sy = _returns(self.circuit, fx, fy, i, j)
                t.ex[j][i] += t.bz[j][i] - t.bz[j - 1][i] + fx[j][i] + sx
                t.ey[j][i] += t.bz[j][i - 1] - t.bz[j][i] + fy[j][i] + sy
                t.neg[j][i] += fx[j][i - 1] - fx[j][i] + fy[j - 1][i] - fy[j][i]
        t.tick += 1
        t.validate()
        return t


def _grants(s: MagnetizedState, t: MagnetizedState) -> tuple[Grid, Grid, int]:
    """Form oriented requests from t, allocate once per old donor from s."""
    w, h = s.width, s.height
    f = s._fields()
    rx, ry, fx, fy = (_plane(w, h) for _ in range(4))
    for j in range(h):
        for i in range(w):
            nx, ny = f.link_densities(i, j)
            d = MASS * t.scale[j][i]
            rx[j][i] = round_half_even_div(nx * t.px[j][i], d)
            ry[j][i] = round_half_even_div(ny * t.py[j][i], d)
    capped = 0
    for j in range(h):
        for i in range(w):
            left = s.neg[j][i]
            for request, plane, row, col, sign in (
                (rx[j][i], fx, j, i, 1),
                (ry[j][i], fy, j, i, 1),
                (-rx[j][i - 1], fx, j, i - 1, -1),
                (-ry[j - 1][i], fy, j - 1, i, -1),
            ):
                if request > 0:
                    n = min(request, left)
                    plane[row][col] = sign * n
                    left -= n
                    capped += int(n < request)
    return fx, fy, capped


def _returns(circuit: int, fx: Grid, fy: Grid, i: int, j: int) -> tuple[int, int]:
    """An optional local short must close on each selected axis."""
    if (circuit & 1 and fx[j][i] != fx[j][i - 1]) or (circuit & 2 and fy[j][i] != fy[j - 1][i]):
        raise ValueError("open return current")
    return (-fx[j][i] if circuit & 1 else 0, -fy[j][i] if circuit & 2 else 0)


@dataclass(frozen=True)
class EnergyAudit:
    before: Fraction
    after: Fraction
    faraday: int
    flux: Fraction
    circuit: int
    capped: int
    bent: int

    @property
    def delta(self) -> Fraction:
        return self.after - self.before


def shadow_energy(s: MagnetizedState) -> Fraction:
    """Single-state integer-derived shadow, excluding the imposed guide."""
    s.validate()
    f = s._fields()
    field_sum = 0
    kinetic = Fraction(0)
    for j in range(s.height):
        for i in range(s.width):
            ex, ey, b = s.ex[j][i], s.ey[j][i], s.bz[j][i]
            field_sum += DEN * b * b + ex * ex + ey * ey - b * f.curl_e(i, j)
            x, y, q = s.px[j][i], s.py[j][i], s.scale[j][i]
            nx, ny = f.link_densities(i, j)
            kinetic += Fraction(nx * x * (x - q * ex) + ny * y * (y - q * ey), q * q)
    return MASS * field_sum + kinetic


def audit_block(s: MagnetizedState, t: MagnetizedState) -> EnergyAudit:
    """Check local equations, A1/A2 and the exact energy identity, even at tick zero."""
    s.validate()
    t.validate()
    if (s.width, s.height, s.tick + 1, s.bz0, s.circuit) != (t.width, t.height, t.tick, t.bz0, t.circuit):
        raise ValueError("header mismatch")
    if s.pos != t.pos or s.token_totals() != t.token_totals():
        raise ValueError("token mismatch")
    if s.gauss_residuals() != t.gauss_residuals():
        raise ValueError("Gauss mismatch")
    f = s._fields()
    fx, fy, capped = _grants(s, t)
    faraday = work = bent = 0
    flux = Fraction(0)
    for j in range(s.height):
        for i in range(s.width):
            b, new_b = s.bz[j][i], t.bz[j][i]
            curl = f.curl_e(i, j)
            if new_b != b - round_half_even_div(curl, DEN):
                raise ValueError("Faraday mismatch")
            faraday += MASS * (b + new_b) * (curl + DEN * (new_b - b))
            nx, ny = f.link_densities(i, j)
            ex, ey = s.ex[j][i], s.ey[j][i]
            q, r = s.scale[j][i], t.scale[j][i]
            x, y = s.px[j][i] * r, s.py[j][i] * r
            a, c = t.px[j][i] * q, t.py[j][i] * q
            dx, dy = nx * (a - x + q * r * ex), ny * (c - y + q * r * ey)
            b8 = 8 * s.bz0 + 2 * (b + new_b) + s.bz[j - 1][i] + t.bz[j - 1][i] + s.bz[j][i - 1] + t.bz[j][i - 1]
            g = DEN * min(nx, ny) * b8
            if 16 * MASS * dx != -g * (c + y) or 16 * MASS * dy != g * (a + x):
                raise ValueError("Lorentz equation mismatch")
            if dx * (a + x) + dy * (c + y):
                raise ValueError("nonzero magnetic work")
            bent += int(bool(dx or dy))
            sx, sy = _returns(s.circuit, fx, fy, i, j)
            u, v = fx[j][i], fy[j][i]
            if t.neg[j][i] != s.neg[j][i] - u - v + fx[j][i - 1] + fy[j - 1][i]:
                raise ValueError("arrival mismatch")
            if t.ex[j][i] != ex + new_b - t.bz[j - 1][i] + u + sx or t.ey[j][i] != ey + t.bz[j][i - 1] - new_b + v + sy:
                raise ValueError("Ampere mismatch")
            ax, ay = ex + t.ex[j][i], ey + t.ey[j][i]
            flux += Fraction(ax * (MASS * u * r - nx * t.px[j][i]) + ay * (MASS * v * r - ny * t.py[j][i]), r)
            work += MASS * (ax * sx + ay * sy)
    audit = EnergyAudit(shadow_energy(s), shadow_energy(t), faraday, flux, work, capped, bent)
    if audit.delta != faraday + flux + work:
        raise ValueError("shadow balance mismatch")
    return audit
