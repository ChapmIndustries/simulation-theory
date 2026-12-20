"""Registered: the FHP-I stress tail against a template built from MEASURED inputs (vertices and propagators).
Stage 1 measures the inputs in fresh short runs; stage 2 (`analyse`) compares with the existing stress kernels.
The registration of stage 2 (REGISTRATION below) was committed before any measured template existed.

Why. Two registered tests of the box law of the stress tail failed on size (runs/2026-12-12_fhp_tail_box3.md:
128 minus 64 box 0.705 +/- 0.285 of predicted, 192 minus 64 box 0.570 +/- 0.384, diagnostics clean). The prediction
is leading-order mode coupling. It has three kinds of input:
  (a) static vertices (how strongly the stress couples to a pair of slow modes) and static susceptibilities;
  (b) the two-point propagators of the slow modes, taken from the linearised Boltzmann equation with two measured
      rate scales (1.0585 ordinary, 1.025 staggered; sound damping assumed to scale like the viscosity);
  (c) the factorisation of the four-point function of the modes into products of two-point functions (Gaussian).
The reviewers' suggested next step was to measure (a). This script measures (a) AND (b) directly in the simulation,
with the same dynamics (same rule, same tie-bit generator as the kernel of the long runs), in fresh short runs that
compute no stress correlation at any lag other than zero. The template built from the measured inputs has no
Boltzmann input and no fitted scale. If it agrees with the long runs, the failure was in (a) or (b). If it fails
the same way, the failure is in (c): beyond leading-order mode coupling.

MEASURED, per box L, for every wave vector k != 0 of the box with |k| <= 0.7 (the registered cutoff):
  G_ab(k, t) = < p_a(k, t) p_b(k, 0)* > / (N chi)            momentum, a, b in {x, y}; chi = 3 d (1 - d), exact
  g_a(q, t)  = < theta_a(q, t) theta_a(q, 0)* > / (N chi_s)   staggered momentum of axis a at K_a + q; chi_s = 4 d (1 - d)
  lags t = 0..512, all time origins within a seed (unbiased normalisation).
  Static vertices, equal time: < J_c B_c(k) > for c in {xy, n} with B_xy = Re p_x(k) p_y(k)*, B_n = (|p_x|^2 -
  |p_y|^2) / 2, and < J_c |theta_a(q)|^2 >, each as a ratio to the exact product-measure value
  N kappa_3 sum_i j_c,i b_i (kappa_3 = d (1 - d)(1 - 2 d)); in two shells, |k| <= 0.3 and 0.3 < |k| <= 0.7.
  (For a product measure the ratio is 1 at every k: the vertices g / rho and v of the registered theory ARE the
  exact static ones. tests/test_fhp_tail_measured.py checks that identity. The measurement checks that the
  simulated equilibrium has no static correlations between cells that would change it.)

RUN: density 1/4, start state `equilibrium_zero`, burn-in 4,000 ticks with the bit-packed kernel, then 25,000
ticks per seed stepped by simtheory.fast.step with the kernel's tie bits (tb.word_bits; bit for bit the kernel's
dynamics, tests/test_fhp_kernel_bits.py). Seeds never used before in this project:
  L = 128: 70000..70063     L = 64: 71000..71063     L = 192: 72000..72031
(1.6e6, 1.6e6 and 0.8e6 ticks). Seeds are grouped in 8 groups of consecutive seeds per box.

TEMPLATE from the measurement (same formula as fhp_tail_box.prediction_full, measured propagators in place of
Boltzmann ones):
  meas_L(t) = [ pre_o sum_k ( Re(G_xx G_yy* + G_xy G_yx*) + (|G_xx|^2 + |G_yy|^2 - |G_xy|^2 - |G_yx|^2) / 2 )
              + pre_s sum_a sum_q |g_a|^2 ] / 2
  pre_o = g^2 chi / (rho^2 N), pre_s = v^2 chi_s^2 / (2 chi N), g = 1/3, v = -1/6, rho = 6 d (unchanged, exact).
  Every product of two propagators is estimated without noise bias: it is the average over pairs of DIFFERENT seed
  groups, (sum_g X_g sum_h Y_h* - sum_g X_g Y_g*) / (n (n - 1)).
  Statistical error of the template: delete-one-group jackknife.

REGISTRATION OF STAGE 2 (id fhp-tail-measured-v1). Committed and pushed while stage 1 was still computing, BEFORE
the `inputs` report or any measured template existed. Nobody had seen how large the measured-input template is
relative to the registered one. That matters because the stress kernels are not blind: both earlier tests are
published, so the new ratio R is roughly the old one divided by the size ratio of the templates. The only unknown
at registration is the measurement, and every analysis choice below is fixed before it is known.
  DATA: the existing per-seed stress kernels of the re-test (5,800 / 9,400 / 1,500 seeds at L = 128 / 64 / 192,
     runs/2026-12-12_fhp_tail_box3.md), unchanged; c = mean of the two stresses. No new long run.
  TEMPLATES: meas_L as defined above. Vertices exact, propagators measured, cutoff |k| <= 0.7 as registered before.
  MA (PRIMARY): m = meas_128 - meas_64, window lags 64..256, R = mean a(L = 128) - mean a(L = 64) with the
     per-seed least-squares amplitude a of fhp_tail_box3.amps. Prediction 1.
  MB (second ratio): m = meas_192 - meas_64, same window. Shares the L = 64 kernels and the L = 64 template.
  INTERVAL: half = hypot(h_data, 2.365 * se_template). h_data is the 95% Welch half-width over kernel seeds, as
     before. se_template is the delete-one-group jackknife standard error of R over the 8 measurement groups of
     the big box and of the small box, added in quadrature; 2.365 is Student's t for 7 degrees of freedom.
  READING RULE, unchanged (fhp_tail_box.verdict): SEEN if the interval excludes 0 and contains 1; ABSENT if it
     contains 0 and excludes 1; MISMATCH if it excludes both; UNDECIDED if it contains both; UNDERPOWERED added if
     half > 0.5. (The earlier extra gate "half <= 0.3" is not carried over: the size of the new template was
     unknown when this was written, and the half-width scales inversely with it.)
  DIAGNOSTICS, unchanged: C2 (four bands, chi-square 3 dof, pass if p >= 0.05) and C3 (early minus late amplitude,
     pass if its interval contains 0), fhp_tail_box3.shape_test and split_test with the new template.
  JOINT: chi-square (2 dof) of (RA - 1, RB - 1) with the covariance of the data (shared L = 64 seeds included, as
     B2 of the re-test) plus the jackknife covariance of the templates. p >= 0.05 reads "consistent".
  VALIDITY GATES of the measurement (a failure means no overall conclusion; verdicts are still printed):
     V1 equal-time susceptibilities: the mean over modes of G_xx(0), G_yy(0) and g_a(0) within 0.01 of 1 and of
        G_xy(0) within 0.01 of 0, in each box.
     V2 static vertices: pooled over the three boxes and both shells, the ordinary ratio (measured / exact) and
        the staggered ratio each have a 95% interval over seeds that contains 1. (The template uses the exact
        values either way.)
     V3 template noise: 2.365 * se_template <= 0.15 for MA.
  OVERALL (registered wording):
     O1 "the measured two-point inputs account for the shortfall": V1..V3 pass, MA SEEN and not UNDERPOWERED, C2
        and C3 pass for MA, and the joint test is consistent.
     O2 "the shortfall is not in the vertices or the two-point inputs; the factorisation step of leading-order
        mode coupling fails at these lags and box sizes": V1..V3 pass, MA MISMATCH with R < 1, C2 and C3 pass.
     O3 anything else: "no conclusion", reported as it falls (MA SEEN with the joint test inconsistent is reported
        as "primary agrees, three-box pattern does not").
  REPORTED, NOT TESTS, fixed in advance: MB's verdict and diagnostics; R for MA and MB on the secondary window
     96..384; attribution (R with measured ordinary + registered staggered parts, and the reverse); each box
     against its own measured template; MA on the FIRST test's kernels (seeds 1000..3999 and 10000..15999, window
     64..256) and its inverse-variance combination with MA; the size ratio and shape cosine of the new against
     the registered difference templates.
  SEEN BEFORE THIS COMMIT: everything published about both earlier tests (so RA = 0.705 +/- 0.285 and RB = 0.570
     +/- 0.384 with the registered templates). From the measurement: one 3,000-tick trial of an unregistered seed
     (99001, L = 64) to debug the code: equal-time values near 1, and G at three wave vectors at five lags. No
     registered measurement seed's output had been read; `inputs` had not been run.
  PRIOR (Claude, stated so it can be held against the result): the measured propagators are probably within a
     few percent of the scaled Boltzmann ones, so the likely outcome is O2. O1 needs the measured difference
     template to be about 10 to 40% smaller than the registered one.
  Team decisions (Chris may override): 8 groups, the 0.01 and 0.15 gates, the shells, 25,000 ticks per seed.

AMENDMENT 1 (committed while stage 1 was still computing; `inputs` not run, no measured template seen, no stress
kernel loaded. Prompted by the two outside reviews of the registration: Grok, no P0, two wording points,
docs/reviews/REVIEW_TailMeasuredRegistration_Grok_2026-12-13.md; ChatGPT, "amend before unblinding", P1-MEAS-01
to -05 and P2-MEAS-06, docs/reviews/REVIEW_TailMeasuredRegistration_ChatGPT_2026-12-13.md). Seeds, run lengths,
window, estimator and templates are unchanged. Everything registered above is still computed and printed as
registered; the lines marked "(Amendment 1)" are the ones we stand on where they differ.
  A1 (MEAS-01) O2 claimed too much. A mismatch that survives measured propagators does not single out Gaussian
     factorisation: modes beyond the cutoff, quadratic modes that do not exhaust the stress, cubic and higher
     projections, dynamical vertex corrections and a contamination proportional to the template all remain.
     Amended O2: "the discrepancy persists after replacing the Boltzmann two-point propagators with measured
     ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at these
     lags and box sizes".
  A2 (MEAS-02) O1 confused compatibility with agreement. Amended, two tiers: O1a "the measured two-point inputs
     resolve the shortfall" needs, besides the registered conditions, the whole 95% interval of MA inside
     [0.70, 1.30]; otherwise O1b "compatible with the measured-input prediction; not a quantitative resolution".
     (With a data half-width near 0.3, O1a is all but out of reach of the existing kernels. That is the honest
     size of what they can show.) A joint test that does not reject is not evidence of equivalence.
  A3 (MEAS-03) template uncertainty in the diagnostics. C2t: the band means of the template get the jackknife
     covariance of the two boxes' templates, scaled by the fitted r squared, added to the data covariance, then
     refitted. C3t: the jackknife standard error of the early-minus-late amplitude, times 2.365, added in
     quadrature. Direct null test: n = sum over the window of m (measured difference - m), which is zero under
     the prediction and is not a ratio; its interval is the data half-width times sum m^2 combined with 2.365
     times the jackknife standard error of n. If the direct test and the interval of R disagree about R = 1,
     the amended overall line is "no conclusion". The joint test keeps its asymptotic chi-square; with eight
     groups per box that is approximate, and it is used only for O1.
  A4 (MEAS-04) V2 was too weak: a noisy estimate passes because its interval contains 1. Amended V2: the pooled
     ordinary ratio must lie within 0.10 of 1 with a half-width of at most 0.10, the pooled staggered ratio
     within 0.25 with a half-width of at most 0.25. If the estimate is too noisy to say, V2 reads "NOT VERIFIED
     BY MEASUREMENT": the template still uses the exact values, the conclusion is still drawn, and it carries
     that flag (it then rests on the identity, which is a theorem for the product measure, and on A5). A ratio
     outside the tolerance with a small enough error is a FAIL and voids the conclusion. A V2 failure never
     changes the template used for MA and MB (Grok). Also printed: every box, shell and component separately,
     including the component that is exactly zero.
  A5 (MEAS-05) the runs fix particle number, momentum and the three staggered momenta, so their equilibrium is the
     product measure CONDITIONED on six linear constraints, not the product measure. Conditioning on the k = 0
     value of a linear field changes cumulants of the k != 0 modes by a relative amount of order 1 / N (1 / 4096
     in the smallest box). Bound used here: 5 / N < 0.2% on any static input, against a 30% effect. V1 measures
     the equal-time susceptibilities directly and would show a larger correction.
  A6 (cutoff, part of MEAS-01) V4: the measured modes with 0.5 < |k| <= 0.7 must contribute at most 2% of the MA
     difference template on the window (least-squares projection). The unmeasured modes beyond 0.7 decay faster
     still. If V4 fails the cutoff is not shown to be harmless and there is no conclusion.
  A7 (MEAS-06) K0: before anything else, the kernel file must reproduce the published re-test with the
     registered templates (PA 0.705 +/- 0.285, PB 0.570 +/- 0.384, to three decimals); otherwise VOID. The result
     file records the SHA-256 of every per-seed measurement file; the eight jackknife replicas of every template
     are published. Two more synthetic tests (complex correlated propagators; a nearly vanishing template).
  Named, not done here (ChatGPT): a direct test of the factorisation, the connected four-point function of the
     retained quadratic stress projection Q, Delta_4(t) = <Q(t) Q(0)> - <Q(t) Q(0)>_Wick.

Usage: python experiments/fhp_tail_measured.py measure [--workers N]     (stage 1; this file's first commit)
       python experiments/fhp_tail_measured.py inputs                    (stage 1 report: vertices, propagators
                                                                          against the Boltzmann model; no kernel)
       python experiments/fhp_tail_measured.py analyse                   (stage 2; only after the registration)
"""

