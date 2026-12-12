"""Independent-worker Proof of Simulation pilot (simtheory.pos_net).

Box 32x32 FHP-I, 4 regions of 16x16 = 256 cells, k = 16 spot audits, duplicate rate d = 25%.
Region 0 is a cheater; region 0's duplicate is in its cartel with probability h (drawn per beacon).
Prediction: catch rate = 1 - (1 - P_spot)(1 - d (1 - h)).
Prints the tables; with --write it regenerates the data sections of runs/2026-12-12_pos_net.md
(the hand-written "Reading it" sections are then re-added from git).
"""

from __future__ import annotations

import math
import sys
import time

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_net as N

SEED = bytes(range(32))
W = H = 32
TILE = 16
K = 16
D_PPM = 250_000
BEACONS = 400


def wilson(x: int, n: int) -> tuple[float, float]:
    z = 1.96
    p = x / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return mid - half, mid + half


def main() -> None:
    t0 = time.time()
    chain = L.Chain.start(SEED, W, H, 1, 4)
    chain.advance()
    parent, ph, tick = chain.world, chain.blocks[-1].hash(), chain.blocks[-1].height
    honest_next = L.step(parent, SEED, tick)[1]
    store = N.Store(parent)
    root = store.root  # stands in for the parent block's committed layer root
    regs = P.regions(W, H, TILE)
    honest0 = {c: honest_next.get(*c) for c in regs[0]}
    n = len(regs[0])

    def new_tick():
        return N.Tick(ph, root, W, H, store, SEED, tick, TILE, beacon_round=10,
                      commit_deadline=9, open_deadline=12, k=K, d_ppm=D_PPM)

    # Honest workers once, in separate processes, to record costs and check agreement.
    t = new_tick()
    done = N.run_workers([(N.Worker(f"w{i}"), t.job(i)) for i in range(4)], store, processes=4)
    agree = all(w.tree.root == P.Tree({c: honest_next.get(*c) for c in regs[i]}).root
                for i, (w, _) in enumerate(done))
    wc = done[0][1].cost
    halo_cells = len(N.halo(regs[0], W, H))
    lines = ["# Proof of Simulation with independent workers: pilot", "",
             f"Date 2026-12-12. Code: `src/simtheory/pos_net.py`, `experiments/pos_net_pilot.py`. "
             f"Box {W}x{H} FHP-I, 4 regions of {n} cells, k = {K}, d = {D_PPM / 1e4:.0f}%, "
             f"{BEACONS} beacons per row.", "",
             "## 1. Independent workers", "",
             f"- Four workers ran in separate OS processes, each given only its region, the parent root "
             f"and an untrusted store. Roots equal the reference ledger step: **{agree}**.",
             f"- Per worker: {halo_cells} halo openings verified ({wc.hashes} hashes incl. its own tree), "
             f"{wc.tie_hashes} tie hashes, {wc.cell_updates} cell updates.", ""]

    rows = []
    for label, make, h in [
        ("honest", lambda: N.Worker("w0"), 0.0),
        ("single cell, honest duplicates", lambda: N.FlipCheater("c", 1), 0.0),
        ("single cell, cartel h = 50%", lambda: N.FlipCheater("c", 1), 0.5),
        ("single cell, cartel h = 100%", lambda: N.FlipCheater("c", 1), 1.0),
        ("8 cells, cartel h = 100%", lambda: N.FlipCheater("c", 8), 1.0),
        ("8 cells, forged openings", lambda: N.ForgedOpening("f", 8, honest0), 0.0),
        ("8 cells, selective abort", lambda: N.Withholder("a", 8, honest0), 0.0),
    ]:
        caught = 0
        how = {"spot": 0, "dup": 0, "withheld": 0, "bad opening": 0}
        bad = 0
        for b in range(BEACONS):
            beacon = L.H(b"pilot-beacon", L.u64(b))
            t = new_tick()
            w0 = make()
            for i, w in enumerate([w0] + [N.Worker(f"w{i}") for i in range(1, 4)]):
                t.commit(5, w, w.compute(t.job(i), store))
            bad = sum(w0.tree.values[i] != honest0[c] for i, c in enumerate(w0.tree.keys))
            t.reveal_beacon(10, 10, beacon)
            u = int.from_bytes(L.H(b"pilot-cartel", beacon)[:8], "little") / 2 ** 64
            dup = N.ColludingDuplicate("cartel", w0) if u < h else N.Worker("dup")
            v = t.audit(11, duplicates={0: dup})[0]
            caught += v.caught
            how["spot"] += v.caught_by_spot
            how["dup"] += v.caught_by_duplicate
            how["withheld"] += v.withheld
            how["bad opening"] += v.bad_opening
        lo, hi = wilson(caught, BEACONS)
        if label == "honest":
            pred = 0.0
        elif "forged" in label or "abort" in label:
            pred = 1 - (1 - P.p_spot(n, bad, K)) * (1 - D_PPM / 1e6)
        else:
            pred = 1 - (1 - P.p_spot(n, bad, K)) * (1 - D_PPM / 1e6 * (1 - h))
        rows.append(f"| {label} | {bad} | {caught}/{BEACONS} = {caught / BEACONS:.3f} "
                    f"[{lo:.3f}, {hi:.3f}] | {pred:.4f} | "
                    + ", ".join(f"{k} {v}" for k, v in how.items() if v) + " |")
    lines += ["## 2. Catch rates per tick (cheater in region 0)", "",
              "| worker in region 0 | wrong cells | caught [Wilson 95%] | predicted | caught by |",
              "|---|---|---|---|---|", *rows, "",
              f"Runtime {time.time() - t0:.0f} s."]
    if "--write" in sys.argv:
        open("runs/2026-12-12_pos_net.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
