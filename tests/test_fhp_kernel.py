"""The fast C physics kernel (experiments/c/fhp_kernel.c) and the Green-Kubo analysis.

The kernel is not a ledger implementation; these tests pin what the physics runs rely on:
  1. bit for bit the same states as simtheory.fast.step when both get the same tie bits;
  2. stress and mode observables equal to an independent NumPy evaluation at every tick;
  3. exact conservation, and an equilibrium start with exactly zero momentum;
  4. the autocorrelation and tail estimators recover known answers.
Skipped only if no C compiler is installed (CI has one).
"""

import math
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

from simtheory import fast
from simtheory.contracts import lattice_gas as lg

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_green_kubo as gk  # noqa: E402
from tiebit_prf import prf_bits  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("cc") is None and shutil.which("gcc") is None, reason="no C compiler")


def random_cells(rng, h, w, density):
    cells = np.zeros((h, w), dtype=np.uint8)
    for i in range(6):
        cells |= (rng.random((h, w)) < density).astype(np.uint8) << i
    return cells


@pytest.mark.parametrize("w,h,density", [(3, 3, 0.5), (7, 5, 0.3), (16, 9, 0.25), (33, 32, 0.5), (8, 8, 0.0),
                                         (8, 8, 1.0)])
def test_states_match_numpy_engine_bit_for_bit(w, h, density):
    rng = np.random.default_rng(w * 100 + h)
    cells = random_cells(rng, h, w, density)
    key = 0xDEADBEEFCAFEF00D
    ref = cells.copy()
    for t in range(60):
        ref, _ = fast.step(ref, prf_bits(key, t, w, h))
    assert np.array_equal(gk.evolve(cells, key, 60), ref)
    assert np.array_equal(gk.evolve(cells, key, 0), cells)


def test_tie_bits_are_used():
    """Head-on pairs must scatter both ways, and a different key must change the outcome."""
    cells = np.full((16, 16), 0b001001, dtype=np.uint8)
    a, b = gk.evolve(cells, 1, 1), gk.evolve(cells, 2, 1)
    assert not np.array_equal(a, b)
    assert set(np.unique(gk.evolve(np.full((3, 3), 0b001001, dtype=np.uint8), 1, 0))) == {0b001001}
    assert gk.totals(a) == gk.totals(cells)


def test_stress_series_matches_numpy():
    rng = np.random.default_rng(5)
    cells = random_cells(rng, 12, 10, 0.3)
    s = gk.stress_series(cells, 77, 25)
    assert s.shape == (26, 2)
    state = cells.copy()
    for t in range(26):
        n = [int(((state >> i) & 1).sum()) for i in range(6)]
        assert s[t, 0] == n[1] + n[4] - n[2] - n[5]
        assert s[t, 1] == 2 * (n[0] + n[3]) - n[1] - n[2] - n[4] - n[5]
        state, _ = fast.step(state, prf_bits(77, t, 10, 12))


def test_stress_weights_are_the_cartesian_shear_stresses():
    from simtheory.fhp_obs import CVEC
    w1 = [0, 1, -1, 0, 1, -1]
    w2 = [2, -1, -1, 2, -1, -1]
    for i, (cx, cy) in enumerate(CVEC):
        assert math.isclose(cx * cy, math.sqrt(3) / 4 * w1[i], abs_tol=1e-12)
        assert math.isclose((cx * cx - cy * cy) / 2, w2[i] / 4, abs_tol=1e-12)


def test_mode_series_matches_numpy():
    rng = np.random.default_rng(6)
    cells = random_cells(rng, 9, 11, 0.4)
    proj = rng.normal(size=6)
    weight = rng.normal(size=(9, 11)) + 1j * rng.normal(size=(9, 11))
    z = gk.mode_series(cells, 3, 10, proj, weight)
    state = cells.copy()
    for t in range(11):
        ref = sum(((state >> i) & 1) * proj[i] for i in range(6)) * weight
        assert abs(z[t] - ref.sum()) < 1e-9
        state, _ = fast.step(state, prf_bits(3, t, 11, 9))


