"""EA: independent seed, lift, observable, decision, conservation and map checks."""

from dataclasses import replace
from decimal import Decimal, localcontext
from math import cos, pi

import numpy as np
import pytest

from experiments import walk_instability as ea
from simtheory import walk_stability as st
from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF


def test_freeze(tmp_path):
    ea.freeze()
    for path in (ea.REG, ea.MAP):
        bad = tmp_path / path.name
        bad.write_bytes(path.read_bytes() + b" ")
        with pytest.raises(ValueError, match="registration mismatch"):
            ea.freeze(bad) if path == ea.REG else ea.freeze(original=bad)
    assert ea.CAP == 136 and ea.LAST == 400
    assert [(c.name, c.n, c.mx, c.my, c.s, c.target) for c in ea.CASES] == [
        ("U1", 48, 4, 0, 2, 0.05391),
        ("U2", 32, 2, 0, 2, 0.04619),
        ("U3", 32, 4, 0, 3, 0.07133),
        ("C1", 32, 4, 2, 2, 0),
    ]
    assert ea.MODES == (FULL, FEEDBACK_OFF, PHASE_OFF)


def test_gates():
    for c in ea.CASES[:3]:
        assert c.passes(0.9 * c.target) and c.passes(1.1 * c.target)
        assert not c.passes(0.8999 * c.target) and not c.passes(1.1001 * c.target)
        assert not c.passes(0)
    assert ea.CASES[-1].passes(0.0049999)
    assert not ea.CASES[-1].passes(0.005)
    assert ea.Fit(0, 0.02, 1, 0).good
    assert not ea.Fit(0, 0.0201, 1, 0).good


def test_window_boundaries():
    assert ea.window(None, 50, 3615, 2000) == (None, False)
    assert ea.window(None, 50, 3616, 2000) == (49, False)
    assert ea.window(49, 51, 0, 2000) == (49, False)
    assert ea.window(49, 52, 6327, 2000) == (49, False)
    assert ea.window(49, 53, 6328, 2000) == (49, True)
    assert ea.window(None, 55, 6328, 2000) == (54, True)


def test_seed():
    for c in ea.CASES:
        g = ea.launch(c, FULL)
        assert (g.cfg.p, g.cfg.q, g.cfg.s, g.mesh.w, g.mesh.h) == (44, 0, c.s, c.n, c.n)
        x, y = c.k

        def p(i, j, x=x, y=y):
            return round((1 << 30) * cos(i * x + j * y))

        for r, xy in enumerate(g.e):
            i, j = r % c.n, r // c.n
            assert xy == (p(i, j) - p(i, j - 1), p(i - 1, j) - p(i, j))
            assert g.mesh.div(g.e, r) == 0


def tile(c, mode):
    direct = ea.launch(c, mode, tile=True)
    return direct, ea.Wave.start(c, direct.cfg)


