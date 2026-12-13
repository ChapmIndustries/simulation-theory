"""Preregistered re-test: the box law of the FHP-I stress tail, window fixed at lags 64..256, fresh seeds, three boxes.

Why. The first registered test (experiments/fhp_tail_box.py, runs/2026-12-12_fhp_tail_box.md) came back mixed: the
slow part was SEEN in the 128 box (T2, 1.14 +/- 0.24 of predicted) but the primary box-difference test over lags
32..256 was a MISMATCH (R1 = 0.61 +/- 0.31). Looking afterwards (exploratory) the shortfall sat at lags 32..63,
where a fast transient is 5 to 30 times the predicted difference; on 64..256 the same data gave 0.79 +/- 0.39.
A window chosen after seeing data proves nothing, so this run tests that window on data nobody has seen. Grok's
stated condition for a science score of 9 (docs/reviews/REVIEW_TailBoxRegistration_Grok_2026-12-12.md, round 2):
"same difference test, window fixed in advance at lags 64..256, fresh seeds, plus a third box (L = 192) so the box
law is tested at two ratios, sized for half-width at most 0.3 on the primary ratio, with the same reading rule and
the cancellation diagnostic pre-specified. A clean SEEN or ABSENT on that registered primary test would meet the
condition."

THEORY: unchanged. Templates are fhp_tail_box.prediction(L) (finite-box mode coupling, every box wave vector with
|k| <= 0.7, ordinary and staggered modes, Boltzmann eigenvalues with decay rates scaled 1.0585 and 1.025; no free
parameter). pred_L(t) is the mean of the two stress kernels. Nothing in the theory was changed after the first
test; in particular it has no term for the fast transient.

RUN: density 1/4, start state `equilibrium_zero`, burn-in 4,000 ticks, T = 4,000,000 ticks per seed, lags 0..512,
kernel experiments/c/fhp_kernel_bits.c, all exactly as in the first test. Seeds, none used before in any run or
pilot of this project (the first test used 1000..3999 and 10000..15999; its pilots 900..931 and 950..981):
  L = 128: seeds 20000..25799 (5,800 seeds, 2.32e10 ticks)
  L = 64:  seeds 30000..39399 (9,400 seeds, 3.76e10 ticks)
  L = 192: seeds 50000..51499 (1,500 seeds, 6.0e9 ticks)
Sizing (from the per-seed scatter of the FIRST test's data projected on the new templates and window: 8.8 and 8.9
per seed for the primary template in the two boxes, 7.2 for the 192-64 template): expected 95% half-width 0.29 on
RA and 0.39 on RB. About 6.0e4 core-seconds, a little over four hours on four AVX-512 cores.

TESTS (window W = lags 64..256 for every test; per seed and template m: least-squares amplitude a = sum m c /
sum m^2 over W, c the mean of the two stresses; 95% intervals, Student t over seeds, Welch for differences)
  G0 (each box; a failure voids the run): |c(0) - 1/4| <= 0.001; particle number and momentum of every final state
     exactly as at the start (checked inside the run). G1: exact replay of one seed in 100 with state output, final
     state has the registered particle number, zero momentum, zero for all three staggered momenta.
  PA (PRIMARY): m = pred_128 - pred_64.  RA = mean a(L = 128) - mean a(L = 64).  Prediction 1; no box law 0.
  PB (second ratio): m = pred_192 - pred_64.  RB = mean a(L = 192) - mean a(L = 64).  Prediction 1; no box law 0.
     PA and PB share the L = 64 data, so they are not independent; PB is a second ratio, not a second experiment.
  Reading rule, each test, unchanged: SEEN if the interval excludes 0 and contains 1; ABSENT if it contains 0 and
     excludes 1; MISMATCH if it excludes both; UNDECIDED if it contains both; UNDERPOWERED added if the half-width
     exceeds 0.5. For PA the half-width must also be at most 0.3, otherwise PA is marked NOT AT REGISTERED POWER
     and cannot count as clean.

CANCELLATION DIAGNOSTICS (pre-specified; the claim under test is that inside W whatever the theory leaves out is
the same in both boxes, so that it drops out of the difference). Inside the window that claim cannot be separated
from the prediction itself, so the diagnostics look at what the single number R does not see:
  C2 (shape): the window is cut into four bands, lags 64..95, 96..127, 128..191, 192..256. The four band means of
     the measured difference c_big - c_small are fitted by r times the band means of the template, by generalised
     least squares with the covariance of the band means estimated from the seeds (sum of the two boxes'
     covariance / n). The minimum chi-square has 3 degrees of freedom. PASS if p >= 0.05. A transient that does
     not cancel sits in the first band or two and bends the shape; a wrong amplitude alone does not fail C2.
  C3 (early against late): the amplitude on lags 64..127 minus the amplitude on lags 128..256 (each with the
     template restricted to its part; the two parts use the same seeds, so the interval is from per-seed
     differences within each box, then Welch between boxes). PASS if the 95% interval contains 0.
  A primary result is CLEAN only if C2 and C3 both pass for that pair of boxes; otherwise the verdict is printed
  with the flag CANCELLATION NOT SHOWN and does not count as clean.
  Reported, not gates, and why not: C1 of the first test (lags 8..31) and the same quantity on lags 48..63, the
  difference between boxes of measured minus predicted. Both lie below the window. The first test's data already
  show them non-zero (+7.2 +/- 4.0 at 8..31; -6.2 +/- 4.6 at 48..63, units 1e-6), which is why the window starts at
  64; they are printed so a reader can see how fast the mismatch dies, and a persisting excess at 48..63 that
  reached into the window would show in C2's first band. This limits the claim: a pass says the box law holds
  from lag 64 on, not at earlier lags.

OVERALL (registered wording)
  "box law seen at the predicted size (clean)": PA SEEN, at registered power, C2 and C3 pass for 128/64. Then PB
     is read as: SEEN -> "confirmed at both ratios"; UNDECIDED -> "second ratio unresolved"; MISMATCH or ABSENT ->
     "second ratio disagrees", and that is reported as a failure of the box law at the larger ratio.
  "box law ruled out at the predicted size (clean)": PA ABSENT, at registered power, C2 and C3 pass.
  PA MISMATCH: "quantitative prediction fails again".  PA UNDECIDED: "inconclusive".
  Any PA verdict with a failed diagnostic or not at registered power: reported with the flag, not clean.

REPORTED, NOT TESTS: each box against its own template on W (not transient-free); L = 192 minus L = 128 on its own
template; RA and RB with the unscaled (pure Boltzmann) templates; the band table (measured and predicted, each box);
the plain 1/t fit on 64..256 and the Green-Kubo sum to lag 512 per box; RA on the first test's data and the
inverse-variance combination of old and new RA (the old value was seen before this registration, so the
combination is not a test).

WHAT WAS SEEN BEFORE THIS COMMIT: everything in runs/2026-12-12_fhp_tail_box.md, including the first test's data on
this window (RA = 0.79 +/- 0.39; band differences; residuals at lags 64..127 of 2 to 8 units 1e-6 in each box,
differing between the boxes by about -1 +/- 1.2 on average over 64..127). Planning runs on the first test's data:
the per-seed scatter of the new amplitudes (above) and the templates for L = 192. One timing call of the kernel
per box size (400,000 ticks, seed 7, correlation output discarded unread). No run on any registered seed.
Team decisions (Chris may override): the four bands, p >= 0.05, the split at lag 128, the seed counts.

AMENDMENT 1 (committed while the run was computing, about 19:30 ET, before any registered kernel was loaded or any
result computed; prompted by ChatGPT's review of the registration, findings P1-TAIL3-01..04 and P2-TAIL3-05,
docs/reviews/REVIEW_TailResult_Retest_PR39_ChatGPT_2026-12-12.md). Seeds, window, estimators, PA, PB, C2, C3 and
their numerical gates are unchanged. The line "Overall" above is still printed as registered; added:
  A1 (P1-TAIL3-01): the registered overall line read PB by its verdict alone. Amended reading, printed as "Overall
     (Amendment 1)": "confirmed at both ratios" only if PB is SEEN and C2 and C3 pass for 192/64. PB with a failed
     diagnostic or half-width over 0.5 is "second ratio unresolved (diagnostics or power)", whatever its verdict.
     PB MISMATCH or ABSENT with its diagnostics passed is "second ratio disagrees", evidence against the three-box
     prediction. Where the two overall lines differ, the amended one is the one we stand on.
  A2 (P1-TAIL3-02): G1 is enforced. `analyse` refuses to load any kernel unless the replay audit file exists; if
     the audit failed, the only output is "VOID - G1 FAILED".
  A3 (P1-TAIL3-03), wording: passing C2 and C3 establishes that the registered diagnostics did not detect a shape
     discrepancy or an early-to-late amplitude change. It does not establish that the transient cancels, and it
     cannot exclude a contamination proportional to the template. CLEAN is an operational classification, not
     proof of physical isolation.
  A4 (P1-TAIL3-04), output only: for every registered seed, the four band means used by C2 and the early and late
     amplitudes used by C3 (per box pair) are published in runs/2026-12-12_fhp_tail_box3_per_seed.json.gz, with
     seed numbers and template hashes, so C2 and C3 can be recomputed without the simulation.
  A5 (P2-TAIL3-05): before analysis the templates are recomputed from the theory and must equal the cached ones
     bit for bit; non-finite kernels and an ill-conditioned band covariance (condition number above 1e12) raise an
     error instead of producing a verdict.

AMENDMENT 2 (committed about 19:55 ET, run still computing, no registered kernel loaded, no result computed;
prompted by a second ChatGPT review, relayed by the 19:04 ET hourly run, of the first test's result with requests
for this re-test: docs/reviews/REVIEW_PRs39-40_TailResult_ChatGPT_2026-12-12.md in pull request 40). Nothing above
changes and no gate is added: Grok accepted the gates as registered, and the first ChatGPT review asked that no
new margin be invented during the run. Added, all REPORTED AND FIXED IN ADVANCE, printed under "Amendment 2":
  B1 separate verdicts for PA and for PB: detection (interval excludes 0), amplitude (interval contains 1),
     control (C2 and C3 pass).
  B2 joint test of the three-box pattern: chi-square with 2 degrees of freedom of (RA - 1, RB - 1) with their
     covariance, which includes the covariance from the shared L = 64 seeds (per-seed covariance of the two L = 64
     amplitudes / n). p >= 0.05 reads "three-box pattern consistent with the prediction". Also the correlation
     coefficient of RA and RB.
  B3 secondary window, lags 96..384 (the first test's T2 window), for PA and PB: R and interval, scaled and
     unscaled templates. Not a gate and not part of any overall line.
  B4 wording: "no parameter fitted to the tail data" replaces "no free parameter" (the templates use two measured
     decay-rate scales; the unscaled templates are frozen alongside and reported). The sign change at lags 64..95
     seen in the first test is directional only.
  Named, not done here: comparing this kernel's tie bits with the ledger's generator for long-lag correlations.

Usage: ST_FHP_NATIVE=1 python experiments/fhp_tail_box3.py [run|audit|analyse|all] [--workers N]
"""

