"""Preregistered follow-up to runs/2026-12-12_fhp_poiseuille.md: was the narrow C failure chance?

The first test found nu_Poiseuille(H = 128) - nu_shear(k2) = +0.0168 +/- 0.0154 (95%), just outside agreement.
Here H = 128 is re-run with 16 FRESH seeds (300..315), identical method (fhp_poiseuille.run, u_max 0.05,
W 512, T 30000, SKIP 2). Seeds 100..107 are not reused in the test.

Hypothesis C2 (chance reading): with fresh seeds, nu(128) - 0.6994 has a 95% CI (t, 15 dof, 2.131, combined in
quadrature with the shear half-width 0.0068) that includes 0 OR lies inside +/- 3% of nu0. If C2 fails too, the
discrepancy is real and the channel and periodic-box methods differ at k2 (geometry dependence of the
long-wavelength tail), which becomes the reported finding.

Also reported (not tested): the pooled 24-seed value, and the sensitivity of nu to the wall-skip rule
(SKIP = 0..5) using the same saved profiles.

PREREGISTRATION: committed before any run on seeds 300..315.
Usage: python experiments/fhp_poiseuille_followup.py [--workers N]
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
from simtheory import fhp_poiseuille as fp  # noqa: E402

SEEDS = range(300, 316)
OUT = "runs/2026-12-12_fhp_poiseuille_followup.json"
PARTIAL = "runs/2026-12-12_fhp_poiseuille_followup.partial.jsonl"
SHEAR_K2 = (0.6994, 0.0068)
T15 = 2.131


def _job(seed: int) -> dict:
    captured = {}
    orig = fp.fit_nu

    def spy(j, F, skip=fp.SKIP):
        captured["j"], captured["F"] = j.tolist(), F.tolist()
        return orig(j, F, skip)

    fp.fit_nu = spy
    r = fp.run(128, fp.UMAX, seed)
    fp.fit_nu = orig
    r["skip_nu"] = {s: orig(np.array(captured["j"]), np.array(captured["F"]), s)[0] for s in range(6)}
    r["j"], r["F"] = captured["j"], captured["F"]
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    done = {}
    if os.path.exists(PARTIAL):
        for line in open(PARTIAL):
            r = json.loads(line)
            if r.get("config") != fp.CONFIG or r.get("H") != 128:  # provenance (review round 2)
                continue
            done[r["seed"]] = r
    t0 = time.time()
    with Pool(a.workers) as pool, open(PARTIAL, "a") as fh:
        for r in pool.imap_unordered(_job, [s for s in SEEDS if s not in done]):
            done[r["seed"]] = r
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            print(f"seed {r['seed']} nu {r['nu']:.4f} ({time.time() - t0:.0f}s)", flush=True)
    res = [done[s] for s in SEEDS]
    json.dump(res, open(OUT, "w"))
    nus = np.array([r["nu"] for r in res])
    m, h = nus.mean(), T15 * nus.std(ddof=1) / math.sqrt(len(nus))
    diff, half = m - SHEAR_K2[0], math.hypot(h, SHEAR_K2[1])
    ok = abs(diff) <= half or abs(diff) + half <= 0.03 * fp.NU0
    print(f"H 128, 16 fresh seeds: nu {m:.4f} ± {h:.4f}")
    print(f"C2: minus shear k2 = {diff:+.4f} ± {half:.4f} -> {'PASS (consistent with chance)' if ok else 'FAIL (real discrepancy)'}")
    first = json.load(open("runs/2026-12-12_fhp_poiseuille.json"))
    pooled = np.concatenate([nus, [r["nu"] for r in first if r["H"] == 128]])
    print(f"pooled 24 seeds (not tested): {pooled.mean():.4f} ± {2.069 * pooled.std(ddof=1) / math.sqrt(24):.4f}")
    for s in range(6):
        v = np.array([r["skip_nu"][str(s)] if str(s) in r["skip_nu"] else r["skip_nu"][s] for r in res])
        print(f"skip {s}: nu {v.mean():.4f} ± {T15 * v.std(ddof=1) / 4:.4f}")


if __name__ == "__main__":
    main()
