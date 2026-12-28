"""Independent small fixtures, differential replays and observer controls for KA."""
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256

import pytest

np = pytest.importorskip("numpy")

from experiments import grover_slab as run
from simtheory.contracts import grover_slab as law
from simtheory.contracts import walk_radiate as xb


def row(port=1, x=0):
    p = np.zeros((4, 1, 16, 8), object)
    p[:, 0, x + 8, 0] = [1 if i != port else -1 for i in range(4)]
    return p


def test_registration(tmp_path, monkeypatch):
    run.freeze()
    literal = "LAUNCH = (\n" + "".join("    " + str(r) + ",\n" for r in run.LAUNCH) + "\n".join([")", ""])
    assert literal in run.PLAN.read_text()
    path = tmp_path / "altered.md"
    path.write_bytes(run.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(run, "PLAN", path)
    with pytest.raises(ValueError, match="registration"):
        run.freeze()


def test_north_and_first_heat():
    g = law.Grid(16, 0, 3, 4)
    s = law.start(g, row())
    t = law.step(g, s)
    assert F(t.j[1, 0, 8, 0], t.d) == F(1, 4)
    assert F(t.e[1, 0, 8, 0], t.den) == -F(1, 4)
    assert np.count_nonzero(t.e) == 1 and not t.b.any() and not t.p.any()
    accounts = [F(a[0], 8 * t.den**2) for a in law.balances(g, t)]
    assert accounts == [0, -F(1, 2), F(1, 2), 0, 0, 0]
    u = law.step(g, t)
    assert F(u.p[1, 0, 8, 0], u.den) == F(7, 32)
    assert F(u.b[0, 8, 0], u.den) == -F(1, 16)
    assert F(u.heat[1, 0, 8, 0], 8 * u.den**2) == F(7, 8192)
    assert np.count_nonzero(u.heat) == 1
    # Stationary background remains fixed. A step cannot mutate its parent.
    assert not s.e.any()
    with pytest.raises(ValueError):
        s.e[0, 0, 8, 0] = 1


def test_east_plasma_boundary():
    for left, length, expected in ((0, 2, F(1, 4)), (1, 2, 0), (0, 1, 0)):
        g = law.Grid(16, left, length)
        t = law.step(g, law.step(g, law.start(g, row(0))))
        assert F(t.p[0, 0, 8, 0], t.den) == expected
        assert F(t.charge[0, 8, 0], t.den) == expected / F(4)
        assert F(t.charge[0, 9, 0], t.den) == -expected / F(4)
        assert not t.heat.any()


def test_unreduced_frozen_vacuum():
    """Compare every state plane with an actual square Radiator through link switches."""
    g = law.Grid(16, 0, 0)
    p = row(0)
    p[2, 0, 9, 4] = 1
    s = law.start(g, p)
    ref = xb.Radiator(16, 16, 0, True)
    u = ref.start(np.repeat(p, 16, axis=1))
    changed = False
    for _ in range(31):
        assert s.d == u.d == s.den
        for label in ("psi", "rho", "beta", "e", "a", "j", "b", "links", "k"):
            assert np.array_equal(np.broadcast_to(getattr(s, label), getattr(u, label).shape), getattr(u, label))
        assert np.array_equal(s.support, 2 * u.support)
        assert np.array_equal(s.total, 2 * u.total)
        assert np.array_equal(law.balances(g, s)[2], 2 * u.field)
        changed |= not np.array_equal(s.links, g.bias)
        s, u = law.step(g, s), ref.step(u)
    assert changed


@pytest.mark.parametrize("m", [0, 1, 5, 512])
def test_fraction_replay(m):
    """Drive a direct unscaled recurrence with a separate full-square field's J."""
    p = row(0)
    p[1, 0, 9, 4] = 2
    p[2, 0, 8, 0] = 3
    g = law.Grid(16, -2, 5, m)
    s = law.start(g, p)
    ref = xb.Radiator(16, 16, 0, True)
    u = ref.start(np.repeat(p, 16, axis=1))
    r = 1 - (F(1, m) if m else 0)
    x = y = b = px = py = np.full((16, 4), F(0), dtype=object)
    for _ in range(7):
        u = ref.step(u)
        s = law.step(g, s)
        assert np.array_equal(u.links[0:2, 0:1], s.links)
        jx, jy = u.j[:, 0] * F(1, u.d)
        # Explicit old-centered motion, then the cold kick.
        px = r * (px - x / 2) - x / 2
        py = r * (py - y / 2) - y / 2
        px[[i for i in range(16) if i not in range(6, 10)]] = F(0)
        py[[i for i in range(16) if i not in range(6, 11)]] = F(0)
        b = b + (y - np.roll(y, -1, 0)) / 4
        x = x + px / 4 - jx
        y = y + py / 4 + np.roll(b, 1, 0) - b - jy
        for expected, actual in zip((x, y, b, px, py), (*s.e[:, 0], s.b[0], *s.p[:, 0]), strict=True):
            assert np.array_equal(actual, expected * s.den)


def test_pin():
    p = row()
    p.fill(0)
    p[1, 0, 8, 0] = 1
    p[3, 0, 8, 0] = -1
    g = law.Grid(16, 0, 5, 256)
    s = law.start(g, p)
    for t in range(1, 9):
        s = law.step(g, s)
        assert np.array_equal(s.psi, 2**t * p)
        assert not any(a.any() for a in (s.e, s.b, s.j, s.charge, s.p, s.heat))


def test_light_cone_and_seam():
    a = row(0, 7)
    b = a.copy()
    b[:, 0, -1, 0] = [1, -1, 1, 1]
    g = law.Grid(16, -8, 6, 4)
    s, t = law.start(g, a), law.start(g, b)
    with pytest.raises(ValueError, match="guard"):
        run.guard(g, s)
    for tick in range(1, 6):
        s, t = law.step(g, s), law.step(g, t)
        inside = np.arange(tick, 15 - tick)
        for label in ("psi", "rho", "b", "e", "a", "p", "j", "charge", "heat"):
            assert np.array_equal(getattr(s, label)[..., inside, :], getattr(t, label)[..., inside, :])


def test_ledger_is_not_a_plug():
    g = law.Grid(16, 0, 3, 4)
    s = law.step(g, law.start(g, row()))
    t = law.step(g, s)
    with pytest.raises(ValueError, match="energy"):
        law.audit(g, replace(t, support=t.support + 1))
    # Even offsetting the global debit cannot conceal the local heat error.
    fake = t.heat.copy()
    fake[1, 0, 8, 2] += 1
    shift = np.array([0, 0, g.n, 0], object)
    with pytest.raises(ValueError, match="heat"):
        law.verify(g, s, replace(t, heat=fake, support=t.support - shift))


def test_inputs():
    for args in ((15, 0, 0), (16, 7, 2), (16, 0, -1), (16, 0, 2, -1), (16, 0, 0, 2), (16, 0, 3, True)):
        with pytest.raises(ValueError):
            law.Grid(*args)
    p = row()
    bad = p.copy()
    bad[1, 0, 1, 2] = 1
    for psi in (bad, p.astype(float), p[:, 0], 0 * p):
        with pytest.raises(ValueError):
            law.start(law.Grid(16, 0, 0), psi)


@pytest.mark.parametrize("w", run.TONES)
def test_scattering_by_linear_system(w):
    """Independent matched finite difference solve, including heat directly."""
    z = np.exp(-1j * w)
    k = np.arccos(1 - 8 * np.sin(w / 2)**2)
    v = np.exp(1j * k)
    for length in (3, 5):
        slope = None
        for m in (0, 256, 512, 1024):
            nu = 1 / m if m else 0
            r = 1 - nu
            # Unknowns reflected, length interior amplitudes, transmitted.
            mat = np.zeros((length + 2, length + 2), complex)
            rhs = np.zeros(length + 2, complex)
            mat[0, 0:2] = [-1 / v, 1]
            rhs[0] = v
            mat[-1, -2:] = [1, -1 / v]
            coupling = (1 + r) / (2 * (z - r))
            for i in range(1, length + 1):
                mat[i, i - 1:i + 2] = [1, -2 * np.cos(k) - (z - 1) * coupling, 1]
            rhs[1] = -1
            out = np.linalg.solve(mat, rhs)
            q2 = np.linalg.norm((coupling + .5) * out[1:-1])**2
            incident = np.sin(k) / (8 * np.tan(w / 2))
            heat = (1 - r**2) * q2 / (8 * incident)
            R, T, A, S = run.predict(w, length, nu)
            assert np.allclose([R, T, A], [abs(out[0])**2, abs(out[-1])**2, heat], atol=2e-13, rtol=0)
            if not m:
                slope = q2 / (4 * incident)
                assert abs(S - slope) < 2e-12


def test_lock_and_flux():
    w = run.TONES[0]
    n = np.arange(run.FIRST, run.END)
    sample = np.cos(w * n + .37)
    data = np.column_stack((sample, -sample, 2 * sample, 2 * sample)) + 12
    out = run.lock(data, w)
    assert abs(out[0] - np.exp(-.37j)) < 1e-7
    assert abs(run.flux(out, 0) - 1) < 1e-7
    assert abs(run.flux(out, 1) + 1) < 1e-7
    data[0] += 1e7
    assert np.array_equal(out, run.lock(data, w))


def test_integer_fingerprint():
    a, b = sha256(), sha256()
    run.fingerprint(a, np.array([2**8192, -123], object))
    run.fingerprint(b, np.array([2**8192, 123], object))
    assert a.digest() != b.digest()


def polynomial(a, b):
    """Independent multiplication in all eight powers modulo z^8+1."""
    def full(v):
        return [*v, 0, -v[3], -v[2], -v[1]]

    product = [0] * 8
    for i, x in enumerate(full(a)):
        for j, y in enumerate(full(b)):
            product[(i + j) % 8] += x * y * (1 if i + j < 8 else -1)
    assert product == full(product[:4])
    return np.array(product[:4], object)


def local_density(s, i):
    """Eight times the column density in D² units, independently completed squares."""
    x, y = s.e[:, 0, i]
    c = s.e[1, 0, (i + 1) % 16] - y
    b = 8 * s.b[0, i] - c
    # Multiply by four before undoing the square completion.
    v = 16 * (polynomial(x, x) + polynomial(y, y)) + polynomial(b, b) - polynomial(c, c)
    for p, u, h in zip(s.p[:, 0, i], (x, y), s.heat[:, 0, i], strict=True):
        v += polynomial(2 * p - u, 2 * p - u) - polynomial(u, u) + 4 * h
    assert not (v % 4).any()
    return v // 4


@pytest.mark.parametrize("m", [0, 4, 256])
def test_column_energy(m):
    g = law.Grid(16, -1, 5, m)
    p = row(0)
    p[3, 0, 7, 4] = -2
    p[1, 0, 9, 0] = 1
    s = law.start(g, p)
    old = np.stack([local_density(s, i) for i in range(16)])
    for _ in range(22):
        t = law.step(g, s)
        pair = t.e[:, 0] + g.factor * s.e[:, 0]
        new = np.stack([local_density(t, i) for i in range(16)])
        flux = [4 * polynomial(t.b[0, i], pair[1, (i + 1) % 16]) for i in range(16)]
        work = np.zeros(4, object)
        for i in range(16):
            w = 4 * (t.den // t.d) * sum(polynomial(t.j[a, 0, i], pair[a, i]) for a in (0, 1))
            assert not (new[i] - g.factor**2 * old[i] + flux[i] - flux[i - 1] + w).any()
            work += w
        before = 2 * (s.den**2 // s.d) * s.k + s.support
        after = 2 * (t.den**2 // t.d) * t.k + t.support
        assert np.array_equal(after - g.factor**2 * before, 16 * work)
        s, old = t, new
