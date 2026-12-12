"""Observer flight: what does it cost to watch a moving camera's view of the universe, tick by tick?

A camera shows a P x P patch at every tick t = 0..T while it moves. Three ways to answer:
  memo        simtheory.spacetime.Spacetime: one shared space-time, each frame adds only new cells
  per-frame   every frame rendered from scratch (exact hexagonal cone, no sharing)
  box         the smallest whole-universe box that gives the same answers (bounding rectangle of the
              genesis cells the memo engine generated) run for T ticks

Prediction (the observer theorem in simtheory/spacetime.py, stated before this run): for every camera
that moves at most one hex step per tick, memo total == the exact cone of the last frame; for faster
cameras memo total > that cone.

Usage: python experiments/observer_flight.py [--quick]
"""

from __future__ import annotations

import argparse
import json
import random
import time

import numpy as np

from simtheory import fastcone as FC
from simtheory import spacetime as S

SEED = bytes.fromhex("5e" * 32)
A, D = 1, 4


def patch(q, r, p):
    return [(q + x, r + y) for x in range(p) for y in range(p)]


def path(kind: str, T: int) -> list[tuple[int, int]]:
    rng = random.Random(2026)
    hexsteps = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
    pos, out = (0, 0), []
    for t in range(T + 1):
        out.append(pos)
        if kind == "stationary":
            step = (0, 0)
        elif kind == "half light speed":
            step = (1, 0) if t % 2 else (0, 0)
        elif kind == "light speed":
            step = (1, 0)
        elif kind == "random hex walk":
            step = rng.choice(hexsteps + [(0, 0)])
        elif kind == "2x light speed":
            step = (1, 1)  # hex distance 2
        elif kind == "jumping camera (8/tick)":
            step = (8, 0)
        else:
            raise ValueError(kind)
        pos = (pos[0] + step[0], pos[1] + step[1])
    return out


def flight(kind: str, T: int, P: int) -> dict:
    pts = path(kind, T)
    st = S.Spacetime(SEED, A, D)
    t0 = time.perf_counter()
    per_frame_new = []
    for t, (q, r) in enumerate(pts):
        st.render(patch(q, r, P), t)
        per_frame_new.append(st.stats.genesis_cells + st.stats.cells_computed)
    wall = time.perf_counter() - t0
    memo = st.total.genesis_cells + st.total.cells_computed
    last_cone = S.hex_cone_cells(patch(*pts[-1], P), T)
    indep = sum(S.hex_cone_cells(patch(q, r, P), t) for t, (q, r) in enumerate(pts))
    g = st.layers[0].seen
    ys, xs = np.nonzero(g.mask)
    box_w, box_h = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
    box = box_w * box_h * (T + 1)
    return {
        "camera": kind, "T": T, "P": P, "memo_cells": memo, "last_frame_cone": last_cone,
        "theorem_holds": memo == last_cone, "per_frame_cells": indep, "box_w": box_w, "box_h": box_h,
        "box_cells": box, "memo_wall_s": round(wall, 2),
        "new_cells_at": {str(k): per_frame_new[k] for k in (T // 4, T // 2, T) if k < len(per_frame_new)},
    }


def fastcone_per_frame_wall(T: int, P: int) -> float:
    """Wall-clock of rendering every frame of the stationary camera from scratch with FastCone."""
    t0 = time.perf_counter()
    for t in range(T + 1):
        FC.FastCone(SEED, A, D).render(patch(0, 0, P), t)
    return time.perf_counter() - t0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    T, P = (24, 8) if args.quick else (128, 16)
    kinds = ["stationary", "half light speed", "light speed", "random hex walk",
             "2x light speed", "jumping camera (8/tick)"]
    rows = []
    for k in kinds:
        row = flight(k, T, P)
        rows.append(row)
        print(json.dumps(row))
    fc = fastcone_per_frame_wall(T, P)
    print(json.dumps({"fastcone_per_frame_wall_s_stationary": round(fc, 2)}))
    for row in rows:
        sub = row["camera"] in kinds[:4]
        assert row["theorem_holds"] == sub, row  # preregistered prediction
    print("PREDICTION CONFIRMED")


if __name__ == "__main__":
    main()
