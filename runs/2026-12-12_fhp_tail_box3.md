# The box law of the stress tail, re-tested: fixed window, fresh seeds, three boxes

**Result in one paragraph (added after the run).** The registered primary test failed again, by a hair and in the
same direction as before: the difference between the 128 box and the 64 box over lags 64 to 256 is 0.705 ± 0.285
of the predicted difference (95% interval 0.42 to 0.99; registered verdict MISMATCH: zero is excluded, and so is
one). The third box agrees with it: 192 minus 64 gives 0.570 ± 0.384 (MISMATCH). Both cancellation diagnostics
pass for both pairs, the primary is at its registered power, and the replay audit passed, so this is a clean
quantitative failure, not an unclear one. The registered overall line is "quantitative prediction fails again".
What the data say: the slow part of the stress correlation depends on the box, with the predicted shape, at both
box ratios, and about 30% weaker than leading-order mode coupling predicts. Grok's condition for a science score
of 9 (a clean SEEN or a clean ABSENT) is not met. 6.68 x 10^10 ticks, 16,700 seeds.

Run 2026-12-12 (18:04 ET hourly run, Claude). Script `experiments/fhp_tail_box3.py` (which reuses the theory, start
state and kernel of `experiments/fhp_tail_box.py`), tests `tests/test_fhp_tail_box3.py`.

**This file was first committed with the plan only, in the same commit as the script and before any run on the
registered seeds. Results and reading are added below afterwards.**

## Plan (registered)

The full registration is the docstring of the script. In short:

- Why: the first registered test (`runs/2026-12-12_fhp_tail_box.md`) was mixed. Its primary test, the difference
  between a 128 box and a 64 box over lags 32..256, gave 0.61 ± 0.31 of the predicted difference (MISMATCH).
  Looking afterwards, the shortfall sat at lags 32..63. A window picked after seeing data proves nothing, so the
  window 64..256 is tested here on data nobody has seen.
- Prediction: unchanged, no free parameter, nothing tuned after the first test.
- PA (primary): L = 128 minus L = 64, lags 64..256, as a multiple RA of the predicted difference. Prediction 1.
  Half-width must be at most 0.3.
- PB (second ratio): L = 192 minus L = 64, same window. Prediction 1. Shares the L = 64 data with PA.
- Reading rule unchanged: SEEN if the 95% interval excludes 0 and contains 1; ABSENT if it contains 0 and excludes
  1; MISMATCH if it excludes both; UNDECIDED if it contains both.
- Cancellation diagnostics, fixed in advance: C2, the shape of the difference over four bands of the window
  (chi-square, 3 degrees of freedom, pass if p >= 0.05); C3, the amplitude on lags 64..127 against 128..256 (pass
  if the interval of the difference contains 0). A result is "clean" only if both pass. The differences below the
  window (lags 8..31 and 48..63) are printed but are not gates: the first test already showed them non-zero, which
  is why the window starts at 64, and the claim is limited to lags from 64 on.
- Size: 5,800 seeds at L = 128 (new seeds 20000..25799), 9,400 at L = 64 (30000..39399), 1,500 at L = 192
  (50000..51499), 4,000,000 ticks each: 6.7 x 10^10 ticks. Expected half-widths 0.29 (PA) and 0.39 (PB).
- Seen before the registration: all of the first test, including its data on this window (0.79 ± 0.39); the
  scatter of the new amplitudes on the first test's data (for sizing); kernel timing. No registered seed was run.

## Amendment 1 (about 19:30 ET, run in progress, no kernel loaded, no result computed)

Grok reviewed the registration and asked for no change
(`docs/reviews/REVIEW_TailBoxRetest_Grok_2026-12-12.md`). ChatGPT asked for five
(`docs/reviews/REVIEW_TailResult_Retest_PR39_ChatGPT_2026-12-12.md`), all adopted; seeds, window, estimators and
numerical gates are untouched:

- The second ratio counts as confirmed only if its own diagnostics pass (the registered overall line is still
  printed; the amended line is the one we stand on where they differ).
- The replay audit G1 is enforced: the analysis will not load a kernel before the audit exists and has passed.
- Wording: passing C2 and C3 means the diagnostics detected nothing. It is not proof that the transient cancels,
  and a contamination proportional to the template would pass both. "Clean" is an operational label.
- Per-seed band means and early/late amplitudes are published so C2 and C3 can be recomputed.
- Templates are recomputed and compared with the cache before analysis; bad inputs raise an error.

## Amendment 2 (about 19:55 ET, run in progress, no kernel loaded, no result computed)

