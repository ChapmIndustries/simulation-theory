"""Preregistered: a Green-Kubo prediction of how fast FHP-I viscosity grows with wavelength, then a held-out test.

Three preregistered runs found that the shear viscosity of the FHP-I lattice gas at density d = 1/4 rises slowly
with wavelength, nu(k) = a + b ln(1/k), with an exploratory b = 0.0165 +/- 0.0125 (shear waves) and 0.013 to 0.026
(Poiseuille channel). No number for b was ever predicted. Both outside reviews (docs/reviews/
REVIEW_Physics_PoS_v0.7_ChatGPT.md P1-03, REVIEW_Poiseuille_PR26_ChatGPT.md) name the missing step: measure the
equilibrium stress autocorrelation tail independently, register b = 2A, then test it on transport data nobody has
seen. This script does that.

THEORY (leading order; an approximation, not an exact law)
  Discrete-time Green-Kubo for a lattice gas: nu = sum_{t >= 0} c(t) - c(0)/2, with
      c(t) = <J(0) J(t)> / (N chi),   chi = 3 d (1 - d) = 0.5625 (momentum variance per site and component),
  J a total shear stress of the pre-collision state, N the number of sites. Two independent shear stresses exist
  in 2D and are equal by hexagonal symmetry: J_xy = sum c_x c_y = (sqrt3/4) S1 and (J_xx - J_yy)/2 = S2/4, where
  S1 = N1 + N4 - N2 - N5, S2 = 2(N0 + N3) - N1 - N2 - N4 - N5 (Ni = particles in channel i). Exactly, c(0) = 1/4,
  which gives the known propagation term -1/8; in the Boltzmann approximation c(t) = (1/4)(1 - lambda)^t with
  lambda = 3 d (1 - d)^3, whose sum is nu0 = 0.665123.
  In 2D mode coupling adds a tail c(t) -> A / t. A shear wave of wavenumber k cuts the tail off at t ~ const /
  (nu k^2), so nu(k) = const + A ln(1 / k^2) = const + 2A ln(1/k):   b = 2A.
  The asymptotic law is really 1/(t sqrt(ln t)) at extreme times; A is measured at t = 32..128 and applied to
  t ~ 500..7000. That extrapolation is part of what is tested.
  For orientation only (speculative; Claude's derivation, not reviewed): continuum mode coupling with FHP's
  non-Galilean factor g = 1/3, without the lattice's staggered-momentum modes, gives
      A_mct = g^2 (chi / rho^2) (sqrt3/2) (1/nu + 1/Gamma) / (32 pi) = 0.00106   (nu = 0.68, Gamma = nu/2),
  i.e. b = 0.0021, eight times below the exploratory 0.0165. Kadanoff, McNamara and Zanetti (1989) needed the
  staggered modes before theory matched; the measurement below does not assume either number.

ENGINE
  experiments/c/fhp_kernel.c: ruleset 1 collision and streaming, tie bits from the SplitMix64 counter PRF of
  docs/PROPOSAL_TieBitPRF_v0.1.md (not BLAKE2b; 500 million cell-ticks per second per core). Bit-exact against
  simtheory.fast.step given the same bits (tests/test_fhp_kernel.py). The tie-bit source differs from every
  earlier viscosity run, so the transport part includes a calibration against published values (K below).

PART 1, Green-Kubo (equilibrium, no flow)
  L x L periodic box, L = 256. Initial state: each channel occupied with probability 1/4 (PCG64 seeded from
  BLAKE2b(seed, L, "gk")), then repaired to exactly 6 d L^2 particles and exactly zero total momentum (a non-zero
  total momentum P would add a constant g P_x P_y / (N rho) to J and a spurious plateau to c). Burn-in 2,000
  ticks, then T = 1,500,000 ticks recording S1 and S2 every tick. c(t) for t = 0..512 from all time origins
  (unbiased, no mean subtracted, since <J> = 0 by symmetry), average of the two stresses. 32 runs, seeds 100..131.
  Estimator, per run: A_r = sum_{t=32..128} c(t)/t / sum_{t=32..128} 1/t^2 (least squares of c on 1/t, no
  intercept). A = mean over runs, 95% CI Student t, 31 dof. b_pred = 2A.
  G0 (normalisation, must pass or the prediction is void): |c(0) - 1/4| <= 0.0025 and nu_16 = sum_{t=0..16} c(t)
     - 1/8 within 10% of nu0 = 0.665123.
  G1 (a tail exists): A > 0 with its 95% CI excluding 0.
  Reported, not tests: windows 16..64, 48..192, 64..256; even and odd lags separately; the two stresses
  separately; L = 128 (8 runs, T = 1,000,000, seeds 200..207; expected a few percent lower because a finite box
  lacks the q = 0 mode pair); whether the CI of A contains A_mct.

PART 2, held-out transport (shear waves, method exactly as experiments/fhp_viscosity_boxsize.py: antithetic
  pairs, single shear mode, U0 = 0.12, same fit window rule, directions q, r, q+r; only the engine, the seeds and
  the modes differ)
  L = 512, m = 4, 2, 1: k1 = 0.0567, k2 = 0.0283 (both measured before), k3 = 0.0142 (never measured). 32 seeds
  100..131 (kind "gk", so the draws differ from every earlier run). Per seed: mean over directions at each k,
  then the least-squares slope of nu against ln(1/k) over the three k; b_meas = mean over seeds, 95% CI, 31 dof.
  K (calibration of the new engine): nu(k1) and nu(k2) agree with the published L = 512 values 0.6878 +/- 0.0068
     and 0.6994 +/- 0.0068 (12 seeds, runs/2026-12-12_fhp_viscosity_boxsize.md): Welch 95% CI of each difference
     includes 0. If K fails, P is reported but marked UNCALIBRATED.
  P (the prediction): d = b_meas - b_pred, Welch standard error and degrees of freedom.
     INCONCLUSIVE if the 95% half-width of d exceeds 0.006 (the test could not tell 2A from the exploratory b);
     otherwise AGREE if the CI of d includes 0, DISAGREE if not.
  Reported, not tests: whether the CI of b_meas excludes 0; whether it contains the exploratory 0.0165 and b_mct
  = 0.0021; nu(k3) - nu(k2) against 2A ln 2.

PREREGISTRATION: committed before any run on seeds 100..131 or 200..207. Pilots: seed 1 only (L = 256, T = 2,000
stress run for timing; bit-exactness boxes up to 33 x 32; L = 64 pipeline checks in the tests). No tail value was
looked at before this commit. Team decisions (Chris may override): window 32..128 (Boltzmann transient
(1/4)(0.684)^32 = 1.3e-6 is under 5% of even A_mct/32; finite-size loss 8 pi nu t / (L^2 sqrt3/2) is under 4% at
t = 128); zero-momentum start; the 0.006 resolution rule.

Usage: python experiments/fhp_green_kubo.py [gk|shear|analyse|all] [--workers N] [--quick]
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simtheory.fhp_obs import CVEC, DIRS, KHAT, SQ3, D, rng_for, s_field  # noqa: E402

from simtheory.contracts import lattice_gas as lg  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KERNEL_SRC = ROOT / "experiments" / "c" / "fhp_kernel.c"
NU0 = 1 / (12 * D * (1 - D) ** 3) - 1 / 8
CHI = 3 * D * (1 - D)
G_FACTOR = (1 - 2 * D) / (2 * (1 - D))
A_MCT = G_FACTOR ** 2 * (CHI / (6 * D) ** 2) * (SQ3 / 2) * (1 / 0.68 + 2 / 0.68) / (32 * math.pi)
# Review P1-32-01 (ChatGPT, after the run): with Gamma the damping rate of the sound AMPLITUDE (nu/2 for FHP-I) the
# sound-pair term is 1/(2 Gamma), not 1/Gamma (the squared cosine averages to 1/2), so the ordinary-mode estimate is
# 0.00070, not 0.00106. A_MCT above is kept as registered; the corrected value is printed next to it.
A_MCT_CORRECTED = G_FACTOR ** 2 * (CHI / (6 * D) ** 2) * (SQ3 / 2) * (1 / 0.68 + 1 / 0.68) / (32 * math.pi)
B_EXPLORATORY = 0.0165

GK_L, GK_T, GK_BURN, GK_SEEDS = 256, 1_500_000, 2_000, tuple(range(100, 132))
GK_L_SMALL, GK_T_SMALL, GK_SEEDS_SMALL = 128, 1_000_000, tuple(range(200, 208))
MAXLAG = 512
WINDOW = (32, 128)
OTHER_WINDOWS = ((16, 64), (48, 192), (64, 256))
SHEAR_L, SHEAR_MODES, SHEAR_SEEDS, U0 = 512, (4, 2, 1), tuple(range(100, 132)), 0.12
PUBLISHED = {4: (0.6878, 0.0068, 12), 2: (0.6994, 0.0068, 12)}  # nu, 95% half-width, seeds (L = 512)
RESOLUTION = 0.006
GK_JSON = ROOT / "runs" / "2026-12-12_fhp_green_kubo.json"
PARTIAL = ROOT / "runs" / "2026-12-12_fhp_green_kubo.partial.jsonl"

_T975 = (12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228)


def t975(dof: float) -> float:
    """Two-sided 95% Student t quantile. Table for dof 1..10 (non-integer dof rounded down, conservative),
    Cornish-Fisher expansion above (error under 0.003 there, under 0.001 from dof 20)."""
    if dof < 1:
        raise ValueError("dof must be at least 1")
    if dof <= 10:
        return _T975[int(dof) - 1]
    z = 1.959964
    return z + (z ** 3 + z) / (4 * dof) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * dof ** 2)


def mean_ci(x) -> tuple[float, float]:
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or len(a) < 2 or not np.isfinite(a).all():
        raise ValueError("need at least two finite values")
    return float(a.mean()), float(t975(len(a) - 1) * a.std(ddof=1) / math.sqrt(len(a)))


def welch(m1: float, se1: float, n1: int, m2: float, se2: float, n2: int) -> tuple[float, float]:
    """Difference m1 - m2 and its 95% half-width (Welch-Satterthwaite degrees of freedom)."""
    if min(n1, n2) < 2 or not all(map(math.isfinite, (m1, se1, m2, se2))) or se1 < 0 or se2 < 0 or se1 + se2 == 0:
        raise ValueError("Welch needs two samples of at least 2, finite inputs and a non-zero standard error")
    se = math.hypot(se1, se2)
    dof = se ** 4 / (se1 ** 4 / (n1 - 1) + se2 ** 4 / (n2 - 1))
    return m1 - m2, t975(dof) * se


_KERNEL: Path | None = None


def kernel() -> Path:
    """Compile the C kernel once per process tree (path cached in the environment for worker processes)."""
    global _KERNEL
    if _KERNEL is None:
        env = os.environ.get("ST_FHP_KERNEL")
        if env and Path(env).exists():
            _KERNEL = Path(env)
        else:
            cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
            if cc is None:
                raise RuntimeError("no C compiler found")
            out = Path(tempfile.mkdtemp(prefix="fhp_kernel_")) / "fhp_kernel"
            flags = ["-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            flags += (["-O1", "-g", "-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
                      if os.environ.get("ST_SANITIZE") else ["-O3"])
            subprocess.run([cc, *flags, "-o", str(out), str(KERNEL_SRC)], check=True)
            os.environ["ST_FHP_KERNEL"] = str(out)
            _KERNEL = out
    return _KERNEL


def _run_kernel(cells: np.ndarray, key: int, ticks: int, mode: str, extra: bytes = b"") -> bytes:
    if cells.ndim != 2 or cells.dtype.kind not in "iu" or cells.size == 0 or int(cells.min()) < 0 \
            or int(cells.max()) > 63:
        raise ValueError("cells must be a 2D integer array of channel bytes 0..63")
    if not (isinstance(key, int) and 0 <= key < 2 ** 64 and isinstance(ticks, int) and ticks >= 0):
        raise ValueError("key must be a u64 and ticks a non-negative int")
    h, w = cells.shape
    res = subprocess.run([str(kernel()), str(w), str(h), str(key), str(ticks), mode],
                         input=np.ascontiguousarray(cells, dtype=np.uint8).tobytes() + extra,
                         capture_output=True, check=True)
    return res.stdout


def evolve(cells: np.ndarray, key: int, ticks: int) -> np.ndarray:
    return np.frombuffer(_run_kernel(cells, key, ticks, "state"), dtype=np.uint8).reshape(cells.shape).copy()


def stress_series(cells: np.ndarray, key: int, ticks: int) -> np.ndarray:
    """(ticks + 1, 2) int64: S1 and S2 at ticks 0..ticks."""
    return np.frombuffer(_run_kernel(cells, key, ticks, "stress"), dtype=np.int64).reshape(-1, 2)


def mode_series(cells: np.ndarray, key: int, ticks: int, proj: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """Complex series: sum over cells of (sum over occupied channels of proj) * weight, ticks 0..ticks."""
    if np.shape(proj) != (6,) or np.shape(weight) != cells.shape:
        raise ValueError("proj must have 6 entries and weight the shape of cells")
    table = np.array([sum(proj[i] for i in range(6) if s >> i & 1) for s in range(64)], dtype=np.float64)
    extra = (np.ascontiguousarray(weight.real, dtype=np.float64).tobytes()
             + np.ascontiguousarray(weight.imag, dtype=np.float64).tobytes() + table.tobytes())
    out = np.frombuffer(_run_kernel(cells, key, ticks, "mode", extra), dtype=np.float64).reshape(-1, 2)
    return out[:, 0] + 1j * out[:, 1]


def key_for(seed: bytes, label: str) -> int:
    return int.from_bytes(hashlib.blake2b(seed + label.encode(), digest_size=8, person=b"st-gk-tiekey").digest(),
                          "little")


def totals(cells: np.ndarray) -> tuple[int, int, int]:
    """Particles and total momentum in the ledger's integer (axial) coordinates."""
    n = [int(((cells >> i) & 1).sum()) for i in range(6)]
    return (sum(n), sum(n[i] * lg.OFFSETS[i][0] for i in range(6)), sum(n[i] * lg.OFFSETS[i][1] for i in range(6)))


