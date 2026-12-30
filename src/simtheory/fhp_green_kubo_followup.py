"""Registered long-wave follow-up analysis and direction checks."""

from __future__ import annotations

import numpy as np

from simtheory import fhp_green_kubo as gk

L, M, SEEDS = 1024, 1, tuple(range(300, 316))
NU_K3, NU_K3_HALF, NU_K3_N = 0.7059, 0.0034, 32
STEP_LOG, STEP_SAT = 0.0085, 0.0007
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
