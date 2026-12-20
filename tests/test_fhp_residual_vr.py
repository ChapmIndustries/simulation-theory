import hashlib
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_residual_vr as v


def test_domains():
    old = {hashlib.sha256(f"BD-Q2-v1/{tag}/{w}/{i}".encode()).digest()
           for w in v.WIDTHS for tag, n in (("pilot", 256), ("smoke", 2), ("test", 1)) for i in range(n)}
    old.update(i.to_bytes(32, "little") for seeds in v.f.SEEDS.values() for i in seeds)
    fresh = [v.seed(tag, w, i) for w in v.WIDTHS for tag, n in
             (("smoke", 4), ("pilot", 32), ("main", 10000)) for i in range(n)]
    assert len(set(fresh)) == len(fresh) and old.isdisjoint(fresh)
    assert len({v.f.gk.key_for(k, label) for k in old.union(fresh)
                for label in ("burn", "meas4")}) == 2 * (len(old) + len(fresh))


@pytest.mark.parametrize("w", v.WIDTHS)
def test_stride_and_q2(w):
    rows = []
    original = []
    for i in range(3):
        row, _ = v.collect(("smoke", w, i, 320, 16))
        z = v.f.measure_seed(w, int.from_bytes(v.seed("smoke", w, i), "little"), 320, 16)
        acc = z["acc"][:, :, v.s.LAGS]
        np.testing.assert_array_equal(row[:-56], acc.ravel())
        np.testing.assert_array_equal(row[-56:-49], z["ssum"] / 321)
        rows.append(row)
        original.append(np.append(acc, z["ssum"]))
    total = np.sum(original, axis=0)
    expected = v.s.curves(w, total[:-7].reshape(7, 7, -1), total[-7:], 963, 3 * (321 - v.s.LAGS))
    actual = v.stack(np.stack(rows), w, 320, "pooled", 3)[0]
    np.testing.assert_allclose(actual, expected, atol=1e-14)
    assert v.s.check(actual, "valid") <= 1e-10
    actual[2, 0] += 1e-8
    with pytest.raises(ValueError, match="lag=64"):
        v.s.check(actual, "mutant")


def synthetic(w, signs):
    j, q = v.f.coefficients(w)
    basis = np.linalg.pinv(np.vstack((q, j - q))) * np.sqrt(2 * w**2 * v.f.fm.CHI)
    early, late = basis[:, 0], basis[:, 2]
    lag = v.s.LAGS
    signal = (w / 64) * lag / 160
    acc = np.outer(late, early)[:, :, None] * signal * (321 - lag)
    rows = []
    for x, y in signs:
        m = x * early + y * late
        rows.append(np.concatenate((acc.ravel(), m, np.outer(m, m).ravel())))
    return np.stack(rows)


def test_exact_expectation():
    # Enumerate independent R and Q signs for three seeds, no Monte Carlo tolerance.
    for method in v.METHODS:
        values = []
        for signs in product(list(product((-1, 1), repeat=2)), repeat=3):
            data = {w: synthetic(w, signs) for w in v.WIDTHS}
            windows, err = v.evaluate(data, 320, method, 3)
            assert err <= 1e-10
            values.append([x[0] for x in windows])
        np.testing.assert_allclose(np.mean(values, axis=0), [1, 2, 1], atol=1e-12)


def test_control_mutant(monkeypatch):
    rows = synthetic(64, [(1, 1), (1, 1), (-1, -1)])
    # Cross-seed product is -1/3. Adding it back must recover the raw window.
    def verify():
        x = v.stack(rows, 64, 320, "zero", 3)
        assert x[0, 2].mean() == pytest.approx(1)
        assert x[0, 1].mean() == pytest.approx(0, abs=1e-12)

    verify()
    original = v.baseline
    monkeypatch.setattr(v, "baseline", lambda t, n, m: original(t, n, "cross"))
    with pytest.raises(AssertionError):
        verify()


def test_cost_scaling():
    rng = np.random.default_rng(11)
    data = {w: rng.normal(size=(5, 49 * 193 + 56)) for w in v.WIDTHS}
    a = v.compare(data, [1, 3], 320)
    b = v.compare(data, [4, 12], 320)
    assert len(a) == 12
    for x, y in zip(a, b):
        assert y["cpu_s_to_target"] == pytest.approx(4 * x["cpu_s_to_target"])
        assert y["se_one_cpu_hour"] == pytest.approx(2 * x["se_one_cpu_hour"])
        assert np.dot(x["main_counts"], [1, 3]) <= v.BUDGET
