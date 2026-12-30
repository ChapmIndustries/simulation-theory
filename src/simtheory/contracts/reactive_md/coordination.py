"""Oxygen coordination models and the local ATcT fit."""

from __future__ import annotations

from itertools import product
from math import isqrt

from simtheory import reactive_fast
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_water5 as water
from simtheory.contracts.reactive_bend import H, O, Q, S, U, Edge, Evaluation, Vector, dot, nearest

Species = tuple[int, ...]
Graph = dict[Edge, Vector]
Row = tuple[int, int, int, int]
# (opposite ID, outward vector, radial row)
Arm = tuple[int, Vector, Row]
Side = list[Arm]
# OO, OH in 1e-4 Å, cos HOO times 1e9, OO depth in meV
RADICAL = (13310, 9710, -246829884, 2959)
PEROXIDE = (14518, 9620, -173648178, 2403)
TORSION = -401947777


def _morse(u: Vector, radius: int, depth: int, alpha: int) -> int:
    """S units. Approximate exp(-alpha dr) by ten squarings."""
    dr = isqrt(dot(u, u) << 128) - nearest(radius * S, 10000)
    g = S - nearest(alpha * dr, 102400)
    for _ in range(10):
        g = g * g >> 96
    return nearest(depth * g * (g - 2 * S), 1000 * S)


def _bare(row: Row, order: int) -> int:
    v, a, w, _ = row
    return nearest((v - (a * order >> 96)) * S, w)


