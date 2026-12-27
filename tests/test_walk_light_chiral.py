"""Independent checks on the DB algebra, quotient, estimator and decisions."""

from dataclasses import replace
from itertools import combinations, product
from math import cos, pi, sin

import numpy as np
import pytest

from experiments import walk_light_chiral as db
from simtheory import walk_light_cyclic as cycle
from simtheory.contracts.rational_phase_walk import FULL, PHASE_OFF
from simtheory.contracts.walk_light import Light, Mesh, Setup


def test_frozen_design(tmp_path):
    assert len(db.freeze()) == 12
    extra = tmp_path / "altered"
    extra.write_bytes(db.REG.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration mismatch"):
        db.freeze(extra)
    assert len(set(db.CASES)) == len(db.CASES) == 160
    for s, mode in product((1, 2), (FULL, PHASE_OFF)):
        seen = {(c.a, c.b) for c in db.CASES if (c.s, c.mode) == (s, mode)}
        assert len(seen) == 40
        assert {(8, 0), (0, 8), (4, -4), (4, 4), (4, -2), (2, -4)} <= seen
        for x, y in seen:
            assert {(-x, y), (x, -y), (y, x)} <= seen
    with pytest.raises(ValueError, match="incomplete"):
        db.score({}, [])


def pulse(a, b, w, h):
    # Independent real-space input. All sites are far from rounding ties.
    def p(x, y):
        return round((1 << 32) * cos(pi * ((a * x + b * y) % 32) / 16))

    return tuple((p(x, y) - p(x, y - 1), p(x - 1, y) - p(x, y)) for y in range(h) for x in range(w))


@pytest.mark.parametrize("a,b", [(8, 0), (4, 4), (8, -3), (3, 5), (-4, 2), (-3, -4)])
def test_period_and_yee(a, b):
    state = cycle.start(a, b, 1, FULL)
    mesh = Mesh(32, 32)
    ref = pulse(a, b, 32, 32)
    for i, near in enumerate(mesh.near):
        j = state.index(i % 32, i // 32)
        assert state.e[j] == ref[i]
        assert mesh.div(ref, i) == 0
        assert state.mesh.near[j] == tuple(state.index(k % 32, k // 32) for k in near)
    for i in range(32):
        lo, hi = cycle._cos_bounds(i)
        assert hi - lo <= 12
        assert cycle._plaquette(i, 32) == round(2**32 * cos(pi * i / 16))


@pytest.mark.parametrize("mode", [FULL, PHASE_OFF])
@pytest.mark.parametrize("a,b,w,h,ticks", [(5, -3, 32, 32, 4), (4, 2, 8, 16, 7), (4, -2, 8, 16, 7)])
def test_exact_lift_every_site(a, b, w, h, ticks, mode):
    cfg = Setup(Mesh(w, h), 44, 2, mode, ((1, 0),) * (w * h), 1, pulse(a, b, w, h))
    direct, small = Light.start(cfg), cycle.start(a, b, 2, mode)
    for t in range(ticks + 1):
        if t:
            direct, small = direct.step(), small.step()
        assert direct.t == small.t == t and direct.B == small.B
        assert small.energy == direct.energy * (1024 // (w * h))
        assert small.work == direct.work * (1024 // (w * h)) and direct.external == 0
        for i, particle in enumerate(direct.psi):
            x, y = i % w, i // w
            assert small.lift(x, y) == particle
            for field in ("e", "b", "j", "rho", "v"):
                assert getattr(small, field)[small.index(x, y)] == getattr(direct, field)[i]


def test_invalid_state():
    with pytest.raises(ValueError):
        cycle.start(0, 0, 1, FULL)
    with pytest.raises(TypeError):
        cycle.start(True, 2, 1, FULL)
    w = cycle.start(-3, 4, 2, FULL).step()
    with pytest.raises(ValueError, match="signed energy"):
        replace(w, work=w.work + 1)
    with pytest.raises(ValueError, match="charge or flux"):
        replace(w, b=(w.b[0] + 1, *w.b[1:]))
    with pytest.raises(ValueError, match="field scale"):
        replace(w, B=2 * w.B)


def det_check(c, w):
    # Independent centered 2x2 Schur complement, with no deflation.
    x, y = c.k

    def t(a, b):
        return np.array([-2 * sin(b / 2), 2 * sin(a / 2)])

    d = -4 * sin(w / 2) ** 2
    m = d * np.eye(2) + np.outer(t(x, y), t(x, y)) / 4
    C = cos((x - y) / 2)
    prod = 1.0
    for sign in (-1, 1):
        u = cos(w + sign * (x + y) / 2)
        q = 4 * u * (u - C) + 2 * (C**2 - 1)
        prod *= q
        v = t(w + sign * x, w + sign * y)
        m -= (355 / 904) * (c.s**2 / 256) * np.outer(v, v) / q
    return np.linalg.det(m) * prod / d


@pytest.mark.parametrize("s,a,b", db.ROWS)
def test_quintic_and_reflection(s, a, b):
    p, m = db.Case(s, a, b), db.Case(s, a, -b)
    x, y = p.k
    U, C = cos((x + y) / 2), cos((x - y) / 2)
    z, v, r = U**2 + C**2, C * U, (355 / 904) * (s**2 / 64)
    for w in (0.172, 0.679, 1.07, 2.31):
        fp, fm = db.secular(p, w)[0], db.secular(m, w)[0]
        assert fp == pytest.approx(det_check(p, w), abs=2e-12)
        assert fm == pytest.approx(det_check(m, w), abs=2e-12)
        u = cos(w)
        diff = 4 * (2 * u - 1 - v) * (3 * z - 2 - 4 * u * v)
        diff -= r * (6 * u**2 - 2 - z - 2 * u * v) + r**2 * (1 + u) / 2
        assert fm - fp == pytest.approx(sin(x) * sin(y) * diff, abs=2e-12)


def test_frozen_predictions_and_linear_symmetry():
    centers = db.freeze()
    results = {c: db.predict(c, centers) for c in db.CASES}
    for c, p in results.items():
        assert db.frequency_ok(p, p.ref)
        if c.mode == PHASE_OFF:
            assert p.ref.leak < 1e-10
            assert abs(p.w - p.ref.line.w) < 1e-10
        else:
            assert abs(det_check(c, p.w)) < 1e-10
    for x, y in combinations(db.CASES, 2):
        if db.degenerate(x, y):
            assert abs(results[x].w - results[y].w) < 1e-9
            assert abs(results[x].ref.line.w - results[y].ref.line.w) < 1e-9
    ne, se = (results[db.Case(2, 4, b)] for b in (2, -2))
    assert se.ref.legacy - ne.ref.legacy == pytest.approx(0.009424699, abs=1e-9)
    assert ne.ref.leak == pytest.approx(0.07273, abs=1e-5)
    assert se.ref.leak == pytest.approx(0.27281, abs=1e-5)


def test_coin_counterfactual():
    # Fractional channels. C* is identity on the rest vector, i on its complement.
    p = np.ones((4, 4)) / 4
    c = p + 1j * (np.eye(4) - p)
    assert np.allclose(c.conj().T @ c, np.eye(4))
    assert np.allclose(c @ np.ones(4), np.ones(4))
    for perm in ((1, 2, 3, 0), (0, 3, 2, 1)):
        assert np.array_equal(c, c[np.ix_(perm, perm)])
    # Uniform E, theta, real and imaginary fractional differences, per axis.
    g, n = 355 / 904, 4 / 64
    matrix = [[1, 0, 0, n / 2], [-g, 1, 0, 0], [0, 0, 0, -1], [-2 * g, 2, 1, 0]]
    for v in np.linalg.eigvals(np.asarray(matrix, dtype=float)):
        u = v.real
        assert abs(abs(v) - 1) < 1e-12
        assert 4 * u * (1 - u) == pytest.approx(g * n, abs=1e-12)


def test_blind_multitone_and_bad_records():
    t = np.arange(65)
    y = 0.3 * np.cos(0.32 * t) + np.sin(0.67 * t) + 0.02 * np.cos(1.9 * t)
    line = db.fit(y)
    assert line.sound() and abs(line.w - 0.67) < 1e-12
    assert abs(line.amplitude - 0.5) < 1e-12
    for bad in (np.zeros(65), y[:-1], y * np.nan, np.ones(65)):
        with pytest.raises(ValueError):
            db.fit(bad)


def test_gate_boundaries():
    x = db.Case(2, 4, 2)
    y = db.Case(2, 2, 4)
    z = db.Case(2, 4, -2)
    assert db.pair_check(x, y, (0, 0, 1e-9))
    assert not db.pair_check(x, y, (0, 0, 1.01e-9))
    assert db.pair_check(x, z, (0.01, 0.01, 0.0101999))
    assert not db.pair_check(x, z, (0.01, 0.01, 0.0102001))
    assert not db.pair_check(x, z, (0.01, 0.011, 0.01))
    assert not db.pair_check(x, z, (1e-5, 1e-5, -1e-5))
    assert db.split_ok(1e-4, 0) and not db.split_ok(1.01e-4, 0)
    assert not db.split_ok(float("nan"), 0)
    assert not db.Line(0.12, 1.0, float("inf"), 0.0).sound()


@pytest.mark.parametrize("a,b,shift", [(4, 2, 4), (5, -3, 16)])
def test_exact_diagonal_swap_and_half_turn(a, b, shift):
    """Compare integers, including link origins and the axial plaquette sign."""
    base, swap, turn = (cycle.start(x, y, 2, FULL) for x, y in ((a, b), (b, a), (-a, -b)))
    assert a * shift % 32 == 16
    # One site per translation class covers the torus. Each transform moves
    # the site, the plaquette and each directed edge to its own proper index.
    reps = {base.index(x, y): (x, y) for x, y in product(range(32), repeat=2)}
    assert len(reps) == base.size
    for tick in range(9):
        if tick:
            base, swap, turn = base.step(), swap.step(), turn.step()
        for i, (x, y) in reps.items():
            j = swap.index(y, x + shift)
            k = turn.index(1 - x, 1 - y)
            assert base.rho[i] == swap.rho[j] == turn.rho[k]
            assert base.b[i] == -swap.b[j] == turn.b[turn.index(-x, -y)]
            east, north, west, south = base.psi[i].weights
            assert swap.psi[j].weights == (north, east, south, west)
            assert turn.psi[k].weights == (west, south, east, north)
            for field in ("e", "v", "j"):
                ex, ey = getattr(base, field)[i]
                assert getattr(swap, field)[j] == (ey, ex)
                reversed_links = getattr(turn, field)
                assert reversed_links[turn.index(-x, 1 - y)][0] == -ex
                assert reversed_links[turn.index(1 - x, -y)][1] == -ey
