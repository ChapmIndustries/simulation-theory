"""Exploratory: fit nu(k) = nu_inf - C k^2 to the fresh shear-wave data, with a seed-block bootstrap.

Not preregistered. Uses the committed raw values of experiments/fhp_green_kubo.py (L = 512, m = 4, 2, 1, seeds
100..131), fhp_green_kubo_followup.py (L = 1024, m = 1, seeds 300..315) and fhp_green_kubo_controls.py part c2
(L = 1024, m = 2, same seeds). Points from the same seeds are correlated (review P1-32-R2-01), so the uncertainty
comes from resampling whole seeds within each box-size group and refitting, not from the five separate intervals.
Weights are fixed at 1 / (standard error)^2 of each point from the full sample.

Usage: python experiments/fhp_viscosity_k2_fit.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simtheory import fhp_boltzmann_dispersion as bd  # noqa: E402
from simtheory import fhp_green_kubo as gk  # noqa: E402

RUNS = gk.ROOT / "runs"


def load() -> list[tuple[np.ndarray, np.ndarray]]:
    """Per box-size group: (k per column, per-seed viscosity matrix seeds x columns)."""
    main = [r for r in json.loads((RUNS / "2026-12-12_fhp_green_kubo.json").read_text())["rows"] if r["part"] == "shear"]
    follow = json.loads((RUNS / "2026-12-12_fhp_green_kubo_followup.json").read_text())["rows"]
    c2 = [r for r in json.loads((RUNS / "2026-12-12_fhp_green_kubo_controls.json").read_text())["rows"]
          if r["part"] == "c2"]

    def matrix(rows: list[dict], modes: tuple[int, ...]) -> np.ndarray:
        seeds = sorted({r["seed"] for r in rows})
        return np.array([[np.mean([r["nu"] for r in rows if r["seed"] == s and r["m"] == m]) for m in modes]
                         for s in seeds])

    return [(np.array([gk.kmag(512, m) for m in (4, 2, 1)]), matrix(main, (4, 2, 1))),
            (np.array([gk.kmag(1024, m) for m in (2, 1)]), matrix(follow + c2, (2, 1)))]


def fit(groups: list[tuple[np.ndarray, np.ndarray]], weights: np.ndarray) -> tuple[float, float]:
    k = np.concatenate([g[0] for g in groups])
    y = np.concatenate([g[1].mean(axis=0) for g in groups])
    x = np.stack([np.ones_like(k), -k ** 2], axis=1)
    beta = np.linalg.solve(x.T @ (weights[:, None] * x), x.T @ (weights * y))
    return float(beta[0]), float(beta[1])


def main() -> None:
    groups = load()
    weights = np.concatenate([len(g[1]) / g[1].var(axis=0, ddof=1) for g in groups])
    nu_inf, c = fit(groups, weights)
    rng = np.random.default_rng(20261212)
    boot = np.array([fit([(k, m[rng.integers(len(m), size=len(m))]) for k, m in groups], weights)
                     for _ in range(20000)])
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    c_b = (bd.NU0 - bd.nu_boltzmann(0.0283)) / 0.0283 ** 2
    print(f"nu_inf = {nu_inf:.4f}  (95% bootstrap interval {lo[0]:.4f} to {hi[0]:.4f})")
    print(f"C      = {c:.2f}  (95% bootstrap interval {lo[1]:.2f} to {hi[1]:.2f}); kinetic theory {c_b:.2f}")
    print(f"fraction of bootstrap fits with C above the kinetic value: {(boot[:, 1] > c_b).mean():.4f}")
    print(f"nu_inf minus Green-Kubo sum to t = 128 (0.6998 ± 0.0026): {nu_inf - 0.6998:+.4f}")


if __name__ == "__main__":
    main()
