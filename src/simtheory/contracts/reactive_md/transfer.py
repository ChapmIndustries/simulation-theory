"""Mixed H-centred stars for TRANSFER. One rounded energy per distinct triple."""

from __future__ import annotations

from collections.abc import Iterator
from math import isqrt

from simtheory import reactive_fast
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_bend import H, S, U, Edge, Vector
from simtheory.contracts.reactive_md.coordination import Graph, Species, _change, _HALO8, _Stencil8, _well8

# meV coefficients, evaluated in the OH vacancy. No intermediate rescaling.
A, B, C = -139, 1996, -406


def _term(x: int, y: int) -> int:
    z = S - y
    poly = A * S * S + B * S * z + C * z * z
    return b.nearest(U * x * y * poly, 1000 * S**4)


def _occ(kind: int, d: Vector) -> int:
    return _well8(kind, isqrt(b.dot(d, d) << 128))[1]


def _stars(sp: Species, edges: Graph) -> Iterator[tuple[Edge, Edge]]:
    """Include the one-coordinate halo even for a zero central occupancy."""
    hh: list[Edge] = []
    oh: dict[int, list[Edge]] = {}
    for e, d in edges.items():
        i, j = e
        kind = sp[i] + sp[j]
        if kind == 2 or 10000 * b.dot(d, d) > _HALO8[kind]:
            continue
        if kind == 0:
            hh.append(e)
        else:
            h = i if sp[i] == H else j
            oh.setdefault(h, []).append(e)
    for pair in hh:
        for center in pair:
            for arm in oh.get(center, []):
                yield pair, arm


def extra(species: Species, edges: Graph) -> int:
    return sum(_term(_occ(0, edges[a]), _occ(1, edges[c])) for a, c in _stars(species, edges))


def correct(frame: b.State, stencil: reactive_fast._Stencil, evaluated: b.Evaluation) -> b.Evaluation:
    """Equal and opposite graph differences, with both arms varied independently."""
    edges = {e: d for e, d, kind, _ in stencil.edges if kind < 2}
    return correct_edges(frame.species, edges, evaluated)


def correct_edges(species: Species, edges: Graph, evaluated: b.Evaluation) -> b.Evaluation:
    """Apply the same TRANSFER correction to an already local H/O edge list."""
    value = evaluated.potential
    kick = [list(row) for row in evaluated.kick]
    for a, c in _stars(species, edges):
        x, y = _occ(0, edges[a]), _occ(1, edges[c])
        value += _term(x, y)
        for kind, e in enumerate((a, c)):
            i, j = e
            for axis in range(3):
                lo = _occ(kind, _change(edges[e], axis, -1))
                hi = _occ(kind, _change(edges[e], axis, 1))
                if kind == 0:
                    diff = _term(lo, y) - _term(hi, y)
                else:
                    diff = _term(x, lo) - _term(x, hi)
                kick[i][axis] += diff
                kick[j][axis] -= diff
    return b.Evaluation(value, tuple((u, v, w) for u, v, w in kick), evaluated.bonds)


# v0.10. Scalar patch energies and unit vectors use U=2^59. Lengths and
# the analytic occupancy kernels still use S=2^96. Do not quantize to a
# coordinate bin before differencing. See the RM-17 note for the sources.
def _at(n: int, scale: int = 1000000) -> int:
    return b.nearest(n * U, scale)


def _mul(x: int, y: int) -> int:
    return b.nearest(x * y, U)


def _radius(d: Vector) -> int:
    return isqrt(b.dot(d, d) << 128)


def _fall(r: int, lo: int, hi: int) -> int:
    return _at(b.taper(100 * r, lo, hi), S)


