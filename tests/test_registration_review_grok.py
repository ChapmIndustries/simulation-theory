"""Additional coverage for Q2 jackknife and Q4 limit / negative pairs.
Run with PYTHONPATH=src python -m pytest tests/test_registration_review.py
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_residual_stress as s
import tiebit_prf as p


def test_jackknife_matches_registration():
    rng = np.random.default_rng(42)
    stack = rng.normal(size=(17, 5, 193))
    se = s.jack(stack)
    reps = stack[1:]
    mean = reps.mean(axis=0)
    sum_sq = ((reps - mean) ** 2).sum(axis=0)
    expected = np.sqrt(15 / 16 * sum_sq)
    np.testing.assert_allclose(se, expected, atol=1e-12)


def test_q4_hoeffding_limit():
    bits = np.random.default_rng(19731).integers(2, size=(4, 32, 32, 32), dtype=np.uint8)
    rows = p.correlation_map(bits)
    assert len(rows) == 64
    for row in rows:
        expected = math.sqrt(math.log(2 * 64 / 0.05) / (2 * row["n"]))
        assert abs(row["limit"] - expected) < 1e-12
        assert row["alarm"] is (abs(row["excess"]) > row["limit"])


def test_q4_negative_offset_pairs():
    bits = np.random.default_rng(1).integers(2, size=(2, 16, 16, 16), dtype=np.uint8)
    rows = p.correlation_map(bits)
    row = next(r for r in rows if r["offset"] == (0, 1, -1))
    same = bits[:, :, :-1, 1:] == bits[:, :, 1:, :-1]
    keep = np.arange(same.shape[2]) % 2 == 0
    expected_n = int(np.compress(keep, same, axis=2).size)
    assert row["n"] == expected_n
    assert row["hits"] == int(np.compress(keep, same, axis=2).sum())
