"""XB-11 examples, frozen differential checks and independent optical matching."""

from dataclasses import replace
from fractions import Fraction as F

import pytest

np = pytest.importorskip("numpy")

from experiments import walker_magnetized_plasma as run
from simtheory import diagonal_echo as ob
from simtheory import walker_plasma_optics as op
from simtheory.contracts import grover_slab as ka
from simtheory.contracts import lattice_em_magnetized as mag
from simtheory.contracts import walk_radiate as xb
from simtheory.contracts import walker_magnetized_plasma as law
from simtheory.contracts.lattice_em import DEN, MASS


def north():
    a = np.zeros((4, 1, 16, 8), object)
    a[:, 0, 8, 0] = [1, -1, 1, 1]
    return a


def localized():
    a = np.zeros((4, 16, 16, 8), object)
    a[:, 8, 8, 0] = [-1, 1, 1, 1]
    a[1, 8, 9, 4] = 1
    return a


def test_freeze(tmp_path, monkeypatch):
    run.freeze()
    path = tmp_path / "fake"
    path.write_bytes(run.PLAN.read_bytes() + b"!")
    monkeypatch.setattr(run, "PLAN", path)
    with pytest.raises(ValueError, match="fake"):
        run.freeze()
    assert law.RULE == 0x5250000C and xb.RULE == 0x52500008


def test_north_turn():
    g = law.Grid(16, 4, 4, 0, 3)
    s = law.start(g, north())
    t = law.step(g, s)
    assert F(t.j[1, 0, 8, 0], t.d) == F(1, 4)
    assert F(t.e[1, 0, 8, 0], t.den) == -F(1, 4)
    assert [F(v[0], 16 * t.den**2) for v in law.balances(g, t)] == [0, F(-1, 2), F(1, 2), 0, 0]
    r = law.step(g, t)
    assert [F(v, r.den) for v in r.p[:, 0, 8, 0]] == [F(-1, 17), F(4, 17)]
    assert F(r.b[0, 8, 0], r.den) == F(-1, 16)
    assert F(r.charge[0, 8, 0], r.den) == F(-1, 68)
    assert F(r.charge[0, 9, 0], r.den) == F(1, 68)
    assert not s.e.any()
    with pytest.raises(ValueError):
        t.e[0, 0, 0, 0] = 77
    for _ in range(4):
        r = law.step(g, r)


def test_unpaired():
    g = law.Grid(16, 8, 4, 0, 1)
    t = law.step(g, law.step(g, law.start(g, north())))
    assert not g.paired.any() and not t.p[0].any()
    assert F(t.p[1, 0, 8, 0], t.den) == F(1, 4)
    assert not t.charge.any()


def test_full_vacuum_switch():
    g = law.Grid(16, 4, 0, 0, 0, True)
    ref = xb.Radiator(16, 16, 0, True)
    p = localized()
    a, b = law.start(g, p), ref.start(p)
    switched = False
    for _ in range(9):
        a, b = law.step(g, a), ref.step(b)
        for k in ("psi", "rho", "beta", "e", "b", "a", "links", "j", "k"):
            np.testing.assert_array_equal(getattr(a, k), getattr(b, k))
        assert a.den == b.d and np.array_equal(a.support, 4 * b.support)
        assert np.array_equal(law.balances(g, a)[2], 4 * b.field)
        switched |= bool((a.links != g.bias).any())
    assert switched


@pytest.mark.parametrize("length", [0, 3, 5])
def test_old_limit(length):
    p = north()
    p[2, 0, 9, 4] = 1
    g, h = law.Grid(16, 4, 0, -1, length), ka.Grid(16, -1, length)
    a, b = law.start(g, p), ka.start(h, p)
    for _ in range(12):
        a, b = law.step(g, a), ka.step(h, b)
        for k in ("psi", "rho", "beta", "e", "b", "a", "links", "j", "k", "charge", "p"):
            np.testing.assert_array_equal(getattr(a, k), getattr(b, k))
        np.testing.assert_array_equal(law.balances(g, a), 2 * np.stack(ka.balances(h, b)[:5]))


