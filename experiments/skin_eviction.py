"""Skin eviction: how much of an observer's past light cone must the renderer keep in memory?

simtheory.spacetime.Spacetime keeps every cell it has computed. A camera that watches for T ticks
therefore holds its whole past light cone, about T^3 cells. Two eviction policies, run after every tick:
  skins     Spacetime.evict_to_skins: keep, per live observer, the outer `width` distance shells of its
            cone (needs each observer's current frame)
  interior  Spacetime.evict_interior: observer-blind; keep cells within `width` of the edge of everything
            computed (newest layer kept whole)

Predictions (skin theorem, stated in Spacetime.evict_to_skins before the full run):
  P1  skins, width 2, any frame shape, any number of observers: zero recomputation, so total compute
      equals the no-eviction run.
  P2  skins, width 1: recomputes (2 is the smallest width that works).
  P3  stored cells equal the closed forms (cone: sum_j B(r + j); skin: B(r + T) + B(r + T - 1), with
      B(R) = 3R^2 + 3R + 1, stationary or moving camera alike), and allocated storage bytes (audit off)
      grow like T^2 under skins, T^3 without; compute is identical.
  P4  a second observer that joins late, deep inside the first one's past cone, recomputes nothing.
Measured, not predicted (outside the theorem): the observer-blind policy on non-convex frames and
merging cones, cameras faster than light, and the cost of a query into the past (a rewind).

Answers are bit-exact whatever is evicted (tests/test_spacetime.py); eviction only trades memory for
recomputation.

Usage: python experiments/skin_eviction.py [--quick]
"""

from __future__ import annotations

import argparse
import json
import math
import random
import time
import tracemalloc

from simtheory import spacetime as S

SEED = bytes.fromhex("5a" * 32)
A, D = 1, 4
HEXSTEPS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def hexagon(q, r, rad):
    return [(q + x, r + y) for x in range(-rad, rad + 1) for y in range(-rad, rad + 1)
            if max(abs(x), abs(y), abs(x + y)) <= rad]


def parallelogram(q, r, p):
    return [(q + x, r + y) for x in range(p) for y in range(p)]


def lshape(q, r, p):
    return [(q + x, r + y) for x in range(p) for y in range(p) if x < 2 or y < 2]


SHAPES = {"hexagon r=3": (hexagon, 3), "parallelogram 6x6": (parallelogram, 6), "L shape 6x6": (lshape, 6)}


def walk(kind: str, T: int, seed: int) -> list[tuple[int, int]]:
    rng = random.Random(seed)
    pos, out = (0, 0), []
    for _ in range(T + 1):
        out.append(pos)
        if kind == "random sub-luminal walk":
            step = rng.choice(HEXSTEPS + [(0, 0)])
        elif kind == "light speed":
            step = (1, 0)
        elif kind == "2x light speed":
            step = (1, 1)
        elif kind == "2x light speed, random direction":
            step = rng.choice([(1, 1), (2, 0), (-2, 1), (-1, -1), (0, 2), (1, -2)])
        else:
            raise ValueError(kind)
        pos = (pos[0] + step[0], pos[1] + step[1])
    return out


