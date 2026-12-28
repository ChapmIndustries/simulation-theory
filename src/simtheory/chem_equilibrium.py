"""Ideal-gas chemical equilibrium for ReactiveMD v0.1 hydrogen (H <-> H2), classical.

The prediction uses the contract's own integer pair tables, so it tests the dynamics
(does Newton's law on the ledger reach the equilibrium statistical mechanics says it
must?), not the choice of potential.

For N hydrogen atoms in volume V at temperature T, with a "molecule" meaning a pair
closer than r_b = w_on (1.10 A, the contract's bond window), the dilute-gas
law of mass action is

    N_H2 = N_H^2 / (2V) * I(T),     I(T) = integral_{r < r_b} 4 pi r^2 exp(-V(r)/kT) dr

and N_H + 2 N_H2 = N.  In the microcanonical run the energy E is fixed, not T; the
predicted state is the T at which

    E = 3/2 kT (N_H + N_H2 - 1) + N_H2 (3/2 kT + <V>_bound)

(translational energy of every free particle, minus the fixed centre of mass, plus each
molecule's relative kinetic energy and mean bond energy).
"""

from __future__ import annotations

import numpy as np

from simtheory.contracts import reactive_md as rm

KB_EV = 8.617333262e-5


def _trapezoid(y: np.ndarray, x: np.ndarray) -> float:
    """Trapezoid rule (np.trapezoid needs NumPy 2; the package allows 1.26)."""
    return float(((y[1:] + y[:-1]) * np.diff(x)).sum() / 2)


def _bound_grid(ptype: int = 0):
    t = rm.pair_tables(ptype)
    s = np.arange(len(t["VR"]), dtype=np.float64) / (1 << rm.TSHIFT)
    v = (t["VR"] - t["VA"]).astype(np.float64) / rm.ONE
    rb = float(rm.PAIRS[ptype].w_on)
    keep = (s > 0) & (s < rb * rb)
    return np.sqrt(s[keep]), v[keep]


def bound_integral(T: float) -> tuple[float, float]:
    """I(T) in A^3 and the Boltzmann mean bond energy <V> (eV) inside r_b."""
    r, v = _bound_grid()
    w = 4 * np.pi * r * r * np.exp(-v / (KB_EV * T))
    integ = _trapezoid(w, r)
    return integ, _trapezoid(w * v, r) / integ


def composition(T: float, n_atoms: int, volume: float) -> tuple[float, float, float]:
    """(N_H, N_H2, E in eV) at temperature T."""
    integ, vmean = bound_integral(T)
    c = integ / (2 * volume)
    nh = (-1 + np.sqrt(1 + 8 * c * n_atoms)) / (4 * c)
    nd = (n_atoms - nh) / 2
    e = 1.5 * KB_EV * T * (nh + nd - 1) + nd * (1.5 * KB_EV * T + vmean)
    return float(nh), float(nd), float(e)


def predict(energy_ev: float, n_atoms: int, volume: float) -> dict[str, float]:
    """Microcanonical prediction: bisect T so that composition(T) has energy E."""
    lo, hi = 300.0, 100000.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if composition(mid, n_atoms, volume)[2] > energy_ev:
            hi = mid
        else:
            lo = mid
    nh, nd, _ = composition(lo, n_atoms, volume)
    return {"T": lo, "N_H": nh, "N_H2": nd}