from __future__ import annotations

import json
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_green_kubo as gk  # noqa: E402
import fhp_staggered as st  # noqa: E402
import fhp_tail_box as tb  # noqa: E402
import fhp_tail_box3 as t3  # noqa: E402
from simtheory.fhp_obs import CVEC, D  # noqa: E402

from simtheory import fast  # noqa: E402

SEEDS = {128: tuple(range(70000, 70064)), 64: tuple(range(71000, 71064)), 192: tuple(range(72000, 72032))}
GROUPS = 8
T_MEAS = 25_000
KMAX = 0.7
SHELL = 0.3
MAXLAG = tb.MAXLAG
RAW = Path(os.environ.get("ST_TAIL_MEAS_RAW", str(gk.ROOT / "runs" / "fhp_tail_measured.raw")))
OUT = gk.ROOT / "runs" / "2026-12-13_fhp_tail_measured.json"
TEMPLATES = gk.ROOT / "runs" / "2026-12-13_fhp_tail_measured_templates.json.gz"
KERNEL_FILES = {"box3": Path(os.environ.get("ST_TAIL_KERNELS3", "/mnt/project-files/data/fhp_tail_box3_per_seed_kernels.npz")),
                "box1": Path(os.environ.get("ST_TAIL_KERNELS1", "/mnt/project-files/data/fhp_tail_box_per_seed_kernels.npz"))}

