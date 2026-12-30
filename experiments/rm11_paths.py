"""RM-11 constrained paths. Floating geometry proposals, integer energies and gates."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from math import acos, ceil, cos, degrees, radians, sin
from typing import Any

from simtheory.rm10_minima import _edges
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import ATCT, PEROXIDE, TRANSFER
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


def _report(
    series: list[Image], crest: int, reactants: int, products: int, split: int | None = None
) -> dict[str, Any]:
    """Count both endpoints. Validate against separately positioned isolated fragments."""
    initial = series[0][1]
    final = series[-1][1]
    if max(abs(initial - reactants), abs(final - products)) * 10**6 > b.U:
        raise ValueError("fragment mismatch")
    peak, top = max(series, key=lambda item: item[1])
    low, climb = initial, 0
    digest = sha256()
    for (x, y), v in series:
        digest.update(f"{x.hex()} {y.hex()} {v}\n".encode("ascii"))
        low = min(low, v)
        climb = max(climb, v - low)
    result: dict[str, Any] = {
        "barrier_u": top - initial,
        "barrier_eV": (top - initial) / b.U,
        "grid_eV": (crest - initial) / b.U,
        "delta_eV": (final - initial) / b.U,
        "peak": peak,
        "valley_eV": (low - initial) / b.U,
        "max_climb_eV": climb / b.U,
        "profile": [round((series[k * (len(series) - 1) // 8][1] - initial) / b.U, 6) for k in range(9)],
        "images": len(series),
        "trace": digest.hexdigest(),
        "pass": 10 * (top - initial) <= b.U,
    }
    if split is not None:
        intermediate = series[split][1]
        result["complex_eV"] = (intermediate - initial) / b.U
        result["exit_eV"] = (max(v for _, v in series[split:]) - intermediate) / b.U
    return result


def _scan(version: int, energy: Energy, step: float) -> dict[str, Any]:
    oh, o2, hoo, hooh, twist = 0.96966, 1.20752, 1.331, 1.4518, 113.7
    rh, ph, wh = (0.971, 0.962, 0.95785) if version == 7 else (oh, oh, oh)
    ra, pa, wa = (104.29, 100.0, degrees(acos(-0.25038))) if version == 7 else (104.5, 104.5, 104.5)

    def capture(r: float, oo: float) -> law.Graph:
        return _edges((r, oo, ra), 1)

    def addition(r: float, oo: float) -> law.Graph:
        w = _bound(r, ph)
        angle = _lerp(ra, pa, w)
        return _edges((_lerp(rh, ph, w), oo, r, angle, angle, twist), 1)

    def cleavage(oo: float) -> law.Graph:
        r = _lerp(oh, ph, _bound(oo, 1.6, 2.0))
        return _edges((r, oo, r, pa, pa, twist), 1)

    def transfer(d: float, a: float) -> law.Graph:
        # O(donor) at origin, H on +x, O(acceptor) farther along +x.
        # OOH and HOH lie in perpendicular planes opening away from the encounter.
        oo = _lerp(o2, hoo, _bound(d, rh))
        arm = _lerp(oh, wh, _bound(a, wh))
        r, w = radians(ra), radians(wa)

        def xyz(x: float, y: float = 0.0, z: float = 0.0) -> b.Vector:
            base = 8 * b.Q
            return base + round(x * b.Q), base + round(y * b.Q), base + round(z * b.Q)

        positions = (
            xyz(oo * cos(r), oo * sin(r)), xyz(0.0), xyz(d), xyz(d + a),
            xyz(d + a - arm * cos(w), 0.0, arm * sin(w)),
        )
        return b.neighbours(16 * b.Q, positions)

    oxygen = energy(_species("OO"), _edges((o2,), 1))
    radical = energy(_species("HOO"), capture(rh, hoo))
    hydroxyl = energy(_species("OH"), _edges((oh,), 1))
    water = energy(_species("HOH"), _edges((wh, wh, wa), 1))
    cap, c1 = _mesh(Patch("HOO", (FAR, o2), (rh, hoo), capture), energy, step)
    via, c2 = _mesh(Patch("HOOH", (FAR, hoo), (ph, hooh), addition), energy, step)
    take, c3 = _mesh(Patch("OOHOH", (rh, FAR), (FAR, wh), transfer), energy, step)
    split = len(via) - 1
    sp = _species("HOOH")
    if via[-1][1] != energy(sp, cleavage(hooh)):
        raise ValueError("disconnected peroxide path")
    # Continue along the constrained peroxide exit, keeping both OH bonds.
    intervals = ceil((FAR - hooh) * 1000)
    for i in range(1, intervals + 1):
        oo = _lerp(hooh, FAR, i / intervals)
        r = _lerp(oh, ph, _bound(oo, 1.6, 2.0))
        v = energy(sp, cleavage(oo))
        via.append(((r, oo), v))
        c2 = max(c2, v)
    results = {
        "capture": _report(cap, c1, oxygen, radical),
        "branch": _report(via, c2, radical, 2 * hydroxyl, split),
        "transfer": _report(take, c3, radical + hydroxyl, oxygen + water),
    }
    if version == 9:  # Same geometry for both RM-13 laws.
        split = len(cap) - 1
        n = ceil(1000 * (FAR - hoo))
        for k in range(1, n + 1):
            oo = _lerp(hoo, FAR, k / n)
            value = energy(_species("HOO"), capture(oh, oo))
            cap.append(((oh, oo), value))
            c1 = max(c1, value)
        results["dissociation"] = _report(cap, c1, oxygen, hydroxyl, split)
        results.update(_hydrogen(energy, step, radical, oxygen, hydroxyl, water))
    return results


def paths() -> dict[str, Any]:
    """Compare both laws on coarse and fine meshes. Fine resampled crests score."""
    return {
        str(v): {name: _scan(v, f, h) for name, h in (("coarse", 0.02), ("fine", 0.01))}
        for v, f in ((7, PEROXIDE.potential), (8, ATCT.potential))
    }

# RM-13 positive external crests, meV. See the registration for the energy conventions.
TARGETS = {
    "water": 244, "dissociation": 714, "oxygen": 590, "branch": 0,
    "abstraction": 157, "transfer": 0, "capture": 0,
}


def _hydrogen(
    energy: Energy, step: float, radical: int, oxygen: int, hydroxyl: int, water: int
) -> dict[str, Any]:
    hh, oh = 0.74144, 0.96966
    hydrogen = energy(_species("HH"), _edges((hh,), 1))
    angle = radians(104.5)

    def surface(spectator: str) -> Surface:
        def graph(x: float, y: float) -> law.Graph:
            # x = HH, y = OH. Incoming or leaving H is always beyond the transferring one.
            base = 8 * b.Q

            def xyz(r: float, t: float = 0.0) -> b.Vector:
                return base + round(r * b.Q), base + round(t * b.Q), base

            points = [xyz(0), xyz(y), xyz(x + y)]
            if spectator:
                arm = oh if spectator == "H" else _lerp(1.20752, 1.331, _bound(y, oh))
                points.append(xyz(arm * cos(angle), arm * sin(angle)))
            return b.neighbours(16 * b.Q, tuple(points))

        return graph

    rows: dict[str, Any] = {}
    for key, side, initial, final in (
        ("water", "H", hydrogen + hydroxyl, water),
        ("oxygen", "", hydrogen, hydroxyl),
        ("abstraction", "O", radical, hydrogen + oxygen),
    ):
        start, end = (hh, FAR), (FAR, oh)
        if side == "O":
            start, end = end, start
        images, crest = _mesh(Patch("OHH" + side, start, end, surface(side)), energy, step)
        rows[key] = _report(images, crest, initial, final)
    return rows


def barriers() -> dict[str, Any]:
    results: dict[str, Any] = {}
    for key, energy in (("8", ATCT.potential), ("9", TRANSFER.potential)):
        rows: dict[str, Any] = {}
        for resolution, step in (("coarse", 0.02), ("fine", 0.01)):
            data = _scan(9, energy, step)
            if data.keys() != TARGETS.keys():
                raise ValueError("missing channel")
            for name, row in data.items():
                error = 1000 * row["barrier_u"] - TARGETS[name] * b.U
                row.update(target_meV=TARGETS[name], error_meV=error / b.U)
                row["pass"] = abs(error) <= 50 * b.U
            rows[resolution] = data
        results[key] = rows
    results["P"] = all(row["pass"] for row in results["9"]["fine"].values())
    return results