from __future__ import annotations

import gzip
import json
import math
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_green_kubo as gk  # noqa: E402
import fhp_tail_box as tb  # noqa: E402

BOXES = {128: tuple(range(20000, 25800)), 64: tuple(range(30000, 39400)), 192: tuple(range(50000, 51500))}
USED_BEFORE = (range(900, 932), range(950, 982), range(1000, 4000), range(10000, 16000))
W = (64, 256)
BANDS = ((64, 95), (96, 127), (128, 191), (192, 256))
SPLIT = 128
PAIRS = {"PA": (128, 64), "PB": (192, 64)}
POWER_PRIMARY = 0.3
OUT = gk.ROOT / "runs" / "2026-12-12_fhp_tail_box3.json"
KERNELS = gk.ROOT / "runs" / "2026-12-12_fhp_tail_box3_kernels.json.gz"
PER_SEED = gk.ROOT / "runs" / "2026-12-12_fhp_tail_box3_per_seed.json.gz"
OLD_KERNELS = tb.KERNELS
RAW = Path(os.environ.get("ST_TAIL_RAW3", str(gk.ROOT / "runs" / "fhp_tail_box3.raw")))

_TM: dict[str, np.ndarray] | None = None


def templates() -> dict[str, np.ndarray]:
    global _TM
    if _TM is None:
        cache = RAW / "templates.npz"
        if cache.exists():
            z = np.load(cache)
            _TM = {k: z[k] for k in z.files}
        else:
            _TM = {}
            for L in BOXES:
                _TM[f"pred_{L}"] = tb.total(tb.prediction(L))
                _TM[f"boltz_{L}"] = tb.total(tb.prediction(L, scale_ord=1.0, scale_stag=1.0))
            RAW.mkdir(parents=True, exist_ok=True)
            np.savez(cache, **_TM)
    return _TM


