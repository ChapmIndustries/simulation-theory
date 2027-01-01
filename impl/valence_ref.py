"""Independent law 27 evaluator from the written contracts at 769fa89.

The missing carbon Morse inputs are data, supplied by the caller. The one
shared force input is the unchanged law 20 non-pair increment on A. No
simtheory imports. All sites are owners in the law 23 periodic microbox.
"""

from collections.abc import Callable, Mapping
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from functools import cache
from hashlib import blake2b
from itertools import combinations, product
from math import isqrt, prod
from typing import NamedTuple

H, O, N, C = range(4)
Q, F, U, S = 1 << 32, 1 << 40, 1 << 59, 1 << 96
Vec = tuple[int, int, int]
Sites = tuple[int, ...]
Key = tuple[int, int]
Graph = dict[Key, Vec]
VAL = {N: 3, C: 4}
UNITS = {(H, N): 1, (O, N): 2, (N, N): 3, (H, C): 1, (O, C): 2, (N, C): 3, (C, C): 1}


def R(a: int, b: int) -> int:
    whole, rem = divmod(a, b)
    return whole + int(2 * rem > b or (2 * rem == b and whole % 2 == 1))


def M(x: int, y: int) -> int:
    return R(x * y, F)


BETA = {N: R(94220757 * F, 10**9), C: R(118408799 * F, 10**9)}
HALO = R(252 * Q, 100) + 1


def dot(u: Vec, v: Vec) -> int:
    return sum(a * b for a, b in zip(u, v))


def rev(u: Vec) -> Vec:
    return -u[0], -u[1], -u[2]


