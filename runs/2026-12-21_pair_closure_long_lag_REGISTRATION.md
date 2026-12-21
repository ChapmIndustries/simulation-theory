# CD-v1 late shear memory | REGISTRATION (frozen) | 2026-12-21

Frozen 2026-12-21 2:30 PM ET before any registered run. v1 was the draft
(`runs/2026-12-21_pair_closure_long_lag_REGISTRATION_DRAFT.md`, ChatGPT, base 7c14ad0).
Reviews: Grok FREEZE (recomputed the target and long-lag table, three
killed mutants); Gemini FREEZE WITH EDITS, all three wording edits made
below. The decision rule, target, margin, seeds and code are unchanged.
All 749 tracked blobs searched with git grep -anF 'CD-v1/' at base.
Only brief DB mentions it. No CC result file there. Design was
informed by deterministic theory and the registered 2026-12-21 CC test,
which confirmed the degree-two calculation over lags 0..64; the 0.000150
margin was set as about 30% of the predicted drop without fitting to
simulation noise. Smoke offsets are excluded.

## One question

At d = 1/4 in periodic 64 x 64 FHP-I, does the degree-two model
predict the drop in shear memory from lags 65..96 to 161..256
within 0.000150 in integrated viscosity units?

## Frozen prediction

D(c) = sum(c[65..96]) - sum(c[161..256])/3, inclusive.
Use float64 prediction(64, 256) in experiments/fhp_pair_closure_long_lag.py,
which calls the CC recursion. First term 0.000947691997812, scaled
second term 0.000445416490360. Use target +0.000502275507452.
No Boltzmann (uncorrelated-collision baseline) subtraction is applied.
Both lag windows follow the earlier CC test (lags 0..64) so there is
no overlap. The first covers
the early late-time rise and fall, the broader reference averages
later oscillations. Equal total weights cancel any constant sector
offset exactly in expectation. A total through 256 could pass on
early memory alone. One contrast can still hide shape errors.

The absolute margin is about 30% of this drop. A flat kernel and
a half-strength drop both lie outside it. This is a practical
accuracy requirement, independent of simulation errors. There is
no fitted parameter or known truncation bound.

## Sampling and estimation

ASCII CD-v1/ plus four decimal digits. Offsets 0000..4095 each
4,000,000 updates. Smoke only 9000 and 9001 each 100,000 updates.
Require 4098 distinct gk.key_for(seed, "run") keys. From
fhp_obs.rng_for(seed, 64, "-", "stress") use sample with six
independent 64 x 64 Bernoulli(1/4) fields in channel order.
Keep random sectors. No repairs, burn-in or mean subtraction.

Use fhp_tail_box.acf_sums with the bit-packed SplitMix64 physics
kernel under the fair-bit assumption. From pre-collision stresses
0..T use all T+1-t within-seed products per lag t = 0..256.
Use kernels_from_sums for xy and (xx-yy)/2 with denominator
4096 times chi = 4096 times 9/16 after averaging products.
Average normalized curves equally within seed to give c_i.
Retain both curves per offset, component means, mean error and
interval. Archive stdout with the run record.

## Single joint decision

Require exit zero, complete ordered IDs and lengths, two finite
float64 curves of 257 entries per seed, and exact endpoint mass
and both axial momentum totals conserved per seed. For each
component separately require the seed mean at each t = 0,1,2
within 0.001 inclusive of (175/256)^t / 4. Any failure, invalid
output or timeout gives INCONCLUSIVE. Report available intervals
as diagnostic only on gate failure. No interim looks or replacements.

For independent seed errors D(c_i) minus target take mean m and
h = 1.97 times sample SD (ddof 1) / 64. This rounds up the
two-sided 95% Student critical value at 4095 df. Coverage is
approximate for nonnormal seed errors. Both windows and stresses
enter a single paired endpoint. No other votes.

- CONFIRM if |m| + h <= 0.000150.
- REFUTE if |m| - h > 0.000150.
- INCONCLUSIVE otherwise.

A refutation rejects this quantitative prediction. Because published
FHP-I viscosity measurements at density 1/4 disagree with each other,
this test only checks our own simulator against our own degree-two
calculation in this 64 x 64 box. Neither outcome resolves box scaling,
the infinite-volume limit, or shear-wave viscosity.

## Execution and cap

Linux, Python 3.11+, NumPy, GCC and four dedicated AVX-512 cores.
From repo root in a clean shell use a four-core allocation including
all children. Run smoke first and require SMOKE with two records.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
    timeout -k 10s 120s python experiments/fhp_pair_closure_long_lag.py --smoke > cd-smoke.json

Once after freeze only, with a fresh output path, record commit,
compiler, exit status, wall and user+system times.

    time timeout -k 10s 6800s python experiments/fhp_pair_closure_long_lag.py --registered > cd-v1.json

Including smoke and kill grace, at most 4 x 6940 = 27,760 CPU s.
At 800,000 updates per worker second, below the native rate in
fhp_tail_box, 16.384 billion updates take 5120 wall seconds before
overhead. For planning only, a Gaussian broad-window approximation
with integrated two-sided covariance 1.4 and independent stresses
gives h about 1.97 x 1.4 x sqrt((32 + 96/9)/(2 x 16.384e9))
= 0.000100. Sector variation and lag covariance can change this.
Use only the observed seed SD for inference. No extension.
