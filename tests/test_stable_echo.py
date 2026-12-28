"""XB-11b launch, measurement, solver and fatal-gate tests."""

from types import SimpleNamespace

import numpy as np
import pytest

from experiments import stable_echo as run
from simtheory import stable_echo as se


def test_frozen(monkeypatch, tmp_path):
    run.freeze()
    bad = tmp_path / "new-plan"
    bad.write_bytes(run.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(run, "PLAN", bad)
    with pytest.raises(ArithmeticError, match="changed"):
        run.freeze()


def test_offsets():
    for i, (x, y) in enumerate(((-3, -2), (2, 0))):
        data = run.illumination(i)
        assert data.dtype == object and not data[..., 1:].any()
        yy, xx = np.nonzero(data[..., 0].any(axis=0))
        assert (xx.min(), xx.max(), yy.min(), yy.max()) == (62 + x, 66 + x, 62 + y, 66 + y)
        assert len(xx) == 25
        center = (2, 1, -1, 3) if not i else (1, 2, 3, -2)
        assert list(data[:, 64 + y, 64 + x, 0]) == [16 * v for v in center]


def test_projection():
    b = np.zeros((128, 128, 4), object)
    b[61, 69, 0] = 7  # y=-3, x=5 on l=2
    v = np.stack([b, -b])
    s = SimpleNamespace(e=v, p=-v, b=b, den=3)
    nxt = SimpleNamespace(j=v, d=5)
    e, p, field, j = run.project(s, nxt)
    assert j.shape == (16, 128, 2)
    assert not np.delete(field, 2, axis=1).any()
    for i, k in enumerate(run.MODES):
        want = 7 * np.exp(-2j * np.pi * k * 5 / 128)
        assert abs(field[i, 2] - want / 3) < 1e-13
        assert np.allclose(e[i, 2], [want / 3, -want / 3])
        assert np.allclose(j[i, 2], [want / 5, -want / 5])
        assert np.array_equal(e[i], -p[i])


def test_refinement(monkeypatch):
    original = np.linalg.lstsq
    seen = []

    def perturb(a, b, rcond):
        x, resid, rank, vals = original(a, b, rcond=rcond)
        seen.append(b.copy())
        if len(seen) == 1:
            x[0] += 0.125j
        return x, resid, rank, vals

    monkeypatch.setattr(np.linalg, "lstsq", perturb)
    stats = se.Stats()
    a = np.diag([2, 3])
    x = se.solve(a, [2, 3], stats, "fix")
    assert len(seen) == 2 and np.allclose(seen[1], [-0.25j, 0])
    assert np.allclose(x, [1, 1]) and stats.rows["fix"][0] == 1


def test_condition():
    for a in (np.diag([1, 1e-7]), [[1, 0, 0], [1, 1e-9, 0]]):
        with pytest.raises(ArithmeticError, match="condition"):
            se.solve(a, [1, 1], se.Stats(), "bad")


def test_second_pass(monkeypatch):
    original = np.linalg.lstsq
    calls = []

    def sabotage(a, b, rcond):
        x, resid, rank, s = original(a, b, rcond=rcond)
        calls.append(None)
        if len(calls) == 2:
            s[-1] = s[0] / 2e6
        return x, resid, rank, s

    monkeypatch.setattr(np.linalg, "lstsq", sabotage)
    with pytest.raises(ArithmeticError, match="condition"):
        se.solve(np.eye(2), [1, 2], se.Stats(), "second")


def test_bad_rank_and_nan():
    with pytest.raises(ArithmeticError, match="rank"):
        se.solve(np.ones((2, 2)), [0, 0], se.Stats(), "singular")
    with pytest.raises(ArithmeticError, match="nonfinite"):
        se.solve(np.eye(2), [1, np.nan], se.Stats(), "nan")
    with pytest.raises(ArithmeticError, match="zero row"):
        se.solve(np.zeros((2, 4)), [0, 1], se.Stats(), "empty")
    assert not se.solve(np.eye(3), np.zeros(3), se.Stats(), "zero").any()


def test_original_units(monkeypatch):
    original = np.linalg.lstsq

    def wrong(a, b, rcond):
        x, resid, rank, s = original(a, b, rcond=rcond)
        x[0] += 1e-10
        return x, resid, rank, s

    monkeypatch.setattr(np.linalg, "lstsq", wrong)
    with pytest.raises(ArithmeticError, match="absolute residual"):
        se.solve([[1e6, 0, 0], [0, 1e-6, 0]], [1e6, 1e-6], se.Stats(), "data")


def test_stencil_rejection():
    # The assembled matrix omits both corners. Two passes still leave a defect.
    low, high = np.zeros(4), np.zeros(4)
    low[0], high[-1] = 0.3, -0.25
    with pytest.raises(ArithmeticError, match="relative residual"):
        se.solve(np.eye(4), np.ones(4), se.Stats(), "corner", (low, np.ones(4), high))


def test_forced_seam():
    # Work backwards from b: choose a compact force, check the entire solution
    # by substitution including both wrap entries.
    z, theta = 1.2 + 0.31j, -0.54
    j = np.zeros((128, 2), complex)
    j[0] = [0.5j, 1]
    j[-1] = [-0.7, 0.125j]
    stats = se.Stats()
    answer = se.forced(z, theta, 0.125, j, True, stats)
    assert abs(answer) > 0.01 and stats.rows["slab"][2] <= 1e-10


def test_split():
    layers = np.flatnonzero(se.incident_mask().ravel())
    assert list(layers) == list(range(64, 127))


def test_window():
    t = se.taper()
    assert len(t) == 48
    assert t[0] == 0 and abs(t[-1]) < 1e-20
    assert abs(t[13] - (1 - np.cos(26 * np.pi / 47)) / 2) < 1e-14
    assert abs(t.sum() - 23.5) < 1e-12


def test_hall_sign():
    assert abs(se.phase(1j, 1) - np.pi / 2) < 1e-14
    assert abs(se.phase(-1 + 1e-9j, -1 - 1e-9j) + 2e-9) < 1e-14
    z = np.exp(-0.754034j)
    for t in (0.125, 0.25):
        first = se.reflect(z, 0.71, t, se.Stats())
        mirror = se.reflect(z, -0.71, -t, se.Stats())
        assert abs(first - mirror) < 1e-12
        assert abs(se.phase(first, se.reflect(z, -0.71, t, se.Stats()))) > 1e-3


def test_continuum():
    # No artificial reflection in empty space. A cold slab at normal incidence
    # agrees with the two-interface geometric series for b.
    stats = se.Stats()
    w = 0.83
    assert abs(se.continuum(w, 0.45, 0.125, stats, u=0)) < 1e-12
    k = 2 * np.sqrt(w * w - 0.25)
    r0 = (2 - 4 * w / k) / (2 + 4 * w / k)
    trip = np.exp(2j * k * np.sqrt(2))
    target = r0 * (1 - trip) / (1 - r0**2 * trip)
    assert abs(se.continuum(w, 0, 0, stats) - target) < 1e-12
    plus = se.continuum(w, 0.7, 0.25, stats)
    minus = se.continuum(w, -0.7, -0.25, stats)
    assert abs(plus - minus) < 1e-12


def test_geometry():
    assert len(set(run.MODES)) == 16 and set(run.MODES) == {-k for k in run.MODES}
    assert (set(run.GUIDES), len(run.JOBS)) == ({4, 8}, 8)
    w = 0.754034
    for k in run.MODES:
        theta = run.theta(k)
        normal, ray, cont, delta, angular = se.geometry(w, theta)
        mag = 2 * w + delta
        alpha = np.pi / 4 - np.radians(normal)
        kx, ky = mag * np.cos(alpha), mag * np.sin(alpha)
        assert abs(kx - ky - theta) < 1e-12
        assert abs(np.sin(kx / 2)**2 + np.sin(ky / 2)**2 - 4 * np.sin(w / 2)**2) < 1e-12
        assert abs(ray - 45 + np.degrees(np.arctan2(np.sin(ky), np.sin(kx)))) < 1e-11
        assert abs(2 * w * np.sin(np.radians(cont)) - theta / np.sqrt(2)) < 1e-12
        assert np.isclose(mag - angular, 2**0.5 * np.arccos(2 * np.cos(w) - 1))


def test_fatal_exit(monkeypatch, capsys):
    def broken():
        raise ArithmeticError("rank")

    monkeypatch.setattr(run, "run", broken)
    with pytest.raises(ArithmeticError):
        run.main()
    assert "XB-11b FAIL" in capsys.readouterr().out
    monkeypatch.setattr(run, "run", lambda: False)
    assert run.main() == 1 and "XB-11b FAIL" in capsys.readouterr().out


@pytest.mark.parametrize("norm,error,ok", [(1e-10, 0, False), (1, 1e-5, True), (1, 1.01e-5, False)])
def test_echo_threshold(monkeypatch, norm, error, ok):
    results = {(m, i): ({16: None, -16: None},) for m in run.GUIDES for i in (0, 1)}
    monkeypatch.setattr(se, "echo", lambda *args: (norm, error))
    assert run.transients(results, se.Stats()) == ok