# Staggered momenta (Zanetti 1989; review P1-32-02). For each lattice axis e_a there is a checkerboard phase that
# flips for a hop along the other two axes and not along e_a, and the momentum component perpendicular to e_a has no
# contribution from the channels along e_a. So G_a(t) = (-1)^t sum_cells (-1)^phase * (perpendicular momentum) is
# conserved exactly by collisions (momentum per cell) and by streaming, on boxes that are even in the staggered
# coordinate. Rows: (phase coefficients (alpha, beta) of alpha q + beta r, integer channel weights).
STAGGERED = (((0, 1), (0, 1, 1, 0, -1, -1)),    # axis e0 = (1, 0): phase r,      weights on channels 1, 2, 4, 5
             ((1, 0), (1, 0, -1, -1, 0, 1)),    # axis e1 = (0, 1): phase q,      weights on channels 0, 2, 3, 5
             ((1, 1), (1, 1, 0, -1, -1, 0)))    # axis e2 = (-1, 1): phase q + r, weights on channels 0, 1, 3, 4


def staggered_momenta(cells: np.ndarray, tick: int) -> tuple[int, int, int]:
    """The three staggered momenta, in units of sqrt(3)/2 lattice velocities. Exactly constant in time on even boxes."""
    h, w = cells.shape
    r, q = np.mgrid[0:h, 0:w]
    out = []
    for (alpha, beta), weights in STAGGERED:
        sign = 1 - 2 * ((alpha * q + beta * r + tick) & 1)
        out.append(int(sum(weights[i] * int((sign * ((cells >> i) & 1)).sum()) for i in range(6))))
    return out[0], out[1], out[2]


