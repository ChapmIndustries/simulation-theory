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


@pytest.mark.parametrize("H", [40, 80, 160])
def test_fit_analytic_nonuniform_converges(H):
    """Independent analytic case (review P2-06): F = F0 (1 + eps cos ky) has the closed-form solution
    j = -F0 y^2 / (2 nu) + F0 eps cos(ky) / (nu k^2) + c1 y + c0; the fit error shrinks with refinement."""
    nu, F0, eps = 0.7, 1e-3, 0.08
    Ly = 40 * fp.DY
    k = 2 * math.pi / Ly
    y = np.arange(1, H + 1) * fp.DY * 40 / H
    F = F0 * (1 + eps * np.cos(k * y))
    j = -F0 * y**2 / (2 * nu) + F0 * eps * np.cos(k * y) / (nu * k**2) + 0.003 * y + 0.1
    old = fp.DY
    try:
        fp.DY = old * 40 / H  # refine the row spacing over the same physical width
        got, _, _ = fp.fit_nu(j, F)
    finally:
        fp.DY = old
    assert abs(got / nu - 1) < {40: 2e-3, 80: 5e-4, 160: 1.3e-4}[H]


def test_fit_rejects_bad_input():
    F = np.full(10, 1e-3)
    with pytest.raises(ValueError):
        fp.fit_nu(np.full(10, np.nan), F)
    with pytest.raises(ValueError):
        fp.fit_nu(np.zeros(6), np.full(6, 1e-3))  # too few interior rows
    with pytest.raises(ValueError):
        fp.fit_nu(np.zeros(20), np.zeros(20))  # zero forcing
    y = np.arange(1, 21) * fp.DY
    with pytest.raises(ValueError):
        fp.fit_nu(+1e-3 * y**2, np.full(20, 1e-3))  # curvature of the wrong sign


def test_tcrit_table():
    assert fp.tcrit(8) == 2.365 and fp.tcrit(16) == 2.131
    with pytest.raises(ValueError):
        fp.tcrit(1)
