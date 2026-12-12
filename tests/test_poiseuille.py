"""Poiseuille experiment: the fit recovers a known viscosity, and the forcing/wall ledger is exact."""

import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "experiments"))
fp = pytest.importorskip("fhp_poiseuille")


def test_fit_recovers_viscosity_with_nonuniform_forcing():
    H, nu = 40, 0.6789
    y = np.arange(1, H + 1) * fp.DY
    F = 1e-3 * (1 + 0.05 * np.cos(y / 5))  # non-uniform forcing, like the flow-dependent flips
    # exact solution of nu j'' = -F built with the same trapezoid rule, plus an arbitrary linear part
    S = np.zeros(H)
    G = np.zeros(H)
    for k in range(1, H):
        S[k] = S[k - 1] - 0.5 * (F[k] + F[k - 1]) * fp.DY
        G[k] = G[k - 1] + 0.5 * (S[k] + S[k - 1]) * fp.DY
    j = G / nu + 0.01 * y + 0.2
    got, lo, hi = fp.fit_nu(j, F)
    assert math.isclose(got, nu, rel_tol=1e-9)


def test_uniform_parabola_walls():
    H = 30
    y = np.arange(1, H + 1) * fp.DY
    a, b = -0.5, (H + 1) * fp.DY + 0.5
    F = np.full(H, 2e-3)
    nu = 0.7
    j = F[0] / (2 * nu) * (y - a) * (b - y)
    got, lo, hi = fp.fit_nu(j, F)
    assert math.isclose(got, nu, rel_tol=1e-6)
    assert math.isclose(lo, a, abs_tol=1e-6) and math.isclose(hi, b, abs_tol=1e-6)


def test_small_run_ledger_exact():
    r = fp.run(12, 0.1, 7, ticks=300, width=64)
    assert r["ledger_checks"] == "exact" and r["flips"] > 0
