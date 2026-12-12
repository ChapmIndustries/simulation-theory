"""When is rendering a light cone cheaper, in wall-clock time, than running the whole universe?

Roadmap Phase 2 / scientific question Q2 (cost of local light-cone rendering versus whole-universe
simulation). Both engines are vectorised NumPy, hash tie bits lazily, and give bit-identical
answers (tests/test_fastcone.py), so this compares like with like on one CPU core.

Sections:
 1. Per-cell costs: genesis, box step, fast cone step, reference (dictionary) cone.
 2. Crossover: smallest tick T at which one cone query (P x P patch) takes longer than running an
    L x L periodic box from genesis to T. Measured directly, not modelled.
 3. Checkpoints: latency of a random query against an L x L history of H ticks when the box layer
    is stored every C ticks, and the storage that costs.

Usage: python experiments/cone_crossover.py [--quick]
"""

from __future__ import annotations

import random
import statistics
import sys
import time

import numpy as np

from simtheory import fast
from simtheory import fastcone as FC
from simtheory import ledger as L
from simtheory import lightcone as C

SEED = L.H(b"cone-xover-seed", b"v1")
A, D = 1, 4


def clock(fn, reps=1):
    out = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t0)
    return statistics.median(out)


def box_times(n: int, ticks: int) -> list[float]:
    """Cumulative wall-clock of box mode: index T = genesis plus T ticks."""
    t0 = time.perf_counter()
    arr = np.frombuffer(bytes(L.genesis_world(SEED, n, n, A, D).cells), dtype=np.uint8).reshape(n, n).copy()
    out = [time.perf_counter() - t0]
    for t in range(ticks):
        arr, _ = fast.step(arr, fast.tie_bits_lazy(SEED, t, arr)[0])
        out.append(time.perf_counter() - t0)
    return out


def cone_time(n: int, p: int, tick: int) -> tuple[float, int]:
    eng = FC.FastCone(SEED, A, D, width=n, height=n, box_switch=False)
    region = [(n // 2 + x, n // 2 + y) for x in range(p) for y in range(p)]
    dt = clock(lambda: eng.render(region, tick))
    return dt, eng.stats.genesis_cells + eng.stats.cells_computed


def section1() -> None:
    print("## 1. Per-cell costs (this machine, one core)\n")
    n = 256
    g = clock(lambda: L.genesis_world(SEED, n, n, A, D)) / (n * n)
    arr = np.frombuffer(bytes(L.genesis_world(SEED, n, n, A, D).cells), dtype=np.uint8).reshape(n, n).copy()

    def steps():
        a = arr
        for t in range(10):
            a, _ = fast.step(a, fast.tie_bits_lazy(SEED, t, a)[0])
    s = clock(steps, 3) / (10 * n * n)
    eng = FC.FastCone(SEED, A, D)
    fc = clock(lambda: eng.render([(0, 0)], 96), 3)
    fc_cells = eng.stats.cells_computed
    fc_gen = eng.stats.genesis_cells
    fc_step = (fc - fc_gen * g) / fc_cells
    ref = C.LazyUniverse(SEED, A, D)
    rt = clock(lambda: ref.render([(0, 0)], 32))
    print("| operation | ns per cell |")
    print("|---|---|")
    print(f"| genesis (6 BLAKE2b hashes per cell) | {g * 1e9:,.0f} |")
    print(f"| box step, NumPy, lazy tie bits | {s * 1e9:,.0f} |")
    print(f"| fast cone step (genesis subtracted), T = 96 | {fc_step * 1e9:,.0f} |")
    print(f"| reference dictionary cone, T = 32 (genesis included) | {rt / ref.updates * 1e9:,.0f} |")
    print(f"\nGenesis costs as much as about {g / s:.0f} box ticks per cell.\n")


def section2(sizes, patches) -> None:
    print("## 2. Crossover: one cone query versus running the whole box\n")
    print("| box L | patch P | T_crit (cone slower from here) | T_crit / L | cone width at T_crit "
          "| cone/box time at T = L/8 | at T = L/4 |")
    print("|---|---|---|---|---|---|---|")
    for n in sizes:
        tmax = n
        box = box_times(n, tmax)
        for p in patches:
            ratios = {}
            lo, hi = 1, tmax
            # cone time is increasing in T; bisect on the measured comparison
            while lo < hi:
                mid = (lo + hi) // 2
                ct, _ = cone_time(n, p, mid)
                ratios[mid] = ct / box[mid]
                if ct > box[mid]:
                    hi = mid
                else:
                    lo = mid + 1
            tc = lo
            r8 = cone_time(n, p, n // 8)[0] / box[n // 8]
            r4 = cone_time(n, p, n // 4)[0] / box[n // 4]
            width = p + 2 * tc
            label = f"{tc}" if tc < tmax else f">= {tmax}"
            print(f"| {n} | {p} | {label} | {tc / n:.2f} | {width} ({width / n:.2f} L) | {r8:.3f} | {r4:.3f} |")
    print()


def section3(n: int, history: int, intervals, queries: int) -> None:
    print(f"## 3. Checkpoints: random queries into a {n} x {n} history of {history} ticks\n")
    print("| checkpoint every C ticks | storage (MB) | mean latency 1 cell (ms) | mean latency 16 x 16 (ms) "
          "| box re-run from genesis, mean (ms) |")
    print("|---|---|---|---|---|")
    box = box_times(n, history)
    rng = random.Random(3)
    ticks = [rng.randrange(history) for _ in range(queries)]
    rerun = statistics.mean(box[t] for t in ticks) * 1e3
    for c in intervals:
        cps = FC.box_checkpoint(SEED, n, n, A, D, range(0, history, c))
        lat = {}
        for p in (1, 16):
            eng = FC.FastCone(SEED, A, D, width=n, height=n)
            for cp in cps:
                eng.add_checkpoint(cp)
            times = []
            for t in ticks:
                q, r = rng.randrange(n), rng.randrange(n)
                region = [(q + x, r + y) for x in range(p) for y in range(p)]
                times.append(clock(lambda region=region, t=t, eng=eng: eng.render(region, t)))
            lat[p] = statistics.mean(times) * 1e3
        mb = len(cps) * n * n / 1e6
        print(f"| {c} | {mb:.1f} | {lat[1]:.2f} | {lat[16]:.2f} | {rerun:.0f} |")
    print()


def main() -> None:
    quick = "--quick" in sys.argv
    print("# Run: light-cone rendering versus whole-universe simulation, wall-clock (FHP-I)\n")
    print("Script: `experiments/cone_crossover.py`. Engines: `simtheory.fastcone` and `simtheory.fast`, "
          "bit-identical answers (tests/test_fastcone.py).\n")
    section1()
    if quick:
        section2([64], [1])
        section3(64, 64, [16], 5)
    else:
        section2([128, 256, 512], [1, 32])
        section3(512, 512, [4, 16, 64, 256], 40)


if __name__ == "__main__":
    main()