CHI, CHI_S, RHO = 3 * D * (1 - D), 4 * D * (1 - D), 6 * D
KAPPA3 = D * (1 - D) * (1 - 2 * D)
G_VERTEX, V_VERTEX = (1 - 2 * D) / (2 * (1 - D)), st.vertex(D)

# Per-channel weights: momentum, the two stresses, the three staggered momenta.
_C = np.array(CVEC)
W_P = _C.T                                                    # (2, 6)
W_J = np.stack([_C[:, 0] * _C[:, 1], (_C[:, 0] ** 2 - _C[:, 1] ** 2) / 2])   # J_xy, J_n
W_TH = np.array([w for _, w in gk.STAGGERED], dtype=float)    # (3, 6)


def _table(w: np.ndarray) -> np.ndarray:
    """Value of sum_i w_i n_i for each of the 64 cell states."""
    s = np.arange(64)
    return sum(w[i] * ((s >> i) & 1) for i in range(6)).astype(np.float32)


T_P = [_table(W_P[a]) for a in range(2)]
T_J = [_table(W_J[c]) for c in range(2)]
T_TH = [_table(W_TH[a]) for a in range(3)]


def half_plane(L: int, kmax: float = KMAX) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Indices (m2, m1) into rfft2 output of one wave vector from each pair (k, -k), k != 0, |k| <= kmax, and the
    Cartesian vectors. Axis 0 of the cell array is r (index m2), axis 1 is q (index m1)."""
    rows, cols, ks = [], [], []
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


def sigma(L: int, tick: int) -> list[np.ndarray]:
    r, q = np.mgrid[0:L, 0:L]
    return [(1 - 2 * ((alpha * q + beta * r + tick) & 1)).astype(np.float32) for (alpha, beta), _ in gk.STAGGERED]


def fields(cells: np.ndarray, sig: list[np.ndarray], rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    """(5, modes) complex: p_x, p_y, theta_0, theta_1, theta_2 at the selected wave vectors."""
    out = np.empty((5, len(rows)), dtype=np.complex64)
    for a in range(2):
        out[a] = np.fft.rfft2(T_P[a][cells])[rows, cols]
    for a in range(3):
        out[2 + a] = np.fft.rfft2(sig[a] * T_TH[a][cells])[rows, cols]
    return out


def correlate(x: np.ndarray, y: np.ndarray, maxlag: int) -> np.ndarray:
    """(modes, maxlag + 1): sum over t of x(t + lag) y(t)* / (number of pairs); x, y are (ticks, modes)."""
    n = len(x)
    nfft = 1 << (n + maxlag).bit_length()
    out = np.empty((x.shape[1], maxlag + 1), dtype=np.complex64)
    pairs = n - np.arange(maxlag + 1)
    for lo in range(0, x.shape[1], 128):
        fx = np.fft.fft(x[:, lo:lo + 128], n=nfft, axis=0)
        fy = fx if y is x else np.fft.fft(y[:, lo:lo + 128], n=nfft, axis=0)
        out[lo:lo + 128] = (np.fft.ifft(fx * fy.conj(), axis=0)[:maxlag + 1] / pairs[:, None]).T
    return out


PAIRS7 = ((0, 0), (1, 1), (0, 1), (1, 0), (2, 2), (3, 3), (4, 4))   # xx, yy, xy, yx, three staggered


def measure_seed(L: int, seed_i: int, ticks: int = T_MEAS, maxlag: int = MAXLAG, burn: int = tb.BURN) -> dict:
    """Propagators (7, modes, maxlag + 1), unnormalised by chi, and the static vertex sums, for one seed."""
    seed = seed_i.to_bytes(32, "little")
    cells = tb.equilibrium_zero(seed, L)
    cells = tb.evolve(cells, gk.key_for(seed, "burn"), burn)
    key = gk.key_for(seed, "meas")
    rows, cols, ks = half_plane(L)
    inner = (ks ** 2).sum(axis=1) <= SHELL ** 2
    sig = [sigma(L, 0), sigma(L, 1)]
    x = np.empty((ticks + 1, 5, len(rows)), dtype=np.complex64)
    stat = np.zeros((2, 2 + 2 * 3, 2))      # shell, (xy, n, then (c, a) staggered), [sum J B, count]
    for t in range(ticks + 1):
        f = fields(cells, sig[t & 1], rows, cols)
        x[t] = f
        j = [float(T_J[c][cells].sum(dtype=np.float64)) for c in range(2)]
        b = [(f[0] * f[1].conj()).real, (abs(f[0]) ** 2 - abs(f[1]) ** 2) / 2]
        th2 = abs(f[2:]) ** 2 - L * L * CHI_S    # mean removed (exact value); <J> = 0, so this only cuts noise
        for s, sel in enumerate((inner, ~inner)):
            stat[s, 0, 0] += j[0] * float(b[0][sel].sum())
            stat[s, 1, 0] += j[1] * float(b[1][sel].sum())
            for c in range(2):
                for a in range(3):
                    stat[s, 2 + 3 * c + a, 0] += j[c] * float(th2[a][sel].sum())
            stat[s, :, 1] += float(sel.sum())
        if t < ticks:
            cells, _ = fast.step(cells, tb.word_bits(key, t, L, L))
    if gk.totals(cells) != (round(6 * D * L * L), 0, 0) or gk.staggered_momenta(cells, ticks) != (0, 0, 0):
        raise RuntimeError("conservation violated")
    g = np.stack([correlate(x[:, a], x[:, a] if a == b else x[:, b], maxlag) for a, b in PAIRS7])
    return {"g": g / (L * L), "stat": stat}


def _job(job: tuple[int, int]) -> tuple[int, int]:
    L, s = job
    path = RAW / f"g_{L}_{s}_{T_MEAS}.npz"
    if not path.exists():
        r = measure_seed(L, s)
        tmp = path.with_suffix(".tmp.npz")
        np.savez(tmp, **r)
        tmp.replace(path)
    return L, s


def expected_vertex() -> np.ndarray:
    """Exact product-measure values of the eight static sums per mode and per cell: kappa_3 sum_i j_c,i b_i."""
    out = [KAPPA3 * float(W_J[0] @ (W_P[0] * W_P[1])), KAPPA3 * float(W_J[1] @ ((W_P[0] ** 2 - W_P[1] ** 2) / 2))]
    out += [KAPPA3 * float(W_J[c] @ W_TH[a] ** 2) for c in range(2) for a in range(3)]
    return np.array(out)


def load_groups(L: int) -> tuple[np.ndarray, np.ndarray]:
    """Group means of the propagators, (GROUPS, 7, modes, lags), normalised to 1 at lag 0 in theory; per-seed
    static sums per mode and cell (seeds, shells, 8)."""
    seeds = SEEDS[L]
    per = len(seeds) // GROUPS
    groups, ratios = [], []
    norm = np.array([CHI] * 4 + [CHI_S] * 3, dtype=np.float32)[:, None, None]
    for gi in range(GROUPS):
        acc = None
        for s in seeds[gi * per:(gi + 1) * per]:
            z = np.load(RAW / f"g_{L}_{s}_{T_MEAS}.npz")
            acc = z["g"].astype(np.complex128) if acc is None else acc + z["g"]
            stat = z["stat"]
            ratios.append(stat[:, :, 0] / (stat[:, :, 1] * (L * L)))
        groups.append(acc / per / norm)
    return np.array(groups), np.array(ratios)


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
    stag = sum(_pair(g[:, 4 + a], g[:, 4 + a]) for a in range(3))
    n = L * L
    pre_o, pre_s = G_VERTEX ** 2 * CHI / RHO ** 2 / n, V_VERTEX ** 2 * CHI_S ** 2 / (2 * CHI) / n
    if part == "ord":
        return pre_o * (o_xy + o_n)
    if part == "stag":
        return pre_s * stag
    return pre_o * (o_xy + o_n) + pre_s * stag   # twice the half plane, half for the mean of two stresses


def measured_templates() -> dict:
    """meas_L and its delete-one-group jackknife replicas (GROUPS, lags) for each box."""
    out = {}
    for L in SEEDS:
        g, ratios = load_groups(L)
        out[L] = {"full": template_from_groups(g, L),
                  "jack": np.array([template_from_groups(np.delete(g, i, axis=0), L) for i in range(GROUPS)]),
                  "ord": template_from_groups(g, L, "ord"), "stag": template_from_groups(g, L, "stag"),
                  "outer": template_from_groups(g[:, :, outer_shell(L)], L),
                  "groups": g, "ratios": ratios}
    return out


def outer_shell(L: int, lo: float = 0.5) -> np.ndarray:
    """Amendment 1, A6: mask of the stored wave vectors with lo < |k| <= KMAX."""
    return (half_plane(L)[2] ** 2).sum(axis=1) > lo * lo


def jack_se(full: float, reps: np.ndarray) -> float:
    n = len(reps)
    return float(math.sqrt((n - 1) / n * ((reps - reps.mean()) ** 2).sum()))


def inputs_report(mt: dict) -> tuple[list[str], dict]:
    """Stage 1 report. Uses the measurement and the registered theory only; loads no stress kernel."""
    lines, res = [], {}
    regp = registered_parts()
    names = ["J_xy with p_x p_y", "J_n with (p_x^2 - p_y^2)/2"]
    for L in sorted(mt):
        r = mt[L]["ratios"]
        lines.append(f"L = {L}: static vertices, measured / exact product-measure value (95%, over {len(r)} seeds)")
        res[f"vertex_{L}"] = {}
        for s, shell in enumerate((f"|k| <= {SHELL}", f"{SHELL} < |k| <= {KMAX}")):
            ev = expected_vertex()
            m, h = gk.mean_ci(r[:, s, :2] @ ev[:2] / float(ev[:2] @ ev[:2]))
            # staggered: the six (stress, axis) values projected on the exact ones (one of them is exactly zero)
            ms, hs = gk.mean_ci(r[:, s, 2:] @ ev[2:] / float(ev[2:] @ ev[2:]))
            res[f"vertex_{L}"][shell] = {"ordinary": [m, h], "staggered": [ms, hs]}
            lines.append(f"  {shell}: ordinary ({names[0]}; {names[1]}) {m:.3f} ± {h:.3f}; staggered {ms:.3f} ± {hs:.3f}")
        g = mt[L]["groups"].mean(axis=0)
        g0 = g[:, :, 0].real
        lines.append(f"  equal-time susceptibilities / exact: G_xx {g0[0].mean():.4f}, G_yy {g0[1].mean():.4f}, "
                     f"G_xy {g0[2].mean():+.4f}, staggered {g0[4:].mean():.4f}")
        res[f"chi_{L}"] = [float(g0[0].mean()), float(g0[1].mean()), float(g0[2].mean()), float(g0[4:].mean())]
        reg = regp[f"pred_{L}"]
        full = tb.prediction_full(L)
        for lo, hi in t3.BANDS:
            sl = slice(lo, hi + 1)
            a = float(mt[L]["full"][sl].mean())
            se = jack_se(a, mt[L]["jack"][:, sl].mean(axis=1))
            lines.append(f"  band {lo}..{hi}: measured-input template {a * 1e6:.2f} ± {se * 1e6:.2f} (one s.e.) | "
                         f"registered {reg[sl].mean() * 1e6:.2f} | full Boltzmann, unscaled {full[sl].mean() * 1e6:.2f} (units 1e-6)")
        res[f"bands_{L}"] = [[float(mt[L]["full"][lo:hi + 1].mean()), float(reg[lo:hi + 1].mean())] for lo, hi in t3.BANDS]
    for name, (big, small) in t3.PAIRS.items():
        m_new = mt[big]["full"] - mt[small]["full"]
        m_reg = regp[f"pred_{big}"] - regp[f"pred_{small}"]
        sl = slice(t3.W[0], t3.W[1] + 1)
        proj = float(m_new[sl] @ m_reg[sl]) / float(m_reg[sl] @ m_reg[sl])
        reps = np.array([float((mt[big]["jack"][i] - mt[small]["full"])[sl] @ m_reg[sl]) / float(m_reg[sl] @ m_reg[sl])
                         for i in range(GROUPS)])
        reps2 = np.array([float((mt[big]["full"] - mt[small]["jack"][i])[sl] @ m_reg[sl]) / float(m_reg[sl] @ m_reg[sl])
                          for i in range(GROUPS)])
        se = math.hypot(jack_se(proj, reps), jack_se(proj, reps2))
        cos = float(m_new[sl] @ m_reg[sl]) / math.sqrt(float(m_new[sl] @ m_new[sl]) * float(m_reg[sl] @ m_reg[sl]))
        res[f"size_{name}"] = [proj, se, cos]
        lines.append(f"{name} template (L = {big} minus L = {small}, lags {t3.W[0]}..{t3.W[1]}): measured-input / registered, "
                     f"least squares = {proj:.3f} ± {se:.3f} (one s.e., jackknife); shape cosine {cos:.4f}")
    return lines, res


# ---------------------------------------------------------------- stage 2 (registered)

T7 = 2.365  # Student t, 97.5%, 7 degrees of freedom


def load_kernels(which: str = "box3") -> dict[int, np.ndarray]:
    """Per-seed stress kernels of the earlier tests, mean of the two stresses: {L: (seeds, lags)}."""
    z = np.load(KERNEL_FILES[which])
    return {int(k[2:]): z[k].mean(axis=1) for k in z.files if k.startswith("c_")}


def ratio_with_template_error(c_big: np.ndarray, c_small: np.ndarray, mt: dict, big: int, small: int,
                              window: tuple[int, int] = t3.W) -> tuple[float, float, float, np.ndarray, np.ndarray]:
    """R, total half-width, template standard error, and the jackknife replicas of R (big box, small box)."""
    r, h = t3.difference(c_big, c_small, mt[big]["full"] - mt[small]["full"], window)
    rb = np.array([t3.difference(c_big, c_small, mt[big]["jack"][i] - mt[small]["full"], window)[0] for i in range(GROUPS)])
    rs = np.array([t3.difference(c_big, c_small, mt[big]["full"] - mt[small]["jack"][i], window)[0] for i in range(GROUPS)])
    se = math.hypot(jack_se(r, rb), jack_se(r, rs))
    return r, math.hypot(h, T7 * se), se, rb, rs


def validity(mt: dict) -> tuple[list[str], bool, bool]:
    """V1 and V2. Returns (lines, v1, v2)."""
    lines, v1 = [], True
    for L in sorted(mt):
        g0 = mt[L]["groups"].mean(axis=0)[:, :, 0].real
        vals = [float(g0[0].mean()), float(g0[1].mean()), float(g0[2].mean()), float(g0[3].mean())] + [
            float(g0[4 + a].mean()) for a in range(3)]
        ok = all(abs(x - 1) <= 0.01 for x in vals[:2] + vals[4:]) and all(abs(x) <= 0.01 for x in vals[2:4])
        v1 = v1 and ok
        lines.append(f"V1, L = {L}: G_xx(0) {vals[0]:.4f}, G_yy(0) {vals[1]:.4f}, G_xy(0) {vals[2]:+.4f}, staggered "
                     f"{vals[4]:.4f} {vals[5]:.4f} {vals[6]:.4f}  ->  {'PASS' if ok else 'FAIL'}")
    ev = expected_vertex()
    # pooled over boxes and shells: per seed, mode-count-weighted mean of the two shells
    per_seed = []
    for L in sorted(mt):
        _, _, ks = half_plane(L)
        n_in = int(((ks ** 2).sum(axis=1) <= SHELL ** 2).sum())
        w = np.array([n_in, len(ks) - n_in], dtype=float) / len(ks)
        per_seed.append(np.einsum("s,nsj->nj", w, mt[L]["ratios"]))
    r = np.concatenate(per_seed)
    mo, ho = gk.mean_ci(r[:, :2] @ ev[:2] / float(ev[:2] @ ev[:2]))
    ms, hs = gk.mean_ci(r[:, 2:] @ ev[2:] / float(ev[2:] @ ev[2:]))
    v2 = abs(mo - 1) <= ho and abs(ms - 1) <= hs
    lines.append(f"V2 static vertices, measured / exact, {len(r)} seeds pooled: ordinary {mo:.3f} ± {ho:.3f}, staggered "
                 f"{ms:.3f} ± {hs:.3f}  ->  {'PASS' if v2 else 'FAIL'}")
    lines.append(json.dumps([mo, ho, ms, hs]))   # popped by analyse (kept out of the printed lines)
    return lines, v1, v2


def overall_line(v_ok: bool, verdict_a: str, r_a: float, diag_a: bool, joint_ok: bool) -> str:
    word = verdict_a.split(" ")[0]
    if not v_ok:
        return "no conclusion (a validity gate of the measurement failed)"
    if word == "SEEN" and "UNDERPOWERED" not in verdict_a and diag_a:
        return ("O1: the measured two-point inputs account for the shortfall" if joint_ok
                else "no conclusion: primary agrees, three-box pattern does not")
    if word == "MISMATCH" and r_a < 1 and diag_a:
        return ("O2: the shortfall is not in the vertices or the two-point inputs; the factorisation step of "
                "leading-order mode coupling fails at these lags and box sizes")
    return f"no conclusion (MA {verdict_a}{'' if diag_a else ', diagnostics failed'})"


# ---------------------------------------------------------------- Amendment 1

PUBLISHED = {"PA": (0.705, 0.285), "PB": (0.570, 0.384)}   # runs/2026-12-12_fhp_tail_box3.md
O1_BAND = (0.70, 1.30)


def _bands(x: np.ndarray) -> np.ndarray:
    return np.stack([x[..., lo:hi + 1].mean(axis=-1) for lo, hi in t3.BANDS], axis=-1)


def _jack_cov(reps: np.ndarray) -> np.ndarray:
    d = reps - reps.mean(axis=0)
    return (len(reps) - 1) / len(reps) * d.T @ d


def replicas(mt: dict, big: int, small: int) -> np.ndarray:
    """The 16 delete-one-group difference templates: eight for the big box, then eight for the small box."""
    return np.concatenate([mt[big]["jack"] - mt[small]["full"][None], mt[big]["full"][None] - mt[small]["jack"]])


def shape_test_t(c_big: np.ndarray, c_small: np.ndarray, m: np.ndarray, reps: np.ndarray) -> tuple[float, float, float]:
    """A3, C2t: C2 with the jackknife covariance of the template's band means, scaled by r^2, added."""
    b1, b2, mb = _bands(c_big), _bands(c_small), _bands(m)
    d = b1.mean(axis=0) - b2.mean(axis=0)
    cov = np.cov(b1, rowvar=False) / len(b1) + np.cov(b2, rowvar=False) / len(b2)
    n = len(reps) // 2
    cov_t = _jack_cov(_bands(reps[:n])) + _jack_cov(_bands(reps[n:]))
    ci = np.linalg.inv(cov)
    r0 = float(mb @ ci @ d) / float(mb @ ci @ mb)
    tot = cov + r0 * r0 * cov_t
    if not np.isfinite(tot).all() or np.linalg.cond(tot) > 1e12:
        raise ValueError("band covariance is not finite or is ill-conditioned")
    ci = np.linalg.inv(tot)
    r = float(mb @ ci @ d) / float(mb @ ci @ mb)
    e = d - r * mb
    chi2 = float(e @ ci @ e)
    return r, chi2, t3.chi2_sf3(chi2)


