"""Local bond-order valence (law 28). See runs/2027-01-01_rm44.md.

Keep the mixed chemistry graph, preparation, corrections and ledger. On
C-C, C-N, C-O and N-N edges count sigma neighbours first, share remaining
pi capacity and convert the resulting well depth to a Morse attraction.
All radial values, derivatives and environmental weights are Q40.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from functools import cache
from hashlib import blake2b
from itertools import combinations
from math import isqrt
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, mixed, nitrogen as air, valence as v
from simtheory.contracts.reactive_md.carbon import C, CC, CH, CN, CO, F, KINDS, PARAM, Q, _mul, radial
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 28, 0x434D001B, b"st-chem-v27"
# Only three fitted quantities, all in meV (RM-43). No species templates.
SIGMA, PI, NN_SIGMA = 3940, 2770, 1710
NN = KINDS[air.N][air.N]
PROMOTED = (CC, CN, CO, NN)
CAPACITY = {**v.CENTRES, b.O: 2}


@dataclass(frozen=True, slots=True)
class _Weight:
    """A dimensionless weight and its sparse derivatives w.r.t. edge lengths."""

    x: int
    grad: dict[b.Edge, int]

    def scale(self, c: int) -> _Weight:
        return _Weight(_mul(c, self.x), {e: _mul(c, a) for e, a in self.grad.items()})

    def __add__(self, other: _Weight) -> _Weight:
        g = self.grad.copy()
        for e, a in other.grad.items():
            g[e] = g.get(e, 0) + a
        return _Weight(self.x + other.x, g)

    def __sub__(self, other: _Weight) -> _Weight:
        return self + other.scale(-F)

    def __mul__(self, other: _Weight) -> _Weight:
        g = self.scale(other.x) + other.scale(self.x)
        return _Weight(_mul(self.x, other.x), g.grad)


_ZERO, _ONE = _Weight(0, {}), _Weight(F, {})


def _switch(t: _Weight) -> _Weight:
    """Compact cubic, flat outside [0,1]."""
    if t.x <= 0:
        return _ZERO
    if t.x >= F:
        return _ONE
    y = _mul(_mul(t.x, t.x), 3 * F - 2 * t.x)
    return _Weight(y, t.scale(6 * _mul(t.x, F - t.x)).grad)


def _contact(e: b.Edge, kind: int, r: int) -> _Weight:
    lo, hi = PARAM[kind][3:5]
    x = b.nearest((hi * Q - 100 * r) * F, (hi - lo) * Q)
    return _switch(_Weight(x, {e: b.nearest(-100 * F, hi - lo)}))


def _ration(supply: _Weight, demand: _Weight) -> _Weight:
    """Share a site's available pi capacity pro rata if oversubscribed."""
    if supply.x >= demand.x:
        return _ONE
    ratio = b.nearest(supply.x * F, demand.x)
    g = supply - demand.scale(ratio)
    return _Weight(ratio, {e: b.nearest(a * F, demand.x) for e, a in g.grad.items()})


@cache
def _depth(kind: int) -> int:
    return round(Fraction(PARAM[kind][0]) * F)


