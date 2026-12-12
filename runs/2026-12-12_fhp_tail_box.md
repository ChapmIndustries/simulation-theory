# The long-time tail of the stress correlation, looked for in two small boxes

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

## A by-product of the derivation (no data needed)

Checking the finite-box sum against the infinite-box value showed that the approach to A / t is slow for a known
reason: the product of a shear mode and a sound mode, which the continuum estimate drops as "oscillating", leaves
a correction of relative size about -0.75 nu / (c_s^2 t), that is -11% at lag 48 and -4% at lag 128. So even in an
infinite box c(t) is A / t - B / t^2 with B about 0.004 at these lags. The test in
`tests/test_fhp_tail_box.py` pins the sum against the reviewed continuum values with this correction named.
