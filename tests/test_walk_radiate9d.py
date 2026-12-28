"""IB readout, spectral reference, controls, event times and diagnostic checks."""

from hashlib import sha256

import pytest

np = pytest.importorskip("numpy")

from experiments import walk_radiate9c_diagnosis as diag
from experiments import walk_radiate9d as run
from simtheory import radiation_readout as rr
from simtheory.contracts import walk_radiate as law


def test_registration_and_input_tamper(tmp_path):
    run.freeze()
    copy = tmp_path / "plan"
    copy.write_bytes(run.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration drift"):
        run.freeze(copy)
    assert sha256((diag.ROOT / "runs/2026-12-27_walk_radiate9c_REGISTRATION.md").read_bytes()).hexdigest() == diag.PIN


def incidence(n):
    g = np.zeros((2 * n * n, n * n))
    c = np.zeros((n * n, 2 * n * n))
    for i in range(n * n):
        y, x = divmod(i, n)
        east, north = y * n + (x + 1) % n, (i + n) % (n * n)
        g[i, [i, east]] = (-1, 1)
        g[n * n + i, [i, north]] = (-1, 1)
        c[i, [i, n * n + east, north, n * n + i]] = (1, 1, -1, -1)
    return g, c


def test_oriented_contour_and_energy_independent_matrix():
    n = 10
    _, c = incidence(n)
    e = np.arange(2 * n * n) % 13 - 4.0
    b = np.arange(n * n) % 11 - 6.0
    j = np.arange(2 * n * n) % 7 - 2.0
    b1 = b - c @ e / 4
    e1 = e + c.T @ b1 - j
    actual = rr.advance(e.reshape(2, n, n), b.reshape(n, n), j.reshape(2, n, n))
    np.testing.assert_array_equal(actual[0].ravel(), e1)
    np.testing.assert_array_equal(actual[1].ravel(), b1)
    m = (e + e1) / 2
    for radius in [1, 2, 4]:
        cut = rr.Square(n, radius)
        mask = cut.mask()
        oriented = c.T @ mask.ravel()
        assert np.count_nonzero(oriented) == 8 * radius
        np.testing.assert_array_equal(rr.edge_weights(mask).ravel(), abs(c).T @ mask.ravel() / 2)
        total = cut.sides(m.reshape(2, n, n), b1.reshape(n, n)).sum()
        assert total == oriented @ (m * (abs(c).T @ b1) / 2)
        density = abs(c) @ (e**2) / 4 + 2 * b * b1
        assert cut.energy(e.reshape(2, n, n), b.reshape(n, n)) == mask.ravel() @ density
        work = mask.ravel() @ (abs(c) @ (m * j)) / 2
        assert cut.energy(*actual) - mask.ravel() @ density + total + work == 0


def test_projection_and_longitudinal_boundary_identity():
    n = 10
    g, c = incidence(n)
    index = np.arange(n * n)
    t = (c.T @ (index**2 % 17)).reshape(2, n, n)
    long = (g @ ((-1.0) ** index + index % 11)).reshape(2, n, n)
    mean = np.array([0.25, -1.25])[:, None, None]
    got_t, got_l, got_0, phi = rr.project(t + long + mean)
    for x, y in zip((t, long, mean), (got_t, got_l, got_0), strict=True):
        np.testing.assert_allclose(x, y, atol=1e-12, rtol=0)
    alpha = rr.edge_weights(rr.Square(n, 4).mask() - rr.Square(n, 2).mask())
    assert abs(np.sum(alpha * t * long)) > 1
    assert np.sum(phi * law.div(alpha * t)) == pytest.approx(-np.sum(alpha * t * long), abs=1e-10)


def test_fixed_beat_and_leakage():
    ticks = np.arange(102, 181)
    p = 19.7378021
    phase = 2 * np.pi * ticks / p
    u, v = (1 + np.cos(phase))[:, None], (2 - 3 * np.cos(phase) + np.sin(phase))[:, None]
    a, b, c, d = diag.beat_parts(u, v, ticks, p)
    assert a == pytest.approx(158)
    assert b == pytest.approx(-118.5)
    assert abs(c) > 1e-4 and abs(d) < 1e-20
    assert a + b + c + d == pytest.approx((u * v).sum())
    x = np.column_stack([u[:, 0], ticks % 7])
    assert diag.beat_parts(x, x, ticks, p).sum() == pytest.approx(np.sum(x * x))


def test_spectrum_against_single_step_and_nonuniform_history():
    n = 10
    g, c = incidence(n)
    j = np.zeros((4, 2 * n * n))
    j[0, 3], j[1, -20], j[2, 24], j[3, 15] = 0.25, 0.5, -0.75, 1.25
    j += np.arange(1, 5)[:, None] * (g @ (np.arange(n * n) % 7))
    e, b = np.zeros(2 * n * n), np.zeros(n * n)
    projection = np.linalg.pinv(c) @ c
    for t, row in enumerate(j, 1):
        b = b - c @ e / 4
        e = e + c.T @ b - row
        tr = projection @ e
        target = tr @ tr / 2 + 2 * b @ b - b @ (c @ tr) / 2
        h, band = run.spectrum(j[:t].reshape(t, 2, n, n), n)
        assert abs(h - target) < 1e-11
        assert 0 <= band <= h + 1e-15


def test_dc_nyquist_and_gradient_null_spectrum():
    n = 8
    x = (-1.0) ** np.arange(n)
    j = np.zeros((1, 2, n, n))
    j[0, 0] = 3.0
    j[0, 1] = x
    assert run.spectrum(j, n)[0] == pytest.approx(n * n / 2)
    _, null = run.controls(run.Drive(np.repeat(j, 3, 0), np.zeros((3, n, n))))
    assert run.spectrum(null.j, n)[0] < 1e-28
    np.testing.assert_allclose(-sum(law.div(v) for v in null.j), null.rho[-1], atol=1e-15)


def test_controls_static_and_free_receiver():
    q = 1 / 32
    j = np.zeros((4, 2, 8, 8))
    j[0, 0, 4, 4], j[2, 1, 5, 4], j[3, 0, 4, 5] = 0.125, -0.25, 0.0625
    primary = run.Drive(j, -np.cumsum([law.div(v) for v in j], axis=0))
    avg, null = run.controls(primary)
    np.testing.assert_allclose(avg.j.sum(0), j.sum(0))
    static = None
    for name, d in [("toy", primary), ("mean", avg), ("gradient", null)]:
        h = run.spectrum(d.j, 40)[0]
        r, static = run.receive(
            name, d, q, q * q * h, static if name == "mean" else None, size=40, end=14, radii=(2, 4)
        )
        if name == "gradient":
            assert all(run.null_gates(r).values())
        else:
            assert r.release > 0
        assert r.trace.shape == (10, 2, 4)


def test_first_passage_signed_discrete():
    assert run.half_time([0.4, -0.3, 0.25, 0.25, -0.5], 1.0) == 43
    assert run.half_time([0.5, -0.25, 0.75], 1.0) == 40
    assert run.half_time([0.2, 0.25], 1.0) is None


def test_no_fitting_when_ineligible():
    rows = [run.Result(q, 0.0, 0.0, 0.0, 0.0, 0.0, np.ones((1, 2, 4)) * q * q, 0.0) for q in run.LEVELS]
    assert run.scaling(rows, True)[0]
    assert run.scaling(rows, False) == (False, None, None)
    assert not run.scaling(rows[1:], True)[0]
    rows[1].trace *= -1
    assert not run.scaling(rows, True)[0]


def test_spectral_gate_boundaries():
    assert all(run.spectral_gates(1.0, 0.5, 0.05).values())
    assert not run.spectral_gates(1.0, 0.499, 0.0)["dominance"]
    assert not run.spectral_gates(1.0, 0.5, 0.051)["contrast"]
    assert not run.spectral_gates(1e-4, 1e-4, 0.0)["signal"]


def test_finite_guard_and_square_geometry():
    a = np.zeros((2, 8, 8))
    assert run.empty_rim(a)
    a[1, -2, 4] = 1e-200
    assert not run.empty_rim(a)
    with pytest.raises(ValueError, match="finite audit"):
        run.Audits(1.0).check("finite", np.nan)
    for r in [0, 4]:
        with pytest.raises(ValueError):
            rr.Square(8, r)


def test_postmortem_mean_control_front_from_two_launch_sites():
    """The registered zero guard is too close. No walk or receiver is replayed."""
    p = run.packet(16, run.angles(1, 16))[:, 8:10, 0]
    west = p.sum(axis=0) - 2 * p[2]
    a, b = (west**2).sum(axis=1)
    assert (a, b) == (62292301, 75268724)
    # On the straight west front only the last of 39 currents contributes.
    # Jx(-47,y)=-a/D and Jy(-46,y)=(a-b)/D, D=norm*4^39.
    assert (a - b) - (-b) + (-a) == 0
    den = float(1099510193681 * 4**39)
    ex0, ex1, ey = (v / den / 39 / 32 for v in (a, b, b - a))
    first = -((ey - ex1) + ex0) / 4
    assert first == 2.0**-157
    # One outermost copy of the scalar wave stencil per subsequent step.
    distance = (run.L // 2 - 1) - 47
    assert 2 + distance == 226 < run.END
    assert first * 4.0 ** (-distance) == 2.0**-605 > 0
