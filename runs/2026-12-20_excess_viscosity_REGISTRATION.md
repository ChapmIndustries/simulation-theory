# CC-v1 excess viscosity | REGISTRATION (FROZEN) | 2026-12-21

Frozen 2026-12-21 ~2:30 AM ET from the draft (base 8b68b25, landed in
d4332a3) after two reviews, both FREEZE WITH EDITS: Grok (brief CH; 3
rewrites, independent recomputation exact, 5 mutants in
tests/test_fhp_excess_viscosity_grok.py) and Gemini
(REVIEW_ExcessViscosity_Registration_Gemini_2026-12-20 in Drive
04_Research_Notes; 8 rewrites, applied where they match the code; where
prose and code differ, the code at this commit governs). The code and
tests are unchanged from d4332a3 apart from the added mutant tests.
Historical summaries informed the design. No registered trajectories
were run before this file was pushed. Smoke (seeds 9000, 9001) was run.

## One question

Does the degree-two collision model predict both the early buildup
and the 64-tick total of excess equilibrium shear memory in FHP-I at
d = 1/4 within absolute margins 0.002 (K = 16) and 0.003 (K = 64), which are
approximately 10% of the respective predicted excesses E_K?

## Frozen prediction

For K = 16, 64 define E_K = sum over t = 3..K inclusive of
[c(t) - (175/256)^t / 4], where c(t) is the measured, equally averaged
shear autocorrelation defined under Sampling and estimation. The
predicted value E_K^pair uses c(t) from
experiments/fhp_excess_viscosity.py:prediction() in IEEE 754 float64,
the degree-two recursion of docs/research/excess_viscosity_v0.1.md.

| K | Pair E_K | Allowed absolute error |
|---:|---:|---:|
| 16 | +0.020102148033645 | 0.002 |
| 64 | +0.032737627517163 | 0.003 |

The registration uses absolute margins 0.002 and 0.003; these are
design choices near 10% of each predicted excess, not Monte Carlo error
bars from the recursion, and not a power calculation. Theory has no
Monte Carlo error and no known truncation bound. The second checkpoint corresponds
to a predicted running viscosity of 0.697861084293 with exact first
three lags. A single total could hide a timing error.

## Sampling and estimation

Periodic L = 128. Use ASCII CC-v1/ followed by four zero-padded decimal
digits. Registered offsets 0000..0511 inclusive, 2,000,000 updates each.
Smoke only 9000 and 9001, 100,000 updates each. Grepping all 724 pinned
blobs for -v1/ found CC-v1/ only in this brief's instructions. Check
all 514 derived run keys for uniqueness before simulation.

Use fhp_obs.rng_for(seed, 128, "-", "stress") and fhp_obs.sample to draw
six independent Bernoulli(p = 1/4) occupation bits per site, one full
128 x 128 field per channel in channel order 0..5. Start immediately in the stationary product ensemble.
Keep random mass, momentum and staggered sectors, including their
finite-box stress offsets, as in the model. This differs from the older
repaired zero-momentum runs. Do not extrapolate this sum to infinite
time. Use fhp_tail_box.acf_sums with gk.key_for(seed,"run") and the
bit-packed SplitMix64 kernel. This tests the physics kernel under the
fair-bit assumption, without claiming ledger identity.

From pre-collision total stresses at ticks 0..T (T = 2,000,000
registered, 100,000 smoke) use all T+1-t within-run pairs at each lag
t = 0..64, no mean removal, exactly as fhp_tail_box.kernels_from_sums
computes them: c_xy for J_xy and c_n for (J_xx - J_yy)/2, normalised by
L² times chi = 9/16. Average the two normalised curves with weight 1/2
each within each seed.
Retain both curves and report the tickwise mean, Boltzmann baseline,
residual, pair curve and sum through 64 minus 1/8. Only E_K is tested.

## Single joint decision

Require (a) all 512 records for offsets 0000..0511 in ascending order,
each with finite float64 values at every lag 0..64 for both stresses,
and (b) exact integer equality of total mass and of both momentum
components between tick 0 and tick T in every run. For each stress separately require
the across-seed point means at t = 0,1,2 each satisfy
|mean - b(t)| <= 0.001 (no interval). These lags precede pair return. Any failure, timeout
or invalid output is INCONCLUSIVE. No replacement seeds or early looks.

Subtract the pair prediction within seed for each checkpoint. Use the
512 independent seed errors, never ticks or stress components as
replicates. For seed i and K in {16, 64} the seed error is
e_iK = E_iK - E_K^pair. For each mean error m_K use half-width
h_K = 2.26 s_K / sqrt(512) with sample SD s_K (ddof = 1, 511 df). This rounds up the two-sided 97.5% Student
critical value for Bonferroni joint coverage of at least 95% under the
t model, approximate for independent nonnormal seed means.

- CONFIRM if both |m| + h <= their margins. The model recovers both
  cumulative effects at this resolution. Other mechanisms may agree.
- REFUTE if either |m| - h > its margin. This closure misses at least
  one target. Pair returns may still contribute.
- INCONCLUSIVE otherwise, including boundary overlap. No accuracy
  conclusion follows. If a lag gate fails while complete valid records
  exist, the verdict is INCONCLUSIVE and both intervals m_K +/- h_K are
  still reported as diagnostics only.

No separate decisions on individual lags, component differences,
the ablation, the long-wave 5.9%, late tails or box scaling.

## Execution and cap

Linux, four dedicated cores, Python 3.11+, NumPy, C99 compiler. From
repository root with a clean environment run smoke first.

    PYTHONPATH=src python experiments/fhp_excess_viscosity.py --smoke

After registration only, on a four-core allocation with GNU timeout
and a fresh output path, run once.

    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=src timeout -k 10s 6400s python experiments/fhp_excess_viscosity.py --registered > cc-v1.json

Redirect stdout to cc-v1.json; record in the run note the exit status,
git rev-parse HEAD, wall-clock time and user+system CPU time (bash
`time`). Require exit zero. Four workers include their synchronous C children in the
allocation. Cap including kill grace is 4 x 6410 = 25,640 CPU seconds.
1.024 billion ticks at a planning rate of 50,000 ticks per worker
second take 20,480 CPU seconds or 85.3 minutes on four cores before
overhead. This rate is 1/20 of the L = 128 native rate reported in
fhp_tail_box.py. Actual throughput is machine dependent. The bound
requires the four-core allocation and external timeout above.