def equilibrium(seed: bytes, L: int) -> np.ndarray:
    """Random state at density D with exactly 6 D L^2 particles and exactly zero total momentum."""
    rng = rng_for(seed, L, "-", "gk")
    cells = np.zeros((L, L), dtype=np.uint8)
    for i in range(6):
        cells |= (rng.random((L, L)) < D).astype(np.uint8) << i
    target = round(6 * D * L * L)
    count, p1, p2 = totals(cells)

    def norm(a: int, b: int) -> int:  # squared Cartesian length of a e1 + b e2 on the hexagonal lattice
        return a * a + a * b + b * b

    while count != target or (p1, p2) != (0, 0):
        r, q, i = int(rng.integers(L)), int(rng.integers(L)), int(rng.integers(6))
        s = int(cells[r, q])
        bit = s >> i & 1
        if count != target:  # add or remove one particle
            if bit == (count > target):
                cells[r, q] = s ^ (1 << i)
                sign = -1 if bit else 1
                count += sign
                p1 += sign * lg.OFFSETS[i][0]
                p2 += sign * lg.OFFSETS[i][1]
            continue
        j = (i + (1 if rng.integers(2) else 5)) % 6  # rotate one particle by 60 degrees if that shrinks |P|
        if bit and not s >> j & 1:
            n1 = p1 + lg.OFFSETS[j][0] - lg.OFFSETS[i][0]
            n2 = p2 + lg.OFFSETS[j][1] - lg.OFFSETS[i][1]
            if norm(n1, n2) < norm(p1, p2):
                cells[r, q] = s ^ (1 << i) ^ (1 << j)
                p1, p2 = n1, n2
    return cells


