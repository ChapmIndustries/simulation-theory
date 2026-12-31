"""Independent checks against the pre-closure stress and sampling helpers."""
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_density as cf
import fhp_green_kubo as gk
from simtheory import fhp_tail_box as box
import fhp_triplet_closure as ce
from simtheory import fhp_closure as fc
from simtheory.fhp_obs import rng_for, sample


@pytest.mark.parametrize("d", [0.125, 0.25, 0.375])
def test_measurement(d):
    seed = cf.seed(9000) if d == 0.125 else ce.seed(9000)
    rng = rng_for(seed, 64, "-", "stress")
    cells = sample(rng, [np.full((64, 64), d)] * 6)
    key = gk.key_for(seed, "run")
    assert key == fc.run_key(seed)
    np.testing.assert_array_equal(fc.initial(seed, 64, d), cells)
    ref = box.acf_sums(cells, key, 113, 64)
    for a, b in zip(fc.acf_sums(cells, key, 113, 64), ref, strict=True):
        np.testing.assert_array_equal(a, b)
    expected = box.kernels_from_sums(ref[0], 113, 4096) * (gk.CHI / (3*d*(1-d)))
    np.testing.assert_array_equal(fc.measure(seed, 113, 64, d), expected)


@pytest.mark.parametrize("change", [[1, 0, 0, 1, 0, 0], [1, 0, 0, -1, 0, 0], [0, 1, 0, 0, -1, 0]])
def test_conservation(monkeypatch, change):
    def altered(cells, key, ticks, lag):
        counts = np.array([int(((cells >> i) & 1).sum()) for i in range(6)])
        return np.zeros((2, lag + 1)), None, counts + change

    monkeypatch.setattr(fc, "acf_sums", altered)
    with pytest.raises(RuntimeError, match="conservation"):
        fc.measure(cf.seed(9001), 64, 64, cf.D)


def test_density_isolation():
    a, b = cf.model(0.125), cf.model(0.375)
    original = a.vertex()
    assert not np.array_equal(original, b.vertex())
    np.testing.assert_array_equal(a.vertex(), original)
    for k, size in enumerate((6, 21, 41, 56, 62, 63), 1):
        v = fc.vertex(a.d, k)
        assert v.shape == (size, size)
        np.testing.assert_allclose(v, v.T, atol=1e-14, rtol=0)
    with pytest.raises(ValueError):
        fc.vertex(0.25, 7)
    with pytest.raises(ValueError):
        fc.boltzmann(1.0, 64)


def test_preflight_and_rows():
    with pytest.raises(RuntimeError, match="duplicate"):
        fc.run_jobs((0, 1), True, lambda i: b"same", ce.measure)
    rows = [(i, fc.SMOKE_TICKS, np.zeros((2, 65), np.float32)) for i in fc.SMOKE]
    with pytest.raises(ValueError, match="kernels"):
        cf.analyse(rows, True)


def test_windows():
    curves = np.tile(fc.boltzmann(0.125, 256), (2, 1))
    curves[:, 3] += [1, 2]
    curves[:, 64] += 3
    curves[:, 65] += 100
    np.testing.assert_allclose(fc.excess(curves, 0.125), [[1, 4], [2, 5]])
    with pytest.raises(ValueError):
        fc.excess(curves[:, :64], 0.125)
    with pytest.raises(ValueError):
        fc.contrast(curves[:, :256])
