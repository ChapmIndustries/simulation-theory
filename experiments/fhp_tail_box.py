"""Preregistered: is the long-time tail of the FHP-I stress correlation there, at the size mode coupling predicts?

Where this stands (runs/2026-12-12_fhp_green_kubo.md, _fhp_staggered.md): the estimate for this lattice is a tail
c(t) -> A / t with A = 0.00105 (ordinary shear and sound modes 0.00070, staggered modes 0.00035). Every
measurement so far was compatible with it and with zero (best bound: A = 0.0005 +/- 0.0024, lags 64..256, 4.8e7
ticks). Grok's condition for a science score of 9 is to see this tail or rule it out with a registered measurement.

Two obstacles, and how this run gets round them.

1. NOISE. The noise of c(t) depends on the number of ticks, not on the box. So the run uses small boxes and a new
   bit-packed kernel (experiments/c/fhp_kernel_bits.c, 64 cells per word, correlation sums accumulated in C in exact
   integers): about 1,000,000 ticks per second per core at L = 128 and 2,800,000 at L = 64 on this machine
   (AVX-512), against 30,000 for fhp_kernel.c at L = 128.

2. A small box has no 1/t tail: it has a discrete set of slow modes. So the prediction is not "A / t" but the
   finite-box sum, with every wave vector of the box, and it has no free parameter (THEORY below). In a box the
   kernel is predicted to wobble (sound modes go round the box) and to die when the slowest modes have decayed, and
   it depends strongly on the box: at lag 128 the prediction for L = 128 is eleven times that for L = 64.

   That box dependence removes the second obstacle too: the slow transient at lags 8..64 that spoiled the first
   registered tail window (PR 32). A transient made by collisions within a few cells is the same in both boxes, so
   the DIFFERENCE c_128(t) - c_64(t) does not contain it. (Assumption, stated: the transient is local, that is,
   independent of the box at these sizes. Hydrodynamic modes are the only known box-dependent contribution.)

THEORY (leading-order mode coupling in a periodic L x L box; Claude's derivation, 2026-12-12, to be reviewed)
  Stress quadratic in the slow fields:  J_ab = (g / rho) sum_x p_a p_b  (p momentum per cell, g = (1 - 2d) / (2 (1 -
  d)) = 1/3, rho = 6d, <p_a p_b> = chi delta_ab, chi = 3 d (1 - d)), plus for each lattice axis a the staggered part
  (v / 2) sum_x theta_a(x)^2 along j_a (v = -1/6, <theta^2> = chi_s = 4 d (1 - d); PR 36). Gaussian fields, Wick:

      c_xy(t)  = (g^2 chi / rho^2) (1/N) sum_{k != 0} [G_xx G_yy + G_xy^2]
               + (v^2 chi_s^2 / (2 chi)) (1/N) sum_a j_{a,xy}^2 sum_{q != 0} s_a(q)^(2t)
      c_n(t)   = (g^2 chi / rho^2) (1/N) sum_{k != 0} (1/2) [G_xx^2 + G_yy^2 - 2 G_xy^2]  +  same with j_{a,n}^2
      G_ab(k, t) = (delta_ab - k_a k_b / k^2) |l_T|^t + (k_a k_b / k^2) |l_S|^t cos(arg(l_S) t)

  c_n is the kernel of (J_xx - J_yy)/2; c(t) is the mean of the two, as in fhp_green_kubo. l_T(k), l_S(k) are the
  shear and sound eigenvalues of the linearised Boltzmann tick M(k) = diag(exp(-i k.c_i)) C at the box's wave
  vector k, and s_a(q) the staggered eigenvalue at K_a + q (fhp_boltzmann_dispersion, fhp_staggered). Modes that are
  not slow (|eigenvalue| <= 0.9, or a staggered branch that has turned complex) are dropped: they are below 1e-6 by
  lag 64. For N -> infinity the sums become the integrals behind A = 0.00070 + 0.00036 (tested).
  Measured corrections to Boltzmann, applied to the decay rates only (ln |l| -> scale * ln |l|): ordinary modes
  scale 0.704 / 0.665123 = 1.0585 (viscosity plateau, PR 32); staggered modes 1.025 (PR 36). Sound damping is taken
  to scale like the viscosity (FHP-I has no bulk viscosity in Boltzmann theory). The unscaled template is reported
  as a sensitivity check.
  The k = 0 terms are absent because the runs start with total momentum exactly zero AND all three total staggered
  momenta exactly zero (new start state, `equilibrium_zero`); both are conserved exactly, so no constant stress.

RUN
  Boxes L = 128 and L = 64, density 1/4, start state `equilibrium_zero`, burn-in 4,000 ticks, then T = 4,000,000
  ticks per seed, c_xy(t) and c_n(t) for lags 0..512 from all time origins (exact integer sums in the kernel).
  L = 128: seeds 1000..3999 (3,000 seeds, 1.2e10 ticks).  L = 64: seeds 10000..15999 (6,000 seeds, 2.4e10
  ticks). Sized from the pilot's noise (below) for a 95% half-width of about 0.35 on R1 and 0.3 on R2.
  Per seed and template m(t): amplitude a = sum_t m(t) c(t) / sum_t m(t)^2 over the window (least squares, no
  intercept), c the mean of the two stresses.

TESTS (95% intervals: Student t over seeds; Welch for differences)
  G0 (normalisation, both boxes, must pass or everything below is void): |c(0) - 1/4| <= 0.001; total particle
     number and momentum of the final state exactly as at the start for every seed.
  T1 (primary; free of any local transient): window 32..256, template m = pred_128 - pred_64.
     R1 = mean_seeds a(L = 128) - mean_seeds a(L = 64). Prediction R1 = 1; no box-dependent slow part: R1 = 0.
  T2 (single box, late window): L = 128, window 96..384, template pred_128. R2 = mean a. Prediction 1; no tail 0.
     Not transient-free: a transient surviving to lag 96 would push R2 up.
  Reading rule, each test: SEEN if the interval excludes 0 and contains 1; ABSENT if it contains 0 and excludes 1;
     MISMATCH if it excludes both; UNDECIDED if it contains both. If the half-width exceeds 0.5 the test is also
     marked UNDERPOWERED.
  Overall: "tail seen at the predicted size" only if T1 is SEEN and T2 is not ABSENT. "Ruled out at the predicted
     size" only if T1 is ABSENT. Anything else is reported as it falls.
  Reported, not tests: R on the unscaled (pure Boltzmann) templates; T2-style amplitudes for L = 128 on 64..256 and
     128..512 and for L = 64 on 48..192; the two stresses separately; the local transient c_L(t) - pred_L(t)
     averaged over lags 32..64 in each box (the assumption behind T1 says the two agree); the plain 1/t fit A on
     64..256 for comparison with earlier runs; the Green-Kubo sum to lag 512 for each box.

PREREGISTRATION: this file, the kernel and tests/test_fhp_tail_box.py, tests/test_fhp_kernel_bits.py were committed
before any run on seeds 1000..3999 or 10000..15999. Pilots before the commit: kernel timing and bit-exactness on
throwaway states; seeds 900..931 (L = 128) and 950..981 (L = 64) with T = 1,000,000, run on an earlier draft of the
kernel (same rule, tie-bit words laid out differently), for timing, an end-to-end check, and the noise per seed.
What was seen: the full analysis for the first four seeds of each box (R1 = 7 +/- 28, R2 = 2 +/- 7: no
information), and the standard deviation per 1e6-tick seed of the registered amplitudes (14.1 and 17.7 for T1's two
boxes, 14.7 for T2), which set the number of seeds. The existing L = 128 data of PR 32 (8e6 ticks, A = 0.0009 +/-
0.0049) had been seen. The windows were chosen before the pilot and not changed after it. Team decisions (Chris may
override): windows, the 0.5 power rule, the two boxes, the decay-rate scales.

AMENDMENT 1 (committed while the run was in progress and before any registered result was computed or read;
prompted by the outside reviews of the registration: ChatGPT P1-TAIL-01..05, P2-TAIL-06..08, Grok P1). The run, the
seeds, the windows, T1, T2 and the original reading rule above are unchanged and are reported as registered. This
is a pilot-informed preregistration: the pilot amplitudes listed above were seen; production seeds are separate.
Added, all computed by `amendment_lines`:
  S1 (theory sensitivity, P1-TAIL-01 and -03): a second template from the FULL linearised propagator of the
     occupations, G_ab(k, t) = V M(k)^t V^T / 3 (V = the channels' Cartesian velocities) and, for the staggered
     field, w_a (S_a M(q))^t w_a / 4, with no eigenvalue cutoff and no projector approximation
     (`prediction_full`). The sum keeps the registered restriction |k| <= 0.7, and that restriction is physics, not
     convenience: summed over the whole Brillouin zone the momentum propagator would count the staggered modes a
     second time (a staggered momentum IS momentum at wave vector K_a) and with the wrong vertex, g / rho instead
     of the measured v / 2; the first draft of this amendment did that and gave a kernel that never decays. The
     cutoff is varied instead (0.5 and 1.0). The full form is unscaled Boltzmann, so it is compared with the
     registered UNSCALED template: R1 and R2 against both, and the ratio of the templates' norms on each window. A
     difference between them measures the error of the hydrodynamic-projector approximation.
  S2 (P2-TAIL-06): R1 and R2 with the sound damping scaled by 1.0 and by 1.12 instead of 1.0585.
  C1 (P1-TAIL-02; is the transient really the same in both boxes?): mean over lags 8..31, which are outside every
     test window, of [c_128 - c_64] - [full_128 - full_64], with its 95% interval. T1's assumption predicts 0. If
     the interval excludes 0, T1 is reported with the flag CANCELLATION NOT SHOWN.
  G1 (P1-TAIL-05): exact replay of one seed in 100 of each box (seeds divisible by 100) with the kernel's state
     output; the final state must have the registered particle number, zero momentum and zero for all three
     staggered momenta. Any failure voids the run.
  Stricter reading (P1-TAIL-04), reported next to the original "Overall" line:
     T1 SEEN, T2 SEEN: strong confirmation.  T1 SEEN, T2 UNDECIDED: difference signal confirmed, absolute amplitude
     unresolved.  T1 SEEN, T2 MISMATCH or ABSENT: difference signal confirmed, full model incomplete.  T1 ABSENT:
     registered difference amplitude excluded (an amplitude of 1 is excluded; that is not proof of no tail).
     T1 MISMATCH: quantitative prediction fails.  T1 UNDECIDED: primary test inconclusive.
  Provenance (P2-TAIL-07): the result file records SHA-256 of the kernel source and of each template, the compiler
     version and flags.
Not done here, named as the follow-up: a third box size (L = 192) as an independent replication of the box law.

Usage: python experiments/fhp_tail_box.py [theory|run|analyse|audit|all] [--workers N] [--pilot]
"""

