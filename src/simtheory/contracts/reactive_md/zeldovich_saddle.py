"""ZELDOVICH_SADDLE (21). Law 15 plus a reversible, two-edge N-O-O barrier.

See runs/2026-12-31_rm31_REGISTRATION.md. The Q32 distances and Q40 energy
and slope use the same conventions as nitrogen. The block machinery from
carbon accepts a custom frame, mass vector, domain and receipt type. Its
common denominator includes all H/O/N masses, with no change in units.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, nitrogen as air

LAW, RULESET, DOMAIN = 21, 0x434D0014, b"st-chem-v20"
F, Q = air.F, air.Q
HEIGHT = b.nearest(11 * F, 20)


def _mul(x: int, y: int) -> int:
    return b.nearest(x * y, F)


def _barrier(r: int, s: int, height: int = HEIGHT) -> tuple[int, int, int]:
    """Q40 energy, d/dr_NO, d/ds_OO, for one N-O-O path."""
    if not 3 * Q // 2 < r < 2 * Q or s >= 2 * Q:
        return 0, 0, 0
    u = (4 * r - 7 * Q) << 8
    a = F - _mul(u, u)
    a2 = _mul(a, a)
    v = _mul(height, _mul(a2, a))
    dr = _mul(height, -24 * _mul(u, a2))
    if s <= 3 * Q // 2:
        return v, dr, 0
    t = (2 * s - 3 * Q) << 8
    # Evaluate the small tail directly to avoid cancellation near the cutoff.
    x = min(t, F - t)
    x2 = _mul(x, x)
    tail = _mul(_mul(x2, x), 10 * F - 15 * x + 6 * x2)
    w = F - tail if t <= F // 2 else tail
    dw = -60 * _mul(x2, _mul(F - x, F - x))
    return _mul(v, w), _mul(dr, w), _mul(v, dw)


def _evaluate(
    sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int], height: int = HEIGHT,
) -> b.Evaluation:
    base = air._evaluate(sp, edges, owners)
    # Index by the central O. Its home cell owns the path energy. Every
    # endpoint has both edges within 4 Å, inside nitrogen's 7 Å halo.
    arms: dict[int, list[b.Edge]] = {}
    oo: list[b.Edge] = []
    for i, j in edges:
        if sp[i] == sp[j] == b.O:
            oo.append((i, j))
        elif (sp[i], sp[j]) in ((air.N, b.O), (b.O, air.N)):
            arms.setdefault(i if sp[i] == b.O else j, []).append((i, j))
    if not arms or not oo:
        return base
    kicks = [list(p) for p in base.kick]
    energy = 0
    for pair in oo:
        s = isqrt(b.dot(edges[pair], edges[pair]))
        for center in pair:
            for arm in arms.get(center, []):
                r = isqrt(b.dot(edges[arm], edges[arm]))
                v, dr, ds = _barrier(r, s, height)
                if center in owners:
                    energy += v
                for edge, radius, slope in ((arm, r, dr), (pair, s, ds)):
                    if slope:
                        i, j = edge
                        for k, d in enumerate(edges[edge]):
                            z = b.nearest(-slope * d, radius << 12)
                            kicks[i][k] += z
                            kicks[j][k] -= z
    return b.Evaluation(base.potential + (energy << 19), tuple(sub.vector(*p) for p in kicks), base.bonds)


@dataclass(frozen=True, slots=True)
class Frame(carbon.Frame):
    masses: ClassVar[tuple[int, ...]] = air.MASS
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def forces(self) -> b.Evaluation:
        return air._local(self.species, self.x, self.box, _evaluate)

    def flip(self) -> Frame:
        """Negate centered p+J. The caller supplies the clock origin."""
        p = sub.scale(b.plus(self.p, sub.scale(self.forces().kick, 2)), -1)
        return Frame(self.box, self.species, self.x, p, self.tick)


@dataclass(frozen=True, slots=True)
class Boundary(carbon.Boundary):
    frame_type: ClassVar[type[carbon.Frame]] = Frame


@dataclass(frozen=True, slots=True)
class Receipt(carbon.CarbonReceipt):
    domain: ClassVar[bytes] = DOMAIN
    ruleset: ClassVar[int] = RULESET
    boundary_type: ClassVar[type[carbon.Boundary]] = Boundary


@dataclass(frozen=True, slots=True)
class SaddleLaw(carbon.CarbonLaw):
    ID = LAW
    RULESET = RULESET
    DOMAIN = DOMAIN
    State: ClassVar[type[carbon.Boundary]] = Boundary
    Receipt: ClassVar[type[carbon.CarbonReceipt]] = Receipt
    FrameType: ClassVar[type[carbon.Frame]] = Frame

    @staticmethod
    def potential(species: air.Species, edges: dict[b.Edge, b.Vector]) -> int:
        if type(species) is not tuple or any(type(s) is not int or not 0 <= s < len(air.MASS) for s in species):
            raise ValueError("H/O/N species")
        return _evaluate(species, edges, set(range(len(species)))).potential


ZELDOVICH_SADDLE = SaddleLaw()
