"""Registered: where does the stress-tail shortfall arise? A direct test of the two steps of mode coupling.
Id fhp-tail-fourpoint-v1. This file was committed and pushed with the plan BEFORE any registered seed was run.

Background. The box dependence of the FHP-I stress tail is about two thirds of the leading-order mode-coupling
prediction, in three registered tests; the last one (runs/2026-12-13_fhp_tail_measured.md) replaced the model
propagators with measured ones and the shortfall stayed (128 minus 64 box: 0.643 +/- 0.267). The prediction for
the stress kernel c(t) = <J(t) J(0)> / (N chi) is a chain of three approximate equalities at long lags:

      <J(t) J(0)>   =(1)   <J(t) Q(0)>   =(2)   <Q(t) Q(0)>   =(3)   W(t)

  Q is the retained quadratic projection of the stress: the part of J that is a sum of products of two slow
    modes with |k| <= KCUT, with the exact static (product-measure) coefficients. Per stress c in {xy, n}:
      Q_c = a sum_k B_c(k) + sum_a b_ca sum_q (|theta_a(q)|^2 - N chi_s),      one k from each pair (k, -k), k != 0,
      B_xy = Re p_x(k) p_y(k)*,  B_n = (|p_x|^2 - |p_y|^2) / 2,
      a = kappa_3 w / (chi^2 N / 2),  b_ca = kappa_3 w_ca / (chi_s^2 N)   (w, w_ca: fm.expected_vertex / kappa_3).
    These are <J_c B> / <B^2> with Gaussian equal-time fourth moments, so <J Q> = <Q Q> = W at lag 0.
  W(t) is the product (Wick, Gaussian) value of <Q(t) Q(0)> / (N chi) built from the two-point propagators of the
    same modes: the measured-input template of fm.template_from_groups, restricted to |k| <= KCUT.
  Step (3) is the factorisation of the four-point function of the modes: Delta_4(t) = <Q(t) Q(0)> / (N chi) - W(t).
  Step (2) says the stress at time t is correlated with pairs of modes at time 0 only through the linear
    regression of each mode (a three-point function; "the vertex does not change with time").
  Step (1) says the part of the stress outside Q is uncorrelated with the stress at long lags.
The earlier tests measured the left end against the right end. This run measures the two middle terms, with the
propagators for W taken from the same runs. No fitted number anywhere.

Why this is affordable. J is nearly white noise with variance 0.25 N chi; Q has about 1 / 1000 of that at KCUT = 0.3
and a correlation at lags 64..256 that is several percent of its own variance. So <Q Q> needs about 10^6 times
fewer ticks than <J J> for the same relative error, and <J Q> about 10^3 times fewer.

KCUT = 0.3 (the registered theory has 0.7). Chosen before this run from the PUBLISHED measured propagators of
fhp-tail-measured-v1: on lags 64..256 the modes with |k| <= 0.3 carry 0.990 (L = 64) and 0.991 (L = 128) of the
0.7 template and 0.999 of the 128-minus-64 difference template. A lower cutoff makes Q smaller and <J Q> less noisy.
Q restricted to |k| <= 0.3 is still a projection of J, and steps (2) and (3) are predictions for it as they stand.

RUN. Density 1/4, start state tb.equilibrium_zero, burn-in 4,000 ticks (tb.evolve), then T = 250,000 ticks per seed
with experiments/c/fhp_modes.c (the dynamics and tie bits of the bit-packed kernel, copied; tests/test_fhp_modes.py
checks the state bit for bit and the amplitudes against fm.fields). Seeds never used before in this project:
      L = 128: 73000..73255        L = 64: 74000..74255        (6.4e7 ticks each)
16 groups of 16 consecutive seeds per box. No L = 192 box: the primary result of the earlier tests is 128 minus 64,
and the time goes into its precision. Per tick the kernel forms seven series (two stresses, the two ordinary and
three staggered bilinear sums) and accumulates all 49 correlations at lags 0..256, all time origins; and the
propagators of every retained mode with time origins every 4 ticks.

ESTIMATORS, per box, from sums over seeds (so they are ratios of sums, not means of ratios):
  corr(u, v)(lag) = sum over seeds and t of u(t + lag) v(t) / number of pairs - mean(u) mean(v), means pooled over
     all ticks of all seeds in the estimate (they are zero in theory up to 1 / N; the subtraction is harmless).
  C_QQ = mean over the two stresses of corr(Q_c, Q_c) / (N chi)
  C_JQ = mean over the two stresses of [corr(J_c, Q_c) + corr(Q_c, J_c)] / 2 / (N chi)     (both time orders)
  W    = fm.template_from_groups on the 16 group propagators (products over pairs of DIFFERENT groups: no noise bias)
  R(C; W) = least-squares amplitude of C on W over lags 64..256 (tb.amplitude; the window of the earlier tests).
  Errors: delete-one-group jackknife of the whole estimate (C and W together), 16 groups; 95% half-width =
     2.131 (Student t, 15 degrees of freedom) times the jackknife standard error. For a difference of boxes the
     jackknife is run over the groups of each box in turn and the two errors are added in quadrature.

REGISTERED QUANTITIES (each predicted to be 1 by leading-order mode coupling):
  D3 = R(C_QQ,128 - C_QQ,64; W_128 - W_64)     step (3) on the box difference        (like for like with MA)
  D2 = R(C_JQ,128 - C_JQ,64; W_128 - W_64)     steps (2) and (3) together on the box difference
  S3_L = R(C_QQ,L; W_L),  S2_L = R(C_JQ,L; W_L)  for L = 128 and L = 64               (single boxes)
READING of each: HOLDS if the whole 95% interval lies inside [0.90, 1.10]; FAILS LOW if it lies below 0.90;
  FAILS HIGH if above 1.10; otherwise UNDECIDED.
OVERALL (decided by D3 and D2; registered wording):
  F  D3 FAILS LOW: "the four-point function of the slow modes does not factorise: the connected part is negative
     on the window". If also |D3 - 0.643| <= hypot(half, 0.267): "and it is of the size of the stress-tail shortfall".
  P  D3 HOLDS and D2 FAILS LOW: "the slow modes are Gaussian enough (the four-point function factorises) but the
     stress does not follow the quadratic projection: the loss is in the three-point step". Same size clause for D2.
  N  D3 HOLDS and D2 HOLDS: "both retained steps hold to 10%; the shortfall is in step (1), the part of the
     stress outside the quadratic projection" (then <J(t) (J - Q)(0)> must be negative on the window; not measured
     here, the stress noise is too large for this run).
  Anything else (an UNDECIDED or a FAILS HIGH among D3, D2): "no conclusion on the box difference", and the
     single-box readings are reported as they fall, without an overall claim.
  If S3_128 or S2_128 reads differently from D3 or D2 (HOLDS against FAILS), the overall line carries the flag
     "single box and box difference disagree".
VALIDITY GATES (a failure means no overall conclusion):
  G1 conservation: the final channel counts of every seed give 6 d N particles and zero momentum.
  G2 equal-time susceptibilities: mean over modes of G_xx(0), G_yy(0), g_a(0) within 0.01 of 1, G_xy(0) within
     0.01 of 0, per box.
  G3 lag zero: C_QQ(0) / W(0) within 0.02 of 1 and C_JQ(0) / W(0) within 0.03 of 1, per box. (The second is the
     static vertex measured to a fraction of a percent; the first is Gaussian statics.)
  G4 cutoff: R(W_L; published measured template of fhp-tail-measured-v1, cutoff 0.7) in [0.96, 1.02] for both boxes.
REPORTED, NOT TESTS, fixed in advance: Delta_4 = C_QQ - W and C_JQ - W in the four bands 64..95, 96..127, 128..191,
  192..256 per box with jackknife errors; the same ratios on the earlier window 16..63; each stress separately;
  ordinary part alone (Q without the staggered sums, against the ordinary part of W) and staggered part alone;
  the two time orders of <J Q> separately; the cross correlation of Q_xy with Q_n (zero by symmetry); the
  existing long-run stress kernels (re-test, 5,800 / 9,400 seeds) against the new W: R_JJ for the difference.
SEEN BEFORE THIS COMMIT: everything published about the earlier tests, including the measured propagators used to
  choose KCUT. From the new kernel: timing runs and the checks of tests/test_fhp_modes.py on unregistered seeds
  (99164, 99165, 99228; at most 20,000 ticks), whose correlation output was compared with direct sums at a few
  lags for equality only, and one 3,000-tick smoke run of seed 99166 (L = 64) whose array shapes and conservation
  flag were printed; no ratio to W was formed from any real data. The analysis code was run on synthetic Gaussian
  series only (tests/test_fhp_tail_fourpoint.py).
PRIOR (Claude, stated so it can be held against the result): the modes are sums of thousands of cells, so I expect
  S3 and D3 to HOLD (within 5% of 1). For step (2) I have no strong expectation: N about 50%, P about 30%, F about
  20%. D2 may come out UNDECIDED: its half-width is expected near 0.1.
Team decisions (Chris may override): KCUT 0.3, the 10% band, 16 groups, 250,000 ticks per seed, no 192 box.

AMENDMENT 1 (committed while the measurement was still computing; `analyse` had not been run and no raw file had
been opened. Prompted by the two outside reviews of the registration at commit 8b200f1: Grok, "proceed", two
optional points, docs/reviews/REVIEW_TailFourpointRegistration_Grok_2026-12-13.md; ChatGPT, "amend before
unblinding", P1-4PT-01 to -08 and eight P2, docs/reviews/REVIEW_TailFourpointRegistration_ChatGPT_2026-12-13.md).
Seeds, run lengths, cutoff, window, estimators and the 10% band are unchanged. Everything registered above is still
computed and printed as registered; the lines marked "(Amendment 1)" are the ones we stand on where they differ.
  A1 (4PT-01) A low D3 is a statement about the box DIFFERENCE, not about the sign of the connected four-point
     function in either box (a connected part that is positive in both boxes and larger in the small one gives the
     same D3). Amended wording of F: "the retained quadratic stress correlation has a box dependence smaller than
     its Wick value; the connected four-point part lowers the registered finite-size amplitude".
  A2 (4PT-02) D2 mixes steps (2) and (3). Registered direct residuals, with dW = W_128 - W_64 and the linear
     functional A[X] = sum_w X dW / sum_w dW^2 on the window (so D3 = A[dC_QQ], D2 = A[dC_JQ]):
        E3 = A[dC_QQ - dW] = D3 - 1        E2 = A[dC_JQ - dC_QQ] = D2 - D3        E1 = A[dC_JJ - dC_JQ]
     so that R_JJ - 1 = E1 + E2 + E3 exactly. E2 is computed inside every jackknife replicate (the covariance of
     <JQ> and <QQ> is kept). Reading of a residual: ZERO if its whole 95% interval lies inside [-0.10, +0.10];
     DEFICIT if it lies below -0.10; EXCESS if above +0.10; otherwise UNDECIDED. Intervals are marginal (no
     multiplicity correction); separate ZERO readings of E2 and E3 do not make their sum ZERO, and D2 stays printed.
  A3 (4PT-03) E1 is registered as a cross-run residual: dC_JJ from the existing long-run stress kernels of the
     re-test (5,800 and 9,400 seeds), dC_JQ and dW from this run. Its half-width is the Welch half-width of the
     kernels combined in quadrature with 2.131 times the jackknife error of the new part. If the kernel file is not
     available E1 is not computed. Step (1) is only called a deficit if E1's interval lies below 0.
  A4 (4PT-04) Q is the Gaussian-static quadratic projection with product-measure vertices: its coefficients use
     the diagonal Gaussian covariance of the bilinears, not the exact finite-N covariance matrix. Its lag-zero
     identities are leading-order predictions, tested by G3. Reported in addition: the equal-time covariance matrix
     of the seven series, and the lag-zero orthogonality residual Cov(J - Q, Q_part) / Var(Q_part) for the ordinary
     and the staggered part and each stress.
  A5 (4PT-05) New gate G5 on the DIFFERENCE template: A_old[dW] = <dW, dW_old> / |dW_old|^2 within [0.95, 1.05] and
     the cosine of dW and dW_old at least 0.99 on the window (dW_old: published measured template, cutoff 0.7).
     Conclusions are about the retained modes |k| <= 0.3; a passing gate says nothing about non-Gaussian
     correlations of the omitted modes.
  A6 (4PT-06) Time dependence. For E3 and E2 the residual is also formed in the four bands 64..95, 96..127,
     128..191, 192..256 on the box difference, with the jackknife covariance of the four band means (both boxes
     added). Zero test: T^2 = r' C^-1 r, referred to Hotelling's distribution with 16 groups (p = x^6 (7 - 6 x),
     x = 12 / (12 + 4 f), f = T^2 / 5; approximate, the covariance is a sum of two jackknife estimates). A residual
     that reads ZERO in amplitude but has p < 0.05 here is reported as "amplitude agrees within 10%; the band test
     rejects a zero residual". A ZERO reading means "the registered template amplitude agrees within 10%", not
     "factorises throughout the window".
  A7 (4PT-07) Size clause, three-way, replacing the "of the size" clause above. With S = R_JJ - 1 on the new
     template (kernels) and E the residual that reads DEFICIT, the unexplained remainder is u = S - E:
     "quantitatively accounts for the shortfall" if u's 95% interval lies inside [-0.10, +0.10]; "different
     magnitude" if it excludes 0; otherwise "compatible with the shortfall; not resolved". (With the kernels'
     half-width near 0.27 the first is out of reach.) Without the kernel file: S = 0.643 - 1 with half-width 0.267.
  A8 (4PT-08) The planted-loss test of the first commit changed the static vertex and is caught by G3; it does not
     show that outcome P can be detected. New end-to-end synthetic cases with lag-zero gates passing:
     dynamic projection failure (J = Q + R, R orthogonal to Q at equal time and anticorrelated at long lags: E2
     DEFICIT, E3 ZERO), four-point failure (a mode pair that is a delayed, rotated copy of another: E3 DEFICIT),
     both together, and the Gaussian null. Not built: a correction common to both boxes that cancels in the
     difference (covered only by the single-box readings).
  AMENDED OVERALL (Amendment 1), for the retained modes, this window and these two boxes; gates G1 to G5:
     F   E3 DEFICIT: wording of A1, plus "step (2) also contributes" if E2 reads DEFICIT or EXCESS, plus A7.
     P   E3 ZERO and E2 DEFICIT: "the retained four-point amplitude agrees with its Wick value within 10%; the
         dynamic stress-projection step lowers the finite-size amplitude", plus A7.
     N   E3 ZERO and E2 ZERO: "the retained quadratic correlations agree with the Wick prediction at the
         registered precision. If the stress-tail deficit persists it involves contributions outside the retained
         projection"; "N confirmed" only if E1's interval lies below 0.
     X   E3 EXCESS, or E3 ZERO and E2 EXCESS: "excess: the step raises the finite-size amplitude".
     otherwise "undecided: no exclusive localisation".
     Flags: the A6 qualifier; and "single boxes read differently" if for either box the single-box residual
     (S3_L - 1, or S2_L - S3_L by joint jackknife) reads DEFICIT or EXCESS where the difference reads ZERO, or the
     reverse. Both boxes and both stresses are always printed.
  SMALLER POINTS (P2): the pooled mean product is reported in units of the template amplitude and E3, E2 are
     repeated without any mean subtraction; E3 and E2 are repeated with 8 and with 32 groups (16 stays primary);
     the antisymmetric part of <JQ> in time order is reported with its interval; lag-zero ratios are printed per
     stress and for the ordinary and staggered parts with errors; every raw file is checked (tick count, pair
     counts, finite values) and its SHA-256 recorded with the kernel source hash, compiler flags and commit; a
     stride-1 against stride-4 control and the float-history check run on unregistered seeds only
     (`controls`). Start states: tb.equilibrium_zero puts the particle number, the momentum and all three
     staggered momenta at exactly the same values (6 d N, 0, 0, 0, 0) in every seed, so there is no mixture of
     conserved sectors.

Usage: python experiments/fhp_tail_fourpoint.py measure [--workers N]
       python experiments/fhp_tail_fourpoint.py analyse
       python experiments/fhp_tail_fourpoint.py controls                 (unregistered seeds only)
       python experiments/fhp_tail_fourpoint.py posthoc                  (NOT registered; added after the result)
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
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_green_kubo as gk  # noqa: E402
import fhp_tail_box as tb  # noqa: E402
import fhp_tail_box3 as t3  # noqa: E402
import fhp_tail_measured as fm  # noqa: E402

SEEDS = {128: tuple(range(73000, 73256)), 64: tuple(range(74000, 74256))}
GROUPS = 16
T_MEAS = 250_000
MAXLAG = 256
STRIDE = 4
KCUT = 0.3
WINDOW = t3.W
EARLY = (16, 63)
T15 = 2.131  # Student t, 97.5%, 15 degrees of freedom
TCRIT = {8: 2.365, 16: 2.131, 32: 2.040}  # 7, 15, 31 degrees of freedom
ZERO = 0.10  # Amendment 1: equivalence band of a residual
BAND = (0.90, 1.10)
MA_JJ = (0.643, 0.267)  # the stress-tail result this is compared with (fhp-tail-measured-v1, MA)
SRC = gk.ROOT / "experiments" / "c" / "fhp_modes.c"
RAW = Path(os.environ.get("ST_TAIL_4PT_RAW", str(gk.ROOT / "runs" / "fhp_tail_fourpoint.raw")))
OUT = gk.ROOT / "runs" / "2026-12-13_fhp_tail_fourpoint.json"
OLD_TEMPLATES = fm.TEMPLATES

N_SERIES = 7
_EV = fm.expected_vertex()
J_SCALE = (math.sqrt(3) / 4, 0.25)      # J_xy = sqrt(3)/4 S1, J_n = S2 / 4


def coefficients(L: int, part: str = "all") -> tuple[np.ndarray, np.ndarray]:
    """(2, 7) each: J_c and Q_c as combinations of the seven series of fhp_modes.c."""
    n = L * L
    j, q = np.zeros((2, N_SERIES)), np.zeros((2, N_SERIES))
    for c in range(2):
        j[c, c] = J_SCALE[c]
        if part in ("all", "ord"):
            q[c, 2 + c] = _EV[c] / (fm.CHI ** 2 * n / 2)
        if part in ("all", "stag"):
            for a in range(3):
                q[c, 4 + a] = _EV[2 + 3 * c + a] / (fm.CHI_S ** 2 * n)
    return j, q


_BIN: Path | None = None


def binary() -> Path:
    """Compile fhp_modes.c once per process tree (flags as tb.kernel; ST_FHP_NATIVE=1 adds -march=native)."""
    global _BIN
    if _BIN is None:
        env = os.environ.get("ST_FHP_MODES")
        if env and Path(env).exists():
            _BIN = Path(env)
        else:
            cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
            if cc is None:
                raise RuntimeError("no C compiler found")
            out = Path(tempfile.mkdtemp(prefix="fhp_modes_")) / "fhp_modes"
            flags = ["-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ST_SANITIZE"):
                flags += ["-O1", "-g", "-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
            else:
                flags += ["-O3"] + (["-march=native"] if os.environ.get("ST_FHP_NATIVE") else [])
            subprocess.run([cc, *flags, "-o", str(out), str(SRC), "-lm"], check=True)
            os.environ["ST_FHP_MODES"] = str(out)
            _BIN = out
    return _BIN


def modes_file(L: int, kcut: float = KCUT) -> tuple[Path, int]:
    rows, cols, _ = fm.half_plane(L, kcut)
    path = Path(tempfile.gettempdir()) / f"fhp_modes_{L}_{kcut}_{os.getpid()}.txt"
    path.write_text(f"{len(rows)}\n" + "".join(f"{a} {b}\n" for a, b in zip(rows, cols)))
    return path, len(rows)


def run_kernel(cells: np.ndarray, key: int, ticks: int, mode: str, maxlag: int = MAXLAG, stride: int = STRIDE,
               kcut: float = KCUT) -> tuple[np.ndarray, int]:
    L = cells.shape[0]
    path, n = modes_file(L, kcut)
    try:
        res = subprocess.run([str(binary()), str(L), str(L), str(key), str(ticks), str(maxlag), str(stride), str(path),
                              mode], input=np.ascontiguousarray(cells).tobytes(), capture_output=True, check=True)
    finally:
        path.unlink(missing_ok=True)
    return np.frombuffer(res.stdout, dtype=np.float64), n


def unpack(o: np.ndarray, n: int, maxlag: int = MAXLAG) -> dict:
    m = maxlag + 1
    if len(o) != 49 * m + 7 + 14 * n * m + m + 6:
        raise RuntimeError("unexpected kernel output length")
    g = o[49 * m + 7:49 * m + 7 + 14 * n * m].reshape(7, n, m, 2)
    return {"acc": o[:49 * m].reshape(7, 7, m).copy(), "ssum": o[49 * m:49 * m + 7].copy(),
            "g": (g[..., 0] + 1j * g[..., 1]), "gcount": o[-6 - m:-6].copy(), "final": o[-6:].copy()}


def measure_seed(L: int, seed_i: int, ticks: int = T_MEAS, burn: int = tb.BURN) -> dict:
    seed = seed_i.to_bytes(32, "little")
    cells = tb.evolve(tb.equilibrium_zero(seed, L), gk.key_for(seed, "burn"), burn)
    o, n = run_kernel(cells, gk.key_for(seed, "meas4"), ticks, "corr")
    r = unpack(o, n)
    r["ticks"] = np.array(ticks)
    return r


def _job(job: tuple[int, int]) -> tuple[int, int]:
    L, s = job
    path = RAW / f"q_{L}_{s}_{T_MEAS}.npz"
    if not path.exists():
        r = measure_seed(L, s)
        tmp = path.with_suffix(".tmp.npz")
        np.savez(tmp, **r)
        tmp.replace(path)
    return L, s


# ---------------------------------------------------------------- analysis

def conserved(final: np.ndarray, L: int) -> bool:
    """G1 from the six final channel counts: particle number 6 d N and zero momentum."""
    c = [int(round(float(x))) for x in final]
    return sum(c) == round(6 * fm.D * L * L) and c[0] - c[3] == c[2] - c[5] == c[4] - c[1]


def load_groups(L: int, seeds: tuple[int, ...] | None = None, ticks: int = T_MEAS, raw: Path | None = None,
                groups: int = GROUPS, stride: int = STRIDE) -> dict:
    """Group sums: acc (G, 7, 7, lags), ssum (G, 7), ticks per group, group propagators normalised (G, 7, modes,
    lags), and the conservation flag. Every file is checked (Amendment 1): tick count, pair counts, finite values."""
    seeds = SEEDS[L] if seeds is None else seeds
    raw = RAW if raw is None else raw
    per = len(seeds) // groups
    if per * groups != len(seeds) or len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be distinct and divide into the groups")
    norm = np.array([fm.CHI] * 4 + [fm.CHI_S] * 3)[:, None, None] * (L * L)
    acc, ssum, g, ok, digest = [], [], [], True, hashlib.sha256()
    for gi in range(groups):
        a = s = gs = gc = None
        for sd in seeds[gi * per:(gi + 1) * per]:
            path = raw / f"q_{L}_{sd}_{ticks}.npz"
            digest.update(hashlib.sha256(path.read_bytes()).digest())
            z = np.load(path)
            lags = np.arange(z["acc"].shape[-1])
            expect = (ticks // stride + 1) - np.ceil(lags / stride) if "synthetic" not in z.files else z["gcount"]
            if int(z["ticks"]) != ticks or not np.array_equal(z["gcount"], expect) or not all(
                    np.isfinite(z[k]).all() for k in ("acc", "ssum", "g", "final")) or z["acc"].shape[:2] != (7, 7):
                raise RuntimeError(f"raw file {path.name} is inconsistent")
            ok = ok and conserved(z["final"], L)
            if a is None:
                a, s, gs, gc = z["acc"].copy(), z["ssum"].copy(), z["g"].astype(np.complex128), z["gcount"].copy()
            else:
                a += z["acc"]
                s += z["ssum"]
                gs += z["g"]
                gc += z["gcount"]
        acc.append(a)
        ssum.append(s)
        g.append(gs / gc / norm)
    lags = np.arange(acc[0].shape[-1])
    return {"L": L, "acc": np.array(acc), "ssum": np.array(ssum), "g": np.array(g), "tcrit": TCRIT[groups],
            "pairs": float(per) * (ticks + 1 - lags), "n_ticks": float(per) * (ticks + 1), "conserved": ok,
            "sha256": digest.hexdigest(), "files": len(seeds)}


def estimate(d: dict, keep: np.ndarray | None = None, part: str = "all", subtract_mean: bool = True) -> dict:
    """C_QQ, C_JQ (and pieces) and W from the groups in `keep` (default all). Lags 0..MAXLAG."""
    L = d["L"]
    keep = np.arange(len(d["acc"])) if keep is None else keep
    acc = d["acc"][keep].sum(axis=0) / (len(keep) * d["pairs"])
    mean = d["ssum"][keep].sum(axis=0) / (len(keep) * d["n_ticks"])
    mm = (mean[:, None] * mean[None, :])[:, :, None]
    cov = acc - mm if subtract_mean else acc                          # [i][j][lag]: i later, j earlier
    cj, cq = coefficients(L, part)
    norm = L * L * fm.CHI
    qq = np.array([np.einsum("i,j,ijl->l", cq[c], cq[c], cov) for c in range(2)]) / norm
    jq = np.array([np.einsum("i,j,ijl->l", cj[c], cq[c], cov) for c in range(2)]) / norm    # J later
    qj = np.array([np.einsum("i,j,ijl->l", cq[c], cj[c], cov) for c in range(2)]) / norm    # Q later
    cross = np.einsum("i,j,ijl->l", cq[0], cq[1], cov) / norm
    g = d["g"][keep]
    which = {"all": "all", "ord": "ord", "stag": "stag"}[part]
    w = fm.template_from_groups(g, L, which)     # already the mean of the two stresses (see its last line)
    static, mean_term = {}, 0.0
    if part == "all":
        c0 = (cov[:, :, 0] + cov[:, :, 0].T) / 2
        for name in ("ord", "stag"):
            cp = coefficients(L, name)[1]
            static[name] = [float((cj[c] - cq[c]) @ c0 @ cp[c] / (cp[c] @ c0 @ cp[c])) for c in range(2)]
        static["matrix"] = (c0 / np.sqrt(np.outer(np.diag(c0), np.diag(c0)))).tolist()
        mean_term = float(np.mean([cq[c] @ mm[:, :, 0] @ cq[c] for c in range(2)]) / norm)
    return {"static": static, "mean_term": mean_term,
            "qq": qq.mean(axis=0), "jq": (jq.mean(axis=0) + qj.mean(axis=0)) / 2, "jq_fwd": jq.mean(axis=0),
            "jq_bwd": qj.mean(axis=0), "qq_c": qq, "jq_c": (jq + qj) / 2, "cross": cross, "w": w,
            "w_c": per_stress_w(g, L), "g0": g.mean(axis=0)[:, :, 0].real}


def per_stress_w(g: np.ndarray, L: int) -> np.ndarray:
    """W for each stress separately (2, lags); their mean is fm.template_from_groups(g, L)."""
    xx, yy, xy, yx = g[:, 0], g[:, 1], g[:, 2], g[:, 3]
    o = [fm._pair(xx, yy) + fm._pair(xy, yx),
         0.5 * (fm._pair(xx, xx) + fm._pair(yy, yy) - fm._pair(xy, xy) - fm._pair(yx, yx))]
    stag = [fm._pair(g[:, 4 + a], g[:, 4 + a]) for a in range(3)]
    n = L * L
    pre_o, pre_s = fm.G_VERTEX ** 2 * fm.CHI / fm.RHO ** 2 / n, fm.V_VERTEX ** 2 * fm.CHI_S ** 2 / (2 * fm.CHI) / n
    return np.array([2 * pre_o * o[c] + 2 * pre_s * sum(tb.J_AXIS[a][c] ** 2 * stag[a] for a in range(3)) for c in range(2)])


def jack(fn, d: dict) -> tuple[float, float]:
    """Value of fn(estimate) on all groups and its delete-one-group jackknife standard error."""
    n = len(d["acc"])
    full = fn(estimate(d))
    reps = np.array([fn(estimate(d, np.delete(np.arange(n), i))) for i in range(n)])
    return full, fm.jack_se(full, reps)


def single(d: dict, key: str, window: tuple[int, int] = WINDOW, part: str = "all") -> tuple[float, float]:
    """R(C; W) for one box and its 95% half-width."""
    n = len(d["acc"])

    def fn(keep):
        e = estimate(d, keep, part)
        return tb.amplitude(e[key], e["w"], window)
    full = fn(None)
    reps = np.array([fn(np.delete(np.arange(n), i)) for i in range(n)])
    return full, d["tcrit"] * fm.jack_se(full, reps)


def difference(big: dict, small: dict, key: str, window: tuple[int, int] = WINDOW) -> tuple[float, float]:
    """R(C_big - C_small; W_big - W_small) and its 95% half-width (jackknife over each box, in quadrature)."""
    eb, es = estimate(big), estimate(small)

    def r(x, y):
        return tb.amplitude(x[key] - y[key], x["w"] - y["w"], window)
    full = r(eb, es)
    nb, ns = len(big["acc"]), len(small["acc"])
    rb = np.array([r(estimate(big, np.delete(np.arange(nb), i)), es) for i in range(nb)])
    rs = np.array([r(eb, estimate(small, np.delete(np.arange(ns), i))) for i in range(ns)])
    return full, big["tcrit"] * math.hypot(fm.jack_se(full, rb), fm.jack_se(full, rs))


# ---------------------------------------------------------------- Amendment 1

def _amp(x: np.ndarray, m: np.ndarray, window: tuple[int, int] = WINDOW) -> float:
    """A[X]: least-squares amplitude of x on m over the window (no positivity requirement on x)."""
    lo, hi = window
    return float(x[lo:hi + 1] @ m[lo:hi + 1]) / float(m[lo:hi + 1] @ m[lo:hi + 1])


def box_jack(big: dict, small: dict, fn, **kw) -> tuple[np.ndarray, np.ndarray]:
    """fn(estimate_big, estimate_small) -> vector. Returns its value on all groups and its jackknife covariance
    (delete one group of each box in turn; the two boxes are independent and their covariances add)."""
    eb, es = estimate(big, **kw), estimate(small, **kw)
    full = np.atleast_1d(np.asarray(fn(eb, es), dtype=float))
    cov = np.zeros((len(full), len(full)))
    for d, other, first in ((big, es, True), (small, eb, False)):
        n = len(d["acc"])
        reps = np.array([np.atleast_1d(fn(estimate(d, np.delete(np.arange(n), i), **kw), other) if first
                                       else fn(other, estimate(d, np.delete(np.arange(n), i), **kw))) for i in range(n)])
        dev = reps - reps.mean(axis=0)
        cov += (n - 1) / n * dev.T @ dev
    return full, cov


def _e32(eb: dict, es: dict) -> list[float]:
    dw = eb["w"] - es["w"]
    dqq, djq = eb["qq"] - es["qq"], eb["jq"] - es["jq"]
    return [_amp(dqq - dw, dw), _amp(djq - dqq, dw)]


def residuals(big: dict, small: dict, **kw) -> dict:
    """E3 and E2 on the box difference with 95% half-widths (joint jackknife)."""
    full, cov = box_jack(big, small, _e32, **kw)
    h = big["tcrit"] * np.sqrt(np.diag(cov))
    return {"E3": (float(full[0]), float(h[0])), "E2": (float(full[1]), float(h[1]))}


def single_residuals(d: dict) -> dict:
    """Single-box residuals S3 - 1 and S2 - S3 with 95% half-widths (joint jackknife)."""
    n = len(d["acc"])

    def fn(keep):
        e = estimate(d, keep)
        return np.array([_amp(e["qq"] - e["w"], e["w"]), _amp(e["jq"] - e["qq"], e["w"])])
    full = fn(None)
    reps = np.array([fn(np.delete(np.arange(n), i)) for i in range(n)])
    se = np.sqrt((n - 1) / n * ((reps - reps.mean(axis=0)) ** 2).sum(axis=0))
    return {"E3": (float(full[0]), float(d["tcrit"] * se[0])), "E2": (float(full[1]), float(d["tcrit"] * se[1]))}


def read0(e: float, half: float) -> str:
    if -ZERO <= e - half and e + half <= ZERO:
        return "ZERO"
    if e + half < -ZERO:
        return "DEFICIT"
    if e - half > ZERO:
        return "EXCESS"
    return "UNDECIDED"


def hotelling_p(t2: float, n: int = GROUPS, p: int = 4) -> float:
    """P(T^2 >= t2) for p = 4 band means and a covariance with n - 1 = 15 degrees of freedom: F(4, 12) tail."""
    if (n, p) != (16, 4):
        raise ValueError("closed form is for 16 groups and 4 bands")
    x = 12 / (12 + 4 * (t2 / 5))
    return float(x ** 6 * (7 - 6 * x))


def band_residuals(big: dict, small: dict) -> dict:
    """A6: band means of dC_QQ - dW and dC_JQ - dC_QQ, in units of the band mean of dW, and the zero test."""
    def fn(eb, es):
        dw = eb["w"] - es["w"]
        r3, r2 = (eb["qq"] - es["qq"]) - dw, (eb["jq"] - es["jq"]) - (eb["qq"] - es["qq"])
        return [float(r[lo:hi + 1].mean()) for r in (r3, r2) for lo, hi in t3.BANDS]
    full, cov = box_jack(big, small, fn)
    dw = estimate(big)["w"] - estimate(small)["w"]
    wb = np.array([float(dw[lo:hi + 1].mean()) for lo, hi in t3.BANDS])
    out = {"dw_bands": wb.tolist()}
    for i, name in enumerate(("E3", "E2")):
        r, c = full[4 * i:4 * i + 4], cov[4 * i:4 * i + 4, 4 * i:4 * i + 4]
        t2 = float(r @ np.linalg.solve(c, r))
        out[name] = {"bands": r.tolist(), "half": (big["tcrit"] * np.sqrt(np.diag(c))).tolist(), "t2": t2,
                     "p": hotelling_p(t2) if len(big["acc"]) == GROUPS else float("nan")}
    return out


def step_one(big: dict, small: dict, kernels: dict[int, np.ndarray] | None) -> dict | None:
    """A3: R_JJ on the new template and E1 = A[dC_JJ - dC_JQ], kernels from the long runs. None without kernels."""
    if kernels is None:
        return None
    cjj = {L: kernels[L].mean(axis=0)[:MAXLAG + 1] for L in (128, 64)}
    eb, es = estimate(big), estimate(small)
    m = np.zeros(kernels[128].shape[1])
    m[:MAXLAG + 1] = eb["w"] - es["w"]
    r_jj, h_data = t3.difference(kernels[128], kernels[64], m, WINDOW)

    def fn(a, b):
        dw = a["w"] - b["w"]
        rjj = _amp(cjj[128] - cjj[64], dw)
        e3, e2 = _e32(a, b)
        return [rjj, rjj - 1 - e3 - e2, rjj - 1 - e3, rjj - 1 - e2]      # R_JJ, E1, u after E3, u after E2
    full, cov = box_jack(big, small, fn)
    half = [math.hypot(h_data, big["tcrit"] * math.sqrt(cov[i, i])) for i in range(4)]
    return {"R_JJ": (float(full[0]), half[0]), "E1": (float(full[1]), half[1]),
            "u_E3": (float(full[2]), half[2]), "u_E2": (float(full[3]), half[3]), "data_half": h_data}


def size_clause(e: tuple[float, float], u: tuple[float, float] | None) -> str:
    """A7."""
    if u is None:                                    # no kernels: published shortfall, independent errors
        u = (MA_JJ[0] - 1 - e[0], math.hypot(MA_JJ[1], e[1]))
    if -ZERO <= u[0] - u[1] and u[0] + u[1] <= ZERO:
        return "it quantitatively accounts for the stress-tail shortfall"
    if abs(u[0]) > u[1]:
        return "its magnitude differs from the stress-tail shortfall"
    return "it is compatible with the stress-tail shortfall; not resolved"


def overall_amended(e3: tuple[float, float], e2: tuple[float, float], gates_ok: bool, e1: tuple[float, float] | None = None,
                    u3: tuple[float, float] | None = None, u2: tuple[float, float] | None = None,
                    band_p: dict[str, float] | None = None, singles: dict[int, dict] | None = None) -> str:
    if not gates_ok:
        return "no conclusion (a validity gate failed)"
    r3, r2 = read0(*e3), read0(*e2)
    if r3 == "DEFICIT":
        line = ("F: the retained quadratic stress correlation has a box dependence smaller than its Wick value; the "
                "connected four-point part lowers the registered finite-size amplitude")
        if r2 in ("DEFICIT", "EXCESS"):
            line += "; step (2) also contributes"
        line += "; " + size_clause(e3, u3)
    elif r3 == "ZERO" and r2 == "DEFICIT":
        line = ("P: the retained four-point amplitude agrees with its Wick value within 10%; the dynamic "
                "stress-projection step lowers the finite-size amplitude; " + size_clause(e2, u2))
    elif r3 == "ZERO" and r2 == "ZERO":
        line = ("N: the retained quadratic correlations agree with the Wick prediction at the registered precision. "
                "If the stress-tail deficit persists it involves contributions outside the retained projection")
        if e1 is not None and e1[0] + e1[1] < 0:
            line += ". N confirmed: the residual of the stress outside the retained projection is a deficit"
    elif r3 == "EXCESS" or (r3 == "ZERO" and r2 == "EXCESS"):
        line = f"X: excess: step ({3 if r3 == 'EXCESS' else 2}) raises the finite-size amplitude"
    else:
        return "undecided: no exclusive localisation"
    for name, r in (("E3", r3), ("E2", r2)):
        if r == "ZERO" and band_p is not None and band_p.get(name, 1.0) < 0.05:
            line += f" [{name}: amplitude agrees within 10%; the band test rejects a zero residual]"
    if singles is not None:
        odd = []
        for L, sr in sorted(singles.items()):
            for name, r in (("E3", r3), ("E2", r2)):
                rs = read0(*sr[name])
                if (r == "ZERO") != (rs == "ZERO") and "UNDECIDED" not in (r, rs) or {r, rs} == {"DEFICIT", "EXCESS"}:
                    odd.append(f"{name} at L = {L} reads {rs}")
        if odd:
            line += " [single boxes read differently: " + ", ".join(odd) + "]"
    return line


def amendment_lines(data: dict[int, dict], old: dict[int, np.ndarray] | None, kernels: dict[int, np.ndarray] | None,
                    gates_ok: bool, regroup: dict[int, dict[int, dict]] | None = None) -> tuple[list[str], dict]:
    big, small = data[128], data[64]
    lines, res = ["Amendment 1:"], {}
    if old is not None:
        dw = estimate(big)["w"] - estimate(small)["w"]
        do = (old[128] - old[64])[:MAXLAG + 1]
        sl = slice(WINDOW[0], WINDOW[1] + 1)
        r_cut = _amp(dw, do)
        cos = float(dw[sl] @ do[sl]) / math.sqrt(float(dw[sl] @ dw[sl]) * float(do[sl] @ do[sl]))
        ok = 0.95 <= r_cut <= 1.05 and cos >= 0.99
        gates_ok = gates_ok and ok
        lines.append(f"G5 cutoff on the difference template: A_old[dW] = {r_cut:.4f}, cosine {cos:.4f}  ->  {'PASS' if ok else 'FAIL'}")
        res["G5"] = [r_cut, cos, ok]
    e = residuals(big, small)
    bands = band_residuals(big, small)
    s1 = step_one(big, small, kernels)
    singles = {L: single_residuals(data[L]) for L in data}
    for name, label in (("E3", "E3 = A[dC_QQ - dW] (step 3)"), ("E2", "E2 = A[dC_JQ - dC_QQ] (step 2)")):
        lines.append(f"{label}: {e[name][0]:+.3f} ± {e[name][1]:.3f}  ->  {read0(*e[name])}")
        b = bands[name]
        lines.append("  bands, residual / band mean of dW: " + ", ".join(
            f"{r / w:+.3f} ± {h / abs(w):.3f}" for r, h, w in zip(b["bands"], b["half"], bands["dw_bands"]))
            + f"; zero test T^2 = {b['t2']:.2f}, p = {b['p']:.3f}")
    if s1 is not None:
        lines.append(f"R_JJ on the new template (long-run kernels): {s1['R_JJ'][0]:.3f} ± {s1['R_JJ'][1]:.3f}")
        lines.append(f"E1 = A[dC_JJ - dC_JQ] (step 1, cross-run): {s1['E1'][0]:+.3f} ± {s1['E1'][1]:.3f}  ->  {read0(*s1['E1'])}"
                     f"{' (interval below 0)' if s1['E1'][0] + s1['E1'][1] < 0 else ''}")
        lines.append(f"  check: E1 + E2 + E3 = {s1['E1'][0] + e['E2'][0] + e['E3'][0]:+.3f}, R_JJ - 1 = {s1['R_JJ'][0] - 1:+.3f}")
    else:
        lines.append("E1: long-run stress kernels not available here; not computed")
    for L in sorted(singles, reverse=True):
        sr = singles[L]
        lines.append(f"single box L = {L}: S3 - 1 = {sr['E3'][0]:+.4f} ± {sr['E3'][1]:.4f} ({read0(*sr['E3'])}), "
                     f"S2 - S3 = {sr['E2'][0]:+.3f} ± {sr['E2'][1]:.3f} ({read0(*sr['E2'])})")
    line = overall_amended(e["E3"], e["E2"], gates_ok, None if s1 is None else s1["E1"], None if s1 is None else s1["u_E3"],
                           None if s1 is None else s1["u_E2"], {k: bands[k]["p"] for k in ("E3", "E2")}, singles)
    lines.append(f"Overall (Amendment 1): {line}")
    res.update({"E3": list(e["E3"]), "E2": list(e["E2"]), "bands": bands, "step_one": s1, "overall": line, "gates_pass": gates_ok,
                "singles": {str(L): {k: list(v) for k, v in sr.items()} for L, sr in singles.items()}})
    lines.append("Amendment 1, reported:")
    for L in sorted(data, reverse=True):
        est = estimate(data[L])
        for c, name in enumerate(("xy", "n")):
            q0, sq = jack(lambda x, c=c: float(x["qq_c"][c][0] / x["w_c"][c][0]), data[L])
            j0, sj = jack(lambda x, c=c: float(x["jq_c"][c][0] / x["w_c"][c][0]), data[L])
            lines.append(f"- L = {L}, stress {name}, lag zero: C_QQ / W = {q0:.4f} ± {T15 * sq:.4f}, C_JQ / W = {j0:.4f} ± {T15 * sj:.4f}; "
                         f"orthogonality residual Cov(J - Q, Q_part) / Var(Q_part): ordinary {est['static']['ord'][c]:+.4f}, "
                         f"staggered {est['static']['stag'][c]:+.4f}")
        res[f"static_{L}"] = est["static"]
        v, sv = jack(lambda x: _amp((x["jq_fwd"] - x["jq_bwd"]) / 2, x["w"]), data[L])
        lines.append(f"- L = {L}, antisymmetric part of <JQ> in time order, in units of W: {v:+.3f} ± {T15 * sv:.3f}")
        lines.append(f"- L = {L}, pooled mean product in C_QQ, in units of W(0): {est['mean_term'] / est['w'][0]:.2e}")
        res[f"order_{L}"] = [v, T15 * sv]
    full, cov = box_jack(big, small, lambda a, b: _amp((a["jq_fwd"] - a["jq_bwd"]) / 2 - (b["jq_fwd"] - b["jq_bwd"]) / 2, a["w"] - b["w"]))
    lines.append(f"- box difference, antisymmetric part of <JQ> in time order, in units of dW: {full[0]:+.3f} ± {T15 * math.sqrt(cov[0, 0]):.3f}")
    nm = residuals(big, small, subtract_mean=False)
    lines.append(f"- without any mean subtraction: E3 = {nm['E3'][0]:+.3f} ± {nm['E3'][1]:.3f}, E2 = {nm['E2'][0]:+.3f} ± {nm['E2'][1]:.3f}")
    res["no_mean"] = {k: list(v) for k, v in nm.items()}
    for g, dd in sorted((regroup or {}).items()):
        rg = residuals(dd[128], dd[64])
        lines.append(f"- with {g} groups: E3 = {rg['E3'][0]:+.3f} ± {rg['E3'][1]:.3f}, E2 = {rg['E2'][0]:+.3f} ± {rg['E2'][1]:.3f}")
        res[f"groups_{g}"] = {k: list(v) for k, v in rg.items()}
    return lines, res


def controls() -> list[str]:
    """P2-4PT-06, unregistered seeds only: propagator time origins every tick against every 4 ticks on the same
    trajectory (the template W built from one seed's own products, so only the two against each other mean
    anything), and the kernel's float history against direct double sums."""
    lines = []
    for L, sd in ((64, 99170), (128, 99171)):
        seed = sd.to_bytes(32, "little")
        cells = tb.evolve(tb.equilibrium_zero(seed, L), gk.key_for(seed, "burn"), tb.BURN)
        key = gk.key_for(seed, "meas4")
        ticks = 100_000
        norm = np.array([fm.CHI] * 4 + [fm.CHI_S] * 3)[:, None, None] * (L * L)
        w = {}
        for stride in (1, 4):
            o, n = run_kernel(cells, key, ticks, "corr", stride=stride)
            r = unpack(o, n)
            g = r["g"] / r["gcount"] / norm
            w[stride] = template_single(g, L)
        lines.append(f"L = {L}, seed {sd}, {ticks} ticks: W from origins every 4 ticks / every tick on lags 64..256 = "
                     f"{_amp(w[4], w[1]):.4f}; largest difference {np.abs(w[4] - w[1])[64:].max() / np.abs(w[1])[64:].max():.4f} of the largest value")
    return lines


