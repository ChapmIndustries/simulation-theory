"""Experimental RM-3 subcycles with unchanged v0.2 potential and impulses."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import blake2b
from math import lcm

from simtheory.contracts import reactive_bend as b

RULESET = 0x434D0003
BASE = lcm(*b.MASS)
Vecs = tuple[b.Vector, ...]


def vector(x: int, y: int, z: int) -> b.Vector:
    return x, y, z


def scale(rows: Vecs, factor: int) -> Vecs:
    return tuple((factor * x, factor * y, factor * z) for x, y, z in rows)


def drift(r: Vecs, species: tuple[int, ...], n: int) -> Vecs:
    shifts = tuple(vector(*(b.nearest(c, 2 * n * n * b.MASS[e]) for c in v)) for v, e in zip(r, species, strict=True))
    if any(b.dot(d, d) > b.Q**2 for d in shifts):
        raise ValueError("excess drift")
    return shifts


def wrap(x: Vecs, d: Vecs, box: int, sign: int) -> Vecs:
    return tuple((a % box, c % box, z % box) for a, c, z in b.plus(x, d, sign))


def bound8(delta: int, d: Vecs, j: Vecs, k: Vecs) -> int:
    """A posteriori numerator of the increment bound, denominator 8U."""
    residual = 4 * delta
    norm = 0
    for shift, u, v in zip(d, j, k, strict=True):
        for x, a, c in zip(shift, u, v, strict=True):
            residual += x * (a + c)
            norm += abs(a + c)
    return 2 * abs(residual) + norm


@dataclass(frozen=True)
class Subcycle:
    """The validated frame stores R, never p in original units."""

    n: int
    frame: b.State

    def __post_init__(self) -> None:
        if type(self.n) is not int or not 1 <= self.n < 2**63 or type(self.frame) is not b.State:
            raise ValueError("invalid subcycle")

    @classmethod
    def start(cls, s: b.State, n: int, rotation: int = 0) -> Subcycle:
        if type(n) is not int or not 1 <= n < 2**63 or s.tick != 0:
            raise ValueError("invalid genesis")
        if type(rotation) is not int or not 0 <= rotation < len(s.x) or (rotation and len(set(s.species)) != 1):
            raise ValueError("invalid rotation")
        j = s.forces().kick
        v = b.plus(scale(s.p, 2), j)
        v = v[rotation:] + v[:rotation]
        r = b.plus(scale(v, n), j, -1)
        return cls(n, b.State(s.box, s.species, s.x, r))

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-chem-sub")
        h.update(RULESET.to_bytes(8, "little"))
        h.update(self.n.to_bytes(8, "little"))
        h.update(self.frame.root())
        return h.hexdigest()

    @property
    def factor(self) -> int:
        return 16 * self.n**2 * BASE

    def numerator(self, f: b.Evaluation, sync: bool = False) -> int:
        """Integer energy numerator at denominator factor*U."""
        p = self.frame.p
        u = b.plus(p, f.kick)
        v, w = (u, u) if sync else (p, b.plus(u, f.kick))
        return int(
            self.factor * f.potential
            + sum((BASE // b.MASS[e]) * b.dot(a, c) for e, a, c in zip(self.frame.species, v, w, strict=True))
        )

    def energy(self, sync: bool = False) -> Fraction:
        return Fraction(self.numerator(self.frame.forces(), sync), self.factor * b.U)

    def _advance(self, f: b.Evaluation) -> tuple[Subcycle, Vecs]:
        s = self.frame
        r = b.plus(s.p, scale(f.kick, 2))
        d = drift(r, s.species, self.n)
        x = wrap(s.x, d, s.box, 1)
        return Subcycle(self.n, b.State(s.box, s.species, x, r, s.tick + 1)), d

    def step(self) -> Subcycle:
        return self._advance(self.frame.forces())[0]

    def unstep(self) -> Subcycle:
        s = self.frame
        x = wrap(s.x, drift(s.p, s.species, self.n), s.box, -1)
        j = b.local_evaluation(s.box, s.species, x).kick
        return Subcycle(self.n, b.State(s.box, s.species, x, b.plus(s.p, scale(j, 2), -1), s.tick - 1))

    def original(self) -> b.State:
        s = self.frame
        if self.n != 1 or any(x % 2 for row in s.p for x in row):
            raise ValueError("cannot project")
        p = tuple((x // 2, y // 2, z // 2) for x, y, z in s.p)
        return b.State(s.box, s.species, s.x, p, s.tick)


def apply_block(s: Subcycle, ticks: int, reference: int | Fraction, band: int | Fraction) -> Subcycle:
    if (
        type(ticks) is not int
        or ticks < 0
        or type(reference) not in (int, Fraction)
        or type(band) not in (int, Fraction)
        or band < 0
    ):
        raise ValueError("invalid audit")
    initial = s.frame
    for i in range(ticks + 1):
        if initial.species != s.frame.species or initial.momentum() != s.frame.momentum():
            raise ValueError("identity failure")
        if abs(s.energy() - reference) > band:
            raise ValueError("energy band")
        if i < ticks:
            s = s.step()
    return s