def split_test_t(c_big: np.ndarray, c_small: np.ndarray, m: np.ndarray, reps: np.ndarray) -> tuple[float, float]:
    """A3, C3t: C3 with the template's jackknife error added in quadrature."""
    sd, sh = t3.split_test(c_big, c_small, m)
    vals = np.array([t3.split_test(c_big, c_small, x)[0] for x in reps])
    n = len(reps) // 2
    se = math.hypot(jack_se(sd, vals[:n]), jack_se(sd, vals[n:]))
    return sd, math.hypot(sh, T7 * se)


def null_test(c_big: np.ndarray, c_small: np.ndarray, m: np.ndarray, reps: np.ndarray, h_data: float,
              window: tuple[int, int] = t3.W) -> tuple[float, float]:
    """A3: n = sum over the window of m (measured difference - m), in units of sum m^2, and its 95% half-width."""
    sl = slice(window[0], window[1] + 1)
    dc = c_big[:, sl].mean(axis=0) - c_small[:, sl].mean(axis=0)
    mm = float(m[sl] @ m[sl])

    def stat(x: np.ndarray) -> float:
        return float(x[sl] @ (dc - x[sl])) / mm
    val = stat(m)
    vals = np.array([stat(x) for x in reps])
    k = len(reps) // 2
    se = math.hypot(jack_se(val, vals[:k]), jack_se(val, vals[k:]))
    return val, math.hypot(h_data, T7 * se)


