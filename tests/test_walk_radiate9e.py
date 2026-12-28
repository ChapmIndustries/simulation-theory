"""JA regression, invariant, independent fixed-box and gate-boundary tests."""

from fractions import Fraction as Q
from itertools import pairwise

import pytest

np = pytest.importorskip("numpy")

from experiments import walk_radiate9e as run
from simtheory import local_radiation as lr


def test_pin(tmp_path):
    run.freeze()
    altered = tmp_path / "bad"
    altered.write_bytes(run.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration drift"):
        run.freeze(altered)


def test_ring_and_signed_crossings():
    # Explicit route and weights independent of source().
    route = [
        (3, 0),
        (3, 1),
        (3, 2),
        (2, 2),
        (2, 3),
        (1, 3),
        (0, 3),
        (-1, 3),
        (-1, 2),
        (-2, 2),
        (-2, 1),
        (-2, 0),
        (-2, -1),
        (-1, -1),
        (-1, -2),
        (0, -2),
        (1, -2),
        (2, -2),
        (2, -1),
        (3, -1),
    ]
    portions = [
        2000,
        1951,
        1809,
        1588,
        1309,
        1000,
        691,
        412,
        191,
        49,
        0,
        49,
        191,
        412,
        691,
        1000,
        1309,
        1588,
        1809,
        1951,
    ]
    assert list(lr.SITES) == route
    n, k, q = 16, 8, 3
    original, zero = lr.source(n, q, 0)
    assert not zero.any()
    for t in range(1, 22):
        rho, j = lr.source(n, q, t)
        expected = np.zeros_like(j)
        for i, ((x, y), (u, v)) in enumerate(pairwise(route + route[:1])):
            charge = q * portions[(i - t + 1) % 20]
            assert rho[k + v, k + u] == charge
            if u != x:
                expected[0, k + y, k + min(u, x)] = charge * (u - x)
            else:
                expected[1, k + min(v, y), k + x] = charge * (v - y)
        assert np.array_equal(j, expected)
        if t == 20:
            assert np.array_equal(rho, original)


def test_stationary_charge():
    q = 4
    first, _ = lr.source(28, q, 0)
    w = lr.Receiver(q, True, cuts=(5, 6, 7), extent=10, end=4, start=1, half=20)
    assert w.raw.initial > 0 and w.ac.initial == 0 and (first == w.rho).all()
    for t in range(1, 5):
        frozen, j = lr.source(28, q, t, True)
        assert not j.any() and np.array_equal(frozen, first)
        w.step()
        assert not w.b.any() and (w.e == 4**t * w.p).all()
    for rows, changes in w.finish():
        assert all(not any(side) for r in rows for side in rows[r])
        assert not any(changes.values())


def test_local_removal():
    p, beta = lr.pinned(32, 2, 11)
    assert not lr.curl(p).any() and beta.sum() == -40000
    assert tuple(p[:, 16, 23]) == (-40, -80)
    assert tuple(p[:, 16, 16]) == (1960, 1920)
    e = p * 64
    e[1, 16, 18] += 17
    found = lr.remove(e, p, 64)
    assert np.count_nonzero(found) == 1 and found[1, 16, 18] == 17
    assert e[0, 16, 23] == -40 * 64


def test_source_free_includes_cut():
    a = np.zeros((24, 24), dtype=object)
    j = np.zeros((2, 24, 24), dtype=object)
    lr.empty_shell(a, a, j, 5, 7)
    for field in (a, j[0], j[1]):
        for y, x in [(5, 0), (0, -5), (-7, 7), (6, -6)]:
            field[12 + y, 12 + x] = 1
            with pytest.raises(ValueError, match="source in annulus"):
                lr.empty_shell(a, a, j, 5, 7)
            field[12 + y, 12 + x] = 0


def test_collar_and_strict_cone():
    # 10+1+4+2 = 17. Equality is forbidden.
    with pytest.raises(ValueError, match="cone guard"):
        lr.Receiver(1, cuts=(5, 6, 7), extent=10, end=4, start=1, half=17)
    a = np.zeros((2, 18, 18), dtype=object)
    for y, x in [(1, 9), (16, 9), (9, 1), (9, 16)]:
        a[1, y, x] = 1
        with pytest.raises(ValueError, match="guard"):
            lr.collar(a)
        a[1, y, x] = 0
    with pytest.raises(ValueError, match="integer storage"):
        lr.collar(a.astype(float))


def test_exact_member_type():
    w = lr.Receiver(2, cuts=(5, 6, 7), extent=10, end=4, start=1, half=18)
    w.e[0, 14, 16] = float(w.e[0, 14, 16])
    with pytest.raises(ValueError, match="non-integer state"):
        lr.validate(w.e, w.b, w.rho, w.j, w.p, w.beta, 1, 5, 7, False)


def test_expansion_and_fixed_box():
    # Independent fixed-grid recurrence by slices, with zero exterior.
    w = lr.Receiver(3, cuts=(5, 6, 7), extent=10, end=12, start=5, half=28)
    with pytest.raises(ValueError, match="partial"):
        w.finish()
    e, _ = lr.pinned(56, 3, 10)
    b = np.zeros((56, 56), dtype=object)
    for t in range(1, 13):
        _, j = lr.source(56, 3, t)
        x, y = e
        b = 4 * b
        b[:-1, :-1] += x[1:, :-1] - x[:-1, :-1] + y[:-1, :-1] - y[:-1, 1:]
        e = 4 * e - 4**t * j
        e[0, 1:] += b[1:] - b[:-1]
        e[1, :, 1:] += b[:, :-1] - b[:, 1:]
        w.step()
        h = len(w.b) // 2
        assert np.array_equal(lr.core(e, h), w.e)
        assert np.array_equal(lr.core(b, h), w.b)
    (raw, d), (sub, dc) = w.finish()
    assert len(raw[5]) == 8
    assert d != dc and raw[5] != sub[5]
    assert sum(map(sum, sub[5])) - sum(map(sum, sub[7])) == dc[5, 7]
    w.ac.rows[5][0] = (1, 2, 3, 4)
    with pytest.raises(ValueError, match="integrated annulus"):
        w.finish()


def test_probe_geometry_and_norms():
    b = np.arange(400, dtype=object).reshape(20, 20)
    assert lr.probes(b, 4) == (213 + 214, 270 + 290, 205 + 206, 110 + 130)
    c = lr.CLOCK * 4
    assert lr.inner(c, c[5:] + c[:5]) == 0
    assert lr.purity([100 - 7 * x for x in c]) == 1
    assert lr.purity([1, -1] * 40) == 0
    assert lr.agreement(c, [-x for x in c]) == -1
    assert lr.agreement(c, [2 * x + 1 for x in c]) == Q(4, 5)
    with pytest.raises(ValueError, match="flat"):
        lr.purity([123] * 80)
    with pytest.raises(ValueError, match="flat"):
        lr.agreement(c, [0] * 80)


def test_direction_and_lag():
    cuts = (22, 30, 38)
    history = {
        (r, name): [lr.CLOCK[(i - 16 * k) % 20] for i in range(96)] for k, r in enumerate(cuts) for name in lr.NAMES
    }
    shapes, delays = lr.shape_scores(history, cuts)
    assert len(shapes) == 12 and len(delays) == 8
    assert all(a == 1 and b < Q(13, 20) for a, b in delays.values())
    assert all(run.probe_checks(shapes, delays).values())
    history[30, "S"] = history[22, "S"]
    checks = run.probe_checks(*lr.shape_scores(history, cuts))
    assert not checks["delay (22, 30, 'S')"]
    assert not checks["simultaneous (22, 30, 'S')"]


def test_separate_limits():
    assert lr.close(1, Q(41, 40), Q(1, 40))
    assert not lr.close(10, Q(1003, 100), Q(1, 40))  # absolute alone fails
    assert not lr.close(Q(1, 10), Q(11, 100), Q(1, 40))  # relative alone fails
    assert not lr.close(1, Q(39, 40), Q(1, 50))
    assert not run.flux_checks(2, 1, [Q(1, 1000)] * 4, 1, 1)["floor"]
    assert not run.flux_checks(2, 1, [1, -1, 1, 1], 1, 1)["sides"]
    assert not run.flux_checks(2, 0, [1] * 4, 1, 1)["raw"]
    assert not run.flux_checks(2, 1, [1] * 4, 0, 0)["halves"]
    assert not run.flux_checks(2, 1, [1] * 4, 1, Q(103, 100))["halves"]


def test_forecast_boundaries():
    assert all(run.probe_checks({0: Q(9, 10)}, {0: (Q(17, 20), Q(13, 20))}).values())
    eps = Q(1, 10**32)
    assert not any(run.probe_checks({0: Q(9, 10) - eps}, {0: (Q(17, 20) - eps, Q(13, 20) + eps)}).values())
    data = {q: {r: q * q * Q(17, 23) for r in run.CUTS} for q in (2, 3, 4)}
    assert run.sanity(data) == []
    data[3][30] += eps
    assert run.sanity(data) == ["scaling q=3 R=30"]