from __future__ import annotations

import gzip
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
import fhp_boltzmann_dispersion as bd  # noqa: E402
import fhp_green_kubo as gk  # noqa: E402
import fhp_staggered as st  # noqa: E402
from simtheory.fhp_obs import CVEC, SQ3, D, rng_for  # noqa: E402

from simtheory.contracts import lattice_gas as lg  # noqa: E402

KERNEL_SRC = gk.ROOT / "experiments" / "c" / "fhp_kernel_bits.c"
MAXLAG = 512
T_RUN, BURN = 4_000_000, 4_000
BOXES = {128: tuple(range(1000, 4000)), 64: tuple(range(10000, 16000))}
PILOT = {128: tuple(range(900, 932)), 64: tuple(range(950, 982))}
T_PILOT = 1_000_000
W_DIFF, W_LATE = (32, 256), (96, 384)
SCALE_ORD, SCALE_STAG = 0.704 / bd.NU0, 1.025
POWER = 0.5
BLOCK = 250  # seeds per block in the published kernel file
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_tail_box.json"
KERNELS = gk.ROOT / "runs" / "2026-12-12_fhp_tail_box_kernels.json.gz"
RAW = Path(os.environ.get("ST_TAIL_RAW", str(gk.ROOT / "runs" / "fhp_tail_box.raw")))  # per-seed kernels (not committed)

