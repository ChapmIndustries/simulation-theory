"""Shared RM-11 path machinery (moved from experiments/rm11_paths.py; used by RM-11 and RM-15 angles)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from math import acos, ceil, cos, degrees, radians, sin  # noqa: F401

from simtheory.contracts import reactive_bend as b  # noqa: F401
from simtheory.contracts.reactive_md import coordination as law

Node = tuple[int, int]
Point = tuple[float, float]
Energy = Callable[[law.Species, law.Graph], int]
Surface = Callable[[float, float], law.Graph]
Image = tuple[Point, int]
FAR = 2.4


@dataclass(frozen=True)
class Patch:
    elements: str
    start: Point
    end: Point
    graph: Surface


def _species(labels: str) -> law.Species:
    return tuple(b.H if label == "H" else b.O for label in labels)


def _lerp(a: float, c: float, t: float) -> float:
    return c if t == 1.0 else a + t * (c - a)


def _bound(d: float, eq: float, off: float = 1.8) -> float:
    t = min(1.0, max(0.0, (off - d) / (off - eq)))
    return t * t * (3.0 - 2.0 * t)


def _route(v: dict[Node, int], last: Node) -> tuple[list[Node], int]:
    """Rectangular monotone DAG. First minimize the crest, then the energy integral."""
    m, n = last
    origin = (0, 0)
    crest = {origin: v[origin]}
    incoming: dict[Node, list[Node]] = {}
    for i in range(m + 1):
        for j in range(n + 1):
            u = (i, j)
            if u == origin:
                continue
            adj = [(x, y) for x, y in ((i - 1, j), (i, j - 1), (i - 1, j - 1)) if x >= 0 and y >= 0]
            incoming[u] = adj
            crest[u] = max(v[u], min(crest[p] for p in adj))

    # Trapezoidal action in normalized Manhattan progress, scaled by 2mn.
    # Using a second pass keeps a lower-action prefix if a later peak dominates.
    action = {origin: 0}
    parent: dict[Node, Node] = {}
    for u, adj in incoming.items():
        if crest[u] <= crest[last]:
            action[u], parent[u] = min(
                (action[p] + (v[u] + v[p]) * (n * (u[0] - p[0]) + m * (u[1] - p[1])), p)
                for p in adj if p in action
            )
    path = [last]
    while path[-1] != origin:
        path.append(parent[path[-1]])
    return path[::-1], crest[last]


def _mesh(surface: Patch, energy: Energy, step: float) -> tuple[list[Image], int]:
    sp = _species(surface.elements)
    x, y = surface.start
    a, c = surface.end
    m, n = max(1, ceil(abs(a - x) / step)), max(1, ceil(abs(c - y) / step))

    def point(i: int, j: int) -> Point:
        return _lerp(x, a, i / m), _lerp(y, c, j / n)

    def value(q: Point) -> int:
        return energy(sp, surface.graph(*q))

    v = {(i, j): value(point(i, j)) for i in range(m + 1) for j in range(n + 1)}
    route, crest = _route(v, (m, n))
    series: list[Image] = [(surface.start, v[0, 0])]
    for u in route[1:]:
        x0, y0 = series[-1][0]
        x1, y1 = point(*u)
        count = max(1, ceil(1000 * max(abs(x1 - x0), abs(y1 - y0))))
        for k in range(1, count):
            q = _lerp(x0, x1, k / count), _lerp(y0, y1, k / count)
            series.append((q, value(q)))
        series.append(((x1, y1), v[u]))
    return series, crest
