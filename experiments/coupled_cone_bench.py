"""VB-1. From repo root run PYTHONPATH=src python experiments/coupled_cone_bench.py."""

from __future__ import annotations

import gc
import hashlib
import platform
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import DIRS, MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk_gauge import EMPTY, IDENTITY, Coin, Grid, Layer, Route, Site
from simtheory.coupled_cone import CoupledCone, Owner, Stats

REG = Path(__file__).resolve().parents[1] / "runs/2026-12-25_coupled_cone_REGISTRATION.md"
DIGEST = "c931221febe50c30c2db7325516e9004d692b8a386196716605e7709481703b2"
SUPPLEMENT = REG.with_name("2026-12-25_coupled_cone_sparse_REGISTRATION.md")
SPARSE_DIGEST = "a0bab0bd0694eec73c278f0f8287342f5efdf217be284c2a2c787ef4027dd4e3"
SIDES = (*range(4, 21), 24, 32, 48, 64, 96)
Q = tuple((x, y) for y in range(4) for x in range(4))
PAIRS = 7
N = 4
Schedule = list[tuple[Layer, Grid | None]]


def require(ok: bool, label: str) -> None:
    if not ok:
        raise AssertionError(label)


def prepare(w: int, sparse: bool, gauged: bool) -> tuple[CoupledBlock, Schedule]:
    # Full-density longitudinal oscillator. Integer fields stay divisible by four.
    s = EMState.vacuum(w, w, RULESET_PLASMA)
    for y in range(w):
        s.pos[y], s.neg[y], s.ex[y] = [MASS] * w, [MASS] * w, [4] * w
    coin: Coin = ((1, 0), (2, 0), (4, 0), (8, 0))
    cells = {(x, y): coin for x in range(w) for y in range(w)}
    incident: dict[Site, Coin] = {(0, 0): ((1, 0), (0, 0), (0, 0), (0, 0))} if sparse else cells
    start = CoupledBlock.start(s, incident, charge=1)
    steps: Schedule = []
    for t in range(N):
        routes: dict[Site, Route] = {}
        for x, y in cells:
            j = (x + 2 * y + t) % 4
            routes[x, y] = j, (j + 1) % 4, (j + 2) % 4, (j + 3) % 4
        temporal = tuple(tuple(((t + 1) * x + y + x * y) % 4 for x in range(w)) for y in range(w))
        steps.append((Layer(t == 0, routes), temporal if gauged else None))
    return start, steps


def check_counts(w: int, steps: Schedule, stats: Stats) -> None:
    """Independent distance calculation and forward tracing of all emitted rays."""
    sites = [(x, y) for y in range(w) for x in range(w)]
    dist = [0 if x < 4 else min(x - 3, w - x) for x in range(w)]
    sizes = tuple(sum(dist[x] + dist[y] <= 2 * k for x, y in sites) for k in range(N, -1, -1))
    require(stats.em.layer_sizes == sizes, "EM geometry")
    donors = faces = 0
    for k in range(N):
        region = {(x, y) for x, y in sites if dist[x] + dist[y] <= 2 * k}
        donors += sum(dist[x] + dist[y] <= 2 * k + 1 for x, y in sites)
        faces += sum((x, y) in region or ((x + 1) % w, y) in region or (x, (y + 1) % w) in region
                     for x, y in sites)
    require((stats.em.donor_cells, stats.em.bz_cells) == (donors, faces), "intermediate stages")
    require((sizes[0] < w * w) == (w >= 13), "EM read crossover")
    if w == 32:
        require((sizes[0], sum(sizes[1:])) == (256, 344), "registered EM count")

    # Only the first layer mixes. Follow each post-mix channel forward,
    # keeping paths that arrive in Q. Their input pairs may overlap.
    require([layer.mix for layer, _ in steps] == [True, False, False, False], "oracle domain")
    needed: set[tuple[Site, int]] = set()
    edges = [{(p, a) for p in Q for a in (0, 1)} for _ in range(N)]
    for start in sites:
        for j in IDENTITY:
            p, channel = start, j
            path = []
            for layer, _ in steps:
                channel = layer.routes[p].index(channel)
                dx, dy = DIRS[channel]
                dest = (p[0] + dx) % w, (p[1] + dy) % w
                path.append((p if channel < 2 else dest, channel % 2))
                p = dest
            if p in Q:
                needed.update(((start, j), (start, j ^ 1)))
                for t, edge in enumerate(path):
                    for earlier in range(t + 1):
                        edges[earlier].add(edge)
    require(stats.channel_sizes == (len(needed),) + (4 * len(Q),) * N, "channel counts")
    require(stats.link_sizes == (len(edges[0]), *map(len, edges)), "link counts")
    phases = 0
    for layer_edges, (_, temporal) in zip(edges, steps, strict=True):
        if temporal is None:
            continue
        endpoints: set[Site] = set()
        for (x, y), axis in layer_edges:
            dx, dy = DIRS[axis]
            endpoints.update(((x, y), ((x + dx) % w, (y + dy) % w)))
        phases += len(endpoints)
    require(stats.temporal_reads == phases, "phase reads")


