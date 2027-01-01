"""SCREENED_OXIDATION (24): law 23 plus an O–C···O–O approach barrier.

Experimental. See docs/contracts/CONTRACT_MixedChemistry_v0.1.md (law 24
section) and runs/2026-12-31_rm36b.md. Moved out of mixed.py so that each
contract has its own module (AGENTS.md); behaviour is unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, zeldovich_saddle as saddle
from simtheory.contracts.reactive_md.coordination import Graph, Species
from simtheory.contracts.reactive_md.mixed import Frame, MixedLaw, _pulse, evaluate, neighbours

SCREEN_LAW, SCREEN_RULESET, SCREEN_DOMAIN = 24, 0x434D0017, b"st-chem-v23"
SCREEN_HEIGHT = b.nearest(2068 * carbon.F, 1000)


def screened(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    """Law 23 plus a smooth O–C···O–O approach barrier on each directed path."""
    base = evaluate(sp, edges, seed=seed, temperature=temperature, ids=ids)
    co: dict[int, list[tuple[int, b.Edge]]] = {}
    oo: dict[int, list[tuple[int, b.Edge]]] = {}
    for edge in edges:
        a, z = edge
        if sp[a] == sp[z] == b.O:
            oo.setdefault(a, []).append((z, edge))
            oo.setdefault(z, []).append((a, edge))
        elif (sp[a], sp[z]) in ((carbon.C, b.O), (b.O, carbon.C)):
            c, o = (a, z) if sp[a] == carbon.C else (z, a)
            co.setdefault(c, []).append((o, edge))
    kicks = [list(row) for row in base.kick]
    extra = 0
    for arms in co.values():
        for j, approach in arms:
            if j not in oo:
                continue
            r = isqrt(b.dot(edges[approach], edges[approach]))
            if not 2 * b.Q < r < 5 * b.Q // 2:
                continue
            for i, bound in arms:
                if i == j:
                    continue
                s = isqrt(b.dot(edges[bound], edges[bound]))
                value, dr, ds = saddle._barrier(r - b.Q // 2, s, SCREEN_HEIGHT)
                for k, donor in oo[j]:
                    if k == i:
                        continue
                    t = isqrt(b.dot(edges[donor], edges[donor]))
                    # Unit height at the peak gives the exact law-21 taper.
                    w, _, dw = saddle._barrier(7 * b.Q // 4, t, carbon.F)
                    extra += saddle._mul(value, w)
                    _pulse(kicks, approach, edges[approach], r, saddle._mul(dr, w))
                    _pulse(kicks, bound, edges[bound], s, saddle._mul(ds, w))
                    _pulse(kicks, donor, edges[donor], t, saddle._mul(value, dw))
    return b.Evaluation(base.potential + (extra << 19), tuple(sub.vector(*v) for v in kicks), base.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class ScreenedFrame(Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (SCREEN_DOMAIN, SCREEN_RULESET, SCREEN_LAW)

    def forces(self) -> b.Evaluation:
        return screened(self.species, neighbours(self.box, self.x), seed=self.seed, temperature=self.temperature)


@dataclass(frozen=True, slots=True)
class ScreenedBoundary(carbon.Boundary):
    frame_type: ClassVar[type[carbon.Frame]] = ScreenedFrame


@dataclass(frozen=True, slots=True)
class ScreenedReceipt(carbon.CarbonReceipt):
    domain: ClassVar[bytes] = SCREEN_DOMAIN
    ruleset: ClassVar[int] = SCREEN_RULESET
    boundary_type: ClassVar[type[carbon.Boundary]] = ScreenedBoundary


@dataclass(frozen=True, slots=True)
class ScreenedLaw(MixedLaw):
    ID = SCREEN_LAW
    RULESET = SCREEN_RULESET
    DOMAIN = SCREEN_DOMAIN
    State: ClassVar[type[carbon.Boundary]] = ScreenedBoundary
    Receipt: ClassVar[type[carbon.CarbonReceipt]] = ScreenedReceipt
    FrameType: ClassVar[type[carbon.Frame]] = ScreenedFrame
    evaluate = staticmethod(screened)

    @staticmethod
    def potential(species: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000) -> int:
        return screened(species, edges, seed=seed, temperature=temperature).potential


SCREENED_OXIDATION = ScreenedLaw()
