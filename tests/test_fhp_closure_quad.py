"""Degree-four checks. IA_FULL=1 enables the memory-intensive 64 x 64 cases."""
import os
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_four
from simtheory import fhp_closure as fc


@pytest.mark.parametrize("d", [.125, .25, .375])
def test_return(d):
    q = fc.quad_prediction(8, 5, d)
    t = fc.triplet_prediction(8, 5, d)
    np.testing.assert_allclose(q[:3], fc.boltzmann(d, 2), atol=1e-15, rtol=0)
    assert q[3] - t[3] == pytest.approx(fc.returns(d)[4], abs=1e-15)
    np.testing.assert_allclose(q[:5], fc.quad_prediction(8, 4, d), atol=1e-15, rtol=0)


def test_small():
    q = fc.quad_prediction(4, 64, .25)
    np.testing.assert_allclose(q, fhp_four.projected(4), rtol=0, atol=1e-14)
    np.testing.assert_allclose(q, fc.quad_prediction(4, 64, .25, radius=4), rtol=0, atol=1e-14)
    r = fc.quad_prediction(4, 8, .25, radius=1)
    np.testing.assert_allclose(q[:5], r[:5], rtol=0, atol=1e-14)
    assert abs(q[5] - r[5]) > .001


def test_fallback(monkeypatch):
    def unavailable():
        raise FileNotFoundError

    monkeypatch.setattr(fc, "_quad_lib", unavailable)
    q = fc.quad_prediction(4, 6, .25)
    np.testing.assert_allclose(q, [0.25, .1708984375, .11682510375976564, .0924024897885261,
                                   .07272874669955355, .08328486690515045, .08326087564139349],
                               rtol=0, atol=1e-14)


def test_domain():
    np.testing.assert_array_equal(fc.quad_prediction(4, 0, .125), [.25])
    for args in [(3, 1, .25), (65, 1, .25), (4, -1, .25), (4, 65, .25), (4, 0, .5)]:
        with pytest.raises(ValueError):
            fc.quad_prediction(*args)
    with pytest.raises(ValueError):
        fc.quad_prediction(4, 8, .25, radius=-1)


@pytest.mark.skipif(os.getenv("IA_FULL") != "1", reason="full independent reference")
@pytest.mark.parametrize("side", [6, 8])
def test_reference(side):
    np.testing.assert_allclose(fc.quad_prediction(side, 64, .25), fhp_four.projected(side),
                               rtol=0, atol=1e-14)


def test_contact_sum():
    q = fc.quad_prediction(4, 4, .25, contact_only=True)
    np.testing.assert_allclose(q, fc.quad_prediction(4, 4, .25), rtol=0, atol=1e-14)
    with pytest.raises(ValueError):
        fc.quad_prediction(4, 4, .25, contact_only=True, radius=1)


@pytest.mark.skipif(os.getenv("IA_FULL") != "1", reason="64 x 64, about 8 GiB")
@pytest.mark.parametrize("d, target", [(.125, .063091327066754), (.25, .020443374913970)])
def test_full_box(d, target):
    q = fc.quad_prediction(64, 16, d)
    assert (q - fc.boltzmann(d, 16))[3:].sum() == pytest.approx(target, abs=1e-14)
    diagnostic = fc.quad_prediction(64, 64, d, radius=5)
    np.testing.assert_allclose(diagnostic[:13], q[:13], rtol=0, atol=1e-14)