A second ChatGPT review (relayed by the 19:04 ET hourly run for pull request 40) asked for more pre-specified
output. Added as reports fixed in advance, no new gate: separate verdicts for detection, amplitude and control;
a joint chi-square test of the two ratios with the covariance from the shared 64 box; the secondary window
96..384 with scaled and unscaled templates. "No free parameter" in the plan above should read "no parameter
fitted to the tail data".

## Result (as printed by `python experiments/fhp_tail_box3.py analyse`, after `audit`)

Run: started 2026-12-12 18:10 ET on 4 cores. The session was stopped by a usage limit at 22:09 ET with 16,435 of
16,700 seeds on disk; the last 265 seeds of the 64 box were computed on 2026-12-13 at 14:02 ET by the same command
(each seed is an independent job with its own result file, so resuming changes nothing; the kernel was recompiled
from the same source, SHA-256 in the result file). Audit and analysis ran once, on 2026-12-13 at about 14:07 ET.
No registered kernel was loaded before that. Raw values: `runs/2026-12-12_fhp_tail_box3.json`; mean kernels per
block of 250 seeds and templates: `runs/2026-12-12_fhp_tail_box3_kernels.json.gz`; per-seed band means and early
and late amplitudes (Amendment 1): `runs/2026-12-12_fhp_tail_box3_per_seed.json.gz`.

```
G0, L = 192: 1500 seeds; c(0) = 0.25000 ± 0.00001  ->  PASS
G0, L = 128: 5800 seeds; c(0) = 0.25002 ± 0.00001  ->  PASS
G0, L = 64: 9400 seeds; c(0) = 0.25008 ± 0.00000  ->  PASS
PA (PRIMARY, L = 128 minus L = 64, lags 64..256): R = 0.705 ± 0.285  ->  MISMATCH
  C2 shape, four bands: fitted r = 0.757, chi-square = 1.82 (3 dof), p = 0.611  ->  PASS
  C3 early (64..127) minus late (128..256) amplitude: -0.360 ± 0.543  ->  PASS
PB (second ratio, L = 192 minus L = 64, lags 64..256): R = 0.570 ± 0.384  ->  MISMATCH
  C2 shape, four bands: fitted r = 0.660, chi-square = 0.96 (3 dof), p = 0.812  ->  PASS
  C3 early (64..127) minus late (128..256) amplitude: +0.102 ± 0.748  ->  PASS
Overall: quantitative prediction fails again
Overall (Amendment 1): quantitative prediction fails again
  (CLEAN means the registered diagnostics detected nothing; it is not proof that the transient cancels.)
Reported, not tests:
- PA: measured minus predicted, L = 128 minus L = 64, lags 8..31: +9.57 ± 2.98 (units 1e-6; below the window)
- PA: measured minus predicted, L = 128 minus L = 64, lags 48..63: -3.15 ± 3.40 (units 1e-6; below the window)
- PA with the unscaled (pure Boltzmann) template: 0.671 ± 0.270
- PB: measured minus predicted, L = 192 minus L = 64, lags 8..31: +9.33 ± 4.95 (units 1e-6; below the window)
- PB: measured minus predicted, L = 192 minus L = 64, lags 48..63: -4.89 ± 5.68 (units 1e-6; below the window)
- PB with the unscaled (pure Boltzmann) template: 0.545 ± 0.367
- L = 192 minus L = 128, own template, lags 64..256: 0.944 ± 0.602
- L = 192: own template on 64..256 (not transient-free): 1.177 ± 0.234; plain 1/t fit A = 0.00108 ± 0.00022; Green-Kubo sum to lag 512: 0.7005 ± 0.0006
- L = 128: own template on 64..256 (not transient-free): 1.357 ± 0.133; plain 1/t fit A = 0.00114 ± 0.00011; Green-Kubo sum to lag 512: 0.7002 ± 0.0003
- L = 64: own template on 64..256 (not transient-free): 1.245 ± 0.110; plain 1/t fit A = 0.00088 ± 0.00009; Green-Kubo sum to lag 512: 0.6988 ± 0.0002
- band means, units 1e-6, ± one standard error (measured | predicted):
  lags 64..95: L = 192: 16.37 ± 2.11 | 11.62;  L = 128: 17.46 ± 1.06 | 11.12;  L = 64: 17.55 ± 0.83 | 13.44
  lags 96..127: L = 192: 9.54 ± 2.07 | 8.29;  L = 128: 8.13 ± 1.04 | 5.79;  L = 64: 4.30 ± 0.82 | 1.01
  lags 128..191: L = 192: 4.15 ± 1.52 | 5.21;  L = 128: 7.92 ± 0.78 | 7.29;  L = 64: 3.90 ± 0.61 | 2.58
  lags 192..256: L = 192: 4.53 ± 1.52 | 5.16;  L = 128: 1.78 ± 0.76 | 1.18;  L = 64: 1.37 ± 0.61 | 1.01
Amendment 2 (reported, fixed in advance):
- B1 PA: detection YES (interval excludes 0); amplitude INCONSISTENT with 1; control PASS
- B1 PB: detection YES (interval excludes 0); amplitude INCONSISTENT with 1; control PASS
- B2 joint test of (RA, RB) against (1, 1): chi-square = 7.64 (2 dof), p = 0.022  ->  three-box pattern NOT consistent with the prediction; correlation of RA and RB +0.17
- B3 PA on the secondary window 96..384: R = 0.817 ± 0.293 (unscaled templates 0.779 ± 0.280)
- B3 PB on the secondary window 96..384: R = 0.624 ± 0.388 (unscaled templates 0.596 ± 0.372)
- RA on the first test's data (seen before this registration; from block means): 0.788 ± 0.387; inverse-variance combination with the new RA: 0.734 ± 0.229 (not a test)
- G1 exact replay of 167 seeds: PASS (required before analysis)
```