def vertex_table(mt: dict) -> list[str]:
    """A4: every box, shell and component of the static vertices, measured against exact (mean ± 95% over seeds)."""
    ev = expected_vertex()
    names = ["xy:pp", "n:pp"] + [f"{c}:th{a}" for c in ("xy", "n") for a in range(3)]
    lines = ["- static vertices by box, shell and component, measured | exact (per mode and cell, units 1e-3):"]
    for L in sorted(mt):
        for s, shell in enumerate((f"|k| <= {SHELL}", f"{SHELL} < |k| <= {KMAX}")):
            cells = []
            for j, nm in enumerate(names):
                m, h = gk.mean_ci(mt[L]["ratios"][:, s, j])
                cells.append(f"{nm} {m * 1e3:+.1f} ± {h * 1e3:.1f} | {ev[j] * 1e3:+.1f}")
            lines.append(f"  L = {L}, {shell}: " + "; ".join(cells))
    return lines


def v2_amended(mo: float, ho: float, ms: float, hs: float) -> tuple[str, str]:
    """A4. Returns (ordinary, staggered), each PASS, FAIL or NOT VERIFIED BY MEASUREMENT."""
    def one(m: float, h: float, tol: float) -> str:
        if h > tol:
            return "NOT VERIFIED BY MEASUREMENT"
        return "PASS" if abs(m - 1) <= tol else "FAIL"
    return one(mo, ho, 0.10), one(ms, hs, 0.25)


