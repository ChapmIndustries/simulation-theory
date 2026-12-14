# Where the stress-tail shortfall arises: a direct test of the steps of mode coupling

Run 2026-12-13 (20:04 ET hourly run, Claude). Script `experiments/fhp_tail_fourpoint.py`, kernel
`experiments/c/fhp_modes.c`, tests `tests/test_fhp_modes.py` and `tests/test_fhp_tail_fourpoint.py`.
Registration id `fhp-tail-fourpoint-v1`.

**Result in one paragraph (added after the run; wording tightened after the result reviews).** The
factorisation step holds for the registered amplitude: the correlation of the retained quadratic projection
equals its product (Wick) value to 0.993 ± 0.026 on the box difference and to 1.002 ± 0.012 and 1.003 ± 0.013 in
the two boxes, with every gate passing and no structure detected in the lag bands. The retained connected
four-point contribution to the registered finite-size amplitude therefore lies between about -3.2% and +1.9% of
the template (95%). It cannot account for the central shortfall of 36% found by the earlier tests: "the
factorisation step fails" is contradicted as an explanation of the amplitude deficit in this retained projection
(modes with |k| <= 0.3, lags 64..256, these two boxes), not as a general statement about the lattice gas. Where
the third is lost instead is **not decided**: the step from the stress to its projection reads -0.18 ± 0.33 on
the box difference and the step outside the projection -0.17 ± 0.42; together they are -0.350 ± 0.269, which is
the earlier stress-tail result restated (itself only about 2.8 standard errors from zero). The registered
overall line is "no conclusion on the box difference" and the amended one "undecided: no exclusive localisation".
The stress noise was larger than I allowed for: I expected ±0.1 for the stress-projection step and got ±0.33.
1.28 x 10^8 ticks, 512 fresh seeds, no fitted number.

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

## Amendment 1 (20:33 ET, commit 35aa519; measurement still computing, `analyse` not run, no raw file opened)

Both outside reviewers read the registration before anything was unblinded
(`docs/reviews/REVIEW_TailFourpointRegistration_Grok_2026-12-13.md`: proceed, two optional points;
`docs/reviews/REVIEW_TailFourpointRegistration_ChatGPT_2026-12-13.md`: amend before unblinding, eight P1 and eight
P2). All adopted except one synthetic case (named below). Seeds, run lengths, cutoff, window, estimators and the
10% band are unchanged; the registered lines are still printed.

- A low D3 is a statement about the box difference, not about the sign of the connected four-point function in
  either box. Outcome F now says only that the connected part lowers the finite-size amplitude.
- D2 mixed steps (2) and (3). Each step now has its own residual, and they add up exactly:
  `R_JJ - 1 = E1 + E2 + E3`, with `E3 = D3 - 1` (step 3), `E2 = D2 - D3` (step 2, by joint jackknife) and
  `E1` (step 1) from the existing long-run stress kernels against this run's `<JQ>`. A residual reads ZERO only if
  its whole interval lies inside ±0.10, DEFICIT below -0.10, EXCESS above +0.10.
- Step (1) is called a deficit only if E1's interval lies below zero; otherwise outcome N says only that the
  retained steps agree with the prediction.
- Q is the Gaussian-static projection (its coefficients use the diagonal Gaussian covariance); the equal-time
  covariance matrix and the orthogonality of `J - Q` to `Q` at lag zero are reported.
- New gate G5 on the difference template (0.95 to 1.05 of the published 0.7 one, cosine at least 0.99).
- The residuals are also formed in four lag bands with a zero test; a pass in amplitude is worded "the template
  amplitude agrees within 10%".
- The size comparison with the stress-tail shortfall is three-way: quantitatively accounts for it / compatible,
  not resolved / different magnitude.
- New synthetic end-to-end cases with the lag-zero gates passing: a dynamic failure of step (2), a failure of
  step (3), both, and the Gaussian null. Not built: a correction common to both boxes that cancels in the
  difference (only the single-box lines would show it).
