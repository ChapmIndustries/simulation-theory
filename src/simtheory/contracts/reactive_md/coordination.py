"""Water5 plus a coordination-dependent O–O well."""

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
