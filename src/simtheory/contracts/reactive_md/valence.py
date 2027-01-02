"""VALENCE_CHEMISTRY (27). Law 23 with a valence-aware bond order for C-H and N-H.

Laws 18-23 share one bond-order rule: a bond's attraction is divided by the
root of the summed squared attractions of every bond touching either end.
With n equal bonds on an atom that gives n R - sqrt(n) A, whose relaxed
minimum is the depth of a single bond, so carbon and nitrogen hold one
hydrogen each (CH4 relaxes to the binding energy of CH).

This law changes only the centre-side term of C-H and N-H bonds. Every other
norm, the H/O TRANSFER subgraph, the NO preparation and the HOCO terms are
those of law 23; the pair kernel is swapped by exact substitution. See docs/contracts/CONTRACT_ValenceChemistry_v0.1.md.

For a C-H or N-H bond e between centre k and hydrogen h:

    tau_j = a_j / ALPHA[kind j], w_j = 1 - (1 - tau_j)^3 (1 above)   fullness of j
    P_k   = sum over bonds j at k of NU[kind j] w_j      valence in use at k
    n_e^2 = a_e^2 + (sum of a_j^2 over h's other bonds) + a_e^2 PSI(P_k - V_k)
    g_e   = 1 + BETA_k S(P_k - w_e)                  saturation bonus
    share = g_e a_e / n_e

PSI is a C1 ramp (zero at or below full valence, slope KAPPA from half a
unit past it), so a fifth hydrogen on carbon or a fourth on nitrogen forms
no bond (only shallow outer wells of about 20-30 meV remain). S(x) = 1 - (1 - x/(V-1))^2 for x < V-1 and 1 above, so a C-H bond
strengthens as the carbon fills, as measured stepwise bond energies do.
BETA is fitted to the CH4 and NH3 well depths; CH2, CH3, NH2, HCN and H2CO
are out-of-sample checks (runs/2027-01-01_valence_benchmark.md).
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
from simtheory.contracts.reactive_md import carbon, mixed
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md.carbon import CH, CO, C, F, PARAM, KINDS, Q, _bend, _Arm, _mul, radial
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 27, 0x434D001A, b"st-chem-v26"
N, NH = air.N, 3
CENTRES = {C: 4, N: 3}
# Valence units each bond kind uses at a C or N centre (by kind index; 0 = ignored).
# HH HO OO NH NO NN CH CO CN CC
NU = (0, 0, 0, 1, 2, 3, 1, 2, 3, 1)
BETA = {C: b.nearest(118408799 * F, 10**9), N: b.nearest(94220757 * F, 10**9)}
HALF = F // 2
KAPPA = 4


@cache
def alpha(kind: int) -> int:
    """Attraction at the kind's tabulated equilibrium length (Q40)."""
    re = b.nearest(int(Fraction(PARAM[kind][1]) * 10**9) * Q, 10**9)
    return radial(kind, re)[1]


