"""Off-ledger four-atom, two-coordinate bottleneck search for RM-12.

ReactiveMD v0.6 keeps F from reactive_bend. No clock runs here. Distances
are in 1e-5 angstrom before nearest-even rounding to the position lattice.
Indices are O, spectator H, transferred H, leaving H. The spectator points
into y>0, the leaving arm into y<=0 unless cis. No periodic face crossings.
"""
from __future__ import annotations

import json
from collections import deque
from dataclasses import asdict, dataclass
from hashlib import sha256
from heapq import heappop, heappush
from itertools import combinations
from math import isqrt
from pathlib import Path
from typing import Any

from simtheory.contracts import reactive_bend as b

SPECIES = (b.O, b.H, b.H, b.H)
SCALE = 100000
HH = 74144
OH = 96966
LOW = -16000
HIGH = 112000
BOX = 24 * b.Q
DEST = Path("runs/2026-12-29_rm12_barrier.json")
Point = tuple[int, int]
Record = dict[str, Any]


def vec(length: int, cosine: int, sign: int) -> Point:
    """Planar arm, with sine evaluated at 1e-15 precision before rounding."""
    sine = isqrt((SCALE**2 - cosine**2) * SCALE**4)
    return (b.nearest(length * b.Q * cosine, SCALE**2),
            sign * b.nearest(length * b.Q * sine, SCALE**4))


@dataclass(frozen=True)
class Slice:
    spectator_cos: int = -25038
    attack_cos: int = -100000
    spectator_length: int = OH
    cis: bool = False

    def positions(self, hh: int, oh: int) -> tuple[b.Vector, ...]:
        origin = BOX // 2
        sx, sy = vec(self.spectator_length, self.spectator_cos, 1)
        dx, dy = vec(hh, -self.attack_cos, 1 if self.cis else -1)
        x = b.nearest(oh * b.Q, SCALE)
        return tuple((origin + u, origin + v, origin) for u, v in
                     ((0, 0), (sx, sy), (x, 0), (x + dx, dy)))

    def energy(self, hh: int, oh: int) -> int:
        pts = self.positions(hh, oh)
        # Here the whole active patch fits inside 7 A. Retain the contract halo.
        edges: dict[b.Edge, b.Vector] = {}
        for i, j in combinations(range(4), 2):
            dx, dy = pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]
            if dx * dx + dy * dy <= (2 * b.Q + 1)**2:
                edges[i, j] = dx, dy, 0
        return b.potential(SPECIES, edges)


def adjacent(i: int, n: int, diagonal: bool) -> list[int]:
    row, col = divmod(i, n)
    return [(row + a) * n + col + c for a in (-1, 0, 1) for c in (-1, 0, 1)
            if (a or c) and (diagonal or not (a and c)) and 0 <= row + a < n and 0 <= col + c < n]


def bottleneck(values: list[int], n: int, source: int, sink: int, diagonal: bool) -> int:
    """Smallest ceiling under which the two endpoint nodes connect."""
    queue = [(values[source], source)]
    visited = {source}
    while queue:
        height, i = heappop(queue)
        if i == sink:
            return height
        for j in adjacent(i, n, diagonal):
            if j not in visited:
                # First insertion is optimal since the extra cost depends only on j.
                visited.add(j)
                heappush(queue, (max(height, values[j]), j))
    raise ArithmeticError("disconnected grid")


def shortest(values: list[int], n: int, source: int, sink: int, height: int) -> list[int]:
    """Fewest axial edges at the four-neighbor minimax height, deterministic ties."""
    if values[source] > height:
        raise ArithmeticError("ceiling too low")
    parent = {source: source}
    todo = deque([source])
    while todo:
        i = todo.popleft()
        if i == sink:
            path = [i]
            while path[-1] != source:
                path.append(parent[path[-1]])
            return path[::-1]
        for j in adjacent(i, n, False):
            if j not in parent and values[j] <= height:
                parent[j] = i
                todo.append(j)
    raise ArithmeticError("ceiling too low")


