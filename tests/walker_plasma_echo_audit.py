"""Unregistered numerical postmortem of XB-11. Never changes a gate or verdict.

Use OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:. python tests/walker_plasma_echo_audit.py
to reproduce the first illumination. The audit function can also use the
same projected record retained by a diagnostic replay.
"""

from __future__ import annotations

import numpy as np

from experiments import walker_magnetized_plasma as run
from simtheory import diagonal_echo as ob

TERMINAL = "848eec5347dfeae3384071b4e396aa809e166cb976588efd03ae1e4325bb12c6"


def cyclic(lower, main, upper, y):
    """Two ordinary tridiagonal RHS and the scalar Schur complement at the seam."""
    a, b, c = list(map(complex, lower)), list(map(complex, main)), list(map(complex, upper))
    u = list(map(complex, y[:-1]))
    v = [0j] * len(u)
    v[0], v[-1] = a[0], c[-2]
    for i in range(1, len(u)):
        h = a[i] / b[i - 1]
        b[i] -= h * c[i - 1]
        u[i] -= h * u[i - 1]
        v[i] -= h * v[i - 1]
    u[-1] /= b[-2]
    v[-1] /= b[-2]
    for i in reversed(range(len(u) - 1)):
        u[i] = (u[i] - c[i] * u[i + 1]) / b[i]
        v[i] = (v[i] - c[i] * v[i + 1]) / b[i]
    seam = (complex(y[-1]) - a[-1] * u[-1] - c[-1] * u[0]) / (b[-1] - a[-1] * v[-1] - c[-1] * v[0])
    return np.array([x - d * seam for x, d in zip(u, v, strict=True)] + [seam])


def check(z, theta, current, slab):
    lower, main, upper, here, ahead = ob._operator(z, theta, slab)
    y = (here * current + ahead * np.roll(current, -1, axis=0)).sum(axis=1)
    i = np.arange(128)
    mat = np.diag(main)
    mat[i, i - 1], mat[i, (i + 1) % 128] = lower, upper
    direct = np.linalg.solve(mat, y)
    svd, _, rank, sig = np.linalg.lstsq(mat, y, rcond=None)
    tri = cyclic(lower, main, upper, y)
    if rank != 128:
        raise ArithmeticError("rank loss")

    def residual(x):
        diff = lower * np.roll(x, 1) + main * x + upper * np.roll(x, -1) - y
        return np.linalg.norm(diff) / np.linalg.norm(y)

    return (
        [x[-1] for x in (direct, svd, tri)],
        [
            sig[0] / sig[-1],
            residual(direct),
            residual(svd),
            residual(tri),
            np.linalg.norm(svd - tri) / np.linalg.norm(tri),
        ],
    )


def audit(record):
    print("POST HOC only. Same geometry, currents, contour, gate and taper. No rescoring.")
    print(
        "theta slab max_cond max_rhs_relative_residual(dense,svd,cyclic) max_rel_svd_cyclic dense_bad_bins(>1e-9) worst_bin"
    )
    for theta in run.TILTS:
        rec = record if theta > 0 else tuple(a.conj() for a in record)
        _, _, b, j = rec
        radius = np.exp(32 / 256)
        undo = radius ** np.arange(48)
        data = np.fft.fft(j / undo[:, None, None], n=256, axis=0)
        left = ((np.arange(128) + 64) % 128 - 64 <= -2)[:, None]
        spectra = np.empty((256, 3, 3), complex)
        diagnostics = np.empty((2, 256, 5))
        for k, current in enumerate(data):
            z = radius * np.exp(2j * np.pi * k / 256)
            spectra[k, 0], diagnostics[0, k] = check(z, theta, current * left, False)
            spectra[k, 1], diagnostics[1, k] = check(z, theta, current * ~left, True)
            spectra[k, 2] = spectra[k, 0] * ob.reflect(z, theta)
        for h, s in enumerate(diagnostics):
            print(theta, h, run.vector(s.max(axis=0)), int(sum(s[:, 1] > 1e-9)), int(s[:, 1].argmax()))
        inc, other, echo = np.fft.ifft(spectra, axis=0)[:48].transpose(1, 2, 0) * undo
        observed = b[:48, -1] - inc - other
        for method, p, q in zip(("dense", "svd", "cyclic"), echo, observed, strict=True):
            norm = np.linalg.norm(ob._taper() * p)
            print(theta, method, "echo norm", norm, "rel", np.linalg.norm(ob._taper() * (p - q)) / norm)
        print("original function", ob.echo(rec, theta))


if __name__ == "__main__":
    r = run.evolve(("O", 0))
    print("terminal", r[5])
    if r[5] != TERMINAL:
        raise RuntimeError("different terminal state")
    audit(r[-1])