def acf(x: np.ndarray, maxlag: int) -> np.ndarray:
    """Unbiased autocorrelation <x(0) x(t)>, t = 0..maxlag, over all time origins (FFT; no mean removed)."""
    n = len(x)
    if not 0 <= maxlag < n:
        raise ValueError("maxlag must be below the series length")
    size = 1 << (n + maxlag).bit_length()
    f = np.fft.rfft(np.asarray(x, dtype=np.float64), size)
    raw = np.fft.irfft(f * np.conj(f), size)[: maxlag + 1]
    return raw / (n - np.arange(maxlag + 1))


def kernels_from_series(s: np.ndarray, sites: int, maxlag: int = MAXLAG) -> np.ndarray:
    """(2, maxlag + 1): c(t) from J_xy and from (J_xx - J_yy)/2."""
    return np.stack([3 / 16 * acf(s[:, 0], maxlag), 1 / 16 * acf(s[:, 1], maxlag)]) / (sites * CHI)


def fit_tail(c: np.ndarray, window: tuple[int, int] = WINDOW, step: int = 1, start: int | None = None) -> float:
    t = np.arange(window[0] if start is None else start, window[1] + 1, step)
    if len(t) == 0 or t[0] < 1 or t[-1] >= len(c):
        raise ValueError("fit window must lie within lags 1..len(c) - 1")
    return float((c[t] / t).sum() / (1.0 / t ** 2).sum())


