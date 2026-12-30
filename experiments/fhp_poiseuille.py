"""Preregistered: FHP-I viscosity from steady Poiseuille flow, a second, independent method.

Every viscosity number so far came from one method: a decaying shear wave in a periodic box
(runs/2026-12-12_fhp_viscosity_*.md). Here the same quantity is measured a completely different way: a
channel between two solid walls (obstacle rows, bounce-back), driven by a steady body force, measured
in its steady state from the curvature of the velocity profile. Walls, forcing and steady state are all
absent from the shear-wave method, so agreement is real evidence that the measured viscosity is a
property of the gas, and disagreement is a finding.

Geometry: axial box W x (H + 2), periodic along q (the flow direction, lattice x); rows 0 and H + 1 are
obstacle cells (walls); rows 1..H are fluid. Row spacing is sqrt(3)/2, so the fluid layer is
H_y = H sqrt(3)/2 thick. The lowest channel mode has k = pi / H_y; for H = 64 and H = 128 this is exactly
the shear-wave k1 = 0.0567 and k2 = 0.0283 of runs/2026-12-12_fhp_viscosity_boxsize.md.

Forcing contract (local, mass-conserving, momentum NOT conserved by design and ledgered exactly): after
each tick, every fluid cell with channel 3 (-x) occupied and channel 0 (+x) empty is flipped (3 -> 0)
with probability p, adding exactly 2 units of x-momentum (lattice basis (+2, 0)). Draws come from a
seeded NumPy PCG64 generator per run (an experiment harness, not a ledger PRF; a ledger version would
use the tie-bit hash). p is set from the target centre speed u_max with the Boltzmann viscosity:
F = 8 nu0 rho u_max / H_y^2, p = F / (2 d (1 - d)).

Exact integer ledger, checked every CHECK ticks and at the end of every run: particles are unchanged,
and total lattice-particle momentum(t) == momentum(0) + 2 * (number of forcing flips, lattice e1) - (impulse
given to the walls, from simtheory.fast.step). "Total" includes particles momentarily inside wall cells
(they stream in, are reversed, and stream out); the walls exchange momentum but never absorb particles.
Any mismatch aborts the run. (Wording clarified after review, 2026-12-12; the check itself is unchanged.)

Measurement (fixed before any run): after a burn-in of 8 slowest-mode decay times
(tau = H_y^2 / (pi^2 nu0)) plus 200 ticks, average over T ticks the x-momentum per cell of every fluid
row, j(r), and the measured forcing per cell per tick of every row, F(r) (exact flip counts). Because
the forcing depends weakly on the local flow, F is not exactly uniform, so the fit solves
nu j'' = -F(y) with the measured F(y): G(y) = double trapezoid integral of -F, and least squares
j = G / nu + c1 y + c0 over fluid rows, skipping SKIP = 2 rows next to each wall (the kinetic boundary
layer). Also reported, not tested: the effective no-slip wall positions (roots of a quadratic fit) and
the forcing non-uniformity.

Hypotheses (each can fail):
  A (agreement with Boltzmann): pooled nu at every width is within 10% of nu0 = 0.665123.
  C (cross-method agreement): nu_Poiseuille(H = 64) - nu_shear(k1, L = 512) and
    nu_Poiseuille(H = 128) - nu_shear(k2, L = 512) both have 95% CIs that include 0 OR lie within
    +/- 3% of nu0 (shear values 0.6878 +/- 0.0068 and 0.6994 +/- 0.0068, their half-widths combined in
    quadrature with ours).
  R (long-wavelength rise seen by a second method): nu(H = 128) - nu(H = 32) > 0 with its 95% CI
    excluding 0. The shear-wave fit b = 0.0165 predicts about b ln 4 = +0.023 (stated for reference;
    the test is the sign).
  M (secondary, linear response): at H = 32, nu at u_max = 0.025, 0.05 and 0.1 agree (slope of nu
    against u_max^2 has a 95% CI including 0). If not, the main tests at u_max = 0.05 carry a Mach bias.

PREREGISTRATION: this file is committed before any run on the seeds below. Pilot runs before the
commit: four timing/shape runs (W = 512, H = 16, 32, 64, T = 20000, u_max 0.03 or 0.08, generator seeds 1-4)
used to choose T, the burn-in and the fit; those seeds are not reused. Unit of replication: the seed; Student t
with n - 1 dof.

Usage: python experiments/fhp_poiseuille.py [--workers N] [--quick]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from simtheory.fhp_poiseuille import (  # noqa: E402
    CHECK as CHECK,
    CONFIG,
    CX as CX,
    D as D,
    DY,
    NU0,
    RHO as RHO,
    SKIP as SKIP,
    T as T,
    TIE_SEED as TIE_SEED,
    UMAX,
    W as W,
    fit_nu as _fit_nu,
    run,
    tcrit,
    totals as totals,
)

WIDTHS = (16, 32, 64, 128)
MACH_UMAX = (0.025, 0.05, 0.1)
SEEDS = range(100, 108)       # main runs: 8 seeds per width
MACH_SEEDS = range(200, 204)  # secondary M: 4 seeds per speed at H = 32 (u_max 0.05 reuses nothing)
SHEAR = {64: (0.6878, 0.0068), 128: (0.6994, 0.0068)}  # runs/2026-12-12_fhp_viscosity_boxsize.md, 95% half-widths
OUT = "runs/2026-12-12_fhp_poiseuille.json"
PARTIAL = "runs/2026-12-12_fhp_poiseuille.partial.jsonl"


def fit_nu(j: np.ndarray, F: np.ndarray, skip: int = SKIP) -> tuple[float, float, float]:
    """Preserve the script's row-spacing override for mesh-refinement studies."""
    return _fit_nu(j, F, skip, spacing=DY)


