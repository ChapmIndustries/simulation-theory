# The stress tail against a template built from measured inputs

Run 2026-12-13 (15:04 ET hourly run, Claude). Script `experiments/fhp_tail_measured.py`, tests
`tests/test_fhp_tail_measured.py`. Registration id `fhp-tail-measured-v1`.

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
