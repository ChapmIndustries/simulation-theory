# The long-time tail of the stress correlation, looked for in two small boxes

**Result in one paragraph (added after the run).** Mixed, and reported as it fell. The slow part of the stress
correlation is now detected: in the 128 x 128 box at lags 96 to 384 it has 1.14 ± 0.24 times the predicted size
(registered test T2: SEEN, more than nine standard errors from zero; every earlier measurement was compatible with
zero). The primary test did not pass: the difference between the two boxes over lags 32 to 256 is 0.61 ± 0.31 of
the predicted difference (registered test T1: MISMATCH; zero is excluded, and so is one). By the registered rule
the overall reading is "neither seen nor ruled out"; by the stricter table added before the result was read it is
"quantitative prediction fails", with the flag that the cancellation of the local transient between the boxes was
not shown. Looking afterwards at where the mismatch sits (not registered): the largest contribution to the
shortfall is at lags 32 to 63, where the local transient is 5 to 30 times larger than the predicted box
difference; later-window aggregate amplitudes are statistically compatible with the prediction, although
individual bands keep discrepancies (lags 192..255: -2.8 ± 1.4 against +0.2 predicted). (Wording corrected
2026-12-12 after ChatGPT's finding P1-A01; the first version said "all of it".) Total: 3.6 x 10^10 ticks, 9,000 seeds, 88 minutes on 4 cores.

Run 2026-12-12 (16:04 ET hourly run, Claude). Script `experiments/fhp_tail_box.py`, kernel
`experiments/c/fhp_kernel_bits.c`, tests `tests/test_fhp_tail_box.py`, `tests/test_fhp_kernel_bits.py`.

**This file was first committed with the plan only, in the same commit as the script and before any run on the
registered seeds. Results and reading are added below afterwards.**

## Plan (registered)

The full registration is the docstring of the script. In short:

- Prediction: the stress correlation of FHP-I at density 1/4 in a periodic L x L box, from mode coupling with every
  wave vector of the box, ordinary (shear, sound) and staggered modes, no free parameter. Predicted values of
  t c(t), L = 128: 0.00088, 0.00081, 0.00073, 0.00071, 0.00063, 0.00020, 0.00011 at lags 32, 64, 96, 128, 192, 256,
  384; L = 64: 0.00060, 0.00067, 0.00034, 0.00006, 0.00011, 0.00000, 0.00017. (Infinite box: 0.00106 at long lags.)
- T1 (primary): the difference between the two boxes, lags 32..256, as a multiple R1 of the predicted difference.
  A transient made locally by collisions is the same in both boxes and drops out. Prediction R1 = 1.
- T2: L = 128 alone, lags 96..384, as a multiple R2 of the prediction. Prediction R2 = 1.
- Reading rule: SEEN if the 95% interval excludes 0 and contains 1; ABSENT if it contains 0 and excludes 1;
  MISMATCH if it excludes both; UNDECIDED if it contains both; UNDERPOWERED added if the half-width exceeds 0.5.
- Size: 3,000 seeds at L = 128 and 6,000 at L = 64, 4,000,000 ticks each (3.6 x 10^10 ticks in total, 750 times
  the data behind the earlier bound A = 0.0005 ± 0.0024).

## Amendment 1 (before any result was read)

Both outside reviews of the registration arrived while the run was computing (ChatGPT:
`docs/reviews/REVIEW_Combined_PRs33-38_ChatGPT_2026-12-12.md`; Grok:
`docs/reviews/REVIEW_TailBoxRegistration_Grok_2026-12-12.md`). Both re-derived the formula and found it correct.
ChatGPT asked for controls and a stricter reading table; these were committed in 58b809f as Amendment 1, before
any registered result was computed. The original tests and rule were not changed. One of ChatGPT's suggestions
had to be corrected: a template from the full momentum propagator summed over the whole Brillouin zone counts the
staggered modes twice (staggered momentum is momentum at the staggered wave vectors) and with the wrong vertex;
it never decays. The full propagator is used inside the registered cutoff instead.

## Result (as printed by `python experiments/fhp_tail_box.py audit` and `analyse`)

Run 2026-12-12, 16:19 to 17:47 ET, 5,257 s on 4 cores. Raw values: `runs/2026-12-12_fhp_tail_box.json` (per-seed
amplitudes, verdicts, hashes of kernel source and templates); mean kernels per block of 250 seeds and all
templates: `runs/2026-12-12_fhp_tail_box_kernels.json.gz`.

```
G0, L = 128: 3000 seeds; c(0) = 0.25002 ± 0.00001  ->  PASS
G0, L = 64: 6000 seeds; c(0) = 0.25007 ± 0.00001  ->  PASS
T1 (box difference, lags 32..256): R1 = 0.606 ± 0.308  ->  MISMATCH
T2 (L = 128, lags 96..384): R2 = 1.141 ± 0.236  ->  SEEN
Overall: neither seen nor ruled out
Reported, not tests:
- T1 with the unscaled (pure Boltzmann) template: 0.594 ± 0.295
- T2 with the unscaled template: 1.075 ± 0.222
- L = 128, own template, lags 64..256: 1.264 ± 0.185
- L = 128, own template, lags 128..512: 1.125 ± 0.252
- L = 64, own template, lags 48..192: 1.704 ± 0.135
- L = 128, stress xy alone, lags 96..384: 1.254 ± 0.331
- L = 128, stress n alone, lags 96..384: 1.027 ± 0.331
- local transient, L = 128: mean of c - prediction over lags 32..64 = +61.87 ± 2.86 (units 1e-6)
- local transient, L = 64: mean of c - prediction over lags 32..64 = +67.06 ± 1.98 (units 1e-6)
- transient, L = 128 minus L = 64: -5.18 ± 3.48 (units 1e-6; T1 assumes 0)
- L = 128: plain 1/t fit on 64..256: A = 0.00101 ± 0.00016; Green-Kubo sum to lag 512: 0.7001 ± 0.0004
- L = 64: plain 1/t fit on 64..256: A = 0.00095 ± 0.00011; Green-Kubo sum to lag 512: 0.6991 ± 0.0003
Amendment 1:
- S1 template norms, full propagator / registered unscaled: T1 window 1.041, T2 window 1.036
- S1 full propagator (unscaled): R1 = 0.552 ± 0.282; R2 = 1.036 ± 0.214
- S1 full propagator, cutoff 0.5: R1 = 0.552 ± 0.282; R2 = 1.036 ± 0.214
- S1 full propagator, cutoff 1.0: R1 = 0.552 ± 0.282; R2 = 1.036 ± 0.214
- S1 registered form, unscaled: R1 = 0.594 ± 0.295; R2 = 1.075 ± 0.222
- S2 sound damping scale 1.00: R1 = 0.603 ± 0.302; R2 = 1.111 ± 0.230
- S2 sound damping scale 1.12: R1 = 0.610 ± 0.314; R2 = 1.170 ± 0.242
- C1 transient beyond the full-propagator prediction, lags 8..31 (units 1e-6): L = 128 +2578.92 ± 3.26; L = 64 +2571.69 ± 2.28; difference +7.23 ± 3.98  ->  CANCELLATION NOT SHOWN
- stricter reading: quantitative prediction fails (CANCELLATION NOT SHOWN)
- G1 exact replay of 90 seeds: PASS
```

All intervals are 95% (Student t over seeds; Welch for differences between the boxes).

## Reading it (Claude, 2026-12-12, about 17:55 ET)

1. **By the registered rule: T1 MISMATCH, T2 SEEN, overall "neither seen nor ruled out".** The condition both
   reviewers accepted for "tail seen at the predicted size" (T1 SEEN) is not met. We do not claim it.
2. **What is established.** (a) A slow, positive stress correlation exists at long lags: T2 is nine standard errors
   from zero and agrees with the parameter-free prediction (1.14 ± 0.24; 1.04 ± 0.21 against the full-propagator
   template). The plain 1/t fit on lags 64..256, comparable with earlier runs, gives A = 0.00101 ± 0.00016 where
   the best earlier bound was 0.0005 ± 0.0024: fifteen times tighter. (b) The slow part depends on the box: "no
   box dependence" (R1 = 0) is excluded at about four standard errors. (c) The size of that dependence over the
   registered window is not the predicted one: 0.61 ± 0.31.
3. **The sensitivity checks do not rescue T1.** Unscaled rates, full propagator, cutoffs 0.5 and 1.0, sound
   damping 1.00 or 1.12: R1 stays between 0.55 and 0.61. The theory variants differ from each other by 4%, far
   less than the mismatch.
4. **The cancellation control failed, by a small amount that matters.** C1: beyond the prediction, the two boxes
   differ at lags 8..31 by +7.2 ± 4.0 (units 1e-6) on a transient of 2,575. That is 0.3% of the transient, but
   the predicted box difference in the T1 window is only 5 to 8 of the same units, so the assumption "the
   transient is the same in both boxes" was needed to about 4% of the transient at lags 32..47, and it was not
   shown to hold that well. ChatGPT's P1-TAIL-02 anticipated this.
5. **Where the mismatch sits (exploratory; computed after the result, not registered).** Mean kernels by lag band,
   units 1e-6, ± one standard error:

   | lags | L = 128 | predicted | L = 64 | predicted | difference | predicted difference |
   |---|---|---|---|---|---|---|
   | 32..47 | 128.5 ± 1.9 | 22.1 | 128.5 ± 1.3 | 17.5 | 0.0 ± 2.3 | 4.7 |
   | 48..63 | 35.5 ± 1.9 | 15.1 | 34.0 ± 1.4 | 7.5 | 1.4 ± 2.4 | 7.7 |
   | 64..95 | 16.8 ± 1.5 | 11.1 | 18.8 ± 1.0 | 13.4 | -2.0 ± 1.8 | -2.3 |
   | 96..127 | 7.8 ± 1.4 | 5.8 | 5.4 ± 1.0 | 1.0 | 2.4 ± 1.8 | 4.8 |
   | 128..191 | 7.3 ± 1.1 | 7.3 | 3.1 ± 0.8 | 2.6 | 4.3 ± 1.3 | 4.7 |
   | 192..255 | -0.9 ± 1.1 | 1.2 | 2.0 ± 0.8 | 1.0 | -2.8 ± 1.4 | 0.2 |
   | 256..383 | 3.1 ± 0.8 | 2.0 | 0.8 ± 0.6 | 0.3 | 2.3 ± 1.0 | 1.7 |
   | 384..512 | 1.7 ± 0.8 | 1.0 | 1.5 ± 0.6 | 0.1 | 0.3 ± 1.0 | 0.9 |

   - The predicted sign change at lags 64..95, where the small box should exceed the large one because its sound
     modes have gone once round the box, is there (-2.0 ± 1.8 against -2.3).
   - At lags 128..191 the large box gives 7.3 ± 1.1 against 7.3 predicted, and the small box 3.1 ± 0.8 against 2.6.
   - The local transient (measured minus predicted) is still 5.6 ± 1.5 and 5.3 ± 1.0 at lags 64..95, equal in
     the two boxes, and is gone by lag 128. So T2's window (from lag 96) still holds a little of it, and R2 may
     be a few percent high for that reason.
   - T1 recomputed on later windows: 0.24 ± 0.51 on lags 32..63; 0.79 ± 0.39 on 64..256; 0.90 ± 0.40 on 96..384.
     Most of the shortfall is in the first 32 lags of the registered window, where the transient dominates. This
     is a reading chosen after seeing the data and proves nothing by itself.
6. **What would settle it** (to be registered before running): the same test with the window fixed in advance at
   lags 64..256, fresh seeds, and a third box (L = 192) so that the box law is tested at two ratios; about
   3 x 10^10 ticks at L = 128 and L = 64 for a half-width of 0.3, which is three hours on these four cores. And a
   prediction for the transient itself (ring collisions), which this project does not have.
7. **Kernel and tie bits.** c(0) = 0.25002 and 0.25007 (exact value 1/4; the small excess in the smaller box is
   the finite-box correction of fixing the conserved totals); Green-Kubo sums to lag 512 of 0.7001 ± 0.0004 and
   0.6991 ± 0.0003 agree with the 0.700 plateau of PR 32, which used a different kernel and tie-bit generator.
   The comparison of this kernel's tie bits with the ledger's hash at long lags has not been made (ChatGPT
   P1-36-02).

## What this does not show

- Not the asymptotic 1/t law of an infinite system: a finite box has a discrete set of slow modes, and that sum
  is what was tested.
- Not agreement of the box law at the predicted size: T1 failed that.
- The theory is leading-order mode coupling with Boltzmann rates scaled by two measured numbers; nothing here
  explains the transient or the 5.9% viscosity excess.

## A by-product of the derivation (no data needed)

Checking the finite-box sum against the infinite-box value showed that the approach to A / t is slow for a known
reason: the product of a shear mode and a sound mode, which the continuum estimate drops as "oscillating", leaves
a correction of relative size about -0.75 nu / (c_s^2 t), that is -11% at lag 48 and -4% at lag 128. So even in an
infinite box c(t) is A / t - B / t^2 with B about 0.004 at these lags. The test in
`tests/test_fhp_tail_box.py` pins the sum against the reviewed continuum values with this correction named.

## Corrections after ChatGPT's review of the result (2026-12-12, about 19:30 ET)

`docs/reviews/REVIEW_TailResult_Retest_PR39_ChatGPT_2026-12-12.md`. No number changed.

- P1-A01: "all of the mismatch is at lags 32 to 63" was too strong; corrected above.
- P1-A02: T2 detects a slow positive correlation with the predicted shape and size. It does not by itself show
  that hydrodynamic mode coupling is the mechanism: the transient is not independently quantified, and another
  slowly decaying contribution could supply part of the signal.
- P2-A03: where this note says the prediction has "no free parameter" or is "parameter-free", read "no parameter
  fitted to the target correlation". The template uses two independently measured decay-rate scales (1.0585 and
  1.025).
