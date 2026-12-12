"""Forced channel flow as a replayable chain (ruleset 3): Poiseuille flow that a stranger can re-check block by block.

The preregistered Poiseuille runs (runs/2026-12-12_fhp_poiseuille.md) pushed the gas with a NumPy generator in the
experiment harness, so their flow could not be replayed from blocks. Here the same physics runs as a ledger chain:
  - genesis = the ledger's seeded airdrop (d = 1/4) in a W x (H + 2) box whose first and last rows are walls;
  - every tick = collide (ruleset 1 tie bits), stream, then the FORCING v0.1 contract (direction 0, threshold from
    the same target drive as the preregistered runs), all bound into ruleset 3 headers (src/simtheory/forced_ledger.py);
  - the chain is built with the NumPy engines, then re-checked from genesis by the pure-Python reference validator,
    which recomputes every cell of every block (box-mode replay);
  - forged copies of one mid-chain block (each force field, the momentum book, the state) are rejected;
  - the viscosity is fitted from the steady-state profile with the preregistered fit (fit_nu) and compared with the
    preregistered harness value at the same width.

Not a new preregistration: the viscosity comparison is a consistency check (fewer, shorter, narrower runs than the
preregistered ones), stated with its interval, not a test.

Usage: PYTHONPATH=src python experiments/forced_channel_chain.py [--quick] [--workers N]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
from fhp_poiseuille import CX, DY, NU0, RHO, fit_nu, tcrit  # noqa: E402

from simtheory import forced_ledger as F  # noqa: E402
from simtheory import ledger as L  # noqa: E402
from simtheory.contracts import forcing  # noqa: E402

A, D = 1, 4
K = 0
UMAX = 0.05
HARNESS_H32 = (0.6801, 0.0053)  # preregistered harness value, H = 32, W = 512, T = 30000 (12 runs; corrected half-width)


def threshold(H: int) -> int:
    Hy = H * DY
    F_target = 8 * NU0 * RHO * UMAX / Hy**2
    return forcing.threshold_for(F_target / (2 * (A / D) * (1 - A / D)))


def run(seed_byte: int, W: int, H: int, ticks: int, burn: int) -> dict:
    seed = bytes([seed_byte]) * 32
    walls = frozenset((q, r) for q in range(W) for r in (0, H + 1))
    thr = threshold(H)
    t0 = time.time()
    c = F.ForcedChain.start(seed, W, H + 2, A, D, K, thr, walls)
    jsum = np.zeros(H + 2)
    fsum = np.zeros(H + 2)
    n = 0
    mid = (burn + ticks) // 2
    mid_parent_world = None
    for t in range(burn + ticks):
        if t + 1 == mid:
            mid_parent_world = c.world.copy()
        c.advance_fast()
        if t >= burn:
            arr = np.frombuffer(bytes(c.world.cells), dtype=np.uint8).reshape(H + 2, W)
            jsum += sum(CX[i] * ((arr >> i) & 1).sum(axis=1) for i in range(6))
            fsum += 2 * np.asarray(c.last_fired_rows)
            n += 1
    build_s = time.time() - t0
    j = (jsum / n / W)[1:H + 1]
    Fp = (fsum / n / W)[1:H + 1]
    nu, lo, hi = fit_nu(j, Fp)

    t0 = time.time()
    ok = F.replay(c, W, H + 2, A, D, K, thr, walls)
    replay_s = time.time() - t0

    # Forge copies of block `mid`; the validator starts from its parent's state (a checkpoint).
    assert mid_parent_world is not None
    blk = c.blocks[mid]
    hist = c.blocks[:mid]
    anchor = hist[-1].hash()  # in practice: the verifier's own replay or a published checkpoint hash
    # External checkpoint: the parent state is authenticated against the header history and genesis commitment.
    F.validate_checkpoint(mid_parent_world, hist, blk, seed, W, H + 2, A, D, walls, trusted_parent_hash=anchor)  # honest block accepted
    forgeries = {
        "direction": replace(blk, force_dir=1),
        "threshold": replace(blk, force_threshold=blk.force_threshold * 2),
        "firings +1": replace(blk, force_firings=blk.force_firings + 1),
        "hide the force (firings and impulse 0)": replace(blk, force_firings=0, force_impulse=(0, 0)),
        "firings +1 with impulse and momentum adjusted to balance": replace(
            blk, force_firings=blk.force_firings + 1, force_impulse=(blk.force_impulse[0] + 2, blk.force_impulse[1]),
            momentum=(blk.momentum[0] + 2, blk.momentum[1])),
        "state root": replace(blk, state_root=bytes(32)),
        "height as a float (equal value)": replace(blk, height=float(blk.height)),
        "producer as a 32-character string": replace(blk, producer="x" * 32),
    }
    caught = {}
    # A different parent state with the same totals (two particles swapped between cells) must be refused.
    swapped = mid_parent_world.copy()
    cells = swapped.cells
    i = next(i for i in range(len(cells) - 1) if cells[i] != cells[i + 1] and not (cells[i] | cells[i + 1]) & 64)
    cells[i], cells[i + 1] = cells[i + 1], cells[i]
    try:
        F.validate_checkpoint(swapped, hist, blk, seed, W, H + 2, A, D, walls, trusted_parent_hash=anchor)
        caught["substituted parent state, same totals"] = "ACCEPTED"
    except L.InvalidBlock as e:
        caught["substituted parent state, same totals"] = f"rejected: {e}"
    for name, f in forgeries.items():
        try:
            F.validate_checkpoint(mid_parent_world, hist, f, seed, W, H + 2, A, D, walls, trusted_parent_hash=anchor)
            caught[name] = "ACCEPTED"
        except L.InvalidBlock as e:
            caught[name] = f"rejected: {e}"
    last = c.blocks[-1]
    b0 = c.blocks[0]
    return {
        "seed": seed.hex()[:8], "seed_hex": seed.hex(), "a": A, "d": D, "k": K,
        "walls": "rows 0 and H+1 of the W x (H+2) box", "W": W, "H": H, "ticks": burn + ticks, "threshold": thr,
        "blocks": len(c.blocks), "replay_ok": ok, "build_s": round(build_s, 1), "replay_s": round(replay_s, 1),
        "firings": last.force_firings, "force_impulse": last.force_impulse, "obstacle_impulse": last.obstacle_impulse,
        "momentum_book": [last.momentum[i] + last.obstacle_impulse[i] - last.force_impulse[i] - b0.momentum[i]
                          for i in (0, 1)],
        "nu": nu, "u_centre": float(j.max() / RHO), "terminal_height": last.height, "tip_hash": last.hash().hex(),
        "genesis_params": b0.parent_hash.hex(), "forgeries": caught,
    }


def _job(a: tuple[int, int, int, int, int]) -> dict:
    return run(*a)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()
    if args.quick:
        jobs = [(0x61, 16, 8, 60, 20)]
    else:
        H = 32
        tau = (H * DY) ** 2 / (math.pi**2 * NU0)
        jobs = [(0x61 + s, 128, H, 4000, int(8 * tau) + 200) for s in range(4)]
    with Pool(args.workers) as p:
        res = p.map(_job, jobs) if args.workers > 1 else [_job(j) for j in jobs]
    for r in res:
        print(json.dumps({k: v for k, v in r.items() if k != "forgeries"}))
        for name, v in r["forgeries"].items():
            print(f"   forged {name}: {v}")
        assert r["replay_ok"] and r["momentum_book"] == [0, 0]
        assert all(v.startswith("rejected") for v in r["forgeries"].values()), r["forgeries"]
    if not args.quick:
        nus = [r["nu"] for r in res]
        m = float(np.mean(nus))
        hw = tcrit(len(nus)) * float(np.std(nus, ddof=1)) / math.sqrt(len(nus))
        print(f"nu (chain, H = 32, W = 128, {len(nus)} seeds) = {m:.4f} ± {hw:.4f}; "
              f"harness (preregistered) {HARNESS_H32[0]} ± {HARNESS_H32[1]}; Boltzmann {NU0:.4f}")
        with open("runs/2026-12-12_forced_channel_chain.json", "w") as f:
            json.dump({"runs": res, "nu_mean": m, "nu_hw95": hw}, f, indent=1)


if __name__ == "__main__":
    main()
