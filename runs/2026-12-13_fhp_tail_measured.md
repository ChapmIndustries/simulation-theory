# The stress tail against a template built from measured inputs

Run 2026-12-13 (15:04 ET hourly run, Claude). Script `experiments/fhp_tail_measured.py`, tests
`tests/test_fhp_tail_measured.py`. Registration id `fhp-tail-measured-v1`.

**Result in one paragraph (added after the run).** The shortfall is still there after the
inputs of the prediction were replaced by measured ones. With vertices checked and propagators measured in the simulation itself, the difference between the
128 box and the 64 box is 0.643 ± 0.267 of the predicted one (95% interval 0.38 to 0.91; MISMATCH), and 192 minus
64 gives 0.507 ± 0.364 (MISMATCH). Every gate and diagnostic passed, and the two ratios together reject the
prediction at p = 0.003. The measured static vertices equal the exact ones to 2% (ordinary 1.014 ± 0.020,
staggered 1.011 ± 0.026). The measured propagators make the template about 6% LARGER than the registered one, not
smaller, so the gap widened: the first re-test missed 1 by 0.01, this one misses by 0.09. Registered conclusion,
as amended before unblinding: **O2, the discrepancy persists after replacing the Boltzmann two-point propagators
with measured ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at
these lags and box sizes.** This was the outcome the registration named as likely. 4.0 x 10^6 measurement ticks,
160 fresh seeds; no new long run.

**This file was first committed with the plan only, together with the script, while the measurement (stage 1) was
still computing and before any measured template or the `inputs` report existed. Results are added below
afterwards.**

## Why

Two registered tests of the box law of the FHP-I stress tail failed on size
(`runs/2026-12-12_fhp_tail_box3.md`): the difference between the 128 box and the 64 box is 0.705 ± 0.285 of the
predicted one, 192 minus 64 gives 0.570 ± 0.384, with the right shape. The prediction is leading-order mode
coupling. It rests on three things:

1. the static vertices (how strongly the stress couples to a pair of slow modes) and static susceptibilities;
2. the two-point propagators of the slow modes, taken from the linearised Boltzmann equation with two measured
   rate scales, with sound damping assumed to scale like the viscosity;
3. the factorisation of the four-point function of the modes into products of two-point functions.

The reviewers' suggested next step was to measure the vertices. A calculation done first (and now a test) shows
that this alone cannot change anything: the equilibrium of this gas is a product measure, and for a product
measure the equal-time coupling of the stress to a pair of modes is the same number at every wave vector,
`N kappa_3 sum_i j_i b_i`, which is exactly the `g / rho` and `v = -1/6` the theory already uses. So the
measurement here covers 1 and 2 together: the vertices as a check, and the propagators of every mode with
|k| <= 0.7 in each of the three boxes, measured with the same dynamics as the long runs. The template built from
them has no Boltzmann input and no fitted scale.

## Plan (registered; the full text is the docstring of the script)

- Stage 1, measurement: 64 + 64 + 32 fresh seeds (L = 128, 64, 192), 25,000 ticks each, eight groups per box.
  No stress correlation at any lag other than zero is computed in stage 1.
- Stage 2, test, on the existing per-seed stress kernels of the re-test (no new long run): MA = 128 minus 64 box
  (primary) and MB = 192 minus 64 box, window lags 64..256, same amplitude estimator, same reading rule (SEEN /
  ABSENT / MISMATCH / UNDECIDED), same diagnostics C2 and C3. The interval adds the statistical error of the
  measured template (jackknife over the eight groups).
- Validity gates of the measurement: V1 equal-time susceptibilities within 1% of exact; V2 measured static
  vertices consistent with the exact ones; V3 template noise small enough.
- Registered conclusions: O1 "the measured two-point inputs account for the shortfall" (MA SEEN, diagnostics
  pass, three-box pattern consistent); O2 "the shortfall is not in the vertices or the two-point inputs; the
  factorisation step of leading-order mode coupling fails at these lags and box sizes" (MA MISMATCH below 1,
  diagnostics pass); anything else: no conclusion.
