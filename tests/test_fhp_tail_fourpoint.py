"""The four-point test of the stress tail (experiments/fhp_tail_fourpoint.py): seeds, coefficients, estimators and
the registered analysis on synthetic Gaussian series. No registered seed is run here."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from simtheory import fhp_tail_box as tb
import fhp_tail_box3 as t3  # noqa: E402
import fhp_tail_fourpoint as fp  # noqa: E402
import fhp_tail_measured as fm  # noqa: E402


def test_seeds_are_fresh():
    used = set().union(*map(set, t3.USED_BEFORE), *map(set, t3.BOXES.values()), *map(set, fm.SEEDS.values()))
    sets = [set(s) for s in fp.SEEDS.values()]
    assert all(not (s & used) for s in sets) and not (sets[0] & sets[1])
    assert all(len(s) == 256 and len(s) % fp.GROUPS == 0 for s in fp.SEEDS.values())


def test_projection_coefficients_are_the_static_regression():
    """a = <J B> / <B^2> with <J B> = N kappa_3 w and the Gaussian <B^2> = (N chi)^2 / 2; staggered likewise with
    <(|theta|^2 - N chi_s)^2> = (N chi_s)^2. Then <Q Q> / (N chi) at lag 0 is W(0): n modes times the prefactors."""
    L, n = 64, 64 * 64
    cj, cq = fp.coefficients(L)
    ev = fm.expected_vertex()
    assert cq[0, 2] == pytest.approx(n * ev[0] / ((n * fm.CHI) ** 2 / 2))
    assert cq[1, 3] == pytest.approx(n * ev[1] / ((n * fm.CHI) ** 2 / 2))
    assert cq[1, 4] == pytest.approx(n * ev[5] / (n * fm.CHI_S) ** 2)
    assert cj[0, 0] ** 2 == pytest.approx(3 / 16) and cj[1, 1] ** 2 == pytest.approx(1 / 16)
    pre_o = fm.G_VERTEX ** 2 * fm.CHI / fm.RHO ** 2 / n
    pre_s = fm.V_VERTEX ** 2 * fm.CHI_S ** 2 / (2 * fm.CHI) / n
    for c in range(2):
        var_ord = cq[c, 2 + c] ** 2 * (n * fm.CHI) ** 2 / 2 / (n * fm.CHI)          # per retained wave vector
        assert var_ord == pytest.approx(2 * pre_o, rel=1e-9)
        for a in range(3):
            var_stag = cq[c, 4 + a] ** 2 * (n * fm.CHI_S) ** 2 / (n * fm.CHI)
            assert var_stag == pytest.approx(2 * pre_s * tb.J_AXIS[a][c] ** 2, rel=1e-5, abs=1e-12)


def test_per_stress_templates_average_to_the_template():
    rng = np.random.default_rng(5)
    g = rng.normal(size=(6, 7, 9, 20)) + 1j * rng.normal(size=(6, 7, 9, 20))
    assert fp.per_stress_w(g, 64).mean(axis=0) == pytest.approx(fm.template_from_groups(g, 64), rel=1e-6)


def _acc(s: np.ndarray, maxlag: int) -> np.ndarray:
    n = len(s)
    f = np.fft.rfft(s, n=1 << (n + maxlag).bit_length(), axis=0)
    full = np.fft.irfft(f[:, :, None] * f[:, None, :].conj(), axis=0)[:maxlag + 1]      # sum_t s_i(t + l) s_j(t)
    return np.moveaxis(full, 0, -1)


def _synthetic(tmp: Path, L: int, n_slow: int, n_fast: int, seed0: int, ticks: int, shrink: float = 1.0,
               kappa: float = 0.0, copy: bool = False) -> tuple[int, ...]:
    """Raw files for GROUPS seeds. Independent complex Gaussian AR(1) modes (slow: 80 ticks, fast: 8 ticks), so the
    four-point function factorises exactly; stress = Q + white noise. Planted failures:
      shrink: scales the stress's Q part (a wrong STATIC vertex; G3 must catch it);
      kappa:  J = Q + R with R = kappa (Q_fast n_slow / n_fast - Q_slow): uncorrelated with Q at equal time,
              anticorrelated at long lags (step 2 fails dynamically, lag-zero gates pass);
      copy:   slow mode 1 is slow mode 0 delayed by 100 ticks and rotated by 90 degrees (p_x' = -p_y, p_y' = p_x),
              so both of its ordinary bilinears are minus the delayed ones: its own propagators are unchanged, the
              equal-time statistics change by under 1%, and <Q Q> gets a negative part near lag 100 (step 3 fails)."""
    rng = np.random.default_rng(seed0)
    n, m, delay = L * L, n_slow + n_fast, 100
    rho = np.exp(-1 / np.array([80.0] * n_slow + [8.0] * n_fast))
    cj, cq = fp.coefficients(L)
    seeds = tuple(range(seed0, seed0 + fp.GROUPS))
    var = np.array([fm.CHI, fm.CHI, fm.CHI_S, fm.CHI_S, fm.CHI_S])[:, None] * n
    total = ticks + 1 + delay
    z = (rng.normal(size=(total, len(seeds), 5, m)) + 1j * rng.normal(size=(total, len(seeds), 5, m))) * np.sqrt(var / 2)
    x = np.empty_like(z)
    x[0] = z[0]
    for t in range(1, total):
        x[t] = rho * x[t - 1] + np.sqrt(1 - rho ** 2) * z[t]
    if copy:
        x[delay:, :, 0, 1], x[delay:, :, 1, 1] = -x[:-delay, :, 1, 0], x[:-delay, :, 0, 0]
    x = x[delay:]
    pairs = ticks + 1 - np.arange(fp.MAXLAG + 1)
    for i, sd in enumerate(seeds):
        xs = x[:, i]
        b = np.stack([(xs[:, 0] * xs[:, 1].conj()).real, (abs(xs[:, 0]) ** 2 - abs(xs[:, 1]) ** 2) / 2]
                     + [abs(xs[:, 2 + a]) ** 2 - n * fm.CHI_S for a in range(3)], axis=1)        # (ticks + 1, 5, m)
        s = np.zeros((ticks + 1, 7))
        s[:, 2:] = b.sum(axis=2)
        for c in range(2):
            q = s @ cq[c]
            q_slow = b[:, :, :n_slow].sum(axis=2) @ cq[c, 2:]
            r = kappa * ((q - q_slow) * n_slow / max(n_fast, 1) - q_slow)
            s[:, c] = (shrink * q + r + rng.normal(size=ticks + 1) * 5 * q.std()) / cj[c, c]
        g = np.stack([fm.correlate(xs[:, a], xs[:, a] if a == bb else xs[:, bb], fp.MAXLAG) for a, bb in fm.PAIRS7])
        np.savez(tmp / f"q_{L}_{sd}_{ticks}.npz", acc=_acc(s, fp.MAXLAG), ssum=s.sum(axis=0), g=g * pairs,
                 gcount=pairs.astype(float), final=np.array([n / 4] * 6), ticks=np.array(ticks), synthetic=np.array(1))
    return seeds


TICKS = 30_000


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory):
    """Big box: 12 slow and 6 fast modes; small box: 2 slow and 6 fast (so the difference is mostly the big box)."""
    tmp = tmp_path_factory.mktemp("fourpoint")
    out = {}
    cases = {"gauss": {}, "shrunk": {"shrink": 0.6}, "dynamic": {"kappa": 0.6}, "copy": {"copy": True},
             "both": {"kappa": 0.6, "copy": True}}
    small = fp.load_groups(64, _synthetic(tmp, 64, 2, 6, 564, TICKS), TICKS, tmp)
    for name, kw in cases.items():
        d = tmp / name
        d.mkdir()
        out[name] = {128: fp.load_groups(128, _synthetic(d, 128, 12, 6, 628, TICKS, **kw), TICKS, d), 64: small}
    return out


def test_gaussian_modes_pass_every_step(synthetic):
    data = synthetic["gauss"]
    for L in data:
        e = fp.estimate(data[L])
        assert e["qq"][0] / e["w"][0] == pytest.approx(1, abs=0.04)       # absolute normalisation of Q against W
        assert e["jq"][0] / e["w"][0] == pytest.approx(1, abs=0.08)
        assert max(abs(v) for part in ("ord", "stag") for v in e["static"][part]) < 0.1
    r, h = fp.single(data[128], "qq")
    assert abs(r - 1) <= 1.5 * h and h < 0.15
    r, h = fp.single(data[128], "jq")
    assert abs(r - 1) <= 1.5 * h
    lines, res = fp.analyse(data)
    assert any(line.startswith("D3") for line in lines) and any(line.startswith("G3") for line in lines)
    assert abs(res["D3"][0] - 1) <= 1.5 * res["D3"][1]
    e = fp.residuals(data[128], data[64])
    assert all(abs(e[k][0]) <= 1.5 * e[k][1] for k in ("E3", "E2"))
    al, ares = fp.amendment_lines(data, None, None, True)
    assert ares["overall"].startswith(("N:", "undecided")) and ares["bands"]["E3"]["p"] > 0.01
    assert not fp.overall_amended(e["E3"], e["E2"], True).startswith(("F:", "P:", "X:"))


def test_a_wrong_static_vertex_is_caught_by_the_lag_zero_gate(synthetic):
    data = synthetic["shrunk"]
    res = fp.analyse(data)[1]
    assert not res["gates_pass"] and abs(res["gates_128"]["jq0"][0] - 0.6) < 0.08
    r, h = fp.single(data[128], "qq")
    assert abs(r - 1) <= 1.5 * h


def test_a_dynamic_projection_failure_reads_P_with_lag_zero_gates_passing(synthetic):
    """Amendment 1, A8: J = Q + R, R orthogonal to Q at equal time, anticorrelated with it at long lags."""
    data = synthetic["dynamic"]
    e0 = fp.estimate(data[128])
    assert e0["jq"][0] / e0["w"][0] == pytest.approx(1, abs=0.08)         # G3 passes
    e = fp.residuals(data[128], data[64])
    expected = -0.6 * 12 / (12 - 2 * 4)       # 12 slow modes lose 0.6; the small box's 2 slow modes weigh 4 each
    assert fp.read0(*e["E2"]) == "DEFICIT" and abs(e["E2"][0] - expected) <= 1.5 * e["E2"][1]
    sr = fp.single_residuals(data[128])
    assert abs(sr["E2"][0] + 0.6) <= 1.5 * sr["E2"][1] and abs(sr["E3"][0]) <= 1.5 * sr["E3"][1]
    assert abs(e["E3"][0]) <= 1.5 * e["E3"][1]
    assert fp.overall_amended((0.0, 0.05), e["E2"], True).startswith("P:")


def test_a_four_point_failure_reads_F_with_lag_zero_gates_passing(synthetic):
    data = synthetic["copy"]
    e0 = fp.estimate(data[128])
    assert e0["qq"][0] / e0["w"][0] == pytest.approx(1, abs=0.04)         # equal-time statistics still Gaussian
    e = fp.residuals(data[128], data[64])
    assert fp.read0(*e["E3"]) == "DEFICIT"
    assert abs(e["E2"][0]) <= 2 * e["E2"][1]                              # the stress still follows Q
    line = fp.amendment_lines(data, None, None, True)[1]["overall"]
    assert line.startswith("F:") and "also contributes" not in line.split(";")[1]
    b = fp.band_residuals(data[128], data[64])
    assert b["E3"]["bands"][0] < 0 and b["E3"]["bands"][1] < 0 and b["E3"]["p"] < 0.5   # planted near lag 100


def test_both_failures_together_read_F_with_step_two_also(synthetic):
    data = synthetic["both"]
    e = fp.residuals(data[128], data[64])
    assert fp.read0(*e["E3"]) == "DEFICIT" and e["E2"][0] < 0
    line = fp.overall_amended(e["E3"], e["E2"], True)
    assert line.startswith("F:") and ("also contributes" in line) == (fp.read0(*e["E2"]) in ("DEFICIT", "EXCESS"))


def test_amended_rules():
    z, lo, hi, und = (0.0, 0.05), (-0.4, 0.1), (0.4, 0.1), (-0.05, 0.1)
    assert [fp.read0(*v) for v in (z, lo, hi, und)] == ["ZERO", "DEFICIT", "EXCESS", "UNDECIDED"]
    assert fp.overall_amended(z, z, True).startswith("N:") and "confirmed" not in fp.overall_amended(z, z, True)
    assert "N confirmed" in fp.overall_amended(z, z, True, e1=(-0.4, 0.3))
    assert "confirmed" not in fp.overall_amended(z, z, True, e1=(-0.2, 0.3))
    assert fp.overall_amended(lo, hi, True).startswith("F:") and "step (2) also contributes" in fp.overall_amended(lo, hi, True)
    assert "not resolved" in fp.overall_amended(lo, z, True)              # published shortfall, wide interval
    assert "quantitatively accounts" in fp.overall_amended(lo, z, True, u3=(0.02, 0.05))
    assert "magnitude differs" in fp.overall_amended(lo, z, True, u3=(0.5, 0.2))
    assert fp.overall_amended(z, lo, True).startswith("P:")
    assert fp.overall_amended(hi, z, True).startswith("X:") and fp.overall_amended(z, hi, True).startswith("X:")
    assert fp.overall_amended(und, z, True).startswith("undecided") and fp.overall_amended(z, und, True).startswith("undecided")
    assert fp.overall_amended(z, z, False).startswith("no conclusion")
    assert "band test rejects" in fp.overall_amended(z, z, True, band_p={"E3": 0.01, "E2": 0.5})
    odd = fp.overall_amended(z, z, True, singles={128: {"E3": lo, "E2": z}, 64: {"E3": z, "E2": z}})
    assert "single boxes read differently: E3 at L = 128 reads DEFICIT" in odd
    assert fp.hotelling_p(0.0) == pytest.approx(1.0) and fp.hotelling_p(5 * 3.259) == pytest.approx(0.05, abs=0.002)


def test_reading_and_overall_rules():
    assert fp.reading(1.0, 0.05) == "HOLDS" and fp.reading(0.7, 0.1) == "FAILS LOW"
    assert fp.reading(1.3, 0.1) == "FAILS HIGH" and fp.reading(0.95, 0.1) == "UNDECIDED"
    ok = (1.0, 0.05)
    assert fp.overall((0.65, 0.1), ok, ok, ok, True).startswith("F:")
    assert "of the size" in fp.overall((0.65, 0.1), ok, ok, ok, True) and "disagree" in fp.overall((0.65, 0.1), ok, ok, ok, True)
    assert "not of the size" in fp.overall((0.2, 0.05), ok, (0.2, 0.05), ok, True)
    assert fp.overall(ok, (0.6, 0.1), ok, (0.6, 0.1), True).startswith("P:")
    assert fp.overall(ok, ok, ok, ok, True).startswith("N:")
    assert fp.overall(ok, (0.95, 0.2), ok, ok, True) == "no conclusion on the box difference"
    assert fp.overall(ok, ok, ok, ok, False).startswith("no conclusion (a validity gate")
    assert math.isclose(fp.T15, 2.131)