def gk_run(job: tuple[int, int, int, int]) -> dict:
    seed_i, L, ticks, burn = job
    seed = seed_i.to_bytes(32, "little")
    cells = equilibrium(seed, L)
    cells = evolve(cells, key_for(seed, "burn"), burn)
    count, p1, p2 = totals(cells)
    if (count, p1, p2) != (round(6 * D * L * L), 0, 0):
        raise RuntimeError("conservation violated in burn-in")
    c = kernels_from_series(stress_series(cells, key_for(seed, "run"), ticks), L * L)
    return {"part": "gk", "seed": seed_i, "L": L, "T": ticks, "c_xy": c[0].tolist(), "c_n": c[1].tolist()}


def kmag(L: int, m: int) -> float:
    return 2 * math.pi * m / L * 2 / SQ3


def shear_amplitude(seed: bytes, L: int, direction: str, m: int, sign: int) -> np.ndarray:
    """As fhp_viscosity_boxsize.series, on the C kernel. Returns the complex shear-mode amplitude per tick."""
    s = s_field(L, direction)
    kx, ky = KHAT[direction]
    tx, ty = -ky, kx
    u = sign * U0 * np.sin(2 * math.pi * m * s / L)
    rng = rng_for(seed, L, direction, "gk")
    cells = np.zeros(s.shape, dtype=np.uint8)
    for i, (cx, cy) in enumerate(CVEC):
        p = D * (1 + 2 * (cx * tx + cy * ty) * u)
        cells |= (rng.random(s.shape) < p).astype(np.uint8) << i
    proj = np.array([cx * tx + cy * ty for cx, cy in CVEC])
    k = kmag(L, m)
    ticks = int(1.5 * math.log(5) / (NU0 * k * k))
    return mode_series(cells, key_for(seed, f"shear{L}{direction}"), ticks, proj, np.exp(-2j * math.pi * m * s / L))


def fit_decay(zp: np.ndarray, zm: np.ndarray, k: float) -> tuple[float, int]:
    """The fit of fhp_viscosity_boxsize.nu_pair, unchanged."""
    e = zp[0] / abs(zp[0])
    a = (np.real(zp * np.conj(e)) - np.real(zm * np.conj(e))) / 2
    cap = int(1.5 * math.log(5) / (NU0 * k * k))
    rm = np.convolve(a, np.ones(9) / 9, mode="same")
    end = min(cap, len(a) - 1)
    for t in range(20, min(cap, len(a) - 5)):
        if rm[t] < 0.2 * a[20]:
            end = t
            break
    t = np.arange(20, end + 1)
    lam = -np.polyfit(t, np.log(np.maximum(a[20:end + 1], 1e-9)), 1)[0]
    return float(lam / k ** 2), int(end)


def shear_run(job: tuple[int, int, str, int]) -> dict:
    seed_i, L, direction, m = job
    seed = seed_i.to_bytes(32, "little")
    nu, end = fit_decay(shear_amplitude(seed, L, direction, m, +1), shear_amplitude(seed, L, direction, m, -1),
                        kmag(L, m))
    return {"part": "shear", "seed": seed_i, "L": L, "dir": direction, "m": m, "nu": nu, "end": end}


