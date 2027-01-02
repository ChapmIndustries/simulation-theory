"""Law 33. Effective NH well, N–H–H transfer and N3 exchange. See RM-55."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import isqrt, lcm
from typing import ClassVar

from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    blocks,
    carbon,
    coordination as co,
    mixed,
    nitrogen as air,
    nitrogen_competition as nc,
)
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 33, 0x434D0020, b"st-chem-v32"
AR, N, F, Q = 4, air.N, air.F, b.Q
MASS = (*carbon.MASS, 40907)
DEN = 1024 * b.U * lcm(*MASS)
SHIFT, EXCHANGE = b.nearest(F, 5), b.nearest(41 * F, 20)
mul = carbon._mul
Table = tuple[air.KindRow, ...]


def _relaxed(k: int) -> int:
    """Collinear law-30 energy + SHIFT. Isolated HH star and two competing edges."""
    s = b.nearest(k * Q, 200)
    hh = b.nearest(co._well8(0, b.nearest(k * b.S, 200))[0] * F, b.S)
    a = air.radial(0, s)[1]

    def energy(r: int) -> int:
        rep, att, _, _ = air.radial(3, r)
        return SHIFT + hh + rep + a - isqrt(a * a + att * att)

    lo, hi = 101 * Q // 100, 5 * Q // 4
    while hi - lo > 8:
        third = (hi - lo) // 3
        if energy(lo + third) < energy(hi - third):
            hi -= third
        else:
            lo += third
    return min(energy(i) for i in range(lo, hi + 1))


@cache
def bridge() -> Table:
    """Signed Hermite correction. Offset avoids the legacy nonnegative cubic clamp."""
    v = {k: _relaxed(k) for k in range(209, 341)}
    start = b.nearest(v[211] - v[209], 2)
    peak = b.nearest(-3297299 * F, 10**6)
    end = b.nearest(-3398039 * F, 10**6)
    values = [0] * 341
    for k in range(211, 340):
        if k < 236:
            i, width, a, z, g = k - 210, 26, v[210], peak, start
        else:
            i, width, a, z, g = k - 236, 104, peak, end, 0
        ease = b.nearest((z - a) * i * i * (3 * width - 2 * i), width**3)
        values[k] = a + ease + b.nearest(g * i * (width - i) ** 2, width**2) - v[k]
    return tuple(
        (2 * F + x, b.nearest(values[k + 1] - values[k - 1], 2) if 210 < k < 340 else 0, 0, 0)
        for k, x in enumerate(values)
    )


@cache
def argon() -> Table:
    """Inert N–Ar only. Shui et al., JCP 53 (1970), Table I, empirical U/k = 200 K."""
    with localcontext(Context(prec=70, rounding=ROUND_HALF_EVEN, flags=[], traps=[])):
        d = Decimal("0.01723466652429")
        rows: list[air.KindRow] = []
        for k in range(901):
            g = (Decimal("1.49") * (Decimal("3.18") - Decimal(k) / 200)).exp()
            v, dv = d * g * (g - 2), d * Decimal("2.98") * g * (1 - g) / 200
            t = Decimal(max(0, k - 700)) / 200
            w, dw = 1 - t**3 * (10 - 15 * t + 6 * t * t), -30 * t * t * (1 - t) ** 2 / 200
            rows.append((2 * F + round(w * v * F), round((w * dv + dw * v) * F), 0, 0))
        return tuple(rows)


def _sample(tab: Table, r: int) -> tuple[int, int]:
    k, t = divmod(200 * r, Q)
    if k + 1 >= len(tab):
        return 0, 0
    v, g = air._cubic(*tab[k][:2], *tab[k + 1][:2], t)
    return v - 2 * F, g


def _window(r: int, low: int, high: int) -> tuple[int, int]:
    if 100 * r <= low * Q:
        return F, 0
    if 100 * r >= high * Q:
        return 0, 0
    t = b.nearest((100 * r - low * Q) * 256, high - low)
    w = F - mul(mul(mul(t, t), t), 10 * F - 15 * t + 6 * mul(t, t))
    a = mul(t, F - t)
    return w, b.nearest(-3000 * mul(a, a), high - low)


def _three(r: int, s: int) -> tuple[int, int, int]:
    if 100 * abs(r - s) >= 65 * Q:
        return 0, 0, 0
    w, dw = _window(r, 145, 200)
    v, dv = _window(s, 145, 200)
    t = b.nearest((r - s) * 25600, 65)
    a = F - mul(t, t)
    z = mul(EXCHANGE, mul(mul(a, a), a))
    dz = mul(EXCHANGE, b.nearest(-600 * mul(t, mul(a, a)), 65))
    delta = mul(dz, mul(w, v))
    return mul(z, mul(w, v)), mul(z, mul(dw, v)) + delta, mul(z, mul(w, dv)) - delta


def _transfer(kicks: list[list[int]], h: int, n: int, other: int, u: b.Vector, v: b.Vector, r: int, s: int) -> int:
    """u and v point out from h. Project the angular gradient onto each tangent plane."""
    c, dc = _sample(bridge(), s)
    w, dw = _window(r, 135, 185)
    x = sub.vector(*(b.nearest(a * F, r) for a in u))
    y = sub.vector(*(b.nearest(a * F, s) for a in v))
    cosine = max(-F, min(F, sum(mul(a, z) for a, z in zip(x, y, strict=True))))
    a0 = b.nearest(F - cosine, 2)
    angle = mul(a0, a0)
    angular = -mul(mul(w, c), a0)
    for i, axis, back, radius, slope in (
        (n, x, y, r, mul(mul(dw, c), angle)),
        (other, y, x, s, mul(mul(w, dc), angle)),
    ):
        for k in range(3):
            tangent = back[k] - mul(cosine, axis[k])
            g = mul(slope, axis[k]) + b.nearest(mul(angular, tangent) * Q, radius)
            impulse = b.nearest(-g, 4096)
            kicks[i][k] += impulse
            kicks[h][k] -= impulse
    return mul(mul(w, c), angle)


def _chemical(sp: Species) -> Species:
    if AR not in sp:
        return sp
    if sp.count(AR) != 1 or any(s not in (N, AR) or type(s) is not int for s in sp):
        raise ValueError("only a single inert Ar in nitrogen")
    # A placeholder with no edges keeps permanent indices unchanged.
    return tuple(b.H if s == AR else s for s in sp)


def marks(sp: Species, seed: int, temperature: int) -> tuple[int, ...]:
    return nc.marks(_chemical(sp), seed, temperature)


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    return _evaluate(sp, edges, seed, temperature, ids, 2 * Q, _exchange, _transfer)


def _exchange(kicks: list[list[int]], h: int, n: int, other: int, u: b.Vector, v: b.Vector, r: int, s: int) -> int:
    val, dr, ds = _three(r, s)
    mixed._pulse(kicks, (n, h), u, r, dr)
    mixed._pulse(kicks, (other, h), v, s, ds)
    return val


Triple = Callable[[list[list[int]], int, int, int, b.Vector, b.Vector, int, int], int]


def _evaluate(
    sp: Species, edges: Graph, seed: int, temperature: int, ids: tuple[int, ...] | None,
    reach: int, exchange: Triple, transfer: Triple,
) -> b.Evaluation:
    active = edges if AR not in sp else {e: d for e, d in edges.items() if AR not in (sp[e[0]], sp[e[1]])}
    base = nc.evaluate(_chemical(sp), active, seed=seed, temperature=temperature, ids=ids)
    kicks = [list(v) for v in base.kick]
    nn: dict[int, list[tuple[b.Edge, int]]] = {}
    nh: list[tuple[int, int, b.Vector, int]] = []
    hh: dict[int, list[tuple[int, b.Vector, int]]] = {}
    extra = 0
    for e, d in edges.items():
        i, j = e
        a, z = sp[i], sp[j]
        if a not in (N, b.H, AR) or z not in (N, b.H, AR):
            continue
        r = isqrt(b.dot(d, d))
        if AR in (a, z):
            value, slope = _sample(argon(), r)
            extra += value
            mixed._pulse(kicks, e, d, r, slope)
        elif a == z == N and r < reach:
            for h in e:
                nn.setdefault(h, []).append((e, r))
        elif a == z == b.H and 105 * Q < r * 100 < 170 * Q:
            hh.setdefault(i, []).append((j, sub.vector(*(-x for x in d)), r))
            hh.setdefault(j, []).append((i, d, r))
        elif a != z and r * 100 < 185 * Q:
            w, dw = _window(r, 135, 185)
            extra += mul(SHIFT, w)
            mixed._pulse(kicks, e, d, r, mul(SHIFT, dw))
            if r:
                nh.append((j, i, d, r) if a == N else (i, j, sub.vector(*(-x for x in d)), r))
    for center, arms in nn.items():
        for (e, r), (f, s) in combinations(arms, 2):
            u0 = edges[e] if e[1] == center else sub.vector(*(-x for x in edges[e]))
            v0 = edges[f] if f[1] == center else sub.vector(*(-x for x in edges[f]))
            extra += exchange(kicks, center, sum(e) - center, sum(f) - center, u0, v0, r, s)
    for h, n, u, r in nh:
        for other, v, s in hh.get(h, []):
            extra += transfer(kicks, h, n, other, u, v, r, s)
    return b.Evaluation(base.potential + (extra << 19), tuple(sub.vector(*vec) for vec in kicks), base.bonds)


def neighbours(box: int, x: sub.Vecs) -> Graph:
    return b.neighbours(box, x, 9 * Q // 2 + 1)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(mixed.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)
    masses: ClassVar[tuple[int, ...]] = MASS

    def __post_init__(self) -> None:
        air.Frame.__post_init__(self)
        if self.box >= 28 * Q or (AR in self.species and self.box <= 9 * Q):
            raise ValueError("recombination box")
        marks(self.species, self.seed, self.temperature)

    def forces(self) -> b.Evaluation:
        graph = neighbours if AR in self.species else mixed.neighbours
        return evaluate(self.species, graph(self.box, self.x), seed=self.seed, temperature=self.temperature)


@dataclass(frozen=True, slots=True)
class Boundary(carbon.Boundary):
    frame_type: ClassVar[type[carbon.Frame]] = Frame


@dataclass(frozen=True, slots=True)
class Receipt(carbon.CarbonReceipt):
    domain: ClassVar[bytes] = DOMAIN
    ruleset: ClassVar[int] = RULESET
    boundary_type: ClassVar[type[carbon.Boundary]] = Boundary


@dataclass(frozen=True, slots=True)
class RecombinationLaw(mixed.MixedLaw):
    ID = LAW
    RULESET = RULESET
    DOMAIN = DOMAIN
    DEN = DEN
    State: ClassVar[type[carbon.Boundary]] = Boundary
    Receipt: ClassVar[type[carbon.CarbonReceipt]] = Receipt
    FrameType: ClassVar[type[carbon.Frame]] = Frame
    neighbours = staticmethod(neighbours)
    evaluate = staticmethod(evaluate)

    @staticmethod
    def potential(species: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000) -> int:
        return evaluate(species, edges, seed=seed, temperature=temperature).potential

    def genesis(self, frame: carbon.Frame, band: int | Fraction) -> carbon.Boundary:
        if type(frame) is not self.FrameType or frame.tick:
            raise ValueError("fine genesis")
        return self.State(frame, _energy(frame), blocks._band(band))

    def audit_block(self, state: carbon.Boundary) -> carbon.CarbonReceipt:
        if type(state) is not self.State:
            raise ValueError("recombination state")
        f = state.frame
        values: list[int] = []
        for i in range(self.N + 1):
            if i:
                f = f.step()
            value = _energy(f)
            if (not f.tick and value != state.reference) or abs(value - state.reference) > DEN * state.band:
                raise ValueError("recombination energy")
            if f.momentum() != state.frame.momentum():
                raise ValueError("momentum")
            values.append(value)
        return self.Receipt(self.State(f, state.reference, state.band), state.root(), tuple(values))


def _energy(f: carbon.Frame) -> int:
    value = f.energy() * DEN
    if value.denominator != 1:
        raise ArithmeticError("energy denominator")
    return value.numerator


NITROGEN_RECOMBINATION = RecombinationLaw()
