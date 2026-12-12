"""Rollback cost after a late-detected cheat (simtheory.rollback).

Box 128x128 FHP-I (d = 1/4). A cheat corrupts the state at one tick; the chain builds K more ticks on
it before the cheat is caught; the repair recomputes only cells whose inputs changed. Reports the
changed-cell count at detection, the repair's cell updates, and the ratio to a whole-box replay.
Delays K = 1, 4, 16, 44 (44 = ticks within which k = 64, d = 10% audits catch a persistent single-cell
cheater with ~99.9% probability, runs/2026-12-12_pos_audit.md). Writes runs/2026-12-12_rollback_cost.md.
"""

from __future__ import annotations

import time

from simtheory import ledger as L
from simtheory import rollback as RB

SEED = bytes(range(32))
W = H = 128
DELAYS = (1, 4, 16, 44)
CASES = {
    "1 cell": [(64, 64)],
    "16x16 region, 5% of cells": [(56 + (i * 7) % 16, 56 + (i * 11) % 16) for i in range(13)],
}


def main() -> None:
    t0 = time.time()
    chain = L.Chain.start(SEED, W, H, 1, 4)
    first = 1
    chain.advance()
    honest = [chain.world]
    for i in range(max(DELAYS)):
        honest.append(L.step(honest[-1], SEED, first + i)[1])
    rows = []
    for name, cells in CASES.items():
        bad = honest[0].copy()
        for q, r in cells:
            bad.cells[bad.idx(q, r)] ^= 1
        accepted = [bad]
        for i in range(max(DELAYS)):
            accepted.append(L.step(accepted[-1], SEED, first + i)[1])
        for K in DELAYS:
            _, rep = RB.repair(accepted[:K + 1], first, SEED, 0, honest[0])
            cone = sum(min(W * H, 3 * t * t + 3 * t + 1) for t in range(1, K + 1)) * len(cells)
            rows.append(f"| {name} | {K} | {rep.changed_per_tick[-1]} | {rep.cells_recomputed} | "
                        f"{rep.box_replay_cells} | {100 * rep.cells_recomputed / rep.box_replay_cells:.2f}% | "
                        f"{min(cone, rep.box_replay_cells)} |")
            print(rows[-1], flush=True)
    lines = ["# Rollback cost after a late-detected cheat", "",
             f"Date 2026-12-12. Code: `src/simtheory/rollback.py`, `experiments/rollback_cost.py`. Box {W}x{H} "
             "FHP-I, d = 1/4. The repair re-evaluates a cell only if it or one of its six sources changed in the "
             "previous tick; `tests/test_rollback.py` checks the repaired history equals a full honest replay.", "",
             "| corruption | ticks until caught K | cells still wrong at detection | repair cell updates | "
             "whole-box replay | ratio | light-cone bound (sum of hex balls) |",
             "|---|---|---|---|---|---|---|", *rows, "", f"Runtime {time.time() - t0:.0f} s."]
    open("runs/2026-12-12_rollback_cost.md", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