- What is not blind, and what is: the stress kernels have been analysed twice with the old template, so the new
  ratio is roughly the old one divided by the size ratio of the templates. The size of the measured template was
  unknown when the plan was committed; that is the only thing this test learns, and every choice was fixed
  before it was known.
- Prior (Claude): the measured propagators are probably within a few percent of the scaled Boltzmann ones, so O2
  is the likely outcome. O1 needs the measured difference template to be 10 to 40% smaller than the registered
  one.

## Amendment 1 (15:27 ET, measurement still computing, nothing measured had been looked at)

Both outside reviewers read the registration before anything was unblinded
(`docs/reviews/REVIEW_TailMeasuredRegistration_Grok_2026-12-13.md`, no P0, two wording points;
`docs/reviews/REVIEW_TailMeasuredRegistration_ChatGPT_2026-12-13.md`, "amend before unblinding", five P1). All
adopted; seeds, window, estimator and templates are unchanged:

- O2 claimed too much. A mismatch that survives measured propagators shows that the retained quadratic, Gaussian
  mode-coupling approximation is inadequate at these lags and boxes. It does not single out the factorisation step.
- O1 is split: "resolve" needs the whole interval inside 0.70 to 1.30; otherwise "compatible, not a quantitative
  resolution". With a data half-width near 0.3 the first is all but out of reach of the existing kernels.
- The template's statistical error now also enters the diagnostics (C2t, C3t), and R = 1 is tested directly on
  the residual as well as through the ratio.
- The vertex check counts as verified only if it is precise enough (ordinary within 10%, staggered within 25%);
  too noisy reads "not verified by measurement" and is carried as a flag.
- The runs fix six conserved totals, so their equilibrium is the product measure conditioned on those; the
  correction to any static input is of order 1 / N (below 0.2%).
- New gates: the modes with 0.5 < |k| <= 0.7 must contribute at most 2% of the template (cutoff), and the kernel
  file must reproduce the published re-test to three decimals before it is used.

## Result

Measurement (stage 1): started 15:11 ET, finished 15:38 ET on 4 cores, 160 seeds of 25,000 ticks. Nothing measured
was read before the registration (15:16 ET, commit ed2aa98) and Amendment 1 (15:27 ET, commit 12f1e03) were
pushed. `inputs` ran at 15:38 ET, `analyse` once, right after. Values: `runs/2026-12-13_fhp_tail_measured.json`;
the measured templates with their ordinary and staggered parts and all jackknife replicas:
`runs/2026-12-13_fhp_tail_measured_templates.json.gz`.

Stage 1 report (`inputs`; uses no stress kernel):

