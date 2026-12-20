"""Linearised Boltzmann theory for FHP-I: the wavenumber-dependent shear viscosity nu_B(k). Deterministic, no runs.

Suggested by ChatGPT's review of PR 32 (stage 1 of its next step). The Boltzmann (molecular chaos) collision map of
the ledger's collision rule is linearised about the uniform state at density d, giving a 6 x 6 Jacobian C; one tick
of a plane-wave perturbation exp(i k.x) is M(k) = D(k) C with D = diag(exp(-i k.c_i)) (collide, then stream). The
transverse (shear) eigenvalue lambda_T(k) gives

    nu_B(k) = -ln |lambda_T(k)| / k^2,      nu_B(0) = 1 / (12 d (1 - d)^3) - 1/8 = 0.665123 at d = 1/4.

This is the kinetic-theory baseline for "viscosity depends on wavelength": it contains no fluctuations, no ring
collisions and no long-time tails. Whatever the simulations show beyond it is beyond-Boltzmann physics.

Usage: python experiments/fhp_boltzmann_dispersion.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simtheory.fhp_obs import CVEC, KHAT, SQ3, D  # noqa: E402

from simtheory.contracts import lattice_gas as lg  # noqa: E402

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


def main() -> None:
    print(f"nu_B(0) = {NU0:.6f}; collision eigenvalues {np.round(np.sort(np.linalg.eigvals(jacobian()).real), 5)}")
    for L, m in ((64, 1), (128, 1), (512, 4), (512, 2), (512, 1), (1024, 1), (2048, 1)):
        k = kmag(L, m)
        vals = [nu_boltzmann(k, KHAT[d]) for d in ("q", "r", "q+r")]
        print(f"k = {k:.5f} (L {L}, m {m}): nu_B = {np.mean(vals):.6f} (spread over directions {np.ptp(vals):.1e}), "
              f"(nu0 - nu_B) / k^2 = {(NU0 - np.mean(vals)) / k ** 2:.3f}")


if __name__ == "__main__":
    main()