def job_id(r: dict) -> tuple:
    return (r["part"], r["seed"], r["L"], r.get("dir"), r.get("m"))


def analyse_gk(rows: list[dict], L: int = GK_L) -> tuple[list[str], dict]:
    runs = [r for r in rows if r["part"] == "gk" and r["L"] == L]
    cxy = np.array([r["c_xy"] for r in runs])
    cn = np.array([r["c_n"] for r in runs])
    c = (cxy + cn) / 2
    a, ah = mean_ci([fit_tail(x) for x in c])
    c0, c0h = mean_ci(c[:, 0])
    nu16, nu16h = mean_ci(c[:, :17].sum(axis=1) - 1 / 8)
    g0 = abs(c0 - 0.25) <= 0.0025 and abs(nu16 / NU0 - 1) <= 0.10
    out = [f"Green-Kubo, L = {L}, {len(runs)} runs of {runs[0]['T']} ticks:",
           f"- c(0) = {c0:.5f} ± {c0h:.5f} (exact 0.25); c(1)/c(0) = {c[:, 1].mean() / c0:.4f} "
           f"(Boltzmann {1 - 3 * D * (1 - D) ** 3:.4f})",
           f"- nu_16 = {nu16:.4f} ± {nu16h:.4f} (Boltzmann nu0 = {NU0:.4f}, {100 * (nu16 / NU0 - 1):+.1f}%)",
           f"- G0 (normalisation): {'PASS' if g0 else 'FAIL'}",
           f"- A (window {WINDOW[0]}..{WINDOW[1]}) = {a:.5f} ± {ah:.5f}  ->  b_pred = 2A = {2 * a:.4f} ± {2 * ah:.4f}",
           f"- G1 (tail exists, CI excludes 0): {'PASS' if a - ah > 0 else 'FAIL'}",
           f"- continuum mode-coupling estimate A_mct = {A_MCT:.5f}: "
           f"{'inside' if abs(a - A_MCT) <= ah else 'outside'} the CI of A (ratio A / A_mct = {a / A_MCT:.2f})",
           f"- (added after review P1-32-01) corrected ordinary-mode estimate {A_MCT_CORRECTED:.5f}: "
           f"{'inside' if abs(a - A_MCT_CORRECTED) <= ah else 'outside'} the CI of A"]
    for w in OTHER_WINDOWS:
        m, h = mean_ci([fit_tail(x, w) for x in c])
        out.append(f"- window {w[0]}..{w[1]} (not a test): A = {m:.5f} ± {h:.5f}")
    for name, arr in (("J_xy only", cxy), ("(J_xx - J_yy)/2 only", cn)):
        m, h = mean_ci([fit_tail(x) for x in arr])
        out.append(f"- {name}: A = {m:.5f} ± {h:.5f}")
    for name, start in (("even lags", WINDOW[0]), ("odd lags", WINDOW[0] + 1)):
        m, h = mean_ci([fit_tail(x, step=2, start=start) for x in c])
        out.append(f"- {name}: A = {m:.5f} ± {h:.5f}")
    for t in (32, 64, 128, 256, 512):
        if t <= c.shape[1] - 1:
            m, h = mean_ci(c[:, : t + 1].sum(axis=1) - 1 / 8)
            out.append(f"- running Green-Kubo sum to t = {t}: nu = {m:.4f} ± {h:.4f}")
    return out, {"A": a, "A_half": ah, "n": len(runs), "g0": g0, "g1": a - ah > 0,
                 "c_mean": c.mean(axis=0).tolist()}