@pytest.mark.parametrize(("density", "guide"), [(4, 4), (4, 8), (8, 4), (8, 8)])
def test_v04_and_local_fields(density, guide):
    """Each coefficient is a separately scaled old v0.4 integer pair."""
    g = law.Grid(16, density, guide, -2, 6, True)
    s = law.start(g, localized())
    turned = False
    for _ in range(5):
        t = law.step(g, s)
        for y, x in np.ndindex(g.ion.shape):
            nx, ny = [int(ok) * (MASS // density) for ok in g.active[:, y, x]]
            for k in range(4):
                px, py = s.p[:, y, x, k]
                ex, ey = s.e[:, y, x, k]
                ax, ay, q = mag.push((px, py, 1), ex, ey, nx, ny, 16 * MASS // (DEN * guide))
                turned |= bool(nx and ny and (ax != q * (px - ex) or ay != q * (py - ey)))
                assert q * t.p[0, y, x, k] == g.factor * ax
                assert q * t.p[1, y, x, k] == g.factor * ay
                curl = s.e[1, y, (x + 1) % 16, k] - ey - s.e[0, (y + 1) % 16, x, k] + ex
                assert 4 * t.b[y, x, k] == g.factor * (4 * s.b[y, x, k] - curl)
                dual = (t.b[y, x, k] - t.b[y - 1, x, k], t.b[y, x - 1, k] - t.b[y, x, k])
                for i, v in enumerate((ex, ey)):
                    expect = (
                        F(v, s.den) + F(dual[i], t.den) - F(t.j[i, y, x, k], t.d) + F(t.p[i, y, x, k], density * t.den)
                    )
                    assert expect == F(t.e[i, y, x, k], t.den)
        s = t
    assert turned


def test_modular_slab_and_guard():
    g = law.Grid(16, 4, 4, 0, 3, True)
    for y, x in np.ndindex((16, 16)):
        assert bool(g.ion[y, x]) == ((x + y) % 16 in (0, 1, 2))
        assert all(bool(a) == ((x + y) % 16 in (0, 1)) for a in g.active[:, y, x])
    s = law.start(g, localized())
    run.guard(g, s, run.boundary(g))
    bad = s.e.copy()
    bad[1, 4, 4, 0] = 1
    with pytest.raises(ValueError, match="guard"):
        run.guard(g, replace(s, e=bad), run.boundary(g))


def test_remote_change():
    # Same norm, two genuine parents, distant differences in the launch.
    g = law.Grid(16, 4, 4, -8, 16, True)
    a, b = localized(), localized()
    a[0, 3, 3, 0], b[2, 3, 3, 0] = 1, 1
    s, t = law.start(g, a), law.start(g, b)
    for _ in range(4):
        s, t = law.step(g, s), law.step(g, t)
        for name in ("psi", "e", "a", "j", "p", "links"):
            assert np.array_equal(getattr(s, name)[:, 8, 8], getattr(t, name)[:, 8, 8])
        for name in ("b", "rho", "charge"):
            assert np.array_equal(getattr(s, name)[8, 8], getattr(t, name)[8, 8])


def test_cancellation_not_enough():
    m = np.zeros((2, 2, 4), object)
    m[0, :, 3] = 1
    a = m.copy()
    a[0, 0, 3] = -1
    assert not xb.dot(m, a).any()
    with pytest.raises(ValueError, match="magnetic work"):
        law.zero_work(m, a)


def test_reject_bad_shapes_and_material():
    g = law.Grid(16, 4, 4, 0, 1)
    for bad in (north().astype(float), localized(), 0 * north()):
        with pytest.raises(ValueError):
            law.start(g, bad)
    for d, t in ((0, 4), (True, 4), (4, 3)):
        with pytest.raises(ValueError):
            law.Grid(16, d, t, 0, 1)
    p = north()
    p[2, 0, 8, 0] = F(1, 2)
    with pytest.raises(ValueError):
        law.start(g, p)


def test_float_forecast_and_taper():
    # Simple row has the same first two ticks even though it can switch later.
    e, p, j = op.forecast(north(), 0.25, 0.25)
    assert j[0, 1, 8] == pytest.approx(0.25)
    assert e[1, 1, 8] == pytest.approx(-0.25)
    np.testing.assert_allclose(p[2, :, 8], [-1 / 17, 4 / 17], atol=1e-14)
    signal = np.zeros((192, 2, 16))
    signal[0, 0, 0] = 1
    assert not op.lock(signal, 0.43).any()
    freq, _, rank, _ = op.measure(e, p, j)
    assert rank == (4, 3)
    np.testing.assert_allclose(freq, op.poles(0.25, 0.25), atol=1e-11, rtol=0)


@pytest.mark.parametrize("theta", [np.pi / 4, -np.pi / 4])
def test_direct_matching(theta):
    """Keep all E,p variables and solve the original equations without H."""
    for w in (0.754034, 0.965094):
        z = np.exp(-1j * w)
        angle = np.arccos((2 * np.cos(w) - 1) / np.cos(theta / 2))
        f, r = np.exp(1j * (np.array([angle, -angle]) - theta / 2))
        a = np.exp(1j * theta)

        def residual(v, z=z, a=a, f=f, r=r):
            b0, b1, b2 = v[:3]
            b = [(b0 - 1) / r + 1 / f, b0, b1, b2, f * b2]
            x, y = v[3:7], v[7:11]
            px, py = v[11:13], v[13:15]
            out = []
            for i in range(3):
                out.append(4 * (z - 1) * b[i + 1] + x[i] - y[i] - x[i + 1] + a * y[i + 1])
            for i in range(4):
                qx = qy = 0
                if i in (1, 2):
                    qx, qy = px[i - 1], py[i - 1]
                    out.extend(((z - 1) * qx + x[i] + (z + 1) * qy / 4, (z - 1) * qy + y[i] - (z + 1) * qx / 4))
                out.extend(
                    (
                        (z - 1) * x[i] - z * (b[i + 1] - b[i] + qx / 4),
                        (z - 1) * y[i] - z * (b[i] / a - b[i + 1] + qy / 4),
                    )
                )
            return np.array(out)

        base = residual(np.zeros(15))
        matrix = np.column_stack([residual(v) - base for v in np.eye(15)])
        amp = np.linalg.solve(matrix, -base)[0] - 1
        assert abs(amp - ob.reflect(z, theta)) < 1e-11


def test_independent_magnetized_energy():
    """Direct eight-power products, including a simultaneous guide and phase change."""

    def dot(a, b):
        out = np.zeros(8, object)
        for u, v in zip(a.reshape(-1, 4), b.reshape(-1, 4), strict=True):
            if not u.any() or not v.any():
                continue
            x = [*u, 0, *(-u[1:][::-1])]
            y = [*v, 0, *(-v[1:][::-1])]
            for i, xi in enumerate(x):
                for j, yj in enumerate(y):
                    out[(i + j) % 8] += xi * yj * (1 if i + j < 8 else -1)
        assert out[4] == 0 and np.array_equal(out[5:], -out[3:0:-1])
        return out[:4]

    g = law.Grid(16, 8, 4, -8, 16, True)
    s = law.start(g, localized())
    changed = False
    for _ in range(8):
        t = law.step(g, s)
        changed |= bool((t.links != s.links).any() and t.p.any())
        x, y = t.e
        curl = np.roll(y, -1, 1) - y + x - np.roll(x, -1, 0)
        field = 8 * (dot(t.e, t.e) + 4 * dot(t.b, t.b) - dot(t.b, curl))
        kinetic = dot(t.p, t.p - t.e)
        work = 8 * (t.den // t.d) * dot(t.j, t.e + g.factor * s.e)
        assert np.array_equal(field + kinetic + work, g.factor**2 * (s.total - s.support - 4 * (s.den**2 // s.d) * s.k))
        assert np.array_equal(field + kinetic + t.support + 4 * (t.den**2 // t.d) * t.k, t.total)
        s = t
    assert changed
