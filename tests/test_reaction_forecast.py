"""Independent checks of the prospective XB-12 power calculation."""

import math

import numpy as np
import pytest

from simtheory.reaction_forecast import forecast, phasor, point, shell
from simtheory.walk_landau7 import angles, packet


@pytest.mark.parametrize(
    "m,power", [(4, 0.0497328645), (6, 0.0758751023), (12, 0.168801156), (18, 0.336116353)]
)
def test_xb9g_published_unit_link(m, power):
    # Green-P column, runs/2026-12-28_walk_radiate9g.md, lower branch.
    analytic, integral = point(math.tau * m / 128)
    assert analytic == pytest.approx(power, rel=1e-8)
    assert integral == pytest.approx(analytic, rel=2e-13)


def test_circular_peak_pair():
    # k -> -k conjugates the cross kernel, so opposite quadratures
    # both have the sum of the two single-link powers.
    omega = math.tau * 6 / 128
    for handedness in (-1, 1):
        j = np.array([2, handedness * 2j]).reshape(2, 1, 1)
        assert shell(j, omega) == pytest.approx(8 * 0.0758751023, rel=1e-8)


def test_translation_phase_and_charge():
    j = np.array([[[1, 2j, 0], [1j, 0, 3]], [[0, 1j, 1], [2, -1j, 0]]])
    reference = shell(j, 0.41)
    assert reference > 0
    shifted = np.pad(j, ((0, 0), (4, 1), (3, 2)))
    assert shell((3 + 4j) * shifted, 0.41) == pytest.approx(25 * reference, rel=2e-13)


def test_no_power_from_a_discrete_gradient():
    # Mixed forward differences commute. A phase or indexing error in
    # just one curl arm destroys this cancellation.
    f = np.pad(np.array([[1, 3j], [2 - 1j, -4]]), 1)
    gradient = np.stack([np.diff(f, axis=a, append=0) for a in (1, 0)])
    assert shell(gradient, 0.52) < 1e-25


def _coin(psi):
    matrix = np.ones((4, 4)) / 2 - np.eye(4)
    return np.einsum("ab,bij->aij", matrix, psi)


def _signed_current(psi):
    # Scatter into the lower endpoint of each edge, with an extra
    # exterior row and column. Do not join opposite sides of the tile.
    e, n, w, s = 4 * abs(_coin(psi))**2
    q = len(e)
    j = np.zeros((2, q + 2, q + 2))
    j[:, 1:-1, 1:-1] = e, n
    j[0, 1:-1, :-2] -= w
    j[1, :-2, 1:-1] -= s
    return j


@pytest.mark.parametrize("q,period", [(16, 19.7378021), (32, 27.6335999)])
def test_two_mode_peak_from_rounded_packet(q, period):
    # Separate the two levels from the public integer packet by one
    # magnetic hop and a spectral projector, without rebuilding the
    # unrounded design. Cross terms are isolated with four phase probes.
    theta = angles(1, q)
    z0, z1 = np.exp(1j * theta[:2])
    p = packet(q, theta)
    psi = (p[..., 0].astype(float) + 1j * p[..., q // 4].astype(float)) / 2**20
    e, n, w, s = _coin(psi)
    phase = np.exp(1j * math.tau * (np.arange(q) - q // 2) / q)
    hopped = np.stack((
        np.roll(w, -1, 1), np.roll(s, -1, 0) * phase.conj(),
        np.roll(e, 1, 1), np.roll(n, 1, 0) * phase,
    ))
    a = (hopped - z1 * psi) / (z0 - z1)
    b = (hopped - z0 * psi) / (z1 - z0)
    real = (_signed_current(a + b) - _signed_current(a - b)) / 2
    imag = (_signed_current(a + 1j*b) - _signed_current(a - 1j*b)) / 2
    # Each component of the launch is rounded by at most half a unit
    # per real coordinate. Each projector has norm <= 2/|z0-z1|.
    # Cauchy-Schwarz bounds the L1 error of the port cross products.
    delta = 2 * q * math.sqrt(2) / (2**20 * abs(z0 - z1))
    bound = 8 * (math.sqrt(2) * delta + delta**2)
    peak = phasor(q)
    assert np.sum(abs(peak - (real + 1j * imag))) < bound
    predicted = forecast(q, 128)
    assert predicted > 0
    assert predicted == pytest.approx(shell(peak, math.tau / period, 256), rel=2e-12)