def _orders(
    sp: Species, kinds: dict[b.Edge, int], stars: list[set[b.Edge]], s: dict[b.Edge, _Weight]
) -> dict[b.Edge, tuple[_Weight, _Weight, _Weight]]:
    """Map a promoted edge to (ligand switch, intrinsic amplitude times support, support).

    Test each edge as occupied. Each end offers one sigma and up to two pi
    slots after reserving sigma for all other neighbours. A pi slot needs
    both ends. A second local pass apportions competing claims. A remote
    edge contributes only through its own compact contact weight.
    """
    slots: dict[tuple[b.Edge, int], tuple[_Weight, ...]] = {}
    demand: dict[b.Edge, _Weight] = {}
    env: dict[b.Edge, _Weight] = {}
    for e, kind in kinds.items():
        if kind not in PROMOTED:
            continue
        ligands = _ZERO
        for k in e:
            free = _Weight(CAPACITY[sp[k]] * F, {})
            for f in stars[k] - {e}:
                free = free - s[f]
                # Keep the inherited coupled O-C-O well and bend in CO2.
                if kind != CO or kinds[f] != CO:
                    ligands = ligands + s[f]
            slots[e, k] = tuple(_switch(free - _Weight(m * F, {})) for m in range(3))
        env[e] = _switch(ligands)
        u, w = (slots[e, k] for k in e)
        demand[e] = u[1] * w[1] + u[2] * w[2]

    result: dict[b.Edge, tuple[_Weight, _Weight, _Weight]] = {}
    for e, want in demand.items():
        ratios = _ONE
        support = _ONE
        for k in e:
            sigma, p, q = slots[e, k]
            support = support * sigma
            total = want
            for f in stars[k] - {e}:
                if f in demand:
                    total = total + s[f] * demand[f]
            ratios = ratios * _ration(p + q, total)
        allow = want * ratios  # Endpoint-symmetric rounding.
        kind = kinds[e]
        depth = _Weight(b.nearest((NN_SIGMA if kind == NN else SIGMA) * F, 1000), {})
        depth = depth + allow.scale(b.nearest(PI * F, 1000))
        # R - t A has depth D t^2 on the unswitched Morse branch.
        t = isqrt(depth.x * F * F // _depth(kind))
        dt = b.nearest(F * F * F, 2 * _depth(kind) * t)
        result[e] = (env[e], support * _Weight(t, depth.scale(dt).grad), support)
    return result


def pairs(sp: Species, edges: Graph) -> b.Evaluation:
    """Law 27 pair kernel with sigma accounting and a local heavy-bond share."""
    rows: dict[b.Edge, air.KindRow] = {}
    stars: list[set[b.Edge]] = [set() for _ in sp]
    arms: dict[int, list[carbon._Arm]] = {}
    kinds: dict[b.Edge, int] = {}
    s: dict[b.Edge, _Weight] = {}
    for e, d in edges.items():
        i, j = e
        kind = KINDS[sp[i]][sp[j]]
        r = isqrt(b.dot(d, d))
        row = radial(kind, r)
        if not any(row):
            continue
        rows[e], kinds[e], s[e] = row, kind, _contact(e, kind, r)
        stars[i].add(e)
        stars[j].add(e)
        if kind == CO and row[1] and r:
            centre, oxygen = (i, j) if sp[i] == C else (j, i)
            arm = d if centre == i else sub.vector(*(-x for x in d))
            t = min(F, b.nearest(row[1] * F, carbon.A0))
            w = _mul(t, 2 * F - t)
            dw = _mul(2 * (F - t), b.nearest(row[3] * F, carbon.A0))
            arms.setdefault(centre, []).append(carbon._Arm(oxygen, arm, r, w, dw))

    orders = _orders(sp, kinds, stars, s)
    nu = {e: 1 if k in PROMOTED else v.NU[k] for e, k in kinds.items()}
    tau = {e: b.nearest(rows[e][1] * F, v.alpha(k)) for e, k in kinds.items() if nu[e]}
    full = {e: v.fullness(t) for e, t in tau.items()}
    used = [sum(nu[e] * full[e][0] for e in stars[k]) if z in v.CENTRES else 0 for k, z in enumerate(sp)]
    factor = dict.fromkeys(rows, 0)
    extra = dict.fromkeys(rows, 0)
    links: list[b.Edge] = []
    energy = 0
    for e, (rep, a, _, _) in rows.items():
        i, j = e
        if kinds[e] in (CH, v.NH):
            # Law 27, including its hydrogen competition and overfill ramp.
            k, h = (i, j) if sp[i] in v.CENTRES else (j, i)
            psi, dpsi = v.ramp(used[k] - v.CENTRES[sp[k]] * F)
            g, dg = v.bonus(sp[k], used[k] - full[e][0])
            n = isqrt(sum(rows[f][1] ** 2 for f in stars[h]) + a * _mul(a, psi))
            bs = b.nearest(a * F, n) if n else 0
            share = _mul(g, bs)
            linked = 2 * a > n
            if n:
                big = _mul(_mul(share, bs), bs)
                factor[e] += 2 * share - _mul(big, F + psi) - b.nearest(_mul(big, _mul(dpsi, _mul(tau[e], full[e][1]))), 2)
                for f in stars[h] - {e}:
                    factor[f] -= _mul(b.nearest(rows[f][1] * F, n), _mul(share, bs))
                for f in stars[k] - {e}:
                    rho = _mul(b.nearest(a * F, v.alpha(kinds[f])), full[f][1])
                    factor[f] += nu[f] * (_mul(dg, _mul(rho, bs)) - b.nearest(_mul(big, _mul(dpsi, rho)), 2))
        else:
            adjacent = stars[i] | stars[j]
            if {sp[i], sp[j]} == {b.O, b.H}:
                # O can carry both O-H and C-O. Excess O coordination
                # suppresses the carbon link through its sigma support.
                adjacent = {f for f in adjacent if kinds[f] != CO}
            n = isqrt(sum(rows[f][1] ** 2 for f in adjacent))
            base = b.nearest(a * F, n) if n else 0
            mix, target, support = orders.get(e, (_ZERO, _ZERO, _ZERO))
            share = base + _mul(mix.x, target.x - base)
            if n:
                factor[e] += _mul(F - mix.x, 2 * base) + _mul(mix.x, target.x)
                sq = _mul(base, base)
                for f in adjacent:
                    factor[f] -= _mul(F - mix.x, _mul(b.nearest(rows[f][1] * F, n), sq))
            for f, slope in mix.grad.items():
                extra[f] -= _mul(a, _mul(target.x - base, slope))
            for f, slope in target.grad.items():
                extra[f] -= _mul(a, _mul(mix.x, slope))
            # Census measures competition, independent of the fitted well
            # depth (as for g on X-H). Unit support means a full sigma.
            occupancy = base + _mul(mix.x, support.x - base)
            linked = (2 * occupancy > F and a > 0) if mix.x else 2 * a > n
        energy += rep - _mul(a, share)
        if linked and 10000 * b.dot(edges[e], edges[e]) < (PARAM[kinds[e]][3] * Q) ** 2:
            links.append(e)

    kicks = [[0, 0, 0] for _ in sp]
    for e, (_, _, dr, da) in rows.items():
        d = edges[e]
        mixed._pulse(kicks, e, d, isqrt(b.dot(d, d)), dr - _mul(da, factor[e]) + extra[e])
    for centre, group in arms.items():
        for u, w_arm in combinations(group, 2):
            energy += carbon._bend(centre, u, w_arm, kicks)
    return b.Evaluation(energy << 19, tuple(sub.vector(*p) for p in kicks), tuple(sorted(links)))


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    """Law 23 with its pair kernel on the active graph swapped for ``pairs``.

    Law 23 adds the pair kernel's potential and kick once, unscaled, to its
    other terms, so the swap is an exact integer substitution. The law-23
    modules stay byte-identical (registered experiments pin them).
    """
    base = mixed.evaluate(sp, edges, seed=seed, temperature=temperature, ids=ids)
    sheets = mixed.marks(sp, seed, temperature, ids)
    active = {
        (i, j): d for (i, j), d in edges.items()
        if not ({sp[i], sp[j]} == {air.N, b.O} and sheets[i if sp[i] == air.N else j] == 6)
    }
    owners = set(range(len(sp)))
    old, new = carbon._evaluate(sp, active, owners), pairs(sp, active)
    kick = b.plus(b.plus(base.kick, old.kick, -1), new.kick)
    return b.Evaluation(base.potential - old.potential + new.potential, kick, new.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(mixed.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def root(self) -> str:
        h = blake2b(b"bond-order" + bytes.fromhex(mixed.Frame.root(self)), digest_size=32, person=DOMAIN)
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
class BondOrderValenceLaw(mixed.MixedLaw):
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
            raise ValueError("coarse bond-order genesis")
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
        return self.genesis(replace(original, p=p), band)


BOND_ORDER_VALENCE = BondOrderValenceLaw()
