"""Independent scalar oracle for CONTRACT_LatticeEM3D_v0.1 only.

The interface is private to this oracle. Grids are ordinary [z][y][x]
lists. No imports from the simulator, even for serialization or rounding.
"""

from __future__ import annotations

import hashlib
import struct
from dataclasses import dataclass
from itertools import product

Grid = list[list[list[int]]]
Point = tuple[int, int, int]
LIMIT = 1 << 63
LAW = 0x454D0008


@dataclass(frozen=True, slots=True)
class Box:
    width: int
    height: int
    depth: int
    tick: int
    grids: tuple[Grid, ...]
    ruleset: int = LAW

    def check(self) -> None:
        for value, minimum in zip(
            (self.width, self.height, self.depth, self.tick, self.ruleset),
            (3, 3, 1, 0, LAW),
            strict=True,
        ):
            if type(value) is not int or not minimum <= value < LIMIT:
                raise ValueError("bad header")
        if self.ruleset != LAW or type(self.grids) is not tuple or len(self.grids) != 8:
            raise ValueError("bad layout")
        for number, grid in enumerate(self.grids):
            if type(grid) is not list or len(grid) != self.depth:
                raise ValueError("bad depth")
            for plane in grid:
                if type(plane) is not list or len(plane) != self.height:
                    raise ValueError("bad height")
                for row in plane:
                    if type(row) is not list or len(row) != self.width:
                        raise ValueError("bad width")
                    for value in row:
                        if (
                            type(value) is not int
                            or not (-LIMIT if number < 6 else 0) <= value < LIMIT
                        ):
                            raise ValueError("bad grid word")

    def encode(self) -> bytes:
        self.check()
        data = bytearray(
            struct.pack(
                "<5Q", self.ruleset, self.width, self.height, self.depth, self.tick
            )
        )
        for grid in self.grids:
            for plane in grid:
                for row in plane:
                    for value in row:
                        data.extend(value.to_bytes(8, "little", signed=True))
        return bytes(data)

    def root(self) -> bytes:
        return hashlib.blake2b(
            self.encode(), digest_size=32, person=b"st-em3d-root"
        ).digest()


def _quarter(c: int) -> int:
    # Nearest multiple of four by magnitude, signed only after tie handling.
    whole, rest = divmod(abs(c), 4)
    up = rest == 3 or (rest == 2 and whole % 2 == 1)
    return (whole + int(up)) * (-1 if c < 0 else 1)


def advance(old: Box) -> Box:
    """Accumulate the four boundary edges of each oriented face and its transpose."""
    old.check()
    w, h, d = old.width, old.height, old.depth
    new = tuple([[row.copy() for row in plane] for plane in grid] for grid in old.grids)

    def shift(p: Point, axis: int, step: int = 1) -> Point:
        x, y, z = p
        return (
            (x + step * (axis == 0)) % w,
            (y + step * (axis == 1)) % h,
            (z + step * (axis == 2)) % d,
        )

    def read(i: int, p: Point) -> int:
        x, y, z = p
        return old.grids[i][z][y][x]

    def add(i: int, p: Point, amount: int) -> None:
        x, y, z = p
        new[i][z][y][x] += amount

    for p in product(range(w), range(h), range(d)):
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            edges = ((j, p, 1), (k, shift(p, j), 1), (j, shift(p, k), -1), (k, p, -1))
            circulation = sum(sign * read(a, q) for a, q, sign in edges)
            delta = -_quarter(circulation)
            add(3 + i, p, delta)
            # A face supplies one term to each incident edge in the adjoint.
            for a, q, sign in edges:
                add(a, q, sign * (read(3 + i, p) + delta))

        for species, charge in ((6, 1), (7, -1)):
            if not read(species, p):
                continue
            best = 1
            choice: tuple[int, int, Point] | None = None
            for a, direction in ((0, 1), (1, 1), (0, -1), (1, -1), (2, 1), (2, -1)):
                base = p if direction > 0 else shift(p, a, -1)
                score = charge * direction * read(a, base)
                if score > best:
                    choice = a, direction, base
                    best = score
            if choice is not None:
                a, direction, base = choice
                add(species, p, -1)
                add(species, shift(p, a, direction), 1)
                add(a, base, -charge * direction)

    successor = Box(w, h, d, old.tick + 1, new)
    successor.check()
    return successor