def check_templates(tm: dict[str, np.ndarray]) -> None:
    """Amendment 1, A5: the cached templates must equal a fresh computation from the theory, bit for bit."""
    for L in BOXES:
        fresh = {f"pred_{L}": tb.total(tb.prediction(L)),
                 f"boltz_{L}": tb.total(tb.prediction(L, scale_ord=1.0, scale_stag=1.0))}
        for k, v in fresh.items():
            if k not in tm or not np.array_equal(tm[k], v):
                raise RuntimeError(f"cached template {k} differs from the theory")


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


def residual_difference(c_big: np.ndarray, c_small: np.ndarray, p_big: np.ndarray, p_small: np.ndarray,
                        lo: int, hi: int) -> tuple[float, float]:
    r1 = (c_big[:, lo:hi + 1] - p_big[lo:hi + 1]).mean(axis=1)
    r2 = (c_small[:, lo:hi + 1] - p_small[lo:hi + 1]).mean(axis=1)
    return gk.welch(float(r1.mean()), _se(r1), len(r1), float(r2.mean()), _se(r2), len(r2))


def overall(va: str, clean_a: bool, vb: str, g0: bool) -> str:
    if not g0:
        return "VOID (normalisation failed)"
    a, b = va.split(" ")[0], vb.split(" ")[0]
    if a == "SEEN":
        second = {"SEEN": "confirmed at both ratios", "UNDECIDED": "second ratio unresolved"}.get(
            b, "second ratio disagrees: the box law fails at the larger ratio")
        head = "box law seen at the predicted size (clean)" if clean_a else "box law seen at the predicted size, NOT CLEAN"
        return f"{head}; {second}"
    if a == "ABSENT":
        return "box law ruled out at the predicted size" + (" (clean)" if clean_a else ", NOT CLEAN")
    return {"MISMATCH": "quantitative prediction fails again", "UNDECIDED": "inconclusive"}[a] + (
        "" if clean_a else " (diagnostics or power not met)")


