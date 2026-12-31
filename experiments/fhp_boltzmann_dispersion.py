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

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from simtheory.fhp_obs import D as D, KHAT  # noqa: E402


from simtheory.fhp_boltzmann_dispersion import (  # noqa: E402
    NU0,
    collide_mean as collide_mean,
    jacobian,
    kmag,
    nu_boltzmann,
)


def main() -> None:
    print(f"nu_B(0) = {NU0:.6f}; collision eigenvalues {np.round(np.sort(np.linalg.eigvals(jacobian()).real), 5)}")
    for L, m in ((64, 1), (128, 1), (512, 4), (512, 2), (512, 1), (1024, 1), (2048, 1)):
        k = kmag(L, m)
        vals = [nu_boltzmann(k, KHAT[d]) for d in ("q", "r", "q+r")]
        print(f"k = {k:.5f} (L {L}, m {m}): nu_B = {np.mean(vals):.6f} (spread over directions {np.ptp(vals):.1e}), "
              f"(nu0 - nu_B) / k^2 = {(NU0 - np.mean(vals)) / k ** 2:.3f}")


if __name__ == "__main__":
    main()