# (J_xy, (J_xx - J_yy)/2) direction of the stress carried by staggered axis a (runs/2026-12-12_fhp_staggered.md)
J_AXIS = np.array([[0.0, 1.0], [SQ3 / 2, -0.5], [-SQ3 / 2, -0.5]])
G_Q, G_R = np.array([1.0, -1 / SQ3]), np.array([0.0, 2 / SQ3])  # reciprocal vectors of the q and r coordinates


# ---------------------------------------------------------------- theory

def box_vectors(L: int) -> np.ndarray:
    """The L^2 wave vectors of the box (Cartesian), each as its shortest periodic image; row 0 is k = 0."""
    out = []
    for m1 in range(L):
        for m2 in range(L):
            images = [2 * math.pi / L * (a * G_Q + b * G_R) for a in (m1, m1 - L) for b in (m2, m2 - L)]
            out.append(min(images, key=lambda k: float(k @ k)))
    return np.array(out)


def prediction(L: int, maxlag: int = MAXLAG, scale_ord: float = SCALE_ORD, scale_stag: float = SCALE_STAG,
               kmax: float = 0.7, d: float = D, scale_snd: float | None = None) -> dict[str, np.ndarray]:
    """Finite-box mode-coupling kernels, lags 0..maxlag: ordinary and staggered parts of c_xy and c_n.
    scale_snd (Amendment 1, S2) scales the sound damping separately; by default it equals scale_ord."""
    scale_snd = scale_ord if scale_snd is None else scale_snd
    t = np.arange(maxlag + 1, dtype=float)
    chi, chi_s, rho = 3 * d * (1 - d), 4 * d * (1 - d), 6 * d
    g, v = (1 - 2 * d) / (2 * (1 - d)), st.vertex(d)
    cv, jac = np.array(CVEC), bd.jacobian(d)
    stag_phase = [np.exp(-1j * st.staggered_k(a)) for a in range(3)]
    stag_w = [np.array(gk.STAGGERED[a][1], dtype=float) for a in range(3)]
    o_xy, o_n, s_axis = np.zeros(maxlag + 1), np.zeros(maxlag + 1), np.zeros((3, maxlag + 1))
    for k in box_vectors(L)[1:]:
        kk = math.sqrt(float(k @ k))
        if kk > kmax:  # too fast to matter at the lags used (and not hydrodynamic)
            continue
        m = np.diag(np.exp(-1j * (cv @ k))) @ jac
        w, vec = np.linalg.eig(m)
        slow = [i for i in range(6) if abs(w[i]) > 0.9]
        if len(slow) == 3:
            kh = k / kk
            th = np.array([-kh[1], kh[0]])
            i_t = max(slow, key=lambda i: abs((cv @ th) @ vec[:, i]) / np.linalg.norm(vec[:, i]))
            lam = w[next(i for i in slow if i != i_t)]
            e_t = np.exp(scale_ord * math.log(abs(w[i_t])) * t)
            e_s = np.exp(scale_snd * math.log(abs(lam)) * t) * np.cos(np.angle(lam) * t)
            gxx = th[0] ** 2 * e_t + kh[0] ** 2 * e_s
            gyy = th[1] ** 2 * e_t + kh[1] ** 2 * e_s
            gxy = th[0] * th[1] * e_t + kh[0] * kh[1] * e_s
            o_xy += gxx * gyy + gxy ** 2
            o_n += 0.5 * (gxx ** 2 + gyy ** 2 - 2 * gxy ** 2)
        for a in range(3):
            w, vec = np.linalg.eig(np.diag(stag_phase[a]) @ m)
            slow = [i for i in range(6) if abs(w[i]) > 0.9]
            if not slow:
                continue
            i = max(slow, key=lambda i: abs(stag_w[a] @ vec[:, i]) / np.linalg.norm(vec[:, i]))
            if abs(w[i].imag) > 1e-9 or w[i].real > 0:
                continue
            s_axis[a] += np.exp(2 * scale_stag * math.log(abs(w[i])) * t)
    n = L * L
    pre_o, pre_s = g * g * chi / rho ** 2 / n, v * v * chi_s ** 2 / (2 * chi) / n
    return {"ord_xy": pre_o * o_xy, "ord_n": pre_o * o_n,
            "stag_xy": pre_s * (J_AXIS[:, 0] ** 2) @ s_axis, "stag_n": pre_s * (J_AXIS[:, 1] ** 2) @ s_axis}


