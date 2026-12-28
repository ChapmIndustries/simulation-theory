"""Independent XB-11b observations from the unreduced cold equations."""

import numpy as np
import pytest

from simtheory import stable_echo as se


def _match(omega, theta, t):
    """Solve for 8 E, 4 p and 3 b unknowns, without a mobility or scalar stencil."""
    z = np.exp(-1j * omega)
    phase = np.exp(1j * theta)
    normal = np.arccos((2 * np.cos(omega) - 1) / np.cos(theta / 2))
    fwd, rev = np.exp(1j * (np.array([normal, -normal]) - theta / 2))

    def equations(v):
        e = v[:8].reshape(4, 2)  # -1,0,1,2
        p = v[8:12].reshape(2, 2)  # 0,1
        b = v[12:]  # -1,0,1
        sides = np.r_[1 / fwd + (b[0] - 1) / rev, b, fwd * b[2]]
        ampere = (z - 1) * e
        ampere[:, 0] -= z * (sides[1:] - sides[:-1])
        ampere[:, 1] -= z * (sides[:-1] / phase - sides[1:])
        ampere[1:3] -= z * p / 4
        kick = (z - 1) * p + e[1:3]
        kick[:, 0] += t * (z + 1) * p[:, 1]
        kick[:, 1] -= t * (z + 1) * p[:, 0]
        faraday = 4 * (z - 1) * b + phase * e[1:, 1] - e[:-1, 1] - e[1:, 0] + e[:-1, 0]
        return np.r_[ampere.ravel(), kick.ravel(), faraday]

    constant = equations(np.zeros(15, complex))
    matrix = np.column_stack([equations(col) - constant for col in np.eye(15, dtype=complex)])
    state, _, rank, _ = np.linalg.lstsq(matrix, -constant, rcond=None)
    assert rank == 15
    assert np.linalg.norm(equations(state)) < 1e-11
    return state[12] - 1


@pytest.mark.parametrize("theta,t", [(0.63, 0.125), (-0.91, 0.25)])
def test_full_match(theta, t):
    omega = 0.873
    expected = _match(omega, theta, t)
    got = se.reflect(np.exp(-1j * omega), theta, t, se.Stats())
    assert abs(got - expected) < 1e-11


def _advance(j, theta, t, slab):
    """Direct time stepping of projected fields with a prescribed link current."""
    e = np.zeros((49, 128, 2), complex)
    p = np.zeros_like(e)
    b = np.zeros((49, 128), complex)
    phase = np.exp(1j * theta)
    for n, source in enumerate(j):
        ex, ey = e[n].T
        curl = phase * np.roll(ey, -1) - ey - np.roll(ex, -1) + ex
        new = b[n + 1] = b[n] - curl / 4
        if slab:
            ax, ay = p[n, :2].T
            ux = ax - t * ay - ex[:2]
            uy = ay + t * ax - ey[:2]
            p[n + 1, :2, 0] = (ux - t * uy) / (1 + t * t)
            p[n + 1, :2, 1] = (uy + t * ux) / (1 + t * t)
        back = np.roll(new, 1)
        e[n + 1] = e[n] - source + p[n + 1] / 4
        e[n + 1, :, 0] += new - back
        e[n + 1, :, 1] += back / phase - new
    return e, p, b, j


@pytest.mark.parametrize("theta,t,defect", [(0.52, 0.125, 0.0), (-0.83, 0.25, 0.03)])
def test_forced_trace(theta, t, defect):
    left = np.zeros((48, 128, 2), complex)
    left[0, -4] = [1, 0.5j]
    left[3, -2] = [0.25 - 0.5j, 0.75]
    total = left.copy()
    total[1, -1] = [0.25j, -0.2]
    total[7, 0] = [0.5, 0.125j]
    total[9, 4] = [-0.25, 0.75]
    # Difference two time-domain experiments driven only from the left.
    scattered = _advance(left, theta, t, True)[2] - _advance(left, theta, t, False)[2]
    taper = np.sin(np.pi * np.arange(48) / 47) ** 2
    norm = np.linalg.norm(taper * scattered[:48, -1])
    assert norm > 1e-6
    record = _advance(total, theta, t, True)
    record[2][19, -1] += defect
    measured_norm, relative = se.echo(record, theta, t, se.Stats())
    assert abs(measured_norm / norm - 1) < 1e-10
    assert abs(relative - defect * taper[19] / norm) < 1e-10


def test_synthesis():
    # Synthetic, deterministic observer test only. No simulated ledger input.
    omega, theta, t = 0.873, -0.91, 0.25
    rng = np.random.default_rng(873)
    records = []
    for _ in range(2):
        j = np.zeros((48, 128, 2), complex)
        j[:, -6:] = rng.normal(size=(48, 6, 2))
        j[:, :6] = rng.normal(size=(48, 6, 2))
        records.append(_advance(j, theta, t, True))
    stats = se.Stats()
    r, ratio = se.synthesize(records, np.exp(-1j * omega), theta, stats)
    assert abs(r - _match(omega, theta, t)) < 1e-11
    assert abs(ratio - 1j * t / np.tan(omega / 2)) < 1e-11
    assert set(stats.rows) == {"optical", "local"}