def posthoc(data: dict[int, dict]) -> list[str]:
    """NOT REGISTERED. Written after the registered analysis had been read (it showed <JQ> above W on lags 16..63).
    <JQ> - <QQ> in lag bands below and at the start of the window, per box, and its box difference."""
    lines = ["POST HOC (not registered): <JQ> - <QQ> by lag band, units 1e-6, 95% jackknife; and over the band mean of W"]
    for L in sorted(data, reverse=True):
        for lo, hi in ((1, 3), (4, 7), (8, 15), (16, 31), (32, 47), (48, 63), (64, 95)):
            v, sv = jack(lambda e, lo=lo, hi=hi: float((e["jq"] - e["qq"])[lo:hi + 1].mean()), data[L])
            r, sr = jack(lambda e, lo=lo, hi=hi: float((e["jq"] - e["qq"])[lo:hi + 1].mean() / e["w"][lo:hi + 1].mean()), data[L])
            lines.append(f"L = {L}, lags {lo}..{hi}: {v * 1e6:+.2f} ± {T15 * sv * 1e6:.2f}   ratio to W {r:+.3f} ± {T15 * sr:.3f}")
        for part in ("ord", "stag"):
            n = len(data[L]["acc"])

            def fn(keep, part=part, L=L):
                e = estimate(data[L], keep, part)
                return _amp(e["jq"] - e["qq"], e["w"], EARLY)
            full = fn(None)
            reps = np.array([fn(np.delete(np.arange(n), i)) for i in range(n)])
            lines.append(f"L = {L}, {part} part alone, lags {EARLY[0]}..{EARLY[1]}: (<JQ> - <QQ>) / its W = {full:+.3f} ± {T15 * fm.jack_se(full, reps):.3f}")
    full, cov = box_jack(data[128], data[64], lambda a, b: float((a["jq"] - a["qq"])[16:64].mean() - (b["jq"] - b["qq"])[16:64].mean()))
    lines.append(f"box difference of <JQ> - <QQ> on lags 16..63 (L = 128 minus L = 64): {full[0] * 1e6:+.2f} ± {T15 * math.sqrt(cov[0, 0]) * 1e6:.2f}")
    return lines


