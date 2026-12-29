"""RM-3 analytical controls only. No trajectories or measured composition enter."""

from __future__ import annotations

from functools import cache
from math import isfinite, pi

import numpy as np

from simtheory import chem_shell
from simtheory.chem_equilibrium import KB_EV
from simtheory.contracts import reactive_bend as law

GRID = 10000
CUT = 11000
END = 17000
CORE_VOLUME = 4 * pi * (CUT / GRID) ** 3 / 3


@cache
def _mesh() -> tuple[np.ndarray, np.ndarray]:
    """Spherical midpoint weights and isolated switched v0.2 HH energies."""

    def potential(i: int) -> float:
        x = law.nearest((2 * i + 1) * law.Q, 2 * GRID)
        vr, va, _, _ = law.radial(0, x * x)
        return float(law.pair_energy(vr, va, law.S) / law.U)

    r = (np.arange(END) + 0.5) / GRID
    weights = 4 * pi * r * r / GRID
    energy = np.fromiter((potential(i) for i in range(END)), dtype=float, count=END)
    weights.setflags(write=False)
    energy.setflags(write=False)
    return weights, energy


def integrals(temperature: float) -> tuple[float, float, float]:
    """Return I_b, shell B2 in Å³ and the full energy integral in eV Å³."""
    if not isfinite(temperature) or temperature <= 0:
        raise ValueError("positive finite temperature required")
    dv, v = _mesh()
    x = -v / (KB_EV * temperature)
    w = dv * np.exp(x)
    bound = float(w[:CUT].sum())
    shell = -0.5 * float((dv[CUT:] * np.expm1(x[CUT:])).sum())
    return bound, shell, float((w * v).sum())


def pair_factor(atoms: int, volume: float, edge: float) -> float:
    """N choose 2 times Z_(N-2)/(V Z_N) for disjoint Mayer edges.

    Propagate Z_m/Z_(m-1) to avoid overflow from products of large
    partition factors. This model requires positive partition ratios.
    """
    if atoms < 2 or not isfinite(volume) or volume <= 0 or not isfinite(edge):
        raise ValueError("invalid matching inputs")
    prev = ratio = 1.0
    for m in range(2, atoms + 1):
        prev, ratio = ratio, 1 + (m - 1) * edge / (volume * ratio)
        if not isfinite(ratio) or ratio <= 0:
            raise ArithmeticError("invalid partition ratio")
    return atoms * (atoms - 1) / (2 * volume * prev * ratio)


def composition(box: int, temperature: float) -> tuple[float, float]:
    """Dimer count and total eV. A marked edge contributes I_b, not J."""
    bound, shell, energy = integrals(temperature)
    edge = bound - CORE_VOLUME - 2 * shell
    c = pair_factor(chem_shell.N, box**3, edge)
    return c * bound, chem_shell.A * temperature + c * energy


def benchmark(box: int) -> dict[str, float]:
    """Ideal RM-2 and shell-aware disjoint-graph predictions at fixed E."""
    lo, hi = 3000.0, 20000.0
    target = chem_shell.ENERGY
    if not composition(box, lo)[1] <= target <= composition(box, hi)[1]:
        raise ArithmeticError("energy outside registered bracket")
    for _ in range(64):
        t = (lo + hi) / 2
        if composition(box, t)[1] > target:
            hi = t
        else:
            lo = t
    t = (lo + hi) / 2
    count, total = composition(box, t)
    bound, b2, _ = integrals(t)
    ideal = chem_shell.predict(box)
    _, ideal_b2, _ = integrals(ideal["T"])
    return {
        "ideal_T": float(ideal["T"]),
        "ideal_n": float(ideal["n"]),
        "ideal_I": float(ideal["I"]),
        "ideal_B2s": ideal_b2,
        "mayer_T": t,
        "mayer_n": count,
        "mayer_I": bound,
        "mayer_B2s": b2,
        "mayer_E": total,
    }
