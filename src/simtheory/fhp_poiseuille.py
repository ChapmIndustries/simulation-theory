"""Forced channel flow, profile fit and viscosity estimates."""

from __future__ import annotations

import math

import numpy as np

from simtheory import fast
from simtheory.contracts import lattice_gas as lg

D = 0.25
RHO = 6 * D
NU0 = 1 / (12 * D * (1 - D) ** 3) - 1 / 8
DY = math.sqrt(3) / 2

W = 512

T = 30000
SKIP = 2
CHECK = 500
TIE_SEED = bytes.fromhex("5c" * 32)
CX = np.array([a + b / 2 for a, b in lg.OFFSETS])
UMAX = 0.05
CONFIG = f"fhp_poiseuille/1 W={W} T={T} SKIP={SKIP} D={D} tie={TIE_SEED.hex()[:8]} burn=8tau+200 force=3to0"


def totals(arr: np.ndarray) -> tuple[int, int, int]:
    m = p1 = p2 = 0
    for i, (a, b) in enumerate(lg.OFFSETS):
        n = int(((arr >> i) & 1).sum(dtype=np.int64))
        m += n
        p1 += a * n
        p2 += b * n
    return m, p1, p2


def fit_nu(
    j: np.ndarray, F: np.ndarray, skip: int = SKIP, *, spacing: float | None = None
) -> tuple[float, float, float]:
    """nu from j = G/nu + c1 y + c0 with G'' = -F (trapezoid). Returns (nu, wall_lo, wall_hi), walls from a
    plain quadratic fit (y measured from the lower wall row)."""
    H = len(j)
    if j.shape != F.shape or j.ndim != 1:
        raise ValueError("j and F must be 1-D arrays of equal length")
    if not 0 <= skip or H - 2 * skip < 4:
        raise ValueError("need at least 4 interior rows")
    if not np.all(np.isfinite(j)) or not np.all(np.isfinite(F)):
        raise ValueError("need finite profiles")
    if not np.any(F != 0):
        raise ValueError("zero forcing: the viscosity is not identifiable")
    dy = DY if spacing is None else spacing
    y = np.arange(1, H + 1) * dy
    S = np.zeros(H)
    G = np.zeros(H)
    for k in range(1, H):
        S[k] = S[k - 1] - 0.5 * (F[k] + F[k - 1]) * dy
        G[k] = G[k - 1] + 0.5 * (S[k] + S[k - 1]) * dy
    s = slice(skip, H - skip)
    X = np.vstack([G[s], y[s], np.ones(H - 2 * skip)]).T
    co, _, rank, _ = np.linalg.lstsq(X, j[s], rcond=None)
    if rank < 3:
        raise ValueError("rank-deficient fit")
    if co[0] <= 0:
        raise ValueError("non-positive curvature coefficient: no viscosity can be fitted")
    roots = np.roots(np.polyfit(y[s], j[s], 2))
    if len(roots) != 2 or np.any(np.abs(roots.imag) > 1e-9):
        lo = hi = float("nan")  # no real no-slip planes (diagnostic only)
    else:
        lo, hi = sorted(roots.real)
    return float(1 / co[0]), float(lo), float(hi)


def run(H: int, umax: float, seed: int, ticks: int = T, width: int = W) -> dict:
    Hy = H * DY
    F_target = 8 * NU0 * RHO * umax / Hy**2
    p = F_target / (2 * D * (1 - D))
    rng = np.random.default_rng([seed, H, int(round(umax * 1000))])
    arr = np.zeros((H + 2, width), dtype=np.uint8)
    for i in range(6):
        arr |= (rng.random((H + 2, width)) < D).astype(np.uint8) << i
    arr[0, :] = lg.OBSTACLE
    arr[H + 1, :] = lg.OBSTACLE
    fluid = (arr & lg.OBSTACLE) == 0
    m0, p10, p20 = totals(arr)
    flips = 0
    wall1 = wall2 = 0
    tau = Hy**2 / (math.pi**2 * NU0)
    burn = int(8 * tau) + 200
    jsum = np.zeros(H + 2)
    fsum = np.zeros(H + 2)
    n = 0
    for t in range(burn + ticks):
        bits, _ = fast.tie_bits_lazy(TIE_SEED, t, arr)
        arr, (i1, i2) = fast.step(arr, bits)
        wall1 += i1
        wall2 += i2
        mask = (rng.random(arr.shape) < p) & fluid & ((arr & 8) != 0) & ((arr & 1) == 0)
        arr[mask] ^= 9
        k = int(mask.sum())
        flips += k
        if t >= burn:
            fsum += 2 * mask.sum(axis=1)
            jsum += sum(CX[i] * ((arr >> i) & 1).sum(axis=1) for i in range(6))
            n += 1
        if t % CHECK == 0 or t == burn + ticks - 1:
            m, p1, p2 = totals(arr)
            if (m, p1, p2) != (m0, p10 + 2 * flips - wall1, p20 - wall2):
                raise RuntimeError(f"ledger mismatch at tick {t}: H={H} seed={seed}")
    j = (jsum / n / width)[1:H + 1]
    F = (fsum / n / width)[1:H + 1]
    nu, lo, hi = fit_nu(j, F)
    return {"H": H, "umax": umax, "seed": seed, "nu": nu, "wall_lo": lo, "wall_hi": hi,
            "wall_hi_nominal": (H + 1) * DY, "u_centre": float(j.max() / RHO), "F_cv": float(F.std() / F.mean()),
            "flips": flips, "ticks": burn + ticks, "ledger_checks": "exact",
            "config": CONFIG if (ticks, width) == (T, W) else f"{CONFIG} OVERRIDE T={ticks} W={width}"}

_T975 = (12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145,
         2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048,
         2.045, 2.042)


def tcrit(n: int) -> float:
    if not 2 <= n <= 31:
        raise ValueError(f"no t quantile tabulated for n = {n}")
    return _T975[n - 2]
