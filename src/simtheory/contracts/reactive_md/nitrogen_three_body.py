"""Law 34. Local N3 exchange and stretched-arm attraction, wider NHH transfer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, mixed, nitrogen_recombination as nr
from simtheory.contracts.reactive_md.coordination import Graph, Species

LAW, RULESET, DOMAIN = 34, 0x434D0021, b"st-chem-v33"
F, Q, REACH = nr.F, b.Q, 5 * b.Q // 2
mul, window = nr.mul, nr._window
Kicks = list[list[int]]
Term = tuple[int, int, int, int]


def _loose(r: int) -> tuple[int, int]:
    a, da = window(r, 135, 180)
    w, dw = window(r, 180, 250)
    return mul(F - a, w), mul(F - a, dw) - mul(da, w)


def _three(r: int, s: int, cosine: int) -> Term:
    """Return energy and derivatives wrt r, s and cos(theta), all Q40."""
    w, dw = window(r, 140, 195)
    v, dv = window(s, 140, 195)
    d = (r - s) * 256
    c = cosine + F // 2
    k = 8 * F if c < 0 else F // 2
    a = b.nearest(8 * F, 5)
    z = b.nearest(9 * F, 5) + mul(a, mul(d, d)) + mul(k, mul(c, c))
    slope = mul(2 * a, d)
    x, dx = _loose(r)
    y, dy = _loose(s)
    tail = -b.nearest(2 * F, 25)
    weight = mul(w, v)
    return (
        mul(z, weight) + mul(tail, mul(x, y)),
        mul(z, mul(dw, v)) + mul(slope, weight) + mul(tail, mul(dx, y)),
        mul(z, mul(w, dv)) - mul(slope, weight) + mul(tail, mul(x, dy)),
        mul(mul(2 * k, c), weight),
    )


def _bridge(r: int, s: int, cosine: int) -> Term:
    c, dc = nr._sample(nr.bridge(), s)
    w, dw = window(r, 135, 185)
    a, da = window(s, 105, 118)
    v, dv = window(s, 118, 170)
    c += b.nearest(mul(F - a, v), 8)
    dc += b.nearest(mul(F - a, dv) - mul(da, v), 8)
    q = b.nearest(F - cosine, 2)
    gate = mul(mul(q, q), 3 * F - 2 * q)
    grad = -3 * mul(q, F - q)
    return mul(mul(w, c), gate), mul(mul(dw, c), gate), mul(mul(w, dc), gate), mul(mul(w, c), grad)


def _apply(kicks: Kicks, h: int, i: int, j: int, u: b.Vector, v: b.Vector, r: int, s: int, nn: bool) -> int:
    if not (r and s):
        raise ValueError("coincident triplet")
    x = sub.vector(*(b.nearest(a * F, r) for a in u))
    y = sub.vector(*(b.nearest(a * F, s) for a in v))
    cos = max(-F, min(F, sum(mul(a, z) for a, z in zip(x, y, strict=True))))
    value, dr, ds, dc = (_three if nn else _bridge)(r, s, cos)
    for site, axis, other, radius, slope in ((i, x, y, r, dr), (j, y, x, s, ds)):
        for k in range(3):
            tangent = other[k] - mul(cos, axis[k])
            g = mul(slope, axis[k]) + b.nearest(mul(dc, tangent) * Q, radius)
            impulse = b.nearest(-g, 4096)
            kicks[site][k] += impulse
            kicks[h][k] -= impulse
    return value


def _exchange(kicks: Kicks, h: int, i: int, j: int, u: b.Vector, v: b.Vector, r: int, s: int) -> int:
    return _apply(kicks, h, i, j, u, v, r, s, True)


def _transfer(kicks: Kicks, h: int, i: int, j: int, u: b.Vector, v: b.Vector, r: int, s: int) -> int:
    return _apply(kicks, h, i, j, u, v, r, s, False)


def evaluate(
    sp: Species, edges: Graph, *, seed: int = 0, temperature: int = 2000, ids: tuple[int, ...] | None = None
) -> b.Evaluation:
    return nr._evaluate(sp, edges, seed, temperature, ids, REACH, _exchange, _transfer)


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(nr.Frame):
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def forces(self) -> b.Evaluation:
        graph = nr.neighbours if nr.AR in self.species else mixed.neighbours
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
class ThreeBodyLaw(nr.RecombinationLaw):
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


NITROGEN_THREE_BODY = ThreeBodyLaw()