def analyse_shear(rows: list[dict], L: int = SHEAR_L, modes: tuple[int, ...] = SHEAR_MODES) -> tuple[list[str], dict]:
    seeds = sorted({r["seed"] for r in rows if r["part"] == "shear" and r["L"] == L})

    def col(m: int) -> np.ndarray:
        return np.array([np.mean([r["nu"] for r in rows if r["part"] == "shear" and r["L"] == L
                                  and r["seed"] == j and r["m"] == m]) for j in seeds])

    out = [f"Shear waves, L = {L}, {len(seeds)} seeds:"]
    stats = {}
    for m in modes:
        mu, h = mean_ci(col(m))
        stats[m] = (mu, h)
        out.append(f"- m {m} (k = {kmag(L, m):.4f}): nu {mu:.4f} ± {h:.4f} ({100 * (mu / NU0 - 1):+.1f}%)")
    x = np.log([1 / kmag(L, m) for m in modes])
    slopes = np.array([np.polyfit(x, [col(m)[j] for m in modes], 1)[0] for j in range(len(seeds))])
    b, bh = mean_ci(slopes)
    out.append(f"- b_meas (slope of nu against ln(1/k)): {b:+.4f} ± {bh:.4f}")
    k_ok = True
    for m, (pm, ph, pn) in PUBLISHED.items():
        if m in stats:
            mu, h = stats[m]
            d, dh = welch(mu, h / t975(len(seeds) - 1), len(seeds), pm, ph / t975(pn - 1), pn)
            k_ok &= abs(d) <= dh
            out.append(f"- calibration m {m}: new - published = {d:+.4f} ± {dh:.4f}")
    out.append(f"- K (new engine reproduces published values): {'PASS' if k_ok else 'FAIL'}")
    last = col(modes[-1]) - col(modes[-2])
    d, dh = mean_ci(last)
    return out, {"b": b, "b_half": bh, "n": len(seeds), "k_ok": k_ok, "last_step": (d, dh),
                 "last_ratio": math.log(kmag(L, modes[-2]) / kmag(L, modes[-1]))}


def check_records(rows: list[dict]) -> None:
    """Official verdicts only from exactly the registered job list (review P1-32-10): every job once, with the
    registered box sizes and run lengths, nothing missing, duplicated or extra."""
    expected = ({("gk", s, GK_L, None, None) for s in GK_SEEDS} | {("gk", s, GK_L_SMALL, None, None)
                                                                 for s in GK_SEEDS_SMALL}
                | {("shear", s, SHEAR_L, d, m) for s in SHEAR_SEEDS for d in DIRS for m in SHEAR_MODES})
    got = [job_id(r) for r in rows]
    if len(got) != len(set(got)) or set(got) != expected:
        raise ValueError("records do not match the registered job list exactly")
    for r in rows:
        if r["part"] == "gk" and (r["T"] != (GK_T if r["L"] == GK_L else GK_T_SMALL) or len(r["c_xy"]) != MAXLAG + 1
                                  or len(r["c_n"]) != MAXLAG + 1):
            raise ValueError("Green-Kubo record has the wrong run length or lag range")
        if r["part"] == "shear" and not math.isfinite(r["nu"]):
            raise ValueError("non-finite shear-wave fit")


def analyse(rows: list[dict]) -> list[str]:
    out, gk = analyse_gk(rows)
    if any(r["part"] == "gk" and r["L"] == GK_L_SMALL for r in rows):
        small, gs = analyse_gk(rows, GK_L_SMALL)
        out += ["", f"Finite-size diagnostic (not a test): L = {GK_L_SMALL}: A = {gs['A']:.5f} ± {gs['A_half']:.5f} "
                    f"(ratio to L = {GK_L}: {gs['A'] / gk['A']:.2f}); c(0) = {small[1].split('=')[1].split('(')[0].strip()}"]
    if not any(r["part"] == "shear" for r in rows):
        return out
    lines, sh = analyse_shear(rows)
    out += ["", *lines, ""]
    tq = t975(gk["n"] - 1)
    d, dh = welch(sh["b"], sh["b_half"] / t975(sh["n"] - 1), sh["n"], 2 * gk["A"], 2 * gk["A_half"] / tq, gk["n"])
    verdict = "INCONCLUSIVE" if dh > RESOLUTION else ("AGREE" if abs(d) <= dh else "DISAGREE")
    if not gk["g0"]:
        verdict += " (VOID: G0 failed)"
    if not sh["k_ok"]:
        verdict += " (UNCALIBRATED: K failed)"
    out += [f"P: b_meas - b_pred = {d:+.4f} ± {dh:.4f} (resolution limit {RESOLUTION})  ->  {verdict}",
            f"- CI of b_meas excludes 0: {'yes' if abs(sh['b']) > sh['b_half'] else 'no'}",
            f"- exploratory b = {B_EXPLORATORY} inside CI of b_meas: "
            f"{'yes' if abs(sh['b'] - B_EXPLORATORY) <= sh['b_half'] else 'no'}",
            f"- b_mct = {2 * A_MCT:.4f} inside CI of b_meas: {'yes' if abs(sh['b'] - 2 * A_MCT) <= sh['b_half'] else 'no'}",
            f"- nu(k3) - nu(k2) = {sh['last_step'][0]:+.4f} ± {sh['last_step'][1]:.4f}; "
            f"predicted 2A ln 2 = {2 * gk['A'] * sh['last_ratio']:+.4f} ± {2 * gk['A_half'] * sh['last_ratio']:.4f}"]
    return out