def mean_ci(xs: list[float]) -> tuple[float, float]:
    a = np.array(xs)
    return float(a.mean()), float(tcrit(len(a)) * a.std(ddof=1) / math.sqrt(len(a)))


def _job(args: tuple[int, float, int]) -> dict:
    return run(*args)


def analyse(res: list[dict]) -> str:
    out = [f"Boltzmann nu0 = {NU0:.6f}", ""]
    by = {}
    for r in res:
        by.setdefault((r["H"], r["umax"]), []).append(r)
    nus = {}
    for H in WIDTHS:
        rs = sorted(by[(H, UMAX)], key=lambda r: r["seed"])
        m, h = mean_ci([r["nu"] for r in rs])
        nus[H] = (m, h, {r["seed"]: r["nu"] for r in rs})
        slip_lo = float(np.mean([-r["wall_lo"] for r in rs]))
        slip_hi = float(np.mean([r["wall_hi"] - r["wall_hi_nominal"] for r in rs]))
        out.append(f"H {H:3d} (k = {math.pi / (H * DY):.4f}): nu {m:.4f} ± {h:.4f} ({100 * (m / NU0 - 1):+.1f}%), "
                   f"u_centre {np.mean([r['u_centre'] for r in rs]):.4f}, forcing CV {np.mean([r['F_cv'] for r in rs]):.3f}, "
                   f"no-slip plane beyond wall rows {slip_lo:.2f} / {slip_hi:.2f}")
    out.append("")
    A = all(abs(nus[H][0] / NU0 - 1) <= 0.10 for H in WIDTHS)
    out.append(f"A (every width within 10% of nu0): {'PASS' if A else 'FAIL'}")
    C = True
    for H, (sv, sh) in SHEAR.items():
        diff = nus[H][0] - sv
        half = math.hypot(nus[H][1], sh)
        ok = abs(diff) <= half or (abs(diff) + half) <= 0.03 * NU0 or (diff - half >= -0.03 * NU0 and diff + half <= 0.03 * NU0)
        C &= ok
        out.append(f"- Poiseuille H {H} - shear wave same k: {diff:+.4f} ± {half:.4f} -> {'ok' if ok else 'disagree'}")
        # sensitivity (review P2-04, not the registered rule): Welch-Satterthwaite with standard errors
        n_p = len(nus[H][2])
        se_p, se_s = nus[H][1] / tcrit(n_p), sh / tcrit(12)
        se = math.hypot(se_p, se_s)
        dof = se**4 / (se_p**4 / (n_p - 1) + se_s**4 / 11)
        out.append(f"  (Welch sensitivity: ± {tcrit(min(31, int(dof) + 1)) * se:.4f}, {dof:.1f} dof)")
    out.append(f"C (cross-method agreement): {'PASS' if C else 'FAIL'}")
    common = sorted(set(nus[128][2]) & set(nus[32][2]))
    m, h = mean_ci([nus[128][2][s] - nus[32][2][s] for s in common])
    R = m - h > 0
    out.append(f"R: nu(128) - nu(32) = {m:+.4f} ± {h:.4f} (b ln 4 = +0.023 for reference) -> {'PASS (rise)' if R else 'FAIL (no significant rise)'}")
    xs, ys = [], []
    for u in MACH_UMAX:
        for r in by.get((32, u), []):
            if r["seed"] in MACH_SEEDS:
                xs.append(u * u)
                ys.append(r["nu"])
    if xs:
        X = np.vstack([xs, np.ones(len(xs))]).T
        co, res_, *_ = np.linalg.lstsq(X, ys, rcond=None)
        resid = np.array(ys) - X @ co
        s2 = float(resid @ resid) / (len(xs) - 2)
        se = math.sqrt(s2 * np.linalg.inv(X.T @ X)[0, 0])
        half = 2.228 * se  # 10 dof for 12 runs
        for u in MACH_UMAX:
            vals = [r["nu"] for r in by[(32, u)] if r["seed"] in MACH_SEEDS]
            out.append(f"- H 32, u_max {u}: nu {np.mean(vals):.4f} (n = {len(vals)})")
        Mok = abs(co[0]) <= half
        out.append(f"M: slope of nu vs u_max^2 = {co[0]:+.3f} ± {half:.3f} -> {'PASS (no drive dependence detected)' if Mok else 'FAIL (Mach bias)'}")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--quick", action="store_true", help="CI smoke test: tiny channel, ledger checks, fit runs")
    a = ap.parse_args()
    if a.quick:
        r = run(16, 0.1, 999, ticks=3000, width=256)
        assert r["ledger_checks"] == "exact" and 0.3 < r["nu"] < 1.5, r
        print(json.dumps(r))
        return
    jobs = [(H, UMAX, s) for H in sorted(WIDTHS, reverse=True) for s in SEEDS]
    jobs += [(32, u, s) for u in MACH_UMAX for s in MACH_SEEDS]
    done = {}
    if os.path.exists(PARTIAL):
        with open(PARTIAL) as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("config") != CONFIG:  # provenance: never mix records from another configuration
                    continue
                done[(r["H"], r["umax"], r["seed"])] = r
    todo = [j for j in jobs if j not in done]
    t0 = time.time()
    with Pool(a.workers) as pool, open(PARTIAL, "a") as fh:
        for r in pool.imap_unordered(_job, todo):
            done[(r["H"], r["umax"], r["seed"])] = r
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            print(f"done H={r['H']} u={r['umax']} seed={r['seed']} nu={r['nu']:.4f} ({time.time() - t0:.0f}s)", flush=True)
    res = [done[j] for j in jobs]
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=1)
    print(analyse(res))


if __name__ == "__main__":
    main()
