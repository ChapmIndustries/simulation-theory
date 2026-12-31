"""HOCO_SADDLE (19). CARBON (law 18) plus two local HOCO saddle patches.

Registration and calibration: runs/2026-12-31_rm27b_REGISTRATION.md.
Shared pair terms, frame encoding and block mechanics come from carbon.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isqrt
from collections.abc import Callable
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md.carbon import (
    CO,
    KINDS,
    MASS,
    Boundary,
    C,
    CarbonLaw,
    CarbonReceipt,
    F,
    Frame,
    Q,
    _evaluate,
    _mul,
)

SADDLE_ID, SADDLE_RULESET, SADDLE_DOMAIN = 19, 0x434D0012, b"st-chem-v18"

# Frozen static calibration, runs/2026-12-31_rm27b_REGISTRATION.md.
# Each row gives x0, A, b, kc, kd, kq, width, in units of 10^-8.
SADDLES = (
    (112942951, 212971580, 96742378, -55016935, 5170371, -86238199, -2534610, -13086757,
     0, 10978040, 5832130, 4876661, 9619872, 23009327, 16087725, -223959423, 38914740),
    (116518619, 120788115, 133120463, -92021102, 42386662, -3552561, 36891952, -112794179,
     -57536571, 71078893, -519462884, -42986026, -38958094, 4039702087, 33672663, -810407671, 36378085),
)
COEFFICIENTS = tuple(tuple(b.nearest(v * F, 10**8) for v in row) for row in SADDLES)
HALO = b.nearest(252 * Q, 100) + 1
_ANGLES = ((0, 1), (1, 2), (0, 2))
# (vectors, (C, terminal O, attached O, H), kicks) -> energy; kicks are updated in place.
Motif = Callable[[sub.Vecs, tuple[int, ...], list[list[int]]], int]
_FALL = ((150, 200), (150, 174), (130, 180))


def _window(x: int, edge: int, q: int) -> tuple[int, int]:
    # Exclude singular configurations, then taper inactive spectator bonds.
    if x <= F // 4:
        return 0, 0
    if x < F // 2:
        t = 4*x - F
        return _mul(_mul(t, t), 3*F - 2*t), b.nearest(6*t*(F-t), F//4)
    if edge == q:
        return F, 0
    lo, hi = (b.nearest(a * F, 100) for a in _FALL[edge])
    if x <= lo:
        return F, 0
    if x >= hi:
        return 0, 0
    t = b.nearest((x-lo)*F, hi-lo)
    return F - _mul(_mul(t, t), 3*F - 2*t), -b.nearest(6*t*(F-t), hi-lo)


def _patch(x: tuple[int, ...], q: int, a: tuple[int, ...]) -> tuple[int, list[int]]:
    delta = [v - t for v, t in zip(x, a[:6], strict=True)]
    width = a[-1]
    if abs(delta[q]) >= width:
        return 0, [0] * 6
    grad = list(a[7:13])
    e = a[6] + sum(_mul(g, d) for g, d in zip(grad, delta, strict=True))
    for j, k in zip((3, 4, q), a[13:16], strict=True):
        e += b.nearest(_mul(k, _mul(delta[j], delta[j])), 2)
        grad[j] += _mul(k, delta[j])
    z = b.nearest(delta[q]*F, width)
    y = F - _mul(z, z)
    du = b.nearest(-6*_mul(z, _mul(y, y))*F, width)
    for j in range(4):
        w, dw = _window(x[j], j, q) if j < 3 else (_mul(_mul(y, y), y), du)
        grad = [_mul(g, w) for g in grad]
        grad[j if j < 3 else q] += _mul(e, dw)
        e = _mul(e, w)
    return e, grad


def _chain(vectors: sub.Vecs, sites: tuple[b.Edge, ...], kicks: list[list[int]]) -> int:
    lengths = tuple(isqrt(b.dot(v, v)) for v in vectors)
    if min(lengths) <= Q//4 or lengths[0] >= 2*Q or lengths[2]*10 >= 18*Q:
        return 0
    unit = [[b.nearest(v*F, r) for v in d] for d, r in zip(vectors, lengths, strict=True)]
    x = tuple(r << 8 for r in lengths) + tuple(
        max(-F, min(F, b.nearest(b.dot(vectors[i], vectors[j])*F, lengths[i]*lengths[j]))) for i, j in _ANGLES
    )
    energy = 0
    for q, row in enumerate(COEFFICIENTS, 1):
        term, grad = _patch(x, q, row)
        energy += term
        for i, (head, tail) in enumerate(sites):
            for k in range(3):
                g = _mul(grad[i], unit[i][k])
                for l, (u, v) in enumerate(_ANGLES, 3):
                    if i in (u, v):
                        dc = unit[u+v-i][k] - _mul(x[l], unit[i][k])
                        g += b.nearest(_mul(grad[l], dc)*F, x[i])
                impulse = b.nearest(-g, 4096)
                kicks[head][k] += impulse
                kicks[tail][k] -= impulse
    return energy


def _corrected(
    sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int], motif: Motif | None = None
) -> b.Evaluation:
    """Law 19 energy. ``motif`` lets HOCO_PATH (law 20) add its four-site term per chain."""
    # Legacy pair terms have compact support <= 2 Å. The longer list
    # only makes additional chains visible to the saddle terms.
    old = _evaluate(sp, edges, owners)
    kicks = [list(v) for v in old.kick]
    energy = 0
    stars: dict[int, dict[int, b.Vector]] = {}
    for (i, j), d in edges.items():
        if KINDS[sp[i]][sp[j]] not in (CO, 1):
            continue
        stars.setdefault(j, {})[i] = d
        stars.setdefault(i, {})[j] = sub.vector(*(-a for a in d))
    for center, arms in stars.items():
        if sp[center] != C:
            continue
        for attached, v in arms.items():
            for hydrogen, w in stars[attached].items():
                if sp[hydrogen] != b.H:
                    continue
                for terminal, u in arms.items():
                    if terminal != attached:
                        sites = ((terminal, center), (attached, center), (hydrogen, attached))
                        term = _chain((u, v, w), sites, kicks)
                        if motif is not None:
                            term += motif((u, v, w), (center, terminal, attached, hydrogen), kicks)
                        if center in owners:
                            energy += term
    return b.Evaluation(old.potential + (energy << 19), tuple(sub.vector(*v) for v in kicks), old.bonds)


@dataclass(frozen=True, slots=True)
class HocoFrame(Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (SADDLE_DOMAIN, SADDLE_RULESET, SADDLE_ID)

    def forces(self) -> b.Evaluation:
        return air._local(self.species, self.x, self.box, _corrected, HALO)


@dataclass(frozen=True, slots=True)
class HocoBoundary(Boundary):
    frame_type: ClassVar[type[Frame]] = HocoFrame


@dataclass(frozen=True, slots=True)
class HocoReceipt(CarbonReceipt):
    domain: ClassVar[bytes] = SADDLE_DOMAIN
    ruleset: ClassVar[int] = SADDLE_RULESET
    boundary_type: ClassVar[type[Boundary]] = HocoBoundary


@dataclass(frozen=True, slots=True)
class HocoLaw(CarbonLaw):
    ID = SADDLE_ID
    RULESET = SADDLE_RULESET
    DOMAIN = SADDLE_DOMAIN
    State = HocoBoundary
    Receipt = HocoReceipt
    FrameType = HocoFrame

    @staticmethod
    def neighbours(box: int, positions: sub.Vecs) -> dict[b.Edge, b.Vector]:
        return b.neighbours(box, positions, HALO)

    @staticmethod
    def potential(species: air.Species, edges: dict[b.Edge, b.Vector]) -> int:
        """Pass the full HOCO_SADDLE.neighbours list, including the longer approach."""
        if type(species) is not tuple or any(type(s) is not int or not 0 <= s < len(MASS) for s in species):
            raise ValueError("carbon species")
        return _corrected(species, edges, set(range(len(species)))).potential


HOCO_SADDLE = HocoLaw()