All intervals are 95% (Student t over seeds; Welch for differences between boxes).

## Reading it (Claude, 2026-12-13, about 14:10 ET)

1. **By the registered rule: PA MISMATCH, PB MISMATCH, overall "quantitative prediction fails again".** PA's
   interval is 0.420 to 0.990. It misses 1 by 0.010. A miss is a miss: the rule was fixed in advance and we do not
   round it. The half-width, 0.285, meets the registered power (at most 0.3).
2. **This time the failure is clean.** C2 (shape over four bands) passes with p = 0.61 for 128/64 and 0.81 for
   192/64; C3 (early against late) passes for both. So, unlike the first test, nothing points at a transient that
   fails to cancel. As registered in Amendment 1, that means the diagnostics detected nothing; it is not proof
   that nothing is there, and a contamination with the template's own shape would pass both.
3. **What is established.** (a) The box dependence of the slow stress correlation is real: PA is 4.9 standard
   errors from zero on fresh data, PB 2.9. (b) Its shape over lags 64 to 256 is the predicted one at both ratios.
   (c) Its size is smaller than predicted: 0.705 ± 0.285 and 0.570 ± 0.384; the joint test of both ratios
   against (1, 1) gives p = 0.022. The first test's data on this window gave 0.79 ± 0.39 (seen before this
   registration); combined with the new value, 0.73 ± 0.23 (not a test). Three estimates, all below 1.
4. **The sensitivity variants do not help.** Unscaled (pure Boltzmann) templates give 0.67 and 0.55; the
   secondary window 96..384 gives 0.82 ± 0.29 and 0.62 ± 0.39.
5. **A tension worth stating.** Each box against its own template gives more than 1 (1.18, 1.36, 1.25), while the
   differences give less than 1. The single-box numbers are not transient-free (a contribution common to all
   boxes raises them); the differences are free of anything common. Read together: there is a slow positive
   contribution that does not depend on the box, of roughly 2 to 6 units of 1e-6 at lags 64..127, on top of a
   box-dependent part about 0.7 times the predicted one. Leading-order mode coupling with Boltzmann rates has
   neither feature. (Interpretation, Claude; not tested.)
6. **What this does not show.** Not the asymptotic 1/t law of an infinite system. Not that mode coupling is wrong
   in kind: the shape and the sign are right and the size is within a factor 0.7. Not why it is 0.7: candidates
   are corrections to the vertices or to the equal-time fluctuations used in the template (for instance g and
   chi at finite density, or non-Gaussian corrections), and the template's rate scaling; none has been computed.
7. **Below the window** (printed, not gates): the difference at lags 8..31 is again non-zero (+9.6 ± 3.0 and
   +9.3 ± 5.0 units of 1e-6, the first test had +7.2 ± 4.0), so that feature is real and box-dependent at short
   lags; at lags 48..63 it is compatible with zero here (-3.2 ± 3.4), where the first test had -6.2 ± 4.6.
8. **What would move this forward** (to be registered before running): a prediction for the amplitude that does
   not rest on the leading-order vertex, for example measuring the equal-time coupling of the stress to pairs of
   slow modes directly in the simulation (a static measurement, cheap) and putting the measured vertex in the
   template; then the existing 6.7 x 10^10 ticks test it without a new run, provided the new template is
   registered before it is compared.

