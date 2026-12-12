"""Linearised Boltzmann dispersion of FHP-I (experiments/fhp_boltzmann_dispersion.py)."""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_boltzmann_dispersion as bd  # noqa: E402
from fhp_sound_prereg import CVEC, KHAT  # noqa: E402


def test_collision_jacobian_conserves_mass_and_momentum_and_has_the_known_stress_rate():
    c = bd.jacobian()
    cv = np.array(CVEC)
    assert np.allclose(np.ones(6) @ c, np.ones(6))
    assert np.allclose(cv.T @ c, cv.T)
    lam = 3 * bd.D * (1 - bd.D) ** 3
    eig = np.sort(np.linalg.eigvals(c).real)
    assert np.allclose(eig[:2], 1 - lam) and np.allclose(eig[3:], 1.0)


def test_long_wavelength_limit_is_the_boltzmann_viscosity():
    assert abs(bd.nu_boltzmann(1e-2) - bd.NU0) < 3e-4
    assert abs(bd.nu_boltzmann(0.0035) - bd.NU0) < 5e-5


def test_dispersion_is_isotropic_and_lowers_viscosity_as_k_squared():
    k = 0.0567
    vals = [bd.nu_boltzmann(k, KHAT[d]) for d in ("q", "r", "q+r")] + [bd.nu_boltzmann(k, (1.0, 0.3))]
    assert max(vals) - min(vals) < 1e-6
    c1 = (bd.NU0 - bd.nu_boltzmann(0.0567)) / 0.0567 ** 2
    c2 = (bd.NU0 - bd.nu_boltzmann(0.0283)) / 0.0283 ** 2
    assert math.isclose(c1, c2, rel_tol=0.01) and 2.4 < c1 < 2.7


def test_collide_mean_matches_a_direct_count_at_uniform_density():
    out = bd.collide_mean(np.full(6, 0.25))
    assert np.allclose(out, 0.25)
