"""Offline H2 in the even singlet or spin-parity encoding. Energies in Eh unless marked."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import atan2, cos, erf, exp, fsum, hypot, isfinite, pi, sin, sqrt
from typing import NamedTuple

import numpy as np

from simtheory.contracts import reactive_md as rm

BOHR_A = 0.529177210544
EH_EV = 27.211386245981
GRID = (0.40, 0.50, 0.60, 0.70, 0.74144, 0.80, 0.90, 1.10, 1.40, 1.70, 2.00, 3.00)
# H 1s STO-3G, coefficients for normalized primitives (Georgia Tech basis notes, p. 15).
BASIS = ((3.42525091, 0.15432897), (0.62391373, 0.53532814), (0.16885540, 0.44463454))


class _Pair(NamedTuple):
    p: float
    center: float
    overlap: float
    kinetic: float


def _products(a: float, b: float) -> tuple[_Pair, ...]:
    """Weighted primitive products for AOs at a,b on one axis, in bohr."""
    rows: list[_Pair] = []
    for (alpha, ca), (beta, cb) in product(BASIS, repeat=2):
        p = alpha + beta
        mu = alpha * beta / p
        t = mu * (a - b) ** 2
        s = ca * cb * (2 * sqrt(alpha * beta) / p) ** 1.5 * exp(-t)
        rows.append(_Pair(p, (alpha * a + beta * b) / p, s, mu * (3 - 2 * t) * s))
    return tuple(rows)


def _boys0(t: float) -> float:
    return 1.0 if t == 0.0 else 0.5 * sqrt(pi / t) * erf(sqrt(t))


def _s(rows: tuple[_Pair, ...]) -> float:
    return fsum(row.overlap for row in rows)


def _h(rows: tuple[_Pair, ...], nuclei: tuple[float, ...]) -> float:
    """Kinetic plus attractions to all unit charges."""
    return fsum(
        t - 2 * s * sqrt(p / pi) * fsum(_boys0(p * (center - c) ** 2) for c in nuclei)
        for p, center, s, t in rows
    )


def _eri(left: tuple[_Pair, ...], right: tuple[_Pair, ...]) -> float:
    """Coulomb integral of two product densities, in chemists' order."""
    def term(a: _Pair, b: _Pair) -> float:
        rho = a.p * b.p / (a.p + b.p)
        return 2 * sqrt(rho / pi) * a.overlap * b.overlap * _boys0(rho * (a.center - b.center) ** 2)

    return fsum(term(a, b) for a, b in product(left, right))


def atom_energy() -> float:
    """One centre, one electron. No repulsion or ghost functions."""
    aa = _products(0.0, 0.0)
    return _h(aa, (0.0,)) / _s(aa)


@dataclass(frozen=True)
class Hamiltonian:
    i: float
    z: float
    x: float
    triplet: float  # lowest state outside the even sector

    def matrix(self) -> np.ndarray:
        return np.array([[self.i + self.z, self.x], [self.x, self.i - self.z]])

    def spectrum(self) -> tuple[float, float]:
        lo, hi = np.linalg.eigvalsh(self.matrix())
        return float(lo), float(hi)

    def angle(self) -> float:
        return atan2(-self.x, -self.z)

    def expectation(self, theta: float) -> float:
        """Apply Ry(theta) to |0> and contract the real statevector with H."""
        psi = np.array([cos(theta / 2), sin(theta / 2)])
        return float(psi @ self.matrix() @ psi)


def hamiltonian(r_a: float) -> Hamiltonian:
    """Fixed nuclei at 0 and r_a Å. The range also allows a dissociation check."""
    if isinstance(r_a, bool) or not isfinite(r_a) or not 0.4 <= r_a <= 20.0:
        raise ValueError("distance outside [0.4, 20] Å")
    r = r_a / BOHR_A
    aa, ab, bb = _products(0.0, 0.0), _products(0.0, r), _products(r, r)
    norm = _s(aa)
    s = _s(ab) / norm
    h0, h1 = (_h(rows, (0.0, r)) / norm for rows in (aa, ab))
    hg, hu = (h0 + h1) / (1 + s), (h0 - h1) / (1 - s)
    # U=(AA|AA), V=(AA|BB), W=(AA|AB), T=(AB|AB) for normalized contractions.
    u, v, w, t = (_eri(a, b) / norm**2 for a, b in ((aa, aa), (aa, bb), (aa, ab), (ab, ab)))
    jgg = (u + v + 4 * w + 2 * t) / (2 * (1 + s) ** 2)
    juu = (u + v - 4 * w + 2 * t) / (2 * (1 - s) ** 2)
    jgu = (u + v - 2 * t) / (2 * (1 - s * s))
    k = (u - v) / (2 * (1 - s * s))
    nuclear = 1 / r
    g2 = 2 * hg + jgg + nuclear
    u2 = 2 * hu + juu + nuclear
    return Hamiltonian((g2 + u2) / 2, (g2 - u2) / 2, k, hg + hu + jgu - k + nuclear)


