"""Passive per-atom decomposition of the two RM-13 integer impulses.

ATCT replaces the earlier law. Use an additive split *within* v0.8:
bare fitted pairs, all angular increments, then nonangular coordination
(competition, water bonus and the change to the conditional OO well).
An angular increment is a rounded term minus the same rounded term with
bends and twist zeroed. This convention allocates even the last tick.
The fourth component is the actual v0.9 mixed-star increment.
"""

from collections.abc import Iterable
from itertools import product
from math import isqrt

from simtheory import reactive_fast
from simtheory.contracts.reactive_bend import H, O, S, U, ZERO, Edge, State, Vector, dot, nearest
from simtheory.contracts.reactive_md import coordination as c
from simtheory.contracts.reactive_md.transfer import _stars, _term

Parts = tuple[Vector, Vector, Vector, Vector]


def _plain_oo(m: c._Stencil8, e: Edge) -> int:
    """Conditional OO with angle and twist set to zero, same rounding as pair()."""
    i, j = e
    base, occ = m.rows[e]
    if not occ or len(m.adj[i]) == len(m.adj[j]) == 1:
        return nearest(base * U, S)
    core = base + nearest(5117 * occ, 1000)
    radius = isqrt(dot(m.d[e], m.d[e]) << 128)
    total = core * S**2
    for (h, x, _), (k, y, _) in product(m.choices(i), m.choices(j)):
        if h == k and h >= 0:
            continue
        well = base if h == k else c._well8(4 if min(h, k) >= 0 else 3, radius)[0]
        total += x * y * (well - core)
    return nearest(total * U, S**3)


def _hoh(m: c._Stencil8, o: int, e: Edge) -> int:
    """Only HOH stars containing the independently varied OH arm can change."""
    total = 0
    for f in m.adj[o]:
        if f == e or m.sp[f[0] + f[1] - o] != H:
            continue
        w = m.rows[e][1] * m.rows[f][1]
        angle = c._bend(m.arm(o, e), m.arm(o, f), c.COS8)
        total += nearest((1000 * angle - 691 * S) * w * U, 1000 * S**3) - nearest(-691 * w * U, 1000 * S**2)
    return total


def _terms(m: c._Stencil8, e: Edge, kind: int, mixed: list[tuple[Edge, Edge]]) -> tuple[int, int, int, int]:
    """Only energy terms that can differ at the two stencil points matter."""
    pair = nearest(m.rows[e][0] * U, S)
    angular = 0
    coord = sum(m.star(i) for i in e if len(m.adj[i]) > 1)
    if kind == 1:
        o = e[0] if m.sp[e[0]] == O else e[1]
        hoh = _hoh(m, o, e)
        coord -= hoh
        angular += hoh
        for f in m.adj[o]:
            if m.sp[f[0]] == m.sp[f[1]]:
                plain = _plain_oo(m, f)
                coord += plain
                angular += m.pair(f) - plain
    elif kind == 2:
        plain = _plain_oo(m, e)
        coord += plain - pair
        angular += m.pair(e) - plain
    extra = sum(_term(m.rows[a][1], m.rows[b][1]) for a, b in mixed)
    return pair, angular, coord, extra


def _candidates(frame: State, edges: Iterable[Edge] | None) -> c.Graph:
    if edges is None:
        return {e: d for e, d, _, _ in reactive_fast._edges(frame)}
    box, half = frame.box, frame.box // 2
    graph: c.Graph = {}
    for i, j in edges:
        if not 0 <= i < j < len(frame.x):
            raise ValueError("candidate edge must have i < j in frame")
        a, b, z = frame.x[i]
        u, v, w = frame.x[j]
        graph[i, j] = ((a - u + half) % box - half, (b - v + half) % box - half, (z - w + half) % box - half)
    return graph


def decompose(
    species: tuple[int, ...],
    box: int,
    x: tuple[Vector, ...],
    ids: Iterable[int],
    *,
    transfer: bool,
    edges: Iterable[Edge] | None = None,
) -> dict[int, Parts]:
    """Return (pair, bend, ATCT, TRANSFER) in signed J units, before doubling.

    Optional candidate edges must cover all neighbours within 2 Å plus
    one position tick, including spectators. Strict bonds are insufficient.
    The full stencil filters this list before choosing which edges to vary.
    """
    frame = State(box, species, x, (ZERO,) * len(x))
    out = {i: [[0, 0, 0] for _ in range(4)] for i in ids}
    if any(not 0 <= i < len(x) for i in out):
        raise ValueError("atom outside frame")
    m = c._Stencil8(species, _candidates(frame, edges))
    mixed: dict[Edge, list[tuple[Edge, Edge]]] = {}
    if transfer:
        for star in _stars(species, m.d):
            for arm in star:
                mixed.setdefault(arm, []).append(star)
    for e, u in m.d.items():
        i, j = e
        if i not in out and j not in out:
            continue
        kind = species[i] + species[j]
        stars = mixed.get(e, [])
        saved = m.rows[e]
        for axis in range(3):
            samples: list[tuple[int, int, int, int]] = []
            for sign in (-1, 1):
                d = c._change(u, axis, sign)
                m.d[e] = d
                m.rows[e] = c._well8(kind, isqrt(dot(d, d) << 128))
                samples.append(_terms(m, e, kind, stars))
            for n, (lo, hi) in enumerate(zip(*samples, strict=True)):
                if i in out:
                    out[i][n][axis] += lo - hi
                if j in out:
                    out[j][n][axis] -= lo - hi
        m.d[e], m.rows[e] = u, saved

    def vector(row: list[int]) -> Vector:
        return row[0], row[1], row[2]

    return {i: (vector(a), vector(b), vector(d), vector(t)) for i, (a, b, d, t) in out.items()}
