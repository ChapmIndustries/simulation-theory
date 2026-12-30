"""Independent STO-3G oracle and descriptive nuclear-motion checks for VC."""

from __future__ import annotations

from functools import lru_cache
from importlib.metadata import version
from math import sqrt

import numpy as np
from pyscf import ao2mo, fci, gto, scf
from scipy.linalg import eigh_tridiagonal

from simtheory.quantum import h2_curve as m

CM = 219474.63136314
MU = 1 / (1 / 7294.29954171 + 1 / 1836.152673426)
OBS = np.array([2010.183312e3, 89115533.66, 85258146.86]) / 29979.2458


def check(condition: object, name: str) -> None:
    if not condition:
        raise ValueError(name)


def errors(r: float) -> np.ndarray:
    mol = gto.M(atom=[("He", (0, 0, 0)), ("H", (0, 0, r / m.BOHR_A))],
                basis="sto-3g", unit="Bohr", charge=1, spin=0, verbose=0)
    ref = scf.RHF(mol).run(conv_tol=1e-13)
    check(ref.converged, "RHF convergence")
    c = ref.mo_coeff
    hcore = ref.get_hcore()
    e, _ = fci.direct_spin1.kernel(c.T @ hcore @ c, ao2mo.kernel(mol, c), 2, (1, 1),
                                   nroots=4, ecore=mol.energy_nuc())
    check(len(e) == 4, "PySCF roots")
    s, h, g, v = m.heh_ao(r)
    model = m.heh(r)
    b = m.rotation(model.orbital)
    u = np.kron(b, b)
    mat = u.T @ m.heh_lowdin(r) @ u
    a = np.array(model.state)
    return np.array([np.max(abs(s - mol.intor("int1e_ovlp"))), np.max(abs(h - hcore)),
                     np.max(abs(g - mol.intor("int2e", aosym="s1"))), abs(v - mol.energy_nuc()),
                     np.max(abs(np.sort(e) - model.roots)), abs(mat[0, 0] - ref.e_tot),
                     np.max(abs(mat - model.matrix())), abs(a[1]-a[2]),
                     min(np.max(abs(a-sign*model.prepared())) for sign in (-1, 1))])


def dimensions() -> None:
    singlet = np.array([[1, 0, 0, 0], [0, 1/sqrt(2), 1/sqrt(2), 0], [0, 0, 0, 1]])
    rows: list[np.ndarray] = []
    for r in m.radii():
        model = m.heh(r)
        k = model.matrix()
        col = k[:, 0]
        sv = np.linalg.svd(np.column_stack([np.eye(4)[:, 0], col, k @ col]), compute_uv=False)
        print("R, Krylov singular values, concurrence", r, sv, model.concurrence())
        print("RHF, correlation mEh", k[0, 0], 1000*(model.roots[0]-k[0, 0]))
        print("coeff", m.TERMS, model.coeff)
        print("state, theta, phi", model.state, model.theta, model.phi)
        check(sv[-1] > 1e-8 and model.concurrence() > 1e-5, "spin encoding")
        a = singlet @ m.heh_lowdin(r) @ singlet.T
        rows.append(np.kron(a, np.eye(3)) - np.kron(np.eye(3), a.T))
    vals = np.linalg.svd(np.vstack(rows), compute_uv=False)
    print("commutator singular values", vals)
    check(np.sum(vals > 1e-8) == 8, "common commutant")


@lru_cache(maxsize=8192)
def radial_sample(k: int) -> float:
    return m.heh_energy(k / 1000)


def levels(step: int, end: int) -> np.ndarray:
    """Grid in milliangstrom. Return energies in Eh, rows J=0,1 and columns v=0,1."""
    idx = range(100 + step, end, step)
    r = np.array(idx) / (1000*m.BOHR_A)
    pot = np.array([radial_sample(k) for k in idx])
    t = 0.5 / (MU*(step / (1000*m.BOHR_A))**2)
    roots = np.array([eigh_tridiagonal(pot + j*(j+1)/(2*MU*r**2) + 2*t,
                                       np.full(len(r)-1, -t), eigvals_only=True,
                                       select="i", select_range=(0, 1)) for j in (0, 1)])
    check(np.max(roots) < m.helium(), "unbound level")
    return roots


def lines(e: np.ndarray) -> np.ndarray:
    return CM*np.array([e[1, 0]-e[0, 0], e[1, 1]-e[0, 0], e[0, 1]-e[1, 0]])


def compare() -> None:
    print("PySCF", version("pyscf"))
    check(version("pyscf") == "2.15.1", "wrong PySCF")
    best = m.heh_minimum()
    ref = m.helium()
    tail = m.heh_energy(20) - ref
    print("He, minimum, residual at 20 A", ref, best, tail)
    check(0.4 < best.r_a < 3 and best.bracket_a < 1e-7 and best.depth_ev > 0
          and abs(tail) < 1e-7, "minimum or dissociation")
    print("R_A E0_Eh V_eV C | abs: S h eri nuc roots RHF reconstructed swap prep")
    table: list[np.ndarray] = []
    for r in sorted(set((*m.HEH_GRID, best.r_a, *m.radii()))):
        err = errors(r)
        table.append(err)
        a = m.heh(r)
        print(f"{r:.10f} {a.roots[0]:.12f} {(a.roots[0]-ref)*m.EH_EV:.8f} {a.concurrence():.8f}",
              *(f"{x:.2e}" for x in err))
    maxima = np.max(table, axis=0)
    print("max", maxima)
    check(np.all(maxima[:6] <= 1e-8) and np.all(maxima[6:] <= 1e-10), "reference mismatch")
    dimensions()
    fit = np.array([0.7743, 16456.24])
    calc = np.array([best.r_a, (ref-best.energy_eh)*CM])
    print("re A, De cm^-1: calc, fit, relative %", calc, fit, 100*(calc/fit-1))
    print("fit De eV", fit[1]/CM*m.EH_EV)
    for scale in (0.002, 0.001):
        d2 = (m.heh_energy(best.r_a-scale) + m.heh_energy(best.r_a+scale) - 2*best.energy_eh) / scale**2
        print("step A, curvature eV/A^2, local Morse a /A", scale, d2*m.EH_EV,
              sqrt(d2*m.EH_EV/(2*best.depth_ev)))
    print("mu in electron masses", MU, "observed rotation, R(0), P(1) cm^-1", OBS)
    fine = levels(1, 4000)
    coarse = levels(2, 4000)
    extended = levels(1, 6000)
    print("fine levels (Eh)", fine)
    print("coarse, fine, extended lines", lines(coarse), lines(fine), lines(extended))
    result = (4*lines(fine)-lines(coarse))/3
    print("Richardson cm^-1, residuals, %", result, result-OBS, 100*(result/OBS-1))
    print("max box shift cm^-1", max(abs(lines(fine)-lines(extended))))
    print("chemistry gate PASS")


if __name__ == "__main__":
    compare()
