"""Compact OH + HOO two-anchor residual on TRANSFER, RM-20.

Edges in Graph have the canonical b.neighbours orientation x_i - x_j,
i < j. Use graph(frame) here because the original OH search is too short.
The four vectors inside _term point from each listed source to destination.
"""

from __future__ import annotations

from collections.abc import Iterator
from itertools import permutations, product

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_bend import H, O, Q, U, Edge, Vector, nearest
from simtheory.contracts.reactive_md import coordination as co
from simtheory.contracts.reactive_md.transfer import _at, _fall, _mul, _radius

# (rise start/end, fall start/end) in 0.01 Å. Order x,y,OO,spectator OH.
WINDOWS = ((65, 85, 132, 165), (75, 100, 201, 245), (96, 115, 152, 185), (60, 80, 110, 145))
HALO = tuple((off * Q + 100) ** 2 for _, _, _, off in WINDOWS)
CELL = 4 * Q  # 3.90 Å maximum two-edge reach plus two position units
# Anchor target minus TRANSFER, both quantized in U. See tests/test_ho2oh.py.
RC = -146478677160299907
TS = 92401049373543087


def check(frame: b.State) -> None:
    if type(frame) is not b.State or frame.box < 3 * CELL:
        raise ValueError("HO2OH requires at least three 4 Å cells per axis")


def graph(frame: b.State) -> co.Graph:
    """Rebuild the 27-cell neighbourhood every phase. No displacement skin."""
    check(frame)
    box = frame.box
    n, half = box // CELL, box // 2
    cells: dict[Vector, list[int]] = {}
    edges: co.Graph = {}
    for j, (x, y, z) in enumerate(frame.x):
        home = x * n // box, y * n // box, z * n // box
        axes = [((a - 1) % n, a, (a + 1) % n) for a in home]
        for p, q, r in product(*axes):
            for i in cells.get((p, q, r), ()):
                u, v, w = frame.x[i]
                d = (u - x + half) % box - half, (v - y + half) % box - half, (w - z + half) % box - half
                if 10000 * b.dot(d, d) <= HALO[1]:
                    edges[i, j] = d
        cells.setdefault(home, []).append(j)
    return edges


def _roles(sp: co.Species, edges: co.Graph) -> Iterator[tuple[Edge, Edge, Edge, Edge]]:
    """Distinct ordered Ht,Od,Oa,Ob,Hs assignments including zero-value halos."""
    # Build shorter second-arm lists at the edge owners. Walking two
    # unfiltered 2.45 Å edges could reach 4.90 Å before the halo test.
    adj: dict[int, list[int]] = {}
    distal: dict[int, list[int]] = {}
    spectator: dict[int, list[int]] = {}
    for (i, j), v in edges.items():
        adj.setdefault(i, []).append(j)
        adj.setdefault(j, []).append(i)
        s = 10000 * b.dot(v, v)
        if s <= HALO[2]:
            distal.setdefault(i, []).append(j)
            distal.setdefault(j, []).append(i)
        if s <= HALO[3]:
            spectator.setdefault(i, []).append(j)
            spectator.setdefault(j, []).append(i)
    for t, near in adj.items():
        if sp[t] != H:
            continue
        for d, a in permutations((i for i in near if sp[i] == O), 2):
            x = _vector(edges, t, d)
            if 10000 * b.dot(x, x) > HALO[0]:
                continue
            for o in distal.get(d, []):
                if sp[o] == O and o != a:
                    for h in spectator.get(a, []):
                        if sp[h] == H and h != t:
                            yield (t, d), (t, a), (d, o), (a, h)


def _vector(edges: co.Graph, i: int, j: int) -> Vector:
    if j < i:
        return edges[j, i]
    x, y, z = edges[i, j]
    return -x, -y, -z


def _bump(delta: int, width: int) -> int:
    if abs(delta) >= width:
        return 0
    z = nearest(delta * U, width)
    w = U - _mul(z, z)
    return _mul(_mul(w, w), w)


def _direction(v: Vector, length: int) -> Vector:
    scale = U * U // Q
    m = max(length, U // 4)
    return nearest(v[0] * scale, m), nearest(v[1] * scale, m), nearest(v[2] * scale, m)


def _term(arms: list[Vector], well_only: bool) -> int:
    weight = U
    lengths: list[int] = []
    for v, (a, b0, c, d) in zip(arms, WINDOWS, strict=True):
        r = _radius(v)
        weight = _mul(weight, _mul(U - _fall(r, a, b0), _fall(r, c, d)))
        if not weight:
            return 0
        lengths.append(_at(r, b.S))
    x, y = lengths[:2]
    q, total = x - y, x + y
    rc = _mul(_bump(q + _at(830340), _at(680000)), _bump(total - _at(2769660), _at(600000)))
    ts = 0 if well_only else _mul(_bump(q + _at(130000), _at(680000)), _bump(total - _at(2470000), _at(600000)))
    if not (rc or ts):
        return 0
    u, v1, z, w = (_direction(arm, length) for arm, length in zip(arms, lengths, strict=True))
    bend = _at(-co.COS8, 10**9)
    for delta in (U + nearest(b.dot(u, v1), U), bend - nearest(b.dot(u, z), U), bend - nearest(b.dot(v1, w), U)):
        weight = _mul(weight, _bump(delta, _at(550000)))
    return nearest(RC * _mul(weight, rc) + TS * _mul(weight, ts), U)


def _extra(sp: co.Species, edges: co.Graph, kick: list[list[int]] | None, well_only: bool) -> int:
    total = 0
    for role in _roles(sp, edges):
        arms = [_vector(edges, *edge) for edge in role]
        if any(10000 * b.dot(u, u) > limit for u, limit in zip(arms, HALO, strict=True)):
            continue
        total += _term(arms, well_only)
        if kick is None:
            continue
        for k, (i, j) in enumerate(role):
            original = arms[k]
            for axis in range(3):
                arms[k] = co._change(original, axis, -1)
                lo = _term(arms, well_only)
                arms[k] = co._change(original, axis, 1)
                diff = lo - _term(arms, well_only)
                kick[j][axis] += diff
                kick[i][axis] -= diff
            arms[k] = original
    return total


def potential(species: co.Species, edges: co.Graph) -> int:
    """Supply the enlarged graph, including OH pairs out to 2.45 Å + halo."""
    return co.transfer_potential(species, edges) + _extra(species, edges, None, False)


def forces(frame: b.State, *, well_only: bool = False) -> b.Evaluation:
    """well_only is the off-ledger ablation. Committed receipts always use both terms."""
    edges = graph(frame)
    base = co.transfer_forces(frame)
    kick = [list(v) for v in base.kick]
    extra = _extra(frame.species, edges, kick, well_only)
    return b.Evaluation(base.potential + extra, tuple((i, j, k) for i, j, k in kick), base.bonds)
