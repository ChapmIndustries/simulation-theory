"""Periodic integer Yee lattice. See docs/contracts/CONTRACT_LatticeEM3D_v0.1.md.

The scalar transition defines the law. All stored grids use [z][y][x].
An independent optional array path below advances six vacuum fields only.
"""

from __future__ import annotations

import hashlib
import struct
from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING

from simtheory.contracts.lattice_em import DEN, THRESHOLD, round_half_even_div

if TYPE_CHECKING:
    import numpy as np
    from numpy.typing import NDArray

    Arrays = tuple[NDArray[np.int64], ...]

RULESET_LATTICE_EM_3D = 0x454D0008
RULESET_EDGE_CURL_3D = 0x454D0009
LAWS_3D = (RULESET_LATTICE_EM_3D, RULESET_EDGE_CURL_3D)
ROOT_PERSON = b"st-em3d-root"
_LIMIT = 1 << 63
# Extend the old tie order, including where a thin periodic box aliases endpoints.
DIRS = ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
Cube = list[list[list[int]]]
Vector = tuple[int, int, int]


def _shape(w: int, h: int, d: int) -> None:
    if any(type(n) is not int or n >= _LIMIT for n in (w, h, d)) or min(w, h) < 3 or d < 1:
        raise ValueError("expected width and height >= 3, depth >= 1, below 2^63")


def _zeros(w: int, h: int, d: int) -> Cube:
    return [[[0] * w for _ in range(h)] for _ in range(d)]


def _check_law(ruleset: int) -> None:
    if type(ruleset) is not int or ruleset not in LAWS_3D:
        raise ValueError("unknown EM3D ruleset")