def _bend(u: Vector, axis: Vector, target: int) -> int:
    """Soft normalization is inactive above a 0.25 Å arm length."""
    floor = (Q // 4) ** 2
    length = isqrt(max(dot(u, u), floor) * max(dot(axis, axis), floor))
    error = nearest(dot(u, axis) * S, length) - nearest(target * S, 10**9)
    return nearest(2 * error * error, S)


def _twist(u: Vector, v: Vector, axis: Vector) -> int:
    # Cosine between the two OH projections perpendicular to OO.
    d = dot(axis, axis)
    a, c = dot(u, axis), dot(v, axis)
    floor = (Q // 4) ** 4
    length = isqrt(max(dot(u, u) * d - a * a, floor) * max(dot(v, v) * d - c * c, floor))
    error = nearest((dot(u, v) * d - a * c) * S, length) - nearest(TORSION * S, 10**9)
    return nearest(error * error, 10 * S)


def _choices(sp: Species, side: Side) -> list[tuple[Vector | None, Row | None, int, int]]:
    """No H or exactly one H. Additional O or H neighbours block either motif."""
    result: list[tuple[Vector | None, Row | None, int, int]] = []
    for chosen in [-1] + [i for i, _, r in side if sp[i] == H and r[2]]:
        weight = S
        vec = None
        row = None
        for i, u, r in side:
            if i == chosen:
                weight = weight * r[2] >> 96
                vec, row = u, r
            else:
                weight = weight * (S - r[2]) >> 96
            if not weight:
                break
        if weight:
            result.append((vec, row, weight, chosen))
    return result


def _bond(sp: Species, axis: Vector, oo: Row, left: Side, right: Side) -> int:
    """axis points from left O to right O. The two H IDs must be distinct."""
    if not oo[2]:
        return 0
    total = 0
    q = b.order(2 * oo[2] - S)
    rev = (-axis[0], -axis[1], -axis[2])
    for (u, r, x, i), (v, t, y, j) in product(_choices(sp, left), _choices(sp, right)):
        if i == j:  # also excludes two empty arms
            continue
        double = u is not None and v is not None
        ro, rh, bend, depth = PEROXIDE if double else RADICAL
        corr = _morse(axis, ro, depth, 255) - _bare(oo, S)
        for arm, row, along in ((u, r, axis), (v, t, rev)):
            if arm is not None and row is not None:
                corr += _morse(arm, rh, 4621, 230) - _bare(row, q) + _bend(arm, along, bend)
        if u is not None and v is not None:
            corr += _twist(u, v, axis)
        total += nearest(corr * oo[2] * x * y * U, S**4)
    return total


def _change(u: Vector, k: int, sign: int) -> Vector:
    row = list(u)
    row[k] += sign
    return row[0], row[1], row[2]


def _radial(kind: int, u: Vector) -> Row:
    row: Row = b.radial(kind, dot(u, u))
    return row


def _extra(sp: Species, edges: Graph, kick: list[list[int]] | None) -> int:
    """One sum per star and per OO edge. A blocker is itself a force coordinate."""
    stars = water._stars(sp, edges)
    total = 0
    for o, star in stars.items():
        if sum(sp[i] == H for i in star) < 2:
            continue
        total += water.star_energy(sp, star)
        if kick is None:
            continue
        for i, arm in star.items():
            for k in range(3):
                star[i] = _change(arm, k, -1)
                lo = water.star_energy(sp, star)
                star[i] = _change(arm, k, 1)
                diff = lo - water.star_energy(sp, star)
                star[i] = arm
                kick[i][k] += diff
                kick[o][k] -= diff

    def side(o: int, other: int) -> Side:
        return [(i, u, _radial(O + sp[i], u)) for i, u in sorted(stars[o].items()) if i != other]

    for i, j in edges:
        if sp[i] != O or sp[j] != O:
            continue
        if not any(sp[h] == H for o in (i, j) for h in stars[o]):
            continue
        axis = stars[i][j]
        oo = _radial(2, axis)
        left, right = side(i, j), side(j, i)
        total += _bond(sp, axis, oo, left, right)
        if kick is None:
            continue
        for k in range(3):  # even a zero component can have an angular force
            a, c = _change(axis, k, -1), _change(axis, k, 1)
            diff = _bond(sp, a, _radial(2, a), left, right) - _bond(sp, c, _radial(2, c), left, right)
            kick[j][k] += diff
            kick[i][k] -= diff
        for o, arms in ((i, left), (j, right)):
            for pos, (h, u, row) in enumerate(arms):
                for k in range(3):
                    a, c = _change(u, k, -1), _change(u, k, 1)
                    arms[pos] = h, a, _radial(O + sp[h], a)
                    lo = _bond(sp, axis, oo, left, right)
                    arms[pos] = h, c, _radial(O + sp[h], c)
                    diff = lo - _bond(sp, axis, oo, left, right)
                    arms[pos] = h, u, row
                    kick[h][k] += diff
                    kick[o][k] -= diff
    return total


def potential(species: Species, edges: Graph) -> int:
    return int(b.potential(species, edges)) + _extra(species, edges, None)


def forces(frame: b.State) -> Evaluation:
    if type(frame) is not b.State:
        raise ValueError("frame")
    stencil = reactive_fast._Stencil(frame)
    base = stencil.evaluate()
    graph = {e: d for e, d, k, _ in stencil.edges if k}
    kick = [list(u) for u in base.kick]
    energy = base.potential + _extra(frame.species, graph, kick)
    return Evaluation(energy, tuple((u[0], u[1], u[2]) for u in kick), base.bonds)


# ReactiveMD v0.8. ATcT fit shared with the transfer law.
COS8 = -250380004
_WELLS8 = (  # 1e-5 angstrom, meV, 1e-2 per angstrom, taper limits in 1e-2 angstrom
    (74144, 4478, 200, 105, 140),
    (96966, 4411, 230, 125, 168),
    (120752, 5117, 255, 160, 200),
    (133100, 2789, 255, 160, 200),
    (145180, 2114, 255, 160, 200),
)
_HALO8 = tuple((row[4] * Q + 100) ** 2 for row in _WELLS8[:3])
Well8 = tuple[int, int]  # energy (S per eV), occupied fraction (S per one)
Choice8 = tuple[int, int, Vector]  # arm ID (-1 for empty), probability, outward vector


def _well8(kind: int, r: int) -> Well8:
    re, depth, alpha, lo, hi = _WELLS8[kind]
    taper = b.taper(100 * r, lo, hi)
    if not taper:
        return 0, 0
    dr = r - nearest(re * S, 100000)
    g = S - nearest(alpha * dr, 102400)
    for _ in range(10):
        g = g * g >> 96
    loss = nearest(taper * (g - S) ** 2, S * S)
    return nearest(depth * (loss - taper), 1000), taper if dr <= 0 else taper - loss


def _strain(arm: Vector) -> int:
    """OH vibration switch in S. Flat around the 0.96966 Å minimum."""
    r = 100 * isqrt(dot(arm, arm) << 128)
    return int(b.taper(r, 74, 96)) + nearest(35 * (S - b.taper(r, 101, 130)), 100)


def _pressure(r: int, u: Vector, v: Vector) -> int:
    x, y = _strain(u), _strain(v)
    active = x + y - nearest(x * y, S)
    return nearest(5 * active * b.taper(100 * r, 115, 165), 2 * S)


def _coupling(r: int, w: int, left: int, right: int) -> int:
    """Signed strain energy of one occupied H-O-O-H alternative, in S.

    The O-H well excess turns on continuously as either arm is strained.
    Its coefficient falls through zero near the peroxide O-O minimum.
    The outer choice weights and conditional occupancy remove separated
    arms. No atom IDs are used to distinguish incoming and resident H.
    """
    excess = max(0, left + right + nearest(8822 * S, 1000))
    smooth = nearest(excess * excess, excess + nearest(10 * S, 1000))
    cap = nearest(3736 * S, 1000)
    amplitude = nearest(cap * smooth, cap + smooth)
    signed = nearest(amplitude * (2 * b.taper(100 * r, 120, 170) - S), S)
    return nearest(w * signed, S)


class _Stencil8:
    """Vary one independent edge. Only its two stars and dependent wells can change."""

    def __init__(self, sp: Species, graph: Graph, *, saddle: bool = False, coupled: bool = False):
        self.saddle = saddle
        self.coupled = coupled
        self.sp = sp
        self.d: Graph = {}
        self.rows: dict[Edge, Well8] = {}
        self.adj: dict[int, list[Edge]] = {}
        for e, u in graph.items():
            i, j = e
            kind = sp[i] + sp[j]
            square = dot(u, u)
            if 10000 * square <= _HALO8[kind]:
                self.d[e] = u
                self.rows[e] = _well8(kind, isqrt(square << 128))
                self.adj.setdefault(i, []).append(e)
                self.adj.setdefault(j, []).append(e)

    def arm(self, i: int, e: Edge) -> Vector:
        u = self.d[e]
        return (-u[0], -u[1], -u[2]) if i == e[0] else u

    def star(self, i: int) -> int:
        from itertools import combinations

        edges = self.adj[i]
        if len(edges) < 2:
            return 0
        center = self.sp[i]
        total = 0
        for a, c in combinations(edges, 2):
            kinds = self.sp[a[0] + a[1] - i] + self.sp[c[0] + c[1] - i]
            w = self.rows[a][1] * self.rows[c][1]
            if not w:
                continue
            if center == H:
                penalty = 4800 if kinds == 1 else 5000
            elif kinds == 2:
                penalty = 5800
            elif kinds == 0:
                bend = _bend(self.arm(i, a), self.arm(i, c), COS8)
                total += nearest((1000 * bend - 691 * S) * w * U, 1000 * S**3)
                continue
            else:
                continue  # HOO bend belongs to the conditional OO well
            total += nearest(penalty * w * U, 1000 * S**2)
        if center == O and len(edges) >= 3:
            oh = [e for e in edges if self.sp[e[0] + e[1] - i] == H]
            for a, c, d in combinations(oh, 3):
                w = self.rows[a][1] * self.rows[c][1] * self.rows[d][1]
                total += nearest(6500 * w * U, 1000 * S**3)
        return total

    def choices(self, i: int) -> list[Choice8]:
        # Exact products before division. Inserting a zero arm has no effect.
        from math import prod

        arms = [(a + c - i, self.rows[a, c][1], self.arm(i, (a, c))) for a, c in self.adj[i]
                if self.sp[a + c - i] == H and self.rows[a, c][1]]
        if not arms:
            return [(-1, S, b.ZERO)]
        options: list[Choice8] = []
        for selected, _, u in [(-1, 0, b.ZERO), *arms]:
            weight = prod(w if selected == j else S - w for j, w, _ in arms)
            if weight:
                options.append((selected, nearest(weight, S ** (len(arms) - 1)), u))
        return options

    def pair(self, e: Edge) -> int:
        i, j = e
        base, occ = self.rows[e]
        if self.sp[i] + self.sp[j] != 2 or not occ or len(self.adj[i]) == len(self.adj[j]) == 1:
            return nearest(base * U, S)
        # Empty, one H, two distinct opposite H. All other outcomes retain
        # only the compressed bare core. No separate OO-dependent OH order.
        core = base + nearest(5117 * occ, 1000)
        axis = self.arm(i, e)
        back = self.arm(j, e)
        r = isqrt(dot(axis, axis) << 128)
        total = core * S**2
        for (h, x, u), (k, y, v) in product(self.choices(i), self.choices(j)):
            if h == k:
                if h < 0:
                    total += x * y * (base - core)
                continue
            both = min(h, k) >= 0
            well, w = _well8(4 if both else 3, r)
            angle = _bend(u, axis, COS8) if h >= 0 else 0
            if k >= 0:
                angle += _bend(v, back, COS8)
            if both:
                angle += _twist(u, v, axis)
                if self.saddle:
                    angle = nearest(angle, 2)
                    well += _pressure(r, u, v)
                elif self.coupled:
                    left = self.rows[min(i, h), max(i, h)][0]
                    right = self.rows[min(j, k), max(j, k)][0]
                    well += _coupling(r, w, left, right)
            total += x * y * (well - core + nearest(w * angle, S))
        return nearest(total * U, S**3)

    def energy(self) -> int:
        return sum(self.pair(e) for e in self.d) + sum(self.star(i) for i in self.adj)

    def gradient(self) -> tuple[Vector, ...]:
        kick = [[0, 0, 0] for _ in self.sp]
        for e, u in self.d.items():
            i, j = e
            kind = self.sp[i] + self.sp[j]
            save = self.rows[e]
            stars = [n for n in e if len(self.adj[n]) > 1]
            dependent: list[Edge] = []
            if kind == 1:
                o = i if self.sp[i] == O else j
                dependent = [(a, c) for a, c in self.adj[o] if self.sp[a] == self.sp[c]]
            for k in range(3):
                diff = 0
                for sign in (-1, 1):
                    d = _change(u, k, sign)
                    self.d[e] = d
                    self.rows[e] = _well8(kind, isqrt(dot(d, d) << 128))
                    value = self.pair(e)
                    for n in stars:
                        value += self.star(n)
                    for other in dependent:
                        value += self.pair(other)
                    diff -= sign * value
                kick[i][k] += diff
                kick[j][k] -= diff
                self.d[e], self.rows[e] = u, save
        return tuple((r[0], r[1], r[2]) for r in kick)


def potential8(species: Species, edges: Graph) -> int:
    return _Stencil8(species, edges).energy()


def _evaluate_fit(frame: b.State, *, transport: bool, coupled: bool = False) -> Evaluation:
    if type(frame) is not b.State:
        raise ValueError("frame")
    census = reactive_fast._Stencil(frame)
    model = _Stencil8(frame.species, {e: u for e, u, _, _ in census.edges}, coupled=coupled)
    base = Evaluation(model.energy(), model.gradient(), tuple(sorted(census.bonds)))
    if transport:
        from simtheory.contracts.reactive_md import transfer

        return transfer.correct(frame, census, base)
    return base


def forces8(frame: b.State) -> Evaluation:
    return _evaluate_fit(frame, transport=False)


def transfer_potential(species: Species, edges: Graph) -> int:
    from simtheory.contracts.reactive_md import transfer

    return potential8(species, edges) + transfer.extra(species, edges)


def transfer_forces(frame: b.State) -> Evaluation:
    return _evaluate_fit(frame, transport=True)


def coupled_potential(species: Species, edges: Graph) -> int:
    from simtheory.contracts.reactive_md import transfer

    return _Stencil8(species, edges, coupled=True).energy() + transfer.extra(species, edges)


def coupled_forces(frame: b.State) -> Evaluation:
    return _evaluate_fit(frame, transport=True, coupled=True)


def saddle_potential(species: Species, edges: Graph) -> int:
    from simtheory.contracts.reactive_md import transfer

    model = _Stencil8(species, edges, saddle=True)
    return model.energy() + transfer.extra(species, edges) + transfer.patch(model)


def saddle_forces(frame: b.State) -> Evaluation:
    from simtheory.contracts.reactive_md import transfer

    if type(frame) is not b.State:
        raise ValueError("frame")
    census = reactive_fast._Stencil(frame)
    model = _Stencil8(frame.species, {e: u for e, u, _, _ in census.edges}, saddle=True)
    base = Evaluation(model.energy(), model.gradient(), tuple(sorted(census.bonds)))
    return transfer.patch_forces(model, transfer.correct(frame, census, base))