def overall_amended(gates_ok: bool, flags: list[str], verdict_a: str, r_a: float, half_a: float, diag_a: bool,
                    joint_ok: bool, null_rejects: bool) -> str:
    """Amendment 1: A1 (wording of O2), A2 (two tiers of O1), A3 (direct null test must agree), A4 (flags)."""
    word = verdict_a.split(" ")[0]
    tail = f" [{'; '.join(flags)}]" if flags else ""
    if not gates_ok:
        return "no conclusion (a gate failed)" + tail
    contains_one = abs(r_a - 1) <= half_a
    if contains_one == null_rejects:
        return "no conclusion (the interval of R and the direct null test disagree about R = 1)" + tail
    if word == "SEEN" and "UNDERPOWERED" not in verdict_a and diag_a:
        if not joint_ok:
            return "no conclusion: primary agrees, three-box pattern does not" + tail
        if O1_BAND[0] <= r_a - half_a and r_a + half_a <= O1_BAND[1]:
            return "O1a: the measured two-point inputs resolve the shortfall" + tail
        return "O1b: compatible with the measured-input prediction; not a quantitative resolution" + tail
    if word == "MISMATCH" and r_a < 1 and diag_a:
        return ("O2: the discrepancy persists after replacing the Boltzmann two-point propagators with measured "
                "ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at "
                "these lags and box sizes") + tail
    return f"no conclusion (MA {verdict_a}{'' if diag_a else ', diagnostics failed'})" + tail


def k0_check(c: dict[int, np.ndarray], reg: dict[str, np.ndarray]) -> tuple[list[str], bool]:
    """A7: the kernel file must reproduce the published re-test with the registered templates."""
    lines, ok = [], True
    for name, (big, small) in t3.PAIRS.items():
        r, h = t3.difference(c[big], c[small], reg[f"pred_{big}"] - reg[f"pred_{small}"])
        good = (round(r, 3), round(h, 3)) == PUBLISHED[name]
        ok = ok and good
        lines.append(f"K0 {name} with the registered template: {r:.3f} ± {h:.3f} (published {PUBLISHED[name][0]:.3f} ± "
                     f"{PUBLISHED[name][1]:.3f})  ->  {'PASS' if good else 'FAIL'}")
    return lines, ok