def fly(observers, T: int, shape: str, width: int | None, policy: str = "skins", audit: bool = True,
        trace: bool = False) -> dict:
    """observers: list of (path kind, seed, start offset[, first tick]). Each renders every tick from
    its first tick on; the chosen policy evicts after each tick. audit=False drops the record of
    every computed cell, so bytes measure the renderer's real storage; trace=True also records the
    peak of all NumPy/Python allocations (tracemalloc) over the run."""
    fn, size = SHAPES[shape]
    paths = []
    for kind, seed, (dq, dr), *start in observers:
        path = [(q + dq, r + dr) for q, r in walk(kind, T, seed)]
        for t in range(1, len(path)):
            if kind == "random sub-luminal walk":  # the theorem's hypothesis, checked frame by frame
                assert S.causally_contained(fn(*path[t - 1], size), fn(*path[t], size))
        paths.append((path, start[0] if start else 0))
    if trace:
        tracemalloc.start()
    st = S.Spacetime(SEED, A, D, audit=audit)
    cells_before = cells_after = bytes_after = 0
    t0 = time.perf_counter()
    for t in range(T + 1):
        frames = [(fn(*p[t], size), t) for p, start in paths if t >= start]
        for reg, _ in frames:
            st.render(reg, t)
        cells_before = max(cells_before, st.cells_stored)
        if width is not None:
            if policy == "skins":
                st.evict_to_skins(frames, width)
            else:
                st.evict_interior(width)
        cells_after = max(cells_after, st.cells_stored)
        bytes_after = max(bytes_after, st.bytes_stored)
    wall = time.perf_counter() - t0
    peak_alloc = None
    if trace:
        peak_alloc = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    tot = st.total
    out = {"computed": tot.genesis_cells + tot.cells_computed,
           "peak_cells_before_eviction": cells_before, "peak_cells_after_eviction": cells_after,
           "peak_bytes_after_eviction": bytes_after, "wall_s": round(wall, 2)}
    if audit:
        out.update(recomputed=tot.recomputed, seen=st.cells_seen)
    if trace:
        out["peak_traced_bytes"] = peak_alloc
    return out