def overall_amended(va: str, clean_a: bool, vb: str, diag_b: bool, g0: bool) -> str:
    """Amendment 1, A1: the second ratio counts only with its own diagnostics passed."""
    if not g0:
        return "VOID (normalisation failed)"
    a, b = va.split(" ")[0], vb.split(" ")[0]
    if a != "SEEN":
        return overall(va, clean_a, vb, g0)
    if not diag_b or "UNDERPOWERED" in vb:
        second = "second ratio unresolved (diagnostics or power)"
    else:
        second = {"SEEN": "confirmed at both ratios", "UNDECIDED": "second ratio unresolved"}.get(
            b, "second ratio disagrees: evidence against the three-box prediction")
    head = "box law seen at the predicted size (clean)" if clean_a else "box law seen at the predicted size, NOT CLEAN"
    return f"{head}; {second}"


W_SECOND = (96, 384)


def amendment2_lines(c: dict[int, np.ndarray], tm: dict[str, np.ndarray], res: dict) -> list[str]:
    """Amendment 2: separate verdicts, joint three-box test, secondary window. Reported, fixed in advance."""
    lines = ["Amendment 2 (reported, fixed in advance):"]
    for name in PAIRS:
        r, h = res[name]["R"], res[name]["half"]
        lines.append(f"- B1 {name}: detection {'YES' if abs(r) > h else 'NO'} (interval excludes 0); amplitude "
                     f"{'CONSISTENT' if abs(r - 1) <= h else 'INCONSISTENT'} with 1; control "
                     f"{'PASS' if res[name]['C2'][3] and res[name]['C3'][2] else 'FAIL'}")
    ma, mb = tm["pred_128"] - tm["pred_64"], tm["pred_192"] - tm["pred_64"]
    a128, b192 = amps(c[128], ma, W), amps(c[192], mb, W)
    a64, b64 = amps(c[64], ma, W), amps(c[64], mb, W)
    n64 = len(a64)
    cov = np.array([[a128.var(ddof=1) / len(a128) + a64.var(ddof=1) / n64, np.cov(a64, b64)[0, 1] / n64],
                    [np.cov(a64, b64)[0, 1] / n64, b192.var(ddof=1) / len(b192) + b64.var(ddof=1) / n64]])
    d = np.array([a128.mean() - a64.mean() - 1, b192.mean() - b64.mean() - 1])
    chi2 = float(d @ np.linalg.inv(cov) @ d)
    p = math.exp(-chi2 / 2)
    rho = float(cov[0, 1] / math.sqrt(cov[0, 0] * cov[1, 1]))
    res["B2"] = [chi2, p, rho]
    lines.append(f"- B2 joint test of (RA, RB) against (1, 1): chi-square = {chi2:.2f} (2 dof), p = {p:.3f}  ->  three-box "
                 f"pattern {'consistent' if p >= 0.05 else 'NOT consistent'} with the prediction; correlation of RA and RB "
                 f"{rho:+.2f}")
    for name, (big, small) in PAIRS.items():
        r, h = difference(c[big], c[small], tm[f"pred_{big}"] - tm[f"pred_{small}"], W_SECOND)
        rb, hb = difference(c[big], c[small], tm[f"boltz_{big}"] - tm[f"boltz_{small}"], W_SECOND)
        res[f"B3_{name}"] = [r, h, rb, hb]
        lines.append(f"- B3 {name} on the secondary window {W_SECOND[0]}..{W_SECOND[1]}: R = {r:.3f} ± {h:.3f} "
                     f"(unscaled templates {rb:.3f} ± {hb:.3f})")
    return lines