@dataclass
class EMState3D:
    width: int
    height: int
    depth: int
    tick: int
    ex: Cube
    ey: Cube
    ez: Cube
    bx: Cube
    by: Cube
    bz: Cube
    pos: Cube
    neg: Cube
    ruleset: int = RULESET_LATTICE_EM_3D

    @classmethod
    def vacuum(cls, width: int, height: int, depth: int, ruleset: int = RULESET_LATTICE_EM_3D) -> EMState3D:
        _check_law(ruleset)
        _shape(width, height, depth)
        def zero() -> Cube:
            return _zeros(width, height, depth)

        return cls(width, height, depth, 0, zero(), zero(), zero(), zero(), zero(), zero(), zero(), zero(), ruleset)

    def grids(self) -> tuple[Cube, ...]:
        return self.ex, self.ey, self.ez, self.bx, self.by, self.bz, self.pos, self.neg

    def validate(self) -> None:
        """Check the entire canonical domain, including exact Python types."""
        if type(self) is not EMState3D or vars(self).keys() != EMState3D.__dataclass_fields__.keys():
            raise ValueError("expected plain EMState3D fields")
        w, h, d = self.width, self.height, self.depth
        _shape(w, h, d)
        _check_law(self.ruleset)
        if type(self.tick) is not int or not 0 <= self.tick < _LIMIT:
            raise ValueError("invalid EM3D header")
        for i, grid in enumerate(self.grids()):
            if type(grid) is not list or len(grid) != d:
                raise ValueError("invalid grid depth")
            for plane in grid:
                if type(plane) is not list or len(plane) != h:
                    raise ValueError("invalid grid height")
                for row in plane:
                    if type(row) is not list or len(row) != w:
                        raise ValueError("invalid grid width")
                    for value in row:
                        if type(value) is not int:
                            raise TypeError("expected plain Python integers")
                        if not -_LIMIT <= value < _LIMIT:
                            raise OverflowError("grid value outside signed int64")
                        if i >= 6 and value < 0:
                            raise ValueError("negative token count")

    def copy(self) -> EMState3D:
        # Independent rows even if a caller built the predecessor using list repetition.
        def clone(g: Cube) -> Cube:
            return [[row[:] for row in plane] for plane in g]

        return EMState3D(self.width, self.height, self.depth, self.tick,
                         clone(self.ex), clone(self.ey), clone(self.ez), clone(self.bx), clone(self.by),
                         clone(self.bz), clone(self.pos), clone(self.neg), self.ruleset)

    def state_root(self) -> bytes:
        self.validate()
        h = hashlib.blake2b(digest_size=32, person=ROOT_PERSON)
        h.update(struct.pack("<5Q", self.ruleset, self.width, self.height, self.depth, self.tick))
        pack = struct.Struct(f"<{self.width}q").pack
        for grid in self.grids():
            for plane in grid:
                for row in plane:
                    h.update(pack(*row))
        return h.digest()

    def _sites(self) -> Iterator[Vector]:
        for z in range(self.depth):
            for y in range(self.height):
                for x in range(self.width):
                    yield x, y, z

    def divergence(self, x: int, y: int, z: int) -> int:
        return (self.ex[z][y][x] - self.ex[z][y][x - 1]
                + self.ey[z][y][x] - self.ey[z][y - 1][x]
                + self.ez[z][y][x] - self.ez[z - 1][y][x])

    def gauss_residuals(self) -> Cube:
        out = _zeros(self.width, self.height, self.depth)
        for x, y, z in self._sites():
            out[z][y][x] = self.divergence(x, y, z) - self.pos[z][y][x] + self.neg[z][y][x]
        return out

    def magnetic_divergence(self) -> Cube:
        """Forward divergence of the stored faces, including any initial defects."""
        out = _zeros(self.width, self.height, self.depth)
        for x, y, z in self._sites():
            out[z][y][x] = (
                self.bx[z][y][(x + 1) % self.width] - self.bx[z][y][x]
                + self.by[z][(y + 1) % self.height][x] - self.by[z][y][x]
                + self.bz[(z + 1) % self.depth][y][x] - self.bz[z][y][x]
            )
        return out

    def token_totals(self) -> tuple[int, int]:
        def count(g: Cube) -> int:
            return sum(sum(row) for plane in g for row in plane)

        return count(self.pos), count(self.neg)

    def energy2(self) -> int:
        """Instantaneous field sum. The staggered energy uses two time levels."""
        return sum((1 if i < 3 else DEN) * v * v for i, g in enumerate(self.grids()[:6])
                   for p in g for row in p for v in row)

    def curl_e(self, x: int, y: int, z: int, *, quantize: bool = False) -> Vector:
        """Forward curl of E, or of the shared integer edge flux when requested."""
        def edge(value: int) -> int:
            return round_half_even_div(value, DEN) if quantize else value

        r, u, f = (x + 1) % self.width, (y + 1) % self.height, (z + 1) % self.depth
        a, b, c = self.ex, self.ey, self.ez
        ex, ey, ez = edge(a[z][y][x]), edge(b[z][y][x]), edge(c[z][y][x])
        return (edge(c[z][u][x]) - ez - edge(b[f][y][x]) + ey,
                edge(a[f][y][x]) - ex - edge(c[z][y][r]) + ez,
                edge(b[z][y][r]) - ey - edge(a[z][u][x]) + ex)

    def curl_b(self, x: int, y: int, z: int) -> Vector:
        """Backward curl on links. A negative index here wraps periodically."""
        a, b, c = self.bx, self.by, self.bz
        return (c[z][y][x] - c[z][y - 1][x] - b[z][y][x] + b[z - 1][y][x],
                a[z][y][x] - a[z - 1][y][x] - c[z][y][x] + c[z][y][x - 1],
                b[z][y][x] - b[z][y][x - 1] - a[z][y][x] + a[z][y - 1][x])

    def outward(self, x: int, y: int, z: int) -> tuple[int, ...]:
        return (self.ex[z][y][x], self.ey[z][y][x], -self.ex[z][y][x - 1],
                -self.ey[z][y - 1][x], self.ez[z][y][x], -self.ez[z - 1][y][x])

    def moves(self) -> Iterator[tuple[int, int, int, int, int]]:
        """Yield (x,y,z,direction,sign) grants exclusively from the old state."""
        for x, y, z in self._sites():
            if not (self.pos[z][y][x] or self.neg[z][y][x]):
                continue
            scores = self.outward(x, y, z)
            if self.pos[z][y][x] and max(scores) >= THRESHOLD:
                yield x, y, z, scores.index(max(scores)), 1
            if self.neg[z][y][x] and min(scores) <= -THRESHOLD:
                yield x, y, z, scores.index(min(scores)), -1

    def step(self) -> EMState3D:
        """Synchronous transition. Only final stored values must fit int64."""
        self.validate()
        if self.tick == _LIMIT - 1:
            raise OverflowError("tick outside signed int64")
        s = self.copy()
        fields = s.ex, s.ey, s.ez
        faces = s.bx, s.by, s.bz
        edge_law = self.ruleset == RULESET_EDGE_CURL_3D
        for x, y, z in self._sites():
            for b, curl in zip(faces, self.curl_e(x, y, z, quantize=edge_law), strict=True):
                if edge_law:
                    b[z][y][x] -= curl
                else:
                    b[z][y][x] -= round_half_even_div(curl, DEN)
        # Scatter the exact -J onto the fresh links. No grant reads arrivals or new E.
        for x, y, z, direction, sign in self.moves():
            dx, dy, dz = DIRS[direction]
            tx, ty, tz = (x + dx) % self.width, (y + dy) % self.height, (z + dz) % self.depth
            grid = s.pos if sign > 0 else s.neg
            grid[z][y][x] -= 1
            grid[tz][ty][tx] += 1
            axis = (0, 1, 0, 1, 2, 2)[direction]
            if dx + dy + dz > 0:
                fields[axis][z][y][x] -= sign
            else:
                fields[axis][tz][ty][tx] += sign
        for x, y, z in self._sites():
            for e, curl in zip(fields, s.curl_b(x, y, z), strict=True):
                e[z][y][x] += curl
        s.tick += 1
        s.validate()
        return s


