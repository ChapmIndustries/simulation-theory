"""Single-frame BOND_ORDER_VALENCE v0.1, using integer arithmetic after setup.

Displacements always have their first index as head, i.e. x[i] - x[j].
All graph operations work on the supplied edges, even for incomplete stars.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from hashlib import blake2b
from itertools import combinations, product
from math import isqrt, prod

Vector = tuple[int, int, int]
Edge = tuple[int, int]
Graph = dict[Edge, Vector]
Species = tuple[int, ...]
Stars = list[list[Edge]]
Kicks = list[list[int]]
Window = tuple[int, int]

Q = 1 << 32
F = 1 << 40
U = 1 << 59
S = 1 << 96
HYDROGEN, OXYGEN, NITROGEN, CARBON = range(4)
HH, HO, OO, NH, NO, NN, CH, CO, CN, CC = range(10)
_PROMOTED = (CC, CN, CO, NN)
_CAPACITY = (0, 2, 3, 4)
_ORIGIN = (0, 0, 0)


@dataclass(frozen=True, slots=True)
class Result:
    potential: int
    kick: tuple[Vector, ...]
    bonds: tuple[Edge, ...]


def _round(x: int, m: int) -> int:
    """Nearest integer to x/m, with even ties for either sign of x."""
    q, r = divmod(x, m)
    if 2 * r > m or (2 * r == m and q % 2):
        return q + 1
    return q


def _mul(x: int, y: int) -> int:
    return _round(x * y, F)


def _div(x: int, y: int) -> int:
    return _round(x * F, y)


def _clamp(x: int) -> int:
    return max(-F, min(F, x))


def _dot(a: Vector, b: Vector) -> int:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _length(d: Vector) -> int:
    return isqrt(_dot(d, d))


def _negative(d: Vector) -> Vector:
    return -d[0], -d[1], -d[2]


def _difference(x: Vector, y: Vector) -> Vector:
    return x[0] - y[0], x[1] - y[1], x[2] - y[2]


def _sum_vectors(x: Vector, y: Vector) -> Vector:
    return x[0] + y[0], x[1] + y[1], x[2] + y[2]


def _cos(a: Vector, b: Vector, ra: int, rb: int) -> int:
    return _clamp(_div(_dot(a, b), ra * rb))


def _vector(graph: Graph, i: int, j: int) -> Vector:
    return graph[i, j] if i < j else _negative(graph[j, i])


def _other(edge: Edge, site: int) -> int:
    return edge[1] if edge[0] == site else edge[0]


def _first(sp: Species, edge: Edge, tag: int) -> Edge:
    return edge if sp[edge[0]] == tag else (edge[1], edge[0])


def _incident(n: int, edges: Iterable[Edge]) -> Stars:
    stars: Stars = [[] for _ in range(n)]
    for edge in edges:
        for site in edge:
            stars[site].append(edge)
    return stars


def _integer_tuple(values: tuple[int, ...], n: int) -> bool:
    return type(values) is tuple and len(values) == n and all(type(v) is int for v in values)


def _check_species(sp: Species) -> None:
    if type(sp) is not tuple or any(type(a) is not int or not 0 <= a <= 3 for a in sp):
        raise ValueError("expected a tuple of species codes 0 through 3")


def _check_graph(sp: Species, graph: Graph) -> None:
    if type(graph) is not dict:
        raise ValueError("expected a dictionary of displacements")
    for edge, d in graph.items():
        if not _integer_tuple(edge, 2) or not 0 <= edge[0] < edge[1] < len(sp):
            raise ValueError("edge must have two ordered site indices")
        if not _integer_tuple(d, 3):
            raise ValueError("expected an integer displacement triple")


def neighbours(box: int, x: tuple[Vector, ...]) -> Graph:
    """Use periodic cells at least as wide as the outer radius plus its halo."""
    if type(box) is not int or not 7 * Q <= box < 28 * Q or box % 2:
        raise ValueError("invalid cubic side")
    if type(x) is not tuple or any(not _integer_tuple(v, 3) for v in x):
        raise ValueError("expected a tuple of integer position triples")

    cutoff = _round(252 * Q, 100) + 1
    count = box // 10823317587
    cells: dict[Vector, list[int]] = {}
    for site, (a, b, c) in enumerate(x):
        key = (a % box * count // box, b % box * count // box, c % box * count // box)
        cells.setdefault(key, []).append(site)

    half = box // 2
    graph: Graph = {}
    for home, in_cell in cells.items():
        a, b, c = home
        nearby = {((a + i) % count, (b + j) % count, (c + k) % count) for i, j, k in product((-1, 0, 1), repeat=3)}
        for key in nearby:
            if key < home or key not in cells:
                continue
            candidates = combinations(in_cell, 2) if key == home else product(in_cell, cells[key])
            for left, right in candidates:
                i, j = (left, right) if left < right else (right, left)
                dx, dy, dz = _difference(x[i], x[j])
                d = (
                    (dx + half) % box - half,
                    (dy + half) % box - half,
                    (dz + half) % box - half,
                )
                if _dot(d, d) <= cutoff * cutoff:
                    graph[i, j] = d
    return graph


def _sheet(temperature: int, address: int) -> int:
    header = bytes((2, 1, 1)) + temperature.to_bytes(2, "little") + address.to_bytes(8, "little")
    limit = (1 << 128) - (1 << 128) % 6
    for attempt in range(1 << 64):
        digest = blake2b(header + attempt.to_bytes(8, "little"), digest_size=16, person=b"st-rm34-sheet").digest()
        w = int.from_bytes(digest, "little")
        if w < limit:
            return (2, 4, 4, 6, 6, 6)[w % 6]
    raise RuntimeError("exhausted nitrogen sheet attempts")


def marks(sp: Species, seed: int, temperature: int, ids: tuple[int, ...] | None = None) -> tuple[int, ...]:
    """Draw the persistent nitrogen sheet at each permanent site address."""
    _check_species(sp)
    if ids is None:
        ids = tuple(range(len(sp)))
    if not _integer_tuple(ids, len(sp)) or len(set(ids)) != len(sp) or any(i < 0 for i in ids):
        raise ValueError("expected one distinct nonnegative permanent id per site")
    if type(seed) is not int or not 0 <= seed < (1 << 64) - max(ids, default=0):
        raise ValueError("seed and each site address must fit in an unsigned 64-bit integer")
    if type(temperature) is not int or temperature not in (2000, 2500, 3000):
        raise ValueError("invalid preparation temperature")
    return tuple(
        _sheet(temperature, seed + site) if atom == NITROGEN else -1 for atom, site in zip(sp, ids, strict=True)
    )


# Radial data. The lower triangle is stored by increasing larger tag.
_INPUT = (
    ("4.7446", "0.74144", "4401.21", 110, 170, 0),
    ("4.621", "0.96966", "3737.76", 130, 180, 0),
    ("5.213", "1.20752", "1580.19", 160, 200, 0),
    ("3.598039", "1.03621", "3282.27", 135, 185, 1),
    ("6.624661", "1.15077", "1904.204", 150, 200, 2),
    ("9.905180", "1.097685", "2358.57", 145, 200, 1),
    ("3.643156400", "1.1199", "2858.5", 140, 190, 1),
    ("11.245021420", "1.128323", "2169.81358", 150, 200, 1),
    ("7.851834", "1.17182", "2068.59", 150, 200, 1),
    ("6.359316", "1.24253", "1854.71", 160, 200, 1),
)
Quartet = tuple[int, int, int, int]


def _kind(sp: Species, edge: Edge) -> int:
    a, b = sp[edge[0]], sp[edge[1]]
    hi = max(a, b)
    return hi * (hi + 1) // 2 + min(a, b)


def _hermite(x: int, u: int, y: int, v: int, t: int) -> tuple[int, int]:
    c = 2 * (x - y) + u + v
    h = 3 * (y - x) - 2 * u - v
    value = x + (u + (h + c * t // Q) * t // Q) * t // Q
    slope = 200 * (u + (2 * h + 3 * c * t // Q) * t // Q)
    return max(0, value), slope


def _interpolate(knots: tuple[Quartet, ...], radius: int) -> Quartet:
    k, t = divmod(200 * radius, Q)
    if k + 1 >= len(knots):
        return 0, 0, 0, 0
    x, u, a, b = knots[k]
    y, v, c, d = knots[k + 1]
    rep, dr = _hermite(x, u, y, v, t)
    att, da = _hermite(a, b, c, d, t)
    return rep, att, dr, da


@dataclass(frozen=True, slots=True)
class _Table:
    lo: int
    hi: int
    nu: int
    depth: int
    alpha: int
    knots: tuple[Quartet, ...]


def _compile_tables() -> tuple[_Table, ...]:
    def fixed(x: Decimal) -> int:
        return int((x * F).to_integral_value())

    ctx = Context(prec=70, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999, clamp=0)
    tables: list[_Table] = []
    with localcontext(ctx):
        mass = tuple(Decimal(v) for v in ("1.00794", "15.9994", "14.003074", "12"))
        pi = Decimal("3.14159265358979323846264338327950288")
        for i in range(4):
            for j in range(i + 1):
                ds, rs, fs, lo, hi, nu = _INPUT[len(tables)]
                depth, rest, freq = Decimal(ds), Decimal(rs), Decimal(fs)
                mu = mass[i] * mass[j] / (mass[i] + mass[j])
                a = (
                    2
                    * pi
                    * Decimal("2.99792458")
                    * freq
                    * (mu * Decimal("1.66053906660e-27") / (2 * depth * Decimal("1.602176634e-19"))).sqrt()
                )
                samples: list[Quartet] = []
                for k in range(2 * hi + 1):
                    g = (-a * (Decimal(k) / 200 - rest)).exp()
                    t = max(Decimal(0), Decimal(k - 2 * lo) / (2 * (hi - lo)))
                    w = 1 - t**3 * (10 - 15 * t + 6 * t * t)
                    dw = -30 * t * t * (1 - t) ** 2 / (2 * (hi - lo))
                    rep = depth * g * g
                    att = 2 * depth * g
                    samples.append(
                        (
                            fixed(w * rep),
                            fixed((dw - a * w / 100) * rep),
                            fixed(w * att),
                            fixed((dw - a * w / 200) * att),
                        )
                    )
                knots = tuple(samples)
                re = _round(int(rest * 10**9) * Q, 10**9)
                alpha = _interpolate(knots, re)[1]
                tables.append(_Table(lo, hi, nu, fixed(depth), alpha, knots))
    return tuple(tables)


_TABLES = _compile_tables()


@dataclass(frozen=True, slots=True)
class _Row:
    kind: int
    radius: int
    rep: int
    att: int
    dr: int
    da: int
    tau: int
    w: int
    dw: int


Rows = dict[Edge, _Row]


def _radial_rows(sp: Species, graph: Graph) -> Rows:
    rows: Rows = {}
    for edge, d in graph.items():
        kind = _kind(sp, edge)
        table = _TABLES[kind]
        r = _length(d)
        rep, att, dr, da = _interpolate(table.knots, r)
        if rep == att == dr == da == 0:
            continue
        tau = w = dw = 0
        if table.nu:
            tau = _div(att, table.alpha)
            if tau >= F:
                w = F
            else:
                u = F - tau
                square = _mul(u, u)
                w, dw = F - _mul(square, u), 3 * square
        rows[edge] = _Row(kind, r, rep, att, dr, da, tau, w, dw)
    return rows


@dataclass(frozen=True, slots=True)
class _Weight:
    """A scalar and the sparse derivatives with respect to edge lengths."""

    x: int
    g: dict[Edge, int]

    def scale(self, c: int) -> _Weight:
        return _Weight(_mul(c, self.x), {e: _mul(c, v) for e, v in self.g.items()})

    def __add__(self, other: _Weight) -> _Weight:
        return _sum_weights((self, other))

    def __sub__(self, other: _Weight) -> _Weight:
        return self + _Weight(-other.x, {e: -v for e, v in other.g.items()})

    def __mul__(self, other: _Weight) -> _Weight:
        g = {e: _mul(other.x, v) for e, v in self.g.items()}
        for e, v in other.g.items():
            g[e] = g.get(e, 0) + _mul(self.x, v)
        return _Weight(_mul(self.x, other.x), g)


def _constant(x: int) -> _Weight:
    return _Weight(x, {})


_ZERO = _constant(0)
_ONE = _constant(F)


def _sum_weights(weights: Iterable[_Weight]) -> _Weight:
    x = 0
    g: dict[Edge, int] = {}
    for w in weights:
        x += w.x
        for e, v in w.g.items():
            g[e] = g.get(e, 0) + v
    return _Weight(x, g)


def _switch(weight: _Weight) -> _Weight:
    t = weight.x
    if t <= 0:
        return _ZERO
    if t >= F:
        return _ONE
    slope = 6 * _mul(t, F - t)
    return _Weight(_mul(_mul(t, t), 3 * F - 2 * t), weight.scale(slope).g)


def _contact(edge: Edge, row: _Row) -> _Weight:
    table = _TABLES[row.kind]
    span = table.hi - table.lo
    value = _div(table.hi * Q - 100 * row.radius, span * Q)
    return _switch(_Weight(value, {edge: _round(-100 * F, span)}))


def _ration(supply: _Weight, demand: _Weight) -> _Weight:
    if supply.x >= demand.x:
        return _ONE
    z = _div(supply.x, demand.x)
    numerator = supply - demand.scale(z)
    return _Weight(z, {e: _div(v, demand.x) for e, v in numerator.g.items()})


@dataclass(frozen=True, slots=True)
class _Order:
    mix: _Weight
    target: _Weight
    support: _Weight


_PLAIN = _Order(_ZERO, _ZERO, _ZERO)


def _bond_orders(sp: Species, rows: Rows, stars: Stars) -> dict[Edge, _Order]:
    contacts = {e: _contact(e, row) for e, row in rows.items()}
    slots: dict[tuple[Edge, int], tuple[_Weight, ...]] = {}
    mix: dict[Edge, _Weight] = {}
    wants: dict[Edge, _Weight] = {}
    # Reserve sigma capacity on the assumption the subject edge is present.
    for e, row in rows.items():
        if row.kind not in _PROMOTED:
            continue
        for k in e:
            others = _sum_weights(contacts[f] for f in stars[k] if f != e)
            free = _constant(_CAPACITY[sp[k]] * F) - others
            slots[e, k] = tuple(_switch(free - _constant(m * F)) for m in range(3))
        mix[e] = _switch(
            _sum_weights(
                contacts[f] for k in e for f in stars[k] if f != e and not (row.kind == CO and rows[f].kind == CO)
            )
        )
        left, right = slots[e, e[0]], slots[e, e[1]]
        wants[e] = left[1] * right[1] + left[2] * right[2]

    # A competitor's offer carries the derivatives from its far endpoint.
    offers = {e: contacts[e] * want for e, want in wants.items()}
    orders: dict[Edge, _Order] = {}
    for e, want in wants.items():
        ration: dict[int, _Weight] = {}
        for k in e:
            arm = slots[e, k]
            demand = want + _sum_weights(offers[f] for f in stars[k] if f != e and f in offers)
            ration[k] = _ration(arm[1] + arm[2], demand)
        i, j = e
        support = slots[e, i][0] * slots[e, j][0]
        allowed = want * (ration[i] * ration[j])
        kind = rows[e].kind
        sigma = 1710 if kind == NN else 3940
        depth = _constant(_round(sigma * F, 1000)) + allowed.scale(_round(2770 * F, 1000))
        depth0 = _TABLES[kind].depth
        t = isqrt(depth.x * F * F // depth0)
        dt = _round(F**3, 2 * depth0 * t)
        amplitude = _Weight(t, depth.scale(dt).g)
        orders[e] = _Order(mix[e], support * amplitude, support)
    return orders


def _hydrogen_share(
    sp: Species, e: Edge, rows: Rows, stars: Stars, used: list[int], factor: dict[Edge, int]
) -> tuple[int, bool]:
    h, k = _first(sp, e, HYDROGEN)
    capacity = _CAPACITY[sp[k]]
    edge = rows[e]
    excess = used[k] - capacity * F
    if excess <= 0:
        psi, dpsi = 0, 0
    elif excess < F // 2:
        psi, dpsi = 4 * _mul(excess, excess), 8 * excess
    else:
        psi, dpsi = 4 * (excess - F // 4), 4 * F

    m = capacity - 1
    x = used[k] - edge.w
    beta = _round((118408799 if sp[k] == CARBON else 94220757) * F, 10**9)
    if x >= m * F:
        bonus, dbonus = F + beta, 0
    else:
        q = F - _round(x, m)
        bonus = F + _mul(beta, F - _mul(q, q))
        dbonus = _mul(beta, _round(2 * q, m))

    n = isqrt(sum(rows[f].att ** 2 for f in stars[h]) + edge.att * _mul(edge.att, psi))
    b = _div(edge.att, n) if n else 0
    share = _mul(bonus, b)
    if n:
        sb = _mul(share, b)
        big = _mul(sb, b)
        penalty = _mul(big, _mul(dpsi, _mul(edge.tau, edge.dw)))
        factor[e] += 2 * share - _mul(big, F + psi) - _round(penalty, 2)
        for f in stars[h]:
            if f != e:
                factor[f] -= _mul(_div(rows[f].att, n), sb)
        for f in stars[k]:
            if f != e:
                table = _TABLES[rows[f].kind]
                rho = _mul(_div(edge.att, table.alpha), rows[f].dw)
                factor[f] += table.nu * (_mul(dbonus, _mul(rho, b)) - _round(_mul(big, _mul(dpsi, rho)), 2))
    return share, 2 * edge.att > n


def _union_share(
    e: Edge,
    rows: Rows,
    stars: Stars,
    order: _Order,
    factor: dict[Edge, int],
    extra: dict[Edge, int],
    ordinary: bool,
) -> tuple[int, bool]:
    union = set(stars[e[0]]).union(stars[e[1]])
    if not ordinary and rows[e].kind == HO:
        union = {f for f in union if rows[f].kind != CO}
    att = rows[e].att
    n = isqrt(sum(rows[f].att ** 2 for f in union))
    b = _div(att, n) if n else 0
    mix, target = order.mix, order.target
    share = b + _mul(mix.x, target.x - b)
    if n:
        factor[e] += _mul(F - mix.x, 2 * b) + _mul(mix.x, target.x)
        for f in union:
            factor[f] -= _mul(F - mix.x, _mul(_div(rows[f].att, n), _mul(b, b)))
    for f, v in mix.g.items():
        extra[f] -= _mul(att, _mul(target.x - b, v))
    for f, v in target.g.items():
        extra[f] -= _mul(att, _mul(mix.x, v))
    occupancy = b + _mul(mix.x, order.support.x - b)
    linked = (2 * occupancy > F and att > 0) if mix.x else (2 * att > n)
    return share, linked


def _exchange(kick: Kicks, head: int, tail: int, axis: int, value: int) -> None:
    kick[head][axis] += value
    kick[tail][axis] -= value


def _project(kick: Kicks, edge: Edge, d: Vector, radius: int, slope: int) -> None:
    if radius:
        for axis, v in enumerate(d):
            _exchange(kick, edge[0], edge[1], axis, _round(-slope * v, 4096 * radius))


@dataclass(frozen=True, slots=True)
class _Arm:
    oxygen: int
    d: Vector
    r: int
    w: int
    dw: int


def _carbon_bends(sp: Species, graph: Graph, rows: Rows, kick: Kicks) -> int:
    reference = _round(44192422881 * F, 10**9)
    stiffness = _round(12928893272 * F, 10**9)
    arms: dict[int, list[_Arm]] = {}
    for e, row in rows.items():
        if row.kind == CO and row.att > 0 and row.radius > 0:
            carbon, oxygen = _first(sp, e, CARBON)
            t = min(F, _div(row.att, reference))
            w = _mul(t, 2 * F - t)
            dw = _mul(2 * (F - t), _div(row.da, reference))
            arm = _Arm(oxygen, _vector(graph, carbon, oxygen), row.radius, w, dw)
            arms.setdefault(carbon, []).append(arm)
    energy = 0
    for carbon, group in arms.items():
        for left, right in combinations(group, 2):
            c = _cos(left.d, right.d, left.r, right.r)
            strength = _mul(stiffness, _mul(left.w, right.w))
            energy += _mul(strength, c)
            for a, b in ((left, right), (right, left)):
                radial = _mul(_mul(stiffness, _mul(a.dw, b.w)), c)
                for axis in range(3):
                    ha, hb = _div(a.d[axis], a.r), _div(b.d[axis], b.r)
                    angular = _round(Q * _mul(strength, hb - _mul(c, ha)), a.r)
                    g = _mul(radial, ha) + angular
                    _exchange(kick, carbon, a.oxygen, axis, _round(-g, 4096))
    return energy


@dataclass(slots=True)
class _Subtotal:
    """Keep the energy in Q40 and kicks in their final integer units."""

    energy: int
    kick: Kicks
    bonds: list[Edge]

    def finish(self, transfer_q59: int = 0) -> Result:
        vectors = tuple((a, b, c) for a, b, c in self.kick)
        return Result(self.energy * (U // F) + transfer_q59, vectors, tuple(sorted(self.bonds)))


def _pair_sum(sp: Species, graph: Graph, *, ordinary: bool) -> _Subtotal:
    rows = _radial_rows(sp, graph)
    stars = _incident(len(sp), rows)
    orders = {} if ordinary else _bond_orders(sp, rows, stars)
    used = [0] * len(sp)
    if not ordinary:
        for k, atom in enumerate(sp):
            if atom in (CARBON, NITROGEN):
                used[k] = sum(_TABLES[rows[e].kind].nu * rows[e].w for e in stars[k])
    factor = dict.fromkeys(rows, 0)
    extra = dict.fromkeys(rows, 0)
    total = _Subtotal(0, [[0, 0, 0] for _ in sp], [])
    for e, row in rows.items():
        if not ordinary and row.kind in (CH, NH):
            share, linked = _hydrogen_share(sp, e, rows, stars, used, factor)
        else:
            share, linked = _union_share(e, rows, stars, orders.get(e, _PLAIN), factor, extra, ordinary)
        total.energy += row.rep - _mul(row.att, share)
        if linked and 10000 * _dot(graph[e], graph[e]) < (_TABLES[row.kind].lo * Q) ** 2:
            total.bonds.append(e)
    for e, row in rows.items():
        slope = row.dr - _mul(row.da, factor[e]) + extra[e]
        _project(total.kick, e, graph[e], row.radius, slope)
    total.energy += _carbon_bends(sp, graph, rows, total.kick)
    return total


def pairs(sp: Species, A: Graph) -> Result:
    """Evaluate law-28 pairs and the carbon bend on an already active graph."""
    _check_species(sp)
    _check_graph(sp, A)
    return _pair_sum(sp, A, ordinary=False).finish()


def _barrier(r: int, s: int, sheet: int) -> tuple[int, int, int]:
    if not (3 * Q // 2 < r < 2 * Q and s < 2 * Q):
        return 0, 0, 0
    height = 334754177469 if sheet == 2 else 665648775152
    u = (4 * r - 7 * Q) * 256
    a = F - _mul(u, u)
    a2 = _mul(a, a)
    v = _mul(height, _mul(a2, a))
    dr = _mul(height, -24 * _mul(u, a2))
    if s <= 3 * Q // 2:
        return v, dr, 0
    t = (2 * s - 3 * Q) * 256
    x = min(t, F - t)
    x2 = _mul(x, x)
    tail = _mul(_mul(x2, x), 10 * F - 15 * x + 6 * x2)
    w = F - tail if t <= F // 2 else tail
    dw = -60 * _mul(x2, _mul(F - x, F - x))
    return _mul(v, w), _mul(dr, w), _mul(v, dw)


def _nitrogen_terms(sp: Species, graph: Graph, sheets: tuple[int, ...], kick: Kicks) -> int:
    oo = _incident(len(sp), (e for e in graph if _kind(sp, e) == OO))
    energy = 0
    for edge, d in graph.items():
        if _kind(sp, edge) != NO:
            continue
        nitrogen, oxygen = _first(sp, edge, NITROGEN)
        r = _length(d)
        if sheets[nitrogen] == 6:
            rep, _, dr, _ = _interpolate(_TABLES[NO].knots, r)
            energy += rep
            _project(kick, edge, d, r, dr)
        else:
            for other in oo[oxygen]:
                s = _length(graph[other])
                v, dr, ds = _barrier(r, s, sheets[nitrogen])
                energy += v
                _project(kick, edge, d, r, dr)
                _project(kick, other, graph[other], s, ds)
    return energy


# HOCO. The local numbering is C, terminal O, attached O, H.
_PATH = ((1, 0), (2, 0), (3, 2), (3, 0), (2, 1), (3, 1))
_ANGLES = ((0, 1), (1, 2), (0, 2))
_BASIN_RISE = ((80, 95), (85, 100), (55, 70), (128, 161), (158, 198), (133, 165))
_BASIN_FALL = ((142, 165), (165, 204), (110, 132))
_SADDLE_FALL = ((150, 200), (150, 174), (130, 180))


def _coefficients(*values: int) -> tuple[int, ...]:
    return tuple(_round(a * F, 10**8) for a in values)


# fmt: off
_SADDLES = (
    _coefficients(
        112942951, 212971580, 96742378, -55016935, 5170371, -86238199,
        -2534610, -13086757, 0, 10978040, 5832130, 4876661, 9619872,
        23009327, 16087725, -223959423, 38914740,
    ),
    _coefficients(
        116518619, 120788115, 133120463, -92021102, 42386662, -3552561,
        36891952, -112794179, -57536571, 71078893, -519462884, -42986026, -38958094,
        4039702087, 33672663, -810407671, 36378085,
    ),
)
_BASIN = _coefficients(
    117630346, 133927676, 96068227, -60313029, 30614576,
    8323027563, 3809264977, 5094114694, 1370803613, 461122454,
    118149153, 132640570, 97020803, -64658574, 31068248,
    7870252435, 3029567736, 4653855421, 1604522593, 574674757,
    -87985768, 4450946, -38141681, -613222, 1650788,
    112942951, 212971580, 96742378, -55016935, 5170371,
    116518619, 120788115, 133120463, -92021102, 42386662,
    -1586602142,
)
# fmt: on


def _rise(x: int, lo: int, hi: int) -> Window:
    a, b = _round(lo * F, 100), _round(hi * F, 100)
    if x <= a:
        return 0, 0
    if x >= b:
        return F, 0
    t = _div(x - a, b - a)
    return _mul(_mul(t, t), 3 * F - 2 * t), _round(6 * t * (F - t), b - a)


def _fall(x: int, lo: int, hi: int) -> Window:
    y, dy = _rise(x, lo, hi)
    return F - y, -dy


def _coordinates(vectors: Sequence[Vector], radii: Sequence[int]) -> list[int]:
    x = [256 * r for r in radii[:3]]
    x.extend(_cos(vectors[i], vectors[j], radii[i], radii[j]) for i, j in _ANGLES)
    return x


def _hoco_project(
    kick: Kicks,
    sites: Quartet,
    vectors: Sequence[Vector],
    radii: Sequence[int],
    x: list[int],
    radial: list[int],
    angular: list[int],
) -> None:
    for axis in range(3):
        unit = [_div(v[axis], radii[i]) for i, v in enumerate(vectors)]
        for i, direction in enumerate(unit):
            g = _mul(radial[i], direction)
            for index, (a, b) in enumerate(_ANGLES, 3):
                if i in (a, b):
                    dc = unit[a + b - i] - _mul(x[index], direction)
                    g += _div(_mul(angular[index], dc), x[i])
            head, tail = _PATH[i]
            _exchange(kick, sites[head], sites[tail], axis, _round(-g, 4096))


def _apply_window(energy: int, gradient: list[int], i: int, window: Window) -> int:
    t, dt = window
    for j, v in enumerate(gradient):
        gradient[j] = _mul(v, t)
    gradient[i] += _mul(energy, dt)
    return _mul(energy, t)


def _saddles(sites: Quartet, vectors: tuple[Vector, ...], kick: Kicks) -> int:
    radii = tuple(_length(v) for v in vectors)
    if min(radii) <= Q // 4 or radii[0] >= 2 * Q or 10 * radii[2] >= 18 * Q:
        return 0
    x = _coordinates(vectors, radii)
    total = 0
    for q, a in enumerate(_SADDLES, 1):
        delta = [x[i] - a[i] for i in range(6)]
        width = a[16]
        if abs(delta[q]) >= width:
            continue
        gradient = list(a[7:13])
        energy = a[6] + sum(_mul(gradient[i], delta[i]) for i in range(6))
        for i, k in ((3, a[13]), (4, a[14]), (q, a[15])):
            energy += _round(_mul(k, _mul(delta[i], delta[i])), 2)
            gradient[i] += _mul(k, delta[i])
        z = _div(delta[q], width)
        y = F - _mul(z, z)
        for i in range(3):
            if x[i] < F // 2:
                window = _rise(x[i], 25, 50)
            elif i == q:
                window = (F, 0)
            else:
                window = _fall(x[i], *_SADDLE_FALL[i])
            energy = _apply_window(energy, gradient, i, window)
        y2 = _mul(y, y)
        taper = (_mul(y2, y), _div(-6 * _mul(z, y2), width))
        total += _apply_window(energy, gradient, q, taper)
        _hoco_project(kick, sites, vectors, radii, x, gradient, gradient)
    return total


def _basin_surface(x: list[int]) -> tuple[int, list[int]]:
    """Unwindowed basin energy and six derivatives before isolated subtraction."""
    a = _BASIN
    c, d, g = x[3:6]
    m, n = F - _mul(c, c), F - _mul(d, d)
    p = _mul(m, n)
    if p < _round(F, 25):
        den, slope = _round(F, 10) + _round(5 * p, 2), 5 * F // 2
    else:
        den = isqrt(p * F)
        slope = _div(F // 2, den)
    z = _clamp(_div(g - _mul(c, d), den))
    energy, dz = a[24], 0
    for k in range(23, 19, -1):
        dz = energy + _mul(z, dz)
        energy = a[k] + _mul(z, energy)
    energy += a[35]
    alpha, da = _rise(x[1], 138, 204)
    beta, db = _rise(x[2], 99, 132)
    mix = _round(F + z, 2)
    gradient = [0] * 6
    for i in range(5):
        rest = a[i] + _mul(mix, a[i + 10] - a[i])
        stiffness = a[i + 5] + _mul(mix, a[i + 15] - a[i + 5])
        rs = a[i + 25] - rest if i in (0, 3, 4) else 0
        rest += _mul(alpha, rs)
        rh = a[i + 30] - rest if i != 2 else 0
        y = x[i] - rest - _mul(beta, rh)
        half = _round(_mul(y, y), 2)
        cost = _mul(stiffness, half)
        weight = F
        if y > 0 and i in (1, 2):
            depth = (4 + i) * F // 4
            scale = _div(depth, depth + cost)
            cost = _mul(cost, scale)
            weight = _mul(scale, scale)
        energy += cost
        gy = _mul(_mul(stiffness, y), weight)
        gradient[i] += gy
        gradient[2] -= _mul(gy, _mul(db, rh))
        gr = gy if i == 2 else _mul(gy, F - beta)
        gradient[1] -= _mul(gr, _mul(da, rs))
        if i in (0, 3, 4):
            gr = _mul(gr, F - alpha)
        dz += _round(_mul(_mul(half, weight), a[i + 15] - a[i + 5]) - _mul(gr, a[i + 10] - a[i]), 2)
    gradient[5] = _div(dz, den)
    dp = _mul(_mul(gradient[5], z), slope)
    gradient[3] += _mul(dp, _mul(2 * c, n)) - _mul(gradient[5], d)
    gradient[4] += _mul(dp, _mul(2 * d, m)) - _mul(gradient[5], c)
    return energy, gradient


def _isolated(positions: tuple[Vector, ...]) -> _Subtotal:
    # The complete local graph includes edges absent in the ambient graph.
    sp = (CARBON, OXYGEN, OXYGEN, HYDROGEN)
    graph = {(i, j): _difference(positions[i], positions[j]) for i, j in combinations(range(4), 2)}
    old = _pair_sum(sp, graph, ordinary=True)
    for sites in ((0, 1, 2, 3), (0, 2, 1, 3)):
        vectors = tuple(_vector(graph, sites[i], sites[j]) for i, j in _PATH[:3])
        old.energy += _saddles(sites, vectors, old.kick)
    return old


def _basin(sites: Quartet, path: tuple[Vector, ...], kick: Kicks) -> int:
    u, v, w = path
    positions = (_ORIGIN, u, v, _sum_vectors(v, w))
    vectors = tuple(_difference(positions[i], positions[j]) for i, j in _PATH)
    radii = tuple(_length(d) for d in vectors)
    windows: list[Window] = []
    for i, r in enumerate(radii):
        position = 256 * r
        window = _rise(position, *_BASIN_RISE[i])
        if i < 3 and window[0] == F:
            window = _fall(position, *_BASIN_FALL[i])
        if not window[0]:
            return 0
        windows.append(window)
    x = _coordinates(vectors, radii)
    old = _isolated(positions)
    energy, gradient = _basin_surface(x)
    energy -= old.energy
    radial = gradient[:3] + [0, 0, 0]
    weight = F
    for i, window in enumerate(windows):
        energy = _apply_window(energy, radial, i, window)
        weight = _mul(weight, window[0])
    for local in range(1, 4):
        for axis in range(3):
            value = _mul(old.kick[local][axis], weight)
            _exchange(kick, sites[0], sites[local], axis, value)
    angular = [0, 0, 0] + [_mul(v_i, weight) for v_i in gradient[3:]]
    _hoco_project(kick, sites, vectors, radii, x, radial, angular)
    return energy


def _hoco(sp: Species, graph: Graph, kick: Kicks) -> int:
    oxygens: dict[int, list[int]] = {}
    hydrogens: dict[int, list[int]] = {}
    for edge in graph:
        kind = _kind(sp, edge)
        if kind == CO:
            carbon, oxygen = _first(sp, edge, CARBON)
            oxygens.setdefault(carbon, []).append(oxygen)
        elif kind == HO:
            oxygen, hydrogen = _first(sp, edge, OXYGEN)
            hydrogens.setdefault(oxygen, []).append(hydrogen)
    energy = 0
    for carbon, group in oxygens.items():
        for attached in group:
            for hydrogen in hydrogens.get(attached, []):
                for terminal in group:
                    if terminal == attached:
                        continue
                    sites = (carbon, terminal, attached, hydrogen)
                    vectors = tuple(_vector(graph, sites[i], sites[j]) for i, j in _PATH[:3])
                    energy += _saddles(sites, vectors, kick)
                    energy += _basin(sites, vectors, kick)
    return energy


# H/O TRANSFER uses a separate Q96 well and rounds each energy term to Q59.
_WELLS = (
    (74144, 4478, 200, 105, 140),
    (96966, 4411, 230, 125, 168),
    (120752, 5117, 255, 160, 200),
    (133100, 2789, 255, 160, 200),
    (145180, 2114, 255, 160, 200),
)
_FLOOR2 = (Q // 4) ** 2


def _well(kind: int, r: int) -> tuple[int, int]:
    rest, depth, a, lo, hi = _WELLS[kind]
    if 100 * r >= hi * S:
        return 0, 0
    if 100 * r <= lo * S:
        taper = S
    else:
        t = (100 * r - lo * S) // (hi - lo)
        taper = S - t**3 * (10 * S**2 - 15 * t * S + 6 * t**2) // S**4
    z = r - _round(rest * S, 100000)
    g = S - _round(a * z, 102400)
    for _ in range(10):
        g = g * g // S
    loss = _round(taper * (g - S) ** 2, S**2)
    return _round(depth * (loss - taper), 1000), taper if z <= 0 else taper - loss


def _bend(u: Vector, v: Vector) -> int:
    den = isqrt(max(_dot(u, u), _FLOOR2) * max(_dot(v, v), _FLOOR2))
    e = _round(_dot(u, v) * S, den) - _round(-250380004 * S, 10**9)
    return _round(2 * e**2, S)


def _twist(u: Vector, v: Vector, p: Vector) -> int:
    pp, up, vp = _dot(p, p), _dot(u, p), _dot(v, p)
    a = max(_dot(u, u) * pp - up**2, _FLOOR2**2)
    b = max(_dot(v, v) * pp - vp**2, _FLOOR2**2)
    den = isqrt(a * b)
    e = _round((_dot(u, v) * pp - up * vp) * S, den) - _round(-401947777 * S, 10**9)
    return _round(e**2, 10 * S)


@dataclass(frozen=True, slots=True)
class _TransferRow:
    kind: int
    d: Vector
    r: int
    energy: int
    w: int

    def outward(self, edge: Edge, site: int) -> Vector:
        return _negative(self.d) if site == edge[0] else self.d


TransferRows = dict[Edge, _TransferRow]
Choice = tuple[int, int, Vector]


def _transfer_row(kind: int, d: Vector) -> _TransferRow:
    r = isqrt(_dot(d, d) << 128)
    energy, w = _well(kind, r)
    return _TransferRow(kind, d, r, energy, w)


def _choices(site: int, edges: list[Edge], rows: TransferRows) -> list[Choice]:
    arms = [e for e in edges if rows[e].kind == HO and rows[e].w]
    if not arms:
        return [(-1, S, _ORIGIN)]
    divisor = S ** (len(arms) - 1)
    empty = prod(S - rows[e].w for e in arms)
    choices = [(-1, _round(empty, divisor), _ORIGIN)]
    for edge in arms:
        w = rows[edge].w * prod(S - rows[e].w for e in arms if e != edge)
        choices.append((_other(edge, site), _round(w, divisor), rows[edge].outward(edge, site)))
    return choices


def _transfer_pair(e: Edge, stars: Stars, rows: TransferRows) -> int:
    i, j = e
    row = rows[e]
    if row.kind != OO or not row.w or (len(stars[i]) == 1 and len(stars[j]) == 1):
        return _round(row.energy * U, S)
    p = row.outward(e, i)
    core = row.energy + _round(5117 * row.w, 1000)
    total = core * S**2
    left, right = _choices(i, stars[i], rows), _choices(j, stars[j], rows)
    single, double = _well(3, row.r), _well(4, row.r)
    for (h, x, u), (k, y, v) in product(left, right):
        if h == k:
            if h == -1:
                total += x * y * (row.energy - core)
            continue
        both = h >= 0 and k >= 0
        value, occupancy = double if both else single
        angle = 0
        if h >= 0:
            angle += _bend(u, p)
        if k >= 0:
            angle += _bend(v, _negative(p))
        if both:
            angle += _twist(u, v, p)
        total += x * y * (value - core + _round(occupancy * angle, S))
    return _round(total * U, S**3)


def _transfer_star(sp: Species, site: int, edges: list[Edge], rows: TransferRows) -> int:
    energy = 0
    for e, f in combinations(edges, 2):
        a, b = rows[e], rows[f]
        unlike = a.kind != b.kind
        pair = a.w * b.w
        if sp[site] == HYDROGEN:
            penalty = 4800 if unlike else 5000
            energy += _round(penalty * pair * U, 1000 * S**2)
            if unlike:
                z = S - (a.w if a.kind == HO else b.w)
                poly = -139 * S**2 + 1996 * S * z - 406 * z**2
                energy += _round(U * pair * poly, 1000 * S**4)
        elif not unlike:
            if a.kind == OO:
                energy += _round(5800 * pair * U, 1000 * S**2)
            else:
                angle = _bend(a.outward(e, site), b.outward(f, site))
                energy += _round((1000 * angle - 691 * S) * pair * U, 1000 * S**3)
    if sp[site] == OXYGEN:
        weights = (rows[e].w for e in edges if rows[e].kind == HO)
        for w1, w2, w3 in combinations(weights, 3):
            energy += _round(6500 * w1 * w2 * w3 * U, 1000 * S**3)
    return energy


def _transfer(sp: Species, graph: Graph, kick: Kicks) -> int:
    rows: TransferRows = {}
    for e, d in graph.items():
        kind = sp[e[0]] + sp[e[1]]
        hi = _WELLS[kind][4]
        if 10000 * _dot(d, d) <= (hi * Q + 100) ** 2:
            rows[e] = _transfer_row(kind, d)
    stars = _incident(len(sp), rows)
    energy = sum(_transfer_pair(e, stars, rows) for e in rows)
    energy += sum(_transfer_star(sp, i, edges, rows) for i, edges in enumerate(stars) if edges)

    # Hold the graph fixed, replacing just the probed edge's data. Terms
    # independent of that edge cancel exactly between the two integer sums.
    for edge in rows:
        original = rows[edge]
        affected = [edge]
        if original.kind == HO:
            oxygen, _ = _first(sp, edge, OXYGEN)
            affected.extend(f for f in stars[oxygen] if rows[f].kind == OO)
        for axis in range(3):
            difference = 0
            for step in (-1, 1):
                v = list(original.d)
                v[axis] += step
                rows[edge] = _transfer_row(original.kind, (v[0], v[1], v[2]))
                local = sum(_transfer_pair(e, stars, rows) for e in affected)
                local += sum(_transfer_star(sp, i, stars[i], rows) for i in edge)
                difference -= step * local
                rows[edge] = original
            _exchange(kick, edge[0], edge[1], axis, difference)
    return energy


def evaluate(
    sp: Species,
    G: Graph,
    *,
    seed: int = 0,
    temperature: int = 2000,
    ids: tuple[int, ...] | None = None,
) -> Result:
    """Prepare nitrogen sheets and compose all terms for one supplied graph."""
    sheets = marks(sp, seed, temperature, ids)
    _check_graph(sp, G)
    active: Graph = {}
    ho: Graph = {}
    for e, d in G.items():
        kind = _kind(sp, e)
        if kind == NO and sheets[_first(sp, e, NITROGEN)[0]] == 6:
            continue
        active[e] = d
        if kind in (HH, HO, OO):
            ho[e] = d

    total = _pair_sum(sp, active, ordinary=False)
    total.energy += _hoco(sp, active, total.kick)
    transfer_q59 = 0
    if ho:
        ordinary = _pair_sum(sp, ho, ordinary=True)
        total.energy -= ordinary.energy
        for target, subtract in zip(total.kick, ordinary.kick, strict=True):
            for axis in range(3):
                target[axis] -= subtract[axis]
        transfer_q59 = _transfer(sp, ho, total.kick)
    total.energy += _nitrogen_terms(sp, G, sheets, total.kick)
    return total.finish(transfer_q59)
