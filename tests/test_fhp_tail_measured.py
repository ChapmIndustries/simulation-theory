"""The measured-input test of the stress tail (experiments/fhp_tail_measured.py): the static identity behind the
vertices, the estimators, and the registered analysis on synthetic data. No long runs and no stress kernels here."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_boltzmann_dispersion as bd  # noqa: E402
import fhp_green_kubo as gk  # noqa: E402
import fhp_staggered as st  # noqa: E402
from simtheory import fhp_tail_box as tb
import fhp_tail_box3 as t3  # noqa: E402
import fhp_tail_measured as fm  # noqa: E402


def test_measurement_seeds_are_fresh():
    used = set().union(*map(set, t3.USED_BEFORE), *map(set, t3.BOXES.values()))
    sets = [set(s) for s in fm.SEEDS.values()]
    assert all(not (s & used) for s in sets) and not (sets[0] & sets[1]) and not (sets[0] & sets[2])
    assert {L: len(s) for L, s in fm.SEEDS.items()} == {128: 64, 64: 64, 192: 32}
    assert all(len(s) % fm.GROUPS == 0 for s in fm.SEEDS.values())


def test_the_vertices_of_the_theory_are_the_exact_static_ones():
    """For a product measure <J_c B(k)> = N kappa_3 sum_i j_c,i b_i at every k. The theory writes the same number
    as (g / rho) chi^2 for momentum pairs and v chi_s^2 j_a,c for staggered pairs."""
    ev = fm.expected_vertex()
    assert ev[0] == pytest.approx(fm.G_VERTEX / fm.RHO * fm.CHI ** 2, rel=1e-12)
    assert ev[1] == pytest.approx(fm.G_VERTEX / fm.RHO * fm.CHI ** 2, rel=1e-12)
    for c in range(2):
        for a in range(3):
            assert ev[2 + 3 * c + a] == pytest.approx(fm.V_VERTEX * fm.CHI_S ** 2 * tb.J_AXIS[a][c], abs=1e-6)
    # and by brute force: the third cumulant over all 64 cell states of a product measure
    d = fm.D
    s = np.arange(64)
    prob = np.prod([np.where((s >> i) & 1, d, 1 - d) for i in range(6)], axis=0)
    px, py, jxy = fm.T_P[0].astype(float), fm.T_P[1].astype(float), fm.T_J[0].astype(float)
    assert float(prob @ (jxy * px * py)) == pytest.approx(ev[0], rel=1e-6)   # all three have zero mean
    assert float(prob @ px) == pytest.approx(0, abs=1e-7) and float(prob @ jxy) == pytest.approx(0, abs=1e-7)


def test_half_plane_holds_one_of_each_pair():
    for L in (16, 64):
        rows, cols, ks = fm.half_plane(L)
        kk = (tb.box_vectors(L)[1:] ** 2).sum(axis=1)
        assert 2 * len(rows) == int((kk <= fm.KMAX ** 2).sum())
        assert len({(int(r), int(c)) for r, c in zip(rows, cols)}) == len(rows)


def test_correlate_equals_the_direct_sum():
    rng = np.random.default_rng(3)
    x = (rng.normal(size=(200, 5)) + 1j * rng.normal(size=(200, 5))).astype(np.complex64)
    y = (rng.normal(size=(200, 5)) + 1j * rng.normal(size=(200, 5))).astype(np.complex64)
    got = fm.correlate(x, y, 7)
    for lag in (0, 3, 7):
        want = (x[lag:] * y[:200 - lag].conj()).sum(axis=0) / (200 - lag)
        assert np.allclose(got[:, lag], want, atol=1e-4)


def test_pair_estimate_has_no_noise_bias():
    rng = np.random.default_rng(4)
    truth = np.full((1, 50, 3), 0.2)
    est = []
    for _ in range(200):
        g = truth + rng.normal(0, 1.0, size=(8, 50, 3))
        est.append(fm._pair(g, g).mean())
    est = np.array(est)
    assert abs(est.mean() - 50 * 0.04) < 4 * est.std() / math.sqrt(len(est))      # plain squaring would give 2 + 50 / 8


def _boltzmann_groups(L: int, maxlag: int) -> np.ndarray:
    """Exact linearised-Boltzmann propagators at the half-plane wave vectors, as eight identical groups."""
    rows, cols, ks = fm.half_plane(L)
    cv, jac = np.array(fm.CVEC), bd.jacobian(fm.D)
    g = np.zeros((7, len(ks), maxlag + 1), dtype=complex)
    for n, k in enumerate(ks):
        phase = np.exp(-1j * (cv @ k))
        m = np.diag(phase) @ jac
        x = cv.astype(complex)
        ys = [np.array(gk.STAGGERED[a][1], dtype=complex) for a in range(3)]
        ms = [np.diag(np.exp(-1j * st.staggered_k(a)) * phase) @ jac for a in range(3)]
        for t in range(maxlag + 1):
            gm = cv.T @ x / 3
            g[0, n, t], g[1, n, t], g[2, n, t], g[3, n, t] = gm[0, 0], gm[1, 1], gm[0, 1], gm[1, 0]
            for a in range(3):
                g[4 + a, n, t] = ys[a] @ np.array(gk.STAGGERED[a][1]) / 4
                ys[a] = ms[a] @ ys[a]
            x = m @ x
    return np.repeat(g[None], 8, axis=0)


def test_template_formula_reproduces_the_full_boltzmann_prediction():
    """Fed exact Boltzmann propagators, the measured-input formula must give fhp_tail_box.prediction_full."""
    L, maxlag = 16, 24
    got = fm.template_from_groups(_boltzmann_groups(L, maxlag), L)
    want = tb.prediction_full(L, maxlag=maxlag)
    assert np.allclose(got, want, rtol=1e-9, atol=1e-15)
    parts = fm.template_from_groups(_boltzmann_groups(L, maxlag), L, "ord") + fm.template_from_groups(
        _boltzmann_groups(L, maxlag), L, "stag")
    assert np.allclose(parts, got, rtol=1e-12)


def test_a_short_measurement_has_the_exact_equal_time_values():
    r = fm.measure_seed(64, 99002, ticks=400, maxlag=8, burn=50)
    g = r["g"]
    assert g.shape == (7, len(fm.half_plane(64)[0]), 9)
    assert g[0, :, 0].real.mean() / fm.CHI == pytest.approx(1, abs=0.05)
    assert g[1, :, 0].real.mean() / fm.CHI == pytest.approx(1, abs=0.05)
    assert g[4:, :, 0].real.mean() / fm.CHI_S == pytest.approx(1, abs=0.05)
    assert abs(g[2, :, 0].mean()) / fm.CHI < 0.05
    assert r["stat"].shape == (2, 8, 2) and r["stat"][:, :, 1].min() > 0


def _fake_mt(rng, scale=1.0, noise=0.0):
    t = np.arange(513, dtype=float)
    mt, reg = {}, {}
    for L, tau in ((64, 60.0), (128, 150.0), (192, 260.0)):
        p = 2e-5 * np.exp(-t / tau)
        reg[f"pred_{L}"], reg[f"ord_{L}"], reg[f"stag_{L}"] = p, 0.7 * p, 0.3 * p
        jack = scale * p[None] * (1 + noise * rng.normal(size=(fm.GROUPS, 1)))
        n_modes = len(fm.half_plane(L)[0])
        groups = np.ones((fm.GROUPS, 7, n_modes, 2), dtype=complex)
        groups[:, 2:4] = 0
        ratios = np.tile(fm.expected_vertex(), (len(fm.SEEDS[L]), 2, 1)) * (1 + 0.01 * rng.normal(size=(len(fm.SEEDS[L]), 2, 8)))
        mt[L] = {"full": scale * p, "jack": jack, "ord": 0.7 * scale * p, "stag": 0.3 * scale * p,
                 "outer": 0.005 * scale * p, "groups": groups, "ratios": ratios}
    return mt, reg


def _kernels(rng, reg, amp, n=3000, noise=2e-6):
    return {L: amp * reg[f"pred_{L}"][None, :] + rng.normal(0, noise, size=(n, 513)) for L in (64, 128, 192)}


def test_registered_analysis_on_synthetic_data():
    rng = np.random.default_rng(11)
    # the data follow 0.7 of the registered template; the measured inputs give a template 0.7 as large: O1
    mt, reg = _fake_mt(rng, scale=0.7)
    c = _kernels(rng, reg, 0.7)
    fm.PUBLISHED.update({k: (round(r, 3), round(h, 3)) for k, (r, h) in (
        (n, t3.difference(c[b], c[s_], reg[f"pred_{b}"] - reg[f"pred_{s_}"])) for n, (b, s_) in t3.PAIRS.items())})
    lines, res = fm.analyse(c, mt, c, reg)
    assert res["V1"] and res["V2"] and res["V3"] and res["K0"] and res["V4"][1]
    assert res["overall_amended"].startswith("O1") and not res["MA"]["null"][2]
    assert res["MA"]["verdict"] == "SEEN" and res["overall"].startswith("O1")
    assert res["size_MA"][0] == pytest.approx(0.7) and res["size_MA"][1] == pytest.approx(1)
    assert any("first test's kernels" in x for x in lines)
    # the measured inputs equal the registered ones: the shortfall stays, O2
    mt, reg = _fake_mt(rng, scale=1.0)
    lines, res = fm.analyse(c, mt, None, reg)
    assert res["MA"]["verdict"] == "MISMATCH" and res["overall"].startswith("O2")
    assert res["MA"]["R"] == pytest.approx(0.7, abs=0.1)
    assert res["overall_amended"].startswith("O2: the discrepancy persists") and res["MA"]["null"][2]
    assert res["MA"]["C2t"][3] and res["MA"]["C3t"][2]
    # a noisy template widens the interval and fails V3
    mt, reg = _fake_mt(rng, scale=1.0, noise=0.5)
    lines, res = fm.analyse(c, mt, None, reg)
    assert not res["V3"] and res["overall"].startswith("no conclusion")
    assert res["MA"]["half"] > res["MA"]["half_data"]


def test_validity_gates_and_overall_wording():
    rng = np.random.default_rng(12)
    mt, reg = _fake_mt(rng)
    mt[64]["groups"] = mt[64]["groups"] * 1.03
    lines, v1, v2 = fm.validity(mt)
    assert not v1 and v2 and lines[-1].startswith("[")
    mt, reg = _fake_mt(rng)
    for L in mt:
        mt[L]["ratios"] = mt[L]["ratios"] * 0.9
    assert fm.validity(mt)[1:] == (True, False)
    assert fm.overall_line(True, "SEEN", 0.95, True, False) == "no conclusion: primary agrees, three-box pattern does not"
    assert fm.overall_line(True, "SEEN (UNDERPOWERED)", 0.95, True, True).startswith("no conclusion")
    assert fm.overall_line(True, "MISMATCH", 1.4, True, True).startswith("no conclusion")
    assert fm.overall_line(True, "MISMATCH", 0.7, False, True).startswith("no conclusion")
    assert fm.overall_line(False, "SEEN", 1.0, True, True).startswith("no conclusion")


def test_amendment_1_gates_and_wording():
    rng = np.random.default_rng(13)
    mt, reg = _fake_mt(rng, scale=1.0)
    c = _kernels(rng, reg, 1.0, n=20000, noise=1e-6)            # tight data: the interval fits inside [0.70, 1.30]
    fm.PUBLISHED.update({k: (round(r, 3), round(h, 3)) for k, (r, h) in (
        (n, t3.difference(c[b], c[s_], reg[f"pred_{b}"] - reg[f"pred_{s_}"])) for n, (b, s_) in t3.PAIRS.items())})
    lines, res = fm.analyse(c, mt, None, reg)
    assert res["overall_amended"].startswith("O1a")
    mt[128]["outer"] = 0.2 * mt[128]["full"]                    # the outer shell matters: cutoff not shown harmless
    assert fm.analyse(c, mt, None, reg)[1]["overall_amended"].startswith("no conclusion (a gate failed)")
    mt, reg2 = _fake_mt(rng, scale=1.0)
    fm.PUBLISHED["PA"] = (0.123, 0.456)                         # the kernel file is not the published one
    assert not fm.analyse(c, mt, None, reg)[1]["K0"]
    assert fm.v2_amended(1.02, 0.05, 0.9, 0.2) == ("PASS", "PASS")
    assert fm.v2_amended(1.02, 0.30, 0.6, 0.2) == ("NOT VERIFIED BY MEASUREMENT", "FAIL")
    assert fm.overall_amended(True, ["x"], "SEEN", 0.9, 0.3, True, True, True).startswith("no conclusion (the interval")
    assert fm.overall_amended(True, ["x"], "SEEN", 0.9, 0.3, True, True, False).endswith("[x]")
    assert fm.overall_amended(True, [], "SEEN", 0.9, 0.3, True, True, False).startswith("O1b")
    assert fm.overall_amended(True, [], "SEEN", 1.0, 0.25, True, True, False).startswith("O1a")
    assert fm.overall_amended(True, [], "SEEN", 1.0, 0.25, True, False, False).startswith("no conclusion: primary agrees")
    assert fm.overall_amended(True, [], "MISMATCH", 0.6, 0.3, True, True, True).startswith("O2")


def test_noise_unbiased_products_with_complex_correlated_propagators_and_cancelling_boxes():
    """MEAS-06: complex propagators with correlated noise between components; two boxes that nearly cancel."""
    rng = np.random.default_rng(14)
    truth = _boltzmann_groups(16, 12)[:1]
    est = []
    for _ in range(60):
        common = rng.normal(0, 0.05, size=(8, 1) + truth.shape[2:]) * (1 + 1j)   # shared by all seven components
        est.append(fm.template_from_groups(truth + common + rng.normal(0, 0.05, size=(8,) + truth.shape[1:]), 16))
    est = np.array(est)
    want = fm.template_from_groups(np.repeat(truth, 8, axis=0), 16)
    assert np.all(abs(est.mean(axis=0) - want)[1:] < 5 * est.std(axis=0)[1:] / math.sqrt(len(est)) + 1e-12)
    m = np.zeros(513)
    with pytest.raises(ValueError):
        t3.amps(np.ones((4, 513)), m, t3.W)                      # a vanishing difference template is an error, not a ratio
