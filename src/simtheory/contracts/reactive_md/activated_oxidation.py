"""ACTIVATED_OXIDATION (25): law 23 plus literature-calibrated CO + O2 / HO2 / O barriers.

Experimental. See docs/contracts/CONTRACT_MixedChemistry_v0.1.md (law 25
section) and runs/2027-01-01_rm36c.md. Delivered by JA inside mixed.py;
moved to its own module at collection (AGENTS.md); behaviour is unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import blake2b
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, zeldovich_saddle as saddle
from simtheory.contracts.reactive_md.coordination import Graph, Species
from simtheory.contracts.reactive_md.mixed import Frame, MixedLaw, _pulse, evaluate, marks, neighbours

FLUX_LAW, FLUX_RULESET, FLUX_DOMAIN = 25, 0x434D0018, b"st-chem-v24"
BINS = 1 << 20
# O2, HO2, O. Angular/electronic bin widths, not spin degeneracies.
WIDTHS = (27167, 28389, 1109)
PEAKS = tuple(b.nearest(k * 8617333262145 * carbon.F, 10**17) for k in (24000, 9030))
CLOSED = 6 * carbon.F


def sheet(seed: int, site: int) -> int:
    """First three independent 20-bit fields. One immutable mark per carbon."""
    data = seed.to_bytes(8, "little") + str(site).encode("ascii")
    word = int.from_bytes(blake2b(data, digest_size=8, person=b"st-co-sheet").digest(), "little")
    return sum(1 << k for k, width in enumerate(WIDTHS) if ((word >> (20 * k)) % BINS) < width)


def flux_marks(sp: Species, seed: int, temperature: int, ids: tuple[int, ...] | None = None) -> tuple[int, ...]:
    labels = marks(sp, seed, temperature, ids)
    return tuple(sheet(seed, i if ids is None else ids[i]) if s == carbon.C else labels[i] for i, s in enumerate(sp))


_Factor = tuple[b.Edge, int, int, int]


def _factor(edge: b.Edge, r: int, shift: int, missing: bool = True) -> _Factor:
    w, _, dw = saddle._barrier(7 * b.Q // 4, r + shift, carbon.F)
    return (edge, r, carbon.F - w, -dw) if missing else (edge, r, w, dw)


def _term(
    edges: Graph,
    kicks: list[list[int]],
    approach: b.Edge,
    r: int,
    bound: b.Edge,
    s: int,
    height: int,
    factors: list[_Factor],
) -> int:
    if not height:
        return 0
    value, dr, ds = saddle._barrier(r - b.Q // 2, s, height)
    deriv = [(approach, r, dr), (bound, s, ds)]
    for edge, t, w, dw in factors:
        deriv = [(e, radius, saddle._mul(g, w)) for e, radius, g in deriv]
        deriv.append((edge, t, saddle._mul(value, dw)))
        value = saddle._mul(value, w)
    for e, radius, g in deriv:
        _pulse(kicks, e, edges[e], radius, g)
    return value


def activated(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    """Local competition between bare O, OH, O2 and hydrogenated O2."""
    labels = flux_marks(sp, seed, temperature, ids)
    base = evaluate(sp, edges, seed=seed, temperature=temperature, ids=ids)
    co: dict[int, list[tuple[int, b.Edge, int]]] = {}
    oo: dict[int, list[tuple[int, b.Edge, int]]] = {}
    oh: dict[int, list[tuple[int, b.Edge, int]]] = {}
    for e, d in edges.items():
        a, z = e
        if b.O not in (sp[a], sp[z]):
            continue
        o, other = (a, z) if sp[a] == b.O else (z, a)
        t = isqrt(b.dot(d, d))
        if sp[other] == carbon.C and t < 5 * b.Q // 2:
            co.setdefault(other, []).append((o, e, t))
        elif sp[other] == b.O and t < 2 * b.Q + b.Q // 8:
            oo.setdefault(o, []).append((other, e, t))
            oo.setdefault(other, []).append((o, e, t))
        elif sp[other] == b.H and t < 2 * b.Q - b.Q // 5:
            oh.setdefault(o, []).append((other, e, t))
    for group in (oh, oo):
        for rows in group.values():
            rows.sort(key=lambda row: row[0] if ids is None else ids[row[0]])
    dry = {o: [_factor(e, t, b.Q // 5) for _, e, t in rows] for o, rows in oh.items()}
    extra = 0
    kicks = [list(v) for v in base.kick]
    for c, arms in co.items():
        h2 = PEAKS[0] if labels[c] & 1 else CLOSED
        hp = PEAKS[1] if labels[c] & 2 else CLOSED
        ha = 0 if labels[c] & 4 else CLOSED
        for j, approach, r in arms:
            if r <= 2 * b.Q:
                continue
            for i, bound, s in arms:
                if i == j or s >= 2 * b.Q:
                    continue
                donors = [(k, e, t) for k, e, t in oo.get(j, []) if k != i]
                absent = [_factor(e, t, -b.Q // 8) for _, e, t in donors]
                bare = absent + dry.get(j, []) + dry.get(i, [])
                extra += _term(edges, kicks, approach, r, bound, s, ha, bare)
                for k, e, t in donors:
                    intact = [_factor(e, t, -b.Q // 8, False)]
                    extra += _term(edges, kicks, approach, r, bound, s, hp, intact)
                    pure = intact + dry.get(j, []) + dry.get(k, [])
                    extra += _term(edges, kicks, approach, r, bound, s, h2 - hp, pure)
    return b.Evaluation(base.potential + (extra << 19), tuple(sub.vector(*v) for v in kicks), base.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class FluxFrame(Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (FLUX_DOMAIN, FLUX_RULESET, FLUX_LAW)

    def forces(self) -> b.Evaluation:
        return activated(self.species, neighbours(self.box, self.x), seed=self.seed, temperature=self.temperature)


@dataclass(frozen=True, slots=True)
class FluxBoundary(carbon.Boundary):
    frame_type: ClassVar[type[carbon.Frame]] = FluxFrame


@dataclass(frozen=True, slots=True)
class FluxReceipt(carbon.CarbonReceipt):
    domain: ClassVar[bytes] = FLUX_DOMAIN
    ruleset: ClassVar[int] = FLUX_RULESET
    boundary_type: ClassVar[type[carbon.Boundary]] = FluxBoundary


@dataclass(frozen=True, slots=True)
class FluxLaw(MixedLaw):
    ID = FLUX_LAW
    RULESET = FLUX_RULESET
    DOMAIN = FLUX_DOMAIN
    State: ClassVar[type[carbon.Boundary]] = FluxBoundary
    Receipt: ClassVar[type[carbon.CarbonReceipt]] = FluxReceipt
    FrameType: ClassVar[type[carbon.Frame]] = FluxFrame
    evaluate = staticmethod(activated)

    @staticmethod
    def potential(species: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000) -> int:
        return activated(species, edges, seed=seed, temperature=temperature).potential


ACTIVATED_OXIDATION = FluxLaw()
