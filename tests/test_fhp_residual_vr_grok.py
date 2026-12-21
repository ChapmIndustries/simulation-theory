"""Mutation-killing tests for fhp_residual_vr.py (Grok, brief BX, 2026-12-20).

Each test passes on the unchanged module and fails on the named plausible
mutant. Reconstructed by Claude from Grok's chat (indentation restored).
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_residual_vr as v


def test_wrong_seed_offset_width_128():
    """Fails if width-128 offsets are not START + 10000 + i."""
    for tag, start in (("smoke", 9100000), ("pilot", 9200000), ("main", 9300000)):
        for i in (0, 1, 31):
            k64 = v.seed(tag, 64, i)
            assert k64 == hashlib.sha256(f"BQ-v1/{start + i}".encode()).digest()
            k128 = v.seed(tag, 128, i)
            assert k128 == hashlib.sha256(f"BQ-v1/{start + 10000 + i}".encode()).digest()
            assert k64 != k128


def test_stride_off_by_one():
    """Fails if STRIDE != 65536 (collect checks gcount against the formula)."""
    assert v.STRIDE == 65536
    row, _ = v.collect(("smoke", 64, 0, 320, 16))
    assert row.shape == (49 * len(v.s.LAGS) + 56,)


def test_cross_centering_uses_n_n_minus_1():
    """Fails if the cross baseline divides by n**2 instead of n*(n-1)."""
    n = 5
    rng = np.random.default_rng(13)
    total = rng.normal(size=49 * len(v.s.LAGS) + 56)
    actual = v.baseline(total, n, "cross")
    m = total[-56:-49]
    product = np.outer(m, m)
    expected = (product - total[-49:].reshape(7, 7)) / (n * (n - 1))
    np.testing.assert_allclose(actual, expected, atol=1e-12)
    wrong = (product - total[-49:].reshape(7, 7)) / (n ** 2)
    assert not np.allclose(actual, wrong, atol=1e-8)


def test_jackknife_consecutive_groups():
    """Fails if delete-one-group blocks interleave (rows[i::groups])."""
    rng = np.random.default_rng(42)
    n, groups = 8, 4
    rows = rng.normal(size=(n, 49 * len(v.s.LAGS) + 56)) * 1e5
    for g in range(groups):
        rows[g * (n // groups):(g + 1) * (n // groups)] += (g + 1) * 1e7
    stacked = v.stack(rows, 64, 320, "zero", groups)
    total = rows.sum(axis=0)
    consec = rows.reshape(groups, n // groups, -1).sum(axis=1)
    inter = np.stack([rows[i::groups].sum(axis=0) for i in range(groups)])

    def window_of(block):
        delete = total - block
        pairs = (n - n // groups) * (320 + 1 - v.s.LAGS)
        acc = delete[:-56].reshape(7, 7, -1)
        return float(v.s.curves(64, acc, np.zeros(7), 1, pairs)[2].mean())

    actual = stacked[1:, 2].mean(axis=1)
    np.testing.assert_allclose(actual, [window_of(b) for b in consec], atol=1e-8)
    assert not np.allclose(actual, [window_of(b) for b in inter], atol=1e-4)


def test_closure_checked_on_deletes(monkeypatch):
    """Fails if evaluate() checks closure only on the full estimate."""
    calls = []
    original = v.s.check

    def spy(x, label):
        calls.append(label)
        return original(x, label)

    monkeypatch.setattr(v.s, "check", spy)
    data = {w: np.zeros((16, 49 * len(v.s.LAGS) + 56)) for w in v.WIDTHS}
    _, error = v.evaluate(data, 320, "zero", 16)
    assert error <= 1e-10
    assert len(calls) == 51
    assert any(lab.endswith(" 0") for lab in calls)
    assert any(not lab.endswith(" 0") for lab in calls)