def graph(sites: Sites, xyz: tuple[Vec, ...], box: int) -> Graph:
    if type(box) is not int or box % 2 or not 7 * Q <= box < 28 * Q:
        raise ValueError("law 23 box")
    if len(xyz) != len(sites) or any(type(t) is not int or t not in range(4) for t in sites):
        raise ValueError("species")
    if any(len(v) != 3 or any(type(x) is not int or not 0 <= x < box for x in v) for v in xyz):
        raise ValueError("positions")
    # At most three cells along each axis. The 27-cell halo covers all sites.
    edges: Graph = {}
    for i, j in combinations(range(len(sites)), 2):
        x, y, z = ((a - b + box // 2) % box - box // 2 for a, b in zip(xyz[i], xyz[j]))
        d = (x, y, z)
        if dot(d, d) <= HALO**2:
            edges[i, j] = d
    return edges


class Result(NamedTuple):
    potential: int
    kick: tuple[Vec, ...]
    bonds: tuple[Key, ...] = ()


class Sum:
    def __init__(self, count: int) -> None:
        self.v = 0
        self.j = [[0, 0, 0] for _ in range(count)]

    def push(self, key: Key, axis: int, value: int) -> None:
        i, j = key
        self.j[i][axis] += value
        self.j[j][axis] -= value

    def project(self, key: Key, d: Vec, slope: int) -> None:
        r = isqrt(dot(d, d))
        if r:
            for axis, x in enumerate(d):
                self.push(key, axis, R(-slope * x, 4096 * r))

    def add(self, term: Result, sign: int = 1) -> None:
        self.v += sign * term.potential
        for dst, src in zip(self.j, term.kick, strict=True):
            for axis, value in enumerate(src):
                dst[axis] += sign * value

    def result(self, bonds: tuple[Key, ...] = ()) -> Result:
        return Result(self.v, tuple((a, b, c) for a, b, c in self.j), bonds)


class Morse(NamedTuple):
    depth: str
    re: str
    nu: str
    low: int
    high: int


DATA = {
    (H, H): Morse("4.7446", "0.74144", "4401.21", 110, 170),
    (H, O): Morse("4.621", "0.96966", "3737.76", 130, 180),
    (O, O): Morse("5.213", "1.20752", "1580.19", 160, 200),
    (H, N): Morse("3.598039", "1.03621", "3282.27", 135, 185),
    (O, N): Morse("6.624661", "1.15077", "1904.204", 150, 200),
    (N, N): Morse("9.905180", "1.097685", "2358.57", 145, 200),
}


class Row(NamedTuple):
    rep: int
    dr: int
    a: int
    da: int


@cache
def knots(spec: Morse, first: str, second: str) -> tuple[Row, ...]:
    # Decimal is used solely to compile immutable constants (law 21).
    table: list[Row] = []
    with localcontext(
        Context(prec=70, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999, clamp=0, capitals=1, flags=[], traps=[])
    ):
        u, v, de, r0, nu = map(Decimal, (first, second, spec.depth, spec.re, spec.nu))
        mu = u * v / (u + v)
        pi = Decimal("3.14159265358979323846264338327950288")
        a = (
            2
            * pi
            * Decimal("2.99792458")
            * nu
            * (mu * Decimal("1.66053906660e-27") / (2 * de * Decimal("1.602176634e-19"))).sqrt()
        )
        length = 2 * (spec.high - spec.low)
        for k in range(2 * spec.high + 1):
            g = (-a * (Decimal(k) / 200 - r0)).exp()
            t = Decimal(max(0, k - 2 * spec.low)) / length
            w = 1 - t**3 * (10 - 15 * t + 6 * t * t)
            dw = -30 * t * t * (1 - t) ** 2 / length
            p, b = de * g * g, 2 * de * g
            vals = (w * p, (dw - a * w / 100) * p, w * b, (dw - a * w / 200) * b)
            table.append(Row(*(round(x * F) for x in vals)))
    return tuple(table)


def interpolate(rows: tuple[Row, ...], r: int) -> Row:
    k, t = divmod(200 * r, Q)
    if k + 1 >= len(rows):
        return Row(0, 0, 0, 0)

    def hermite(x: int, u: int, y: int, v: int) -> tuple[int, int]:
        c = 2 * (x - y) + u + v
        b = 3 * (y - x) - 2 * u - v
        return max(0, x + (u + (b + c * t // Q) * t // Q) * t // Q), 200 * (u + (2 * b + 3 * c * t // Q) * t // Q)

    p, dp, a, da = rows[k]
    b, db, h, dh = rows[k + 1]
    return Row(*hermite(p, dp, b, db), *hermite(a, da, h, dh))


class Tables:
    def __init__(self, carbon: Mapping[Key, Morse], mass_c: str) -> None:
        self.spec = {**DATA, **carbon}
        masses = ("1.00794", "15.9994", "14.003074", mass_c)
        self.rows: dict[Key, tuple[Row, ...]] = {}
        self.alpha: dict[Key, int] = {}
        for key, spec in self.spec.items():
            i, j = key
            rows = knots(spec, masses[i], masses[j])
            self.rows[key] = rows
            num, den = Decimal(spec.re).as_integer_ratio()
            self.alpha[key] = interpolate(rows, R(num * Q, den)).a

    def row(self, kind: Key, r: int) -> Row:
        return interpolate(self.rows[kind], r)


def kind(sites: Sites, e: Key) -> Key:
    i, j = e
    return min(sites[i], sites[j]), max(sites[i], sites[j])


def fullness(a: int, alpha: int) -> tuple[int, int]:
    z = max(0, F - R(a * F, alpha))
    return F - M(M(z, z), z), 3 * M(z, z)


def penalty(excess: int) -> tuple[int, int]:
    if excess <= 0:
        return 0, 0
    if excess < F // 2:
        return 4 * M(excess, excess), 8 * excess
    return 4 * excess - F, 4 * F


def gain(center: int, others: int) -> tuple[int, int]:
    limit, b = VAL[center] - 1, BETA[center]
    q = max(0, F - R(others, limit))
    return F + M(b, F - M(q, q)), M(b, R(2 * q, limit))


class Star:
    """Sparse incidence lists. Denominators are computed from squared amplitudes."""

    def __init__(self, sites: Sites, edges: Graph, tables: Tables) -> None:
        self.sites, self.edges, self.tables = sites, edges, tables
        self.arms: list[set[Key]] = [set() for _ in sites]
        self.row: dict[Key, Row] = {}
        self.nu: dict[Key, int] = {}
        self.alpha: dict[Key, int] = {}
        self.w: dict[Key, int] = {}
        self.dw: dict[Key, int] = {}
        self.p = [0] * len(sites)
        self.hydride: dict[Key, Key] = {}
        for e, d in edges.items():
            t = kind(sites, e)
            self.row[e] = tables.row(t, isqrt(dot(d, d)))
            self.nu[e] = UNITS.get(t, 0)
            self.alpha[e] = tables.alpha[t]
            self.w[e], self.dw[e] = fullness(self.row[e].a, self.alpha[e])
            for i in e:
                self.arms[i].add(e)
                if sites[i] in VAL:
                    self.p[i] += self.nu[e] * self.w[e]
            if t in ((H, N), (H, C)):
                i, j = e
                self.hydride[e] = (j, i) if sites[i] == H else (i, j)
        self.both = {e: self.arms[e[0]] | self.arms[e[1]] for e in edges}
        self.square = {e: self.sumsq(arms) for e, arms in self.both.items()}

    def sumsq(self, arms: set[Key]) -> int:
        return sum(self.row[e].a ** 2 for e in arms)


def terms(star: Star) -> tuple[dict[Key, int], dict[Key, int], dict[Key, int]]:
    """Energy credits, positive-attraction derivatives and norms.

    Differentiate each credit, then scatter to the argument amplitudes.
    Round each independent chain rule contribution once. Use the inherited
    single division for ordinary credits. These are explicit choices where
    v0.1 refers to the implementation instead of specifying Q40 operations.
    """
    credit = dict.fromkeys(star.edges, 0)
    factor = dict.fromkeys(star.edges, 0)
    norm: dict[Key, int] = {}
    for e, row in star.row.items():
        a = row.a
        if e not in star.hydride:
            b = star.square[e]
            norm[e] = n = isqrt(b)
            if a:
                credit[e] = R(a * a, n)
                factor[e] += 2 * R(a * F, n)
                for j in star.both[e]:
                    factor[j] -= R(F * a * a * star.row[j].a, n * b)
            continue
        k, h = star.hydride[e]
        typ = star.sites[k]
        psi, dp = penalty(star.p[k] - VAL[typ] * F)
        g, dg = gain(typ, star.p[k] - star.w[e])
        b = star.sumsq(star.arms[h]) + a * M(a, psi)
        norm[e] = n = isqrt(b)
        if not a:
            continue
        share = M(g, R(a * F, n))
        credit[e] = M(a, share)
        factor[e] += 2 * share - R(g * a**3 * psi, F * n * b)
        # S_h includes this edge. The explicit psi multiplier above does not.
        for j in star.arms[h]:
            factor[j] -= R(g * a * a * star.row[j].a, n * b)
        # g depends only on other arms. psi depends on all arms at k.
        for j in star.arms[k]:
            gain_term = 0 if j == e else 2 * b * F * dg
            numerator = a * a * (gain_term - g * a * a * dp) * star.nu[j] * star.dw[j]
            factor[j] += R(numerator, 2 * n * b * F**2 * star.alpha[j])
    for e, arms in star.both.items():
        if not any(j in star.hydride for j in arms) and all(star.square[j] == star.square[e] for j in arms):
            factor[e] = R(star.row[e].a * F, norm[e]) if norm[e] else 0
    return credit, factor, norm


def project(star: Star, credit: dict[Key, int], factor: dict[Key, int], norm: dict[Key, int]) -> Result:
    out = Sum(len(star.sites))
    flags: list[Key] = []
    for e, d in star.edges.items():
        row = star.row[e]
        out.v += (row.rep - credit[e]) << 19
        out.project(e, d, row.dr - M(row.da, factor[e]))
        limit = star.tables.spec[kind(star.sites, e)].low * Q
        if 2 * row.a > norm[e] and 10000 * dot(d, d) < limit**2:
            flags.append(e)
    return out.result(tuple(sorted(flags)))


def pairs(sites: Sites, edges: Graph, tables: Tables) -> Result:
    star = Star(sites, edges, tables)
    return project(star, *terms(star))


# ReactiveMD v0.2 taper, v0.7 geometry, v0.8 wells and v0.9 transfer.
WELLS = (
    (74144, 4478, 200, 105, 140),
    (96966, 4411, 230, 125, 168),
    (120752, 5117, 255, 160, 200),
    (133100, 2789, 255, 160, 200),
    (145180, 2114, 255, 160, 200),
)


def well(k: int, d: Vec) -> tuple[int, int]:
    r = isqrt(dot(d, d) << 128)
    r0, depth, a, lo, hi = WELLS[k]
    x = max(0, (100 * r - lo * S) // (hi - lo))
    if x >= S:
        return 0, 0
    t = S - x**3 * (10 * S * S - 15 * x * S + 6 * x * x) // S**4
    dr = r - R(r0 * S, 100000)
    g = S - R(a * dr, 102400)
    for _ in range(10):
        g = g * g // S
    loss = R(t * (g - S) ** 2, S * S)
    return R(depth * (loss - t), 1000), t if dr <= 0 else t - loss


def bend(u: Vec, v: Vec) -> int:
    floor = (Q // 4) ** 2
    m = isqrt(max(dot(u, u), floor) * max(dot(v, v), floor))
    err = R(dot(u, v) * S, m) + R(250380004 * S, 10**9)
    return R(2 * err**2, S)


def twist(u: Vec, v: Vec, axis: Vec) -> int:
    l = dot(axis, axis)
    a, b = dot(u, axis), dot(v, axis)
    floor = (Q // 4) ** 4
    m = isqrt(max(dot(u, u) * l - a * a, floor) * max(dot(v, v) * l - b * b, floor))
    err = R((dot(u, v) * l - a * b) * S, m) + R(401947777 * S, 10**9)
    return R(err**2, 10 * S)


class Arm(NamedTuple):
    site: int
    delta: Vec
    occ: int


def choices(arms: list[Arm]) -> list[tuple[Arm | None, int]]:
    if not arms:
        return [(None, S)]
    options: list[Arm | None] = [None, *arms]
    return [(a, R(prod(t.occ if t == a else S - t.occ for t in arms), S ** (len(arms) - 1))) for a in options]


def transfer_energy(sites: Sites, edges: Graph) -> int:
    total = 0
    star: list[list[Arm]] = [[] for _ in sites]
    oxygen: dict[Key, tuple[int, int]] = {}
    for (i, j), d in edges.items():
        k = sites[i] + sites[j]
        v, w = well(k, d)
        if k == 2:
            oxygen[i, j] = v, w
        else:
            total += R(v * U, S)
        if w:
            star[i].append(Arm(j, rev(d), w))
            star[j].append(Arm(i, d, w))
    hs = [[a for a in arms if sites[a.site] == H] for arms in star]
    for (i, j), (v, w) in oxygen.items():
        axis = edges[i, j]
        c = v + R(5117 * w, 1000)
        acc = c * S * S
        for (left, x), (right, y) in product(choices(hs[i]), choices(hs[j])):
            if not left and not right:
                acc += x * y * (v - c)
                continue
            if left and right and left.site == right.site:
                continue
            energy, occ = well(4 if left and right else 3, axis)
            cost = 0
            if left:
                cost += bend(left.delta, rev(axis))
            if right:
                cost += bend(right.delta, axis)
            if left and right:
                cost += twist(left.delta, right.delta, axis)
            acc += x * y * (energy - c + R(occ * cost, S))
        total += R(acc * U, S**3)
    for i, arms in enumerate(star):
        for first, second in combinations(arms, 2):
            x, y = first.occ, second.occ
            mixed = sites[first.site] != sites[second.site]
            if sites[i] == H:
                p = 4800 if mixed else 5000
                total += R(p * x * y * U, 1000 * S * S)
                if mixed:
                    z = S - (x if sites[first.site] == O else y)
                    total += R(U * x * y * (-139 * S * S + 1996 * S * z - 406 * z * z), 1000 * S**4)
            elif not mixed:
                if sites[first.site] == O:
                    total += R(5800 * x * y * U, 1000 * S * S)
                else:
                    cost = bend(first.delta, second.delta)
                    total += R((1000 * cost - 691 * S) * x * y * U, 1000 * S**3)
        if sites[i] == O:
            for a, b, t in combinations(hs[i], 3):
                total += R(6500 * a.occ * b.occ * t.occ * U, 1000 * S**3)
    return total


def transfer(sites: Sites, edges: Graph) -> Result:
    out = Sum(len(sites))
    local = {e: d for e, d in edges.items() if dot(d, d) <= (2 * Q + 1) ** 2}
    out.v = transfer_energy(sites, local)
    for e, d in local.items():
        for axis in range(3):
            diff = 0
            for sign in (-1, 1):
                v = list(d)
                v[axis] += sign
                local[e] = (v[0], v[1], v[2])
                diff -= sign * transfer_energy(sites, local)
            local[e] = d
            out.push(e, axis, diff)
    return out.result()


def sheet(temp: int, nonce: int) -> int:
    if type(temp) is not int or temp not in (2000, 2500, 3000) or type(nonce) is not int or not 0 <= nonce < 2**64:
        raise ValueError("NOO preparation")
    head = bytes((N, O, O)) + temp.to_bytes(2, "little") + nonce.to_bytes(8, "little")
    for count in range(2**64):
        h = blake2b(head + count.to_bytes(8, "little"), person=b"st-rm34-sheet", digest_size=16)
        word = int.from_bytes(h.digest(), "little")
        if word < (1 << 128) - 4:
            return (2, 4, 4, 6, 6, 6)[word % 6]
    raise ArithmeticError("draw exhausted")


def split(sites: Sites, edges: Graph, seed: int, temp: int) -> tuple[Graph, Graph, dict[int, int]]:
    marks = {i: sheet(temp, seed + i) for i, s in enumerate(sites) if s == N}
    active: Graph = {}
    closed: Graph = {}
    for e, d in edges.items():
        target = closed if kind(sites, e) == (O, N) and any(marks.get(i) == 6 for i in e) else active
        target[e] = d
    return active, closed, marks


@cache
def height(label: int, tables: Tables) -> int:
    s0 = 2 * R(120752 * Q, 200000)
    e = {(1, 2): (-s0, 0, 0)}
    v0 = pairs((N, O, O), e, tables).potential
    e[0, 1] = (-7 * Q // 4, 0, 0)
    v1 = pairs((N, O, O), e, tables).potential
    # kcal/mol to eV (Avogadro and e exact)
    t = 807 if label == 2 else 1501
    return R(t * 4184 * 10**13 * F, 100 * 602214076 * 1602176634) - ((v1 - v0) >> 19)


def barrier(r: int, s: int, amplitude: int) -> tuple[int, int, int]:
    if r <= 3 * Q // 2 or r >= 2 * Q or s >= 2 * Q:
        return 0, 0, 0
    u = (4 * r - 7 * Q) * 256
    a = F - M(u, u)
    b = M(a, a)
    v, g = M(amplitude, M(b, a)), M(amplitude, -24 * M(u, b))
    if s <= 3 * Q // 2:
        return v, g, 0
    t = (2 * s - 3 * Q) * 256
    x = min(t, F - t)
    y = M(x, x)
    tail = M(M(y, x), 10 * F - 15 * x + 6 * y)
    w = F - tail if t <= F // 2 else tail
    return M(v, w), M(g, w), M(v, -60 * M(y, M(F - x, F - x)))


Correction = Callable[[Sites, Graph], Result]


def evaluate(
    sites: Sites, edges: Graph, tables: Tables, hoco_increment: Correction, *, seed: int = 0, temp: int = 2000
) -> Result:
    """All-owner V, J and flags. hoco_increment is HOCO_PATH minus its bare
    pair part, including any original isolated-motif subtraction unmodified.
    """
    active, closed, marks = split(sites, edges, seed, temp)
    ho = {e: d for e, d in active.items() if kind(sites, e)[1] <= O}
    out = Sum(len(sites))
    base = pairs(sites, active, tables)
    out.add(base)
    if C in sites:
        out.add(hoco_increment(sites, active))
    out.add(pairs(sites, ho, tables), -1)
    out.add(transfer(sites, ho))
    for e, d in closed.items():
        row = tables.row((O, N), isqrt(dot(d, d)))
        out.v += row.rep << 19
        out.project(e, d, row.dr)
    for e, d in active.items():
        if kind(sites, e) != (O, N):
            continue
        n, o = e if sites[e[0]] == N else (e[1], e[0])
        for j, f in ho.items():
            if o in j and kind(sites, j) == (O, O):
                v, g, h = barrier(isqrt(dot(d, d)), isqrt(dot(f, f)), height(marks[n], tables))
                out.v += v << 19
                out.project(e, d, g)
                out.project(j, f, h)
    return out.result(base.bonds)
