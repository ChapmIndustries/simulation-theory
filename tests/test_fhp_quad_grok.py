"""Grok killer tests for the degree-four closure (brief JA, 2026-12-22).

Each test compares quad_prediction with the independent projection in
experiments/fhp_four.py (density 1/4) on a small box and kills a named
mutant of experiments/fhp_quad.cpp. Re-indented and trimmed by Claude;
Grok's mutant runs are in the JA review chat.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_four  # noqa: E402
from simtheory import fhp_closure as fc  # noqa: E402


def _independent(L, lag):
    return fhp_four.projected(L, order=4, lag=lag)


def test_reflection_sign():
    """Kills: reflection sign dropped (h&1 ? -1 : 1 -> 1 in pull)."""
    np.testing.assert_allclose(fc.quad_prediction(6, 8, 0.25), _independent(6, 8), rtol=0, atol=1e-14)


def test_orbit_weight():
    """Kills: orbit weight double(count)/k -> double(count) in insert."""
    np.testing.assert_allclose(fc.quad_prediction(4, 12, 0.25), _independent(4, 12), rtol=0, atol=1e-14)


def test_reverse_label():
    """Kills: reverse label built from the wrong mask (mask[2] -> mask[0])."""
    np.testing.assert_allclose(fc.quad_prediction(8, 6, 0.25), _independent(8, 6), rtol=0, atol=1e-14)


def test_degree_cap():
    """Kills: degree cap 4 -> 3; degree four already contributes at lag 3."""
    q = fc.quad_prediction(4, 5, 0.25)
    assert abs(q[3] - fc.triplet_prediction(4, 5, 0.25)[3]) > 1e-8
    np.testing.assert_allclose(q, _independent(4, 5), rtol=0, atol=1e-14)


def test_odd_even_lags():
    """Kills: odd and even lag results interchanged."""
    np.testing.assert_allclose(fc.quad_prediction(4, 10, 0.25), _independent(4, 10), rtol=0, atol=1e-14)