def amendment_lines(c: dict[int, np.ndarray], mt: dict, reg: dict[str, np.ndarray], res: dict) -> list[str]:
    lines = ["Amendment 1:"]
    k0_lines, k0 = k0_check(c, reg)
    lines += k0_lines
    res["K0"] = k0
    diag = {}
    for name, (big, small) in (("MA", (128, 64)), ("MB", (192, 64))):
        m, reps = mt[big]["full"] - mt[small]["full"], replicas(mt, big, small)
        r, chi2, p = shape_test_t(c[big], c[small], m, reps)
        sd, sh = split_test_t(c[big], c[small], m, reps)
        nv, nh = null_test(c[big], c[small], m, reps, res[name]["half_data"])
        diag[name] = p >= 0.05 and abs(sd) <= sh
        res[name].update({"C2t": [r, chi2, p, p >= 0.05], "C3t": [sd, sh, abs(sd) <= sh], "null": [nv, nh, abs(nv) > nh]})
        lines.append(f"{name} C2t (template covariance included): fitted r = {r:.3f}, chi-square = {chi2:.2f} (3 dof), "
                     f"p = {p:.3f}  ->  {'PASS' if p >= 0.05 else 'FAIL'}")
        lines.append(f"{name} C3t (template error included): {sd:+.3f} ± {sh:.3f}  ->  {'PASS' if abs(sd) <= sh else 'FAIL'}")
        lines.append(f"{name} direct null test, sum m (difference - m) / sum m^2: {nv:+.3f} ± {nh:.3f}  ->  R = 1 "
                     f"{'REJECTED' if abs(nv) > nh else 'not rejected'}")
    sl = slice(t3.W[0], t3.W[1] + 1)
    m = (mt[128]["full"] - mt[64]["full"])[sl]
    frac = float((mt[128]["outer"] - mt[64]["outer"])[sl] @ m) / float(m @ m)
    v4 = abs(frac) <= 0.02
    res["V4"] = [frac, v4]
    lines.append(f"V4 share of the modes with 0.5 < |k| <= {KMAX} in the MA template on the window: {frac:+.4f} (gate 0.02)  ->  "
                 f"{'PASS' if v4 else 'FAIL'}")
    mo, ho, ms, hs = res["V2_values"]
    vo, vs = v2_amended(mo, ho, ms, hs)
    res["V2_amended"] = [vo, vs]
    lines.append(f"V2 (amended): ordinary {mo:.3f} ± {ho:.3f}  ->  {vo}; staggered {ms:.3f} ± {hs:.3f}  ->  {vs}")
    flags = []
    if "NOT VERIFIED BY MEASUREMENT" in (vo, vs):
        which = " and ".join(n for n, v in (("ordinary", vo), ("staggered", vs)) if v.startswith("NOT"))
        flags.append(f"static vertices ({which}) by identity, measurement too noisy to verify")
    gates = k0 and res["V1"] and res["V3"] and v4 and "FAIL" not in (vo, vs)
    res["overall_amended"] = overall_amended(gates, flags, res["MA"]["verdict"], res["MA"]["R"], res["MA"]["half"],
                                             diag["MA"], res["joint"][1] >= 0.05, res["MA"]["null"][2])
    lines.append(f"Overall (Amendment 1): {res['overall_amended']}")
    lines += vertex_table(mt)
    return lines


def registered_parts() -> dict[str, np.ndarray]:
    """The registered (scaled Boltzmann) templates and their ordinary and staggered parts, per box."""
    out = {}
    for L in SEEDS:
        p = tb.prediction(L)
        out[f"ord_{L}"], out[f"stag_{L}"] = (p["ord_xy"] + p["ord_n"]) / 2, (p["stag_xy"] + p["stag_n"]) / 2
        out[f"pred_{L}"] = tb.total(p)
    return out


