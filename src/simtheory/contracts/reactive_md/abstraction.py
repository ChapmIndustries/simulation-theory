"""Law 29. Compact shared-H energy on the unmodified law-28 surface.

No species recognition. For every C-H-X star use the inherited radial
contacts u, y and the vacancy v of C-X. An atomic end contributes
u v A (256/27) y³(1-y), normalized to peak at y=3/4. For oxygen switch
to u v B y as other O-H contacts fill. Differentiate all contacts.
See runs/2027-01-01_rm47.md for calibration and limitations.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import blake2b
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import bond_order as bo, carbon, mixed
from simtheory.contracts.reactive_md.carbon import C, F, KINDS
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 29, 0x434D001C, b"st-chem-v28"
# A(H), A(O), B(O with another H), meV. Only fitted quantities.
MEV = (-1191, -343, 932)
H, O = b.H, b.O


def _shared(sp: Species, edges: Graph) -> bo._Weight:
    a_h, a_o, a_oh = (b.nearest(m * F, 1000) for m in MEV)
    contacts: dict[b.Edge, bo._Weight] = {}
    stars: list[list[int]] = [[] for _ in sp]
    for e, d in edges.items():
        i, j = e
        weight = bo._contact(e, KINDS[sp[i]][sp[j]], isqrt(b.dot(d, d)))
        if weight.x or any(weight.grad.values()):
            contacts[e] = weight
            stars[i].append(j)
            stars[j].append(i)

    def arm(i: int, j: int) -> bo._Weight:
        return contacts.get((min(i, j), max(i, j)), bo._ZERO)

    total = bo._ZERO
    for h, group in enumerate(stars):
        if sp[h] != H:
            continue
        for c in group:
            if sp[c] != C:
                continue
            for x in group:
                if sp[x] not in (H, O):
                    continue
                vacant = bo._ONE - arm(c, x)
                if not vacant.x and not vacant.grad:
                    continue
                y = arm(h, x)
                peak = (y * y) * (y * (bo._ONE - y))
                term = peak.scale(b.nearest(256 * (a_h if sp[x] == H else a_o), 27))
                if sp[x] == O:
                    others = bo._ZERO
                    for k in stars[x]:
                        if k != h and sp[k] == H:
                            others = others + arm(x, k)
                    term = term + bo._switch(others) * (y.scale(a_oh) - term)
                total = total + (arm(c, h) * vacant) * term
    return total


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    base = bo.evaluate(sp, edges, seed=seed, temperature=temperature, ids=ids)
    delta = _shared(sp, edges)
    impulses = [list(k) for k in base.kick]
    for e, slope in delta.grad.items():
        d = edges[e]
        mixed._pulse(impulses, e, d, isqrt(b.dot(d, d)), slope)
    return b.Evaluation(base.potential + (delta.x << 19), tuple(sub.vector(*k) for k in impulses), base.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(mixed.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def root(self) -> str:
        h = blake2b(b"abstraction" + bytes.fromhex(mixed.Frame.root(self)), digest_size=32, person=DOMAIN)
        return h.hexdigest()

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
class AbstractionLaw(mixed.MixedLaw):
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

    def start(self, original: carbon.Frame, band: int | Fraction) -> carbon.Boundary:
        if type(original) is not Frame or original.tick:
            raise ValueError("coarse abstraction genesis")
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
        return self.genesis(replace(original, p=p), band)


ABSTRACTION = AbstractionLaw()
