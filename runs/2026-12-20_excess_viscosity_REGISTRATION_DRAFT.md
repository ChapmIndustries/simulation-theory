# CC-v1 excess viscosity | DRAFT | 2026-12-20

Base 8b68b25. Freeze the reviewed files before running. Historical
summaries informed the design. No registered trajectories were run
in preparing this draft.

## One question

Does the degree-two collision model predict both the early buildup
and the 64-tick total of excess equilibrium shear memory in FHP-I at
d = 1/4 within about 10% of its predicted corrections?

## Frozen prediction

Follow docs/research/excess_viscosity_v0.1.md. For K = 16, 64 define
E_K = sum over t = 3..K inclusive of c(t) - (175/256)^t / 4.
Use the full double-precision recursion in prediction().

| K | Pair E_K | Allowed absolute error |
|---:|---:|---:|
| 16 | +0.020102148033645 | 0.002 |
| 64 | +0.032737627517163 | 0.003 |

These margins define practical accuracy. Theory has no Monte Carlo
error and no known truncation bound. The second checkpoint corresponds
to a predicted running viscosity of 0.697861084293 with exact first
three lags. A single total could hide a timing error.

## Sampling and estimation

Periodic L = 128. Use ASCII CC-v1/ followed by four zero-padded decimal
digits. Registered offsets 0000..0511 inclusive, 2,000,000 updates each.
Smoke only 9000 and 9001, 100,000 updates each. Grepping all 724 pinned
blobs for -v1/ found CC-v1/ only in this brief's instructions. Check
all 514 derived run keys for uniqueness before simulation.

Use fhp_obs.rng_for(seed,128,"-","stress") and sample six independent
Bernoulli fields. Start immediately in the stationary product ensemble.
Keep random mass, momentum and staggered sectors, including their
finite-box stress offsets, as in the model. This differs from the older
repaired zero-momentum runs. Do not extrapolate this sum to infinite
time. Use fhp_tail_box.acf_sums with gk.key_for(seed,"run") and the
bit-packed SplitMix64 kernel. This tests the physics kernel under the
fair-bit assumption, without claiming ledger identity.

From pre-collision stresses at ticks 0..T use all T+1-t within-run
pairs, no mean removal. Divide by L² times chi = 9/16, average xy and
half-normal-difference autocorrelations equally within each seed.
Retain both curves and report the tickwise mean, Boltzmann baseline,
residual, pair curve and sum through 64 minus 1/8. Only E_K is tested.

## Single joint decision

Require complete ordered records, finite kernels and conserved final
mass and momentum in every run. For each stress separately require
the across-seed means at t = 0,1,2 each within 0.001 inclusive of the
Boltzmann curve. These lags precede pair return. Any failure, timeout
or invalid output is INCONCLUSIVE. No replacement seeds or early looks.

Subtract the pair prediction within seed for each checkpoint. Use the
512 independent seed errors, never ticks or stress components as
replicates. For each mean error m use half-width h = 2.26 s / sqrt(512)
with sample SD s (511 df). This rounds up the two-sided 97.5% Student
critical value for Bonferroni joint coverage of at least 95% under the
t model, approximate for independent nonnormal seed means.

- CONFIRM if both |m| + h <= their margins. The model recovers both
  cumulative effects at this resolution. Other mechanisms may agree.
- REFUTE if either |m| - h > its margin. This closure misses at least
  one target. Pair returns may still contribute.
- INCONCLUSIVE otherwise, including boundary overlap. No accuracy
  conclusion follows. Report both intervals even on a failed lag gate
  if complete valid records exist.

No separate decisions on individual lags, component differences,
the ablation, the long-wave 5.9%, late tails or box scaling.

## Execution and cap

Linux, four dedicated cores, Python 3.11+, NumPy, C99 compiler. From
repository root with a clean environment run smoke first.

    PYTHONPATH=src python experiments/fhp_excess_viscosity.py --smoke

After registration only, on a four-core allocation with GNU timeout
and a fresh output path, run once.

    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src timeout -k 10s 6400s python experiments/fhp_excess_viscosity.py --registered > cc-v1.json

Keep stdout JSON, exit status, source revision and CPU timing. Require
exit zero. Four workers include their synchronous C children in the
allocation. Cap including kill grace is 4 x 6410 = 25,640 CPU seconds.
1.024 billion ticks at a planning rate of 50,000 ticks per worker
second take 20,480 CPU seconds or 85.3 minutes on four cores before
overhead. This rate is 1/20 of the L = 128 native rate reported in
fhp_tail_box.py. Actual throughput is machine dependent. The bound
requires the four-core allocation and external timeout above.