def analyse(data: dict[int, np.ndarray], tm: dict[str, np.ndarray]) -> tuple[list[str], dict]:
    """data[L]: (seeds, 2, lags). Everything registered, in the registered order."""
    if not all(np.isfinite(x).all() for x in data.values()):
        raise ValueError("non-finite kernel values (Amendment 1, A5)")
    c = {L: data[L].mean(axis=1) for L in data}
    lines: list[str] = []
    res: dict = {}
    g0 = True
    diag = {}
    for L in sorted(c, reverse=True):
        c0, h0 = gk.mean_ci(c[L][:, 0])
        ok = abs(c0 - 0.25) <= 0.001
        g0 = g0 and ok
        lines.append(f"G0, L = {L}: {len(c[L])} seeds; c(0) = {c0:.5f} ± {h0:.5f}  ->  {'PASS' if ok else 'FAIL'}")
    res["G0"] = g0
    verdicts, clean = {}, {}
    for name, (big, small) in PAIRS.items():
        m = tm[f"pred_{big}"] - tm[f"pred_{small}"]
        r, h = difference(c[big], c[small], m)
        v = tb.verdict(r, h)
        powered = name != "PA" or h <= POWER_PRIMARY
        if not powered:
            v += " (NOT AT REGISTERED POWER)"
        rs, chi2, p = shape_test(c[big], c[small], m)
        sd, sh = split_test(c[big], c[small], m)
        c2, c3 = p >= 0.05, abs(sd) <= sh
        clean[name] = powered and c2 and c3 and "UNDERPOWERED" not in v
        diag[name] = c2 and c3
        if not (c2 and c3):
            v += " (CANCELLATION NOT SHOWN)"
        verdicts[name] = v
        res[name] = {"R": r, "half": h, "verdict": v, "clean": clean[name], "C2": [rs, chi2, p, c2], "C3": [sd, sh, c3]}
        label = "PRIMARY, " if name == "PA" else "second ratio, "
        lines.append(f"{name} ({label}L = {big} minus L = {small}, lags {W[0]}..{W[1]}): R = {r:.3f} ± {h:.3f}  ->  {v}")
        lines.append(f"  C2 shape, four bands: fitted r = {rs:.3f}, chi-square = {chi2:.2f} (3 dof), p = {p:.3f}  ->  "
                     f"{'PASS' if c2 else 'FAIL'}")
        lines.append(f"  C3 early (64..{SPLIT - 1}) minus late ({SPLIT}..{W[1]}) amplitude: {sd:+.3f} ± {sh:.3f}  ->  "
                     f"{'PASS' if c3 else 'FAIL'}")
    res["overall"] = overall(verdicts["PA"], clean["PA"], verdicts["PB"], g0)
    lines.append(f"Overall: {res['overall']}")
    res["overall_amended"] = overall_amended(verdicts["PA"], clean["PA"], verdicts["PB"], diag["PB"], g0)
    lines.append(f"Overall (Amendment 1): {res['overall_amended']}")
    lines.append("  (CLEAN means the registered diagnostics detected nothing; it is not proof that the transient cancels.)")
    lines.append("Reported, not tests:")
    for name, (big, small) in PAIRS.items():
        for lo, hi in ((8, 31), (48, 63)):
            d, h = residual_difference(c[big], c[small], tm[f"pred_{big}"], tm[f"pred_{small}"], lo, hi)
            lines.append(f"- {name}: measured minus predicted, L = {big} minus L = {small}, lags {lo}..{hi}: "
                         f"{d * 1e6:+.2f} ± {h * 1e6:.2f} (units 1e-6; below the window)")
        rb, hb = difference(c[big], c[small], tm[f"boltz_{big}"] - tm[f"boltz_{small}"])
        lines.append(f"- {name} with the unscaled (pure Boltzmann) template: {rb:.3f} ± {hb:.3f}")
    r, h = difference(c[192], c[128], tm["pred_192"] - tm["pred_128"])
    lines.append(f"- L = 192 minus L = 128, own template, lags {W[0]}..{W[1]}: {r:.3f} ± {h:.3f}")
    for L in sorted(c, reverse=True):
        a, h = gk.mean_ci(amps(c[L], tm[f"pred_{L}"], W))
        fa, fh = gk.mean_ci([gk.fit_tail(x, W) for x in c[L]])
        s, sh = gk.mean_ci(c[L].sum(axis=1) - 0.125)
        lines.append(f"- L = {L}: own template on {W[0]}..{W[1]} (not transient-free): {a:.3f} ± {h:.3f}; plain 1/t fit "
                     f"A = {fa:.5f} ± {fh:.5f}; Green-Kubo sum to lag {tb.MAXLAG}: {s:.4f} ± {sh:.4f}")
    lines.append("- band means, units 1e-6, ± one standard error (measured | predicted):")
    for lo, hi in BANDS:
        cells = []
        for L in sorted(c, reverse=True):
            x = c[L][:, lo:hi + 1].mean(axis=1)
            cells.append(f"L = {L}: {x.mean() * 1e6:.2f} ± {_se(x) * 1e6:.2f} | {tm[f'pred_{L}'][lo:hi + 1].mean() * 1e6:.2f}")
        lines.append(f"  lags {lo}..{hi}: " + ";  ".join(cells))
    lines += amendment2_lines(c, tm, res)
    res["lines"] = lines
    return lines, res


