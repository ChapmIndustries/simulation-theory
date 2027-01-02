"""RM-57 constrained minimax paths and N3 slices from the integer potential."""

from __future__ import annotations

import argparse
import heapq
import math
from functools import partial
from collections.abc import Callable
from pathlib import Path
from typing import Any

from simtheory import mixed_box_core as box, mixed_sources_core as src
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import mixed, nitrogen_recombination as nr, nitrogen_three_body as nt

PIN = "a9766fa0dfd577f257b076e01723a5214ecc6908418eff83788908a0596ffe16"
STEM = "2027-01-02_rm57_"
KCAL = 23.060548867
Q = b.Q
Row = dict[str, Any]
NHH, NNN = (2, 0, 0), (2, 2, 2)
Pt = tuple[int, int]


def energy(law: int, sp: tuple[int, ...], r: float, s: float = 4, angle: float = 180) -> float:
    a = math.radians(angle)
    x = ((10 * Q + round(r * Q), 10 * Q, 10 * Q), (10 * Q,) * 3,
         (10 * Q + round(s * math.cos(a) * Q), 10 * Q + round(s * math.sin(a) * Q), 10 * Q))
    edges = mixed.neighbours(26 * Q, x[:len(sp)])
    return (nr.evaluate if law == 33 else nt.evaluate)(sp, edges).potential / b.U


def refine(fn: Callable[[float], float], lo: float, hi: float) -> tuple[float, float]:
    for _ in range(32):
        x, y = (2 * lo + hi) / 3, (lo + 2 * hi) / 3
        if fn(x) < fn(y):
            hi = y
        else:
            lo = x
    return fn((lo + hi) / 2), (lo + hi) / 2


def connect(grid: dict[Pt, float], start: Pt, goal: Pt) -> list[Pt]:
    """Dijkstra on bottleneck height. Secondary additive cost favors low valleys."""
    queue = [(grid[start], 0.0, start)]
    costs = {start: queue[0][:2]}
    parent: dict[Pt, Pt] = {}
    while queue:
        peak, cost, here = heapq.heappop(queue)
        if here == goal:
            path = [here]
            while path[-1] != start:
                path.append(parent[path[-1]])
            return path[::-1]
        if (peak, cost) != costs[here]:
            continue
        r, s = here
        for a in (-1, 0, 1):
            for z in (-1, 0, 1):
                nxt = (r + a, s + z)
                if nxt not in grid or not (a or z):
                    continue
                v = grid[nxt]
                key = max(peak, v), cost + math.hypot(a, z) * (5 + v)
                if nxt not in costs or key < costs[nxt]:
                    parent[nxt], costs[nxt] = here, key
                    heapq.heappush(queue, (*key, nxt))
    raise ArithmeticError("disconnected grid")


def path(law: int, angle: int, h2: float, nh: float) -> tuple[Row, list[Row]]:
    def v(r: float, s: float) -> float:
        return energy(law, NHH, r, s, angle)

    rr, ss = range(75, 206), range(60, 206)
    grid = {(r, s): v(r / 100, s / 100) for r in rr for s in ss}
    route = connect(grid, (205, 74), (104, 205))
    images = [dict(angle=angle, step=i, NH_A=r / 100, HH_A=s / 100, eV=grid[r, s])
              for i, (r, s) in enumerate(route)]
    peak = max(map(grid.__getitem__, route))
    ceiling = max(v((r + i * (t - r) / 10) / 100, (s + i * (u - s) / 10) / 100)
                  for (r, s), (t, u) in zip(route, route[1:]) for i in range(11))
    bound, step = max((min(grid[r, s] for r in rr), s) for s in range(74, 206))
    # Refine the relaxed crossing at 0.001 A over +/-0.015 A in s.
    # Search whole r grid each time, then refine within the winning bracket.
    samples: list[tuple[float, float, float]] = []
    for h in range(10 * step - 15, 10 * step + 16):
        s0 = h / 1000
        _, i = min((v(r / 100, s0), r) for r in rr)
        emin, r0 = refine(partial(v, s=s0), (i - 1) / 100, (i + 1) / 100)
        samples.append((emin, r0, s0))
    crest, r0, s0 = max(samples)
    return dict(law=law, angle=angle, grid_eV=peak, grid_bound_eV=bound, connected_eV=ceiling,
                relaxed_eV=crest, NH_A=r0, HH_A=s0, forward=(crest-h2)*KCAL, reverse=(crest-nh)*KCAL,
                delta=(nh-h2)*KCAL, connected_forward=(ceiling-h2)*KCAL), images


def scan(law: int, out: Path) -> None:
    box.check(src.digest(src.ROOT / (STEM + "REGISTRATION.md")) == PIN, "RM-57 pin")
    if law == 34:
        box.freeze_57()
    mins = [refine(partial(energy, law, sp), lo, hi)
            for sp, lo, hi in (((0, 0), 0.6, 0.9), ((2, 0), 0.9, 1.2), ((2, 2), 0.9, 1.3))]
    print(law, "minima eV,A", mins, flush=True)
    peaks: list[Row] = []
    routes: list[Row] = []
    for angle in range(180, 89, -15):
        row, images = path(law, angle, mins[0][0], mins[1][0])
        peaks.append(row)
        routes.extend(images)
        print(row, flush=True)
    nn, re = mins[2]
    bohr = 0.529177210903
    probes: list[Row] = []
    for label, r, s, theta, target in (
        ("Wang_min", 2.40*bohr, 2.40*bohr, 120, 1.90),
        ("Wang_TS", 2.23*bohr, 2.80*bohr, 119, 2.05),
        ("VT_min", 1.271, 1.271, 115.6, 53.1/KCAL),
        ("VT_TS", 1.181, 1.481, 116.7, 56.5/KCAL),
        ("VT_linear", 1.246, 1.246, 180, 112.4/KCAL),
        ("VT_vdW", 1.098, 4.182, 82.3, -0.09/KCAL),
        ("VT_triangle", 1.54, 1.54, 60, 154.2/KCAL),
    ):
        value = energy(law, NNN, r, s, theta) - energy(law, (2, 2), r if label == "VT_vdW" else re)
        probes.append(dict(label=label, r=r, s=s, angle=theta, above_N2_eV=value, reference_eV=target))
        print(probes[-1])
    cuts: list[Row] = []
    for a in (120, 180):
        for k in range(101):
            d = k / 100
            e, r = min((energy(law, NNN, j/100, j/100+d, a)-nn, j/100) for j in range(95, 161))
            cuts.append(dict(angle=a, difference=d, r_A=r, s_A=r+d, above_N2_eV=e))
        print(a, "d=0, .10, .20, .30, .40, .50, .60, .70", [x["above_N2_eV"] for x in cuts[-101:][:71:10]])
    entrance: list[Row] = [dict(r_A=i/100, pair_eV=energy(law, (2, 2), i/100),
                     end_eV=energy(law, NNN, re, i/100)-nn,
                     bent_eV=energy(law, NNN, re, i/100, 120)-nn) for i in range(110, 451)]
    for name, rows in (("path", routes), ("peaks", peaks), ("n3", probes), ("cuts", cuts), ("entrance", entrance)):
        box.write_table(out / f"{STEM}{law}_{name}.tsv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("law", type=int, choices=(33, 34))
    scan(parser.parse_args().law, src.ROOT)
