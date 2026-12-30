"""Linearized FHP collision and Boltzmann shear dispersion."""

from __future__ import annotations

import math

import numpy as np

from simtheory.contracts import lattice_gas as lg
from simtheory.fhp_obs import CVEC, SQ3, D

NU0 = 1 / (12 * D * (1 - D) ** 3) - 1 / 8


def collide_mean(n: np.ndarray) -> np.ndarray:
    """Mean post-collision occupation of each channel when the six channels are independently occupied with
    probabilities n (molecular chaos), tie bit fair."""
    out = np.zeros(6)
    for s in range(64):
        p = 1.0
        for j in range(6):
            p *= n[j] if s >> j & 1 else 1 - n[j]
        for bit in (0, 1):
            o = lg.collide(s, bit)
            for i in range(6):
                if o >> i & 1:
                    out[i] += 0.5 * p
    return out


def jacobian(d: float = D) -> np.ndarray:
    """d(post-collision mean) / d(pre-collision mean) at the uniform state. The map is a polynomial of degree 1 in
    each n_j, so a central difference is exact up to rounding."""
    n0 = np.full(6, d)
    c = np.zeros((6, 6))
    for j in range(6):
        e = np.zeros(6)
        e[j] = 0.125
        c[:, j] = (collide_mean(n0 + e) - collide_mean(n0 - e)) / 0.25
    return c


def nu_boltzmann(k: float, khat: tuple[float, float] = (0.0, 1.0), d: float = D) -> float:
    cv = np.array(CVEC)
    kv = k * np.array(khat) / math.hypot(*khat)
    t = np.array([-kv[1], kv[0]]) / k
    m = np.diag(np.exp(-1j * (cv @ kv))) @ jacobian(d)
    w, v = np.linalg.eig(m)
    # the shear mode: among eigenvalues near 1 (hydrodynamic), the one whose eigenvector is transverse momentum
    hydro = [i for i in range(6) if abs(w[i]) > 0.9]
    i = max(hydro, key=lambda i: abs((cv @ t) @ v[:, i]) / np.linalg.norm(v[:, i]))
    return float(-math.log(abs(w[i])) / k ** 2)


def kmag(L: int, m: int) -> float:
    return 2 * math.pi * m / L * 2 / SQ3