def template_single(g: np.ndarray, L: int) -> np.ndarray:
    """W formula on ONE set of propagators (noise-biased; used only to compare two estimates of the same run)."""
    xx, yy, xy, yx = g[0], g[1], g[2], g[3]
    o = ((xx * yy.conj() + xy * yx.conj()).real + 0.5 * (abs(xx) ** 2 + abs(yy) ** 2 - abs(xy) ** 2 - abs(yx) ** 2)).sum(axis=0)
    stag = sum((abs(g[4 + a]) ** 2).sum(axis=0) for a in range(3))
    n = L * L
    return fm.G_VERTEX ** 2 * fm.CHI / fm.RHO ** 2 / n * o + fm.V_VERTEX ** 2 * fm.CHI_S ** 2 / (2 * fm.CHI) / n * stag


def reading(r: float, half: float) -> str:
    lo, hi = r - half, r + half
    if BAND[0] <= lo and hi <= BAND[1]:
        return "HOLDS"
    if hi < BAND[0]:
        return "FAILS LOW"
    if lo > BAND[1]:
        return "FAILS HIGH"
    return "UNDECIDED"


def overall(d3: tuple[float, float], d2: tuple[float, float], s3: tuple[float, float], s2: tuple[float, float],
            gates_ok: bool) -> str:
    if not gates_ok:
        return "no conclusion (a validity gate failed)"
    r3, r2 = reading(*d3), reading(*d2)

    def size(x: tuple[float, float]) -> str:
        return (" and it is of the size of the stress-tail shortfall"
                if abs(x[0] - MA_JJ[0]) <= math.hypot(x[1], MA_JJ[1]) else " but it is not of the size of the stress-tail shortfall")
    if r3 == "FAILS LOW":
        line = ("F: the four-point function of the slow modes does not factorise: the connected part is negative on "
                "the window" + size(d3))
    elif r3 == "HOLDS" and r2 == "FAILS LOW":
        line = ("P: the slow modes are Gaussian enough (the four-point function factorises) but the stress does not "
                "follow the quadratic projection: the loss is in the three-point step" + size(d2))
    elif r3 == "HOLDS" and r2 == "HOLDS":
        line = ("N: both retained steps hold to 10%; the shortfall is in step (1), the part of the stress outside "
                "the quadratic projection")
    else:
        return "no conclusion on the box difference"
    pairs = ((r3, reading(*s3)), (r2, reading(*s2)))
    if any({a, b} in ({"HOLDS", "FAILS LOW"}, {"HOLDS", "FAILS HIGH"}) for a, b in pairs):
        line += " [single box and box difference disagree]"
    return line


