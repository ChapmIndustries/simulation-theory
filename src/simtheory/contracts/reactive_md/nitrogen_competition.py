"""Law 30. A persistent N + NO entrance channel on the law-25 surface.

See docs/contracts/CONTRACT_NitrogenCompetition.md and RM-36g.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    activated_oxidation as ao,
    carbon,
    mixed,
    nitrogen as air,
    zeldovich_saddle as saddle,
    zeldovich_surfaces as surfaces,
)
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 30, 0x434D001D, b"st-chem-v29"
Q = b.Q
OPEN = 8


def marks(sp: Species, seed: int, temperature: int, ids: tuple[int, ...] | None = None) -> tuple[int, ...]:
    """For N only, bit 3 denotes a connected triplet. Preserve all low bits."""
    base = ao.flux_marks(sp, seed, temperature, ids)
    return tuple(
        value | OPEN
        if sp[i] == air.N and surfaces.draw(surfaces.NNO, temperature, seed + (i if ids is None else ids[i])) == 3
        else value
        for i, value in enumerate(base)
    )


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    """Sum ordered X-N-O paths. An X-N edge may approach either endpoint."""
    base = ao.activated(sp, edges, seed=seed, temperature=temperature, ids=ids)
    sheets = marks(sp, seed, temperature, ids)
    targets: dict[int, list[tuple[b.Edge, int]]] = {}
    incident: list[tuple[int, b.Edge, int]] = []
    for edge, d in edges.items():
        a, z = edge
        if sp[a] == sp[z] == air.N:
            r = isqrt(b.dot(d, d))
            if 2 * Q < r < 5 * Q // 2:
                for x, n in ((a, z), (z, a)):
                    if not sheets[x] & OPEN:
                        incident.append((n, edge, r))
        elif (sp[a], sp[z]) in ((air.N, b.O), (b.O, air.N)):
            n = a if sp[a] == air.N else z
            if sheets[n] & 7 != 6:
                targets.setdefault(n, []).append((edge, isqrt(b.dot(d, d))))
    kicks = [list(v) for v in base.kick]
    extra = 0
    for n, xn, r in incident:
        for no, s in targets.get(n, []):
            value, dr, ds = saddle._barrier(r - Q // 2, s, ao.CLOSED)
            extra += value
            mixed._pulse(kicks, xn, edges[xn], r, dr)
            mixed._pulse(kicks, no, edges[no], s, ds)
    return b.Evaluation(base.potential + (extra << 19), tuple(sub.vector(*v) for v in kicks), base.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(mixed.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def forces(self) -> b.Evaluation:
        return evaluate(self.species, mixed.neighbours(self.box, self.x), seed=self.seed, temperature=self.temperature)


@dataclass(frozen=True, slots=True)
class Boundary(carbon.Boundary):
    frame_type: ClassVar[type[carbon.Frame]] = Frame


@dataclass(frozen=True, slots=True)
class Receipt(carbon.CarbonReceipt):
    domain: ClassVar[bytes] = DOMAIN
    ruleset: ClassVar[int] = RULESET
    boundary_type: ClassVar[type[carbon.Boundary]] = Boundary


@dataclass(frozen=True, slots=True)
class CompetitionLaw(mixed.MixedLaw):
    ID = LAW
    RULESET = RULESET
    DOMAIN = DOMAIN
    State: ClassVar[type[carbon.Boundary]] = Boundary
    Receipt: ClassVar[type[carbon.CarbonReceipt]] = Receipt
    FrameType: ClassVar[type[carbon.Frame]] = Frame
    evaluate = staticmethod(evaluate)

    @staticmethod
    def potential(species: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000) -> int:
        return evaluate(species, edges, seed=seed, temperature=temperature).potential


NITROGEN_COMPETITION = CompetitionLaw()
