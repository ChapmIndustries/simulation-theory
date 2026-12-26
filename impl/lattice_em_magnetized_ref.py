"""Independent scalar LatticeEM 0x454D0004. Python 3.11+, standard library.

Built from CONTRACT_LatticeEM_v0.4. Coordinates in maps are (i,j).
Lists in the public state are [j][i]. Only diagnostics use Fraction.
step() proposes a new box. audit_block(old, new) raises ValueError on
failure and returns None on success. state_root() returns raw bytes.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import blake2b
from math import gcd
from struct import pack
from collections.abc import Iterator

M, D = 1 << 32, 4
RULESET = 0x454D0004
FREE, RETURN_Y, RETURN_XY = 0, 2, 3
LIMIT = 65536
HALF = 1 << 63
PLANES = ("ex", "ey", "bz", "pos", "neg", "px", "py", "scale")
Grid = list[list[int]]
Point = tuple[int, int]
Field = dict[Point, int]


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def _header(w: int, h: int, tick: int, guide: int, circuit: int) -> None:
    _require(all(type(v) is int for v in (w, h, tick, guide, circuit)), "header type")
    _require(3 <= w < HALF and 3 <= h < HALF, "dimensions")
    _require(0 <= tick < 2 * HALF, "tick")
    _require(-HALF <= guide < HALF, "guide")
    _require(circuit in (FREE, RETURN_Y, RETURN_XY), "circuit")


def _grid(w: int, h: int, value: int = 0) -> Grid:
    return [[value] * w for _ in range(h)]


def _nearest(n: int, d: int) -> int:
    # divmod gives the lower neighbour even for negative n.
    lo, remainder = divmod(n, d)
    return lo + int(2 * remainder > d or (2 * remainder == d and lo % 2 == 1))


@dataclass(frozen=True, slots=True)
class MagnetizedState:
    width: int
    height: int
    tick: int
    bz0: int
    circuit: int
    ex: Grid
    ey: Grid
    bz: Grid
    pos: Grid
    neg: Grid
    px: Grid
    py: Grid
    scale: Grid

    @classmethod
    def vacuum(cls, W: int, H: int, bz0: int = 0, circuit: int = FREE) -> MagnetizedState:
        _header(W, H, 0, bz0, circuit)
        return cls(W, H, 0, bz0, circuit,
                   *(_grid(W, H, int(name == "scale")) for name in PLANES))

    def sites(self) -> Iterator[Point]:
        for j in range(self.height):
            for i in range(self.width):
                yield i, j

    def weights(self, i: int, j: int) -> Point:
        n = self.pos[j][i]
        return min(n, self.pos[j][(i + 1) % self.width]), min(n, self.pos[(j + 1) % self.height][i])

    def curl(self, i: int, j: int) -> int:
        return (self.ey[j][(i + 1) % self.width] - self.ey[j][i]
                + self.ex[j][i] - self.ex[(j + 1) % self.height][i])

    def gauss(self, i: int, j: int) -> int:
        return (self.ex[j][i] - self.ex[j][i - 1] + self.ey[j][i] - self.ey[j - 1][i]
                + self.neg[j][i] - self.pos[j][i])

    def validate(self) -> None:
        _header(self.width, self.height, self.tick, self.bz0, self.circuit)
        for name in PLANES:
            plane = getattr(self, name)
            _require(type(plane) is list and len(plane) == self.height, name + " height")
            for row in plane:
                _require(type(row) is list and len(row) == self.width, name + " width")
                _require(all(type(n) is int for n in row), name + " type")
                if name in ("px", "py", "scale"):
                    _require(all(n.bit_length() <= LIMIT for n in row), name + " bits")
                else:
                    _require(all(-HALF <= n < HALF for n in row), name + " int64")
        for i, j in self.sites():
            _require(0 <= self.pos[j][i] <= M and self.neg[j][i] >= 0, "count")
            x, y, q = self.px[j][i], self.py[j][i], self.scale[j][i]
            _require(q > 0 and gcd(x, y, q) == 1, "nonprimitive momentum")
            a, b = self.weights(i, j)
            _require((a != 0 or x == 0) and (b != 0 or y == 0), "closed link momentum")

    def state_root(self) -> bytes:
        self.validate()
        digest = blake2b(digest_size=32, person=b"st-em-root")
        digest.update(pack("<4QqQ", RULESET, self.width, self.height,
                           self.tick, self.bz0, self.circuit))
        for index, name in enumerate(PLANES):
            for row in getattr(self, name):
                if index < 5:
                    digest.update(pack(f"<{self.width}q", *row))
                else:
                    for n in row:
                        size = (n.bit_length() + 7) // 8
                        digest.update(pack("<BI", int(n < 0), size))
                        digest.update(abs(n).to_bytes(size, "little"))
        return digest.digest()

    def step(self) -> MagnetizedState:
        self.validate()
        nxt = MagnetizedState(self.width, self.height, self.tick + 1, self.bz0, self.circuit,
                              *(_grid(self.width, self.height) for _ in PLANES))
        for i, j in self.sites():
            nxt.pos[j][i] = self.pos[j][i]
            nxt.bz[j][i] = self.bz[j][i] - _nearest(self.curl(i, j), D)
        for i, j in self.sites():
            nxt.px[j][i], nxt.py[j][i], nxt.scale[j][i] = _solve(
                *self.weights(i, j), _sample(self, nxt, i, j),
                self.ex[j][i], self.ey[j][i], self.px[j][i], self.py[j][i], self.scale[j][i])
        for i, j, ex, ey, neg in _balance(self, nxt):
            nxt.ex[j][i], nxt.ey[j][i], nxt.neg[j][i] = ex, ey, neg
        nxt.validate()
        return nxt


def _sample(s: MagnetizedState, t: MagnetizedState, i: int, j: int) -> int:
    return 8 * s.bz0 + sum(2 * b[j][i] + b[j - 1][i] + b[j][i - 1] for b in (s.bz, t.bz))


def _solve(nx: int, ny: int, b8: int, ex: int, ey: int,
           x: int, y: int, q: int) -> tuple[int, int, int]:
    if nx == 0 or ny == 0 or b8 == 0:
        # Translation by integer kicks preserves the primitive triple.
        return x - q * ex if nx else 0, y - q * ey if ny else 0, q

    # Solve directly for p' (not the midpoint). Cancel D and a common
    # coefficient first. The matrix rows are (a,k) and (-k,b).
    a, b, k = (16 * M // D) * nx, (16 * M // D) * ny, b8 * min(nx, ny)
    c = gcd(a, b, k)
    a, b, k = a // c, b // c, k // c
    right = a * (x - q * ex) - k * y
    up = b * (y - q * ey) + k * x
    xx, yy, den = b * right - k * up, k * right + a * up, q * (a * b + k * k)
    c = gcd(xx, yy, den)
    return xx // c, yy // c, den // c


def _grants(s: MagnetizedState, t: MagnetizedState) -> tuple[Field, Field]:
    """Key each signed flow by its tail. Only its actual donor writes it."""
    rx, ry = {}, {}
    for i, j in s.sites():
        nx, ny = s.weights(i, j)
        unit = M * t.scale[j][i]
        rx[i, j] = _nearest(nx * t.px[j][i], unit)
        ry[i, j] = _nearest(ny * t.py[j][i], unit)
    fx, fy = dict.fromkeys(rx, 0), dict.fromkeys(ry, 0)
    for here in s.sites():
        i, j = here
        left, down = ((i - 1) % s.width, j), (i, (j - 1) % s.height)
        purse = s.neg[j][i]
        for ledger, tail, sign, demand in ((fx, here, 1, rx[here]), (fy, here, 1, ry[here]),
                                           (fx, left, -1, -rx[left]), (fy, down, -1, -ry[down])):
            if demand > 0:
                amount = min(demand, purse)
                ledger[tail] = sign * amount
                purse -= amount
    return fx, fy


def _balance(s: MagnetizedState, t: MagnetizedState) -> Iterator[tuple[int, int, int, int, int]]:
    fx, fy = _grants(s, t)
    for i, j in s.sites():
        dx = fx[i, j] - fx[(i - 1) % s.width, j]
        dy = fy[i, j] - fy[i, (j - 1) % s.height]
        _require(s.circuit != RETURN_XY or dx == 0, "open x return")
        _require(s.circuit == FREE or dy == 0, "open y return")
        ex = s.ex[j][i] + t.bz[j][i] - t.bz[j - 1][i]
        ey = s.ey[j][i] + t.bz[j][i - 1] - t.bz[j][i]
        if s.circuit != RETURN_XY:
            ex += fx[i, j]
        if s.circuit == FREE:
            ey += fy[i, j]
        yield i, j, ex, ey, s.neg[j][i] - dx - dy


def audit_block(s: MagnetizedState, t: MagnetizedState) -> None:
    """Check a supplied transition, including the signed implicit equations."""
    s.validate()
    t.validate()
    _require((s.width, s.height, s.bz0, s.circuit, s.tick + 1)
             == (t.width, t.height, t.bz0, t.circuit, t.tick), "header transition")
    _require(s.pos == t.pos, "ions")
    for name in ("pos", "neg"):
        _require(sum(map(sum, getattr(s, name))) == sum(map(sum, getattr(t, name))), "totals")
    for i, j in s.sites():
        _require(s.gauss(i, j) == t.gauss(i, j), "Gauss")
        _require(t.bz[j][i] == s.bz[j][i] - _nearest(s.curl(i, j), D), "Faraday")
        nx, ny = s.weights(i, j)
        qr = s.scale[j][i] * t.scale[j][i]
        x, y = s.px[j][i] * t.scale[j][i], s.py[j][i] * t.scale[j][i]
        u, v = t.px[j][i] * s.scale[j][i], t.py[j][i] * s.scale[j][i]
        ax = nx * (u - x + qr * s.ex[j][i])
        ay = ny * (v - y + qr * s.ey[j][i])
        h = D * min(nx, ny) * _sample(s, t, i, j)
        _require(16 * M * ax == -h * (v + y) and 16 * M * ay == h * (u + x), "signed push")
        _require(ax * (u + x) + ay * (v + y) == 0, "magnetic work")
    for i, j, ex, ey, neg in _balance(s, t):
        _require((ex, ey, neg) == (t.ex[j][i], t.ey[j][i], t.neg[j][i]), "transport")
    _require(s.step().state_root() == t.state_root(), "root replay")


def shadow(s: MagnetizedState) -> Fraction:
    """Exact H. A diagnostic only. Summing unrelated denominators can be costly."""
    s.validate()
    total = Fraction(0)
    for i, j in s.sites():
        b, ex, ey = s.bz[j][i], s.ex[j][i], s.ey[j][i]
        total += M * (D * b * b + ex * ex + ey * ey - b * s.curl(i, j))
        nx, ny = s.weights(i, j)
        x, y, q = s.px[j][i], s.py[j][i], s.scale[j][i]
        total += Fraction(nx * x * (x - ex * q) + ny * y * (y - ey * q), q * q)
    return total


def defects(s: MagnetizedState, t: MagnetizedState) -> tuple[int, Fraction, int]:
    """Faraday rounding, grant error and return work for an audited block."""
    fx, fy = _grants(s, t)
    rounding = work = 0
    error = Fraction(0)
    for i, j in s.sites():
        b, c = s.bz[j][i], t.bz[j][i]
        rounding += M * (b + c) * (s.curl(i, j) + D * (c - b))
        nx, ny = s.weights(i, j)
        for n, p, e, f, returned in (
            (nx, t.px[j][i], s.ex[j][i] + t.ex[j][i], fx[i, j], s.circuit == RETURN_XY),
            (ny, t.py[j][i], s.ey[j][i] + t.ey[j][i], fy[i, j], s.circuit != FREE),
        ):
            error += e * (M * f - Fraction(n * p, t.scale[j][i]))
            if returned:
                work -= M * e * f
    return rounding, error, work
