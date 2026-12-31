"""FHP Green-Kubo statistics, C kernel bridge and shear-wave estimators."""

from __future__ import annotations

import hashlib
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from simtheory.contracts import lattice_gas as lg
from simtheory.fhp_obs import CVEC, KHAT, SQ3, D, rng_for, s_field
from simtheory.fhp_obs import DIRS as DIRS

ROOT = Path(__file__).resolve().parents[2]
KERNEL_SRC = ROOT / "experiments" / "c" / "fhp_kernel.c"
NU0 = 1 / (12 * D * (1 - D) ** 3) - 1 / 8
CHI = 3 * D * (1 - D)
G_FACTOR = (1 - 2 * D) / (2 * (1 - D))

# Review P1-32-01 (ChatGPT, after the run): with Gamma the damping rate of the sound AMPLITUDE (nu/2 for FHP-I) the
# sound-pair term is 1/(2 Gamma), not 1/Gamma (the squared cosine averages to 1/2), so the ordinary-mode estimate is
# 0.00070, not 0.00106. The original CLI prints both the registered and corrected estimates.
A_MCT_CORRECTED = G_FACTOR ** 2 * (CHI / (6 * D) ** 2) * (SQ3 / 2) * (1 / 0.68 + 1 / 0.68) / (32 * math.pi)
MAXLAG = 512
WINDOW = (32, 128)
SHEAR_L, SHEAR_MODES, SHEAR_SEEDS, U0 = 512, (4, 2, 1), tuple(range(100, 132)), 0.12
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
    out: list[int] = []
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
    ticks = np.arange(20, end + 1)
    lam = -np.polyfit(ticks, np.log(np.maximum(a[20:end + 1], 1e-9)), 1)[0]
    return float(lam / k ** 2), int(end)


def shear_run(job: tuple[int, int, str, int]) -> dict:
    seed_i, L, direction, m = job
    seed = seed_i.to_bytes(32, "little")
    nu, end = fit_decay(shear_amplitude(seed, L, direction, m, +1), shear_amplitude(seed, L, direction, m, -1),
                        kmag(L, m))
    return {"part": "shear", "seed": seed_i, "L": L, "dir": direction, "m": m, "nu": nu, "end": end}