def scan(plane: Slice, step: int, profile: bool = False) -> Record:
    if step <= 0 or LOW % step or HIGH % step or step % 10:
        raise ValueError("choose a multiple of 10 dividing both limits")
    grid = range(LOW, HIGH + 1, step)
    n = len(grid)
    source = grid.index(0) * n + n - 1
    sink = (n - 1) * n + grid.index(0)

    def coords(i: int) -> Point:
        return HH + grid[i // n], OH + grid[i % n]

    values = [plane.energy(*coords(i)) for i in range(n*n)]
    for i, expected in ((source, ((0, 1), (2, 3))), (sink, ((0, 1), (0, 2)))):
        e = b.local_evaluation(BOX, SPECIES, plane.positions(*coords(i)))
        if e.bonds != expected or e.potential != values[i]:
            raise ArithmeticError("endpoint species or energy mismatch")
    start = values[source]
    peak = bottleneck(values, n, source, sink, False)
    alt = bottleneck(values, n, source, sink, True)
    path = shortest(values, n, source, sink, peak)
    crest = max(path, key=values.__getitem__)
    hh, oh = coords(crest)
    trial = (peak, hh, oh)
    for a, c in zip(path, path[1:]):
        x, y = coords(a)
        u, v = coords(c)
        for k in range(1, 10):
            hx, oy = x + (u - x) * k // 10, y + (v - y) * k // 10
            trial = max(trial, (plane.energy(hx, oy), hx, oy))
    report: Record = dict(
        slice=asdict(plane), step=step, nodes=n*n, axial_steps=len(path)-1,
        reactants=start, products=values[sink], delta=values[sink]-start,
        crest=[hh, oh], barrier=peak-start, eight_neighbor_barrier=alt-start,
        subdivided_crest=list(trial[1:]), subdivided_barrier=trial[0]-start,
    )
    if profile:
        report["profile_index_hh_oh_relative_energy"] = [
            [k, *coords(i), values[i]-start] for k, i in enumerate(path)
            if k % 20 == 0 or i == crest or i == sink
        ]
        # Diagnostic splitting at the minimum inside the shared-H pocket.
        mid = min((i for i in range(n*n)
                   if 85000 <= coords(i)[0] <= 105000 and 105000 <= coords(i)[1] <= 125000),
                  key=values.__getitem__)

        def mark(i: int) -> Record:
            pos = plane.positions(*coords(i))
            f = b.local_evaluation(BOX, SPECIES, pos)
            if f.potential != values[i]:
                raise ArithmeticError("interior potential mismatch")
            return dict(hh_oh=coords(i), relative_energy=values[i]-start, bonds=f.bonds)

        report["pocket"] = mark(mid)
        for label, left, right in (("entry", source, mid), ("exit", mid, sink)):
            ceiling = bottleneck(values, n, left, right, False)
            segment = shortest(values, n, left, right, ceiling)
            report[label] = mark(max(segment, key=values.__getitem__))
    return report


def main() -> None:
    rows = [scan(Slice(), d, d == 250) for d in (2000, 1000, 500, 250)]
    rows.extend(scan(plane, 1000) for plane in (
        Slice(spectator_cos=0), Slice(spectator_cos=-50000),
        Slice(attack_cos=-86603), Slice(attack_cos=-50000), Slice(attack_cos=0),
        Slice(spectator_length=93000), Slice(spectator_length=101000),
        Slice(attack_cos=-86603, cis=True),
    ))
    # Truong & Evans, J Phys Chem 98 (1994) 9560, Table 1, parenthesized TS.
    ts = Slice(-12360, -95528, 96800, cis=True)
    ref = dict(slice=asdict(ts), hh_oh=[82900, 132900],
               relative_to_default_reactants=ts.energy(82900, 132900)-rows[0]["reactants"])
    result = dict(
        potential_sha256=sha256(Path(b.__file__).read_bytes()).hexdigest(),
        scale_per_angstrom=SCALE, scale_per_cosine=SCALE, scale_per_eV=b.U,
        hh_eq=HH, oh_eq=OH, offset_bounds=[LOW, HIGH], rows=rows, cc_geometry=ref,
    )
    with DEST.open("x", encoding="ascii") as f:
        f.write(json.dumps(result, separators=(",", ":")) + "\n")
    for r in rows:
        print(r["step"], r["slice"], r["subdivided_crest"],
              *(round(r[x]/b.U, 9) for x in ("barrier", "eight_neighbor_barrier", "subdivided_barrier", "delta")))
    print(sha256(DEST.read_bytes()).hexdigest(), DEST)


if __name__ == "__main__":
    main()