def old_blocks() -> dict[int, np.ndarray] | None:
    """Block means of the first test (blocks of 250 seeds) as pseudo-seeds, mean of the two stresses."""
    if not OLD_KERNELS.exists():
        return None
    with gzip.open(OLD_KERNELS, "rt") as f:
        z = json.load(f)
    return {int(L): np.array(b).mean(axis=1) for L, b in z["blocks"].items()}


def combined_line(res: dict, tm: dict[str, np.ndarray]) -> str:
    old = old_blocks()
    if old is None:
        return "- first test's data on this window: file not found"
    r0, h0 = difference(old[128], old[64], tm["pred_128"] - tm["pred_64"])
    r1, h1 = res["PA"]["R"], res["PA"]["half"]
    w0, w1 = 1 / h0 ** 2, 1 / h1 ** 2
    return (f"- RA on the first test's data (seen before this registration; from block means): {r0:.3f} ± {h0:.3f}; "
            f"inverse-variance combination with the new RA: {(w0 * r0 + w1 * r1) / (w0 + w1):.3f} ± "
            f"{1 / math.sqrt(w0 + w1):.3f} (not a test)")


def load(L: int) -> np.ndarray:
    return np.stack([np.load(RAW / f"c_{L}_{s}_{tb.T_RUN}.npy") for s in BOXES[L]])


