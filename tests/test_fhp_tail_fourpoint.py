"""The four-point test of the stress tail (experiments/fhp_tail_fourpoint.py): seeds, coefficients, estimators and
the registered analysis on synthetic Gaussian series. No registered seed is run here."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_tail_box as tb  # noqa: E402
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


def _synthetic(tmp: Path, L: int, n_modes: int, seed0: int, ticks: int, shrink: float = 1.0) -> tuple[int, ...]:
    """Raw files for GROUPS seeds: independent complex Gaussian AR(1) modes (so the four-point function factorises
    exactly), stress = Q + white noise. `shrink` scales the stress's Q part (a planted failure of step 2)."""
    rng = np.random.default_rng(seed0)
    n = L * L
    taus = rng.uniform(40, 200, size=(5, n_modes))
    rho = np.exp(-1 / taus)
    cj, cq = fp.coefficients(L)
    seeds = tuple(range(seed0, seed0 + fp.GROUPS))
    var = np.array([fm.CHI, fm.CHI, fm.CHI_S, fm.CHI_S, fm.CHI_S])[:, None] * n
    for sd in seeds:
        z = (rng.normal(size=(ticks + 1, 5, n_modes)) + 1j * rng.normal(size=(ticks + 1, 5, n_modes))) * np.sqrt(var / 2)
        x = np.empty_like(z)
        x[0] = z[0]
        for t in range(1, ticks + 1):
            x[t] = rho * x[t - 1] + np.sqrt(1 - rho ** 2) * z[t]
        s = np.zeros((ticks + 1, 7))
        s[:, 2] = (x[:, 0] * x[:, 1].conj()).real.sum(axis=1)
        s[:, 3] = ((abs(x[:, 0]) ** 2 - abs(x[:, 1]) ** 2) / 2).sum(axis=1)
        for a in range(3):
            s[:, 4 + a] = (abs(x[:, 2 + a]) ** 2 - n * fm.CHI_S).sum(axis=1)
        for c in range(2):
            q = s @ cq[c]
            s[:, c] = (shrink * q + rng.normal(size=ticks + 1) * 5 * q.std()) / cj[c, c]
        g = np.stack([fm.correlate(x[:, a], x[:, a] if a == b else x[:, b], fp.MAXLAG) for a, b in fm.PAIRS7])
        pairs = ticks + 1 - np.arange(fp.MAXLAG + 1)
        np.savez(tmp / f"q_{L}_{sd}_{ticks}.npz", acc=_acc(s, fp.MAXLAG), ssum=s.sum(axis=0), g=g * pairs,
                 gcount=pairs.astype(float), final=np.array([n / 4] * 6), ticks=np.array(ticks))
    return seeds


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("fourpoint")
    out = {}
    for name, shrink in (("gauss", 1.0), ("shrunk", 0.6)):
        d = tmp / name
        d.mkdir()
        out[name] = {L: fp.load_groups(L, _synthetic(d, L, m, 500 + L, 12_000, shrink), 12_000, d)
                     for L, m in ((128, 12), (64, 5))}
    return out


def test_gaussian_modes_pass_every_step(synthetic):
    data = synthetic["gauss"]
    for L in data:
        e = fp.estimate(data[L])
        assert e["qq"][0] / e["w"][0] == pytest.approx(1, abs=0.04)       # absolute normalisation of Q against W
        assert e["jq"][0] / e["w"][0] == pytest.approx(1, abs=0.08)
        r, h = fp.single(data[L], "qq")
        assert abs(r - 1) <= 1.5 * h and h < 0.3
        r, h = fp.single(data[L], "jq")
        assert abs(r - 1) <= 1.5 * h
    lines, res = fp.analyse(data)
    assert any(line.startswith("D3") for line in lines) and any(line.startswith("G3") for line in lines)
    assert all(abs(res[f"gates_{L}"]["qq0"][0] - 1) < 0.05 for L in data)   # (the 2% gate needs the real run's length)
    assert abs(res["D3"][0] - 1) <= 1.5 * res["D3"][1]


def test_a_planted_loss_in_the_stress_shows_in_jq_and_not_in_qq(synthetic):
    data = synthetic["shrunk"]
    e = fp.estimate(data[128])
    assert e["jq"][0] / e["w"][0] == pytest.approx(0.6, abs=0.08)
    r, h = fp.single(data[128], "jq")
    assert abs(r - 0.6) <= 1.5 * h
    r, h = fp.single(data[128], "qq")
    assert abs(r - 1) <= 1.5 * h
    res = fp.analyse(data)[1]
    assert not res["gates_pass"] and abs(res["gates_128"]["jq0"][0] - 0.6) < 0.08   # G3 catches a wrong static vertex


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
