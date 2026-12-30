"""RM-20 case 5. Integer HOO + four mobile inert colliders.

Separate frame and denominator so earlier laws, species validation and
receipts keep exactly their old bytes. An Ar edge is never a chemical arm.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import blake2b

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import coordination as co

CASE = 5
SIDES = (32, 20, 14)
AR = 2
SPECIES = (b.H, b.O, b.O, AR, AR, AR, AR)
MASSES = tuple((*b.MASS, 40907)[s] for s in SPECIES)
DIAM = (6, 7, 7, 8, 8, 8, 8)
DEN = 1024 * b.U


def delta(a: b.Vector, c: b.Vector, box: int) -> b.Vector:
    return sub.vector(*((u-v+box//2) % box-box//2 for u, v in zip(a, c, strict=True)))


def near(i: int, d: b.Vector) -> bool:
    return bool(b.dot(d, d) <= (DIAM[i] * b.Q // 2 + 1)**2)


def repulsion(i: int, square: int) -> int:
    """16 (1 - r²/R²)_+^4 eV. Q59 projection of base, square and final energy."""
    t = max(0, b.U - b.nearest(square, 8 * DIAM[i]**2))
    u = b.nearest(t*t, b.U)
    return b.nearest(16*u*u, b.U)


def shifts(p: sub.Vecs) -> sub.Vecs:
    moved = tuple(sub.vector(*(b.nearest(a, 128*m) for a in v)) for v, m in zip(p, MASSES, strict=True))
    if any(b.dot(d, d) > b.Q**2 for d in moved):
        raise ValueError("excess drift")
    return moved


@dataclass(frozen=True, slots=True)
class Frame:
    box: int
    x: sub.Vecs
    p: sub.Vecs
    tick: int = 0

    @property
    def species(self) -> tuple[int, ...]:
        return SPECIES

    def __post_init__(self) -> None:
        if type(self.box) is not int or self.box not in tuple(a*b.Q for a in SIDES):
            raise ValueError("period")
        if type(self.tick) is not int or not 0 <= self.tick < 2**64:
            raise ValueError("tick")
        for rows, lo, hi in ((self.x, 0, self.box), (self.p, -(1 << 52)+1, 1 << 52)):
            if type(rows) is not tuple or len(rows) != len(SPECIES):
                raise ValueError("shape")
            for v in rows:
                if type(v) is not tuple or len(v) != 3 or any(type(t) is not int or not lo <= t < hi for t in v):
                    raise ValueError("invalid vector")

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-rm20-argon")
        h.update(bytes(self.species))
        for a in (self.box, self.tick, *MASSES):
            h.update(a.to_bytes(8, "little"))
        for vectors in (self.x, self.p):
            for row in vectors:
                for a in row:
                    h.update(a.to_bytes(8, "little", signed=True))
        return h.hexdigest()

    def momentum(self) -> b.Vector:
        return sub.vector(*(sum(v[k] for v in self.p) for k in range(3)))

    def reactive(self) -> b.Evaluation:
        return co.transfer_forces(b.State(self.box, SPECIES[:3], self.x[:3], self.p[:3], self.tick))

    def clear(self) -> bool:
        return all(not near(i, delta(self.x[i], r, self.box)) for r in self.x[3:] for i in range(3))

    def forces(self) -> b.Evaluation:
        # Three equal cells per axis, width >= 14/3 Å > all pair supports
        # plus the one-unit halo. The 27-cell neighbourhood is the box.
        base = self.reactive()
        kick = [list(v) for v in (*base.kick, *((b.ZERO,) * 4))]
        potential = base.potential
        for a in range(3, len(SPECIES)):
            for i in range(a):
                d = delta(self.x[i], self.x[a], self.box)
                if not near(i, d):
                    continue
                s = b.dot(d, d)
                potential += repulsion(i, s)
                for k, z in enumerate(d):
                    j = repulsion(i, s-2*z+1) - repulsion(i, s+2*z+1)
                    kick[i][k] += j
                    kick[a][k] -= j
        return b.Evaluation(potential, tuple(sub.vector(*v) for v in kick), base.bonds)

    def energy(self, f: b.Evaluation | None = None) -> Fraction:
        """Cross kinetic energy plus potential, including every Ar."""
        f = self.forces() if f is None else f
        after = b.plus(self.p, sub.scale(f.kick, 2))
        return Fraction(f.potential, b.U) + sum(
            Fraction(b.dot(v, w), DEN*m) for v, w, m in zip(self.p, after, MASSES, strict=True)
        )

    def internal(self) -> Fraction:
        """Synchronous HOO energy, excluding translation and external potential."""
        u = b.plus(self.p[:3], self.forces().kick[:3])
        total = sub.vector(*(sum(v[k] for v in u) for k in range(3)))
        kinetic = sum(Fraction(b.dot(v, v), DEN*m) for v, m in zip(u, MASSES[:3], strict=True))
        return Fraction(self.reactive().potential, b.U) + kinetic - Fraction(b.dot(total, total), DEN*sum(MASSES[:3]))

    def step(self) -> Frame:
        f = self.forces()
        p = b.plus(self.p, sub.scale(f.kick, 2))
        d = shifts(p)
        end = Frame(self.box, sub.wrap(self.x, d, self.box, 1), p, self.tick+1)
        g = end.forces()
        bound = sub.bound8(g.potential-f.potential, d, f.kick, g.kick)
        if end.momentum() != self.momentum() or abs(end.energy(g)-self.energy(f)) > Fraction(bound, 8*b.U):
            raise ArithmeticError("argon audit")
        return end

    def undo(self) -> Frame:
        x = sub.wrap(self.x, shifts(self.p), self.box, -1)
        j = Frame(self.box, x, self.p, self.tick-1).forces().kick
        return Frame(self.box, x, b.plus(self.p, sub.scale(j, 2), -1), self.tick-1)
