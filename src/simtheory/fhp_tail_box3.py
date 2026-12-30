"""Registered size contrasts and tests for the stress tail."""

from __future__ import annotations

import math

import numpy as np

from simtheory import fhp_green_kubo as gk

W = (64, 256)
BANDS = ((64, 95), (96, 127), (128, 191), (192, 256))
SPLIT = 128
PAIRS = {"PA": (128, 64), "PB": (192, 64)}


def chi2_sf3(x: float) -> float:
    """Survival function of chi-square with 3 degrees of freedom (closed form)."""
    if x <= 0:
        return 1.0
    return math.erfc(math.sqrt(x / 2)) + math.sqrt(2 * x / math.pi) * math.exp(-x / 2)


def amps(c: np.ndarray, m: np.ndarray, window: tuple[int, int]) -> np.ndarray:
    """Per-seed amplitudes; c is (seeds, lags)."""
    lo, hi = window
    mm = m[lo:hi + 1]
    den = float(mm @ mm)
    if den <= 0:
        raise ValueError("template vanishes on the window")
    return c[:, lo:hi + 1] @ mm / den


def _se(x: np.ndarray) -> float:
    return float(x.std(ddof=1) / math.sqrt(len(x)))


def difference(c_big: np.ndarray, c_small: np.ndarray, m: np.ndarray, window: tuple[int, int] = W) -> tuple[float, float]:
    a1, a2 = amps(c_big, m, window), amps(c_small, m, window)
    return gk.welch(float(a1.mean()), _se(a1), len(a1), float(a2.mean()), _se(a2), len(a2))


def shape_test(c_big: np.ndarray, c_small: np.ndarray, m: np.ndarray) -> tuple[float, float, float]:
    """C2: generalised least squares of the four band means of the difference on the template's band means.
    Returns (fitted r, minimum chi-square, p with 3 degrees of freedom)."""
    def bands(x: np.ndarray) -> np.ndarray:
        return np.stack([x[..., lo:hi + 1].mean(axis=-1) for lo, hi in BANDS], axis=-1)
    b1, b2, mb = bands(c_big), bands(c_small), bands(m)
    d = b1.mean(axis=0) - b2.mean(axis=0)
    cov = np.cov(b1, rowvar=False) / len(b1) + np.cov(b2, rowvar=False) / len(b2)
    if not np.isfinite(cov).all() or np.linalg.cond(cov) > 1e12:
        raise ValueError("band covariance is not finite or is ill-conditioned (Amendment 1, A5)")
    ci = np.linalg.inv(cov)
    r = float(mb @ ci @ d) / float(mb @ ci @ mb)
    e = d - r * mb
    chi2 = float(e @ ci @ e)
    return r, chi2, chi2_sf3(chi2)


def split_test(c_big: np.ndarray, c_small: np.ndarray, m: np.ndarray) -> tuple[float, float]:
    """C3: amplitude on lags 64..127 minus amplitude on 128..256, big box minus small box (per-seed differences)."""
    early, late = (W[0], SPLIT - 1), (SPLIT, W[1])
    d1 = amps(c_big, m, early) - amps(c_big, m, late)
    d2 = amps(c_small, m, early) - amps(c_small, m, late)
    return gk.welch(float(d1.mean()), _se(d1), len(d1), float(d2.mean()), _se(d2), len(d2))

W_SECOND = (96, 384)