def publish(data: dict[int, np.ndarray], res: dict, tm: dict[str, np.ndarray]) -> None:
    import hashlib
    blocks = {str(L): [data[L][i:i + tb.BLOCK].mean(axis=0).tolist() for i in range(0, len(data[L]), tb.BLOCK)]
              for L in data}
    with gzip.open(KERNELS, "wt") as f:
        json.dump({"note": f"mean kernels (c_xy, c_n), lags 0..{tb.MAXLAG}, per block of {tb.BLOCK} consecutive seeds",
                   "blocks": blocks, "templates": {k: v.tolist() for k, v in tm.items()}}, f)
    per_seed = {}
    for L in data:
        cc = data[L].mean(axis=1)
        entry = {"seeds": [BOXES[L][0], BOXES[L][-1]], "c0": cc[:, 0].tolist()}
        for name, (big, small) in PAIRS.items():
            if L in (big, small):
                entry[f"a_{name}"] = amps(cc, tm[f"pred_{big}"] - tm[f"pred_{small}"], W).tolist()
        per_seed[str(L)] = entry
    prov = {"kernel_source_sha256": hashlib.sha256(tb.KERNEL_SRC.read_bytes()).hexdigest(),
            "native_flags": bool(os.environ.get("ST_FHP_NATIVE")),
            "template_sha256": {k: hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
                                for k, v in sorted(tm.items())}}
    OUT.write_text(json.dumps({"result": res, "provenance": prov, "per_seed": per_seed}, indent=1) + "\n")
    diag: dict = {"note": "Amendment 1, A4: per registered seed, in seed order; c is the mean of the two stresses. "
                          "bands = means of c over the four C2 bands; early / late = C3 amplitudes per box pair.",
                  "bands": [list(b) for b in BANDS], "template_sha256": prov["template_sha256"]}
    for L in data:
        cc = data[L].mean(axis=1)
        entry = {"first_seed": BOXES[L][0], "last_seed": BOXES[L][-1],
                 "band_means": np.stack([cc[:, lo:hi + 1].mean(axis=1) for lo, hi in BANDS], axis=1).tolist()}
        for name, (big, small) in PAIRS.items():
            if L in (big, small):
                m = tm[f"pred_{big}"] - tm[f"pred_{small}"]
                entry[f"early_{name}"] = amps(cc, m, (W[0], SPLIT - 1)).tolist()
                entry[f"late_{name}"] = amps(cc, m, (SPLIT, W[1])).tolist()
        diag[str(L)] = entry
    with gzip.open(PER_SEED, "wt") as f:
        json.dump(diag, f)


def _init(raw: str) -> None:
    """Worker start: the first test's job functions write where this run keeps its files."""
    tb.RAW = Path(raw)


def main() -> None:
    args = sys.argv[1:]
    workers = os.cpu_count() or 1
    if "--workers" in args:
        i = args.index("--workers")
        workers = int(args[i + 1])
        del args[i:i + 2]
    what = args[0] if args else "all"
    if len(args) > 1 or what not in ("run", "audit", "analyse", "all"):
        raise SystemExit("usage: fhp_tail_box3.py [run|audit|analyse|all] [--workers N]")
    tb.RAW = RAW  # the first test's job functions write where this run keeps its files
    RAW.mkdir(parents=True, exist_ok=True)
    if what in ("run", "all"):
        tb.kernel()
        templates()
        jobs = [(L, s, tb.T_RUN) for L in (192, 128, 64) for s in BOXES[L]]
        t0, done = time.time(), 0
        with Pool(workers, initializer=_init, initargs=(str(RAW),)) as pool:
            for _ in pool.imap_unordered(tb.run_job, jobs, chunksize=4):
                done += 1
                if done % 500 == 0 or done == len(jobs):
                    print(f"{done}/{len(jobs)} jobs, {time.time() - t0:.0f} s", flush=True)
    if what in ("audit", "all"):
        tb.kernel()
        jobs = [(L, s, tb.T_RUN) for L in BOXES for s in BOXES[L] if s % 100 == 0]
        with Pool(workers, initializer=_init, initargs=(str(RAW),)) as pool:
            ok = pool.map(tb.audit_job, jobs)
        (RAW / "audit.json").write_text(json.dumps({"seeds": len(jobs), "pass": all(ok)}))
        print(f"G1 exact replay of {len(jobs)} seeds: {'PASS' if all(ok) else 'FAIL'}")
    if what in ("analyse", "all"):
        audit = RAW / "audit.json"
        if not audit.exists():  # Amendment 1, A2: no kernel is loaded before the replay audit
            raise SystemExit("PENDING G1 - NO VALID VERDICT (run the audit stage first)")
        g1 = json.loads(audit.read_text())
        if not g1["pass"]:
            raise SystemExit("VOID - G1 FAILED")
        tm = templates()
        check_templates(tm)
        data = {L: load(L) for L in BOXES}
        lines, res = analyse(data, tm)
        lines.append(combined_line(res, tm))
        res["G1"] = g1
        lines.append(f"- G1 exact replay of {g1['seeds']} seeds: PASS (required before analysis)")
        res["lines"] = lines
        print("\n".join(lines))
        publish(data, res, tm)


if __name__ == "__main__":
    main()
