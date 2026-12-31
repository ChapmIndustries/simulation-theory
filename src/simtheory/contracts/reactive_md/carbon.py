"""CARBON (18) and HOCO_SADDLE (19). Local H/O/N/C bonds.

The registration and calibration are in runs/2026-12-30_rm27*. The frame
shares law 15's encoding, periodic halo, leapfrog and exact energy units.
Arithmetic specific to this surface is explicit, including rounding order.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from hashlib import blake2b
from itertools import combinations
from math import isqrt, lcm
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import blocks as blk
from simtheory.contracts.reactive_md import nitrogen as air

LAW, RULESET, DOMAIN = 18, 0x434D0011, b"st-chem-v17"
SADDLE_ID, SADDLE_RULESET, SADDLE_DOMAIN = 19, 0x434D0012, b"st-chem-v18"
C, Q, F = 3, b.Q, air.F
MASS = (*air.MASS, 12288)
DEN = 1024 * b.U * lcm(*MASS)
CH, CO, CN, CC = range(6, 10)
KINDS = tuple((*row, k) for row, k in zip(air.KINDS, (CH, CO, CN), strict=True)) + ((CH, CO, CN, CC),)
PARAM = (
    *air.PARAM,
    ("3.643156400", "1.1199", "2858.5", 140, 190),
    ("11.245021420", "1.128323", "2169.81358", 150, 200),
    ("7.851834", "1.17182", "2068.59", 150, 200),
    ("6.359316", "1.24253", "1854.71", 160, 200),
)
A0 = b.nearest(44192422881 * F, 10**9)
B = b.nearest(12928893272 * F, 10**9)


@cache
def table(kind: int) -> tuple[air.KindRow, ...]:
    if type(kind) is not int or not 0 <= kind < len(PARAM):
        raise ValueError("pair kind")
    return air.table(kind) if kind < CH else air._knots(PARAM[kind], kind - CH, C)


def radial(kind: int, r: int) -> air.KindRow:
    """R, A, R', A' in Q40, switched to zero at the outer radius."""
    if type(r) is not int or r < 0:
        raise ValueError("distance")
    rows = table(kind)
    k, t = divmod(200 * r, Q)
    if k + 1 >= len(rows):
        return 0, 0, 0, 0
    v, dv, a, da = rows[k]
    z, dz, h, dh = rows[k + 1]
    rep, dr = air._cubic(v, dv, z, dz, t)
    att, df = air._cubic(a, da, h, dh, t)
    return rep, att, dr, df


def _mul(x: int, y: int) -> int:
    return b.nearest(x * y, F)


@dataclass(frozen=True, slots=True)
class _Arm:
    oxygen: int
    d: b.Vector
    r: int
    w: int
    dw: int

    def unit(self, k: int) -> int:
        return b.nearest(self.d[k] * F, self.r)


def _bend(center: int, u: _Arm, v: _Arm, kicks: list[list[int]]) -> int:
    """Differentiate B W₁ W₂ cos θ with d = x_C − x_O on both arms."""
    c = max(-F, min(F, b.nearest(b.dot(u.d, v.d) * F, u.r * v.r)))
    angular = _mul(B, _mul(u.w, v.w))
    for i, j in ((u, v), (v, u)):
        radial_part = _mul(_mul(B, _mul(i.dw, j.w)), c)
        for k in range(3):
            h = i.unit(k)
            g = _mul(radial_part, h) + b.nearest(_mul(angular, j.unit(k) - _mul(c, h)) * Q, i.r)
            impulse = b.nearest(-g, 4096)
            kicks[center][k] += impulse
            kicks[i.oxygen][k] -= impulse
    return _mul(angular, c)


def _evaluate(sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int]) -> b.Evaluation:
    rows: dict[b.Edge, air.KindRow] = {}
    stars: list[set[b.Edge]] = [set() for _ in sp]
    arms: dict[int, list[_Arm]] = {}
    for e, d in edges.items():
        i, j = e
        kind = KINDS[sp[i]][sp[j]]
        r = isqrt(b.dot(d, d))
        row = radial(kind, r)
        if not any(row):
            continue
        rows[e] = row
        stars[i].add(e)
        stars[j].add(e)
        if kind == CO and row[1] and r:
            center, oxygen = (i, j) if sp[i] == C else (j, i)
            arm = d if center == i else sub.vector(*(-x for x in d))
            t = min(F, b.nearest(row[1] * F, A0))
            w = _mul(t, 2 * F - t)
            dw = _mul(2 * (F - t), b.nearest(row[3] * F, A0))
            arms.setdefault(center, []).append(_Arm(oxygen, arm, r, w, dw))

    adjacent = {e: stars[e[0]] | stars[e[1]] for e in rows}
    norm = {e: isqrt(sum(rows[h][1] ** 2 for h in group)) for e, group in adjacent.items()}
    share = {e: b.nearest(row[1] * F, norm[e]) if norm[e] else 0 for e, row in rows.items()}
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
            inner = PARAM[KINDS[sp[i]][sp[j]]][3]
            if 2 * a > norm[e] and 10000 * sq < (inner * Q) ** 2:
                links.append(e)
        if not sq:
            continue
        # Each affected norm contributes once, including e's own norm.
        factor = 2 * share[e] - sum(
            _mul(b.nearest(a * F, norm[h]), _mul(share[h], share[h]))
            for h in adjacent[e] if norm[h]
        )
        slope = dr - _mul(da, factor)
        for k, component in enumerate(d):
            impulse = b.nearest(-slope * component, isqrt(sq) << 12)
            kicks[i][k] += impulse
            kicks[j][k] -= impulse
    for center, group in arms.items():
        for u, v in combinations(group, 2):
            term = _bend(center, u, v, kicks)
            if center in owners:
                energy += term
    return b.Evaluation(energy << 19, tuple(sub.vector(*v) for v in kicks), tuple(sorted(links)))


@dataclass(frozen=True, slots=True)
class Frame(air.Frame):
    masses: ClassVar[tuple[int, ...]] = MASS
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def forces(self) -> b.Evaluation:
        return air._local(self.species, self.x, self.box, _evaluate)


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


def _corrected(sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int]) -> b.Evaluation:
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
                        if center in owners:
                            energy += term
    return b.Evaluation(old.potential + (energy << 19), tuple(sub.vector(*v) for v in kicks), old.bonds)


@dataclass(frozen=True, slots=True)
class HocoFrame(Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (SADDLE_DOMAIN, SADDLE_RULESET, SADDLE_ID)

    def forces(self) -> b.Evaluation:
        return air._local(self.species, self.x, self.box, _corrected, HALO)



def _energy(f: Frame) -> int:
    value = f.energy() * DEN
    if value.denominator != 1:
        raise ArithmeticError("carbon energy denominator")
    return value.numerator


@dataclass(frozen=True, slots=True)
class Boundary:
    frame: Frame
    reference: int
    band: Fraction
    frame_type: ClassVar[type[Frame]] = Frame

    def __post_init__(self) -> None:
        if type(self.frame) is not self.frame_type or self.frame.tick % blk.N or type(self.reference) is not int:
            raise ValueError("carbon boundary")
        if type(self.band) is not Fraction:
            raise ValueError("exact energy band")
        blk._band(self.band)

    @property
    def height(self) -> int:
        return self.frame.tick // blk.N

    def root(self) -> str:
        h = blake2b(b"state" + bytes.fromhex(self.frame.root()), person=self.frame.identity[0], digest_size=32)
        for v in (self.reference, self.band.numerator, self.band.denominator):
            h.update(blk._integer(v))
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class CarbonReceipt:
    state: Boundary
    parent: str
    energies: tuple[int, ...]
    domain: ClassVar[bytes] = DOMAIN
    ruleset: ClassVar[int] = RULESET
    boundary_type: ClassVar[type[Boundary]] = Boundary

    @property
    def counts(self) -> tuple[int, ...]:
        return (blk.N,) * len(self.state.frame.x)

    def root(self) -> str:
        if type(self.state) is not self.boundary_type or type(self.parent) is not str or len(self.parent) != 64:
            raise ValueError("carbon receipt")
        if any(c not in "0123456789abcdef" for c in self.parent):
            raise ValueError("parent")
        if type(self.energies) is not tuple or len(self.energies) != blk.N + 1 or any(type(v) is not int for v in self.energies):
            raise ValueError("energy vector")
        h = blake2b(b"receipt" + bytes.fromhex(self.parent + self.state.root()), person=self.domain, digest_size=32)
        h.update(bytes(self.counts))
        for v in self.energies:
            h.update(blk._integer(v))
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class CarbonLaw:
    ID = LAW
    RULESET = RULESET
    DOMAIN = DOMAIN
    State: ClassVar[type[Boundary]] = Boundary
    Receipt: ClassVar[type[CarbonReceipt]] = CarbonReceipt
    FrameType: ClassVar[type[Frame]] = Frame
    N = blk.N
    DEN = DEN

    @classmethod
    def forces(cls, frame: Frame) -> b.Evaluation:
        if type(frame) is not cls.FrameType:
            raise ValueError("carbon frame")
        return frame.forces()

    @staticmethod
    def potential(species: air.Species, edges: dict[b.Edge, b.Vector]) -> int:
        if type(species) is not tuple or any(type(s) is not int or not 0 <= s < len(MASS) for s in species):
            raise ValueError("carbon species")
        return _evaluate(species, edges, set(range(len(species)))).potential

    def genesis(self, frame: Frame, band: int | Fraction) -> Boundary:
        if type(frame) is not self.FrameType or frame.tick:
            raise ValueError("fine genesis")
        return self.State(frame, _energy(frame), blk._band(band))

    def start(self, original: Frame, band: int | Fraction) -> Boundary:
        if type(original) is not self.FrameType or original.tick:
            raise ValueError("coarse genesis")
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
        return self.genesis(self.FrameType(original.box, original.species, original.x, p), band)

    def audit_block(self, state: Boundary) -> CarbonReceipt:
        if type(state) is not self.State:
            raise ValueError("carbon state")
        f = state.frame
        values: list[int] = []
        for i in range(self.N + 1):
            if i:
                f = f.step()
            value = _energy(f)
            if not f.tick and value != state.reference:
                raise ValueError("genesis energy")
            if abs(value - state.reference) > DEN * state.band or f.momentum() != state.frame.momentum():
                raise ValueError("carbon conservation")
            values.append(value)
        return self.Receipt(self.State(f, state.reference, state.band), state.root(), tuple(values))

    def apply_block(self, state: Boundary) -> Boundary:
        return self.audit_block(state).state

    def verify(self, state: Boundary, receipt: CarbonReceipt) -> Boundary:
        if type(state) is not self.State or type(receipt) is not self.Receipt:
            raise ValueError("carbon receipt")
        receipt.root()
        if receipt.parent != state.root() or receipt != self.audit_block(state):
            raise ValueError("carbon replay")
        return receipt.state

    def undo(self, receipt: CarbonReceipt) -> Boundary:
        if type(receipt) is not self.Receipt:
            raise ValueError("carbon receipt")
        receipt.root()
        child = receipt.state
        f = child.frame
        for _ in range(self.N):
            f = f.undo()
        parent = self.State(f, child.reference, child.band)
        self.verify(parent, receipt)
        return parent


CARBON = CarbonLaw()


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