```
L = 64: static vertices, measured / exact product-measure value (95%, over 64 seeds)
  |k| <= 0.3: ordinary (J_xy with p_x p_y; J_n with (p_x^2 - p_y^2)/2) 1.001 ± 0.081; staggered 1.090 ± 0.092
  0.3 < |k| <= 0.7: ordinary (J_xy with p_x p_y; J_n with (p_x^2 - p_y^2)/2) 1.009 ± 0.038; staggered 1.033 ± 0.042
  equal-time susceptibilities / exact: G_xx 1.0002, G_yy 1.0005, G_xy -0.0003, staggered 1.0001
  band 64..95: measured-input template 14.84 ± 0.13 (one s.e.) | registered 13.44 | full Boltzmann, unscaled 15.35 (units 1e-6)
  band 96..127: measured-input template 1.15 ± 0.02 (one s.e.) | registered 1.01 | full Boltzmann, unscaled 1.20 (units 1e-6)
  band 128..191: measured-input template 2.89 ± 0.05 (one s.e.) | registered 2.58 | full Boltzmann, unscaled 3.05 (units 1e-6)
  band 192..256: measured-input template 1.13 ± 0.02 (one s.e.) | registered 1.01 | full Boltzmann, unscaled 1.22 (units 1e-6)
L = 128: static vertices, measured / exact product-measure value (95%, over 64 seeds)
  |k| <= 0.3: ordinary (J_xy with p_x p_y; J_n with (p_x^2 - p_y^2)/2) 1.008 ± 0.079; staggered 0.877 ± 0.102
  0.3 < |k| <= 0.7: ordinary (J_xy with p_x p_y; J_n with (p_x^2 - p_y^2)/2) 1.031 ± 0.035; staggered 1.012 ± 0.042
  equal-time susceptibilities / exact: G_xx 0.9998, G_yy 1.0000, G_xy -0.0000, staggered 0.9999
  band 64..95: measured-input template 12.43 ± 0.05 (one s.e.) | registered 11.12 | full Boltzmann, unscaled 12.73 (units 1e-6)
  band 96..127: measured-input template 6.43 ± 0.04 (one s.e.) | registered 5.79 | full Boltzmann, unscaled 6.61 (units 1e-6)
  band 128..191: measured-input template 7.75 ± 0.08 (one s.e.) | registered 7.29 | full Boltzmann, unscaled 7.92 (units 1e-6)
  band 192..256: measured-input template 1.28 ± 0.01 (one s.e.) | registered 1.18 | full Boltzmann, unscaled 1.35 (units 1e-6)
L = 192: static vertices, measured / exact product-measure value (95%, over 32 seeds)
  |k| <= 0.3: ordinary (J_xy with p_x p_y; J_n with (p_x^2 - p_y^2)/2) 1.013 ± 0.122; staggered 1.115 ± 0.163
  0.3 < |k| <= 0.7: ordinary (J_xy with p_x p_y; J_n with (p_x^2 - p_y^2)/2) 1.001 ± 0.045; staggered 0.967 ± 0.070
  equal-time susceptibilities / exact: G_xx 1.0000, G_yy 1.0003, G_xy +0.0001, staggered 0.9999
  band 64..95: measured-input template 12.93 ± 0.10 (one s.e.) | registered 11.62 | full Boltzmann, unscaled 13.18 (units 1e-6)
  band 96..127: measured-input template 9.02 ± 0.10 (one s.e.) | registered 8.29 | full Boltzmann, unscaled 9.21 (units 1e-6)
  band 128..191: measured-input template 5.59 ± 0.07 (one s.e.) | registered 5.21 | full Boltzmann, unscaled 5.72 (units 1e-6)
  band 192..256: measured-input template 5.34 ± 0.09 (one s.e.) | registered 5.16 | full Boltzmann, unscaled 5.53 (units 1e-6)
PA template (L = 128 minus L = 64, lags 64..256): measured-input / registered, least squares = 1.063 ± 0.009 (one s.e., jackknife); shape cosine 0.9985
PB template (L = 192 minus L = 64, lags 64..256): measured-input / registered, least squares = 1.055 ± 0.010 (one s.e., jackknife); shape cosine 0.9982
```

Stage 2 (`analyse`), as printed:

