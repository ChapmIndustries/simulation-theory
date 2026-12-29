"""ReactiveMD draft 0.5. Local H–O–H correction to the unchanged 0.2 law."""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from functools import cache
from hashlib import blake2b
from itertools import combinations
from math import isqrt
from typing import cast

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_bend import H, O, Q, S, U, Edge, Evaluation, Vector

RULESET = 0x434D0005
Species = tuple[int, ...]
Graph = dict[Edge, Vector]
Star = dict[int, Vector]  # all neighbours of O, vectors pointing outwards
R = (95785 * Q) ** 2 // 100000**2
C = -(25038 * S // 100000)
SIN = isqrt(S**2 - C**2)
D = b.nearest(100872 * S, 10000)


def _force_constant(milli_aj: int) -> int:
    # 1 aJ = 10^10 / 1602176634 eV. Distances in Å, angle in radians.
    return b.nearest(milli_aj * 10**7 * S, 1602176634)


KRR = _force_constant(8460)
K12 = _force_constant(-103)
KTT = _force_constant(703)
KRT = _force_constant(258)


@cache
def reference_jet() -> tuple[int, int, int]:
    """Unswitched OH Hermite value and first two r derivatives at r*=0.95785."""
    k, t = divmod(95785 * 200, 100000)
    v, dv, a, da = b.table(1)[k]
    w, dw, f, df = b.table(1)[k + 1]
    y, dy, z, dz = v - a, dv - da, w - f, dw - df
    p = 2 * (y - z) + dy + dz
    q = 3 * (z - y) - 2 * dy - dz
    m = 100000
    return (
        b.nearest(y*m**3 + dy*t*m**2 + q*t**2*m + p*t**3, m**3),
        b.nearest(200 * (dy*m**2 + 2*q*t*m + 3*p*t**2), m**2),
        b.nearest(40000 * (2*q*m + 6*p*t), m),
    )


def _stretch(a: Vector) -> int:
    dr = isqrt(b.dot(a, a) << 128) - b.nearest(95785*S, 100000)
    # x = dr / (1 + (dr / 0.24)^2), bounded by 0.12 Å.
    return b.nearest(dr*36*S**2, 36*S**2 + 625*dr**2)


def _pair(a: Vector, c: Vector, wa: int, wc: int, rest: int) -> int:
    """One unordered arm pair. Subtract its old angle only as the new term enters."""
    x, y = _stretch(a), _stretch(c)
    cosine = 4*R*b.dot(a, c)*S // ((b.dot(a, a) + R) * (b.dot(c, c) + R))
    z = b.nearest((C - cosine)*S, SIN)
    v, slope, curvature = reference_jet()
    # Twice the local correction, scaled by S^3, before switches.
    g = (-D - 2*v)*2*S**2 - 2*slope*(x + y)*S
    g += (KRR - curvature)*(x*x + y*y) + 2*K12*x*y
    g += KTT*z*z + 2*KRT*(x + y)*z
    new = b.nearest(g * wa * wc * rest * U, 2*S**6)
    old = b.nearest(b.angle(a, c, wa, wc) * rest, S)
    return new - old


def star_energy(species: Species, star: Star) -> int:
    """Correction on one oxygen. All other incident edges gate excess coordination."""
    weights: dict[int, int] = {}
    for i, a in star.items():
        _, _, w, _ = b.radial(O + species[i], b.dot(a, a))
        if w:
            weights[i] = w
    arms = sorted(i for i in weights if species[i] == H)
    energy = 0
    for i, j in combinations(arms, 2):
        rest = S
        for k in sorted(weights):
            if k != i and k != j:
                rest = rest * (S - weights[k]) // S
                if not rest:
                    break
        if rest:
            energy += _pair(star[i], star[j], weights[i], weights[j], rest)
    return energy


def _stars(species: Species, edges: Graph) -> dict[int, Star]:
    stars: dict[int, Star] = {}
    for (i, j), (x, y, z) in edges.items():
        if species[i] == O:
            stars.setdefault(i, {})[j] = (-x, -y, -z)
        if species[j] == O:
            stars.setdefault(j, {})[i] = (x, y, z)
    return stars


def potential(species: Species, edges: Graph) -> int:
    """Total integer potential on the independent oriented-edge graph."""
    return b.potential(species, edges) + sum(
        star_energy(species, star) for star in _stars(species, edges).values()
    )


def local_evaluation(box: int, species: Species, x: tuple[Vector, ...]) -> Evaluation:
    """Superpose the old local evaluation and one-hop O-centred energy differences."""
    base = b.local_evaluation(box, species, x)
    impulses = [list(v) for v in base.kick]
    energy = base.potential
    for o, star in _stars(species, b.neighbours(box, x)).items():
        if sum(species[i] == H for i in star) < 2:
            continue
        energy += star_energy(species, star)
        for i, arm in star.items():
            for axis in range(3):
                samples: list[int] = []
                for sign in (-1, 1):
                    d = list(arm)
                    d[axis] += sign
                    shifted = {**star, i: (d[0], d[1], d[2])}
                    samples.append(star_energy(species, shifted))
                jolt = samples[0] - samples[1]
                impulses[i][axis] += jolt
                impulses[o][axis] -= jolt
    return Evaluation(energy, tuple((v[0], v[1], v[2]) for v in impulses), base.bonds)


@dataclass(frozen=True)
class State(b.State):
    """Same state and audit units as reactive_bend. Domain-separated rule and root."""

    def root(self) -> bytes:
        h = blake2b(digest_size=32, person=b"st-chem-water5")
        h.update(RULESET.to_bytes(8, "little"))
        h.update(super().root())
        return h.digest()

    def forces(self) -> Evaluation:
        return local_evaluation(self.box, self.species, self.x)

    def _advance(self, f: Evaluation) -> State:
        p = b.plus(self.p, f.kick)
        x = b.move(self.x, p, self.species, self.box, 1)
        return replace(self, x=x, p=p, tick=self.tick + 1)

    def step(self) -> State:
        return self._advance(self.forces())

    def unstep(self) -> State:
        x = b.move(self.x, self.p, self.species, self.box, -1)
        f = local_evaluation(self.box, self.species, x)
        return replace(self, x=x, p=b.plus(self.p, f.kick, -1), tick=self.tick - 1)


def apply_block(state: State, ticks: int, reference: int | Fraction, band: int | Fraction) -> State:
    """Enforce inherited exact endpoint audits, including genesis and interior ticks."""
    if type(state) is not State:
        raise TypeError("water5 state required")
    return cast(State, b.apply_block(state, ticks, reference, band))