def test_kernel_rejects_obstacles_and_bad_arguments():
    import subprocess
    bad = np.full((4, 4), lg.OBSTACLE, dtype=np.uint8)
    with pytest.raises(ValueError):
        gk.evolve(bad, 1, 1)
    direct = subprocess.run([str(gk.kernel()), "4", "4", "1", "1", "state"], input=bad.tobytes(), capture_output=True)
    assert direct.returncode == 2 and b"obstacles" in direct.stderr
    with pytest.raises(subprocess.CalledProcessError):
        gk.evolve(np.zeros((2, 2), dtype=np.uint8), 1, 1)


def test_equilibrium_start_has_exact_count_and_zero_momentum():
    for seed_i, L in ((1, 16), (2, 32), (3, 33)):
        cells = gk.equilibrium(seed_i.to_bytes(32, "little"), L)
        assert gk.totals(cells) == (round(1.5 * L * L), 0, 0)
        assert int(cells.max()) < 64
        after = gk.evolve(cells, 9, 50)
        assert gk.totals(after) == gk.totals(cells)
    assert np.array_equal(gk.equilibrium(b"\x01" * 32, 16), gk.equilibrium(b"\x01" * 32, 16))


def test_acf_is_unbiased_and_exact_on_a_small_series():
    x = np.array([1.0, -2.0, 3.0, 0.5, -1.5])
    got = gk.acf(x, 3)
    for lag in range(4):
        want = sum(x[i] * x[i + lag] for i in range(len(x) - lag)) / (len(x) - lag)
        assert math.isclose(got[lag], want, abs_tol=1e-12)


def test_tail_fit_recovers_a_planted_tail():
    t = np.arange(600, dtype=float)
    t[0] = 1.0
    c = 0.004 / t
    assert math.isclose(gk.fit_tail(c), 0.004, rel_tol=1e-12)
    assert math.isclose(gk.fit_tail(c, (64, 256)), 0.004, rel_tol=1e-12)
    assert math.isclose(gk.fit_tail(c, step=2, start=33), 0.004, rel_tol=1e-12)


def test_normalisation_time_zero_and_boltzmann_sum():
    """c(0) = 1/4 exactly in equilibrium (hence the -1/8 propagation term); the Boltzmann geometric sum is nu0."""
    lam = 3 * gk.D * (1 - gk.D) ** 3
    assert math.isclose(0.25 / lam - 1 / 8, gk.NU0, rel_tol=1e-12)
    r = gk.gk_run((5, 48, 4000, 100))
    c0 = (r["c_xy"][0] + r["c_n"][0]) / 2
    assert abs(c0 - 0.25) < 0.02


def test_t_quantiles_and_welch():
    assert gk.t975(7) == 2.365
    assert abs(gk.t975(11) - 2.201) < 0.003
    assert abs(gk.t975(31) - 2.040) < 0.001
    assert abs(gk.t975(1e9) - 1.960) < 0.001
    with pytest.raises(ValueError):
        gk.t975(0.5)
    d, h = gk.welch(1.0, 0.1, 32, 0.8, 0.1, 32)
    assert math.isclose(d, 0.2) and abs(h - gk.t975(62) * math.hypot(0.1, 0.1)) < 1e-12