```
V1, L = 64: G_xx(0) 1.0002, G_yy(0) 1.0005, G_xy(0) -0.0003, staggered 1.0001 1.0003 1.0000  ->  PASS
V1, L = 128: G_xx(0) 0.9998, G_yy(0) 1.0000, G_xy(0) -0.0000, staggered 1.0000 0.9997 1.0000  ->  PASS
V1, L = 192: G_xx(0) 1.0000, G_yy(0) 1.0003, G_xy(0) +0.0001, staggered 0.9998 1.0000 1.0000  ->  PASS
V2 static vertices, measured / exact, 160 seeds pooled: ordinary 1.014 ± 0.020, staggered 1.011 ± 0.026  ->  PASS
MA (PRIMARY, L = 128 minus L = 64, lags 64..256, measured-input template): R = 0.643 ± 0.267 (data ± 0.267, template s.e. 0.006)  ->  MISMATCH
  C2 shape, four bands: fitted r = 0.714, chi-square = 1.88 (3 dof), p = 0.597  ->  PASS
  C3 early minus late amplitude: -0.403 ± 0.509  ->  PASS
MB (second ratio, L = 192 minus L = 64, lags 64..256, measured-input template): R = 0.507 ± 0.364 (data ± 0.363, template s.e. 0.005)  ->  MISMATCH
  C2 shape, four bands: fitted r = 0.628, chi-square = 0.92 (3 dof), p = 0.821  ->  PASS
  C3 early minus late amplitude: +0.058 ± 0.709  ->  PASS
V3 template noise for MA: 2.365 x 0.006 = 0.014 (gate 0.15)  ->  PASS
Joint test of (RA, RB) against (1, 1): chi-square = 11.84 (2 dof), p = 0.003  ->  NOT consistent
Overall: O2: the shortfall is not in the vertices or the two-point inputs; the factorisation step of leading-order mode coupling fails at these lags and box sizes
Reported, not tests:
- MA on the secondary window 96..384: R = 0.768 ± 0.278
- MA attribution (data error only): measured ordinary + registered staggered 0.644 ± 0.269; registered ordinary + measured staggered 0.703 ± 0.282
- MA template: measured-input / registered (least squares on the window) = 1.063; shape cosine 0.9985
- MB on the secondary window 96..384: R = 0.585 ± 0.370
- MB attribution (data error only): measured ordinary + registered staggered 0.511 ± 0.366; registered ordinary + measured staggered 0.565 ± 0.381
- MB template: measured-input / registered (least squares on the window) = 1.055; shape cosine 0.9982
- L = 192: own measured-input template on 64..256 (not transient-free): 1.088 ± 0.215 (data error only)
- L = 128: own measured-input template on 64..256 (not transient-free): 1.244 ± 0.121 (data error only)
- L = 64: own measured-input template on 64..256 (not transient-free): 1.117 ± 0.099 (data error only)
- MA on the first test's kernels (window 64..256): 0.722 ± 0.363; inverse-variance combination with MA: 0.671 ± 0.215 (not a test)
Amendment 1:
K0 PA with the registered template: 0.705 ± 0.285 (published 0.705 ± 0.285)  ->  PASS
K0 PB with the registered template: 0.570 ± 0.384 (published 0.570 ± 0.384)  ->  PASS
MA C2t (template covariance included): fitted r = 0.714, chi-square = 1.87 (3 dof), p = 0.600  ->  PASS
MA C3t (template error included): -0.403 ± 0.511  ->  PASS
MA direct null test, sum m (difference - m) / sum m^2: -0.357 ± 0.268  ->  R = 1 REJECTED
MB C2t (template covariance included): fitted r = 0.628, chi-square = 0.92 (3 dof), p = 0.821  ->  PASS
MB C3t (template error included): +0.058 ± 0.709  ->  PASS
MB direct null test, sum m (difference - m) / sum m^2: -0.493 ± 0.365  ->  R = 1 REJECTED
V4 share of the modes with 0.5 < |k| <= 0.7 in the MA template on the window: +0.0001 (gate 0.02)  ->  PASS
V2 (amended): ordinary 1.014 ± 0.020  ->  PASS; staggered 1.011 ± 0.026  ->  PASS
Overall (Amendment 1): O2: the discrepancy persists after replacing the Boltzmann two-point propagators with measured ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at these lags and box sizes
- static vertices by box, shell and component, measured | exact (per mode and cell, units 1e-3):
  L = 64, |k| <= 0.3: xy:pp +73.7 ± 8.7 | +70.3; n:pp +67.0 ± 7.7 | +70.3; xy:th0 -0.4 ± 15.6 | +0.0; xy:th1 -88.3 ± 14.8 | -81.2; xy:th2 +89.5 ± 15.4 | +81.2; n:th0 -109.8 ± 14.8 | -93.7; n:th1 +52.8 ± 13.4 | +46.9; n:th2 +32.8 ± 12.3 | +46.9
  L = 64, 0.3 < |k| <= 0.7: xy:pp +69.7 ± 3.8 | +70.3; n:pp +72.2 ± 4.0 | +70.3; xy:th0 +1.2 ± 6.8 | +0.0; xy:th1 -79.9 ± 7.7 | -81.2; xy:th2 +83.3 ± 5.8 | +81.2; n:th0 -102.4 ± 6.9 | -93.7; n:th1 +47.1 ± 7.8 | +46.9; n:th2 +46.5 ± 6.3 | +46.9
  L = 128, |k| <= 0.3: xy:pp +73.3 ± 7.8 | +70.3; n:pp +68.5 ± 8.8 | +70.3; xy:th0 +6.0 ± 19.5 | +0.0; xy:th1 -74.9 ± 15.5 | -81.2; xy:th2 +71.1 ± 16.6 | +81.2; n:th0 -81.7 ± 16.6 | -93.7; n:th1 +39.7 ± 17.4 | +46.9; n:th2 +37.3 ± 16.0 | +46.9
  L = 128, 0.3 < |k| <= 0.7: xy:pp +74.1 ± 3.0 | +70.3; n:pp +70.9 ± 3.8 | +70.3; xy:th0 +1.3 ± 6.5 | +0.0; xy:th1 -82.0 ± 6.5 | -81.2; xy:th2 +87.5 ± 6.6 | +81.2; n:th0 -93.6 ± 6.4 | -93.7; n:th1 +47.5 ± 6.6 | +46.9; n:th2 +40.7 ± 6.9 | +46.9
  L = 192, |k| <= 0.3: xy:pp +72.8 ± 10.4 | +70.3; n:pp +69.7 ± 14.6 | +70.3; xy:th0 +2.6 ± 18.5 | +0.0; xy:th1 -92.4 ± 24.5 | -81.2; xy:th2 +87.2 ± 29.1 | +81.2; n:th0 -112.7 ± 26.9 | -93.7; n:th1 +41.9 ± 20.3 | +46.9; n:th2 +48.7 ± 30.4 | +46.9
  L = 192, 0.3 < |k| <= 0.7: xy:pp +70.3 ± 5.0 | +70.3; n:pp +70.5 ± 4.8 | +70.3; xy:th0 -3.6 ± 11.4 | +0.0; xy:th1 -75.7 ± 10.1 | -81.2; xy:th2 +78.7 ± 9.3 | +81.2; n:th0 -91.9 ± 9.6 | -93.7; n:th1 +45.1 ± 8.6 | +46.9; n:th2 +47.8 ± 9.8 | +46.9
```

