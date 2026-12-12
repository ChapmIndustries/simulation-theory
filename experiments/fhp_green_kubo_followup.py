"""Preregistered follow-up: does FHP-I viscosity keep growing logarithmically, or has it saturated?

experiments/fhp_green_kubo.py (runs/2026-12-12_fhp_green_kubo.md) left two readings of the same data:

  LOG         nu(k) = a + b ln(1/k) with the fresh slope b_meas = 0.0123 +/- 0.0037 (L = 512, k1..k3). Halving k
              again adds b ln 2 = +0.0085.
  SATURATION  the rise is a finite-wavelength correction that dies out: the fresh steps shrink (+0.0112 from k1 to
              k2, +0.0058 from k2 to k3), the equilibrium Green-Kubo sum is flat from t = 64 to 512 at 0.700, and
              the late-window tail is A = 0.0005 +/- 0.0024. Two versions give the same number for the next step:
              nu_inf - C k^2 with the fresh k1, k2 values (C = 4.65, nu_inf = 0.7038): +0.0007; and 2 A_late ln 2 =
              +0.0007 +/- 0.0033.

Test: one new wavenumber, k4 = 0.00709 (L = 1024, m = 1), never measured. Method exactly as the shear-wave part of
fhp_green_kubo.py (same kernel, antithetic pairs, U0 = 0.12, same fit rule, directions q, r, q+r), 16 seeds
300..315. Per seed: mean over directions. step = mean nu(k4) - 0.7059 (the fresh L = 512 value of nu(k3), 32 seeds,
half-width 0.0034); Welch 95% CI.
  Verdict SATURATION if the CI of step excludes +0.0085 and includes +0.0007;
          LOG        if it excludes +0.0007 and includes +0.0085;
          UNDECIDED  otherwise (including when it contains both or neither).
Also reported: nu(k4) against the Green-Kubo plateau 0.700 +/- 0.003 and against nu_inf = 0.7038.
Assumption carried over (tested only to about +/- 0.01 in runs/2026-12-12_fhp_viscosity_boxsize.md): at fixed k the
box size does not matter, so k3 measured at L = 512 can be compared with k4 measured at L = 1024.

PREREGISTRATION: committed before any L = 1024 run. No pilot at L = 1024.

Usage: python experiments/fhp_green_kubo_followup.py [--workers N]
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_green_kubo as gk  # noqa: E402

L, M, SEEDS = 1024, 1, tuple(range(300, 316))
NU_K3, NU_K3_HALF, NU_K3_N = 0.7059, 0.0034, 32
STEP_LOG, STEP_SAT = 0.0085, 0.0007
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_green_kubo_followup.json"
PARTIAL = gk.ROOT / "runs" / "2026-12-12_fhp_green_kubo_followup.partial.jsonl"


def analyse(rows: list[dict]) -> list[str]:
    got = [(r["seed"], r["dir"]) for r in rows]
    if (len(got) != len(set(got)) or set(got) != {(s, d) for s in SEEDS for d in gk.DIRS}
            or any((r["L"], r["m"], r["part"]) != (L, M, "shear") or not np.isfinite(r["nu"]) for r in rows)):
        raise ValueError("records do not match the registered job list exactly")  # review P1-32-10
    seeds = sorted({r["seed"] for r in rows})
    per_seed = np.array([np.mean([r["nu"] for r in rows if r["seed"] == s]) for s in seeds])
    mu, h = gk.mean_ci(per_seed)
    d, dh = gk.welch(mu, h / gk.t975(len(seeds) - 1), len(seeds), NU_K3, NU_K3_HALF / gk.t975(NU_K3_N - 1), NU_K3_N)
    has_log, has_sat = abs(d - STEP_LOG) <= dh, abs(d - STEP_SAT) <= dh
    verdict = "SATURATION" if has_sat and not has_log else "LOG" if has_log and not has_sat else "UNDECIDED"
    return [f"L = {L}, m = {M} (k4 = {gk.kmag(L, M):.5f}), {len(seeds)} seeds: nu {mu:.4f} ± {h:.4f} "
            f"({100 * (mu / gk.NU0 - 1):+.1f}% over Boltzmann)",
            f"step nu(k4) - nu(k3) = {d:+.4f} ± {dh:.4f}   (LOG predicts {STEP_LOG:+.4f}, SATURATION {STEP_SAT:+.4f})",
            f"verdict: {verdict}",
            f"- nu(k4) minus Green-Kubo plateau 0.700: {mu - 0.700:+.4f} (plateau ± 0.003, nu(k4) ± {h:.4f})",
            f"- nu(k4) minus nu_inf 0.7038: {mu - 0.7038:+.4f}"]


def main() -> None:
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    rows = [json.loads(x) for x in PARTIAL.read_text().splitlines() if x.strip()] if PARTIAL.exists() else []
    done = {(r["seed"], r["dir"]) for r in rows}
    jobs = [(s, L, d, M) for s in SEEDS for d in gk.DIRS if (s, d) not in done]
    gk.kernel()
    t0 = time.time()
    with open(PARTIAL, "a") as fh, Pool(workers) as pool:
        for r in pool.imap_unordered(gk.shear_run, jobs):
            rows.append(r)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            print(f"seed {r['seed']} {r['dir']} nu {r['nu']:.4f} [{time.time() - t0:.0f} s]", flush=True)
    lines = analyse(rows)
    print("\n".join(lines))
    with open(OUT, "w") as fh:
        json.dump({"rows": sorted(rows, key=lambda r: (r["seed"], r["dir"])), "summary": lines,
                   "runtime_s_this_invocation": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