@dataclass(frozen=True)
class SpinParity:
    """Coefficients in order II, ZI, IZ, ZZ, XX. Labels use q1 q0."""

    ii: float
    zi: float
    iz: float
    zz: float
    xx: float

    def matrix(self) -> np.ndarray:
        eye = np.eye(2)
        z = np.diag([1.0, -1.0])
        x = np.array([[0.0, 1.0], [1.0, 0.0]])
        return (self.ii * np.eye(4) + self.zi * np.kron(z, eye) + self.iz * np.kron(eye, z)
                + self.zz * np.kron(z, z) + self.xx * np.kron(x, x))

    def expectation(self, theta: float) -> float:
        state = paired_state(theta)
        return float(state @ self.matrix() @ state)


def spin_parity(r_a: float) -> SpinParity:
    """Keep one electron per spin block and both inversion sectors.

    In spin order gα,uα,gβ,uβ, prefix parities p1=1 and p3=0 are
    fixed. Keep q0=1 xor p0 and q1=p2, the two u occupations. Both
    exchanges are +K with α before β. The odd diagonal is triplet+K.
    """
    h = hamiltonian(r_a)
    odd = h.triplet + h.x
    return SpinParity((h.i + odd) / 2, h.z / 2, h.z / 2, (h.i - odd) / 2, h.x)


def paired_state(theta: float) -> np.ndarray:
    """exp[theta/2 (|11><00| - |00><11|)]|00>, prepared by Ry then CX."""
    if not isfinite(theta):
        raise ValueError("invalid angle")
    half = theta / 2
    return np.array([cos(half), 0.0, 0.0, sin(half)])


def energy(r_a: float) -> float:
    h = hamiltonian(r_a)
    return h.expectation(h.angle())


class Minimum(NamedTuple):
    r_a: float
    energy_eh: float
    depth_ev: float
    bracket_a: float


def minimum() -> Minimum:
    """Coarse global scan followed by a local bracket, independent of the 12-point table."""
    scan = [(energy(k / 100), k) for k in range(40, 301)]
    _, best = min(scan)
    if best in (40, 300):
        raise ValueError("minimum not bracketed")
    lo, hi = (best - 1) / 100, (best + 1) / 100
    ratio = (sqrt(5) - 1) / 2
    while hi - lo >= 1e-7:
        a, b = hi - ratio * (hi - lo), lo + ratio * (hi - lo)
        if energy(a) <= energy(b):
            hi = b
        else:
            lo = a
    r = (lo + hi) / 2
    e = energy(r)
    return Minimum(r, e, (2 * atom_energy() - e) * EH_EV, hi - lo)


def ledger_pair(r_a: float) -> Fraction:
    """Read the isolated H-H ledger potential in eV. No time step or quantum input."""
    if isinstance(r_a, bool) or not isfinite(r_a) or not 0.4 <= r_a <= 3.0:
        raise ValueError("distance outside the comparison interval")
    xyz = np.array([[0, 0, 0], [rm.x_int(r_a), 0, 0]], dtype=np.int64)
    pair = rm.ChemState(8 * rm.UNIT, np.array([rm.H, rm.H]), xyz, np.zeros_like(xyz))
    return Fraction(pair.forces().potential, rm.ONE)


def main() -> None:
    ref = 2 * atom_energy()
    print("R_A I_Eh Z_Eh X_Eh E0_Eh E1_Eh Ry_rad E_Ry_Eh V_Ry_eV V_ledger_eV difference_eV")
    exact_errors: list[float] = []
    circuit_errors: list[float] = []
    gaps: list[float] = []
    for r in GRID:
        h = hamiltonian(r)
        lo, hi = h.spectrum()
        d = hypot(h.z, h.x)
        theta = h.angle()
        value = h.expectation(theta)
        potential = (value - ref) * EH_EV
        ledger = float(ledger_pair(r))
        exact_errors.extend([abs(lo - (h.i - d)), abs(hi - (h.i + d))])
        circuit_errors.append(abs(value - lo))
        gaps.append(h.triplet - lo)
        print(f"{r:.5f}", *(f"{n:.12f}" for n in
              (h.i, h.z, h.x, lo, hi, theta, value, potential, ledger, potential - ledger)))
    print("max eigenvalue error, max Ry error, min triplet gap (Eh)", max(exact_errors), max(circuit_errors), min(gaps))
    result = minimum()
    print("2H (Eh)", ref, result)
    for name, length, depth in (("ledger parameters", float(rm.PAIRS[0].re), float(rm.PAIRS[0].De)),
                                ("rounded experiment", 0.741, 4.75)):
        print(name, "delta Å / %", result.r_a - length, 100 * (result.r_a / length - 1),
              "delta eV / %", result.depth_ev - depth, 100 * (result.depth_ev / depth - 1))


if __name__ == "__main__":
    main()
