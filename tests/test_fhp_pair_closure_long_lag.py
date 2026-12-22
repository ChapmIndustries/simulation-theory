import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_excess_viscosity as cc
import fhp_pair_closure_long_lag as db


@pytest.mark.parametrize("L,nu,last", [
    (64, [0.698153324969, 0.699633365977, 0.701489648094, 0.704620931957, 0.710708618744],
     1.186952812614e-5),
    (128, [0.697861084293, 0.698842982644, 0.699852297749, 0.701065815566, 0.702788508509],
     3.125131395945e-6),
    (256, [0.697861084293, 0.698790848704, 0.699602700262, 0.700462162368, 0.701421657930],
     1.074007879582e-6),
])
def test_boxes(L, nu, last):
    # Keep CI short. DB_FULL=1 also exercises the expensive large-box tail.
    import os
    k = 128 if L == 256 and os.getenv("DB_FULL") != "1" else 1024
    c = db.prediction(L, k)
    assert (cc.L, cc.MAX) == (128, 64)
    assert c.shape == (k + 1,)
    idx = [t for t in (64, 128, 256, 512, 1024) if t <= k]
    np.testing.assert_allclose(c.cumsum()[idx] - 0.125, nu[:len(idx)], rtol=0, atol=1e-12)
    d = c - 0.25 * (175 / 256) ** np.arange(k + 1)
    assert np.all(d[3:] > 1e-6)
    if k == 1024:
        assert d[-1] == pytest.approx(last, abs=1e-15)
    if L == 64:
        assert db.contrast(c) == pytest.approx(db.TARGET, abs=1e-15)
        assert db.contrast(c + 0.01) == pytest.approx(db.TARGET, abs=1e-15)


def test_first_omissions():
    terms = db.returns()
    assert terms[3] == pytest.approx(-1.353359766654e-5, abs=1e-15)
    assert sum(terms.values()) == pytest.approx(-1.308524296217e-5, abs=1e-15)


def test_decision(monkeypatch):
    monkeypatch.setattr(db, "IDS", (0, 1))
    x = np.zeros((2, 2, 257))
    x[:, :, :3] = cc.boltzmann()[:3]
    rows = [(i, db.TICKS, a) for i, a in enumerate(x)]
    assert db.analyse(rows, False)["verdict"] == "REFUTE"
    x[:, :, 65] = db.TARGET
    assert db.analyse(rows, False)["verdict"] == "CONFIRM"
    x[0, :, 96] = db.MARGIN * 2
    assert db.analyse(rows, False)["verdict"] == "INCONCLUSIVE"
    x[:, :, 96] = 0
    x[:, 0, 1] += 0.002
    assert db.analyse(rows, False)["verdict"] == "INCONCLUSIVE"
    with pytest.raises(ValueError):
        db.analyse(rows[::-1], False)
    x[0, 0, 256] = np.nan
    with pytest.raises(ValueError):
        db.analyse(rows, False)


def test_smoke():
    assert db.seed(0) == b"CD-v1/0000"
    assert db.seed(4095) == b"CD-v1/4095"
    rows = list(map(db.measure, db.SMOKE))
    assert db.analyse(rows, True)["verdict"] == "SMOKE"