def analyse(c: dict[int, np.ndarray], mt: dict, c_first: dict[int, np.ndarray] | None = None,
            reg: dict[str, np.ndarray] | None = None) -> tuple[list[str], dict]:
    """Everything registered, in the registered order. c[L]: (seeds, lags) stress kernels."""
    reg = registered_parts() if reg is None else reg
    if not all(np.isfinite(x).all() for x in c.values()):
        raise ValueError("non-finite kernel values")
    lines, v1, v2 = validity(mt)
    v2_values = json.loads(lines.pop())
    res: dict = {"V1": v1, "V2": v2, "V2_values": v2_values}
    stats = {}
    for name, (big, small) in (("MA", (128, 64)), ("MB", (192, 64))):
        m = mt[big]["full"] - mt[small]["full"]
        r, half, se, rb, rs = ratio_with_template_error(c[big], c[small], mt, big, small)
        _, h_data = t3.difference(c[big], c[small], m)
        v = tb.verdict(r, half)
        rs_fit, chi2, p = t3.shape_test(c[big], c[small], m)
        sd, sh = t3.split_test(c[big], c[small], m)
        c2, c3 = p >= 0.05, abs(sd) <= sh
        stats[name] = (r, half, se, rb, rs, v, c2 and c3)
        res[name] = {"R": r, "half": half, "half_data": h_data, "se_template": se, "verdict": v,
                     "C2": [rs_fit, chi2, p, c2], "C3": [sd, sh, c3]}
        label = "PRIMARY, " if name == "MA" else "second ratio, "
        lines.append(f"{name} ({label}L = {big} minus L = {small}, lags {t3.W[0]}..{t3.W[1]}, measured-input template): "
                     f"R = {r:.3f} ± {half:.3f} (data ± {h_data:.3f}, template s.e. {se:.3f})  ->  {v}")
        lines.append(f"  C2 shape, four bands: fitted r = {rs_fit:.3f}, chi-square = {chi2:.2f} (3 dof), p = {p:.3f}  ->  "
                     f"{'PASS' if c2 else 'FAIL'}")
        lines.append(f"  C3 early minus late amplitude: {sd:+.3f} ± {sh:.3f}  ->  {'PASS' if c3 else 'FAIL'}")
    v3 = T7 * stats["MA"][2] <= 0.15
    res["V3"] = v3
    lines.append(f"V3 template noise for MA: 2.365 x {stats['MA'][2]:.3f} = {T7 * stats['MA'][2]:.3f} (gate 0.15)  ->  "
                 f"{'PASS' if v3 else 'FAIL'}")
    # joint test
    ma, mb = mt[128]["full"] - mt[64]["full"], mt[192]["full"] - mt[64]["full"]
    a128, b192 = t3.amps(c[128], ma, t3.W), t3.amps(c[192], mb, t3.W)
    a64, b64 = t3.amps(c[64], ma, t3.W), t3.amps(c[64], mb, t3.W)
    n64 = len(a64)
    cross = np.cov(a64, b64)[0, 1] / n64
    cov = np.array([[a128.var(ddof=1) / len(a128) + a64.var(ddof=1) / n64, cross],
                    [cross, b192.var(ddof=1) / len(b192) + b64.var(ddof=1) / n64]])
    # Template covariance: each ratio's own jackknife variance on the diagonal (big and small box); off the diagonal
    # only the shared L = 64 template correlates RA and RB (the L = 128 and L = 192 measurements are independent).
    ra_s, rb_s = stats["MA"][4], stats["MB"][4]       # replicas over the shared small-box template
    jk = (GROUPS - 1) / GROUPS
    cov_t = np.array([[stats["MA"][2] ** 2, jk * float(((ra_s - ra_s.mean()) * (rb_s - rb_s.mean())).sum())],
                      [0.0, stats["MB"][2] ** 2]])
    cov_t[1, 0] = cov_t[0, 1]
    d = np.array([stats["MA"][0] - 1, stats["MB"][0] - 1])
    chi2 = float(d @ np.linalg.inv(cov + cov_t) @ d)
    pj = math.exp(-chi2 / 2)
    res["joint"] = [chi2, pj]
    lines.append(f"Joint test of (RA, RB) against (1, 1): chi-square = {chi2:.2f} (2 dof), p = {pj:.3f}  ->  "
                 f"{'consistent' if pj >= 0.05 else 'NOT consistent'}")
    res["overall"] = overall_line(v1 and v2 and v3, stats["MA"][5], stats["MA"][0], stats["MA"][6], pj >= 0.05)
    lines.append(f"Overall: {res['overall']}")
    lines.append("Reported, not tests:")
    for name, (big, small) in (("MA", (128, 64)), ("MB", (192, 64))):
        r, half, se, _, _ = ratio_with_template_error(c[big], c[small], mt, big, small, t3.W_SECOND)
        lines.append(f"- {name} on the secondary window {t3.W_SECOND[0]}..{t3.W_SECOND[1]}: R = {r:.3f} ± {half:.3f}")
        m1 = (mt[big]["ord"] + reg[f"stag_{big}"]) - (mt[small]["ord"] + reg[f"stag_{small}"])
        m2 = (reg[f"ord_{big}"] + mt[big]["stag"]) - (reg[f"ord_{small}"] + mt[small]["stag"])
        r1, h1 = t3.difference(c[big], c[small], m1)
        r2, h2 = t3.difference(c[big], c[small], m2)
        res[f"attribution_{name}"] = [r1, h1, r2, h2]
        lines.append(f"- {name} attribution (data error only): measured ordinary + registered staggered {r1:.3f} ± {h1:.3f}; "
                     f"registered ordinary + measured staggered {r2:.3f} ± {h2:.3f}")
        m_new = mt[big]["full"] - mt[small]["full"]
        m_reg = reg[f"pred_{big}"] - reg[f"pred_{small}"]
        sl = slice(t3.W[0], t3.W[1] + 1)
        proj = float(m_new[sl] @ m_reg[sl]) / float(m_reg[sl] @ m_reg[sl])
        cos = float(m_new[sl] @ m_reg[sl]) / math.sqrt(float(m_new[sl] @ m_new[sl]) * float(m_reg[sl] @ m_reg[sl]))
        res[f"size_{name}"] = [proj, cos]
        lines.append(f"- {name} template: measured-input / registered (least squares on the window) = {proj:.3f}; shape cosine {cos:.4f}")
    for L in sorted(mt, reverse=True):
        a, h = gk.mean_ci(t3.amps(c[L], mt[L]["full"], t3.W))
        lines.append(f"- L = {L}: own measured-input template on {t3.W[0]}..{t3.W[1]} (not transient-free): {a:.3f} ± {h:.3f} (data error only)")
    if c_first is not None:
        r0, half0, _, _, _ = ratio_with_template_error(c_first[128], c_first[64], mt, 128, 64)
        _, hd0 = t3.difference(c_first[128], c_first[64], ma)
        hd1 = res["MA"]["half_data"]
        w0, w1 = 1 / hd0 ** 2, 1 / hd1 ** 2
        comb = (w0 * r0 + w1 * stats["MA"][0]) / (w0 + w1)
        hc = math.hypot(1 / math.sqrt(w0 + w1), T7 * stats["MA"][2])
        res["first_test"] = [r0, half0, comb, hc]
        lines.append(f"- MA on the first test's kernels (window {t3.W[0]}..{t3.W[1]}): {r0:.3f} ± {half0:.3f}; inverse-variance "
                     f"combination with MA: {comb:.3f} ± {hc:.3f} (not a test)")
    lines += amendment_lines(c, mt, reg, res)
    res["lines"] = lines
    return lines, res


def publish(mt: dict, res: dict, reg: dict[str, np.ndarray]) -> None:
    import gzip
    import hashlib
    prov = {"registration": "fhp-tail-measured-v1",
            "kernel_files_sha256": {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in KERNEL_FILES.items() if p.exists()},
            "measurement_seeds": {str(L): [SEEDS[L][0], SEEDS[L][-1]] for L in SEEDS}, "ticks_per_seed": T_MEAS,
            "measurement_files_sha256": {f"{L}_{s}": hashlib.sha256((RAW / f"g_{L}_{s}_{T_MEAS}.npz").read_bytes()).hexdigest()
                                         for L in SEEDS for s in SEEDS[L] if (RAW / f"g_{L}_{s}_{T_MEAS}.npz").exists()}}
    OUT.write_text(json.dumps({"result": res, "provenance": prov}, indent=1) + "\n")
    with gzip.open(TEMPLATES, "wt") as f:
        json.dump({"note": "measured-input templates meas_L(t), lags 0..512: full, ordinary and staggered parts, and the "
                           "eight delete-one-group jackknife replicas; registered templates for comparison",
                   "templates": {str(L): {"full": mt[L]["full"].tolist(), "ord": mt[L]["ord"].tolist(),
                                          "stag": mt[L]["stag"].tolist(), "jack": mt[L]["jack"].tolist(),
                                          "registered": reg[f"pred_{L}"].tolist()} for L in mt}}, f)


def main() -> None:
    args = sys.argv[1:]
    workers = os.cpu_count() or 1
    if "--workers" in args:
        i = args.index("--workers")
        workers = int(args[i + 1])
        del args[i:i + 2]
    what = args[0] if args else ""
    RAW.mkdir(parents=True, exist_ok=True)
    if what == "measure":
        tb.kernel()
        jobs = [(L, s) for L in (192, 128, 64) for s in SEEDS[L]]
        with Pool(workers) as pool:
            for n, _ in enumerate(pool.imap_unordered(_job, jobs), 1):
                if n % 8 == 0 or n == len(jobs):
                    print(f"{n}/{len(jobs)} seeds", flush=True)
    elif what == "inputs":
        lines, res = inputs_report(measured_templates())
        print("\n".join(lines))
        (RAW / "inputs.json").write_text(json.dumps({"lines": lines, "result": res}, indent=1) + "\n")
    elif what == "analyse":
        if not (RAW / "inputs.json").exists():
            raise SystemExit("run the `inputs` stage first")
        mt = measured_templates()
        first = load_kernels("box1") if KERNEL_FILES["box1"].exists() else None
        reg = registered_parts()
        lines, res = analyse(load_kernels("box3"), mt, first, reg)
        print("\n".join(lines))
        publish(mt, res, reg)
    else:
        raise SystemExit("usage: fhp_tail_measured.py [measure|inputs|analyse] [--workers N]")


if __name__ == "__main__":
    main()
