"""The finite-box mode-coupling prediction and the analysis of experiments/fhp_tail_box.py (no long runs here)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_boltzmann_dispersion as bd  # noqa: E402
import fhp_green_kubo as gk  # noqa: E402
import fhp_staggered as st  # noqa: E402
from simtheory import fhp_tail_box as tb


def test_box_vectors_are_shortest_images():
    k = tb.box_vectors(8)
    assert k.shape == (64, 2) and np.allclose(k[0], 0)
    norms = np.sort(np.linalg.norm(k[1:], axis=1))
    kmin = 2 * np.pi / 8 * 2 / np.sqrt(3)
    assert np.allclose(norms[:6], kmin) and norms[6] > kmin * 1.5      # six shortest vectors: a hexagon
    assert norms[-1] <= 4 * np.pi / 3 + 1e-9                           # nothing outside the Brillouin zone


def test_ordinary_part_tends_to_the_reviewed_continuum_value():
    """For a large box the sum reproduces A_ord / t (PR 32, corrected value 0.00070 at nu = 0.68) up to two
    known corrections, both negative: the missing k = 0 neighbourhood (8 pi nu t / box area, 3% at lag 96) and the
    oscillating shear-sound cross term the continuum estimate drops (about 0.75 nu / (c_s^2 t), 5 to 6% at lag 96)."""
    p = tb.prediction(256, 128, scale_ord=0.68 / bd.NU0, scale_stag=1.0, kmax=0.35)
    ordinary = (p["ord_xy"] + p["ord_n"]) / 2
    ratio = ordinary[96] * 96 / gk.A_MCT_CORRECTED
    assert 0.90 < ratio < 0.97
    assert ordinary[48] * 48 < ordinary[96] * 96                       # the cross-term correction shrinks with lag
    assert np.allclose(p["ord_xy"][32:], p["ord_n"][32:], rtol=1e-6)   # hexagonal symmetry: both stresses alike


def test_staggered_part_tends_to_the_reviewed_continuum_value():
    """A_stag / t of PR 36 (Boltzmann diffusivities). At L = 512 and lag 256 the finite box removes about 6%."""
    p = tb.prediction(512, 256, scale_ord=1.0, scale_stag=1.0, kmax=0.12)
    stag = (p["stag_xy"] + p["stag_n"]) / 2
    assert 0.90 < stag[256] * 256 / st.a_stag() < 1.0
    assert np.allclose(p["stag_xy"][64:], p["stag_n"][64:], rtol=1e-6)


def test_prediction_depends_on_the_box_as_registered():
    p128, p64 = tb.total(tb.prediction(128, 256)), tb.total(tb.prediction(64, 256))
    assert np.all(p128[1:] >= 0) and np.all(p64[1:] >= 0)
    assert p128[128] > 5 * p64[128]            # the slow modes of the small box are gone by lag 128
    assert 0.0005 < p128[64] * 64 < 0.0011     # same order as the continuum A = 0.00105
    slower = tb.total(tb.prediction(64, 256, scale_ord=1.0, scale_stag=1.0))
    assert slower[128] > p64[128]              # unscaled decay rates are slower


def test_amplitude_and_verdict():
    m = 1.0 / np.arange(1, 400)
    m = np.concatenate([[0.0], m])
    assert tb.amplitude(3 * m, m, (32, 256)) == pytest.approx(3.0)
    assert tb.amplitude(np.zeros_like(m), m, (32, 256)) == 0.0
    with pytest.raises(ValueError):
        tb.amplitude(m, m, (0, 10))
    with pytest.raises(ValueError):
        tb.amplitude(m, np.zeros_like(m), (5, 10))
    assert tb.verdict(1.1, 0.3) == "SEEN"
    assert tb.verdict(0.1, 0.3) == "ABSENT"
    assert tb.verdict(0.5, 0.2) == "MISMATCH"
    assert tb.verdict(0.5, 0.6) == "UNDECIDED (UNDERPOWERED)"
    assert tb.verdict(1.0, 0.51) == "SEEN (UNDERPOWERED)"


def _synthetic(monkeypatch, tmp_path, signal: float, transient: float):
    monkeypatch.setattr(tb, "RAW", tmp_path)
    monkeypatch.setattr(tb, "_TEMPLATES", None)
    lags = np.arange(tb.MAXLAG + 1)
    tm = {}
    for L, tau in ((128, 300.0), (64, 60.0)):
        base = np.where(lags > 0, 1e-3 / np.maximum(lags, 1) * np.exp(-lags / tau), 0.0)
        tm.update({f"pred_{L}": base, f"pred_xy_{L}": base, f"pred_n_{L}": base, f"boltz_{L}": 1.1 * base})
    monkeypatch.setattr(tb, "_TEMPLATES", tm)
    rng = np.random.default_rng(0)
    local = transient * np.exp(-lags / 20.0)
    data = {}
    for L, n in ((128, 40), (64, 60)):
        c = signal * tm[f"pred_{L}"] + local + rng.normal(0, 2e-7, size=(n, 2, tb.MAXLAG + 1))
        c[:, :, 0] = 0.25
        data[L] = c
    return tb.analyse(data)


def test_analysis_sees_a_planted_tail_and_ignores_a_local_transient(monkeypatch, tmp_path):
    lines, res = _synthetic(monkeypatch, tmp_path, signal=1.0, transient=5e-5)
    assert res["T1"] == "SEEN" and res["overall"] == "tail seen at the predicted size"
    assert abs(res["R1"] - 1) < 0.1          # the box difference is blind to the transient
    assert any("local transient" in x for x in lines)


def test_analysis_reports_absence_when_nothing_is_planted(monkeypatch, tmp_path):
    _, res = _synthetic(monkeypatch, tmp_path, signal=0.0, transient=5e-5)
    assert res["T1"] == "ABSENT" and res["overall"] == "tail ruled out at the predicted size"


def test_registered_constants():
    assert tb.BOXES[128] == tuple(range(1000, 4000)) and tb.BOXES[64] == tuple(range(10000, 16000))
    assert (tb.T_RUN, tb.BURN, tb.MAXLAG, tb.W_DIFF, tb.W_LATE, tb.POWER) == (4_000_000, 4_000, 512, (32, 256),
                                                                             (96, 384), 0.5)
    assert tb.SCALE_ORD == pytest.approx(1.0585, abs=1e-4) and tb.SCALE_STAG == 1.025


# ---------------------------------------------------------------- Amendment 1

def test_full_propagator_template_is_close_to_the_registered_form_at_late_lags():
    """S1: the hydrodynamic-projector approximation costs about 10% at lags 48..128 and more at short lags."""
    full = tb.prediction_full(64, 200)
    reg = tb.total(tb.prediction(64, 200, scale_ord=1.0, scale_stag=1.0))
    for t in (48, 64, 96, 192):
        assert 0.9 < full[t] / reg[t] < 1.2
    assert full[16] / reg[16] > 1.3
    wide = tb.prediction_full(64, 200, kmax=1.0)
    assert np.allclose(wide[64:], full[64:], rtol=0.02)      # the cutoff does not matter at late lags


def test_strict_reading_table():
    assert tb.strict_reading("SEEN", "SEEN") == "strong confirmation"
    assert "unresolved" in tb.strict_reading("SEEN", "UNDECIDED (UNDERPOWERED)")
    assert "incomplete" in tb.strict_reading("SEEN", "MISMATCH")
    assert "incomplete" in tb.strict_reading("SEEN", "ABSENT")
    assert "excluded" in tb.strict_reading("ABSENT", "SEEN")
    assert "fails" in tb.strict_reading("MISMATCH", "SEEN")
    assert "inconclusive" in tb.strict_reading("UNDECIDED (UNDERPOWERED)", "SEEN")


def test_amendment_lines_flag_a_box_dependent_transient(monkeypatch, tmp_path):
    lines, res = _synthetic(monkeypatch, tmp_path, signal=1.0, transient=5e-5)
    tm = tb.templates()
    am = {}
    for L in (128, 64):
        for name in ("full", "full05", "full10", "snd100", "snd112"):
            am[f"{name}_{L}"] = tm[f"pred_{L}"]
    monkeypatch.setattr(tb, "_AMEND", am)
    lags = np.arange(tb.MAXLAG + 1)
    rng = np.random.default_rng(1)

    def data(extra_128: float) -> dict:
        out = {}
        for L, n in ((128, 40), (64, 60)):
            local = (5e-5 + (extra_128 if L == 128 else 0.0)) * np.exp(-lags / 20.0)
            out[L] = tm[f"pred_{L}"] + local + rng.normal(0, 2e-7, size=(n, 2, tb.MAXLAG + 1))
        return out

    same = tb.amendment_lines(data(0.0), dict(res))
    assert any("cancellation consistent" in x for x in same)
    assert any("stricter reading" in x and "CANCELLATION" not in x for x in same)
    differ = tb.amendment_lines(data(2e-5), dict(res))
    assert any("CANCELLATION NOT SHOWN" in x for x in differ)


def test_audit_replays_a_seed_and_checks_all_six_conserved_quantities(monkeypatch):
    monkeypatch.setattr(tb, "BURN", 50)
    assert tb.audit_job((64, 5, 600)) is True
