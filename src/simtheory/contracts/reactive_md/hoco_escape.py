"""HOCO_ESCAPE (26). Local well offset and C–O(H) opening for RM-27g.

Only the additional term is evaluated here. The frozen law 20 energy,
angular derivatives and rounding are included intact. See the registration
in runs/2027-01-01_rm27g_REGISTRATION.md for the model and energy zero.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import hoco_path as hp
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md.carbon import (
    MASS, Boundary, CarbonLaw, CarbonReceipt, F, Frame, _mul,
)
from simtheory.contracts.reactive_md.hoco_saddle import HALO, HocoLaw, _corrected

ESCAPE_ID, ESCAPE_RULESET, ESCAPE_DOMAIN = 26, 0x434D0019, b"st-chem-v25"
_LIFT = b.nearest(19883395 * F, 10**8)
_RELEASE = b.nearest(15 * F, 100)
_FALL = ((142, 165), (192, 204), (100, 124))


def _escape(vectors: sub.Vecs, atoms: tuple[int, ...], kicks: list[list[int]]) -> int:
    """Extra Q40 radial energy. The three chain vectors unwrap the periodic motif."""
    u, v, w = vectors
    pos = (b.ZERO, u, v, sub.vector(*(v[k] + w[k] for k in range(3))))
    vec = tuple(sub.vector(*(pos[i][k] - pos[j][k] for k in range(3))) for i, j in hp._EDGES)
    lengths = tuple(isqrt(b.dot(d, d)) for d in vec)
    a, da = hp._rise(lengths[1] << 8, 138, 183)
    energy = _LIFT - _mul(_LIFT + _RELEASE, a)
    grad = [0, -_mul(_LIFT + _RELEASE, da), 0, 0, 0, 0]
    for j, length in enumerate(lengths):
        r = length << 8
        factor, slope = hp._rise(r, *hp._RISE[j])
        if j < 3 and factor == F:
            down, ds = hp._rise(r, *_FALL[j])
            factor, slope = F - down, -ds
        if not factor:
            return 0
        if factor != F or slope:
            grad = [_mul(g, factor) for g in grad]
            grad[j] += _mul(energy, slope)
            energy = _mul(energy, factor)
    for i, (head, tail) in enumerate(hp._EDGES):
        if grad[i]:
            for k in range(3):
                unit = b.nearest(vec[i][k] * F, lengths[i])
                pulse = b.nearest(-_mul(grad[i], unit), 4096)
                kicks[atoms[head]][k] += pulse
                kicks[atoms[tail]][k] -= pulse
    return energy


def _motif(vectors: sub.Vecs, atoms: tuple[int, ...], kicks: list[list[int]]) -> int:
    return hp._motif(vectors, atoms, kicks) + _escape(vectors, atoms, kicks)


def _evaluate(sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int]) -> b.Evaluation:
    return _corrected(sp, edges, owners, _motif)


@dataclass(frozen=True, slots=True)
class EscapeFrame(Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (ESCAPE_DOMAIN, ESCAPE_RULESET, ESCAPE_ID)

    def forces(self) -> b.Evaluation:
        return air._local(self.species, self.x, self.box, _evaluate, HALO)


@dataclass(frozen=True, slots=True)
class EscapeBoundary(Boundary):
    frame_type: ClassVar[type[Frame]] = EscapeFrame


@dataclass(frozen=True, slots=True)
class EscapeReceipt(CarbonReceipt):
    domain: ClassVar[bytes] = ESCAPE_DOMAIN
    ruleset: ClassVar[int] = ESCAPE_RULESET
    boundary_type: ClassVar[type[Boundary]] = EscapeBoundary


@dataclass(frozen=True, slots=True)
class EscapeLaw(CarbonLaw):
    ID = ESCAPE_ID
    RULESET = ESCAPE_RULESET
    DOMAIN = ESCAPE_DOMAIN
    State: ClassVar[type[Boundary]] = EscapeBoundary
    Receipt: ClassVar[type[CarbonReceipt]] = EscapeReceipt
    FrameType: ClassVar[type[Frame]] = EscapeFrame
    neighbours = staticmethod(HocoLaw.neighbours)

    @staticmethod
    def potential(species: air.Species, edges: dict[b.Edge, b.Vector]) -> int:
        if type(species) is not tuple or any(type(s) is not int or not 0 <= s < len(MASS) for s in species):
            raise ValueError("carbon species")
        return _evaluate(species, edges, set(range(len(species)))).potential


HOCO_ESCAPE = EscapeLaw()
