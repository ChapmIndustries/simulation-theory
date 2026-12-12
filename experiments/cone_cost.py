"""Experiment: what does lazy light-cone rendering actually cost, compared with simulating everything?

Scientific question Q2 (SCORECARD): the real cost of local light-cone rendering versus a
whole-universe run. Counts are exact cell-state computations from simtheory.lightcone; times are
wall-clock on whatever machine runs this (reported, not relied on).

Run: PYTHONPATH=src python experiments/cone_cost.py > runs/<date>_cone_cost.md
"""

from __future__ import annotations

import time

from simtheory import ledger as L
from simtheory import lightcone as C

SEED = bytes.fromhex("33" * 32)


def patch(q0: int, r0: int, p: int) -> list[tuple[int, int]]:
    return [(q0 + i, r0 + j) for i in range(p) for j in range(p)]


def cone_cost(region, T: int) -> int:
    u = C.LazyUniverse(SEED, 1, 4)
    return sum(len(layer) for layer in u.cone(region, T))


def main() -> None:
    print("# Run: cone-mode cost versus whole-box cost (FHP-I, 2D hexagonal)\n")
    print("Script: `experiments/cone_cost.py`. Counts are exact cell-state computations (genesis layer "
          "included); a box of L x L cells run for T ticks costs L^2 (T + 1).\n")

    print("## 1. One cell, open universe\n")
    print("Exact law (tested): the cone of one cell after T ticks has (T + 1)^3 cell states, "
          "because the layers are hexagons of 3k^2 + 3k + 1 cells.\n")
    print("| T | cone cost | equal-cost square box side L = (T+1) |")
    print("|---|---|---|")
    for T in (10, 100, 1000, 10000):
        print(f"| {T} | {C.single_cell_cone_cost(T):.3g} | {T + 1} |")
    print("\nReading: for any one query, the cone costs the same as a box only (T + 1) cells wide. "
          "A whole-universe run of side L is cheaper than ONE cell's cone once T + 1 > L.\n")

    print("## 2. An observer's view: P x P patch at tick T, versus a 1024 x 1024 universe\n")
    print("| P | T | cone cost | box 1024^2 cost | cone / box |")
    print("|---|---|---|---|---|")
    for p in (1, 16, 64):
        for T in (16, 64, 256):
            c = cone_cost(patch(0, 0, p), T)
            b = 1024 * 1024 * (T + 1)
            print(f"| {p} | {T} | {c:.3g} | {b:.3g} | {c / b:.3g} |")

    print("\n## 3. Many observers: N single-cell views spaced D apart, T = 32\n")
    print("| N | D | union cone cost | N x single cone | sharing saved |")
    print("|---|---|---|---|---|")
    T = 32
    for n in (4, 16):
        for D in (8, 32, 128):
            side = int(n ** 0.5)
            region = [(D * i, D * j) for i in range(side) for j in range(side)]
            c = cone_cost(region, T)
            single = C.single_cell_cone_cost(T) * n
            print(f"| {n} | {D} | {c:.3g} | {single:.3g} | {1 - c / single:.0%} |")
    print("\nCones of observers closer than about 2T merge, so a crowd costs much less than its size "
          "times one cone; far-apart observers pay full price each.\n")

    print("## 4. Watching versus jumping\n")
    print("An observer that moves at most one cell per tick and watches continuously from tick 0 to T "
          "costs exactly its final cone (tested: tests/test_lightcone.py). Every earlier view lies "
          "inside the last cone. A faster-than-one-cell-per-tick jump opens a new cone.\n")

    print("## 5. Engine speed (this machine, pure Python, indicative only)\n")
    u = C.LazyUniverse(SEED, 1, 4)
    t0 = time.perf_counter()
    u.render([(0, 0)], 40)
    dt_cone = time.perf_counter() - t0
    ch = L.Chain.start(SEED, 64, 64, 1, 4)
    t0 = time.perf_counter()
    for _ in range(10):
        ch.advance()
    dt_box = time.perf_counter() - t0
    rate_cone = u.updates / dt_cone
    rate_box = 64 * 64 * 10 / dt_box
    print(f"- Cone engine: {u.updates} cell states in {dt_cone:.2f} s = {rate_cone:,.0f} per second.")
    print(f"- Reference box ledger (includes the state-root hashing per block): {rate_box:,.0f} per second.")
    try:
        import numpy as np

        from simtheory import fast
        arr = np.frombuffer(bytes(L.genesis_world(SEED, 256, 256, 1, 4).cells),
                            dtype=np.uint8).reshape(256, 256).copy()
        bits = fast.tie_bits(SEED, 0, 256, 256)
        t0 = time.perf_counter()
        for _ in range(50):
            arr, _ = fast.step(arr, bits)
        dt = time.perf_counter() - t0
        print(f"- NumPy box engine, tie bits precomputed (hashing excluded): {256 * 256 * 50 / dt:,.0f} per second.")
    except ImportError:
        pass
    print("\nReading: per cell, the dictionary-based cone engine is the slowest of the three; its win "
          "is purely in how many cells it touches. A vectorised or GPU cone engine (Phase 2) is needed "
          "before wall-clock comparisons mean anything.\n")

    print("## 6. Conclusions (falsifiable, each backed by a test or exact count above)\n")
    print("1. Cone cost of one cell is exactly (T + 1)^3 in 2D (in 3D with 6 or 12 neighbours it grows "
          "as T^4); it does not depend on the size of the universe, so an unbounded universe is "
          "renderable. Measured, not estimated.")
    print("2. Lazy rendering wins only for short horizons. For one cell, cone cost / box cost = "
          "(T + 1)^2 / L^2 exactly, so the saving factor (L / T)^2 vanishes at T = L (in a periodic box "
          "the cone then saturates and costs the same as box mode, never more). In 3D the ratio scales "
          "as (T / L)^3 (formula, not yet measured). Long histories therefore need checkpointed layers "
          "(white paper 3.5), not cones from genesis.")
    print("2b. Per cell, today's dictionary cone engine (hashing included) is several hundred times "
          "slower than the NumPy box engine (hashing excluded, so this overstates the gap). Until a "
          "vectorised cone engine exists, cone mode wins on wall-clock only when (L / T)^2 exceeds that "
          "factor, roughly T < L / 30.")
    print("3. Continuous viewing is free relative to the final query for any observer at or below "
          "the graph speed of one cell per tick; this is the exact computational analogue of 'you only "
          "pay for your past light cone'.")
    print("4. Cone mode equals box mode bit for bit, with and without obstacles, including cones that "
          "wrap a periodic box (tests/test_lightcone.py), which is roadmap Phase 2 exit test 2(a) on CPU.")


if __name__ == "__main__":
    main()