def rewind(T: int) -> dict:
    """After a skin-evicted flight to tick T, look back at the frame of tick T // 2."""
    path = walk("random sub-luminal walk", T, 0)
    st = S.Spacetime(SEED, A, D)
    for t in range(T + 1):
        frame = hexagon(*path[t], 3)
        st.render(frame, t)
        st.evict_to_skins([(frame, t)], 2)
    past = hexagon(*path[T // 2], 3)
    st.render(past, T // 2)
    return {"T": T, "rewind_to": T // 2, "recomputed": st.stats.recomputed,
            "own_cone": S.hex_cone_cells(past, T // 2),
            "computed": st.stats.genesis_cells + st.stats.cells_computed}


def bfun(R: int) -> int:
    """Cells in a hexagon of radius R."""
    return 3 * R * R + 3 * R + 1


def fit_exponent(xs, ys):
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    Ts = [8, 16, 24] if args.quick else [24, 48, 96, 128]
    seeds = range(2) if args.quick else range(4)
    sub = "random sub-luminal walk"
    T0 = Ts[1]
    res: dict = {"P1_P2": [], "P3": [], "P4": [], "other": []}
    for shape in SHAPES:
        for seed in seeds:
            base = fly([(sub, seed, (0, 0))], T0, shape, None)
            for w in (1, 2, 3):
                r = fly([(sub, seed, (0, 0))], T0, shape, w)
                res["P1_P2"].append({"shape": shape, "seed": seed, "T": T0, "width": w,
                                     "no_eviction_computed": base["computed"], **r})
    for seed in seeds:
        for sep in (6, 12, 24, 48):
            obs = [(sub, 2 * seed, (0, 0)), (sub, 2 * seed + 1, (sep, 0))]
            base = fly(obs, T0, "hexagon r=3", None)
            r = fly(obs, T0, "hexagon r=3", 2)
            res["P1_P2"].append({"shape": f"two hexagons {sep} apart", "seed": seed, "T": T0, "width": 2,
                                 "no_eviction_computed": base["computed"], **r})
    for T in Ts:
        hexr = 3
        base = fly([(sub, 0, (0, 0))], T, "hexagon r=3", None, audit=False)  # untraced: wall time
        r = fly([(sub, 0, (0, 0))], T, "hexagon r=3", 2, audit=False)
        base_tr = fly([(sub, 0, (0, 0))], T, "hexagon r=3", None, audit=False, trace=True)  # traced: peak
        r_tr = fly([(sub, 0, (0, 0))], T, "hexagon r=3", 2, audit=False, trace=True)
        res["P3"].append({
            "T": T, "cone_cells": base["peak_cells_after_eviction"], "skin_cells": r["peak_cells_after_eviction"],
            "cone_formula": sum(bfun(hexr + j) for j in range(T + 1)),
            "skin_formula": bfun(hexr + T) + bfun(hexr + T - 1),
            "bytes_full": base["peak_bytes_after_eviction"], "bytes_skin": r["peak_bytes_after_eviction"],
            "bytes_ratio": round(base["peak_bytes_after_eviction"] / r["peak_bytes_after_eviction"], 1),
            "traced_peak_full": base_tr["peak_traced_bytes"], "traced_peak_skin": r_tr["peak_traced_bytes"],
            "same_compute": base["computed"] == r["computed"],
            "wall_full_s": base["wall_s"], "wall_skin_s": r["wall_s"]})
    for seed in seeds:
        late = [(sub, 2 * seed, (0, 0)), (sub, 2 * seed + 1, (3, 2), T0 // 2)]
        r = fly(late, T0, "hexagon r=3", 2)
        alone = sum(fly([o], T0, "hexagon r=3", None)["computed"] for o in late)
        base = fly(late, T0, "hexagon r=3", None)
        res["P4"].append({"case": "second observer joins at T/2 inside the first one's cone", "seed": seed,
                          "no_eviction_computed": base["computed"], "separate_computed": alone, **r})
    for label, obs, shape in [
        ("L-shaped frame, sub-luminal", [(sub, 0, (0, 0))], "L shape 6x6"),
        ("two observers 12 apart", [(sub, 1, (0, 0)), (sub, 2, (12, 0))], "hexagon r=3"),
        ("light-speed camera", [("light speed", 0, (0, 0))], "hexagon r=3"),
        ("2x light-speed camera, straight line", [("2x light speed", 0, (0, 0))], "hexagon r=3"),
        ("2x light-speed camera, random direction", [("2x light speed, random direction", 0, (0, 0))],
         "hexagon r=3"),
    ]:
        base = fly(obs, T0, shape, None)
        for policy in ("skins", "interior"):
            r = fly(obs, T0, shape, 2, policy)
            res["other"].append({"case": label, "policy": policy, "T": T0,
                                 "no_eviction_computed": base["computed"], **r})
    p1 = all(x["recomputed"] == 0 and x["computed"] == x["no_eviction_computed"]
             for x in res["P1_P2"] if x["width"] >= 2)
    p2 = all(x["recomputed"] > 0 for x in res["P1_P2"] if x["width"] == 1)
    Tx = [x["T"] for x in res["P3"]]
    k_vol = fit_exponent(Tx, [x["bytes_full"] for x in res["P3"]])
    k_skin = fit_exponent(Tx, [x["bytes_skin"] for x in res["P3"]])
    exact = all(x["cone_cells"] == x["cone_formula"] and x["skin_cells"] == x["skin_formula"] for x in res["P3"])
    p3 = exact and all(x["same_compute"] for x in res["P3"]) and k_skin < 2.2 and k_vol > 2.5
    p4 = all(x["recomputed"] == 0 and x["computed"] == x["no_eviction_computed"] for x in res["P4"])
    res["rewind"] = rewind(T0)
    res["verdict"] = {"P1": p1, "P2": p2, "P3": p3, "P3_cell_counts_match_closed_form": exact,
                      "P3_bytes_exponent_full": round(k_vol, 2), "P3_bytes_exponent_skin": round(k_skin, 2),
                      "P4": p4}
    print(json.dumps(res["verdict"]))
    print("rewind", res["rewind"])
    for key in ("P3", "P4", "other"):
        for x in res[key]:
            print(key, x)
    if args.out:
        with open(args.out, "w") as f:
            json.dump(res, f, indent=1)
    if not (p1 and p2 and (p3 or args.quick) and p4):
        raise SystemExit("prediction failed")


if __name__ == "__main__":
    main()