def test_analysis_verdicts_on_synthetic_rows():
    """Planted tail A = 0.004 and planted slope b = 0.008: the analysis must report AGREE; b = 0.03: DISAGREE."""
    rng = np.random.default_rng(0)
    t = np.arange(gk.MAXLAG + 1, dtype=float)
    t[0] = 1.0
    base = 0.004 / t
    base[:17] = 0.25 * 0.6836 ** np.arange(17)
    rows = [{"part": "gk", "seed": s, "L": gk.GK_L, "T": 10,
             "c_xy": (base * (1 + 0.01 * rng.normal())).tolist(), "c_n": (base * (1 + 0.01 * rng.normal())).tolist()}
            for s in range(8)]

    def shear(b):
        return [{"part": "shear", "seed": s, "L": gk.SHEAR_L, "dir": d, "m": m,
                 "nu": 0.6878 + b * math.log(4 / m) + 0.0003 * rng.normal()}
                for s in range(8) for d in gk.DIRS for m in gk.SHEAR_MODES]

    lines = gk.analyse(rows + shear(0.008))
    assert any("G0 (normalisation): PASS" in x for x in lines)
    assert any("G1" in x and "PASS" in x for x in lines)
    verdict = next(x for x in gk.analyse(rows + shear(0.008)) if x.startswith("P:"))
    assert verdict.endswith("AGREE") and "DISAGREE" not in verdict
    far = next(x for x in gk.analyse(rows + shear(0.04)) if x.startswith("P:"))
    assert "->  DISAGREE" in far and "UNCALIBRATED" in far  # a slope that large also breaks the calibration K


def test_review_fixes_input_validation_and_edge_cases():
    """ChatGPT review of PR 32: P2-32-06 (64-bit stress sums), P2-32-07 (strict inputs), P2-32-08 (edge cases)."""
    import subprocess
    full = np.full((4, 4), 0b001001, dtype=np.uint8)
    assert gk.stress_series(full, 1, 0).dtype == np.int64
    assert gk.stress_series(full, 1, 0)[0].tolist() == [0, 64]
    with pytest.raises(ValueError):
        gk.evolve(np.full((4, 4), 256, dtype=np.int64), 1, 1)  # would wrap to 0 as uint8
    with pytest.raises(ValueError):
        gk.evolve(full.astype(float), 1, 1)
    with pytest.raises(ValueError):
        gk.evolve(full, -1, 1)
    with pytest.raises(ValueError):
        gk.mode_series(full, 1, 1, np.zeros(5), np.zeros((4, 4), dtype=complex))
    for bad in (["4x", "4", "1", "1", "state"], ["4", "4", "-1", "1", "state"], ["4", "4", "1", "", "state"],
                ["4", "4", "99999999999999999999999", "1", "state"], ["4", "4", "1", "1", "nope"]):
        assert subprocess.run([str(gk.kernel()), *bad], input=full.tobytes(), capture_output=True).returncode == 2
    assert subprocess.run([str(gk.kernel()), "4", "4", "1", "1", "state"], input=full.tobytes() + b"x",
                          capture_output=True).returncode == 2
    with pytest.raises(ValueError):
        gk.welch(1.0, 0.0, 5, 1.0, 0.0, 5)
    with pytest.raises(ValueError):
        gk.mean_ci([1.0])
    with pytest.raises(ValueError):
        gk.mean_ci([1.0, float("nan")])
    with pytest.raises(ValueError):
        gk.acf(np.ones(4), 4)
    with pytest.raises(ValueError):
        gk.fit_tail(np.ones(100))
    with pytest.raises(ValueError):
        gk.fit_tail(np.ones(600), (0, 64))


def test_official_analysis_rejects_incomplete_duplicated_or_foreign_records():
    with pytest.raises(ValueError):
        gk.check_records([])
    import fhp_green_kubo_followup as fu
    rows = [{"part": "shear", "seed": s, "L": fu.L, "dir": d, "m": fu.M, "nu": 0.70 + 0.001 * (s % 5), "end": 9}
            for s in fu.SEEDS for d in gk.DIRS]
    assert fu.analyse(rows)[2].startswith("verdict:")
    for bad in (rows[:-1], rows + rows[:1], [dict(rows[0], L=512)] + rows[1:], [dict(rows[0], nu=float("nan"))] + rows[1:]):
        with pytest.raises(ValueError):
            fu.analyse(bad)


