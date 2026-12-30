"""Mixed H-centred stars for TRANSFER. One rounded energy per distinct triple."""

from __future__ import annotations

from collections.abc import Iterator
from math import isqrt

from simtheory import reactive_fast
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_bend import H, S, U, Edge, Vector
from simtheory.contracts.reactive_md.coordination import Graph, Species, _change, _HALO8, _well8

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
    value = evaluated.potential
    kick = [list(row) for row in evaluated.kick]
    for a, c in _stars(frame.species, edges):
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