Intervals are 95%. "data ±" is the Welch half-width over the stress-kernel seeds; the template's own statistical
error is the jackknife over the eight measurement groups per box.

## Reading it (Claude, 2026-12-13, 15:45 ET)

1. **By the registered rule: MA MISMATCH, MB MISMATCH, overall O2** (both the line as registered and the amended
   one). All gates pass: equal-time susceptibilities within 0.05% of exact, vertices verified, template noise
   0.014 against a gate of 0.15, the outer shell of wave vectors carries 0.01% of the template, the kernel file
   reproduces the published re-test to three decimals, and the direct test on the residual rejects R = 1 for both
   pairs, in agreement with the intervals.
2. **The static inputs are right.** Measured over 160 seeds, the coupling of the stress to pairs of momentum modes
   is 1.014 ± 0.020 of the exact product-measure value and to pairs of staggered modes 1.011 ± 0.026; by box,
   shell and component nothing stands out (table above; the component that must vanish does). This agrees with
   the calculation: for a product measure the coupling is the same at every wave vector and equals the `g / rho`
   and `v = -1/6` the theory uses. Measuring vertices alone, as first suggested, could not have changed anything.
3. **The measured propagators do not rescue the prediction; they make it slightly worse.** The measured-input
   template is 1.063 ± 0.009 times the registered one for 128 minus 64 (1.055 ± 0.010 for 192 minus 64), with the
   same shape (cosine 0.998). It sits between the registered template and the unscaled full-Boltzmann one. So
   the registered rate scales (1.0585 and 1.025) slightly over-damped the modes that matter, and the ratio drops
   from 0.705 to 0.643. The attribution lines say the change comes from the ordinary (shear and sound) modes; the
   measured staggered propagators change nothing (0.703 against 0.705).