def quick() -> None:
    """CI smoke test: tiny runs through the whole pipeline (no physics claim)."""
    rows = [gk_run((s, 32, 20_000, 200)) for s in (1, 2, 3)]
    c = np.mean([(np.array(r["c_xy"]) + np.array(r["c_n"])) / 2 for r in rows], axis=0)
    nu8 = c[:9].sum() - 1 / 8
    print(f"quick: c(0) = {c[0]:.4f} (exact 0.25), c(1)/c(0) = {c[1] / c[0]:.3f}, nu_8 = {nu8:.3f}")
    assert abs(c[0] - 0.25) < 0.02 and abs(nu8 / NU0 - 1) < 0.25
    r = shear_run((1, 64, "q", 1))
    print(f"quick: shear wave L = 64, m = 1: nu = {r['nu']:.3f} (Boltzmann {NU0:.3f})")
    assert 0.4 < r["nu"] < 1.0
    print("quick: ok")


def main() -> None:
    stages = [a for a in sys.argv[1:] if a in ("gk", "shear", "analyse", "all")]
    unknown = [a for i, a in enumerate(sys.argv[1:], 1) if a not in ("gk", "shear", "analyse", "all", "--quick", "--workers")
               and sys.argv[i - 1] != "--workers"]
    if len(stages) > 1 or unknown:
        raise SystemExit(f"usage: fhp_green_kubo.py [gk|shear|analyse|all] [--workers N] [--quick]; got {sys.argv[1:]}")
    what = stages[0] if stages else "all"
    if "--quick" in sys.argv:
        quick()
        return
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    rows: list[dict] = []
    if PARTIAL.exists():
        rows = [json.loads(line) for line in PARTIAL.read_text().splitlines() if line.strip()]
    done = {job_id(r) for r in rows}
    if what in ("shear", "analyse") and not any(r["part"] == "gk" and r["L"] == GK_L for r in rows):
        # Codex review on PR 36: the analysis needs the Green-Kubo records; say so before an hour of shear runs
        raise SystemExit(f"no Green-Kubo records in {PARTIAL.name}: run the gk stage first")
    kernel()
    t0 = time.time()
    with open(PARTIAL, "a") as fh, Pool(workers) as pool:
        def collect(fn, jobs):
            for r in pool.imap_unordered(fn, jobs):
                rows.append(r)
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                print(f"{r['part']} seed {r['seed']} L {r['L']} {r.get('dir', '')} {r.get('m', '')} "
                      f"[{time.time() - t0:.0f} s]", flush=True)

        if what in ("gk", "all"):
            jobs = [(s, GK_L, GK_T, GK_BURN) for s in GK_SEEDS] + [(s, GK_L_SMALL, GK_T_SMALL, GK_BURN)
                                                                   for s in GK_SEEDS_SMALL]
            collect(gk_run, [j for j in jobs if ("gk", j[0], j[1], None, None) not in done])
        if what in ("shear", "all"):
            jobs = [(s, SHEAR_L, d, m) for m in SHEAR_MODES[::-1] for s in SHEAR_SEEDS for d in DIRS]
            collect(shear_run, [j for j in jobs if ("shear", j[0], j[1], j[2], j[3]) not in done])
    if what == "all" or what == "analyse":
        check_records(rows)
    lines = analyse(rows)
    print("\n".join(lines))
    _, gk = analyse_gk(rows)
    keep = [{k: v for k, v in r.items() if k not in ("c_xy", "c_n")} | (
        {"A_xy": fit_tail(np.array(r["c_xy"])), "A_n": fit_tail(np.array(r["c_n"])), "c0_xy": r["c_xy"][0],
         "c0_n": r["c_n"][0]} if r["part"] == "gk" else {}) for r in rows]
    with open(GK_JSON, "w") as fh:
        json.dump({"rows": sorted(keep, key=lambda r: [str(x) for x in job_id(r)]), "c_mean_L256": gk["c_mean"],
                   "summary": lines, "runtime_s_this_invocation": time.time() - t0}, fh, indent=1)


if __name__ == "__main__":
    main()
