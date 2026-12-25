"""UC cold-query benchmark. Run with PYTHONPATH=src python experiments/em_cone_bench.py.

Both paths start at the same prevalidated, resident tick-zero checkpoint.
Time construction + render versus scalar step() calls + projection onto Q.
Exclude common setup, distance oracle, answer checks and final disposal.
"""

from __future__ import annotations

import platform
import random
from statistics import median
from time import perf_counter_ns

from simtheory.contracts.lattice_em import MASS, RULESET_LATTICE_EM_V0, RULESET_PLASMA, EMState
from simtheory.em_cone import EMCone

SEED = 20261225
CASES = (  # width, height, side of square Q, target tick
    *((16, 16, 1, t) for t in (1, 4, 8, 9, 32, 128)),
    (16, 16, 4, 4), (16, 16, 16, 4),
    (32, 24, 3, 6), (32, 24, 3, 18),
    (64, 64, 1, 4), (64, 64, 8, 4),
    (128, 128, 1, 4), (128, 128, 8, 8),
)
Region = tuple[tuple[int, int], ...]
Answer = dict[tuple[int, int], tuple[int, ...]]


def checkpoint(w: int, h: int, law: int) -> EMState:
    rng = random.Random(SEED)
    s = EMState.vacuum(w, h, ruleset=law)
    for g in (s.ex, s.ey, s.bz):
        for row in g:
            for x in range(w):
                row[x] = rng.randint(-9, 9)
    for y in range(h):
        for x in range(w):
            s.pos[y][x] = rng.choice((0, MASS // 4, MASS // 2, MASS)) if law == RULESET_PLASMA else rng.randrange(6)
            s.neg[y][x] = rng.randrange(6)
    if law == RULESET_PLASMA:
        for y in range(h):
            for x in range(w):
                nx, ny = s.link_densities(x, y)
                s.px[y][x] = rng.randint(-9, 9) if nx else 0
                s.py[y][x] = rng.randint(-9, 9) if ny else 0
    s.validate()
    return s


def oracle(w: int, h: int, q: int, t: int) -> tuple[tuple[int, ...], int, int]:
    """Count distances directly on the torus, without the renderer's expansion code."""
    dx = [0 if i < q else min(i - q + 1, w - i) for i in range(w)]
    dy = [0 if j < q else min(j - q + 1, h - j) for j in range(h)]
    distances = [a + b for a in dx for b in dy]
    # A plaquette contributes to its own, its right and its upper output.
    plaquettes = [min(a + b, dx[(i + 1) % w] + b, a + dy[(j + 1) % h])
                  for i, a in enumerate(dx) for j, b in enumerate(dy)]
    sizes = tuple(sum(d <= 2 * k for d in distances) for k in range(t, -1, -1))
    donors = sum(d <= 2 * k + 1 for k in range(t) for d in distances)
    bz = sum(d <= 2 * k for k in range(t) for d in plaquettes)
    return sizes, donors, bz


def box_query(s: EMState, region: Region, t: int) -> tuple[Answer, int]:
    start = perf_counter_ns()
    for _ in range(t):
        s = s.step()
    grids = s.grids()
    answer = {(x, y): tuple(g[y][x] for g in grids) for x, y in region}
    return answer, perf_counter_ns() - start


def cone_query(s: EMState, region: Region, t: int) -> tuple[Answer, int, EMCone]:
    start = perf_counter_ns()
    cone = EMCone(s)
    answer = cone.render(region, t)
    return answer, perf_counter_ns() - start, cone


def main() -> None:
    print(f"{platform.python_implementation()} {platform.python_version()}  seed={SEED}  cold pairs=3")
    print("id  box       q   T   reads  updates     full  saved% fullTicks  donors     Bz")
    timings = []
    checked = 0
    for idx, (w, h, q, t) in enumerate(CASES, 1):
        region = tuple((x, y) for y in range(q) for x in range(q))
        sizes, donors, bz = oracle(w, h, q, t)
        expected = sizes, sizes[0], sum(sizes[1:]), donors, bz
        for version, law in (("0.1", RULESET_LATTICE_EM_V0), ("0.2", RULESET_PLASMA)):
            s = checkpoint(w, h, law)
            root = s.state_root()
            pairs = []
            for trial in range(3):
                label = f"case {idx}, v{version}, pair {trial + 1}"
                if (idx + trial) % 2:
                    got, c, cone = cone_query(s, region, t)
                    want, b = box_query(s, region, t)
                else:
                    want, b = box_query(s, region, t)
                    got, c, cone = cone_query(s, region, t)
                if s.state_root() != root or got.keys() != want.keys():
                    raise AssertionError(f"{label}: checkpoint changed or wrong output keys")
                for cell, values in want.items():
                    if got[cell] != values or any(type(v) is not int for v in got[cell]):
                        raise AssertionError(f"{label} at {cell}: cone {got[cell]}, box {values}")
                st = cone.stats
                actual = st.layer_sizes, st.checkpoint_cells, st.cells_computed, st.donor_cells, st.bz_cells
                if actual != expected:
                    raise AssertionError(f"{label}: work {actual}, oracle {expected}")
                checked += len(want)
                pairs.append((c, b))
                del cone
            med_c = median(c for c, _ in pairs)
            med_b = median(b for _, b in pairs)
            raw = " ".join(f"{c}/{b}" for c, b in pairs)
            timings.append(f"{idx:2}  {version}  {med_c / 1e6:9.3f} {med_b / 1e6:9.3f}   {raw}")
        # Both laws and all repeats were independently checked against the same counts.
        full = w * h * t
        saved = 100 * (full - st.cells_computed) / full
        full_ticks = st.layer_sizes[1:].count(w * h)
        print(f"{idx:2}  {w:3}x{h:<3} {q:3} {t:3} {st.checkpoint_cells:7} {st.cells_computed:8} {full:8}"
              f" {saved:7.2f} {full_ticks:9} {st.donor_cells:7} {st.bz_cells:6}")
    print("id    v   cone_ms    box_ms   raw cone/box ns (odd ids C-B-C first, even ids B-C-B first)")
    print(*timings, sep="\n")
    print(f"PASS {len(timings) * 3} pairs, {checked} owner tuples including repeats, all work counts exact")


if __name__ == "__main__":
    main()
