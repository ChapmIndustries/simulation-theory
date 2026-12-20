import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_residual_stress as s


def test_tiny_kernel(tmp_path):
    job = (tmp_path, "test", 64, 0, 320, 16)
    a, digest = s.collect(job)
    b, repeat = s.collect(job)
    assert digest == repeat and np.array_equal(a, b)
    other = tmp_path / "repeat"
    other.mkdir()
    assert s.collect((other, *job[1:]))[1] == digest
    x = s.curves(64, a[:-7].reshape(7, 7, -1), a[-7:], 321, 321 - s.LAGS)
    assert s.check(x, "tiny") <= 1e-10
    x[3, 0] += 1e-8
    with pytest.raises(ValueError, match="lag=64"):
        s.check(x, "broken")


def test_delayed_residual():
    j, q = s.f.coefficients(64)
    # Unit Q_xy now, twice that residual 64 ticks later. Other stress zero.
    basis = np.vstack((q, j - q))
    pair = np.linalg.pinv(basis) @ np.diag([1., 1., 2., 1.])[:, [0, 2]]
    acc = np.outer(pair[:, 1], pair[:, 0])[:, :, None]
    x = s.curves(64, acc, np.zeros(7), 65, 1)
    np.testing.assert_allclose(x[:, 0] * 2 * 64**2 * s.f.fm.CHI,
                               [0, 0, 2, 0, 2], atol=1e-10)


def test_order_against_dump():
    f = s.f
    cells = f.tb.equilibrium_zero(bytes(32), 64)
    raw, n = f.run_kernel(cells, 123, 320, "dump")
    series = raw.reshape(321, 10 * n + 7)[:, -7:]
    raw, n = f.run_kernel(cells, 123, 320, "corr")
    z = f.unpack(raw, n)
    x = s.curves(64, z["acc"][:, :, 64:], z["ssum"], 321, 321 - s.LAGS)
    j, q = (series @ c.T for c in f.coefficients(64))
    r = j - q
    for i, (a, b) in enumerate([(q, q), (q, r), (r, q), (r, r), (j, j)]):
        baseline = a.mean(0) @ b.mean(0) / 2
        direct = [(a[k:] * b[:-k]).mean() - baseline for k in s.LAGS]
        np.testing.assert_allclose(x[i], np.array(direct) / (64**2 * 0.5625), atol=1e-13)