def _array_curl(v: Arrays, forward: bool) -> Arrays:
    """Periodic incidence with array axes z,y,x and vector components x,y,z."""
    import numpy as np

    def diff(i: int, j: int) -> NDArray[np.int64]:
        a = v[i]
        axis = 2 - j
        if forward:
            return np.roll(a, -1, axis) - a
        return a - np.roll(a, 1, axis)

    return tuple(diff((i + 2) % 3, (i + 1) % 3) - diff((i + 1) % 3, (i + 2) % 3)
                 for i in range(3))


def step_vacuum_arrays(fields: Arrays, ruleset: int = RULESET_LATTICE_EM_3D) -> Arrays:
    """Advance (Ex,Ey,Ez,Bx,By,Bz) without tokens. Caller keeps the clock.

    M <= 2^59 bounds curl by 4M, B' by 2M, E' by 9M. Outside
    this fast range use Python integers and checked conversions, never clip.
    """
    import numpy as np

    _check_law(ruleset)
    if len(fields) != 6 or any(type(a) is not np.ndarray or a.dtype != np.int64 or a.ndim != 3 for a in fields):
        raise TypeError("expected six int64 arrays with axes z,y,x")
    _shape(*fields[0].shape[::-1])
    if any(a.shape != fields[0].shape for a in fields):
        raise ValueError("mismatched array shapes")
    wide = any(int(a.max()) > 1 << 59 or int(a.min()) < -(1 << 59) for a in fields)
    if wide:
        fields = tuple(a.astype(object) for a in fields)
    def quarter(values: Arrays) -> Arrays:
        # Floor quotient parity resolves the tie for either sign.
        return tuple((c + 1 + ((c >> 2) & 1)) >> 2 for c in values)

    if ruleset == RULESET_EDGE_CURL_3D:
        increments = _array_curl(quarter(fields[:3]), True)
    else:
        increments = quarter(_array_curl(fields[:3], True))
    faces = tuple(b - c for b, c in zip(fields[3:], increments, strict=True))
    edges = tuple(e + c for e, c in zip(fields[:3], _array_curl(faces, False), strict=True))
    result = edges + faces
    if wide:
        return tuple(a.astype(np.int64) for a in result)
    return result
