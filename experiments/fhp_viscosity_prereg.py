"""Preregistered FHP-I shear-viscosity test (CONTRACT_LatticeGas_v0.1 section 7).

PREREGISTRATION: estimator, windows, seeds 0..7 and tolerances are committed before any run on
the reported seeds. One pilot run (seed 100, L = 256, direction q) was used only to check signal
and timing.

Prediction (Henon 1987; contract): nu = 1/(12 d (1-d)^3) - 1/8 = 0.665123 at d = 1/4, lattice units.

Setup: d = 1/4, boxes 256 and 512, directions s = q, r, q+r (as in fhp_sound_prereg.py), seeds 0..7.
Initial state: f_i = d (1 + 2 c_i . u), u = U0 * sum_m sin(k_m s) * t_hat, U0 = 0.08, modes
m = 2, 3, 4 superposed, t_hat the unit vector perpendicular to the wave vector.
Estimator: A_m(t) = sum over cells of j_perp * exp(-i k_m s), j_perp = sum_i n_i (c_i . t_hat).
Signed amplitude a_m(t) = Re(A_m(t) conj(A_m(0))) / |A_m(0)| (a shear mode does not oscillate, so
this is unbiased by noise, unlike |A_m|). Fit ln a_m = a - lambda t by least squares from tick 20 to
the first tick where the 9-tick running mean of a_m falls below 20% of a_m(20) (capped at
1.5 ln 5 / (nu_th k^2) ticks).
nu(k) = lambda / k^2. Per seed and direction, regress nu(k) = nu_0 + beta k^2 over the six
(box, m) points; nu_0 is the estimate. Per-seed value = mean over directions; Student-t, 7 dof.

PASS (contract): pooled within 15% of 0.665123; each direction within 20%; direction spread <= 10%;
95% half-width <= 10%; decay slope lambda > 0 for every seed, direction, box and mode.

DEVIATIONS from the contract text (fixed before the run):
1. Initial occupations drawn with NumPy PCG64 seeded from BLAKE2b (as in the sound test), so mass
   and total momentum are not set exactly to the genesis value; neither affects modes with k != 0.
2. U0 = 0.08 per mode instead of 0.02: at 0.02 the pilot (seeds 100, 101, L = 256) gave nu from
   0.37 to 1.33 for one mode (noise-dominated); at 0.08 it gave 0.60 to 0.79. For a pure shear wave
   u . grad u = 0, so the larger amplitude adds no advective nonlinearity.
3. Signed projection instead of |A| (see estimator), chosen before the run for the same reason.

Pilot: seeds 100 and 101 only. Usage: python experiments/fhp_viscosity_prereg.py [--pilot]
"""

from __future__ import annotations

import json
import math
import sys
import time

import numpy as np

sys.path.insert(0, "experiments")
from simtheory.fhp_obs import CVEC, DIRS, KHAT, SQ3, D, rng_for, run, s_field, sample  # noqa: E402

NU_TH = 1 / (12 * D * (1 - D) ** 3) - 1 / 8
U0 = 0.08
MODES = (2, 3, 4)
BOXES = (256, 512)