def prediction_full(L: int, maxlag: int = MAXLAG, kmax: float = 0.7, d: float = D) -> np.ndarray:
    """Amendment 1, S1: c(t) (mean of the two stresses) from the full linearised Boltzmann propagator at every
    wave vector with |k| <= kmax (ordinary modes) or |q| <= kmax (staggered modes): no eigenvalue cutoff, no
    projectors, no scaling. Batched matrix powers, no eigen-decomposition."""
    chi, chi_s, rho = 3 * d * (1 - d), 4 * d * (1 - d), 6 * d
    g, v = (1 - 2 * d) / (2 * (1 - d)), st.vertex(d)
    cv, jac = np.array(CVEC), bd.jacobian(d)
    ks = box_vectors(L)[1:]
    ks = ks[np.linalg.norm(ks, axis=1) <= kmax]
    phase = np.exp(-1j * (ks @ cv.T))                                    # (K, 6)
    m = phase[:, :, None] * jac[None]                                    # (K, 6, 6): collide, then stream
    x = np.broadcast_to(cv.astype(complex), (len(ks), 6, 2)).copy()      # M^t V^T
    ms, ys, ws = [], [], []
    for a in range(3):
        w = np.array(gk.STAGGERED[a][1], dtype=complex)
        ms.append((np.exp(-1j * st.staggered_k(a))[None, :] * phase)[:, :, None] * jac[None])
        ys.append(np.broadcast_to(w, (len(ks), 6)).copy())
        ws.append(w)
    out = np.zeros(maxlag + 1)
    pre_o, pre_s = g * g * chi / rho ** 2 / (L * L), v * v * chi_s ** 2 / (2 * chi) / (L * L)
    for t in range(maxlag + 1):
        gm = np.einsum("ia,kib->kab", cv, x) / 3                         # G_ab(k, t)
        xy = (gm[:, 0, 0] * gm[:, 1, 1].conj() + gm[:, 0, 1] * gm[:, 1, 0].conj()).real.sum()
        nn = 0.5 * (abs(gm[:, 0, 0]) ** 2 + abs(gm[:, 1, 1]) ** 2 - abs(gm[:, 0, 1]) ** 2
                    - abs(gm[:, 1, 0]) ** 2).sum()
        stag = 0.0
        for a in range(3):
            stag += float((abs(ys[a] @ ws[a] / 4) ** 2).sum())           # both stresses: sum_c j_{a,c}^2 = 1
        out[t] = (pre_o * (xy + nn) + pre_s * stag) / 2
        if t < maxlag:
            x = np.einsum("kij,kjb->kib", m, x)
            for a in range(3):
                ys[a] = np.einsum("kij,kj->ki", ms[a], ys[a])
    return out


def total(p: dict[str, np.ndarray]) -> np.ndarray:
    """c(t): the mean of the two stress kernels."""
    return (p["ord_xy"] + p["ord_n"] + p["stag_xy"] + p["stag_n"]) / 2


_TEMPLATES: dict | None = None


def templates() -> dict:
    """Registered templates (scaled) and the unscaled sensitivity variants, per box; cached on disk next to RAW."""
    global _TEMPLATES
    if _TEMPLATES is None:
        cache = RAW / "templates.npz"
        if cache.exists():
            z = np.load(cache)
            _TEMPLATES = {k: z[k] for k in z.files}
        else:
            _TEMPLATES = {}
            for L in BOXES:
                p = prediction(L)
                _TEMPLATES[f"pred_{L}"] = total(p)
                _TEMPLATES[f"pred_xy_{L}"] = p["ord_xy"] + p["stag_xy"]
                _TEMPLATES[f"pred_n_{L}"] = p["ord_n"] + p["stag_n"]
                _TEMPLATES[f"boltz_{L}"] = total(prediction(L, scale_ord=1.0, scale_stag=1.0))
            RAW.mkdir(parents=True, exist_ok=True)
            np.savez(cache, **_TEMPLATES)
    return _TEMPLATES


_AMEND: dict | None = None


def amendment_templates() -> dict:
    """Amendment 1 templates (S1, S2), cached next to RAW in their own file."""
    global _AMEND
    if _AMEND is None:
        cache = RAW / "templates_amendment1.npz"
        if cache.exists():
            z = np.load(cache)
            _AMEND = {k: z[k] for k in z.files}
        else:
            _AMEND = {}
            for L in BOXES:
                _AMEND[f"full_{L}"] = prediction_full(L)
                _AMEND[f"full05_{L}"] = prediction_full(L, kmax=0.5)
                _AMEND[f"full10_{L}"] = prediction_full(L, kmax=1.0)
                _AMEND[f"snd100_{L}"] = total(prediction(L, scale_snd=1.0))
                _AMEND[f"snd112_{L}"] = total(prediction(L, scale_snd=1.12))
            RAW.mkdir(parents=True, exist_ok=True)
            np.savez(cache, **_AMEND)
    return _AMEND


def amplitude(c: np.ndarray, m: np.ndarray, window: tuple[int, int]) -> float:
    lo, hi = window
    if not 1 <= lo <= hi < min(len(c), len(m)):
        raise ValueError("window must lie within the lags of both arrays")
    mm = m[lo:hi + 1]
    den = float(mm @ mm)
    if den <= 0:
        raise ValueError("template vanishes on the window")
    return float(mm @ c[lo:hi + 1]) / den


# ---------------------------------------------------------------- start state and kernel

def _sigmas(L: int) -> list[np.ndarray]:
    r, q = np.mgrid[0:L, 0:L]
    return [1 - 2 * ((alpha * q + beta * r) & 1) for (alpha, beta), _ in gk.STAGGERED]


