"""Residual stress decomposition and jackknife error."""

import numpy as np

from simtheory import fhp_tail_fourpoint as f

LAGS = np.arange(64, 257)
NAMES = ["QQ", "QR", "RQ", "RR", "JJ"]


def curves(width, acc, sums, samples, pairs):
    cov = acc / pairs - np.outer(sums, sums)[:, :, None] / samples**2
    j, q = f.coefficients(width)
    r = j - q

    def contract(a, b):
        return np.einsum("ci,cj,ijl->l", a, b, cov) / (2 * width**2 * f.fm.CHI)

    return np.array([contract(q, q), contract(q, r), contract(r, q),
                     contract(r, r), contract(j, j)])


def check(x, label):
    if not np.isfinite(x).all():
        raise ValueError(f"{label} nonfinite")
    errors = abs(x[:4].sum(axis=0) - x[4])
    bad = np.flatnonzero(errors > 1e-10)
    if bad.size:
        i = bad[0]
        raise ValueError(f"{label} lag={LAGS[i]} {NAMES}={x[:, i].tolist()} error={errors[i]}")
    return float(errors.max())


def jack(stack):
    reps = stack[1:]
    return np.sqrt(len(reps) - 1) * reps.std(axis=0)
