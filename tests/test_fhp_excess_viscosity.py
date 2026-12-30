import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_excess_viscosity as cc
import fhp_green_kubo as gk
from simtheory import fhp_tail_box as box
from simtheory import fhp_closure as fc
from simtheory.contracts import lattice_gas as lg


@pytest.fixture(scope="module")
def curve():
    return cc.prediction()


def test_first_return(curve):
    # Enumerate outgoing pair i<j and the two turns k,l that meet again.
    v = cc.vertex()
    np.testing.assert_allclose(v, v.T, atol=1e-14)
    e = np.array(lg.OFFSETS)
    w = np.array([0, 1, -1, 0, 1, -1]) * np.sqrt(3) / 4
    a = v[:6, :6]
    np.testing.assert_allclose(a @ w, w * 175 / 256, atol=1e-14)
    launch = v[6:, :6] @ w
    close = np.zeros((6, 6))
    close[fc.I, fc.J] = close[fc.J, fc.I] = w @ v[:6, 6:]
    extra = sum(x * a[k, i] * a[l, j] * close[k, l] / 3
                for x, i, j in zip(launch, fc.I, fc.J)
                for k in range(6) for l in range(6)
                if np.array_equal(e[i] + e[k], e[j] + e[l]))
    assert extra == pytest.approx(0.00023200453142637, abs=1e-14)
    np.testing.assert_allclose(curve[:3], cc.boltzmann()[:3], atol=1e-14, rtol=0)
    assert curve[3] - cc.boltzmann()[3] == pytest.approx(extra, abs=1e-14)


def test_registered_numbers(curve):
    excess = (curve - cc.boltzmann())[3:].cumsum()
    assert excess[13] == pytest.approx(0.020102148033645, abs=1e-12)
    assert excess[-1] == pytest.approx(0.032737627517163, abs=1e-12)
    assert curve.sum() - 1/8 == pytest.approx(0.697861084292846, abs=1e-12)


def test_seed_and_kernel():
    ids = cc.OFFSETS + cc.SMOKE
    assert cc.seed(0) == b"CC-v1/0000"
    assert len(set(ids)) == len({gk.key_for(cc.seed(i), "run") for i in ids}) == 514
    cells = cc.initial(9000)
    key = gk.key_for(cc.seed(9000), "run")
    series = box.stress_series(cells, key, 113)
    sums, _, _ = box.acf_sums(cells, key, 113, 64)
    np.testing.assert_allclose(box.kernels_from_sums(sums, 113, cc.L**2),
                               gk.kernels_from_series(series, cc.L**2, 64), atol=1e-14)


def test_rules(curve):
    def rows(ids, t):
        return [(i, t, np.stack([curve, curve])) for i in ids]

    data = rows(cc.OFFSETS, cc.TICKS)
    assert cc.analyse(data, curve, False)["verdict"] == "CONFIRM"
    for _, _, x in data:
        x[:, 3] += 0.0025
        x[:, 17] -= 0.0025
    assert cc.analyse(data, curve, False)["verdict"] == "REFUTE"
    for _, _, x in data:
        x[:, 1] += 0.003
    assert cc.analyse(data, curve, False)["verdict"] == "INCONCLUSIVE"
    assert cc.decide(np.array([0, 0.003]), np.full(2, 0.001)) == "INCONCLUSIVE"
    assert cc.analyse(rows(cc.SMOKE, 100_000), curve, True)["verdict"] == "SMOKE"
    for bad in (data[:-1], data[1:] + data[-1:]):
        with pytest.raises(ValueError):
            cc.analyse(bad, curve, False)
    data[0][2][0, 3] = np.nan
    with pytest.raises(ValueError):
        cc.analyse(data, curve, False)


def test_remove_pair_to_pair(monkeypatch):
    v = cc.vertex()
    v[6:, 6:] = 0
    monkeypatch.setattr(fc, "vertex", lambda d, k: v)
    excess = cc.prediction() - cc.boltzmann()
    assert excess[3:].sum() == pytest.approx(0.029946139192039, abs=1e-12)