def equilibrium_zero(seed: bytes, L: int) -> np.ndarray:
    """gk.equilibrium (exact particle number, zero momentum), then particles are moved between cells, each staying
    in its channel, until the three staggered momenta are exactly zero too. Moves keep number and momentum."""
    if L % 2:
        raise ValueError("staggered momenta need an even box")
    cells = gk.equilibrium(seed, L)
    rng = rng_for(seed, L, "-", "gk0")
    sig = _sigmas(L)
    gs = list(gk.staggered_momenta(cells, 0))
    if any(x % 2 for x in gs):
        raise RuntimeError("odd staggered momentum cannot be zeroed (should not happen at zero momentum)")
    weights = [w for _, w in gk.STAGGERED]
    while any(gs):
        i = int(rng.integers(6))
        r1, q1, r2, q2 = (int(x) for x in rng.integers(L, size=4))
        if not (cells[r1, q1] >> i & 1) or (cells[r2, q2] >> i & 1):
            continue
        new = [gs[a] + weights[a][i] * int(sig[a][r2, q2] - sig[a][r1, q1]) for a in range(3)]
        if sum(abs(x) for x in new) < sum(abs(x) for x in gs):
            cells[r1, q1] ^= 1 << i
            cells[r2, q2] ^= 1 << i
            gs = new
    return cells


_KERNEL: Path | None = None


