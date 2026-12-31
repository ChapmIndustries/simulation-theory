"""Law 15 with the 2026-12-30 erratum (CB).

Copy of the frozen BE oracle with three production-informed changes.
No project imports. A frame is already staggered. This
module does not sample starts, classify products or issue receipts.
Lengths are Q32 Å, pair values Q40 eV, V Q59 eV. J is a half kick.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import isqrt
from typing import NamedTuple

Q = 1 << 32
F = 1 << 40
MASS = (1032, 16383, 14339)
_U = ("1.00794", "15.9994", "14.003074")
# D, r0, wavenumber, first and last switch knots in units of 1/200 Å
_DATA = (
    ("4.7446", "0.74144", "4401.21", 220, 340),
    ("4.621", "0.96966", "3737.76", 260, 360),
    ("5.213", "1.20752", "1580.19", 320, 400),
    ("3.598039", "1.03621", "3282.27", 270, 370),
    ("6.624661", "1.15077", "1904.204", 300, 400),
    ("9.905180", "1.097685", "2358.57", 290, 400),
)
_PAIRS = ((0, 0), (0, 1), (1, 1), (0, 2), (1, 2), (2, 2))
Vec = tuple[int, int, int]
Vectors = tuple[Vec, ...]
Species = tuple[int, ...]


class Samples(NamedTuple):
    rep: int
    dr: int
    att: int
    da: int


def nearest(n: int, d: int) -> int:
    """Round a signed numerator over a positive denominator, ties to even."""
    q, rem = divmod(n, d)
    return q + (2 * rem > d or (2 * rem == d and q % 2 == 1))


def kind(a: int, b: int) -> int:
    lo, hi = (a, b) if a <= b else (b, a)
    return hi * (hi + 1) // 2 + lo


@cache
def knots(k: int) -> tuple[Samples, ...]:
    """Calculate knot values and slopes per interval, privately rounded."""
    ds, rs, ws, on, off = _DATA[k]
    i, j = _PAIRS[k]
    rows: list[Samples] = []
    with localcontext(Context(prec=70, rounding=ROUND_HALF_EVEN)):
        d, re, wave = map(Decimal, (ds, rs, ws))
        m, n = Decimal(_U[i]), Decimal(_U[j])
        mu = m * n / (m + n)
        pi = Decimal("3.14159265358979323846264338327950288")
        a = (
            2
            * pi
            * Decimal("2.99792458")
            * wave
            * (mu * Decimal("1.66053906660e-27") / (2 * d * Decimal("1.602176634e-19"))).sqrt()
        )
        for index in range(off + 1):
            g = (a * (re - Decimal(index) / 200)).exp()
            t = Decimal(max(0, index - on)) / (off - on)
            w = 1 - t**3 * (10 - 15 * t + 6 * t**2)
            dw = -30 * t**2 * (1 - t) ** 2 / (off - on)
            raw = (d * g * g * w, d * g * g * (dw - a * w / 100), 2 * d * g * w, 2 * d * g * (dw - a * w / 200))
            rows.append(Samples(*(round(x * F) for x in raw)))
    return tuple(rows)


def _cubic(left: int, dl: int, right: int, dr: int, t: int) -> tuple[int, int]:
    """Horner in the local coordinate t/Q. Return slope per interval."""
    a = dl + dr - 2 * (right - left)
    b = right - left - dl - a
    value = left + (dl + (b + a * t // Q) * t // Q) * t // Q
    slope = dl + (2 * b + 3 * a * t // Q) * t // Q
    return max(value, 0), slope


def radial(k: int, distance: int) -> Samples:
    index, t = divmod(200 * distance, Q)
    if index >= _DATA[k][4]:
        return Samples(0, 0, 0, 0)
    table = knots(k)
    lft, rgt = table[index], table[index + 1]
    r, dr = _cubic(lft.rep, lft.dr, rgt.rep, rgt.dr, t)
    a, da = _cubic(lft.att, lft.da, rgt.att, rgt.da, t)
    return Samples(r, dr, a, da)


def image(x: Vec, y: Vec, box: int) -> Vec:
    half = box // 2
    return ((x[0] - y[0] + half) % box - half, (x[1] - y[1] + half) % box - half, (x[2] - y[2] + half) % box - half)


class _Edge(NamedTuple):
    i: int
    j: int
    delta: Vec
    length: int
    sample: Samples


def _edges(box: int, s: Species, x: Vectors, sites: list[int]) -> list[_Edge]:
    edges: list[_Edge] = []
    for i, j in combinations(sorted(sites), 2):
        d = image(x[i], x[j], box)
        squared = d[0] ** 2 + d[1] ** 2 + d[2] ** 2
        # Null rows still participate in the equal-norm test.
        if squared <= (2 * Q + 1) ** 2:
            r = isqrt(squared)
            edges.append(_Edge(i, j, d, r, radial(kind(s[i], s[j]), r)))
    return edges


def _local(edges: list[_Edge], own: set[int], impulses: list[list[int]]) -> int:
    """Accumulate just home endpoints and their lower-index shares."""
    incident: dict[int, set[int]] = {}
    for p, edge in enumerate(edges):
        incident.setdefault(edge.i, set()).add(p)
        incident.setdefault(edge.j, set()).add(p)
    touching = [incident[e.i] | incident[e.j] for e in edges]
    squares = [e.sample.att**2 for e in edges]
    z = [sum(squares[q] for q in group) for group in touching]
    norms = [isqrt(v) for v in z]
    energy = 0
    for p, (i, j, d, r, pair) in enumerate(edges):
        if i not in own and j not in own:
            continue
        if i in own:
            energy += pair.rep - (nearest(squares[p], norms[p]) if norms[p] else 0)
        if not r:
            continue
        b = 0
        if pair.att:
            scale = F * pair.att
            direct = nearest(scale, norms[p])
            b = direct
            if any(z[q] != z[p] for q in touching[p]):
                # Each touching group contains p, so z[q] is positive.
                b = 2 * direct - sum(nearest(scale * squares[q], norms[q] * z[q]) for q in touching[p])
        # Derivatives are per interval. Convert before rounding the product.
        slope = 200 * pair.dr - nearest(200 * pair.da * b, F)
        for axis, dx in enumerate(d):
            impulse = nearest(-slope * dx, 4096 * r)
            if i in own:
                impulses[i][axis] += impulse
            if j in own:
                impulses[j][axis] -= impulse
    return energy << 19


def evaluate(box: int, s: Species, x: Vectors) -> tuple[int, Vectors]:
    """Return (V, J). Each owner reads only a periodic one-cell halo."""
    if box < 7 * Q or box % 2 or box >= 1 << 63 or len(s) != len(x):
        raise ValueError("invalid box or site count")
    side = box // (7 * Q)
    bins: dict[Vec, list[int]] = {}
    for i, (a, (u, v, w)) in enumerate(zip(s, x, strict=True)):
        if a not in (0, 1, 2) or min(u, v, w) < 0 or max(u, v, w) >= box:
            raise ValueError("noncanonical species or position")
        cell = (u * side // box, v * side // box, w * side // box)
        bins.setdefault(cell, []).append(i)
    impulses = [[0, 0, 0] for _ in s]
    energy = 0
    for (u, v, w), residents in bins.items():
        if len(bins) == 1:
            sites = residents
        else:
            halo = {((u + a) % side, (v + b) % side, (w + c) % side) for a, b, c in product((-1, 0, 1), repeat=3)}
            sites = [i for cell in halo for i in bins.get(cell, [])]
        energy += _local(_edges(box, s, x, sites), set(residents), impulses)
    return energy, tuple((a, b, c) for a, b, c in impulses)


def _kick(p: Vectors, j: Vectors, sign: int) -> Vectors:
    return tuple((a + sign * u, b + sign * v, c + sign * w) for (a, b, c), (u, v, w) in zip(p, j, strict=True))


def _drift(box: int, s: Species, x: Vectors, p: Vectors, sign: int) -> Vectors:
    out: list[Vec] = []
    for a, (u, v, w), (px, py, pz) in zip(s, x, p, strict=True):
        d = 128 * MASS[a]
        out.append(
            ((u + sign * nearest(px, d)) % box, (v + sign * nearest(py, d)) % box, (w + sign * nearest(pz, d)) % box)
        )
    return tuple(out)


@dataclass(frozen=True, slots=True)
class Frame:
    box: int
    s: Species
    x: Vectors
    p: Vectors
    tick: int = 0

    def __post_init__(self) -> None:
        if not 0 <= self.tick < 1 << 64 or len(self.p) != len(self.s) or len(self.x) != len(self.s):
            raise ValueError("frame shape or tick")

    def step(self) -> "Frame":
        j = evaluate(self.box, self.s, self.x)[1]
        p = _kick(self.p, j, 2)
        return Frame(self.box, self.s, _drift(self.box, self.s, self.x, p, 1), p, self.tick + 1)

    def undo(self) -> "Frame":
        x = _drift(self.box, self.s, self.x, self.p, -1)
        j = evaluate(self.box, self.s, x)[1]
        return Frame(self.box, self.s, x, _kick(self.p, j, -2), self.tick - 1)

    def cross(self) -> Fraction:
        v, j = evaluate(self.box, self.s, self.x)
        total = Fraction(v)
        for a, p, q in zip(self.s, self.p, _kick(self.p, j, 2), strict=True):
            total += Fraction(sum(u * w for u, w in zip(p, q, strict=True)), 1024 * MASS[a])
        return total / (1 << 59)
