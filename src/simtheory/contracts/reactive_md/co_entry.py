"""CO_ENTRY (31). Local corrections to ABSTRACTION. See runs/2027-01-02_rm48.md.

The CO attraction changes with bond formation at C. An occupied HOCO group
uses the pair kernel for which its basin was calibrated. Screen the original
chain and basin when additional bonds occupy that group. No global fragment
labels. All energy changes and radial derivatives below are Q40.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import blake2b
from itertools import combinations
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import abstraction, bond_order as bo, carbon, hoco_path, mixed, valence
from simtheory.contracts.reactive_md.bond_order import _ONE, _ZERO, _Weight, _switch
from simtheory.contracts.reactive_md.carbon import C, CH, CO, F, KINDS
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 31, 0x434D001E, b"st-chem-v30"
SHOULDER = b.nearest(65 * F, 100)
FORMYL = b.nearest(68 * F, 1000)
QUARTET = (C, b.O, b.O, b.H)


def _edge(i: int, j: int) -> b.Edge:
    return (i, j) if i < j else (j, i)


def _progress(total: _Weight, hydrogen: _Weight) -> _Weight:
    """Normalized Morse binding fraction, with a small H entry shoulder."""
    if total.x >= F:
        return _ONE
    gap = _ONE - total
    return _ONE - (gap * gap) * (_ONE - hydrogen.scale(SHOULDER))


def _ratio(e: b.Edge, group: set[b.Edge], a: dict[b.Edge, _Weight]) -> _Weight:
    """Law 28's unpromoted attraction share A_e / ||A|| and its derivative."""
    norm = isqrt(sum(a[f].x ** 2 for f in group))
    if not norm:
        return _ZERO
    dn = _Weight(norm, {f: b.nearest(a[f].x * a[f].grad[f], norm) for f in group})
    ratio = b.nearest(a[e].x * F, norm)
    return _Weight(ratio, {f: b.nearest(v * F, norm) for f, v in (a[e] - dn.scale(ratio)).grad.items()})


def _entry(
    sp: Species,
    kinds: dict[b.Edge, int],
    stars: list[set[b.Edge]],
    s: dict[b.Edge, _Weight],
    a: dict[b.Edge, _Weight],
) -> _Weight:
    delta = _ZERO
    orders = bo._orders(sp, kinds, stars, s)
    for e, kind in kinds.items():
        if kind != CO:
            continue
        c, o = e if sp[e[0]] == C else e[::-1]
        group = stars[c] | stars[o]
        ligands = {f for f in stars[c] - {e} if kinds[f] != CO}
        if not ligands:
            continue
        # Leave O-substituted and O-C-O environments to the existing
        # surface and the separate, symmetric HOCO correction below.
        other = sum((s[f] for f in group - ligands - {e}), _ZERO)
        exposed = _ONE - _switch(other)
        if not exposed.x and not exposed.grad:
            continue
        total, hydrogen, gain = _ZERO, _ZERO, _ZERO
        for f in ligands:
            t = a[f].scale(b.nearest(F * F, valence.alpha(kinds[f])))
            total = total + t
            if kinds[f] == CH:
                hydrogen = hydrogen + t
                rest = sum((s[g] for g in ligands - {f}), _ZERO)
                gain = gain + (_ONE - _switch(rest)) * _progress(t, t)
        base = _ratio(e, group, a)
        mix, target, support = orders[e]
        # E = R - A share. Return A (old share - new share).
        diff = (mix - _progress(total, hydrogen)) * (target - base) - (gain * support).scale(FORMYL)
        delta = delta + exposed * (a[e] * diff)
    return delta


def _quartets(sp: Species, edges: Graph) -> set[tuple[int, int, int, int]]:
    """Both orientations of an OH bridge share one induced four-site graph."""
    near: list[set[int]] = [set() for _ in sp]
    for i, j in edges:
        near[i].add(j)
        near[j].add(i)
    return {
        (c, u, v, h)
        for c, z in enumerate(sp)
        if z == C
        for u, v in combinations(sorted(o for o in near[c] if sp[o] == b.O), 2)
        for h in near[u] | near[v]
        if sp[h] == b.H
    }


def _induced(atoms: tuple[int, ...], edges: Graph) -> Graph:
    graph: Graph = {}
    for i, j in combinations(range(len(atoms)), 2):
        u, v = atoms[i], atoms[j]
        d = edges.get(_edge(u, v))
        if d is not None:
            graph[i, j] = d if u < v else sub.vector(*(-x for x in d))
    return graph


