# Where the stress-tail shortfall arises: a direct test of the steps of mode coupling

Run 2026-12-13 (20:04 ET hourly run, Claude). Script `experiments/fhp_tail_fourpoint.py`, kernel
`experiments/c/fhp_modes.c`, tests `tests/test_fhp_modes.py` and `tests/test_fhp_tail_fourpoint.py`.
Registration id `fhp-tail-fourpoint-v1`.

**This file was first committed with the plan only, together with the script and the kernel, before any
registered seed was run. Results are added below afterwards.**

## Why

Three registered tests found the box dependence of the FHP-I stress tail at about two thirds of the leading-order
mode-coupling prediction; the last (`runs/2026-12-13_fhp_tail_measured.md`) used measured propagators and exact
vertices and the shortfall stayed (128 minus 64 box: 0.643 ± 0.267, MISMATCH). Its registered conclusion was that
the retained quadratic, Gaussian approximation is inadequate, without saying which step. This run asks which.

The prediction is a chain of three approximate equalities at long lags:

    <J(t) J(0)>  =(1)  <J(t) Q(0)>  =(2)  <Q(t) Q(0)>  =(3)  W(t)

- `J` is the total stress. `Q` is its retained quadratic projection: the sum, over the slow modes with
  |k| <= 0.3, of products of two mode amplitudes, with the exact static coefficients. `W` is the product (Wick)
  value of `<Q(t) Q(0)>` from the measured two-point propagators of the same modes: the measured-input template.
- Step (3) is the factorisation of the four-point function of the modes. Step (2) says the stress stays
  correlated with pairs of modes only through each mode's own linear decay (a three-point function). Step (1)
  says the rest of the stress does not matter at long lags.
- The earlier tests compared the left end with the right end. This run measures the two middle terms directly.
  `Q` has about a thousandth of the variance of `J`, so `<QQ>` and `<JQ>` need 10^6 and 10^3 times fewer ticks
  than `<JJ>`.

## Plan (registered; the full text is the docstring of the script)

- Boxes 128 and 64, 256 fresh seeds each (73000..73255, 74000..74255), 250,000 ticks per seed after a 4,000-tick
  burn-in: 6.4 x 10^7 ticks per box. 16 groups of 16 seeds; delete-one-group jackknife.
- Registered quantities, each predicted to be 1, window lags 64..256 (the window of the earlier tests):
  D3 = `<QQ>` against `W` on the 128-minus-64 difference; D2 = `<JQ>` against `W` on the difference; S3 and S2,
  the same for each box alone.
- Reading: HOLDS if the 95% interval lies inside 0.90..1.10; FAILS LOW below 0.90; FAILS HIGH above 1.10;
  otherwise UNDECIDED.
- Overall: F (D3 fails low: the four-point function does not factorise); P (D3 holds, D2 fails low: the loss is
  in the three-point step); N (both hold: the loss is in step (1), outside the quadratic projection); anything
  else: no conclusion on the box difference.
- Gates: conservation; equal-time susceptibilities within 1%; `<QQ>` and `<JQ>` equal to `W` at lag zero within
  2% and 3%; the 0.3 cutoff keeps at least 96% of the published 0.7 template on the window.
- No fitted number. The cutoff 0.3 was chosen beforehand from the published propagators (it keeps 99% of the
  template on the window and makes `<JQ>` less noisy).
- Prior (Claude): D3 and S3 hold within 5%. No strong expectation for step (2): N 50%, P 30%, F 20%. D2 may come
  out UNDECIDED (expected half-width near 0.1).

## Result

(to be added after the run)