def test_controls_reduce_to_the_registered_method_and_validate_records():
    import fhp_green_kubo_controls as ct
    import fhp_green_kubo_followup as fu
    seed = (7).to_bytes(32, "little")
    assert np.array_equal(ct.amplitude(seed, 32, "q", 1, +1, gk.U0), gk.shear_amplitude(seed, 32, "q", 1, +1))
    r = ct.run(("c1", 7, 32, "r", 1, 0.06))
    assert set(r) >= {"nu", "nonpositive", "hit_cap"} and r["u0"] == 0.06
    assert len(ct.jobs_for("c1")) == (64 + 128) * 3 and len(ct.jobs_for("c2")) == 48
    rng = np.random.default_rng(3)
    c1 = [{"part": p, "seed": s, "L": L, "dir": d, "m": m, "u0": u, "nu": 0.689 + 0.01 * rng.normal(), "end": 5,
           "nonpositive": 0, "hit_cap": False} for p, s, L, d, m, u in ct.jobs_for("c1")]
    assert any("NO AMPLITUDE EFFECT DETECTED" in x for x in ct.analyse_c1(c1))
    with pytest.raises(ValueError):
        ct.analyse_c1(c1[1:])
    c2 = [{"part": p, "seed": s, "L": L, "dir": d, "m": m, "u0": u, "nu": 0.706 + 0.002 * rng.normal(), "end": 5,
           "nonpositive": 0, "hit_cap": False} for p, s, L, d, m, u in ct.jobs_for("c2")]
    f = [{"part": "shear", "seed": s, "L": fu.L, "dir": d, "m": fu.M, "nu": 0.711 + 0.002 * rng.normal(), "end": 9}
         for s in fu.SEEDS for d in gk.DIRS]
    lines = ct.analyse_c2(c2, f)
    assert "NO BOX EFFECT DETECTED" in lines[1] and "- forecast MIX +0.0050: compatible" in lines
    with pytest.raises(ValueError):
        ct.analyse_c2(c2, f[1:])


def test_staggered_momenta_are_exact_invariants_on_even_boxes():
    """Zanetti's three extra conserved quantities of FHP (review P1-32-02): exact, tick by tick, for the ledger's
    collision rule; each uses the momentum component perpendicular to one lattice axis."""
    from simtheory.fhp_obs import CVEC
    for (alpha, beta), weights in gk.STAGGERED:
        axis = next(i for i in range(3) if weights[i] == 0)
        ax, ay = CVEC[axis]
        for i, (cx, cy) in enumerate(CVEC):
            hop = (alpha * lg.OFFSETS[i][0] + beta * lg.OFFSETS[i][1]) % 2
            assert hop == (0 if weights[i] == 0 else 1)  # the phase flips exactly for the channels that carry weight
            assert math.isclose(abs(weights[i]) * math.sqrt(3) / 2, abs(cx * ay - cy * ax), abs_tol=1e-12)
        assert sum(weights) == 0 and weights[axis] == weights[axis + 3] == 0
    rng = np.random.default_rng(11)
    cells = random_cells(rng, 12, 16, 0.3)
    g0 = gk.staggered_momenta(cells, 0)
    assert any(g0)
    state = cells
    for t in range(1, 40):
        state = gk.evolve(state, 5, 1) if t == 1 else fast.step(state, prf_bits(5, t - 1, 16, 12))[0]
        assert gk.staggered_momenta(state, t) == g0
    odd = random_cells(rng, 9, 9, 0.3)  # odd box: the checkerboard does not close, not conserved in general
    assert gk.staggered_momenta(fast.step(odd, prf_bits(5, 0, 9, 9))[0], 1) != gk.staggered_momenta(odd, 0)


def test_shear_stage_refuses_to_start_without_green_kubo_records(tmp_path, monkeypatch):
    """Codex review on PR 36: `shear` on a fresh checkout used to run every job and then fail in the analysis."""
    monkeypatch.setattr(gk, "PARTIAL", tmp_path / "none.partial.jsonl")
    for stage in ("shear", "analyse"):
        monkeypatch.setattr(sys, "argv", ["fhp_green_kubo.py", stage])
        with pytest.raises(SystemExit, match="run the gk stage first"):
            gk.main()
