"""Offline H2 and HeH+ in minimal bases. Energies in Eh unless marked."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from functools import lru_cache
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


Shell = tuple[tuple[float, float], ...]


def _products(a: float, b: float, left: Shell = BASIS, right: Shell = BASIS) -> tuple[_Pair, ...]:
    """Weighted primitive products for AOs at a,b on one axis, in bohr."""
    rows: list[_Pair] = []
    for (alpha, ca), (beta, cb) in product(left, right):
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


def _minimum(energy: Callable[[float], float], limit: float) -> Minimum:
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
    return Minimum(r, e, (limit - e) * EH_EV, hi - lo)


def minimum() -> Minimum:
    return _minimum(energy, 2 * atom_energy())


# VC: the heteronuclear case has no g/u inversion symmetry.
HE: Shell = ((6.36242139, 0.15432897), (1.15892300, 0.53532814), (0.31364979, 0.44463454))
HEH_GRID = (0.4, 0.5, 0.6, 0.7, 0.7743, 0.8, 0.9, 1.0, 1.2, 1.4, 1.7, 2.0, 3.0)
TERMS = ("II", "ZI", "IZ", "ZZ", "XX", "IX", "ZX", "XI", "XZ")


def helium() -> float:
    """Same-basis He(1s²) + H+, without ghosts."""
    a = _products(0, 0, HE, HE)
    return 2 * _h(a, (0, 0)) / _s(a) + _eri(a, a) / _s(a)**2


def heh_ao(r_a: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Normalized S, h, (ij|kl), nuclear energy in a.u. He at 0, H at R."""
    if isinstance(r_a, (bool, np.bool_)) or not isfinite(r_a) or not 0.05 <= r_a <= 20.0:
        raise ValueError("HeH+ requires 0.05 to 20 angstrom")
    r = r_a / BOHR_A
    pairs = (_products(0, 0, HE, HE), _products(0, r, HE, BASIS), _products(r, r))
    aa, bb = _s(pairs[0]), _s(pairs[2])
    norms = np.array([aa, sqrt(aa * bb), bb])
    ij = np.array([[0, 1], [1, 2]])
    s = (np.array([_s(a) for a in pairs]) / norms)[ij]
    h = (np.array([_h(a, (0, 0, r)) for a in pairs]) / norms)[ij]
    eri = np.empty((3, 3))
    for i, a in enumerate(pairs):
        for j in range(i + 1):
            eri[i, j] = eri[j, i] = _eri(a, pairs[j]) / (norms[i] * norms[j])
    return s, h, eri[ij[:, :, None, None], ij], 2 / r


def heh_lowdin(r_a: float) -> np.ndarray:
    """One opposite-spin pair. Row (beta i, alpha j), column (beta k, alpha l)."""
    s, h, eri, nuc = heh_ao(r_a)
    lam, v = np.linalg.eigh(s)
    c = (v / np.sqrt(lam)) @ v.T
    t = c.T @ h @ c
    g = np.einsum("pqrs,pi,qk,rj,sl->ijkl", eri, c, c, c, c)
    return np.kron(t, np.eye(2)) + np.kron(np.eye(2), t) + g.reshape(4, 4) + nuc * np.eye(4)


def heh_energy(r_a: float) -> float:
    return float(np.linalg.eigvalsh(heh_lowdin(r_a))[0])


@lru_cache(maxsize=1)
def heh_minimum() -> Minimum:
    return _minimum(heh_energy, helium())


def radii() -> tuple[float, float]:
    return round(heh_minimum().r_a, 6), 1.20


def rotation(a: float) -> np.ndarray:
    return np.array([[cos(a), -sin(a)], [sin(a), cos(a)]])


def _rhf_angle(h: np.ndarray) -> float:
    """Closed-shell energy is pi-periodic. Bracket the best of 128 directions."""
    def slope(a: float) -> float:
        u, v = rotation(a).T
        return float(np.kron(u, v) @ h @ np.kron(u, u))

    step = pi / 128
    a = np.arange(128) * step
    p = np.stack([np.cos(a)**2, np.cos(a)*np.sin(a), np.cos(a)*np.sin(a), np.sin(a)**2], axis=1)
    mid = int(np.argmin(np.sum((p @ h)*p, axis=1))) * step
    lo, hi = mid - step, mid + step
    if not slope(lo) <= 0 <= slope(hi):
        raise ValueError("unbracketed RHF")
    for _ in range(50):
        if slope(mid) < 0:
            lo = mid
        else:
            hi = mid
        mid = (lo + hi) / 2
    return mid


def pauli(term: str) -> np.ndarray:
    ops = {"I": np.eye(2), "X": np.array([[0., 1.], [1., 0.]]), "Z": np.diag([1., -1.])}
    return np.kron(ops[term[0]], ops[term[1]])


@dataclass(frozen=True)
class HeH:
    """Real RHF-orbital, two-spin model. Arrays are constructed on demand."""
    orbital: float
    coeff: tuple[float, ...]
    roots: tuple[float, ...]
    state: tuple[float, ...]
    theta: float
    phi: float

    def matrix(self) -> np.ndarray:
        return np.einsum("i,ijk->jk", self.coeff, [pauli(t) for t in TERMS])

    def concurrence(self) -> float:
        a, b, c, d = self.state
        return 2 * abs(a*d - b*c)

    def prepared(self) -> np.ndarray:
        u = rotation(self.phi)
        return np.kron(u, u) @ paired_state(self.theta)


@lru_cache(maxsize=32)
def heh(r_a: float) -> HeH:
    h = heh_lowdin(r_a)
    orbital = _rhf_angle(h)
    u = rotation(orbital)
    b = np.kron(u, u)
    k = b.T @ h @ b
    coeff = tuple(float(np.sum(pauli(t)*k) / 4) for t in TERMS)
    roots, states = np.linalg.eigh(k)
    psi = states[:, 0]
    if psi[0] < 0:
        psi = -psi
    m = psi.reshape(2, 2)
    d, w = np.linalg.eigh((m + m.T) / 2)
    i = int(np.argmax(abs(d)))
    if d[i] < 0:
        psi, d = -psi, -d
    v = w[:, i] if w[0, i] >= 0 else -w[:, i]
    return HeH(orbital, coeff, tuple(map(float, roots)), tuple(map(float, psi)),
               2 * atan2(d[1-i], d[i]), atan2(v[1], v[0]))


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