def timed_box(start: CoupledBlock, steps: Schedule) -> tuple[int, dict[Site, Owner]]:
    t0 = perf_counter_ns()
    b = start
    for layer, temporal in steps:
        b = b.step(layer, temporal)
    grids = b._em.grids()  # avoid charging an extra public EM copy for projection
    w = b.walk
    out = {(x, y): Owner(tuple(g[y][x] for g in grids), w.links.ax[y][x], w.links.ay[y][x],
                         w.cells.get((x, y), EMPTY)) for x, y in Q}
    return perf_counter_ns() - t0, out


def timed_cone(start: CoupledBlock, steps: Schedule) -> tuple[int, dict[Site, Owner], Stats]:
    t0 = perf_counter_ns()
    cone = CoupledCone(start, steps)
    out = cone.render(Q, N)
    return perf_counter_ns() - t0, out, cone.stats


def measure(w: int, sparse: bool, gauged: bool) -> float:
    start, steps = prepare(w, sparse, gauged)
    root = start.state_root()
    times = []
    first = None
    for i in range(PAIRS):
        enabled = gc.isenabled()
        gc.disable()
        try:
            if (w + i) % 2:
                box_ns, box = timed_box(start, steps)
                cone_ns, local, stats = timed_cone(start, steps)
            else:
                cone_ns, local, stats = timed_cone(start, steps)
                box_ns, box = timed_box(start, steps)
        finally:
            if enabled:
                gc.enable()
        require(box == local and len(box) == len(Q), f"projection at side {w}, pair {i}")
        if first is None:
            first = stats
            check_counts(w, steps, stats)
        require(stats == first, "unstable counts")
        times.append((cone_ns, box_ns))
    require(root == start.state_root(), "checkpoint changed")
    ratio = median(c / b for c, b in times)
    c_ms, b_ms = (median(v) / 1_000_000 for v in zip(*times, strict=True))
    reads = stats.checkpoint_cells, stats.link_sizes[0], stats.channel_sizes[0]
    updates = stats.em.cells_computed, stats.link_updates, stats.channel_updates
    print(f"{w:2} {w*w:5} {N*w*w:5} {reads[0]:3} {reads[1]:3} {reads[2]:3} "
          f"{updates[0]:3} {updates[1]:3} {updates[2]:3} {stats.em.donor_cells:3} {stats.em.bz_cells:3} "
          f"{stats.temporal_reads:3} {stats.checkpoint_words:4} {c_ms:7.3f} {b_ms:8.3f} {ratio:.5f}")
    print("  ns", " ".join(f"{c}/{b}" for c, b in times))
    return ratio


def series(sides: tuple[int, ...], *, sparse: bool, gauged: bool) -> None:
    print("sparse" if sparse else "dense", "T=grid" if gauged else "T=None")
    print(" L  boxR  boxU  ER  LR  CR  EU  LU  CU don  B'   T ints cone_ms   box_ms median_ratio")
    prev = None
    crossing = None
    for w in sides:
        ratio = measure(w, sparse, gauged)
        if prev is not None and (prev[1] < 1) != (ratio < 1):
            print("  switch", prev[0], "->", w, "cone faster" if ratio < 1 else "box faster")
            if crossing is None and ratio < 1:
                crossing = prev[0], w
        prev = w, ratio
    print("First timing bracket", crossing)
    print(f"PASS {PAIRS * len(sides)} exact pairs, {PAIRS * len(sides) * len(Q)} owners, "
          "counts, checkpoint stability. First EM input saving at side 13.")


def main() -> None:
    require(hashlib.sha256(REG.read_bytes()).hexdigest() == DIGEST, "changed VB-1 registration")
    require(hashlib.sha256(SUPPLEMENT.read_bytes()).hexdigest() == SPARSE_DIGEST, "changed supplement")
    print("VB-1", DIGEST, platform.python_implementation(), platform.python_version(), platform.machine())
    print("Sparse supplement", SPARSE_DIGEST)
    series(SIDES, sparse=False, gauged=True)
    for gauged in (True, False):
        series(tuple(range(4, 17)), sparse=True, gauged=gauged)


if __name__ == "__main__":
    main()