def ramp(e: int) -> tuple[int, int]:
    """PSI and PSI' (both Q40) of the excess valence e (Q40)."""
    if e <= 0:
        return 0, 0
    if e < HALF:
        return KAPPA * b.nearest(e * e, F), KAPPA * 2 * e
    return KAPPA * (e - F // 4), KAPPA * F


def fullness(t: int) -> tuple[int, int]:
    """w = 1 - (1 - t)^3 below t = 1, 1 above, and dw/dt (Q40). A stretched bond still fills its valence."""
    if t >= F:
        return F, 0
    u = F - t
    u2 = _mul(u, u)
    return F - _mul(u2, u), 3 * u2


def bonus(centre: int, x: int) -> tuple[int, int]:
    """g = 1 + BETA S(x) and dg/dx (both Q40); x is valence in use by the other bonds."""
    m = CENTRES[centre] - 1
    if x >= m * F:
        return F + BETA[centre], 0
    q = F - b.nearest(x, m)
    return F + _mul(BETA[centre], F - _mul(q, q)), _mul(BETA[centre], b.nearest(2 * q, m))


def pairs(sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int]) -> b.Evaluation:
    """carbon._evaluate with the valence rule on C-H and N-H bonds."""
    rows: dict[b.Edge, air.KindRow] = {}
    stars: list[set[b.Edge]] = [set() for _ in sp]
    arms: dict[int, list[_Arm]] = {}
    kinds: dict[b.Edge, int] = {}
    for e, d in edges.items():
        i, j = e
        kind = KINDS[sp[i]][sp[j]]
        r = isqrt(b.dot(d, d))
        row = radial(kind, r)
        if not any(row):
            continue
        rows[e] = row
        kinds[e] = kind
        stars[i].add(e)
        stars[j].add(e)
        if kind == CO and row[1] and r:
            centre, oxygen = (i, j) if sp[i] == C else (j, i)
            arm = d if centre == i else sub.vector(*(-x for x in d))
            t = min(F, b.nearest(row[1] * F, carbon.A0))
            w = _mul(t, 2 * F - t)
            dw = _mul(2 * (F - t), b.nearest(row[3] * F, carbon.A0))
            arms.setdefault(centre, []).append(_Arm(oxygen, arm, r, w, dw))

    tau = {e: b.nearest(row[1] * F, alpha(kinds[e])) for e, row in rows.items() if NU[kinds[e]]}
    full = {e: fullness(t) for e, t in tau.items()}
    used = [sum(NU[kinds[h]] * full[h][0] for h in stars[k]) if sp[k] in CENTRES else 0 for k in range(len(sp))]
    squares = [sum(rows[h][1] ** 2 for h in group) for group in stars]
    factor = {e: 0 for e in rows}
    norm: dict[b.Edge, int] = {}
    share: dict[b.Edge, int] = {}
    for e, (_, a, _, _) in rows.items():
        i, j = e
        if kinds[e] in (CH, NH):
            k, h = (i, j) if sp[i] in CENTRES else (j, i)
            psi, dpsi = ramp(used[k] - CENTRES[sp[k]] * F)
            g, dg = bonus(sp[k], used[k] - full[e][0])
            n = isqrt(squares[h] + a * _mul(a, psi))
            bs = b.nearest(a * F, n) if n else 0
            norm[e], share[e] = n, _mul(g, bs)
            if not n:
                continue
            big = _mul(_mul(share[e], bs), bs)
            factor[e] += 2 * share[e] - _mul(big, F + psi) - b.nearest(_mul(big, _mul(dpsi, _mul(tau[e], full[e][1]))), 2)
            for f in stars[h]:
                if f != e:
                    factor[f] -= _mul(b.nearest(rows[f][1] * F, n), _mul(share[e], bs))
            for f in stars[k]:
                if f != e:
                    rho = _mul(b.nearest(a * F, alpha(kinds[f])), full[f][1])
                    factor[f] += NU[kinds[f]] * (
                        _mul(dg, _mul(rho, bs)) - b.nearest(_mul(big, _mul(dpsi, rho)), 2)
                    )
        else:
            n = isqrt(squares[i] + squares[j] - a * a)
            norm[e] = n
            share[e] = b.nearest(a * F, n) if n else 0
            if not n:
                continue
            s2 = _mul(share[e], share[e])
            factor[e] += 2 * share[e]
            for f in stars[i] | stars[j]:
                factor[f] -= _mul(b.nearest(rows[f][1] * F, n), s2)

    kicks = [[0, 0, 0] for _ in sp]
    links: list[b.Edge] = []
    energy = 0
    for e, (rep, a, dr, da) in rows.items():
        i, j = e
        if i not in owners and j not in owners:
            continue
        d = edges[e]
        sq = b.dot(d, d)
        if i in owners:
            energy += rep - _mul(a, share[e])
            inner = PARAM[kinds[e]][3]
            if 2 * a > norm[e] and 10000 * sq < (inner * Q) ** 2:
                links.append(e)
        if not sq:
            continue
        slope = dr - _mul(da, factor[e])
        for k, component in enumerate(d):
            impulse = b.nearest(-slope * component, isqrt(sq) << 12)
            kicks[i][k] += impulse
            kicks[j][k] -= impulse
    for centre, group in arms.items():
        for u, v in combinations(group, 2):
            term = _bend(centre, u, v, kicks)
            if centre in owners:
                energy += term
    return b.Evaluation(energy << 19, tuple(sub.vector(*v) for v in kicks), tuple(sorted(links)))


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
        if not ({sp[i], sp[j]} == {N, b.O} and sheets[i if sp[i] == N else j] == 6)
    }
    owners = set(range(len(sp)))
    old, new = carbon._evaluate(sp, active, owners), pairs(sp, active, owners)
    kick = b.plus(b.plus(base.kick, old.kick, -1), new.kick)
    return b.Evaluation(base.potential - old.potential + new.potential, kick, new.bonds)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(mixed.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def root(self) -> str:
        # The inner "mixed" hash keeps law 23's personalization, as committed in
        # the contract and the 2027-01-01 run roots (mixed.Frame.root now
        # personalizes by the subclass domain, so it is spelled out here).
        h = blake2b(b"mixed" + bytes.fromhex(air.Frame.root(self)), digest_size=32, person=mixed.DOMAIN)
        h.update(self.seed.to_bytes(8, "little"))
        h.update(self.temperature.to_bytes(2, "little"))
        return blake2b(b"valence" + h.digest(), digest_size=32, person=DOMAIN).hexdigest()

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
class ValenceLaw(mixed.MixedLaw):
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
            raise ValueError("coarse valence genesis")
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
        return self.genesis(replace(original, p=p), band)


VALENCE_CHEMISTRY = ValenceLaw()
