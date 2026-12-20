"""Preregistered follow-up: where does the +4% FHP-I viscosity excess come from?

The preregistered viscosity test (runs/2026-12-12_fhp_viscosity_prereg.md) measured
nu_0 = 0.692 +/- 0.011 against the Boltzmann-level prediction 0.665123 (Henon 1987). Two candidate
causes, each with a test that can come out either way:

H_A (finite amplitude). The prereg used U0 = 0.08 per mode. If the excess is an amplitude effect,
    nu(U) = nu_A + gamma U^2 with gamma > 0, and nu_A (the U -> 0 limit) is closer to 0.665.
H_B (2D long-time tails). In two dimensions, mode coupling makes the transport coefficients grow
    logarithmically at long wavelength (Pomeau and Resibois 1975; for lattice gases see Kadanoff,
    McNamara and Zanetti, PRA 40, 4527, 1989). Then nu(k) = a + b ln(1/k) + c k^2 with b > 0, and the
    prereg's fit nu = nu_0 + beta k^2 over a narrow k range would read high.
Neither, or both, may hold. No numeric value of b is predicted here (mode-coupling prefactors for
FHP-I are not derived in this repo; any such comparison is labelled post hoc).

PREREGISTRATION: committed before any run on the reported seeds 0..15. Pilot: seeds 100..102 only,
L = 256, direction q, m = 2, U0 = 0.08, used to time the runs and to check that antithetic pairs
reduce noise (plain 0.57 to 0.76, antithetic 0.63 to 0.72).

Common method. d = 1/4, faithful ruleset-1 engine (fast.step, lazy tie bits). Box L = 256,
directions q, r, q+r (geometry as in fhp_sound_prereg.py). Single shear mode m:
f_i = d (1 + 2 c_i . u), u = sign * U0 * sin(k_m s) t_hat. Antithetic pair: the +U0 and -U0 runs
use the same uniform draws (same PCG64 stream); the pair's signal is
a(t) = (Re(A+(t) conj(e)) - Re(A-(t) conj(e))) / 2, e = A+(0) / |A+(0)|, A(t) = sum j_perp exp(-i k s).
Fit ln a = const - lambda t from tick 20 to the first tick where the 9-tick running mean of a falls
below 20% of a(20) (cap 1.5 ln 5 / (nu_th k^2)); nu = lambda / k^2. Unit of replication: the seed
(mean over the three directions). 95% intervals use Student t with 15 dof (2.131).

Part A (amplitude): m = 2 (k = 0.0567), U0 in {0.04, 0.08, 0.16, 0.24}. Per seed, least-squares
nu(U) = nu_A + gamma U^2 over the four amplitudes. Report pooled gamma and nu_A with 95% CIs.
  A1: gamma > 0 with its 95% CI excluding 0                    -> amplitude effect detected
  A2: gamma * 0.098^2 >= 0.0135 (half the prereg excess; 0.098 is the rms local |u| of three
      superposed modes at 0.08)                                 -> amplitude explains >= half
Part B (wavenumber): U0 = 0.12, m in {1, 2, 3, 4, 6, 8} (k = 0.0283 .. 0.2267). Per seed, fit
  model B0: nu = a + c k^2 and model B1: nu = a + b ln(1/k) + c k^2 over the six points.
  B1: pooled b > 0 with its 95% CI excluding 0                  -> log growth at long wavelength
  B2: pooled nu at the smallest k (m = 1) minus nu at m = 4, with 95% CI (model-free check)
Both parts also report nu at each (U0) and (m) with CIs, against 0.665123.

Usage: python experiments/fhp_viscosity_sources.py [--pilot] [--workers N]
"""

from __future__ import annotations

import json
import math
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, "experiments")
from simtheory.fhp_obs import CVEC, DIRS, KHAT, SQ3, D, rng_for, run, s_field  # noqa: E402

NU_TH = 1 / (12 * D * (1 - D) ** 3) - 1 / 8
L = 256
AMPS = (0.04, 0.08, 0.16, 0.24)
M_A = 2
U_B = 0.12
MODES_B = (1, 2, 3, 4, 6, 8)
SEEDS = range(16)
T15 = 2.131


def kmag(m: int) -> float:
    return 2 * math.pi * m / L * 2 / SQ3


def series(seed: bytes, direction: str, m: int, U: float, sign: int, kind: str) -> np.ndarray:
    s = s_field(L, direction)
    kx, ky = KHAT[direction]
    tx, ty = -ky, kx
    u = sign * U * np.sin(2 * math.pi * m * s / L)
    rng = rng_for(seed, L, direction, kind)  # same stream for +U and -U: antithetic pair
    cells = np.zeros(s.shape, dtype=np.uint8)
    for i, (cx, cy) in enumerate(CVEC):
        p = D * (1 + 2 * (cx * tx + cy * ty) * u)
        cells |= (rng.random(s.shape) < p).astype(np.uint8) << i
    proj = np.array([cx * tx + cy * ty for cx, cy in CVEC])
    ph = np.exp(-2j * math.pi * m * s / L)
    k = kmag(m)
    T = int(1.5 * math.log(5) / (NU_TH * k * k))

    def observe(c):
        jp = sum(((c >> i) & 1).astype(np.float64) * proj[i] for i in range(6))
        return complex((jp * ph).sum())

    return np.array(run(seed, cells, T, observe))