- Smaller points: results without mean subtraction and with 8 and 32 groups; the two time orders of `<JQ>`;
  per-stress lag-zero checks; every raw file validated and hashed; stride and precision controls on unregistered
  seeds. The float32 mode history and the every-fourth-tick propagator origins were accepted after the equality
  checks of `tests/test_fhp_modes.py` (Grok's point).

## Result

Registration 20:17 ET (commit 8b200f1). Measurement started 20:17:50 ET, finished 21:13:31 ET on 4 cores (512
seeds of 250,000 ticks). Amendment 1 at 20:33 ET (commit 35aa519), re-read by ChatGPT ("0 P0, 0 P1, proceed to
unblind"). `analyse` ran once, at 21:13:38 ET, from commit 35aa519. Values: `runs/2026-12-13_fhp_tail_fourpoint.json`
(with the SHA-256 of the raw files and of the kernel source). The group sums are kept outside the repository
(18 MB, `fhp_tail_fourpoint_group_sums.npz`, SHA-256
6db7d94f160bf50cd9d317bf53591fb2da6f3a53cc0c10a48c83fdcb1e717211; not yet published as a release asset, which a
reviewer asked for); the per-seed files are not kept. To reproduce from nothing: the `measure` command in the
README row, then `analyse`.

Gates and registered quantities, as printed:

```
G1 conservation, L = 64: PASS
G2 equal-time susceptibilities, L = 64: G_xx 1.0005, G_yy 1.0002, G_xy -0.0001, staggered 1.0001 1.0002 1.0002  ->  PASS
G3 lag zero, L = 64: C_QQ(0) / W(0) = 0.9984 ± 0.0009, C_JQ(0) / W(0) = 0.9920 ± 0.0115  ->  PASS
G4 cutoff, L = 64: new W (|k| <= 0.3) / published measured template (0.7) = 0.9983  ->  PASS
G1 conservation, L = 128: PASS
G2 equal-time susceptibilities, L = 128: G_xx 0.9999, G_yy 0.9999, G_xy -0.0000, staggered 1.0001 1.0001 0.9999  ->  PASS
G3 lag zero, L = 128: C_QQ(0) / W(0) = 0.9997 ± 0.0009, C_JQ(0) / W(0) = 1.0059 ± 0.0126  ->  PASS
G4 cutoff, L = 128: new W (|k| <= 0.3) / published measured template (0.7) = 0.9877  ->  PASS
D3 (box difference, <QQ> against W): 0.993 ± 0.026  ->  HOLDS
D2 (box difference, <JQ> against W): 0.816 ± 0.330  ->  UNDECIDED
S3, L = 128 (<QQ> against W): 1.0018 ± 0.0120  ->  HOLDS
S2, L = 128 (<JQ> against W): 0.981 ± 0.139  ->  UNDECIDED
S3, L = 64 (<QQ> against W): 1.0033 ± 0.0126  ->  HOLDS
S2, L = 64 (<JQ> against W): 0.956 ± 0.122  ->  UNDECIDED
Overall: no conclusion on the box difference
```

Amendment 1, as printed (the lines we stand on):

```
Amendment 1:
G5 cutoff on the difference template: A_old[dW] = 0.9952, cosine 0.9996  ->  PASS
E3 = A[dC_QQ - dW] (step 3): -0.007 ± 0.026  ->  ZERO
  bands, residual / band mean of dW: +0.000 ± 0.085, -0.019 ± 0.033, -0.005 ± 0.044, +0.350 ± 1.641; zero test T^2 = 2.44, p = 0.744
E2 = A[dC_JQ - dC_QQ] (step 2): -0.177 ± 0.328  ->  UNDECIDED
  bands, residual / band mean of dW: +0.005 ± 1.084, +0.064 ± 0.561, -0.340 ± 0.430, +8.100 ± 14.078; zero test T^2 = 7.78, p = 0.249
R_JJ on the new template (long-run kernels): 0.643 ± 0.268
E1 = A[dC_JJ - dC_JQ] (step 1, cross-run): -0.173 ± 0.424  ->  UNDECIDED
  check: E1 + E2 + E3 = -0.357, R_JJ - 1 = -0.357
single box L = 128: S3 - 1 = +0.0018 ± 0.0120 (ZERO), S2 - S3 = -0.021 ± 0.138 (UNDECIDED)
single box L = 64: S3 - 1 = +0.0033 ± 0.0126 (ZERO), S2 - S3 = -0.048 ± 0.124 (UNDECIDED)
Overall (Amendment 1): undecided: no exclusive localisation
```

### Reading

1. **Step (3), factorisation: holds.** E3 = -0.007 ± 0.026 reads ZERO, the single boxes read ZERO at ±0.012 and
   ±0.013, the band zero test does not reject (p = 0.74, an approximate diagnostic), and the same ratio on the
   earlier lags 16..63 is 1.003 ± 0.005 and 1.002 ± 0.008. In words: the registered template amplitude of
   `<QQ>` agrees with its Wick value within about 3% on the box difference (95% interval -3.2% to +1.9%). A
   band test with p = 0.74 means no structure was detected, not that none exists. This is a statement about the
   retained modes (|k| <= 0.3), this window and these two boxes. Two different comparisons, kept apart: (a) a
   connected four-point part fixed at the central size of the shortfall (-0.36) is excluded by about 29
   standard errors (the ± 0.026 is a 95% half-width with t = 2.131, so one standard error is 0.012); (b) the
   shortfall itself is uncertain (-0.357 ± 0.268), so what is left for the other steps, E1 + E2, is resolved
   only at about 2.8 standard errors.
2. **Step (2), the stress against its projection: undecided.** E2 = -0.177 ± 0.328. The single boxes give
   0.98 ± 0.14 and 0.96 ± 0.12 for `<JQ>` against `W`: no sign of a deficit in either box, but ±0.13 cannot
   establish agreement within 10% either.
3. **Step (1), the stress outside the projection: undecided.** E1 = -0.173 ± 0.424 (cross-run, with the
   existing long-run kernels). The three residuals add up exactly to the stress-tail result on the new template:
   -0.357 = R_JJ - 1, R_JJ = 0.643 ± 0.268.
4. **What is established about where the loss is.** Since E3 is zero to ±0.026, E1 + E2 = -0.350 ± 0.269. Write
   the stress as J = Q + R, with R the residual stress outside the projection. Then E2 = A[d C_RQ] (the mixed
   correlation of R with Q, symmetrised in time order) and E1 = A[d C_RQ + d C_RR]: steps (1) and (2) share the
   mixed correlation, so they are not independent places. The statement the data support is: the combined
   discrepancy, as far as it is established at all, is associated with correlations involving the residual stress
   R = J - Q. Neither its mixed correlation with Q nor its autocorrelation is individually resolved.
5. **Gates.** All pass. Lag zero: `<QQ>` / W = 0.9997 ± 0.0009 and 0.9984 ± 0.0009 (the L = 64 interval excludes 1: a 0.16% difference, inside the gate; that it is a 1 / N effect of the kind
   the amendment named is my interpretation, not something measured here), `<JQ>` / W = 1.006 ± 0.013 and
   0.992 ± 0.012: the static vertex is confirmed to 1.3%, sharper than the 2% of the measured-input test. The
   0.3 cutoff keeps 0.995 of the published difference template (cosine 0.9996).
6. **My prior, held against the result.** "S3 and D3 hold within 5%": right. "D2 half-width near 0.1": wrong by a
   factor of three. I took the stress as white noise with variance 0.25 N chi and counted the lags of the window
   as about twenty independent values; the realised error says about two. The registration's remark that D2 "may
   come out UNDECIDED" was the right caution for the wrong reason.

Reported, not tests (registered list), as printed:

```
Reported, not tests:
- L = 128, Delta_4 = C_QQ - W, bands 64..95, 96..127, 128..191, 192..256 (units 1e-6; W in brackets): +0.036 ± 0.154 [12.22], -0.022 ± 0.108 [6.39], +0.018 ± 0.131 [7.69], +0.033 ± 0.139 [1.28]
- L = 128, C_JQ - W, bands 64..95, 96..127, 128..191, 192..256 (units 1e-6; W in brackets): -0.811 ± 1.831 [12.22], +1.098 ± 2.021 [6.39], -0.249 ± 1.504 [7.69], +1.112 ± 1.650 [1.28]
- L = 128, <QQ> against W on lags 16..63: 1.0034 ± 0.0052
- L = 128, <JQ> against W on lags 16..63: 1.3271 ± 0.0374
- L = 128, ord part alone, <QQ> against its W: 1.0039 ± 0.0107
- L = 128, ord part alone, <JQ> against its W: 0.9819 ± 0.1591
- L = 128, stag part alone, <QQ> against its W: 1.0101 ± 0.0198
- L = 128, stag part alone, <JQ> against its W: 0.9790 ± 0.2796
- L = 128, stress xy, <QQ> against its W: 0.9973 ± 0.0233
- L = 128, stress xy, <JQ> against its W: 0.9309 ± 0.1647
- L = 128, stress n, <QQ> against its W: 1.0063 ± 0.0121
- L = 128, stress n, <JQ> against its W: 1.0301 ± 0.1955
- L = 128, <JQ> with the stress later: 1.015 ± 0.218
- L = 128, <JQ> with the Q later: 0.946 ± 0.144
- L = 128, cross correlation of Q_xy with Q_n in units of W (zero by symmetry): +0.0033 ± 0.0123
- L = 64, Delta_4 = C_QQ - W, bands 64..95, 96..127, 128..191, 192..256 (units 1e-6; W in brackets): +0.037 ± 0.154 [14.80], +0.078 ± 0.134 [1.17], +0.041 ± 0.166 [2.91], -0.015 ± 0.180 [1.14]
- L = 64, C_JQ - W, bands 64..95, 96..127, 128..191, 192..256 (units 1e-6; W in brackets): -0.798 ± 2.063 [14.80], +0.863 ± 2.107 [1.17], +1.400 ± 1.441 [2.91], -0.059 ± 1.165 [1.14]
- L = 64, <QQ> against W on lags 16..63: 1.0017 ± 0.0076
- L = 64, <JQ> against W on lags 16..63: 1.4259 ± 0.0798
- L = 64, ord part alone, <QQ> against its W: 0.9975 ± 0.0079
- L = 64, ord part alone, <JQ> against its W: 0.9777 ± 0.0776
- L = 64, stag part alone, <QQ> against its W: 1.0508 ± 0.0632
- L = 64, stag part alone, <JQ> against its W: 0.3411 ± 1.5938
- L = 64, stress xy, <QQ> against its W: 1.0083 ± 0.0129
- L = 64, stress xy, <JQ> against its W: 0.8865 ± 0.1210
- L = 64, stress n, <QQ> against its W: 0.9983 ± 0.0170
- L = 64, stress n, <JQ> against its W: 1.0246 ± 0.1740
- L = 64, <JQ> with the stress later: 0.935 ± 0.196
- L = 64, <JQ> with the Q later: 0.976 ± 0.186
- L = 64, cross correlation of Q_xy with Q_n in units of W (zero by symmetry): -0.0028 ± 0.0131
- long-run stress kernels (re-test) against the new W, box difference: R_JJ = 0.643 ± 0.268 (data error only)
Amendment 1, reported:
- L = 128, stress xy, lag zero: C_QQ / W = 1.0000 ± 0.0013, C_JQ / W = 1.0037 ± 0.0137; orthogonality residual Cov(J - Q, Q_part) / Var(Q_part): ordinary +0.0126, staggered -0.0080
- L = 128, stress n, lag zero: C_QQ / W = 0.9995 ± 0.0013, C_JQ / W = 1.0081 ± 0.0163; orthogonality residual Cov(J - Q, Q_part) / Var(Q_part): ordinary +0.0043, staggered +0.0145
- L = 128, antisymmetric part of <JQ> in time order, in units of W: +0.035 ± 0.122
- L = 128, pooled mean product in C_QQ, in units of W(0): 6.06e-07
- L = 64, stress xy, lag zero: C_QQ / W = 0.9993 ± 0.0010, C_JQ / W = 0.9930 ± 0.0133; orthogonality residual Cov(J - Q, Q_part) / Var(Q_part): ordinary -0.0032, staggered -0.0105
- L = 64, stress n, lag zero: C_QQ / W = 0.9975 ± 0.0012, C_JQ / W = 0.9910 ± 0.0146; orthogonality residual Cov(J - Q, Q_part) / Var(Q_part): ordinary -0.0047, staggered -0.0089
- L = 64, antisymmetric part of <JQ> in time order, in units of W: -0.020 ± 0.147
- L = 64, pooled mean product in C_QQ, in units of W(0): 4.64e-07
- box difference, antisymmetric part of <JQ> in time order, in units of dW: +0.207 ± 0.249
- without any mean subtraction: E3 = -0.007 ± 0.026, E2 = -0.177 ± 0.328
- with 8 groups: E3 = -0.007 ± 0.035, E2 = -0.177 ± 0.347
- with 32 groups: E3 = -0.007 ± 0.028, E2 = -0.177 ± 0.300
```

Controls on unregistered seeds (`controls`), as printed:

```
L = 64, seed 99170, 100000 ticks: W from origins every 4 ticks / every tick on lags 64..256 = 1.0000; largest difference 0.0002 of the largest value
L = 128, seed 99171, 100000 ticks: W from origins every 4 ticks / every tick on lags 64..256 = 1.0000; largest difference 0.0001 of the largest value
```

### An unregistered observation: the stress runs ahead of its projection at short lags

One registered "reported" line stands out: on lags 16..63, `<JQ>` against `W` is 1.33 ± 0.04 (L = 128) and
1.43 ± 0.08 (L = 64), while `<QQ>` against `W` is 1.00 there. I then looked closer. **Everything in this
subsection was computed after the registered result had been read and is exploratory** (`posthoc` command):

```
POST HOC (not registered): <JQ> - <QQ> by lag band, units 1e-6, 95% jackknife; and over the band mean of W
L = 128, lags 1..3: +24.87 ± 3.84   ratio to W +0.086 ± 0.013
L = 128, lags 4..7: +80.07 ± 2.84   ratio to W +0.427 ± 0.015
L = 128, lags 8..15: +72.44 ± 1.86   ratio to W +0.908 ± 0.023
L = 128, lags 16..31: +15.06 ± 1.98   ratio to W +0.443 ± 0.058
L = 128, lags 32..47: +3.77 ± 1.78   ratio to W +0.155 ± 0.073
L = 128, lags 48..63: +0.62 ± 1.66   ratio to W +0.037 ± 0.100
L = 128, lags 64..95: -0.85 ± 1.84   ratio to W -0.069 ± 0.151
L = 128, ord part alone, lags 16..63: (<JQ> - <QQ>) / its W = +0.127 ± 0.062
L = 128, stag part alone, lags 16..63: (<JQ> - <QQ>) / its W = +0.531 ± 0.058
L = 64, lags 1..3: +27.29 ± 3.74   ratio to W +0.086 ± 0.012
L = 64, lags 4..7: +95.52 ± 3.01   ratio to W +0.499 ± 0.016
L = 64, lags 8..15: +76.24 ± 2.27   ratio to W +1.036 ± 0.031
L = 64, lags 16..31: +13.23 ± 2.29   ratio to W +0.489 ± 0.084
L = 64, lags 32..47: +5.42 ± 1.83   ratio to W +0.271 ± 0.092
L = 64, lags 48..63: +2.70 ± 2.32   ratio to W +0.315 ± 0.271
L = 64, lags 64..95: -0.83 ± 2.10   ratio to W -0.056 ± 0.142
L = 64, ord part alone, lags 16..63: (<JQ> - <QQ>) / its W = +0.177 ± 0.077
L = 64, stag part alone, lags 16..63: (<JQ> - <QQ>) / its W = +0.730 ± 0.106
box difference of <JQ> - <QQ> on lags 16..63 (L = 128 minus L = 64): -0.64 ± 1.97
```

- `<JQ> - <QQ>` is the correlation of the part of the stress outside Q with Q. It is approximately zero at lag 0 (the
  orthogonality residuals above are about 1%), rises to roughly the size of `W` itself around lags 8..15, and no
  residual is resolved in the 64..95 band, where the registered window starts.
- The fractional excess is larger relative to the staggered template (0.53 and 0.73 of that part's W on lags
  16..63, against 0.13 and 0.18 for the ordinary part). These are fractions of each part's own template; the
  unnormalised contributions of the two parts were not printed, so this is not an absolute attribution.
- On lags 16..63 no difference between the boxes is resolved (-0.6 ± 2.0 x 10^-6); at lags 4..7 the small box is
  about 19% higher.
- A transient of this kind is a candidate explanation, no more, for what the earlier single-box stress kernels
  showed ("1.09 to 1.24 of their own template, not transient-free"). It would not by itself explain a deficit of
  the box difference on lags 64..256.
- Not claimed: a mechanism. A candidate worth testing is a time-dependent (non-static) coupling of the stress to
  pairs of staggered modes. That needs its own registered test.

### Limits

- Retained modes only (|k| <= 0.3); two boxes; one density; the window 64..256.
- E1 uses the stress kernels of the earlier long runs (different seeds); its error is theirs.
- The band test is approximate (Hotelling with a jackknife covariance from 16 groups per box).
- The manifest was recorded at analysis time; it identifies the analysed files, not how they were produced.
- No synthetic case for a correction common to both boxes. The single-box lines cover it in the data: both read
  ZERO for step (3).

### Next

- **Decide step (2) against step (1).** E2 needs a half-width near 0.1, about eleven times the ticks of this
  run at L = 128 (7 x 10^8 ticks, about 9 hours on these 4 cores). ChatGPT's result review points out that even
  ±0.10 would not read DEFICIT at the present central value (-0.18); that needs about eighteen times. So first a
  variance-reduction pilot on unregistered seeds (covariance-weighted lag estimator, best split of ticks between
  the boxes, cutoff 0.2 as a secondary reading, control variates), then a registered extension with fresh seeds.
  Measuring the correlations of R = J - Q directly (C_RQ and C_RR) is the cleaner target.
- **The short-lag transient** as its own registered question: is the stress's coupling to staggered pairs
  time dependent, and does it carry a box-dependent tail past lag 64?

### Result reviews (added about 21:25 ET)

- ChatGPT (`docs/reviews/REVIEW_TailFourpointResult_PR60_ChatGPT_2026-12-13.md`): 0 P0, 2 P1 (headline said more
  than the data about factorisation; steps 1 and 2 share the mixed correlation), 4 P2. All wording findings are
  applied above; the release asset (P2-04) is open. No number changed.
- Grok (`docs/reviews/REVIEW_TailFourpointResult_PR60_Grok_2026-12-13.md`): ran the two test modules (13 passed),
  found the numbers equal to the JSON, no P0. Its one P1 (that "more than twenty standard errors" should be
  "more than thirteen") divides by the 95% half-width instead of the standard error; item 1 now states both.
