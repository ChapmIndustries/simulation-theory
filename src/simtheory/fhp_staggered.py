"""Staggered momentum susceptibilities, vertices and damping."""

from __future__ import annotations

import math

import numpy as np

from simtheory import fhp_boltzmann_dispersion as bd
from simtheory import fhp_green_kubo as gk
from simtheory.contracts import lattice_gas as lg
from simtheory.fhp_obs import CVEC, SQ3, D

WAVE = {(0, "par"): (2, 1), (0, "perp"): (0, 1), (1, "par"): (1, 2), (1, "perp"): (1, 0),
        (2, "par"): (-1, 1), (2, "perp"): (1, 1)}


def _fd(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def _bisect(f, lo: float, hi: float) -> float:
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def gibbs(theta: float, d: float = D) -> tuple[float, float, float]:
    """(d0, d+, d-) of the generalised Gibbs state with density d and staggered momentum theta per site (in the
    integer units of staggered_momenta) on one axis: 2 d0 + 2 d+ + 2 d- = 6 d and 2 (d+ - d-) = theta."""
    if not (0 < d < 1 and abs(theta) < 2 * min(3 * d, 3 * (1 - d), 1)):
        raise ValueError("no state with this density and staggered momentum")

    def h_for(lam: float) -> float:
        return _bisect(lambda h: 2 * _fd(h) + 2 * _fd(h + lam) + 2 * _fd(h - lam) - 6 * d, -60, 60)

    def excess(lam: float) -> float:
        h = h_for(lam)
        return 2 * (_fd(h + lam) - _fd(h - lam)) - abs(theta)

    lam = _bisect(excess, 0.0, 60.0)
    h = h_for(lam)
    dp, dm = _fd(h + lam), _fd(h - lam)
    return (_fd(h), dp, dm) if theta >= 0 else (_fd(h), dm, dp)


def stress_scale(theta: float, d: float = D) -> float:
    """Predicted mean stress per site along j_a: 1.5 (d0 - d). Negative; about -theta^2 / 12 at d = 1/4."""
    return 1.5 * (gibbs(theta, d)[0] - d)


def vertex(d: float = D) -> float:
    """v in  stress per site = (v / 2) theta^2 + ...:  v = -(1 - 2d) / (16 d (1 - d)), evaluated numerically."""
    e = 1e-3
    return 2 * stress_scale(e, d) / e ** 2


def staggered_k(axis: int) -> np.ndarray:
    (alpha, beta), _ = gk.STAGGERED[axis]
    return np.array([math.pi * (alpha * a + beta * b) for a, b in lg.OFFSETS])


def wave_vector(axis: int, kind: str, m: int, box: int) -> np.ndarray:
    """Cartesian wave vector of exp(2 pi i m (a q + b r) / box)."""
    a, b = WAVE[(axis, kind)]
    # cell (q, r) sits at x = q + r/2, y = r sqrt3/2; the reciprocal vectors of q and r:
    gq, gr = np.array([1.0, -1 / SQ3]), np.array([0.0, 2 / SQ3])
    return 2 * math.pi * m / box * (a * gq + b * gr)


def d_boltzmann(axis: int, qvec: np.ndarray, d: float = D) -> float:
    """Diffusivity of staggered mode `axis` at small wave vector qvec (linearised Boltzmann)."""
    cv = np.array(CVEC)
    m = np.diag(np.exp(-1j * (staggered_k(axis) + cv @ qvec))) @ bd.jacobian(d)
    w, v = np.linalg.eig(m)
    weights = np.array(gk.STAGGERED[axis][1], dtype=float)
    slow = [i for i in range(6) if abs(w[i]) > 0.9]
    if not slow:
        raise ValueError("no slow mode at this wave vector")
    i = max(slow, key=lambda i: abs(weights @ v[:, i]) / np.linalg.norm(v[:, i]))
    if abs(w[i].imag) > 1e-9 or w[i].real > 0:
        raise ValueError("the staggered mode is not a purely decaying mode at this wave vector")
    return float(-math.log(abs(w[i])) / float(qvec @ qvec))


def d_limits(d: float = D) -> tuple[float, float]:
    """(D_par, D_perp) as q -> 0."""
    q = 2e-3
    ax = np.array(CVEC[0])
    return d_boltzmann(0, q * ax, d), d_boltzmann(0, q * np.array([-ax[1], ax[0]]), d)


def a_stag(d: float = D) -> float:
    dpar, dperp = d_limits(d)
    chi_s, chi = 4 * d * (1 - d), 3 * d * (1 - d)
    return 1.5 * vertex(d) ** 2 * chi_s ** 2 * (SQ3 / 2) / (16 * math.pi * math.sqrt(dpar * dperp) * chi)
