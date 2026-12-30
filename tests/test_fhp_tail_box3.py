"""The registered re-test of the stress-tail box law (experiments/fhp_tail_box3.py): seeds, rule and analysis on
synthetic data (no long runs here)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from simtheory import fhp_tail_box as tb
import fhp_tail_box3 as t3  # noqa: E402


def test_seeds_are_fresh_and_counts_are_as_registered():
    used = set().union(*map(set, t3.USED_BEFORE))
    assert set(tb.BOXES[128]) | set(tb.BOXES[64]) | set(tb.PILOT[128]) | set(tb.PILOT[64]) == used
    sets = [set(s) for s in t3.BOXES.values()]
    assert all(not (s & used) for s in sets)
    assert not (sets[0] & sets[1]) and not (sets[0] & sets[2]) and not (sets[1] & sets[2])
    assert {L: len(s) for L, s in t3.BOXES.items()} == {128: 5800, 64: 9400, 192: 1500}
    assert t3.W == (64, 256) and t3.BANDS[0][0] == 64 and t3.BANDS[-1][1] == 256
    assert all(b[0] == a[1] + 1 for a, b in zip(t3.BANDS, t3.BANDS[1:]))


def test_chi2_survival_function_3_dof():
    assert t3.chi2_sf3(0) == 1.0
    assert t3.chi2_sf3(7.8147) == pytest.approx(0.05, abs=1e-4)
    assert t3.chi2_sf3(11.345) == pytest.approx(0.01, abs=1e-4)


def _fake(rng, pred, n, scale, extra=None, noise=2e-6):
    x = scale * pred[None, :] + rng.normal(0, noise, size=(n, len(pred)))
    if extra is not None:
        x = x + extra[None, :]
    return np.repeat(x[:, None, :], 2, axis=1)  # both stresses alike


def _templates():
    t = np.arange(513, dtype=float)
    tm = {}
    for L, tau in ((64, 60.0), (128, 150.0), (192, 260.0)):
        p = 2e-5 * np.exp(-t / tau)
        p[0] = 0.25
        tm[f"pred_{L}"], tm[f"boltz_{L}"] = p, p * 1.05
    return tm


def test_analysis_reads_a_true_box_law_as_clean_seen_and_a_missing_one_as_absent():
    rng, tm = np.random.default_rng(1), _templates()
    local = np.zeros(513)
    local[1:] = 3e-4 * np.exp(-np.arange(1, 513) / 12.0)  # a local transient, the same in every box: must drop out
    data = {L: _fake(rng, tm[f"pred_{L}"], 3000, 1.0, local) for L in (64, 128, 192)}
    lines, res = t3.analyse(data, tm)
    assert res["G0"] and res["PA"]["verdict"] == "SEEN" and res["PA"]["clean"] and res["PB"]["verdict"] == "SEEN"
    assert res["overall"] == "box law seen at the predicted size (clean); confirmed at both ratios"
    chi2, p, rho = res["B2"]
    assert p >= 0.001 and 0 < rho < 1                                   # the shared small box correlates RA and RB
    assert any(x.startswith("- B1 PA: detection YES") for x in lines)
    assert abs(res["B3_PA"][0] - 1) < 4 * res["B3_PA"][1]
    same = {L: _fake(rng, tm["pred_64"], 3000, 1.0, local) for L in (64, 128, 192)}
    _, res = t3.analyse(same, tm)
    assert res["PA"]["verdict"] == "ABSENT" and res["overall"].startswith("box law ruled out")


def test_a_transient_that_differs_between_boxes_is_flagged():
    rng, tm = np.random.default_rng(2), _templates()
    bad = np.zeros(513)
    bad[1:] = 4e-4 * np.exp(-np.arange(1, 513) / 25.0)  # reaches into the window, only in the big boxes
    data = {64: _fake(rng, tm["pred_64"], 3000, 1.0), 128: _fake(rng, tm["pred_128"], 3000, 1.0, bad),
            192: _fake(rng, tm["pred_192"], 3000, 1.0, bad)}
    _, res = t3.analyse(data, tm)
    assert not res["PA"]["clean"] and "CANCELLATION NOT SHOWN" in res["PA"]["verdict"]
    assert "clean)" not in res["overall"] or "NOT CLEAN" in res["overall"]


def test_primary_power_rule():
    rng, tm = np.random.default_rng(3), _templates()
    data = {L: _fake(rng, tm[f"pred_{L}"], 40, 1.0, noise=1e-4) for L in (64, 128, 192)}
    _, res = t3.analyse(data, tm)
    assert res["PA"]["half"] > t3.POWER_PRIMARY and not res["PA"]["clean"]
    assert "NOT AT REGISTERED POWER" in res["PA"]["verdict"]


def test_overall_wording():
    assert t3.overall("SEEN", True, "UNDECIDED", True).endswith("second ratio unresolved")
    assert "fails at the larger ratio" in t3.overall("SEEN", True, "MISMATCH", True)
    assert t3.overall("MISMATCH", True, "SEEN", True) == "quantitative prediction fails again"
    assert t3.overall("SEEN", True, "SEEN", False).startswith("VOID")


def test_amendment_1_second_ratio_needs_its_own_diagnostics():
    assert t3.overall_amended("SEEN", True, "SEEN", True, True).endswith("confirmed at both ratios")
    assert "unresolved (diagnostics or power)" in t3.overall_amended("SEEN", True, "SEEN (CANCELLATION NOT SHOWN)", False, True)
    assert "unresolved (diagnostics or power)" in t3.overall_amended("SEEN", True, "MISMATCH", False, True)
    assert "evidence against" in t3.overall_amended("SEEN", True, "ABSENT", True, True)
    assert t3.overall_amended("MISMATCH", True, "SEEN", True, True) == t3.overall("MISMATCH", True, "SEEN", True)


def test_amendment_1_template_check_and_bad_inputs():
    tm = {}
    with pytest.raises(RuntimeError):
        t3.check_templates(tm)
    rng, tm = np.random.default_rng(4), _templates()
    data = {L: _fake(rng, tm[f"pred_{L}"], 50, 1.0) for L in (64, 128, 192)}
    data[64][0, 0, 100] = np.nan
    with pytest.raises(ValueError):
        t3.analyse(data, tm)
