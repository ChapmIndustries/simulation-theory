# BD Q2 v1 | Residual stress | 2026-12-20

Prospective pilot against 99d7303. Push this plan, runner and tests before
measurement. Does stress outside the retained slow modes track those modes
in either time order or itself? Which terms show a box-size difference?

## Run

From the repository root with Python 3.12, NumPy and a C99 compiler for
the existing four-point and burn kernels, run the tests first.

    PYTHONPATH=src python -m pytest -q tests/test_fhp_residual_stress.py
    PYTHONPATH=src python experiments/fhp_residual_stress.py --pilot

Use one idle four-core host. Budget about one hour based on the December 13
run with the same 128 million measured ticks. Finish the fixed sample even
if slower. Record commit, compiler, Python, NumPy and elapsed time. No
interim scoring. Resume interruptions with the same command and build.
Keep the versioned .raw directory. Each atomic checkpoint stores ordered
sums and a digest bound to the seed. Stop on corruption. Publish
runs/2026-12-20_fhp_residual_stress_pilot.json and retain checkpoints.
The separate --smoke domain uses two seeds per width, burn 16 and T=320.

## Inputs and estimates

Periodic FHP-I, density 1/4. For each L in 64,128 and i=0..255 take the
32 SHA-256 bytes of ASCII BD-Q2-v1/pilot/L/i with unpadded decimal
substitutions. Use measure_seed from fhp_tail_fourpoint.py, passing the
little-endian integer. Start at equilibrium_zero, burn 4000 ticks with
key label burn, measure T=250000 updates with meas4. These are the
four-point simulation dynamics. No ledger ruleset changes.

Use coefficients(L) for both xy and normal stress J and static Gaussian
projection Q including ordinary and staggered modes through |k|=0.3.
R=J-Q. For every integer k=64..256 report QQ, QR, RQ, RR and JJ.
AB means A later by k ticks. Pool all within-seed products over T+1-k
origins per seed, subtract the product of pooled full-series means
(T+1 observations per seed), average the two components and divide by
L^2 times chi, chi=0.5625. Contract JJ directly. Report each box and
128 minus 64 in these units, plus equal-weight means over all 193 lags.

Use 16 consecutive groups of 16 seeds per width. Delete the same group
index in both independent boxes together and recompute everything,
including centering and window means. Report jackknife SE for each entry,
sqrt(15/16 times the summed squared deviations of the 16 replicates
from their mean). Pointwise approximate 95% half-width is 2.131 times SE.
Lag plots are descriptive. Never treat origins or lags as independent.

## Decisions

FAIL for invalid counts, nonfinite data, failed final mass or momentum,
or absolute QQ+QR+RQ+RR-JJ above 1e-10 anywhere including replicates
and differences. Publish the first mismatch and check time order and
scaling before interpretation. Missing data leave the run incomplete.

With gates clear the measurement is valid. PASS for a detected residual
signal if any of the three signed window means QR, RQ, RR on 128 minus 64
has absolute value strictly above 3 SE with positive SE. List all such
terms with signs. This conservative pilot screen uses three two-sided
comparisons (approximate t with 15 df). Otherwise INCONCLUSIVE.
Cancellation across lags and large RR noise can hide effects. Closure
alone establishes neither absence of memory nor a viscosity mechanism.