def old_template(L: int) -> np.ndarray:
    import gzip
    with gzip.open(OLD_TEMPLATES, "rt") as f:
        z = json.load(f)
    return np.array(z["templates"][str(L)]["full"])


def band_table(d: dict, key: str) -> list[tuple[float, float]]:
    out = []
    for lo, hi in t3.BANDS:
        out.append(jack(lambda e, lo=lo, hi=hi: float((e[key] - e["w"])[lo:hi + 1].mean()), d))
    return out


def analyse(data: dict[int, dict], old: dict[int, np.ndarray] | None = None) -> tuple[list[str], dict]:
    lines, res = [], {}
    gates = True
    est = {L: estimate(data[L]) for L in data}
    for L in sorted(data):
        ok = data[L]["conserved"]
        gates = gates and ok
        lines.append(f"G1 conservation, L = {L}: {'PASS' if ok else 'FAIL'}")
        g0 = est[L]["g0"]
        vals = [float(g0[i].mean()) for i in range(7)]
        ok = all(abs(vals[i] - 1) <= 0.01 for i in (0, 1, 4, 5, 6)) and all(abs(vals[i]) <= 0.01 for i in (2, 3))
        gates = gates and ok
        lines.append(f"G2 equal-time susceptibilities, L = {L}: G_xx {vals[0]:.4f}, G_yy {vals[1]:.4f}, G_xy {vals[2]:+.4f}, "
                     f"staggered {vals[4]:.4f} {vals[5]:.4f} {vals[6]:.4f}  ->  {'PASS' if ok else 'FAIL'}")
        q0, sq = jack(lambda e: float(e["qq"][0] / e["w"][0]), data[L])
        j0, sj = jack(lambda e: float(e["jq"][0] / e["w"][0]), data[L])
        ok = abs(q0 - 1) <= 0.02 and abs(j0 - 1) <= 0.03
        gates = gates and ok
        lines.append(f"G3 lag zero, L = {L}: C_QQ(0) / W(0) = {q0:.4f} ± {T15 * sq:.4f}, C_JQ(0) / W(0) = {j0:.4f} ± "
                     f"{T15 * sj:.4f}  ->  {'PASS' if ok else 'FAIL'}")
        res[f"gates_{L}"] = {"chi": vals, "qq0": [q0, T15 * sq], "jq0": [j0, T15 * sj]}
        if old is not None:
            r = tb.amplitude(est[L]["w"], old[L], WINDOW)
            ok = 0.96 <= r <= 1.02
            gates = gates and ok
            lines.append(f"G4 cutoff, L = {L}: new W (|k| <= {KCUT}) / published measured template (0.7) = {r:.4f}  ->  "
                         f"{'PASS' if ok else 'FAIL'}")
            res[f"gates_{L}"]["cutoff"] = r
    big, small = data[128], data[64]
    d3, d2 = difference(big, small, "qq"), difference(big, small, "jq")
    s3 = {L: single(data[L], "qq") for L in data}
    s2 = {L: single(data[L], "jq") for L in data}
    lines.append(f"D3 (box difference, <QQ> against W): {d3[0]:.3f} ± {d3[1]:.3f}  ->  {reading(*d3)}")
    lines.append(f"D2 (box difference, <JQ> against W): {d2[0]:.3f} ± {d2[1]:.3f}  ->  {reading(*d2)}")
    for L in sorted(data, reverse=True):
        lines.append(f"S3, L = {L} (<QQ> against W): {s3[L][0]:.4f} ± {s3[L][1]:.4f}  ->  {reading(*s3[L])}")
        lines.append(f"S2, L = {L} (<JQ> against W): {s2[L][0]:.3f} ± {s2[L][1]:.3f}  ->  {reading(*s2[L])}")
    line = overall(d3, d2, s3[128], s2[128], gates)
    lines.append(f"Overall: {line}")
    res.update({"D3": list(d3), "D2": list(d2), "S3": {str(L): list(v) for L, v in s3.items()},
                "S2": {str(L): list(v) for L, v in s2.items()}, "overall": line, "gates_pass": gates})
    lines.append("Reported, not tests:")
    for L in sorted(data, reverse=True):
        for key, name in (("qq", "Delta_4 = C_QQ - W"), ("jq", "C_JQ - W")):
            tab = band_table(data[L], key)
            wb = [float(est[L]["w"][lo:hi + 1].mean()) for lo, hi in t3.BANDS]
            lines.append(f"- L = {L}, {name}, bands 64..95, 96..127, 128..191, 192..256 (units 1e-6; W in brackets): " + ", ".join(
                f"{v * 1e6:+.3f} ± {T15 * s * 1e6:.3f} [{w * 1e6:.2f}]" for (v, s), w in zip(tab, wb)))
            res[f"bands_{key}_{L}"] = [[v, T15 * s, w] for (v, s), w in zip(tab, wb)]
        for key in ("qq", "jq"):
            r = single(data[L], key, EARLY)
            lines.append(f"- L = {L}, {'<QQ>' if key == 'qq' else '<JQ>'} against W on lags {EARLY[0]}..{EARLY[1]}: {r[0]:.4f} ± {r[1]:.4f}")
            res[f"early_{key}_{L}"] = list(r)
        for part in ("ord", "stag"):
            for key in ("qq", "jq"):
                r = single(data[L], key, WINDOW, part)
                lines.append(f"- L = {L}, {part} part alone, {'<QQ>' if key == 'qq' else '<JQ>'} against its W: {r[0]:.4f} ± {r[1]:.4f}")
                res[f"{part}_{key}_{L}"] = list(r)
        for c, name in enumerate(("xy", "n")):
            for key in ("qq_c", "jq_c"):
                v, s = jack(lambda e, c=c, key=key: tb.amplitude(e[key][c], e["w_c"][c], WINDOW), data[L])
                lines.append(f"- L = {L}, stress {name}, {'<QQ>' if key == 'qq_c' else '<JQ>'} against its W: {v:.4f} ± {T15 * s:.4f}")
                res[f"{key}_{name}_{L}"] = [v, T15 * s]
        for key, name in (("jq_fwd", "stress later"), ("jq_bwd", "Q later")):
            v, s = jack(lambda e, key=key: tb.amplitude(e[key], e["w"], WINDOW), data[L])
            lines.append(f"- L = {L}, <JQ> with the {name}: {v:.3f} ± {T15 * s:.3f}")
            res[f"{key}_{L}"] = [v, T15 * s]
        v, s = jack(lambda e: tb.amplitude(e["cross"], e["w"], WINDOW), data[L])
        lines.append(f"- L = {L}, cross correlation of Q_xy with Q_n in units of W (zero by symmetry): {v:+.4f} ± {T15 * s:.4f}")
        res[f"cross_{L}"] = [v, T15 * s]
    return lines, res