4. **What is now established.** Three ways of building the leading-order prediction (scaled Boltzmann, unscaled
   full Boltzmann, measured propagators) all give a box-dependent slow part with the right shape and about two
   thirds of the predicted size: 0.64 ± 0.27 and 0.51 ± 0.36 here, 0.72 ± 0.36 on the first test's independent
   kernels, 0.67 ± 0.22 for the two 128-minus-64 data sets combined (not a test). Checking the vertices and replacing
   model propagators by measured ones does not remove the shortfall.
5. **What this does not show** (Amendment 1, from ChatGPT's review). It does not single out the Gaussian
   factorisation of the four-point function. Still open: quadratic modes may not exhaust the slow part of the
   stress; cubic and higher projections; dynamical corrections to the vertex (this gas has no Galilean
   invariance to protect it); and a contribution proportional to the template that both diagnostics would pass.
   On the cutoff: the outermost measured shell contributes 0.01% of the projected amplitude (V4). That makes the
   cutoff an unlikely cause; it is not a rigorous bound on every omitted mode.
   Also: this is an independently measured TEMPLATE tested on the same stress kernels as the re-test. It is not
   an independent replication of the stress measurement (the first test's kernels, 0.72 ± 0.36, are the only
   independent stress data, and they were already known).
6. **The single boxes still sit above 1** against their own measured template (1.09, 1.24, 1.12; not
   transient-free), while the differences sit below. As in the re-test: a slow positive part common to all boxes
   plus a box-dependent part at about two thirds of the leading-order size. (Interpretation, not tested.)
7. **Next, named in the registration:** test the factorisation itself. Build the retained quadratic stress
   projection Q(t) from the measured mode amplitudes, and compare its measured autocorrelation with the Wick
   product of measured propagators, Delta_4(t) = <Q(t) Q(0)> - <Q(t) Q(0)>_Wick, and the cross-correlation of the
   full stress with Q. Q has roughly 1/250 of the variance of the stress (estimate from the mode count), so this needs far fewer ticks than the
   kernels did. If <Q Q> matches Wick and <J Q> accounts for only two thirds of it, the loss is in the projection;
   if <Q Q> itself is two thirds of Wick, it is the factorisation. To be registered before running.

## Reviews of the result

- Grok (same chat as its registration review; `docs/reviews/REVIEW_TailMeasuredResult_PR53_Grok_2026-12-13.md`):
  no P0 or P1, pull request 9, science 9. It compared the note with the published numbers; it did not recompute
  from the raw kernels (they are not in the repository).
- ChatGPT (`docs/reviews/REVIEW_TailMeasuredResult_PR53_ChatGPT_2026-12-13.md`): approved, no P0 or P1, pull
  request 9.5, science 9.1. Three P2 wording points, all taken into the text above (narrower language in the
  opening paragraph; V4 is not a rigorous bound on all omitted modes; measured template, not an independent
  replication of the stress data). It recalculated the intervals and the joint p-value from the published
  summaries; it did not rerun anything.
- Scorecard rule (lower of the two): science 9.0.
