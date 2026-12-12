"""Staggered-momentum predictions (experiments/fhp_staggered.py): theory identities and pipeline checks."""

from __future__ import annotations

import math
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_boltzmann_dispersion as bd  # noqa: E402
import fhp_green_kubo as gk  # noqa: E402
import fhp_staggered as st  # noqa: E402

needs_cc = pytest.mark.skipif(shutil.which("cc") is None and shutil.which("gcc") is None, reason="no C compiler")


@pytest.mark.parametrize("theta", [0.0, 0.1, 0.4, -0.4, 1.2])
@pytest.mark.parametrize("d", [0.25, 0.1, 0.5])
def test_gibbs_meets_both_constraints(theta: float, d: float) -> None:
    if abs(theta) >= 2 * min(3 * d, 3 * (1 - d), 1):
        with pytest.raises(ValueError):
            st.gibbs(theta, d)
        return
    d0, dp, dm = st.gibbs(theta, d)
    assert 2 * d0 + 2 * dp + 2 * dm == pytest.approx(6 * d, abs=1e-12)
    assert 2 * (dp - dm) == pytest.approx(theta, abs=1e-12)
    # one field: the three occupations are Fermi functions of h, h + lambda, h - lambda
    logit = [math.log(x / (1 - x)) for x in (d0, dp, dm)]
    assert logit[1] - logit[0] == pytest.approx(logit[0] - logit[2], abs=1e-9)


@pytest.mark.parametrize("axis", [0, 1, 2])
@pytest.mark.parametrize("sign", [1, -1])
def test_gibbs_state_is_a_fixed_point_of_the_collision_rule(axis: int, sign: int) -> None:
    """Semi-detailed balance: independent channels at the Gibbs occupations stay there under the ledger's
    collision rule, on either sublattice."""
    d0, dp, dm = st.gibbs(0.4)
    weights = gk.STAGGERED[axis][1]
    n = np.array([d0 if w == 0 else dp if w * sign > 0 else dm for w in weights])
    assert bd.collide_mean(n) == pytest.approx(n, abs=1e-14)


def test_start_state_of_part_s_is_not_a_fixed_point() -> None:
    n = np.full(6, 0.25)
    n[1] += 0.2
    n[4] -= 0.2
    assert np.abs(bd.collide_mean(n) - n).max() > 0.01


def test_vertex_and_small_theta_limit() -> None:
    assert st.vertex() == pytest.approx(-1 / 6, rel=1e-4)
    assert st.stress_scale(0.05) == pytest.approx(-0.05 ** 2 / 12, rel=5e-3)
    assert st.stress_scale(0.4) < -0.4 ** 2 / 12  # the exact state carries more stress than second order says


def test_stress_directions_match_channel_counts() -> None:
    """The closed form 1.5 (d0 - d) j_a against a direct sum over the six channel occupations."""
    d0, dp, dm = st.gibbs(0.4)
    w1, w2 = (0, 1, -1, 0, 1, -1), (2, -1, -1, 2, -1, -1)  # S1 and S2 of the kernel
    for axis in range(3):
        occ = [d0 if w == 0 else (dp + dm) / 2 for w in gk.STAGGERED[axis][1]]
        jxy = st.SQ3 / 4 * sum(a * b for a, b in zip(w1, occ))
        jn = sum(a * b for a, b in zip(w2, occ)) / 4
        scale = st.stress_scale(0.4)
        assert (jxy, jn) == pytest.approx((scale * st.J_DIR[axis][0], scale * st.J_DIR[axis][1]), abs=1e-12)


def test_diffusivities() -> None:
    dpar, dperp = st.d_limits()
    assert dpar == pytest.approx(bd.NU0, rel=1e-4)
    assert dperp / dpar == pytest.approx(9.0, rel=2e-3)
    for axis in range(3):  # the three axes are equivalent
        for kind, m in st.D_SETTINGS:
            assert st.d_boltzmann(axis, st.wave_vector(axis, kind, m, 512)) == pytest.approx(
                st.d_boltzmann(0, st.wave_vector(0, kind, m, 512)), rel=1e-9)
    with pytest.raises(ValueError):  # across the axis the mode is no longer purely decaying at q = 0.1
        st.d_boltzmann(0, 0.1 * np.array([0.0, 1.0]))


def test_wave_vectors_are_along_and_across_the_axis() -> None:
    for axis in range(3):
        ax = np.array(st.CVEC[axis])
        par, perp = st.wave_vector(axis, "par", 1, 512), st.wave_vector(axis, "perp", 1, 512)
        assert abs(par[0] * ax[1] - par[1] * ax[0]) < 1e-12 and np.linalg.norm(par) == pytest.approx(4 * math.pi / 512)
        assert abs(perp @ ax) < 1e-12 and np.linalg.norm(perp) == pytest.approx(2 * math.pi / 512 * 2 / st.SQ3)


def test_tail_estimate_formula() -> None:
    dpar, dperp = st.d_limits()
    expect = 1.5 * (1 / 36) * 0.75 ** 2 * (st.SQ3 / 2) / (16 * math.pi * math.sqrt(dpar * dperp) * 0.5625)
    assert st.a_stag() == pytest.approx(expect, rel=1e-3)
    assert 0.0002 < st.a_stag() < 0.0006


@needs_cc
@pytest.mark.parametrize("axis", [0, 1, 2])
def test_static_pipeline_small_box(axis: int) -> None:
    """Signs and bookkeeping only (seed 1, 32 cells): the start carries the requested staggered momentum and no
    stress, and the relaxed stress has the predicted sign and rough size."""
    cells = st.static_start((1).to_bytes(32, "little"), axis, 0.4, 32)
    g = gk.staggered_momenta(cells, 0)
    assert g[axis] / 1024 == pytest.approx(0.4, abs=0.08)
    after = gk.evolve(cells, 7, 10)
    assert gk.staggered_momenta(after, 10) == g
    r = st.static_run(("S", 1, axis, 0.4, 64, 200, 4000))
    assert 0.8 < r["R"] < 1.2 and abs(r["X"]) < 0.2 and abs(r["relax"][0]) < 0.6


@needs_cc
def test_dynamic_pipeline_small_box() -> None:
    r = st.dynamic_run(("D", 1, 0, "par", 1, 128))
    assert 0.3 < r["D"] < 1.5 and r["q"] == pytest.approx(4 * math.pi / 128)


def test_analyse_rejects_incomplete_records() -> None:
    with pytest.raises(ValueError):
        st.analyse([])


def test_job_list() -> None:
    jobs = st.all_jobs()
    assert len(jobs) == 72 + 144 and len({j[:5] for j in jobs}) == len(jobs)
