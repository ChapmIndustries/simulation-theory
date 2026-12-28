"""Single-fault sensitivity checks after the decision. No production trajectory."""

from dataclasses import replace

import pytest

np = pytest.importorskip("numpy")

from experiments import walk_radiate9d as run
from simtheory import radiation_readout as rr
from simtheory.contracts import walk_radiate as law


def miniature():
    j = np.zeros((3, 2, 8, 8))
    j[0, 0, 4, 4] = 1 / 8
    j[1, 1, 4, 5] = 1 / 8
    j[2, 0, 5, 4] = -1 / 16
    return run.Drive(j, -np.cumsum([law.div(i) for i in j], axis=0))


@pytest.mark.parametrize(
    ("fault", "audit"),
    [
        ("reverse_source", "continuity"),
        ("missing_spectral_phase", "source"),
        ("wrong_spectral_weight", "source"),
        ("faraday_sign", "work"),
        ("ampere_sign", "gauss"),
        ("drop_harmonic", "split"),
        ("leak_longitudinal", "split"),
        ("reverse_contour", "squares"),
        ("double_shared_b", "squares"),
        ("old_b", "squares"),
        ("use_endpoint_E", "squares"),
        ("omit_stagger", "squares"),
    ],
)
def test_local_fault(monkeypatch, fault, audit):
    drive = miniature()
    q = 1 / 32
    h = run.spectrum(drive.j, 40)[0] * q**2

    def measure():
        return run.receive("mini", drive, q, h, size=40, end=14, radii=(2, 4))[0]

    clean = measure()
    assert clean.release > 0 and clean.amplitude <= 0.01
    advance, split = rr.advance, rr.project
    sides, energy = rr.Square.sides, rr.Square.energy
    if fault == "reverse_source":
        drive.j = -drive.j
    elif fault == "missing_spectral_phase":
        h = run.spectrum(drive.j.sum(axis=0, keepdims=True), 40)[0] * q**2
    elif fault == "wrong_spectral_weight":
        h *= 2
    elif fault == "faraday_sign":

        def backwards(e, b, j):
            b = b + law.curl(e) / 4
            return e + law.dual(b) - j, b

        monkeypatch.setattr(rr, "advance", backwards)
    elif fault == "ampere_sign":
        monkeypatch.setattr(rr, "advance", lambda e, b, j: advance(e, b, -j))
    elif fault in ("drop_harmonic", "leak_longitudinal"):

        def bad_projection(v):
            t, l, m, p = split(v)
            if fault == "drop_harmonic":
                return t, l, 0 * m, p
            return t + l, 0 * l, m, p

        monkeypatch.setattr(rr, "project", bad_projection)
    elif fault in ("reverse_contour", "double_shared_b"):
        factor = -1 if fault == "reverse_contour" else 2
        monkeypatch.setattr(rr.Square, "sides", lambda self, m, b: sides(self, m, b) * factor)
    elif fault == "old_b":
        history = []

        def record(e, b, j):
            history.append(b)
            return advance(e, b, j)

        monkeypatch.setattr(rr, "advance", record)
        monkeypatch.setattr(rr.Square, "sides", lambda self, m, b: sides(self, m, history[-1]))
    elif fault == "use_endpoint_E":
        history = []

        def record_next(e, b, j):
            new, face = advance(e, b, j)
            history.append(split(new)[0])
            return new, face

        monkeypatch.setattr(rr, "advance", record_next)
        monkeypatch.setattr(rr.Square, "sides", lambda self, m, b: sides(self, history[-1], b))
    elif fault == "omit_stagger":

        def raw(self, e, b):
            return energy(self, e, b) + np.sum(self.mask() * b * law.curl(e)) / 2

        monkeypatch.setattr(rr.Square, "energy", raw)
    else:
        pytest.fail("unknown fault")
    # Only the declared audit counts. A crash or unrelated exception fails the test.
    with pytest.raises(ValueError, match="^" + audit + " audit "):
        measure()


def synthetic(q):
    trace = np.zeros((80, 2, 4))
    trace[10, 0] = trace[45, 1] = q**2 / 4
    return run.Result(q, 0.005, q**2, q**2, 0.0, q, trace, 0.0)


@pytest.mark.parametrize(
    ("fault", "decision"),
    [
        ("outer_too_soon", "lag"),
        ("outer_too_late", "lag"),
        ("reverse_one_side", "sides"),
        ("retain_energy", "escape"),
        ("miss_radius_agreement", "gap"),
    ],
)
def test_transport_fault(fault, decision):
    row = synthetic(1 / 32)
    assert all(run.transport(row, 1).values())
    if fault in ("outer_too_soon", "outer_too_late"):
        row.trace[:, 1] = np.roll(row.trace[:, 1], -10 if fault == "outer_too_soon" else 20, axis=0)
    if fault == "reverse_one_side":
        row.trace[10, 0] *= [-1, 3, 1, 1]
    if fault == "retain_energy":
        row.trace *= 0.8
    if fault == "miss_radius_agreement":
        row.trace[:, 1] *= 0.94
    assert not run.transport(row, 1)[decision]


def test_linear_instead_of_quadratic():
    rows = [synthetic(q) for q in run.LEVELS]
    assert run.scaling(rows, True)[0]
    for r in rows:
        r.trace /= r.q
    ok, slopes, _ = run.scaling(rows, True)
    assert not ok
    np.testing.assert_allclose(slopes, [1, 1], rtol=0, atol=1e-13)


@pytest.mark.parametrize("fault", ["empty", "cancelled_leak", "longitudinal_leak"])
def test_null_fault(fault):
    q = 1 / 32
    row = run.Result(q, 0.004, 0.0, 0.0, q**2 / 8, q, np.zeros((4, 2, 4)), 0.0)
    assert all(run.null_gates(row).values())
    if fault == "empty":
        row = replace(row, charge=0.0, long=0.0)
    if fault == "cancelled_leak":
        row.trace[:2, 0, 0] = [q**2, -(q**2)]
    if fault == "longitudinal_leak":
        row = replace(row, free_peak=q / 4)
    assert not all(run.null_gates(row).values())