def nu_pair(job) -> dict:
    seed_i, direction, m, U, kind = job
    seed = seed_i.to_bytes(32, "little")
    zp = series(seed, direction, m, U, +1, kind)
    zm = series(seed, direction, m, U, -1, kind)
    e = zp[0] / abs(zp[0])
    a = (np.real(zp * np.conj(e)) - np.real(zm * np.conj(e))) / 2
    k = kmag(m)
    cap = int(1.5 * math.log(5) / (NU_TH * k * k))
    rm = np.convolve(a, np.ones(9) / 9, mode="same")
    end = min(cap, len(a) - 1)
    for t in range(20, min(cap, len(a) - 5)):
        if rm[t] < 0.2 * a[20]:
            end = t
            break
    t = np.arange(20, end + 1)
    lam = -np.polyfit(t, np.log(np.maximum(a[20:end + 1], 1e-9)), 1)[0]
    return {"seed": seed_i, "dir": direction, "m": m, "U": U, "part": kind,
            "lambda": float(lam), "nu": float(lam / k ** 2), "end": int(end)}


def ci(x) -> tuple[float, float]:
    x = np.asarray(x, dtype=float)
    return float(x.mean()), float(T15 * x.std(ddof=1) / math.sqrt(len(x)))


def per_seed(rows, part, key, val):
    return np.array([np.mean([r["nu"] for r in rows if r["part"] == part and r["seed"] == j
                              and r[key] == val]) for j in SEEDS])


def analyse(rows) -> list[str]:
    out = [f"Theory (Boltzmann, Henon 1987): nu = {NU_TH:.6f}", "", "Part A (amplitude, m = 2):"]
    U2 = np.array(AMPS) ** 2
    tab = np.array([per_seed(rows, "amp", "U", U) for U in AMPS])  # (amps, seeds)
    for U, col in zip(AMPS, tab):
        mu, h = ci(col)
        out.append(f"- U0 {U:.2f}: nu {mu:.4f} ± {h:.4f} ({100 * (mu / NU_TH - 1):+.1f}%)")
    fits = np.array([np.polyfit(U2, tab[:, j], 1) for j in range(len(SEEDS))])  # gamma, nu_A
    g, gh = ci(fits[:, 0])
    a, ah = ci(fits[:, 1])
    out += [f"- gamma = {g:.3f} ± {gh:.3f}; nu_A (U -> 0) = {a:.4f} ± {ah:.4f} "
            f"({100 * (a / NU_TH - 1):+.1f}%)",
            f"- A1 amplitude effect detected (gamma CI excludes 0, gamma > 0): "
            f"{'YES' if g - gh > 0 else 'NO'}",
            f"- A2 amplitude explains >= half the excess (gamma*0.098^2 = {g * 0.098 ** 2:.4f} "
            f">= 0.0135): {'YES' if g * 0.098 ** 2 >= 0.0135 else 'NO'}",
            "", f"Part B (wavenumber, U0 = {U_B}):"]
    ks = np.array([kmag(m) for m in MODES_B])
    tabB = np.array([per_seed(rows, "kdep", "m", m) for m in MODES_B])
    for m, k, col in zip(MODES_B, ks, tabB):
        mu, h = ci(col)
        out.append(f"- m {m} (k {k:.4f}): nu {mu:.4f} ± {h:.4f} ({100 * (mu / NU_TH - 1):+.1f}%)")
    X0 = np.column_stack([np.ones_like(ks), ks ** 2])
    X1 = np.column_stack([np.ones_like(ks), np.log(1 / ks), ks ** 2])
    b0 = np.array([np.linalg.lstsq(X0, tabB[:, j], rcond=None)[0] for j in range(len(SEEDS))])
    b1 = np.array([np.linalg.lstsq(X1, tabB[:, j], rcond=None)[0] for j in range(len(SEEDS))])
    a0, a0h = ci(b0[:, 0])
    bb, bh = ci(b1[:, 1])
    diff, dh = ci(tabB[0] - tabB[MODES_B.index(4)])
    out += [f"- B0 fit nu = a + c k^2: a = {a0:.4f} ± {a0h:.4f} ({100 * (a0 / NU_TH - 1):+.1f}%)",
            f"- B1 fit nu = a + b ln(1/k) + c k^2: b = {bb:.4f} ± {bh:.4f}",
            f"- B1 log growth detected (b CI excludes 0, b > 0): {'YES' if bb - bh > 0 else 'NO'}",
            f"- B2 nu(m=1) - nu(m=4) = {diff:+.4f} ± {dh:.4f}"]
    return out


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    if "--pilot" in sys.argv:
        jobs = [(s, "q", M_A, 0.08, "amp") for s in (100, 101, 102)]
    else:
        jobs = [(s, d, M_A, U, "amp") for s in SEEDS for d in DIRS for U in AMPS]
        jobs += [(s, d, m, U_B, "kdep") for s in SEEDS for d in DIRS for m in MODES_B]
    t0 = time.time()
    rows = []
    with Pool(workers) as pool:
        for i, r in enumerate(pool.imap_unordered(nu_pair, jobs)):
            rows.append(r)
            if i % 24 == 0 or "--pilot" in sys.argv:
                print(f"{i + 1}/{len(jobs)} {r}  [{time.time() - t0:.0f} s]", flush=True)
    if "--pilot" in sys.argv:
        return
    lines = analyse(rows)
    print("\n".join(lines))
    with open("runs/2026-12-12_fhp_viscosity_sources.json", "w") as fh:
        json.dump({"rows": sorted(rows, key=lambda r: (r["part"], r["seed"], r["dir"], r["m"], r["U"])),
                   "summary": lines, "runtime_s": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
