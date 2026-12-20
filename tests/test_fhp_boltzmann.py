"""Linearised Boltzmann dispersion of FHP-I (experiments/fhp_boltzmann_dispersion.py)."""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_boltzmann_dispersion as bd  # noqa: E402
from simtheory.fhp_obs import CVEC, KHAT  # noqa: E402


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


def test_dispersion_k_squared_term_is_anisotropic_with_sixfold_symmetry():
    """Same value for all wave vectors perpendicular to a lattice direction (the three used by the shear-wave runs),
    a different one along lattice directions, and a 60 degree rotation changes nothing."""
    k = 0.0567
    perp = [bd.nu_boltzmann(k, KHAT[d]) for d in ("q", "r", "q+r")]
    along = [bd.nu_boltzmann(k, (math.cos(a), math.sin(a))) for a in (0.0, math.pi / 3, 2 * math.pi / 3)]
    assert max(perp) - min(perp) < 1e-9 and max(along) - min(along) < 1e-9
    c_perp = (bd.NU0 - perp[0]) / k ** 2
    c_along = (bd.NU0 - along[0]) / k ** 2
    assert 2.4 < c_perp < 2.7 and -1.3 < c_along < -1.0
    c_small = (bd.NU0 - bd.nu_boltzmann(0.0283, KHAT["r"])) / 0.0283 ** 2
    assert math.isclose(c_perp, c_small, rel_tol=0.01)
    assert math.isclose(bd.nu_boltzmann(k, (math.cos(0.2), math.sin(0.2))),
                        bd.nu_boltzmann(k, (math.cos(0.2 + math.pi / 3), math.sin(0.2 + math.pi / 3))), rel_tol=1e-9)


def test_collide_mean_matches_a_direct_count_at_uniform_density():
    out = bd.collide_mean(np.full(6, 0.25))
    assert np.allclose(out, 0.25)


def test_anisotropy_experiment_geometry_and_prediction():
    import fhp_anisotropy as an
    from simtheory.fhp_obs import s_field
    for name in ("q", "r", "q+r"):
        assert np.array_equal(an.phase_field(name, 16), s_field(16, name))
    for name, ((a, b), (kx, ky), cls) in an.DIRECTIONS.items():
        # phase 2 pi m s / L must equal k . x with x = (q + r/2, r sqrt3/2) and |k| = kmag
        q, r, m, box = 3, 5, 2, 64
        x, y = q + r / 2, r * math.sqrt(3) / 2
        k = an.kmag(cls, m, box)
        assert math.isclose(2 * math.pi * m * (a * q + b * r) / box, k * (kx * x + ky * y), abs_tol=1e-12), name
        assert math.isclose(math.hypot(kx, ky), 1.0)
    d_b = an.theory("A", 4) - (an.theory("P", 6) + an.theory("P", 8)) / 2
    assert abs(d_b - 0.0373) < 0.0005
    assert an.theory("A", 4) > bd.NU0 > an.theory("P", 6) > an.theory("P", 8)


def test_anisotropy_pipeline_runs_and_analysis_rejects_wrong_record_sets():
    import shutil

    import fhp_anisotropy as an
    import pytest
    if shutil.which("cc") is None and shutil.which("gcc") is None:
        pytest.skip("no C compiler")
    r = an.run((1, "2q+r", 1, 48))
    assert r["cls"] == "A" and 0.2 < r["nu"] < 1.5
    with pytest.raises(ValueError):
        an.analyse([r])
    rows = [{"seed": s, "dir": d, "cls": v[2], "m": m, "L": an.L, "nu": an.theory(cls, m) + 0.03, "end": 1}
            for s in an.SEEDS for cls, m in an.SETTINGS for d, v in an.DIRECTIONS.items() if v[2] == cls]
    rows[0]["nu"] += 1e-4  # avoid zero variance
    assert an.analyse(rows)[-1] == "verdict: ANISO (prediction confirmed)"
    with pytest.raises(ValueError):
        an.analyse(rows + rows[:1])
    flat = [dict(r, nu=0.68 + 1e-4 * (i % 7)) for i, r in enumerate(rows)]
    assert an.analyse(flat)[-1].startswith("verdict: ISOTROPIC")
    noisy = [dict(r, nu=r["nu"] + 0.2 * ((i * 7919) % 13 - 6) / 6) for i, r in enumerate(rows)]
    assert an.analyse(noisy)[-1] == "verdict: INCONCLUSIVE"  # huge scatter: contains 0 and the prediction
    with pytest.raises(ValueError):
        an.analyse([dict(rows[0], cls="A" if rows[0]["cls"] == "P" else "P")] + rows[1:])