def shear(seed: bytes, L: int, direction: str):
    s = s_field(L, direction)
    kx, ky = KHAT[direction]
    tx, ty = -ky, kx
    u = sum(U0 * np.sin(2 * math.pi * m * s / L) for m in MODES)
    probs = [D * (1 + 2 * (cx * tx + cy * ty) * u) for cx, cy in CVEC]
    cells = sample(rng_for(seed, L, direction, "shear"), probs)
    proj = np.array([cx * tx + cy * ty for cx, cy in CVEC])
    phases = {m: np.exp(-2j * math.pi * m * s / L) for m in MODES}
    kmag = {m: 2 * math.pi * m / L * 2 / SQ3 for m in MODES}
    T = int(1.5 * math.log(5) / (NU_TH * kmag[MODES[0]] ** 2))

    def observe(c):
        jp = sum(((c >> i) & 1).astype(np.float64) * proj[i] for i in range(6))
        return {m: complex((jp * phases[m]).sum()) for m in MODES}

    series = run(seed, cells, T, observe)
    out = []
    for m in MODES:
        z = np.array([x[m] for x in series])
        a = np.real(z * np.conj(z[0])) / abs(z[0])
        cap = int(1.5 * math.log(5) / (NU_TH * kmag[m] ** 2))
        rm = np.convolve(a, np.ones(9) / 9, mode="same")
        end = min(cap, len(a) - 1)
        for t in range(20, min(cap, len(a) - 5)):
            if rm[t] < 0.2 * a[20]:
                end = t
                break
        t = np.arange(20, end + 1)
        lam = -np.polyfit(t, np.log(np.maximum(a[20:end + 1], 1e-9)), 1)[0]
        out.append((kmag[m], float(lam), int(end)))
    return out


def main(pilot: bool) -> None:
    t0 = time.time()
    if pilot:
        pts = shear((100).to_bytes(32, "little"), 256, "q")
        for k, lam, end in pts:
            print(f"k {k:.4f} lambda {lam:.5f} nu {lam / k ** 2:.4f} end {end}")
        print(f"theory nu {NU_TH:.6f}; {time.time() - t0:.0f} s")
        return
    rows = []
    for j in range(8):
        seed = j.to_bytes(32, "little")
        for direction in DIRS:
            pts = []
            for L in BOXES:
                pts += shear(seed, L, direction)
            k = np.array([p[0] for p in pts])
            nu = np.array([p[1] / p[0] ** 2 for p in pts])
            beta, nu0 = np.polyfit(k ** 2, nu, 1)
            rows.append({"seed": j, "dir": direction, "nu0": float(nu0), "beta": float(beta),
                         "min_lambda": float(min(p[1] for p in pts)),
                         "points": [(float(a), float(b), int(c)) for a, b, c in pts]})
            print(f"seed {j} {direction:>3}: nu0 {nu0:.4f} (beta {beta:+.2f}), nu(k) "
                  + " ".join(f"{v:.3f}" for v in nu) + f"   [{time.time() - t0:.0f} s]", flush=True)
    per_seed = np.array([np.mean([r["nu0"] for r in rows if r["seed"] == j]) for j in range(8)])
    pooled = per_seed.mean()
    half = 2.365 * per_seed.std(ddof=1) / math.sqrt(8)
    by_dir = {d: float(np.mean([r["nu0"] for r in rows if r["dir"] == d])) for d in DIRS}
    spread = (max(by_dir.values()) - min(by_dir.values())) / NU_TH
    checks = {
        "pooled within 15%": abs(pooled / NU_TH - 1) <= 0.15,
        "each direction within 20%": all(abs(v / NU_TH - 1) <= 0.20 for v in by_dir.values()),
        "direction spread <= 10%": spread <= 0.10,
        "95% half-width <= 10%": half / NU_TH <= 0.10,
        "every decay slope positive": all(r["min_lambda"] > 0 for r in rows),
    }
    lines = [f"Pooled nu_0 = {pooled:.4f} ± {half:.4f} (95%, t_7), theory {NU_TH:.6f}, "
             f"deviation {100 * (pooled / NU_TH - 1):+.2f}%",
             "By direction: " + ", ".join(f"{d} {v:.4f}" for d, v in by_dir.items())
             + f"; spread {100 * spread:.2f}%"]
    lines += [f"- {name}: {'PASS' if ok else 'FAIL'}" for name, ok in checks.items()]
    lines.append(f"OVERALL: {'PASS' if all(checks.values()) else 'FAIL'}")
    print("\n".join(lines))
    with open("runs/2026-12-12_fhp_viscosity_prereg.json", "w") as fh:
        json.dump({"rows": rows, "summary": lines}, fh, indent=1)


if __name__ == "__main__":
    main("--pilot" in sys.argv)
