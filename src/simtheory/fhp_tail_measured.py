"""Measured-mode template geometry and kernel loading."""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import cast

import numpy as np

from simtheory import fhp_green_kubo as gk
from simtheory import fhp_staggered as st
from simtheory import fhp_tail_box as tb
from simtheory.fhp_obs import CVEC
from simtheory.fhp_obs import D as D

KMAX = 0.7
TEMPLATES = gk.ROOT / "runs" / "2026-12-13_fhp_tail_measured_templates.json.gz"
KERNEL_FILES = {"box3": Path(os.environ.get("ST_TAIL_KERNELS3", "/mnt/project-files/data/fhp_tail_box3_per_seed_kernels.npz")),
                "box1": Path(os.environ.get("ST_TAIL_KERNELS1", "/mnt/project-files/data/fhp_tail_box_per_seed_kernels.npz"))}

CHI, CHI_S, RHO = 3 * D * (1 - D), 4 * D * (1 - D), 6 * D
KAPPA3 = D * (1 - D) * (1 - 2 * D)
G_VERTEX, V_VERTEX = (1 - 2 * D) / (2 * (1 - D)), st.vertex(D)
_C = np.array(CVEC)
W_P = _C.T                                                    # (2, 6)
W_J = np.stack([_C[:, 0] * _C[:, 1], (_C[:, 0] ** 2 - _C[:, 1] ** 2) / 2])   # J_xy, J_n
W_TH = np.array([w for _, w in gk.STAGGERED], dtype=float)    # (3, 6)


def half_plane(L: int, kmax: float = KMAX) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Indices (m2, m1) into rfft2 output of one wave vector from each pair (k, -k), k != 0, |k| <= kmax, and the
    Cartesian vectors. Axis 0 of the cell array is r (index m2), axis 1 is q (index m1)."""
    rows: list[int] = []
    cols: list[int] = []
    ks: list[np.ndarray] = []
    for m1 in range(L // 2 + 1):
        for m2 in range(L):
            if m1 == 0 and not 0 < m2 < L / 2:
                continue
            if 2 * m1 == L and m2 > L / 2:
                continue
            images = [2 * math.pi / L * (a * tb.G_Q + b * tb.G_R) for a in (m1, m1 - L) for b in (m2, m2 - L)]
            k = min(images, key=lambda v: float(v @ v))
            if float(k @ k) <= kmax * kmax:
                rows.append(m2)
                cols.append(m1)
                ks.append(k)
    return np.array(rows), np.array(cols), np.array(ks)


def expected_vertex() -> np.ndarray:
    """Exact product-measure values of the eight static sums per mode and per cell: kappa_3 sum_i j_c,i b_i."""
    out = [KAPPA3 * float(W_J[0] @ (W_P[0] * W_P[1])), KAPPA3 * float(W_J[1] @ ((W_P[0] ** 2 - W_P[1] ** 2) / 2))]
    out += [KAPPA3 * float(W_J[c] @ W_TH[a] ** 2) for c in range(2) for a in range(3)]
    return np.array(out)


def _pair(xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Noise-unbiased estimate of sum over modes of Re(X Y*): average over pairs of different groups.
    xs, ys: (groups, modes, lags). Returns (lags,)."""
    n = len(xs)
    full = (xs.sum(axis=0) * ys.sum(axis=0).conj()).real.sum(axis=0)
    same = (xs * ys.conj()).real.sum(axis=(0, 1))
    return (full - same) / (n * (n - 1))


def template_from_groups(g: np.ndarray, L: int, part: str = "all") -> np.ndarray:
    """meas_L(t) from group propagators (groups, 7, modes, lags). Each stored wave vector stands for k and -k."""
    xx, yy, xy, yx = g[:, 0], g[:, 1], g[:, 2], g[:, 3]
    o_xy = _pair(xx, yy) + _pair(xy, yx)
    o_n = 0.5 * (_pair(xx, xx) + _pair(yy, yy) - _pair(xy, xy) - _pair(yx, yx))
    stag = cast(np.ndarray, sum(_pair(g[:, 4 + a], g[:, 4 + a]) for a in range(3)))
    n = L * L
    pre_o, pre_s = G_VERTEX ** 2 * CHI / RHO ** 2 / n, V_VERTEX ** 2 * CHI_S ** 2 / (2 * CHI) / n
    if part == "ord":
        return pre_o * (o_xy + o_n)
    if part == "stag":
        return pre_s * stag
    return pre_o * (o_xy + o_n) + pre_s * stag   # twice the half plane, half for the mean of two stresses


def jack_se(full: float, reps: np.ndarray) -> float:
    n = len(reps)
    return float(math.sqrt((n - 1) / n * ((reps - reps.mean()) ** 2).sum()))


def load_kernels(which: str = "box3") -> dict[int, np.ndarray]:
    """Per-seed stress kernels of the earlier tests, mean of the two stresses: {L: (seeds, lags)}."""
    z = np.load(KERNEL_FILES[which])
    return {int(k[2:]): z[k].mean(axis=1) for k in z.files if k.startswith("c_")}
