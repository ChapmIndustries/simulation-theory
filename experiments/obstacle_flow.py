"""Obstacle flow demo: FHP-I gas streaming past a disc, with an exact momentum ledger.

A periodic W x H box (axial coordinates) starts with a uniform flow along +q (lattice x) and a
solid disc of obstacle cells. Obstacles bounce particles back, so the fluid loses momentum to the
disc: the drag. Every tick the script checks, in integers, that
    fluid momentum(t) + total impulse given to the disc up to t == fluid momentum(0)
and that the particle count never changes. It writes coarse-grained velocity snapshots as a PNG.

Initial state: each fluid channel i is occupied with probability d0 * (1 + 4 * u0 * c_i.x), giving a
mean particle velocity of 2 * u0 along x, drawn from a seeded NumPy generator. This is a demo initial
condition, NOT the ledger's seeded-airdrop genesis (which has no flow); collisions use the
ledger's tie bits, and every tick uses the bit-exact engine simtheory.fast.

Honest scope: at this size the Reynolds number is about 5 (g U D / nu with the contract's Galilean factor
g = 0.375 at d = 0.2; laminar wake, no vortex street; shedding needs Re of about 47, i.e. a disc about 9x
wider, a GPU job). The flow is
impulsively started and slowly decays because the periodic box has no inflow.

Usage: python experiments/obstacle_flow.py [--quick] [--out runs/2026-12-12_obstacle_flow.png]
Needs numpy and matplotlib.
"""

from __future__ import annotations

import argparse
import json
import math

import numpy as np

from simtheory import fast
from simtheory.contracts import lattice_gas as lg

SEED = bytes.fromhex("0b" * 32)
# Cartesian unit vectors of the six channels (axial (q, r) -> x = q + r/2, y = r * sqrt(3)/2).
CX = np.array([a + b / 2 for a, b in lg.OFFSETS])
CY = np.array([b * math.sqrt(3) / 2 for a, b in lg.OFFSETS])


def initial_state(W: int, H: int, d0: float, u0: float, disc: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    arr = np.zeros((H, W), dtype=np.uint8)
    for i in range(6):
        p = d0 * (1 + 4 * u0 * CX[i])
        arr |= (rng.random((H, W)) < p).astype(np.uint8) << i
    arr[disc] = lg.OBSTACLE
    return arr


def disc_mask(W: int, H: int, qc: float, rc: float, R: float) -> np.ndarray:
    r, q = np.mgrid[0:H, 0:W]
    x, y = q + r / 2, r * math.sqrt(3) / 2
    xc, yc = qc + rc / 2, rc * math.sqrt(3) / 2
    return (x - xc) ** 2 + (y - yc) ** 2 <= R * R


def totals(arr: np.ndarray) -> tuple[int, int, int]:
    m = p1 = p2 = 0
    for i, (a, b) in enumerate(lg.OFFSETS):
        n = int(((arr >> i) & 1).sum(dtype=np.int64))
        m += n
        p1 += a * n
        p2 += b * n
    return m, p1, p2


def unshear(a: np.ndarray) -> np.ndarray:
    """Shift row r left by r // 2 so the periodic axial box becomes a Cartesian rectangle
    (x = q + r/2 mod W); odd rows sit half a cell off, which coarse-graining ignores."""
    out = np.empty_like(a)
    for r in range(a.shape[-2]):
        out[..., r, :] = np.roll(a[..., r, :], r // 2, axis=-1)
    return out


def coarse_velocity(occ: np.ndarray, B: int) -> tuple[np.ndarray, np.ndarray]:
    """occ: per-channel occupation sums, shape (6, H, W), already unsheared. Returns (ux, uy) per block."""
    _, H, W = occ.shape
    h, w = H // B, W // B
    occ = occ[:, :h * B, :w * B].reshape(6, h, B, w, B).sum(axis=(2, 4))
    mass = np.maximum(occ.sum(axis=0), 1)
    return np.tensordot(CX, occ, axes=1) / mass, np.tensordot(CY, occ, axes=1) / mass


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default="runs/2026-12-12_obstacle_flow.png")
    args = ap.parse_args()
    W, H, R, T, B, AVG = (96, 48, 4, 60, 8, 20) if args.quick else (768, 384, 24, 3000, 16, 400)
    d0, u0 = 0.2, 0.1  # mean particle velocity 2 * u0 = 0.2 cells/tick
    disc = disc_mask(W, H, W * 0.25 - H * 0.25, H / 2, R)
    rng = np.random.default_rng(20261212)
    arr = initial_state(W, H, d0, u0, disc, rng)
    m0, p10, p20 = totals(arr)
    imp1 = imp2 = 0
    drag, snaps = [], {}
    snap_at = {T // 3, 2 * T // 3, T}
    acc = np.zeros((6, H, W), dtype=np.int32)
    for t in range(T):
        bits, _ = fast.tie_bits_lazy(SEED, t, arr)
        arr, (i1, i2) = fast.step(arr, bits)
        imp1, imp2 = imp1 + i1, imp2 + i2
        m, p1, p2 = totals(arr)
        assert m == m0, "mass not conserved"
        assert (p1 + imp1, p2 + imp2) == (p10, p20), "momentum ledger does not balance"
        drag.append(i1 + i2 / 2)  # x component of the impulse (lattice basis -> Cartesian x)
        if any(0 <= s_ - (t + 1) < AVG for s_ in snap_at):  # time-average AVG ticks before each snapshot
            for i in range(6):
                acc[i] += (arr >> i) & 1
        if t + 1 in snap_at:
            snaps[t + 1] = coarse_velocity(unshear(acc), B)
            acc[:] = 0
    ux0 = p10 + p20 / 2
    ux_end = p1 + p2 / 2
    res = {
        "box": [W, H], "disc_radius": R, "ticks": T, "particles": m0,
        "mean_ux_start": round(ux0 / m0, 4), "mean_ux_end": round(ux_end / m0, 4),
        "impulse_to_disc_x": round(imp1 + imp2 / 2, 1),
        "mean_drag_per_tick_last_quarter": round(float(np.mean(drag[3 * T // 4:])), 2),
        "momentum_ledger_exact_every_tick": True,
    }
    print(json.dumps(res))
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed: no image")
        return
    dmask = unshear(disc[None].astype(np.uint8))[0]
    fig, axes = plt.subplots(len(snaps), 1, figsize=(10, 2.9 * len(snaps)), constrained_layout=True)
    ext = (0, W, 0, H * math.sqrt(3) / 2)
    for ax, (t, (ux, uy)) in zip(np.atleast_1d(axes), sorted(snaps.items())):
        h, w = ux.shape
        im = ax.imshow(ux, origin="lower", extent=ext, cmap="RdBu_r", vmin=-0.25, vmax=0.25,
                       interpolation="bilinear")
        xs = (np.arange(w) + 0.5) * B
        ys = (np.arange(h) + 0.5) * B * math.sqrt(3) / 2
        ax.streamplot(xs, ys, ux, uy, color="k", density=1.2, linewidth=0.6, arrowsize=0.7)
        ax.contourf(np.arange(W), np.arange(H) * math.sqrt(3) / 2, dmask, levels=[0.5, 1.5], colors=["#444"])
        ax.set_xlim(ext[0], ext[1])
        ax.set_ylim(ext[2], ext[3])
        ax.set_aspect("equal")
        ax.set_title(f"tick {t}: x-velocity (colour) and streamlines, {B}x{B} blocks averaged over {AVG} ticks")
        fig.colorbar(im, ax=ax, shrink=0.8, label="u_x (cells/tick)")
    fig.savefig(args.out, dpi=110)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