def kernel() -> Path:
    """Compile the bit-packed kernel once per process tree. ST_FHP_NATIVE=1 adds -march=native
    -mprefer-vector-width=512 (three to four times faster where AVX-512 exists; same output, the kernel is
    integer-only, and tests/test_fhp_kernel_bits.py compares the two builds)."""
    global _KERNEL
    if _KERNEL is None:
        env = os.environ.get("ST_FHP_KERNEL_BITS")
        if env and Path(env).exists():
            _KERNEL = Path(env)
        else:
            cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
            if cc is None:
                raise RuntimeError("no C compiler found")
            out = Path(tempfile.mkdtemp(prefix="fhp_kernel_bits_")) / "fhp_kernel_bits"
            flags = ["-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ST_SANITIZE"):
                flags += ["-O1", "-g", "-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
            else:
                flags += ["-O3"] + (["-march=native", "-mprefer-vector-width=512"] if os.environ.get("ST_FHP_NATIVE") else [])
            subprocess.run([cc, *flags, "-o", str(out), str(KERNEL_SRC)], check=True)
            os.environ["ST_FHP_KERNEL_BITS"] = str(out)
            _KERNEL = out
    return _KERNEL


def _run(cells: np.ndarray, key: int, ticks: int, mode: str, *extra: int) -> bytes:
    if cells.ndim != 2 or cells.dtype != np.uint8 or cells.shape[1] % 64 or int(cells.max(initial=0)) > 63:
        raise ValueError("cells must be a (H, W) uint8 array of channel bytes with W a multiple of 64")
    if not (isinstance(key, int) and 0 <= key < 2 ** 64 and isinstance(ticks, int) and ticks >= 0):
        raise ValueError("key must be a u64 and ticks a non-negative int")
    h, w = cells.shape
    res = subprocess.run([str(kernel()), str(w), str(h), str(key), str(ticks), mode, *map(str, extra)],
                         input=np.ascontiguousarray(cells).tobytes(), capture_output=True, check=True)
    return res.stdout


def evolve(cells: np.ndarray, key: int, ticks: int) -> np.ndarray:
    return np.frombuffer(_run(cells, key, ticks, "state"), dtype=np.uint8).reshape(cells.shape).copy()


def stress_series(cells: np.ndarray, key: int, ticks: int) -> np.ndarray:
    return np.frombuffer(_run(cells, key, ticks, "stress"), dtype=np.int64).reshape(-1, 2)


def acf_sums(cells: np.ndarray, key: int, ticks: int, maxlag: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(2, maxlag + 1) integer sums of S(t) S(t + lag); the two sums of S; the six final channel counts."""
    a = np.frombuffer(_run(cells, key, ticks, "acf", maxlag), dtype=np.int64)
    m = maxlag + 1
    if len(a) != 2 * m + 8:
        raise RuntimeError("unexpected kernel output length")
    return a[:2 * m].reshape(2, m).copy(), a[2 * m:2 * m + 2].copy(), a[2 * m + 2:].copy()


def word_bits(key: int, tick: int, width: int, height: int) -> np.ndarray:
    """The kernel's tie bits as a (height, width) array, for the bit-exactness test against simtheory.fast.step."""
    from tiebit_prf import M1, G, mix64
    with np.errstate(over="ignore"):
        zt = mix64(np.uint64(key) ^ (np.uint64(tick) * G))
        j = np.arange(width // 64, dtype=np.uint64)[None, :]
        r = np.arange(height, dtype=np.uint64)[:, None]
        words = mix64(zt ^ mix64(mix64(j ^ M1) ^ r))
    q = np.arange(width)
    return ((words[:, q // 64] >> (q % 64).astype(np.uint64)) & np.uint64(1)).astype(np.uint8)


def kernels_from_sums(sums: np.ndarray, ticks: int, sites: int) -> np.ndarray:
    """(2, maxlag + 1): c_xy(t) and c_n(t), as gk.kernels_from_series."""
    pairs = ticks + 1 - np.arange(sums.shape[1])
    return np.stack([3 / 16 * sums[0] / pairs, 1 / 16 * sums[1] / pairs]) / (sites * gk.CHI)


# ---------------------------------------------------------------- run

def run_job(job: tuple[int, int, int]) -> tuple[int, int]:
    L, seed_i, ticks = job
    path = RAW / f"c_{L}_{seed_i}_{ticks}.npy"
    if path.exists():
        return L, seed_i
    seed = seed_i.to_bytes(32, "little")
    cells = equilibrium_zero(seed, L)
    cells = evolve(cells, gk.key_for(seed, "burn"), BURN)
    if gk.totals(cells) != (round(6 * D * L * L), 0, 0) or gk.staggered_momenta(cells, BURN) != (0, 0, 0):
        raise RuntimeError("conservation violated in burn-in")
    sums, _, counts = acf_sums(cells, gk.key_for(seed, "run"), ticks, MAXLAG)
    n = [int(x) for x in counts]
    final = (sum(n), sum(n[i] * lg.OFFSETS[i][0] for i in range(6)), sum(n[i] * lg.OFFSETS[i][1] for i in range(6)))
    if final != (round(6 * D * L * L), 0, 0):
        raise RuntimeError("conservation violated in the run")
    tmp = path.with_suffix(".tmp.npy")
    np.save(tmp, kernels_from_sums(sums, ticks, L * L))
    tmp.replace(path)
    return L, seed_i


def load(L: int, seeds: tuple[int, ...], ticks: int) -> np.ndarray:
    """(seeds, 2, MAXLAG + 1); raises if any registered seed is missing."""
    return np.stack([np.load(RAW / f"c_{L}_{s}_{ticks}.npy") for s in seeds])


def verdict(mean: float, half: float) -> str:
    has0, has1 = abs(mean) <= half, abs(mean - 1) <= half
    word = "UNDECIDED" if has0 and has1 else "ABSENT" if has0 else "SEEN" if has1 else "MISMATCH"
    return word + (" (UNDERPOWERED)" if half > POWER else "")


def analyse(data: dict[int, np.ndarray]) -> tuple[list[str], dict]:
    """Provisional statistics for supplied arrays. Only the G1-gated CLI can issue a run verdict."""
    tm = templates()
    c = {L: data[L].mean(axis=1) for L in data}  # per seed, mean of the two stresses
    lines, res = [], {}
    for L in sorted(data, reverse=True):
        c0, h0 = gk.mean_ci(c[L][:, 0])
        ok = abs(c0 - 0.25) <= 0.001
        res[f"G0_{L}"] = ok
        lines.append(f"G0, L = {L}: {len(c[L])} seeds; c(0) = {c0:.5f} ± {h0:.5f}  ->  {'PASS' if ok else 'FAIL'}")

    def amp(L: int, m: np.ndarray, window: tuple[int, int], cc: np.ndarray | None = None) -> np.ndarray:
        return np.array([amplitude(x, m, window) for x in (c[L] if cc is None else cc)])

    def diff(m: np.ndarray) -> tuple[float, float]:
        a1, h1 = gk.mean_ci(amp(128, m, W_DIFF))
        a2, h2 = gk.mean_ci(amp(64, m, W_DIFF))
        n1, n2 = len(c[128]), len(c[64])
        return gk.welch(a1, h1 / gk.t975(n1 - 1), n1, a2, h2 / gk.t975(n2 - 1), n2)

    r1, h1 = diff(tm["pred_128"] - tm["pred_64"])
    r2, h2 = gk.mean_ci(amp(128, tm["pred_128"], W_LATE))
    v1, v2 = verdict(r1, h1), verdict(r2, h2)
    res.update(R1=r1, R1_half=h1, T1=v1, R2=r2, R2_half=h2, T2=v2)
    lines.append(f"T1 (box difference, lags {W_DIFF[0]}..{W_DIFF[1]}): R1 = {r1:.3f} ± {h1:.3f}  ->  {v1}")
    lines.append(f"T2 (L = 128, lags {W_LATE[0]}..{W_LATE[1]}): R2 = {r2:.3f} ± {h2:.3f}  ->  {v2}")
    g0 = res["G0_128"] and res["G0_64"]
    if not g0:
        overall = "VOID (normalisation failed)"
    elif v1.startswith("SEEN") and not v2.startswith("ABSENT"):
        overall = "tail seen at the predicted size"
    elif v1.startswith("ABSENT"):
        overall = "tail ruled out at the predicted size"
    else:
        overall = "neither seen nor ruled out"
    res["overall"] = overall
    lines.append(f"Overall: {overall}")
    lines.append("Reported, not tests:")
    rb, hb = diff(tm["boltz_128"] - tm["boltz_64"])
    lines.append(f"- T1 with the unscaled (pure Boltzmann) template: {rb:.3f} ± {hb:.3f}")
    rb2, hb2 = gk.mean_ci(amp(128, tm["boltz_128"], W_LATE))
    lines.append(f"- T2 with the unscaled template: {rb2:.3f} ± {hb2:.3f}")
    for L, window in ((128, (64, 256)), (128, (128, 512)), (64, (48, 192))):
        a, h = gk.mean_ci(amp(L, tm[f"pred_{L}"], window))
        lines.append(f"- L = {L}, own template, lags {window[0]}..{window[1]}: {a:.3f} ± {h:.3f}")
    for name, idx in (("xy", 0), ("n", 1)):
        a, h = gk.mean_ci(amp(128, tm[f"pred_{name}_128"], W_LATE, data[128][:, idx]))
        lines.append(f"- L = 128, stress {name} alone, lags {W_LATE[0]}..{W_LATE[1]}: {a:.3f} ± {h:.3f}")
    tr = {}
    for L in sorted(data, reverse=True):
        tr[L] = gk.mean_ci((c[L][:, 32:65] - tm[f"pred_{L}"][32:65]).mean(axis=1))
        lines.append(f"- local transient, L = {L}: mean of c - prediction over lags 32..64 = "
                     f"{tr[L][0] * 1e6:+.2f} ± {tr[L][1] * 1e6:.2f} (units 1e-6)")
    n1, n2 = len(c[128]), len(c[64])
    dt, dh = gk.welch(tr[128][0], tr[128][1] / gk.t975(n1 - 1), n1, tr[64][0], tr[64][1] / gk.t975(n2 - 1), n2)
    lines.append(f"- transient, L = 128 minus L = 64: {dt * 1e6:+.2f} ± {dh * 1e6:.2f} (units 1e-6; T1 assumes 0)")
    for L in sorted(data, reverse=True):
        a, h = gk.mean_ci([gk.fit_tail(x, (64, 256)) for x in c[L]])
        s, sh = gk.mean_ci(c[L].sum(axis=1) - 0.125)
        lines.append(f"- L = {L}: plain 1/t fit on 64..256: A = {a:.5f} ± {h:.5f}; Green-Kubo sum to lag "
                     f"{MAXLAG}: {s:.4f} ± {sh:.4f}")
    res["lines"] = lines
    return lines, res


def strict_reading(v1: str, v2: str) -> str:
    """Amendment 1 (ChatGPT P1-TAIL-04)."""
    a, b = v1.split(" ")[0], v2.split(" ")[0]
    if a == "SEEN":
        return {"SEEN": "strong confirmation", "UNDECIDED": "difference signal confirmed, absolute amplitude "
                "unresolved"}.get(b, "difference signal confirmed, full model incomplete")
    return {"ABSENT": "registered difference amplitude excluded (not proof of no tail)",
            "MISMATCH": "quantitative prediction fails", "UNDECIDED": "primary test inconclusive"}[a]


def amendment_lines(data: dict[int, np.ndarray], res: dict) -> list[str]:
    tm, am = templates(), amendment_templates()
    c = {L: data[L].mean(axis=1) for L in data}
    n1, n2 = len(c[128]), len(c[64])

    def r1(m128: np.ndarray, m64: np.ndarray) -> tuple[float, float]:
        m = m128 - m64
        a1, h1 = gk.mean_ci([amplitude(x, m, W_DIFF) for x in c[128]])
        a2, h2 = gk.mean_ci([amplitude(x, m, W_DIFF) for x in c[64]])
        return gk.welch(a1, h1 / gk.t975(n1 - 1), n1, a2, h2 / gk.t975(n2 - 1), n2)

    def r2(m: np.ndarray) -> tuple[float, float]:
        return gk.mean_ci([amplitude(x, m, W_LATE) for x in c[128]])

    def norm(m: np.ndarray, w: tuple[int, int]) -> float:
        return float(np.linalg.norm(m[w[0]:w[1] + 1]))

    lines = ["Amendment 1:"]
    full_d, boltz_d = am["full_128"] - am["full_64"], tm["boltz_128"] - tm["boltz_64"]
    lines.append(f"- S1 template norms, full propagator / registered unscaled: T1 window {norm(full_d, W_DIFF) / norm(boltz_d, W_DIFF):.3f}"
                 f", T2 window {norm(am['full_128'], W_LATE) / norm(tm['boltz_128'], W_LATE):.3f}")
    for name, pair in (("S1 full propagator (unscaled)", (am["full_128"], am["full_64"])),
                       ("S1 full propagator, cutoff 0.5", (am["full05_128"], am["full05_64"])),
                       ("S1 full propagator, cutoff 1.0", (am["full10_128"], am["full10_64"])),
                       ("S1 registered form, unscaled", (tm["boltz_128"], tm["boltz_64"])),
                       ("S2 sound damping scale 1.00", (am["snd100_128"], am["snd100_64"])),
                       ("S2 sound damping scale 1.12", (am["snd112_128"], am["snd112_64"]))):
        a, h = r1(*pair)
        b, hb = r2(pair[0])
        lines.append(f"- {name}: R1 = {a:.3f} ± {h:.3f}; R2 = {b:.3f} ± {hb:.3f}")
    d128 = (c[128][:, 8:32] - am["full_128"][8:32]).mean(axis=1)
    d64 = (c[64][:, 8:32] - am["full_64"][8:32]).mean(axis=1)
    m1, h1 = gk.mean_ci(d128)
    m2, h2 = gk.mean_ci(d64)
    dd, dh = gk.welch(m1, h1 / gk.t975(n1 - 1), n1, m2, h2 / gk.t975(n2 - 1), n2)
    shown = abs(dd) <= dh
    res["C1"] = [dd, dh, shown]
    lines.append(f"- C1 transient beyond the full-propagator prediction, lags 8..31 (units 1e-6): L = 128 {m1 * 1e6:+.2f} ± "
                 f"{h1 * 1e6:.2f}; L = 64 {m2 * 1e6:+.2f} ± {h2 * 1e6:.2f}; difference {dd * 1e6:+.2f} ± {dh * 1e6:.2f}"
                 f"  ->  {'cancellation consistent' if shown else 'CANCELLATION NOT SHOWN'}")
    res["strict"] = strict_reading(res["T1"], res["T2"]) + ("" if shown else " (CANCELLATION NOT SHOWN)")
    lines.append(f"- stricter reading: {res['strict']}")
    return lines


def audit_job(job: tuple[int, int, int]) -> bool:
    """G1 of Amendment 1: replay one seed exactly and check every conserved quantity of the final state."""
    L, seed_i, ticks = job
    seed = seed_i.to_bytes(32, "little")
    cells = evolve(equilibrium_zero(seed, L), gk.key_for(seed, "burn"), BURN)
    final = evolve(cells, gk.key_for(seed, "run"), ticks)
    sums, _, counts = acf_sums(cells, gk.key_for(seed, "run"), MAXLAG, MAXLAG)  # same key: same first ticks
    del sums, counts
    return (gk.totals(final) == (round(6 * D * L * L), 0, 0)
            and gk.staggered_momenta(final, BURN + ticks) == (0, 0, 0)
            and gk.staggered_momenta(cells, BURN) == (0, 0, 0))


def _audit_jobs(plan: dict[int, tuple[int, ...]], ticks: int, pilot: bool = False) -> list[tuple[int, int, int]]:
    return sorted((L, s, ticks) for L in plan for s in plan[L] if s % 100 == 0 or (pilot and s % 8 == 0))


def _require_g1(path: Path, jobs: list[tuple[int, int, int]]) -> dict:
    """Reject count-only legacy passes. Rerun the audit stage to establish exact replay coverage."""
    try:
        audit = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit("INCOMPLETE - G1 missing or unreadable (run the audit stage first)") from exc
    if isinstance(audit, dict) and audit.get("pass") is False:
        raise SystemExit("VOID - G1 FAILED")
    rows = audit.get("jobs") if isinstance(audit, dict) else None
    if (not jobs or not isinstance(rows, list) or audit.get("pass") is not True
            or type(audit.get("seeds")) is not int or audit["seeds"] != len(jobs)
            or not all(isinstance(row, list) and len(row) == 3 and all(type(x) is int for x in row) for row in rows)
            or sorted(map(tuple, rows)) != jobs):
        raise SystemExit("INCOMPLETE - G1 requires a pass over the exact replay jobs (rerun the audit stage)")
    return audit


def provenance() -> dict:
    import hashlib
    cc = shutil.which(os.environ.get("CC", "cc")) or "cc"
    version = subprocess.run([cc, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    both = {**templates(), **amendment_templates()}
    return {"kernel_source_sha256": hashlib.sha256(KERNEL_SRC.read_bytes()).hexdigest(),
            "compiler": version, "native_flags": bool(os.environ.get("ST_FHP_NATIVE")),
            "template_sha256": {k: hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
                                for k, v in sorted(both.items())}}


def publish(data: dict[int, np.ndarray], res: dict) -> None:
    # Also guard direct calls and check for changed evidence before opening either output.
    if res.get("G1") != _require_g1(RAW / f"audit_{T_RUN}.json", _audit_jobs(BOXES, T_RUN)):
        raise SystemExit("INCOMPLETE - G1 evidence differs from the report")
    tm = templates()
    blocks = {str(L): [data[L][i:i + BLOCK].mean(axis=0).tolist() for i in range(0, len(data[L]), BLOCK)]
              for L in data}
    with gzip.open(KERNELS, "wt") as f:
        json.dump({"note": f"mean kernels (c_xy, c_n), lags 0..{MAXLAG}, per block of {BLOCK} consecutive seeds",
                   "blocks": blocks, "templates": {k: v.tolist() for k, v in {**tm, **amendment_templates()}.items()}},
                  f)
    per_seed = {}
    for L in data:
        cc = data[L].mean(axis=1)
        per_seed[str(L)] = {
            "seeds": list(BOXES[L]), "c0": cc[:, 0].tolist(),
            "a_diff": [amplitude(x, tm["pred_128"] - tm["pred_64"], W_DIFF) for x in cc],
            "a_late": [amplitude(x, tm[f"pred_{L}"], W_LATE) for x in cc]}
    OUT.write_text(json.dumps({"result": res, "provenance": provenance(), "per_seed": per_seed}, indent=1) + "\n")


def main() -> None:
    args = sys.argv[1:]
    workers = os.cpu_count() or 1
    if "--workers" in args:
        i = args.index("--workers")
        workers = int(args[i + 1])
        del args[i:i + 2]
    stages = [a for a in args if not a.startswith("--")]
    what = stages[0] if stages else "all"
    if len(stages) > 1 or what not in ("theory", "run", "analyse", "audit", "all"):
        raise SystemExit("usage: fhp_tail_box.py [theory|run|analyse|audit|all] [--workers N] [--pilot]")
    pilot = "--pilot" in args
    plan, ticks = (PILOT, T_PILOT) if pilot else (BOXES, T_RUN)
    if what in ("theory", "all"):
        tm = templates()
        for L in BOXES:
            p = tm[f"pred_{L}"]
            print(f"prediction, L = {L}: t c(t) at lags 32, 64, 96, 128, 192, 256, 384 = "
                  + ", ".join(f"{p[t] * t:.5f}" for t in (32, 64, 96, 128, 192, 256, 384)))
        print(f"continuum: A = {gk.A_MCT_CORRECTED + st.a_stag():.5f}")
    if what in ("run", "all"):
        RAW.mkdir(parents=True, exist_ok=True)
        kernel()
        templates()
        jobs = [(L, s, ticks) for L in plan for s in plan[L]]
        t0, done = time.time(), 0
        with Pool(workers) as pool:
            for _ in pool.imap_unordered(run_job, jobs):
                done += 1
                if done % 500 == 0 or done == len(jobs):
                    print(f"{done}/{len(jobs)} jobs, {time.time() - t0:.0f} s", flush=True)
    audit = RAW / f"audit_{ticks}.json"
    jobs = _audit_jobs(plan, ticks, pilot)
    if what in ("audit", "all"):
        RAW.mkdir(parents=True, exist_ok=True)
        audit.write_text("{}", encoding="utf-8")  # an interrupted replay cannot leave a stale pass
        with Pool(workers) as pool:
            ok = pool.map(audit_job, jobs)
        passed = bool(jobs) and len(ok) == len(jobs) and all(x is True for x in ok)
        audit.write_text(json.dumps({"seeds": len(jobs), "jobs": jobs, "pass": passed}), encoding="utf-8")
        print(f"G1 exact replay of {len(jobs)} seeds: {'PASS' if passed else 'FAIL'}")
        if not passed:
            raise SystemExit("VOID - G1 FAILED")
    if what in ("analyse", "all"):
        g1 = _require_g1(audit, jobs)  # before loading kernels, computing either reading or publishing
        data = {L: load(L, plan[L], ticks) for L in plan}
        lines, res = analyse(data)
        lines += amendment_lines(data, res)
        res["G1"] = g1
        lines.append(f"- G1 exact replay of {g1['seeds']} seeds: PASS (required before analysis)")
        res["lines"] = lines
        if not pilot:
            publish(data, res)
        print("\n".join(lines))


if __name__ == "__main__":
    main()
