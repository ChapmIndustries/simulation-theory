"""Independent integer replay of CONTRACT_ChemistryEM_v0.1.

State takes the already frozen boundary (including tuple planes and rows).
There is a single clock for the two inner records. The caller authenticates
support and the genesis energy when loading a non-genesis boundary.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from hashlib import blake2b
from itertools import combinations
from math import isqrt
from struct import pack
from typing import NamedTuple

Q = 1 << 32
A = 7 * Q
U = 1 << 59
D = A // 256
R = 2 * D**2
G = 49
S = 2 * R**2
C = 2 * U * G // A
MASS = (1032, 16383)

Vec = tuple[int, int, int]
Vectors = tuple[Vec, ...]
Pair = tuple[int, int]
Plane = tuple[tuple[int, ...], ...]
Grids = tuple[Plane, Plane, Plane, Plane, Plane]
Kinds = tuple[int, ...]


def _require(ok: bool, why: str) -> None:
    if not ok:
        raise ValueError(why)


def _i64(x: int) -> bool:
    return type(x) is int and -(1 << 63) <= x < 1 << 63


def _checked(x: int) -> int:
    _require(_i64(x), "field exceeds i64")
    return x


def _nearest(x: int, denominator: int) -> int:
    a, b = divmod(x, denominator)
    if 2 * b > denominator or (2 * b == denominator and a % 2):
        return a + 1
    return a


def _dot(a: Vec, b: Vec) -> int:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _distance(a: int, b: int, period: int) -> int:
    return (a - b + period // 2) % period - period // 2


# Inner MD. All radial and coordination quantities use this distinct scale.
_ONE = 1 << 96
_OH2 = (96966 * Q) ** 2 // 100000**2
_Knot = tuple[int, int, int, int]


class _Law(NamedTuple):
    on: int
    off: int
    units: int
    knots: tuple[_Knot, ...]


def _compile() -> tuple[_Law, ...]:
    rows = (
        ("4.7446", "0.74144", "4401.21", 110, 170, 1),
        ("4.621", "0.96966", "3737.76", 130, 180, 1),
        ("5.213", "1.20752", "1580.19", 160, 200, 2),
    )
    result: list[_Law] = []
    with localcontext(Context(prec=70, rounding=ROUND_HALF_EVEN)):
        h, o = Decimal("1.00794"), Decimal("15.9994")
        pi = Decimal("3.14159265358979323846264338327950288")
        reduced = (h / 2, h * o / (h + o), o / 2)
        for mu, (depth, radius, freq, on, off, units) in zip(reduced, rows, strict=True):
            de, re, omega = Decimal(depth), Decimal(radius), Decimal(freq)
            a = 2 * pi * Decimal("2.99792458e10") * omega * Decimal("1e-10")
            a *= (mu * Decimal("1.66053906660e-27") / (2 * de * Decimal("1.602176634e-19"))).sqrt()
            table: list[_Knot] = []
            for k in range(2 * off + 1):
                g = (-a * (Decimal(k) / 200 - re)).exp()
                v = de * g * g
                attraction = 2 * de * g
                table.append((
                    int((v * _ONE).to_integral_value()),
                    int((-a * v / 100 * _ONE).to_integral_value()),
                    int((attraction * _ONE).to_integral_value()),
                    int((-a * attraction / 200 * _ONE).to_integral_value()),
                ))
            result.append(_Law(on, off, units, tuple(table)))
    return tuple(result)


_LAWS = _compile()


def _mul(a: int, b: int) -> int:
    return a * b // _ONE


def _switch(r: int, low: int, high: int) -> int:
    if 100 * r <= low * _ONE:
        return _ONE
    if 100 * r >= high * _ONE:
        return 0
    t = (100 * r - low * _ONE) // (high - low)
    return _ONE - t**3 * (10 * _ONE**2 - 15 * t * _ONE + 6 * t**2) // _ONE**4


def _hermite(y: int, dy: int, z: int, dz: int, t: int) -> int:
    p = 2 * (y - z) + dy + dz
    q = 3 * (z - y) - 2 * dy - dz
    return y + _mul(t, dy + _mul(t, q + _mul(t, p)))


class _Edge(NamedTuple):
    d: Vec
    w: int
    repulsive: int
    attractive: int
    onset: int


def _radial(kind: int, d: Vec) -> _Edge:
    law = _LAWS[kind]
    r = isqrt(_dot(d, d) << 128)
    w = _switch(r, law.on, law.off)
    if not w:
        return _Edge(d, 0, 0, 0, 0)
    k, t = divmod(200 * r, _ONE)
    v, dv, a, da = law.knots[k]
    u, du, b, db = law.knots[k + 1]
    vr = _mul(w, _hermite(v, dv, u, du, t))
    va = _mul(w, _hermite(a, da, b, db, t))
    onset = _ONE - _switch(r, 100, 135) if kind == 0 else 0
    return _Edge(d, w, vr, va, onset)


def _factor(x: int) -> int:
    if x <= 0:
        return _ONE
    y = 2 * x**2 // _ONE if x < _ONE // 4 else x - _ONE // 8
    return isqrt(_ONE**3 // (_ONE + 22859298 * y // (1 << 24)))


def _angle(a: Vec, b: Vec, w1: int, w2: int) -> int:
    c = 4 * _OH2 * _dot(a, b) * _ONE // ((_dot(a, a) + _OH2) * (_dot(b, b) + _OH2))
    e = c + 25038 * _ONE // 100000
    return _nearest(437 * w1 * w2 * e**2 * U, 200 * _ONE**4)


def _evaluate(
    species: Kinds, edges: dict[Pair, _Edge], owners: set[int] | None
) -> tuple[int, list[Pair]]:
    """Sum owner diagnostics, or the entire halo for a stencil sample."""
    oxygens: dict[int, dict[int, int]] = {}
    arms: dict[int, list[tuple[Vec, int]]] = {}
    for (i, j), edge in edges.items():
        if edge.w and species[i] != species[j]:
            if species[i] == 0:
                h, o, arm = i, j, edge.d
            else:
                x, y, z = edge.d
                h, o, arm = j, i, (-x, -y, -z)
            oxygens.setdefault(h, {})[o] = edge.w
            arms.setdefault(o, []).append((arm, edge.w))

    coordination: dict[int, int] = {}
    terms: dict[Pair, tuple[int, int, int]] = {}
    for (i, j), edge in edges.items():
        if not edge.w:
            continue
        mask = _ONE
        if edge.onset and i in oxygens and j in oxygens:
            product = _ONE
            for o in sorted(oxygens[i].keys() & oxygens[j].keys()):
                product = _mul(product, _ONE - _mul(oxygens[i][o], oxygens[j][o]))
            mask -= _mul(edge.onset, _ONE - product)
        w = _mul(edge.w, mask) * _LAWS[species[i] + species[j]].units
        coordination[i] = coordination.get(i, 0) + w
        coordination[j] = coordination.get(j, 0) + w
        # Keep the pair in the census even for a zero mask.
        terms[i, j] = w, _mul(edge.repulsive, mask), _mul(edge.attractive, mask)

    potential = 0
    bonds: list[Pair] = []
    for (i, j), (w, vr, va) in terms.items():
        if owners is not None and i not in owners:
            continue
        bi = _factor(coordination[i] - w - species[i] * _ONE)
        bj = _factor(coordination[j] - w - species[j] * _ONE)
        order = _mul(bi, bj)
        potential += _nearest((vr - _mul(va, order)) * U, _ONE)
        if owners is not None and order > _ONE // 2:
            d = edges[i, j].d
            if 10000 * _dot(d, d) < (_LAWS[species[i] + species[j]].on * Q) ** 2:
                bonds.append((i, j))
    for o, neighbours in arms.items():
        if owners is None or o in owners:
            for (a, w1), (b, w2) in combinations(neighbours, 2):
                potential += _angle(a, b, w1, w2)
    return potential, bonds


def _neighbours(cell: Pair, count: int) -> Iterator[Pair]:
    i, j = cell
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            yield (i + u) % count, (j + v) % count


def _candidates(n: int, ids: list[int], species: Kinds, x: Vectors) -> dict[Pair, _Edge]:
    # Three subcells per 7 Å wallet give width > 2Q + 1.
    bins: dict[Pair, list[int]] = {}
    edges: dict[Pair, _Edge] = {}
    for j in sorted(ids):
        xj, yj, _ = x[j]
        cell = 3 * xj // A, 3 * yj // A
        for near in _neighbours(cell, 3 * n):
            for i in bins.get(near, []):
                d = _distance(x[i][0], xj, n * A), _distance(x[i][1], yj, n * A), 0
                if _dot(d, d) <= (2 * Q + 1) ** 2:
                    edges[i, j] = _radial(species[i] + species[j], d)
        bins.setdefault(cell, []).append(j)
    return edges


def _chemistry(n: int, species: Kinds, x: Vectors) -> tuple[int, Vectors, tuple[Pair, ...]]:
    wallets: dict[Pair, list[int]] = {}
    for atom, (a, b, _) in enumerate(x):
        wallets.setdefault((a // A, b // A), []).append(atom)
    impulse = [[0, 0, 0] for _ in x]
    energy = 0
    bonds: list[Pair] = []
    for home, members in wallets.items():
        owners = set(members)
        halo = [i for cell in _neighbours(home, n) for i in wallets.get(cell, [])]
        edges = _candidates(n, halo, species, x)
        if not edges:
            continue
        value, census = _evaluate(species, edges, owners)
        energy += value
        bonds.extend(census)
        for (i, j), old in edges.items():
            if i not in owners and j not in owners:
                continue
            kind = species[i] + species[j]
            if 10000 * _dot(old.d, old.d) > (_LAWS[kind].off * Q + 100) ** 2:
                continue
            for axis, component in enumerate(old.d):
                if component == 0 and kind != 1:
                    continue
                # Only this oriented edge changes. Rebuild every coordination
                # and angle in the halo for each sample, including screening.
                delta = 0
                for offset in (-1, 1):
                    shifted = list(old.d)
                    shifted[axis] += offset
                    edges[i, j] = _radial(kind, (shifted[0], shifted[1], shifted[2]))
                    sample, _ = _evaluate(species, edges, None)
                    delta -= offset * sample
                edges[i, j] = old
                if i in owners:
                    impulse[i][axis] += delta
                if j in owners:
                    impulse[j][axis] -= delta
    return energy, tuple((a, b, c) for a, b, c in impulse), tuple(sorted(bonds))


# Charge transport and the Yee lattice. A plane is addressed as [j][i].
def _grid(n: int, entry: Callable[[int, int], int]) -> Plane:
    return tuple(tuple(entry(j, i) for i in range(n)) for j in range(n))


def _freeze(rows: list[list[int]]) -> Plane:
    return tuple(tuple(row) for row in rows)


def _weights(a: int, n: int) -> tuple[Pair, Pair]:
    i, u = divmod(a // 256, D)
    return (i, D - u), ((i + 1) % n, u)


def _deposit(n: int, x: Vectors, labels: Kinds) -> tuple[Plane, Plane]:
    pos = [[0] * n for _ in range(n)]
    neg = [[0] * n for _ in range(n)]
    for (a, b, _), q in zip(x, labels, strict=True):
        if q:
            plane = pos if q > 0 else neg
            for i, wx in _weights(a, n):
                for j, wy in _weights(b, n):
                    plane[j][i] += 2 * wx * wy
    _require(sum(map(sum, pos)) == R * labels.count(1), "positive carrier total")
    _require(sum(map(sum, neg)) == R * labels.count(-1), "negative carrier total")
    return _freeze(pos), _freeze(neg)


def _gather(n: int, x: Vectors, labels: Kinds, ex: Plane, ey: Plane) -> Vectors:
    result: list[Vec] = []
    for (a, b, _), q in zip(x, labels, strict=True):
        i, u = divmod(a // 256, D)
        j, v = divmod(b // 256, D)
        gx = (D - v) * ex[j][i] + v * ex[(j + 1) % n][i]
        gy = (D - u) * ey[j][i] + u * ey[j][(i + 1) % n]
        result.append((_nearest(q * C * gx, R * D), _nearest(q * C * gy, R * D), 0))
    return tuple(result)


def _segments(a: int, b: int, n: int) -> Iterator[Pair]:
    start = a // 256
    d = _distance(b // 256, start, n * D)
    low, high = sorted((start, start + d))
    while low < high:
        k = low // D
        cut = min(high, (k + 1) * D)
        yield k % n, cut - low if d > 0 else low - cut
        low = cut


def current(n: int, x: Vectors, newx: Vectors, labels: Kinds) -> tuple[Plane, Plane]:
    """Sum both rectilinear paths, splitting every leg at grid lines."""
    jx = [[0] * n for _ in range(n)]
    jy = [[0] * n for _ in range(n)]
    for (a, b, _), (a1, b1, _), q in zip(x, newx, labels, strict=True):
        if not q:
            continue
        for i, length in _segments(a, a1, n):
            for j, weight in _weights(b, n) + _weights(b1, n):
                jx[j][i] += q * length * weight
        for j, length in _segments(b, b1, n):
            for i, weight in _weights(a, n) + _weights(a1, n):
                jy[j][i] += q * length * weight
    return _freeze(jx), _freeze(jy)


def _div(fx: Plane, fy: Plane, j: int, i: int) -> int:
    return fx[j][i] - fx[j][i - 1] + fy[j][i] - fy[j - 1][i]


def _curl(n: int, ex: Plane, ey: Plane) -> Plane:
    return _grid(n, lambda j, i: ey[j][(i + 1) % n] - ey[j][i] - ex[(j + 1) % n][i] + ex[j][i])


def _advance(
    n: int, grids: Grids, curl: Plane, jx: Plane, jy: Plane, newx: Vectors, labels: Kinds
) -> Grids:
    ex, ey, b, pos, neg = grids
    b1 = _grid(n, lambda j, i: _checked(b[j][i] - _nearest(curl[j][i], 4)))
    vx = _grid(n, lambda j, i: _checked(ex[j][i] + b1[j][i] - b1[j - 1][i]))
    vy = _grid(n, lambda j, i: _checked(ey[j][i] - b1[j][i] + b1[j][i - 1]))
    ex1 = _grid(n, lambda j, i: _checked(vx[j][i] - jx[j][i]))
    ey1 = _grid(n, lambda j, i: _checked(vy[j][i] - jy[j][i]))
    pos1, neg1 = _deposit(n, newx, labels)
    for j in range(n):
        for i in range(n):
            change = pos1[j][i] - neg1[j][i] - pos[j][i] + neg[j][i]
            _require(change + _div(jx, jy, j, i) == 0, "charge continuity")
    return ex1, ey1, b1, pos1, neg1


def _sum3(p: Vec, m: Vec, e: Vec) -> Vec:
    return p[0] + m[0] + e[0], p[1] + m[1] + e[1], p[2] + m[2] + e[2]


def _drift(n: int, species: Kinds, x: Vectors, post: Vectors) -> Vectors:
    moved: list[Vec] = []
    for kind, (a, b, _), p in zip(species, x, post, strict=True):
        _require(all(map(_i64, p)), "successor momentum exceeds i64")
        dx, dy, dz = (_nearest(component, MASS[kind]) for component in p)
        _require(dx * dx + dy * dy + dz * dz <= Q**2, "drift exceeds 1 angstrom")
        moved.append(((a + dx) % (n * A), (b + dy) % (n * A), dz % (n * A)))
    return tuple(moved)


class Energy(NamedTuple):
    field: Fraction
    kinetic: Fraction
    potential: Fraction
    instantaneous: Fraction
    bath: Fraction
    total: Fraction


class Work(NamedTuple):
    electric: Fraction
    chemical: Fraction
    delivered: Fraction
    rounding: Fraction

    @property
    def mismatch(self) -> Fraction:
        return self.electric - self.delivered


def _matter_dot(species: Kinds, a: Vectors, b: Vectors) -> Fraction:
    by_kind = [0, 0]
    for kind, v, w in zip(species, a, b, strict=True):
        by_kind[kind] += _dot(v, w)
    return Fraction(by_kind[0], 4 * MASS[0] * U) + Fraction(by_kind[1], 4 * MASS[1] * U)


def _energy(
    n: int, grids: Grids, curl: Plane, species: Kinds, p: Vectors, post: Vectors, potential: int
) -> Energy:
    ex, ey, b, _, _ = grids
    squares = cross = 0
    for j in range(n):
        for i in range(n):
            squares += ex[j][i] ** 2 + ey[j][i] ** 2 + 4 * b[j][i] ** 2
            cross += b[j][i] * curl[j][i]
    hf = Fraction(G * (squares - cross), S)
    hk = _matter_dot(species, p, post)
    v = Fraction(potential, U)
    instant = Fraction(G * squares, S) + _matter_dot(species, p, p) + v
    return Energy(hf, hk, v, instant, Fraction(0), hf + hk + v)


def _momentum(n: int, grids: Grids, p: Vectors, support: Pair) -> Pair:
    ex, ey, b, _, _ = grids
    px = S * sum(v[0] for v in p) + support[0]
    py = S * sum(v[1] for v in p) + support[1]
    for j in range(n):
        for i in range(n):
            px += 4 * C * b[j][i] * (ey[j][i] + ey[j][(i + 1) % n])
            py -= 4 * C * b[j][i] * (ex[j][i] + ex[(j + 1) % n][i])
    return px, py


def _exchange(
    n: int, old: Grids, new: Grids, curl: Plane, jx: Plane, jy: Plane, support: Pair, electric: Vectors
) -> tuple[Pair, Fraction, Fraction]:
    """Compute support, delivered energy and rounding from local balances."""
    ex, ey, b, pos, neg = old
    ex1, ey1, b1, _, _ = new
    lx = ly = delivered = rounding = 0
    for j in range(n):
        up = (j + 1) % n
        for i in range(n):
            right = (i + 1) % n
            r = 4 * (b1[j][i] - b[j][i]) + curl[j][i]
            delivered += jx[j][i] * (ex[j][i] + ex1[j][i]) + jy[j][i] * (ey[j][i] + ey1[j][i])
            rounding += r * (b[j][i] + b1[j][i])
            rho = pos[j][i] - neg[j][i]
            lx += ex[j][i] * (rho + pos[j][right] - neg[j][right])
            lx += 4 * b1[j][i] * (jy[j][i] + jy[j][right]) - r * (ey[j][i] + ey[j][right])
            ly += ey[j][i] * (rho + pos[up][i] - neg[up][i])
            ly -= 4 * b1[j][i] * (jx[j][i] + jx[up][i]) - r * (ex[j][i] + ex[up][i])
    sx = support[0] + C * lx - S * sum(e[0] for e in electric)
    sy = support[1] + C * ly - S * sum(e[1] for e in electric)
    return (sx, sy), Fraction(G * delivered, S), Fraction(G * rounding, S)


def _signed(x: int) -> bytes:
    magnitude = abs(x)
    length = (magnitude.bit_length() + 7) // 8
    return pack("<BQ", int(x < 0), length) + magnitude.to_bytes(length, "little")


@dataclass(frozen=True, slots=True)
class State:
    n: int
    species: Kinds
    x: Vectors
    p: Vectors
    labels: Kinds
    grids: Grids
    band: Fraction
    tick: int = 0
    support: Pair = (0, 0)
    reference: Fraction | None = None
    potential: int = field(init=False)
    kick: Vectors = field(init=False)
    bonds: tuple[Pair, ...] = field(init=False)
    electric: Vectors = field(init=False)
    energy: Energy = field(init=False)
    _post: Vectors = field(init=False, repr=False)
    _curl: Plane = field(init=False, repr=False)

    def _validate(self) -> None:
        n = self.n
        _require(type(n) is int and n >= 3 and n * A < 1 << 63, "box dimension")
        _require(_i64(self.tick) and self.tick >= 0, "clock")
        _require(type(self.band) is Fraction and 0 <= self.band <= Fraction(1, 10), "energy band")
        _require(
            type(self.support) is tuple and len(self.support) == 2 and all(type(v) is int for v in self.support),
            "support must be an integer pair",
        )
        if self.tick == 0:
            _require(self.support == (0, 0) and self.reference is None, "invalid genesis history")
        else:
            _require(type(self.reference) is Fraction, "missing or invalid reference")
        _require(type(self.species) is tuple and all(type(k) is int and k in (0, 1) for k in self.species), "species")
        count = len(self.species)
        _require(type(self.labels) is tuple and len(self.labels) == count, "label shape")
        _require(all(type(q) is int and q in (-1, 0, 1) for q in self.labels), "formal charge")
        _require(sum(self.labels) == 0, "non-neutral labels")
        for vectors in (self.x, self.p):
            _require(type(vectors) is tuple and len(vectors) == count, "atom count")
            for v in vectors:
                _require(type(v) is tuple and len(v) == 3 and all(map(_i64, v)), "expected i64 triple")
                _require(v[2] == 0, "off plane")
        _require(all(0 <= a < n * A for v in self.x for a in v), "position outside box")
        _require(type(self.grids) is tuple and len(self.grids) == 5, "five-grid snapshot required")
        for plane in self.grids:
            _require(type(plane) is tuple and len(plane) == n, "plane shape")
            for row in plane:
                _require(type(row) is tuple and len(row) == n and all(map(_i64, row)), "grid row")
        ex, ey, _, pos, neg = self.grids
        _require(all(a >= 0 for plane in (pos, neg) for row in plane for a in row), "negative occupancy")
        _require((pos, neg) == _deposit(n, self.x, self.labels), "carrier binding")
        for j in range(n):
            for i in range(n):
                _require(_div(ex, ey, j, i) == pos[j][i] - neg[j][i], "Gauss residual")

    def __post_init__(self) -> None:
        self._validate()
        ex, ey, _, _, _ = self.grids
        curl = _curl(self.n, ex, ey)
        potential, kick, bonds = _chemistry(self.n, self.species, self.x)
        electric = _gather(self.n, self.x, self.labels, ex, ey)
        post = tuple(_sum3(p, m, e) for p, m, e in zip(self.p, kick, electric, strict=True))
        energy = _energy(self.n, self.grids, curl, self.species, self.p, post, potential)
        if self.reference is None:
            object.__setattr__(self, "reference", energy.total)
        else:
            _require(abs(energy.total - self.reference) <= self.band, "outside genesis energy band")
        object.__setattr__(self, "potential", potential)
        object.__setattr__(self, "kick", kick)
        object.__setattr__(self, "bonds", bonds)
        object.__setattr__(self, "electric", electric)
        object.__setattr__(self, "energy", energy)
        object.__setattr__(self, "_post", post)
        object.__setattr__(self, "_curl", curl)

    def step(self) -> tuple["State", Work]:
        _require(_i64(self.tick + 1), "clock overflow")
        newx = _drift(self.n, self.species, self.x, self._post)
        jx, jy = current(self.n, self.x, newx, self.labels)
        grids = _advance(self.n, self.grids, self._curl, jx, jy, newx, self.labels)
        support, delivered, rounding = _exchange(
            self.n, self.grids, grids, self._curl, jx, jy, self.support, self.electric
        )
        new = State(
            self.n, self.species, newx, self._post, self.labels, grids, self.band,
            self.tick + 1, support, self.reference,
        )
        we = _matter_dot(self.species, new.p, self.electric) + _matter_dot(self.species, new.p, new.electric)
        wm = _matter_dot(self.species, new.p, self.kick) + _matter_dot(self.species, new.p, new.kick)
        work = Work(we, wm, delivered, rounding)
        _require(new.energy.field - self.energy.field == rounding - delivered, "field work")
        _require(new.energy.kinetic - self.energy.kinetic == wm + we, "kinetic work")
        _require(
            new.energy.total - self.energy.total
            == rounding + work.mismatch + wm + new.energy.potential - self.energy.potential,
            "energy balance",
        )
        _require(
            _momentum(self.n, self.grids, self.p, self.support)
            == _momentum(new.n, new.grids, new.p, new.support),
            "momentum balance",
        )
        return new, work

    def root(self) -> str:
        bend = blake2b(digest_size=32, person=b"st-chem-bend")
        bend.update(pack("<4Q", 0x434D0002, self.n * A, self.tick, len(self.species)))
        bend.update(bytes(self.species))
        for vectors in (self.x, self.p):
            for v in vectors:
                bend.update(pack("<3q", *v))

        em = blake2b(digest_size=32, person=b"st-em-root")
        em.update(pack("<4Q", 2, self.n, self.n, self.tick))
        for plane in self.grids:
            for row in plane:
                em.update(pack(f"<{self.n}q", *row))

        outer = blake2b(digest_size=32, person=b"st-chem-em-v01")
        outer.update(pack("<Q", 0x454D0006))
        outer.update(bend.digest())
        outer.update(em.digest())
        outer.update(bytes(q + 1 for q in self.labels))
        if self.reference is None:
            raise ValueError("missing genesis energy")
        for value in (
            *self.support, self.reference.numerator, self.reference.denominator,
            self.band.numerator, self.band.denominator,
        ):
            outer.update(_signed(value))
        return outer.hexdigest()