def _unit(v: Vector, r: int) -> Vector:
    denominator = max(r, S // 4)
    return tuple(b.nearest(z * b.Q**2 * U, denominator) for z in v)  # type: ignore[return-value]


def _surface(m: _Stencil8, hh: Edge, oh: Edge, h: int, o: int, spectator: Edge | None) -> int:
    """Delta from the old isolated motif, retaining all other interactions."""
    x, y = _radius(m.d[hh]), _radius(m.d[oh])
    u, v = _unit(m.arm(h, hh), x), _unit(m.arm(o, oh), y)
    a, p = m.rows[hh]
    c, q = m.rows[oh]
    old = _at(a, S) + _at(c, S) + _at(4478, 1000) + _term(p, q)
    old += b.nearest(4800 * p * q * U, 1000 * S**2)
    if spectator is None:
        dx, dy = _at(x, S) - _at(890076), _at(y, S) - _at(1217637)
        axial = dx + b.nearest(60 * dy, 100)
        target = _at(591000) + 8 * _mul(axial, axial) - 6 * _mul(dy, dy)
        error = [s - t for s, t in zip(u, v, strict=True)]
    else:
        from simtheory.contracts.reactive_md.coordination import COS8, _bend

        z = _radius(m.d[spectator])
        w = _unit(m.arm(o, spectator), z)
        value, occ = m.rows[spectator]
        old += _at(value, S) + _at(4411, 1000)
        bend = _bend(m.arm(o, spectator), m.arm(o, oh), COS8)
        old += b.nearest((1000 * bend - 691 * S) * q * occ * U, 1000 * S**3)
        dx, dy = _at(x, S) - _at(829000), _at(y, S) - _at(1329000)
        axial = dx + b.nearest(48 * dy, 100)
        target = _at(243706) + 8 * _mul(axial, axial) - 4 * _mul(dy, dy)
        dz = _at(z, S) - _at(968000)
        dc = b.nearest(b.dot(v, w), U) + _at(123601477, 10**9)
        target += 22 * _mul(dz, dz) + 2 * _mul(dc, dc)
        # cis H'-H'' = a O-H' + b O-H in unit-vector coordinates.
        error = [
            s - b.nearest(992110747 * t + 297993079 * j, 10**9)
            for s, t, j in zip(u, v, w, strict=True)
        ]
    return target + b.nearest(sum(d * d for d in error), 5 * U) - old


def _patch_star(m: _Stencil8, hh: Edge, oh: Edge) -> int:
    h = oh[0] if m.sp[oh[0]] == H else oh[1]
    o = sum(oh) - h
    x, y = _radius(m.d[hh]), _radius(m.d[oh])
    weight = _mul(U - _fall(x, 50, 68), _fall(x, 101, 131))
    weight = _mul(weight, _mul(U - _fall(y, 101, 119), _fall(y, 141, 167)))
    if not weight:
        return 0
    # The nearer competing arm limits participation. Max avoids a dependence
    # on permanent IDs when there are multiple equivalent blockers.
    block = 0
    for e in m.adj[h]:
        if e != hh and e != oh:
            block = max(block, _at(m.rows[e][1], S))
    arms: dict[Edge, int] = {}
    for e in m.adj[o]:
        if e == oh:
            continue
        r = _radius(m.d[e])
        if m.sp[sum(e) - o] != H:
            block = max(block, _fall(r, 160, 200))
        elif sum(e) - o == sum(hh) - h:
            block = max(block, _fall(r, 109, 155))
        else:
            arms[e] = _mul(U - _fall(r, 60, 80), _fall(r, 109, 155))
    weight = _mul(weight, U - block)
    if not weight:
        return 0
    total = 0
    for choice in [None, *arms]:
        other = max((t for e, t in arms.items() if e != choice), default=0)
        gate = _mul(weight, U - other)
        if choice is not None:
            gate = _mul(gate, arms[choice])
        if gate:
            total += _mul(gate, _surface(m, hh, oh, h, o, choice))
    return total


def patch(m: _Stencil8) -> int:
    return sum(_patch_star(m, a, c) for a, c in _stars(m.sp, m.d))


def patch_forces(m: _Stencil8, base: b.Evaluation) -> b.Evaluation:
    """Graph differences on the two endpoint stars, including blocker edges."""
    kick = [list(row) for row in base.kick]
    value = base.potential
    for a, c in _stars(m.sp, m.d):
        value += _patch_star(m, a, c)
        for e in set(m.adj[c[0]] + m.adj[c[1]]):
            i, j = e
            d, row = m.d[e], m.rows[e]
            for k in range(3):
                diff = 0
                for sign in (-1, 1):
                    v = _change(d, k, sign)
                    m.d[e] = v
                    m.rows[e] = _well8(m.sp[i] + m.sp[j], _radius(v))
                    diff -= sign * _patch_star(m, a, c)
                kick[i][k] += diff
                kick[j][k] -= diff
            m.d[e], m.rows[e] = d, row
    return b.Evaluation(value, tuple((x, y, z) for x, y, z in kick), base.bonds)
