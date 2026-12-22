"""Killer tests for fhp_triplet_closure.analyse (Grok, brief GA). Uses tmp_path."""
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_triplet_closure as fa  # noqa: E402


@pytest.fixture
def small_ids(monkeypatch):
    monkeypatch.setattr(fa, "IDS", (0, 1, 2, 3))
    return (0, 1, 2, 3)


def test_unchanged_confirm(tmp_path, small_ids, monkeypatch):
    """On unchanged code, exact TARGET match with zero noise gives CONFIRM."""
    rows = []
    bol = fa.cc.boltzmann()
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        raw[:, 16] += fa.TARGET[0]
        raw[:, 64] += fa.TARGET[1] - fa.TARGET[0]
        rows.append((i, fa.db.TICKS, raw))
    result = fa.analyse(rows, False)
    assert result["verdict"] == "CONFIRM"
    assert np.allclose(np.array(result["delta"]), 0, atol=1e-12)
    (tmp_path / "confirm.txt").write_text("pass")


def test_bonferroni_factor_killer(tmp_path, small_ids):
    """Killer: verifies the code uses factor 2.25. A mutant with 1.0 would produce smaller half."""
    rows = []
    bol = fa.cc.boltzmann()
    n = len(small_ids)
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        noise = (i - 1.5) * 2e-5
        raw[:, 16] += fa.TARGET[0] + noise
        raw[:, 64] += fa.TARGET[1] - fa.TARGET[0] + noise * 0.5
        rows.append((i, fa.db.TICKS, raw))
    result = fa.analyse(rows, False)
    stacked = np.stack([x for _, _, x in rows])
    errors = fa.excess(stacked.mean(axis=1)) - fa.TARGET
    h_expected = 2.25 * errors.std(axis=0, ddof=1) / np.sqrt(n)
    assert np.allclose(result["half"], h_expected, atol=1e-15)
    (tmp_path / "bonf.txt").write_text(str(result["half"]))


def test_wrong_target_killer(tmp_path, small_ids):
    """Killer for wrong target: code uses the frozen triplet TARGET, not the pair values."""
    rows = []
    bol = fa.cc.boltzmann()
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        raw[:, 16] += fa.TARGET[0]
        raw[:, 64] += fa.TARGET[1] - fa.TARGET[0]
        rows.append((i, fa.db.TICKS, raw))
    result = fa.analyse(rows, False)
    assert result["verdict"] == "CONFIRM"
    pair = np.array([0.020102148033645, 0.033029868192901])
    assert not np.allclose(fa.TARGET, pair)
    (tmp_path / "target.txt").write_text("ok")


def test_k_window_killer(tmp_path, small_ids):
    """Killer for K window: excess indexes [13,61] corresponding to lags 16 and 64."""
    rows = []
    bol = fa.cc.boltzmann()
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        raw[:, 16] += 0.000348842
        raw[:, 64] += 0.000800834
        rows.append((i, fa.db.TICKS, raw))
    stacked = np.stack([x for _, _, x in rows])
    ex = fa.excess(stacked.mean(axis=1))
    manual = (stacked.mean(axis=1) - bol)[..., 3:].cumsum(axis=-1)[..., [13, 61]]
    assert np.allclose(ex, manual)
    (tmp_path / "window.txt").write_text("correct window")