def kernels_against_new_w(data: dict[int, dict]) -> list[str]:
    """Reported: the long-run stress kernels of the re-test against the new W (data error only)."""
    path = fm.KERNEL_FILES["box3"]
    if not path.exists():
        return ["- long-run stress kernels not available here: R_JJ not computed"]
    k = fm.load_kernels("box3")
    w = {L: estimate(data[L])["w"] for L in data}
    m = np.zeros(k[128].shape[1])
    m[:MAXLAG + 1] = w[128] - w[64]
    r, h = t3.difference(k[128], k[64], m, WINDOW)
    return [f"- long-run stress kernels (re-test) against the new W, box difference: R_JJ = {r:.3f} ± {h:.3f} (data error only)"]


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "measure":
        workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else os.cpu_count() or 1
        RAW.mkdir(parents=True, exist_ok=True)
        binary()
        jobs = [(L, s) for L in (64, 128) for s in SEEDS[L]]
        with Pool(workers) as pool:
            for i, (L, s) in enumerate(pool.imap_unordered(_job, jobs), 1):
                if i % 16 == 0:
                    print(f"{i}/{len(jobs)} done (last: L = {L}, seed {s})", flush=True)
    elif cmd == "analyse":
        data = {L: load_groups(L) for L in SEEDS}
        lines, res = analyse(data, {L: old_template(L) for L in SEEDS})
        lines += kernels_against_new_w(data)
        kernels = fm.load_kernels("box3") if fm.KERNEL_FILES["box3"].exists() else None
        regroup = {g: {L: load_groups(L, groups=g) for L in SEEDS} for g in (8, 32)}
        al, ares = amendment_lines(data, {L: old_template(L) for L in SEEDS}, kernels, res["gates_pass"], regroup)
        lines += al
        print("\n".join(lines))
        res["amendment_1"] = ares
        res["lines"] = lines
        res["registration"] = "fhp-tail-fourpoint-v1"
        res["provenance"] = {
            "kernel_source_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
            "raw_files_sha256": {str(L): [data[L]["sha256"], data[L]["files"]] for L in data},
            "commit_at_analysis": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=gk.ROOT).stdout.strip(),
            "build": "cc -std=c99 -O3" + (" -march=native" if os.environ.get("ST_FHP_NATIVE") else "") + " (as run for the measurement: ST_FHP_NATIVE=1, gcc 13.3.0)",
            "params": {"T": T_MEAS, "burn": tb.BURN, "maxlag": MAXLAG, "stride": STRIDE, "kcut": KCUT, "groups": GROUPS}}
        res["estimates"] = {str(L): {k: np.asarray(v).tolist() for k, v in estimate(data[L]).items()
                                     if k in ("qq", "jq", "jq_fwd", "jq_bwd", "w")} for L in data}
        OUT.write_text(json.dumps(res, indent=1) + "\n")
    elif cmd == "posthoc":
        print("\n".join(posthoc({L: load_groups(L) for L in SEEDS})))
    elif cmd == "controls":
        print("\n".join(controls()))
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