def _weighted(
    atoms: tuple[int, ...],
    kicks: list[list[int]],
    weight: _Weight,
    add: b.Evaluation,
    remove: b.Evaluation,
) -> _Weight:
    """Scale the internal forces. The returned weight carries the product-rule term."""
    for i in range(1, len(atoms)):
        for k in range(3):
            pulse = b.nearest(weight.x * (add.kick[i][k] - remove.kick[i][k]), F)
            kicks[atoms[i]][k] += pulse
            kicks[atoms[0]][k] -= pulse
    return weight.scale((add.potential - remove.potential) >> 19)


def _hoco(
    sp: Species,
    edges: Graph,
    stars: list[set[b.Edge]],
    s: dict[b.Edge, _Weight],
    kicks: list[list[int]],
) -> _Weight:
    delta = _ZERO
    owners = set(range(4))
    for atoms in _quartets(sp, edges):
        c, u, v, h = atoms
        local = _induced(atoms, edges)
        outside: set[b.Edge] = set().union(*(stars[i] for i in atoms)) - {
            _edge(i, j) for i, j in combinations(atoms, 2)
        }
        blocked = _switch(sum((s[e] for e in outside), _ZERO))
        if blocked.x or blocked.grad:
            # Cancel only the inherited chain + basin. The H/O transfer,
            # CO2 bend and every other molecule's forces remain intact.
            bare = carbon._evaluate(QUARTET, local, owners)
            path = hoco_path._path_evaluate(QUARTET, local, owners)
            delta = delta + _weighted(atoms, kicks, blocked, bare, path)
        oh = _switch(s.get(_edge(u, h), _ZERO) + s.get(_edge(v, h), _ZERO))
        # Apply I - (1-contact) * delete to each arm group. A simple
        # product of contacts would reintroduce the new kernel halfway
        # through CO dissociation and create a second artificial well.
        # If a group is already absent the two terms cancel exactly.
        if blocked == _ONE:
            continue
        terms = [(local, _ONE)]
        for group, contact in (
            (((0, 1),), s.get(_edge(c, u), _ZERO)),
            (((0, 2),), s.get(_edge(c, v), _ZERO)),
            (((1, 3), (2, 3)), oh),
        ):
            if not any(_edge(atoms[i], atoms[j]) in s for i, j in group):
                terms.clear()
                break
            if contact != _ONE:
                terms += [
                    ({e: d for e, d in graph.items() if e not in group}, w * (contact - _ONE)) for graph, w in terms
                ]
        for graph, w in terms:
            fitted = valence.pairs(QUARTET, graph, owners)
            current = bo.pairs(QUARTET, graph)
            delta = delta + _weighted(atoms, kicks, w * (_ONE - blocked), fitted, current)
    return delta


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    base = abstraction.evaluate(sp, edges, seed=seed, temperature=temperature, ids=ids)
    if not any(KINDS[sp[i]][sp[j]] == CO for i, j in edges):
        return base
    sheets = mixed.marks(sp, seed, temperature, ids)
    stars: list[set[b.Edge]] = [set() for _ in sp]
    kinds: dict[b.Edge, int] = {}
    s: dict[b.Edge, _Weight] = {}
    a: dict[b.Edge, _Weight] = {}
    for e, d in edges.items():
        i, j = e
        kind = KINDS[sp[i]][sp[j]]
        if kind == KINDS[valence.N][b.O] and 6 in (sheets[i], sheets[j]):
            continue
        r = isqrt(b.dot(d, d))
        row = carbon.radial(kind, r)
        if any(row):
            kinds[e] = kind
            stars[i].add(e)
            stars[j].add(e)
            s[e] = bo._contact(e, kind, r)
            a[e] = _Weight(row[1], {e: row[3]})
    kicks = [list(p) for p in base.kick]
    delta = _entry(sp, kinds, stars, s, a) + _hoco(sp, edges, stars, s, kicks)
    for e, slope in delta.grad.items():
        d = edges[e]
        mixed._pulse(kicks, e, d, isqrt(b.dot(d, d)), slope)
    return b.Evaluation(base.potential + (delta.x << 19), tuple(sub.vector(*p) for p in kicks), base.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(mixed.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def root(self) -> str:
        return blake2b(b"co-entry" + bytes.fromhex(mixed.Frame.root(self)), digest_size=32, person=DOMAIN).hexdigest()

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
class CoEntryLaw(mixed.MixedLaw):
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


CO_ENTRY = CoEntryLaw()
