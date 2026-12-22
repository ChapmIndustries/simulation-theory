import os
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_excess_viscosity as cc
import fhp_pair_closure_long_lag as db
import fhp_triplet_closure as fa
from simtheory import fhp_closure as fc


def dense(L):
    """No distinct-site symmetry reduction. Explicit ordered streaming."""
    n = L**2
    r, s = np.where(~np.eye(n, dtype=bool)[1:, 1:])
    r, s = r + 1, s + 1
    coords = np.indices((L, L)).reshape(2, n).T
    neg = (-coords % L) @ [L, 1]

    def stream(a, x, y):
        full = np.empty((n, n, 6, 6, 6))
        full[r, s] = x[n:]
        full[:, 0] = x[:n].swapaxes(2, 3)
        full[np.arange(n), np.arange(n)] = x[neg].transpose(0, 3, 1, 2)
        full[0] = x[:n]
        z = full.reshape(L, L, L, L, 6, 6, 6)
        for i, j, k in np.ndindex(6, 6, 6):
            shift = np.r_[fc.E[j]-fc.E[i], fc.E[k]-fc.E[i]]
            z[..., i, j, k] = np.roll(z[..., i, j, k], shift, axis=(0, 1, 2, 3))
        y[:n] = full[0]
        y[n:] = np.einsum("ia,jb,kc,nabc->nijk", a, a, a, full[r, s], optimize=True)

    return n + len(r), stream


def test_dense(monkeypatch):
    c = fa.prediction(4, 64)
    np.testing.assert_allclose(c[[5, 16, 64]], [0.079589835974828, 0.039348718634017,
                                                0.006740074889016], atol=1e-14, rtol=0)
    monkeypatch.setattr(fc, "engine", dense)
    np.testing.assert_allclose(fa.prediction(4, 16), c[:17], atol=1e-14, rtol=0)


def test_contact():
    v = fa.vertex()
    np.testing.assert_allclose(v[:21, :21], cc.vertex(), atol=1e-14)
    np.testing.assert_allclose(v, v.T, atol=1e-14)
    c = fa.prediction(8, 64)
    np.testing.assert_allclose(fa.excess(c), [0.160797418271771, 0.297587933588316],
                               rtol=0, atol=1e-14)
    assert c[3] - db.prediction(8, 3)[3] == pytest.approx(db.returns()[3], abs=1e-15)


def test_joint(monkeypatch):
    monkeypatch.setattr(fa, "IDS", (0, 1))
    x = np.tile(cc.boltzmann(), (2, 2, 1))
    rows = [(i, fa.TICKS, a) for i, a in enumerate(x)]

    def verdict():
        return fa.analyse(rows, False)["verdict"]

    x[:, :, 3] += fa.TARGET[0]
    x[:, :, 64] += fa.TARGET[1] - fa.TARGET[0]
    assert verdict() == "CONFIRM"
    x[:, :, 64] -= 0.0008
    assert verdict() == "REFUTE"
    x[0, :, 64] += 0.0016
    assert verdict() == "INCONCLUSIVE"
    x[:, :, 16] -= 0.0002
    assert verdict() == "REFUTE"
    x[:, 0, 1] += 0.002
    assert verdict() == "INCONCLUSIVE"
    with pytest.raises(ValueError):
        fa.analyse(rows[::-1], False)
    x[0, 1, 2] = np.nan
    with pytest.raises(ValueError):
        verdict()


def test_prediction():
    # Frozen full-run increments. FA_FULL=1 recomputes every lag at L=64.
    delta = np.array([
        0.0000000000000e+00, 0.0000000000000e+00, 0.0000000000000e+00, -1.3533597666537e-05,
        -1.5000860602923e-05, -1.3006329711587e-05, -3.1030065142379e-06, 8.5367294509302e-06,
        2.0898337642836e-05, 3.1042363126739e-05, 3.9671419365839e-05, 4.5605745340634e-05,
        4.9377775636131e-05, 5.0880393921554e-05, 5.0861177579516e-05, 4.9435545894904e-05,
        4.7176715627385e-05, 4.4256764753136e-05, 4.1064431227034e-05, 3.7725657446931e-05,
        3.4430351583912e-05, 3.1219492915648e-05, 2.8203451364438e-05, 2.5390870898232e-05,
        2.2817674721337e-05, 2.0465538955162e-05, 1.8342849470506e-05, 1.6424779250112e-05,
        1.4704696015232e-05, 1.3157497547745e-05, 1.1773317058033e-05, 1.0530697753420e-05,
        9.4190165670929e-06, 8.4206552455801e-06, 7.5193084184381e-06, 6.7114960887347e-06,
        5.9978384367659e-06, 5.3778699481097e-06, 4.8507366332383e-06, 4.4081266237109e-06,
        4.0347772686949e-06, 3.7109636964127e-06, 3.4173081530498e-06, 3.1353926520672e-06,
        2.8525894795571e-06, 2.5616025081826e-06, 2.2622217508495e-06, 1.9582622110227e-06,
        1.6571928334929e-06, 1.3667463105407e-06, 1.0948901706687e-06, 8.4712925099817e-07,
        6.2722697642810e-07, 4.3635391303690e-07, 2.7429233703449e-07, 1.3920655737392e-07,
        2.8845501892824e-08, -5.9651069087241e-08, -1.2886433007257e-07, -1.8144689936823e-07,
        -2.1954893003434e-07, -2.4528784829170e-07, -2.6031579260874e-07, -2.6632831511122e-07,
        -2.6467815263848e-07,
    ])
    p = db.prediction(64, 64)
    np.testing.assert_allclose(fa.excess(p + delta), fa.TARGET, atol=1e-14, rtol=0)
    L, k = (64, 64) if os.getenv("FA_FULL") == "1" else (32, 16)
    np.testing.assert_allclose(fa.prediction(L, k), (p + delta)[:k+1], rtol=0, atol=1e-14)