def test_projection():
    c = ea.CASES[-1]
    g, q = tile(c, FULL)
    kx, ky = c.k
    for _ in range(4):
        idx = np.arange(len(g.e))
        a = np.exp(-1j * (kx * (idx % g.mesh.w) + ky * (idx // g.mesh.w)))
        x, y = a @ np.array([(x / g.B, y / g.B) for x, y in g.e]) / len(a)
        wanted = (1 - np.exp(1j * ky)) * x + (np.exp(1j * kx) - 1) * y
        assert abs(ea.projection(c, q) - wanted) < 1e-18
        g, q = g.step(), q.step()


def test_equivalence():
    for c in ea.CASES:
        for mode in ea.MODES:
            g, q = tile(c, mode)
            for t in range(6):
                if t:
                    g, q = g.step(), q.step()
                q.check_lift(g)
                assert q.B == (1 << 44) * ea.F**t
                assert q.copies * sum(q.rho) * 64 == c.n**2 * c.s**2 * q.B
                assert q.copies * q.mesh.size == c.n**2
                for i, adj in enumerate(g.mesh.near):

                    def index(k, q=q, g=g):
                        return q.mesh.index(k % g.mesh.w, k // g.mesh.w)

                    assert q.mesh.near[index(i)] == tuple(map(index, adj))


def test_disconnections():
    c = ea.CASES[0]
    waves = [tile(c, mode)[1] for mode in ea.MODES]
    for t in range(1, 7):
        waves = [q.step() for q in waves]
        full, off, phase = waves
        assert off.work == phase.work == 0 and (off.e, off.b) == (phase.e, phase.b)
        assert all(p == (0, 0) for p in phase.j + phase.v)
        assert (full.e == off.e) == (t == 1)
        if t == 2:
            assert full.j == off.j and any(x or y for x, y in off.j)
            assert full.work != 0


def test_audits():
    _, w = tile(ea.CASES[1], FULL)
    w = w.step().step()
    with pytest.raises(ValueError, match="mobile total"):
        ea.tokens(w.mesh, 2, w.B, w.psi, (w.rho[0] + 1, *w.rho[1:]))
    with pytest.raises(ValueError, match="pair total"):
        ea.tokens(w.mesh, 2, w.B, (w.psi[0],) * len(w.psi), w.rho)
    with pytest.raises(ValueError, match="local Gauss"):
        ea.gauss(w.mesh, FULL, 2, w.B, w.e, (w.rho[0] + 1, w.rho[1] - 1, *w.rho[2:]))
    with pytest.raises(ValueError, match="signed energy"):
        replace(w, work=w.work + 1)
    with pytest.raises(ValueError, match="magnetic flux"):
        replace(w, b=(w.b[0] + 1, *w.b[1:]))


def test_blind_pencil():
    t = np.arange(81)
    y = np.cos(0.34 * t) + 0.004j * np.exp((0.051 + 0.21j) * t)
    f = ea.fit(y)
    assert f.good and f.rank == 3
    assert abs(f.gamma - 0.051) < 1e-11 and abs(f.omega - 0.21) < 1e-11
    assert abs(ea.fit(2e-7j * y).gamma - 0.051) < 1e-11
    assert abs(ea.fit(np.exp(0.035 * t)).gamma - 0.035) < 1e-11
    assert abs(ea.fit(np.cos(0.34 * t)).gamma) < 1e-11
    weak = np.cos(0.34 * t) + 0.0004j * np.exp((0.042 + 0.9j) * t)
    assert abs(ea.fit(weak).gamma) < 1e-11


def test_bad_trace():
    for bad in (np.zeros(35), np.full(40, np.nan), np.ones((40, 2))):
        with pytest.raises(ValueError, match="bad trace"):
            ea.fit(bad)
    assert not ea.fit(np.ones(32)).good and ea.fit(np.ones(33)).good


def test_control_record():
    c = ea.CASES[-1]
    rows = [
        ea.Record(
            c, m, 400, 400, m != PHASE_OFF, ("aa" if m == FULL else "bb") * 32, np.full(401, float(m == FULL)), "400"
        )
        for m in ea.MODES
    ]
    assert ea.controls(rows)
    assert not ea.controls([*rows[:2], replace(rows[2], fields="cc" * 32)])
    assert not ea.controls([*rows[:2], replace(rows[2], current=True)])
    with pytest.raises(ValueError, match="sample count"):
        ea.check_record(replace(rows[0], y=rows[0].y[:-1]))
    with pytest.raises(ValueError, match="incomplete histories"):
        ea.score(rows)


def test_quintic():
    with localcontext() as ctx:
        ctx.prec = 64
        for x, y in [(0.0, 0.0), (0.36, 0.36), (pi, 0.0), (-0.8, 0.22), (0.23, 0.61), (2.9, -2.4)]:
            for s in (1, 2, 3):
                p = st.quintic(Decimal(cos((x + y) / 2)), Decimal(cos((x - y) / 2)), s)
                m = ea.xb.tangent(x, y, s, FULL)
                for z in (0.38 + 0.64j, -1.2 + 0.44j, 1.3 - 0.24j):
                    exact = np.linalg.det(z * np.eye(13) - m)
                    got = np.polyval(np.array(p, float), z + 1 / z) * z**5 * (z - 1) ** 3
                    assert got == pytest.approx(exact, abs=3e-12, rel=3e-12)


def test_sturm_and_origin():
    assert st.stable_poly([1, 0, -8, 0, 16])
    assert st.stable_poly([1, -1, 0, 0])
    assert not st.stable_poly([1, 0, 1])
    assert not st.stable_poly([1, 0, -5])
    assert not st.stable_poly([1, 3])
    for s in (1, 2, 3):
        assert st.stable_at(0, 0, s)
        assert not st.stable_at(1e-7, 0, s)
        assert st.stable_at(1e-7, 1e-7, s)
        assert not st.stable_at(1e-7, -1e-7, s)
    assert ea.axis_rate(".01", 2) == pytest.approx(0.02285478, abs=1e-8)
    assert ea.axis_rate("1e-9", 2) / ea.axis_rate("1e-7", 2) == pytest.approx(0.1, rel=1e-5)


def test_grid_and_cuts():
    g = st.stable_grid(32, 2)
    assert g[20, 18] and not g[18, 16] and g[16, 16]
    assert np.array_equal(g, g.T)
    rev = (-np.arange(32)) % 32
    assert np.array_equal(g, g[rev][:, rev])
    assert ea.intervals(np.array([True, True, False, True, False, False, True, True])) == "-4:-3,-1,2:3"
    assert ea.intervals(np.zeros(8, bool)) == "none"
    for s in (1, 2, 3):
        small = st.stable_grid(8, s)
        for i in range(8):
            row = ea.raw_row((8, s, i))
            for j in range(8):
                assert bool(small[i, j]) == bool(row[j] < 1e-4)


def test_carrier():
    g, q = tile(ea.CASES[-1], FULL)
    g, q = g.step(), q.step()
    # The x component on the first site arrives from the negative-x neighbor.
    # An inverted x phase can still pass charge and magnetic checks.
    assert q.psi[0].psi == g.psi[0].psi
    q.check_lift(g)
