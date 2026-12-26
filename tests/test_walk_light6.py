"""Cross-check XB-6 without replaying the long contract histories in CI."""

import cmath
import math
from dataclasses import replace

import numpy as np
import pytest

from experiments import walk_light5 as old
from experiments import walk_light6 as xb
from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF


def test_frozen_plan_and_complete_design(tmp_path):
    xb.freeze()
    copy = tmp_path / "copy"
    copy.write_bytes(xb.REG.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration mismatch"):
        xb.freeze(copy)
    assert [(c.w, c.h, c.my, c.steps) for c in xb.PLANES] == [
        (40, 4, 0, 64),
        (4, 4, 0, 64),
        (8, 16, 1, 64),
        (8, 16, -1, 64),
    ]
    assert [(c.s, c.w, c.scale, c.steps) for c in xb.STRIPES] == [
        (2, 16, 1, 80),
        (2, 16, 2, 80),
        (3, 24, 1, 80),
        (3, 24, 2, 80),
    ]
    assert xb.MODES == (FULL, FEEDBACK_OFF, PHASE_OFF)
    with pytest.raises(ValueError, match="incomplete"):
        xb.score([], {})


@pytest.mark.parametrize("case", xb.PLANES)
def test_production_launch_and_four_yee_steps(case):
    kx, ky = case.k
    states = [xb.start(case, m) for m in xb.MODES]
    g = states[0]
    assert g.stripe == 0 and g.cfg.s == 2 and g.cfg.p == 44

    def p(x, y):
        return round(2**32 * math.cos(kx * x + ky * y))

    for i, edge in enumerate(g.e):
        x, y = i % case.w, i // case.w
        assert edge == (p(x, y) - p(x, y - 1), p(x - 1, y) - p(x, y))
        assert g.mesh.div(g.e, i) == 0
    e0, z = xb.project(case, g)
    assert abs(z / e0) < 1e-13
    u = math.cos(kx) + math.cos(ky)
    # u_vac = 1+(cos kx+cos ky)/2. H starts half a step before E.
    vac = [1.0, u / 2]
    for _ in range(3):
        vac.append((1 + u / 2) * vac[-1] - vac[-2])
    for t in range(1, 5):
        old_states = states
        states = [s.step() for s in states]
        full, off, phase = states
        assert off.e == phase.e and off.b == phase.b and not any(x or y for x, y in phase.j)
        assert (xb.project(case, off)[0] / e0).real == pytest.approx(vac[t], abs=1e-12)
        assert (full.e == off.e) == (t == 1)
        for a, b in zip(old_states, states, strict=True):
            f = b.B // a.B
            assert b.energy + b.work + b.external == f * f * (a.energy + a.work + a.external)
            for i, (_, _, left, down) in enumerate(a.mesh.near):

                def div(v, i=i, left=left, down=down):
                    return v[i][0] - v[left][0] + v[i][1] - v[down][1]

                assert b.rho[i] + div(b.j) == a.rho[i] * f
                assert div(b.e) == (0 if b.cfg.mode == FEEDBACK_OFF else b.rho[i] - b.B // 16)


@pytest.mark.parametrize("case", xb.CASES)
def test_predicted_lines_and_vacuum_series(case):
    assert xb.pole(case) == pytest.approx(case.center, abs=6e-10)
    for mode in xb.MODES:
        p = xb.predict(case, mode)
        assert p.accepts(p.ref)
        if mode != FULL:
            w = xb.vacuum(*case.k)
            direct = [math.cos(w * (t + 0.5)) / math.cos(w / 2) for t in range(case.steps + 1)]
            assert xb.reference(case, mode) == pytest.approx(direct, abs=1e-12)


def test_oblique_mirror_split_and_unstable_counterexample():
    ne, se = xb.PLANES[2:]
    assert xb.vacuum(*ne.k) == xb.vacuum(*se.k)
    assert xb.split_gate(0.009516729)
    assert not xb.split_gate(0) and not xb.split_gate(-0.009516729)
    growth = max(abs(np.linalg.eigvals(xb.tangent(math.pi / 6, 0, 2, FULL))))
    assert 1.0553 < growth < 1.0555


def test_blind_pencil_with_weak_neighbor_and_detuned_dominant():
    data = [
        0.13 + math.sin(0.567 * t + 0.3) + 0.22 * math.cos(0.438 * t) + 0.03 * math.sin(1.62 * t) for t in range(65)
    ]
    f = xb.spectral(data)
    assert f.frequency == pytest.approx(0.567, abs=1e-12)
    assert f.amplitude == pytest.approx(0.5, abs=1e-12)
    assert f.sound() and f.rms < 1e-12
    for bad in ([0.0] * 65, [1.0] * 64, [float("nan")] * 65, [1.0] * 65):
        with pytest.raises(ValueError):
            xb.spectral(bad)


def test_window_gate_is_independent_of_pole_and_quality():
    p = xb.predict(xb.PLANES[0], FULL)
    assert p.ref.frequency == pytest.approx(0.111339833, abs=6e-10)
    # The exact pole is *outside* the analytic estimator's narrow bracket here.
    assert p.omega > p.bounds[1] and not p.accepts(replace(p.ref, frequency=p.omega))
    for edge in p.bounds:
        assert p.accepts(replace(p.ref, frequency=edge))
    for bad in (replace(p.ref, rms=0.021), replace(p.ref, amplitude=0.09), replace(p.ref, modulus=0.98)):
        assert not p.accepts(bad)
        assert not replace(p, ref=bad).accepts(p.ref)
    assert not replace(p, omega=0.12).accepts(p.ref)


@pytest.mark.parametrize("case", xb.STRIPES)
def test_xb5_amplitude_and_tangent(case):
    grid = xb.start(case, FULL)
    prior = old.launch(case.s, case.w, 1, FULL)
    assert grid.e == tuple((a * case.scale, b * case.scale) for a, b in prior.e)
    if case.scale == 1:
        assert grid.state_root() == prior.state_root()
    assert xb.ideal_trace(case, True) == pytest.approx(xb.reference(case, FULL), abs=1e-12)
    assert xb.pole(case) == pytest.approx(old.prediction(case.s, case.w, 1, FULL) / old.Q, abs=1e-13)


def test_smooth_amplitude_decomposition():
    for low, high in zip(xb.STRIPES[::2], xb.STRIPES[1::2], strict=True):

        def injected(case):
            return [x + 0.00001 * math.sin(0.42 * t) for t, x in enumerate(xb.ideal_trace(case, False))]

        a = xb.residual(low, injected(low))
        b = xb.residual(high, injected(high))
        assert abs(a.quantized - b.quantized) < 1e-14
        assert a.finite > 0 and a.quantized > a.finite and abs(b.finite / a.finite - 4) < 0.001
        assert a.dw_finite + a.dw_quantized == pytest.approx(
            xb.spectral(injected(low)).frequency - xb.spectral(xb.reference(low, FULL)).frequency, abs=1e-12
        )
    assert xb.scaling_gate(4) and not xb.scaling_gate(1) and not xb.scaling_gate(8)


def test_packet_quadrature_and_width():
    weights = [math.comb(8, i) for i in range(9)]
    assert sum(w * w for w in weights) == 12870
    assert sum(w * w for w in weights[2:7]) == 12740
    assert sum(w * w * (i - 4) ** 2 for i, w in enumerate(weights)) * 15 == 16 * 12870
    for t, scale, fn in ((0, 2**30, math.cos), (5, -(2**31), math.sin), (10, 2**30, math.cos)):
        for r, (a, b) in enumerate(xb.packet(t)):
            v = sum(w * fn(2 * math.pi * (i + 4) * (r - 24) / 128) for i, w in enumerate(weights)) / 256
            assert a == -b == round(scale * v)
    assert xb.packet(6) == ((0, 0),) * 128


def test_signed_center_through_seam_and_direction_gates():
    centers = [xb.moment([1.0 if i == (50 + t) % 128 else 0 for i in range(128)]) for t in range(51)]
    assert xb.track(centers) == pytest.approx((1 / math.sqrt(2), 1))
    assert xb.track(centers[::-1])[0] == pytest.approx(-1 / math.sqrt(2))
    with pytest.raises(ValueError):
        xb.moment([0.0] * 128)
    with pytest.raises(ValueError):
        xb.track(centers[:-1])
    assert not xb.packet_gate(-0.469, 0.95, FULL)
    assert not xb.packet_gate(0.469, 0.69, FULL)
    assert not xb.packet_gate(0.495, 0.95, FULL)


def test_group_speed_against_neighboring_poles():
    def w(k):
        c = math.cos(k)
        roots = np.roots([1, -1 - c, 4 * c * c - 4 + 355 / 904 / 16 * c, -(1 + c) * (4 * c * c - 4)])
        return math.acos(max(roots) / 2)

    k = math.pi / 8
    d = 1e-5
    assert w(k) > xb.plasma(2)
    for mode in xb.MODES:
        f = w if mode == FULL else lambda a: 2 * math.asin(math.sin(a / 2) / math.sqrt(2))
        assert xb.speed(mode) == pytest.approx((f(k + d) - f(k - d)) / (2 * math.sqrt(2) * d), abs=1e-8)


def test_first_nonlinear_current():
    # The first current is zero. At step two the two departures contain
    # sin(2g e0) from opposite neighbors, replacing the tangent's 2g e0.
    e = [0.032, -0.011, 0.007, -0.019]
    smooth = xb.smooth(e.copy(), 3, 2)
    linear = xb.smooth(e.copy(), 3, 2, linear=True)
    assert smooth[1] == pytest.approx(linear[1], rel=0, abs=1e-15)
    angles = [2 * (355 / 904) * x for x in e]
    for r in range(4):
        delta = 9 / 256 * sum(a - math.sin(a) for a in (angles[r - 1], angles[(r + 1) % 4]))
        assert smooth[2][r] - linear[2][r] == pytest.approx(delta, rel=0, abs=1e-15)


def test_smooth_against_complex_scatter():
    # Scatter normalized spinors directly, including the stripe's carrier
    # reversal on both y hops. Use no Bloch variables or tangent equations.
    e = [0.03, -0.01, 0.014, -0.008, 0.001, 0.012, -0.02, -0.019]
    w = len(e)
    trace = xb.smooth(e.copy(), 2, 12)
    assert len(trace) == 13
    psi = [[1j**r * z for z in (1, -1j, 1, -1j)] for r in range(w)]
    theta = [0.0] * w
    b = [0.0] * w
    for row in trace[1:]:
        arrivals = [[0j] * 4 for _ in range(w)]
        for i in range(w):
            j = (i + 1) % w
            theta[i] -= (355 / 904) * e[i]
            u = cmath.exp(1j * theta[i]) / math.sqrt(2)
            a, d = psi[i][:2]
            c, f = psi[j][2:]
            arrivals[j][:2] = [(a + d) * u, (d - a) * u.conjugate()]
            arrivals[i][2:] = [(c + f) * u.conjugate(), (f - c) * u]
            b[i] += (e[j] - e[i]) / 2
        psi = arrivals
        for i in range(w):
            current = (abs(psi[(i + 1) % w][0]) ** 2 - abs(psi[i][2]) ** 2) / 64
            e[i] += b[i] - b[i - 1] - current
        assert row == pytest.approx(e, rel=0, abs=2e-14)


def test_linear_stripe_annihilated_by_cubic():
    # u is the sum of the forward and backward time shifts.
    c = math.cos(math.pi / 8)
    pulse = [math.cos(math.pi * r / 8) for r in range(16)]
    x = [row[0] for row in xb.smooth(pulse, 3, 24, linear=True)]
    q = [x[t + 2] + x[t - 2] + (4 * c**2 - 2) * x[t] for t in range(2, 23)]
    for i in range(1, len(q) - 1):
        residual = q[i + 1] + q[i - 1] - (1 + c) * q[i] + (355 / 904) * (9 / 64) * c * (x[i + 3] + x[i + 1])
        assert abs(residual) < 2e-13


@pytest.mark.parametrize("case", xb.PLANES)
def test_tangent_vs_real_space_spinor_difference(case):
    # Smooth *diagnostic* on the unreduced mesh. Differentiate both fields
    # at once, so dropping a longitudinal response cannot pass this test.
    y, x = np.indices((case.h, case.w))
    kx, ky = case.k
    wave = np.exp(1j * (kx * x + ky * y))
    dipole = wave.real
    pulse = np.array([dipole - np.roll(dipole, 1, axis=0), np.roll(dipole, 1, axis=1) - dipole])

    def evolve(scale):
        ex, ey = scale * pulse
        a, b, c, d = (z * (1j ** ((x - y) % 4)) for z in [1, -1j, 1, -1j])
        tx = ty = mag = np.zeros_like(ex)
        rows = []
        for _ in range(13):
            rows.append([np.mean(ex * wave.conj()), np.mean(ey * wave.conj())])
            tx, ty = tx - 355 / 904 * ex, ty - 355 / 904 * ey
            ux, uy = np.exp(1j * tx) / math.sqrt(2), np.exp(1j * ty) / math.sqrt(2)
            east, north = (a + b) * ux, (a - b) * uy
            west = np.roll(c + d, -1, axis=1) * ux.conj()
            south = np.roll(c - d, -1, axis=0) * uy.conj()
            a, b, c, d = np.roll(east, 1, axis=1), np.roll(north, 1, axis=0), west, south
            jx = (abs(east) ** 2 - abs(west) ** 2) / 64
            jy = (abs(north) ** 2 - abs(south) ** 2) / 64
            mag = mag - (np.roll(ey, -1, axis=1) - ey - np.roll(ex, -1, axis=0) + ex) / 4
            ex = ex + mag - np.roll(mag, 1, axis=0) - jx
            ey = ey + np.roll(mag, 1, axis=1) - mag - jy
        return np.array(rows)

    delta = 1e-5
    derivative = (evolve(delta) - evolve(-delta)) / (2 * delta)
    state = np.r_[derivative[0], np.zeros(11)]
    M = xb.tangent(kx, ky, 2, FULL)
    for fields in derivative:
        np.testing.assert_allclose(fields, state[:2], rtol=0, atol=2e-9)
        state = M @ state


def test_mutant_runner(capsys):
    from experiments import walk_light6_mutants as mutants

    assert len(set((a, b) for _, a, b, _ in mutants.EDITS)) == len(mutants.EDITS) >= 16
    assert mutants.main() == 0
    output = capsys.readouterr().out.splitlines()
    assert sum(s.startswith("KILL ") for s in output) == len(mutants.EDITS)
