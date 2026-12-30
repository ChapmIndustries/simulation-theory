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


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simtheory import fhp_green_kubo as gk  # noqa: E402

from simtheory.fhp_green_kubo_followup import (  # noqa: E402
    L,
    M,
    NU_K3 as NU_K3,
    NU_K3_HALF as NU_K3_HALF,
    NU_K3_N as NU_K3_N,
    PARTIAL,
    SEEDS,
    STEP_LOG as STEP_LOG,
    STEP_SAT as STEP_SAT,
    analyse,
)

OUT = gk.ROOT / "runs" / "2026-12-12_fhp_green_kubo_followup.json"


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
