"""VALENCE_SCREEN (32). A local HOCO residual on law 28 and shared H on N.

See runs/2027-01-02_rm54.md. No kernel swap. All contact energies and
radial derivatives are Q40. The only inputs are the mixed neighbour graph,
elements and preparation labels. No molecule assignment or bond history.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import blake2b
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import abstraction, bond_order as bo, carbon, co_entry as ce, mixed, valence
from simtheory.contracts.reactive_md.bond_order import _ONE, _ZERO, _Weight, _switch
from simtheory.contracts.reactive_md.carbon import CO, F, KINDS
from simtheory.contracts.reactive_md.co_entry import _edge
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 32, 0x434D001F, b"st-chem-v31"
# Tangent planes at relaxed trans and cis, in 10^-6 eV, Å and eV/Å.
# Columns are C=O, C-O, O-H and the internal C...H distance.
TRANS = (5001390, (1176303, 1339274, 960292, 1871692), (-9934030, 1758991, -3313296, 36641))
CIS = (4883455, (1181492, 1326401, 970231, 1870905), (-10332462, 2902655, -3787427, 30674))
N = valence.N


def _micro(x: int) -> int:
    return b.nearest(x * F, 10**6)


def _bonded(sp: Species, stars: list[set[b.Edge]], s: dict[b.Edge, _Weight], c: int, ignore: set[int]) -> _Weight:
    """An incoming ligand must have a vacant sigma slot. Intact H2 has none."""
    total = _ZERO
    for e in stars[c]:
        j = sum(e) - c
        if j in ignore:
            continue
        capacity = bo.CAPACITY.get(sp[j], 1)
        free = _Weight(capacity * F, {}) - sum((s[f] for f in stars[j] - {e}), _ZERO)
        total = total + s[e] * _switch(free)
    return _switch(total)


def _plane(edges: Graph, c: int, u: int, v: int, h: int, occupancy: _Weight) -> _Weight:
    """Saturate first-order extrapolation. The fourth edge may leave the halo."""

    def radius(i: int, j: int) -> _Weight:
        e = _edge(i, j)
        d = edges.get(e)
        if d is None:
            return _Weight(3 * F, {})
        return _Weight(isqrt(b.dot(d, d)) << 8, {e: F})

    x = radius(c, u), radius(c, v), radius(v, h), radius(c, h)
    # Use the terminal O...H separation only to interpolate the two fits.
    mix = _switch((_Weight(5 * F // 2, {}) - radius(u, h)).scale(10 * F))
    result = _ZERO
    for fit, fraction in ((TRANS, _ONE - mix), (CIS, mix)):
        if not fraction.x and not fraction.grad:
            continue
        value, centre, gradient = fit
        val = _Weight(_micro(value), {})
        strain = _ZERO
        for r, r0, g in zip(x, centre, gradient, strict=True):
            y = r - _Weight(_micro(r0), {})
            # C1 clip: f(y) = y (1 - y²/3w²) up to |y|=w, then +/-2w/3.
            width = _micro(180000)
            if abs(y.x) >= width:
                bounded = _Weight(2 * width // 3 if y.x > 0 else -(2 * width // 3), {})
            else:
                t = b.nearest(y.x * y.x * F, width * width)
                bounded = _Weight(y.scale(F - b.nearest(t, 3)).x, y.scale(F - t).grad)
            val = val + bounded.scale(_micro(g))
            if y.x < 0:
                strain = strain + (bounded * bounded) * _switch(y.scale(-100 * F))
        # Short-range regularization of the open-shell fit.
        repulsion = strain * (_Weight(40 * F, {}) - occupancy.scale(30 * F))
        shifted = val + occupancy * (_Weight(_micro(TRANS[0]), {}) - val)
        result = result + fraction * (shifted + repulsion)
    return result


def _arm(contact: _Weight) -> _Weight:
    """Taper the residual faster than a single contact in the dissociation tail."""
    gap = _ONE - contact
    return contact * (_ONE - (gap * (_ONE + gap * gap)).scale(F // 2))


def _hoco(sp: Species, edges: Graph, stars: list[set[b.Edge]], s: dict[b.Edge, _Weight]) -> _Weight:
    claims: dict[int, list[tuple[_Weight, _Weight]]] = {}
    for c, i, j, h in ce._quartets(sp, edges):
        arms = _arm(s.get(_edge(c, i), _ZERO)) * _arm(s.get(_edge(c, j), _ZERO))
        if not arms.x and not arms.grad:
            continue
        for u, v in ((i, j), (j, i)):
            oh = _arm(s.get(_edge(v, h), _ZERO))
            if not oh.x and not oh.grad:
                continue
            # Competition for the same centre or hydroxyl site suppresses
            # duplicate fits. A single carbon substituent retains the core.
            blocked = _ZERO
            for k in (u, v):
                blocked = blocked + _bonded(sp, stars, s, k, {c, h})
            occupancy = _bonded(sp, stars, s, c, {i, j, h})
            # Screen the radical slopes on substitution, retaining the
            # trans zero. Deleting this offset would pay out the fit.
            fit = _plane(edges, c, u, v, h, occupancy)
            weight = (arms * oh) * (_ONE - _switch(blocked))
            claims.setdefault(c, []).append((weight, fit))
    total = _ZERO
    for group in claims.values():
        # w_i / (1 + sum_{j != i} w_j) is unchanged for a single chain
        # and sums to at most one, even for two orientations of a bridge.
        mass = sum((w for w, _ in group), _ZERO)
        for w, fit in group:
            denom = _ONE + mass - w
            inv = b.nearest(F * F, denom.x)
            reciprocal = _Weight(inv, denom.scale(-carbon._mul(inv, inv)).grad)
            total = total + (w * reciprocal) * fit
    return total


def _sharing(sp: Species, stars: list[set[b.Edge]], s: dict[b.Edge, _Weight]) -> _Weight:
    """Transfer the law-29 atomic H coefficient to N-H-H without a nitrogen fit."""
    coeff = b.nearest(256 * b.nearest(abstraction.MEV[0] * F, 1000), 27)
    total = _ZERO
    for n, z in enumerate(sp):
        if z != N:
            continue
        for e in stars[n]:
            h = sum(e) - n
            if sp[h] != b.H:
                continue
            for f in stars[h] - {e}:
                k = sum(f) - h
                if sp[k] == b.H:
                    y = s[f]
                    peak = (y * y) * (y * (_ONE - y))
                    vacant = _ONE - s.get(_edge(n, k), _ZERO)
                    total = total + (s[e] * vacant) * peak.scale(coeff)
    return total


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    base = abstraction.evaluate(sp, edges, seed=seed, temperature=temperature, ids=ids)
    co = any(KINDS[sp[i]][sp[j]] == CO for i, j in edges)
    if not co and N not in sp:
        return base
    sheets = mixed.marks(sp, seed, temperature, ids)
    stars: list[set[b.Edge]] = [set() for _ in sp]
    kinds: dict[b.Edge, int] = {}
    s: dict[b.Edge, _Weight] = {}
    a: dict[b.Edge, _Weight] = {}
    for e, d in edges.items():
        i, j = e
        kind = KINDS[sp[i]][sp[j]]
        if kind == KINDS[N][b.O] and 6 in (sheets[i], sheets[j]):
            continue
        r = isqrt(b.dot(d, d))
        row = carbon.radial(kind, r)
        if any(row):
            kinds[e] = kind
            stars[i].add(e)
            stars[j].add(e)
            s[e] = bo._contact(e, kind, r)
            a[e] = _Weight(row[1], {e: row[3]})
    delta = _sharing(sp, stars, s)
    if co:
        delta = delta + ce._entry(sp, kinds, stars, s, a) + _hoco(sp, edges, stars, s)
    kicks = [list(p) for p in base.kick]
    for e, slope in delta.grad.items():
        d = edges[e]
        mixed._pulse(kicks, e, d, isqrt(b.dot(d, d)), slope)
    return b.Evaluation(base.potential + (delta.x << 19), tuple(sub.vector(*p) for p in kicks), base.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(mixed.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def root(self) -> str:
        h = blake2b(b"valence-screen" + bytes.fromhex(mixed.Frame.root(self)), digest_size=32, person=DOMAIN)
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
class ValenceScreenLaw(mixed.MixedLaw):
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


VALENCE_SCREEN = ValenceScreenLaw()
