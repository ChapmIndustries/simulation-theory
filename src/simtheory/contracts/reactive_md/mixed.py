"""Shared H/O/N/C frame. Mixed (23), screened (24) and activated (25).

Use the law-20 surface once, replace its H/O subgraph with TRANSFER, and
carry the law-22 incident N + O2 preparation on each N site. See
docs/contracts/CONTRACT_MixedChemistry_v0.1.md for the scope of this closure.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import blake2b
from math import isqrt
from typing import ClassVar, Self

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    carbon,
    coordination,
    hoco_path,
    nitrogen as air,
    transfer,
    zeldovich_saddle as saddle,
    zeldovich_surfaces as surfaces,
)
from simtheory.contracts.reactive_md.coordination import Graph, Species
from simtheory.contracts.reactive_md.hoco_saddle import HALO

LAW, RULESET, DOMAIN = 23, 0x434D0016, b"st-chem-v22"


def marks(sp: Species, seed: int, temperature: int, ids: tuple[int, ...] | None = None) -> tuple[int, ...]:
    """An immutable N-site mark, including on a site initially in N2."""
    if type(sp) is not tuple or any(type(s) is not int or not 0 <= s < len(carbon.MASS) for s in sp):
        raise ValueError("mixed species")
    if type(temperature) is not int or temperature not in (2000, 2500, 3000):
        raise ValueError("mixed preparation temperature")
    if ids is None:
        ids = tuple(range(len(sp)))
    if (
        type(ids) is not tuple
        or len(ids) != len(sp)
        or any(type(i) is not int or i < 0 for i in ids)
        or len(set(ids)) != len(ids)
    ):
        raise ValueError("permanent site ids")
    if type(seed) is not int or not 0 <= seed < (1 << 64) - max(ids, default=0):
        raise ValueError("mixed nonce range")
    return tuple(
        surfaces.draw(air.NOO, temperature, seed + i) if s == air.N else -1 for s, i in zip(sp, ids, strict=True)
    )


def neighbours(box: int, x: sub.Vecs) -> Graph:
    """One search includes the two longer HOCO approach terms."""
    return b.neighbours(box, x, HALO)


def _pulse(kicks: list[list[int]], e: b.Edge, d: b.Vector, r: int, slope: int) -> None:
    if slope and r:
        i, j = e
        for k, component in enumerate(d):
            z = b.nearest(-slope * component, r << 12)
            kicks[i][k] += z
            kicks[j][k] -= z


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    """Evaluate a whole local graph. Disconnected components can pass their own global ids."""
    sheets = marks(sp, seed, temperature, ids)
    owners = set(range(len(sp)))
    ho: Graph = {}
    active: Graph = {}
    arms: dict[int, list[tuple[b.Edge, int]]] = {}
    extra = 0
    kicks = [[0, 0, 0] for _ in sp]
    for e, d in edges.items():
        i, j = e
        if sp[i] <= b.O and sp[j] <= b.O:
            ho[e] = d
        elif (sp[i], sp[j]) in ((air.N, b.O), (b.O, air.N)):
            n, o = (i, j) if sp[i] == air.N else (j, i)
            if sheets[n] == 6:
                # A spectator feels repulsion, but never changes the attraction norm.
                r = isqrt(b.dot(d, d))
                rep, _, slope, _ = air.radial(air.KINDS[air.N][b.O], r)
                extra += rep
                _pulse(kicks, e, d, r, slope)
                continue
            arms.setdefault(o, []).append((e, sheets[n]))
        active[e] = d

    for pair, v in ho.items():
        if sp[pair[0]] == sp[pair[1]] == b.O:
            for center in pair:
                for arm, sheet in arms.get(center, ()):
                    u = active[arm]
                    r, s = isqrt(b.dot(u, u)), isqrt(b.dot(v, v))
                    term, dr, ds = saddle._barrier(r, s, surfaces.height(sheet))
                    extra += term
                    _pulse(kicks, arm, u, r, dr)
                    _pulse(kicks, pair, v, s, ds)

    base = hoco_path._path_evaluate(sp, active, owners)
    value, net = base.potential, base.kick
    if ho:
        # In the isolated H/O subtraction there is no carbon-centered chain.
        old = base if len(ho) == len(active) else carbon._evaluate(sp, ho, owners)
        model = coordination._Stencil8(sp, ho)
        new = transfer.correct_edges(sp, ho, b.Evaluation(model.energy(), model.gradient(), ()))
        value += new.potential - old.potential
        net = b.plus(b.plus(net, old.kick, -1), new.kick)
    return b.Evaluation(value + (extra << 19), b.plus(net, tuple(sub.vector(*v) for v in kicks)), base.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(carbon.Frame):
    seed: int = 0
    temperature: int = 2000
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def __post_init__(self) -> None:
        air.Frame.__post_init__(self)
        if self.box >= 28 * b.Q:
            raise ValueError("mixed frame exceeds one periodic cell neighbourhood")
        marks(self.species, self.seed, self.temperature)

    def root(self) -> str:
        h = blake2b(b"mixed" + bytes.fromhex(air.Frame.root(self)), digest_size=32, person=self.identity[0])
        h.update(self.seed.to_bytes(8, "little"))
        h.update(self.temperature.to_bytes(2, "little"))
        return h.hexdigest()

    def forces(self) -> b.Evaluation:
        return evaluate(self.species, neighbours(self.box, self.x), seed=self.seed, temperature=self.temperature)

    def step(self) -> Self:
        p = b.plus(self.p, sub.scale(self.forces().kick, 2))
        x = sub.wrap(self.x, air._drift(p, self.species, self.masses), self.box, 1)
        return replace(self, x=x, p=p, tick=self.tick + 1)

    def undo(self) -> Self:
        x = sub.wrap(self.x, air._drift(self.p, self.species, self.masses), self.box, -1)
        before = replace(self, x=x, tick=self.tick - 1)
        return replace(before, p=b.plus(self.p, sub.scale(before.forces().kick, 2), -1))


@dataclass(frozen=True, slots=True)
class Boundary(carbon.Boundary):
    frame_type: ClassVar[type[carbon.Frame]] = Frame


@dataclass(frozen=True, slots=True)
class Receipt(carbon.CarbonReceipt):
    domain: ClassVar[bytes] = DOMAIN
    ruleset: ClassVar[int] = RULESET
    boundary_type: ClassVar[type[carbon.Boundary]] = Boundary


@dataclass(frozen=True, slots=True)
class MixedLaw(carbon.CarbonLaw):
    ID = LAW
    RULESET = RULESET
    DOMAIN = DOMAIN
    State: ClassVar[type[carbon.Boundary]] = Boundary
    Receipt: ClassVar[type[carbon.CarbonReceipt]] = Receipt
    FrameType: ClassVar[type[carbon.Frame]] = Frame
    neighbours = staticmethod(neighbours)
    evaluate = staticmethod(evaluate)

    @staticmethod
    def potential(species: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000) -> int:
        return evaluate(species, edges, seed=seed, temperature=temperature).potential

    def start(self, original: carbon.Frame, band: int | Fraction) -> carbon.Boundary:
        if type(original) is not self.FrameType or original.tick:
            raise ValueError("coarse mixed genesis")
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
        return self.genesis(replace(original, p=p), band)


MIXED_CHEMISTRY = MixedLaw()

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
