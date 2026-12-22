# CE-v1 triplet closure | REGISTRATION (FROZEN 2026-12-22) | drafted 2026-12-21

FROZEN 2026-12-22 by Claude with the code in this commit (shared closure
library from HA, outputs byte-identical to the reviewed code). Production runs once after this commit. Wording edits from Gemini's
review (2026-12-22, FREEZE WITH EDITS) applied; Grok: FREEZE. Base 36783d824650b04b5b448bfc633dd95d1c28f0ff.
The pinned Git archive was staged in an empty index. git ls-files
counted 767 files. git grep --cached -anF 'CE-v1/' returned only
handoff/briefs/BRIEF_TripletClosure_ChatGPT_2026-12-21g.md line 27.
No prior use found. Smoke seeds 9000 and 9001 are excluded from the
production sample and the decision.

Labels: CC-v1 and CD-v1 are earlier registered tests
(runs/2026-12-21_excess_viscosity.md, runs/2026-12-21_pair_closure_long_lag.md).
DB is the tick-three return decomposition, returns() in
experiments/fhp_pair_closure_long_lag.py (PR 94). FA and GB are ChatGPT
work packages archived as handoff/raw/RAW_FA_ChatGPT_2026-12-21.md and
handoff/raw/RAW_GB_ChatGPT_2026-12-22.md.

## One question

In stationary periodic 64 x 64 FHP-I at channel density 1/4, does
degree three predict both integrated shear excesses through ticks
16 and 64 within the absolute margins below?

## Frozen prediction

E_K(c) = sum over t = 3..K inclusive of c(t) - (175/256)^t / 4.
Units are cells squared per tick. Use these constants as printed.

| K | Pair | Degree three target | Margin |
|---:|---:|---:|---:|
| 16 | 0.020102148033645 | 0.020450990442736 | 0.00017 |
| 64 | 0.033029868192901 | 0.033830702601149 | 0.00038 |

Reproduce with experiments/fhp_triplet_closure.py --theory and
fhp_triplet_step.cpp (g++ with OpenMP, allow 5 GiB). Start with
xy stress singles. Project the fair collision onto orthonormal
centered Bernoulli products of total degree at most three each
tick. Use one joint 41-channel vertex at full contact, its two
site tensor product restricted to 1+1, 2+1 and 1+2 at two sites,
and three single blocks at three sites. Stream exactly. Translation,
leg permutations, inversion and reflection reduce storage. Reflection
reverses xy. Read stress dot singles divided by three. Sixfold
symmetry gives the same mean for the other shear.

CC-v1 (runs/2026-12-21_excess_viscosity.md) confirmed the pair
model at wider tolerances in L=128 but
left mean errors +0.000409 and +0.001071. DB found negative
triplet return at tick three. FA found positive cumulative return
by tick nine and incomplete improvement on a 4 x 4 simulation.
CD-v1 informed the sampling plan and the compute-rate planning only.
Its physics result was absent at base and was not used to choose
targets or margins.
No fit. Each margin is just below half the predicted increment,
so a mean at least as close to the pair prediction as to the
triplet target cannot confirm that endpoint. No truncation bound.

Added 2026-12-22 before freeze, targets and margins unchanged: GB
(ChatGPT) computed degree four on 4 x 4, 6 x 6 and 8 x 8 boxes. Carrying
the 8 x 8 ratio of degree-four to degree-three increments over to 64 x 64
(an extrapolation, not a bound) suggests about +0.00014 more at K=16
(inside the margin) and +0.00048 more at K=64 (outside it). A REFUTE at
K=64 is therefore plausible. These two numbers are unvalidated
heuristic extrapolations from 8 x 8, not a theoretical expectation.
A REFUTE rejects the registered degree-three target; attributing it
to degree-four terms would be a post-hoc hypothesis needing its own
registered test.

## Sampling and estimation

ASCII CE-v1/ then four decimal digits, 0000..4095 once each,
4,000,000 updates per seed. Smoke only 9000 and 9001, 100,000
each. Require all 4098 gk.key_for(seed, "run") keys distinct (now simtheory.fhp_closure.run_key, same BLAKE2b key).
Use fhp_obs.rng_for(seed, 64, "-", "stress") and sample six iid
Bernoulli fields in channel order. Keep random conserved sectors.
No conditioning, burn-in, centering or cross-seed products.

Use simtheory.fhp_closure.acf_sums (shared library since 2026-12-22, HA;
same unchanged C kernel experiments/c/fhp_kernel_bits.c; its integer outputs
equal fhp_tail_box.acf_sums, enforced by tests/test_fhp_closure.py)
with the bit-packed SplitMix64 kernel
assuming fair ties. From pre-collision stresses at ticks 0..T (tick 0 is the initial
Bernoulli draw, before the first collision), average
all T+1-t products for each lag 0..64. Use kernels_from_sums
for xy and (xx-yy)/2, normalized by 4096 times 9/16. Average
the curves equally within each seed. Save both curves per ID,
component means, errors, interval widths and verdict in stdout.

## Single joint decision

Require successful exit, exact ordered IDs and lengths, two finite
float64 curves of length 65 per ID, exact endpoint conservation
of mass and both axial momenta per ID, and each component mean
at each lag t = 0, 1, 2 within 0.001 inclusive of the Boltzmann
baseline (175/256)^t / 4. Failure,
invalid output or timeout means INCONCLUSIVE. No replacements,
interim decisions or extensions.

For each K take the mean m of seed E_K minus target and h equal
to 2.25 times the sample SD (ddof 1) of those errors divided by
64. Bonferroni over two two-sided intervals, rounding up the
0.9875 Student quantile at 4095 df, gives approximately 95%
simultaneous coverage for independent seeds. No independence
between endpoints or stresses assumed. After gates pass:

- CONFIRM if both |m| + h <= their margins.
- REFUTE if either |m| - h > its margin.
- INCONCLUSIVE otherwise.

In plain words: CONFIRM means degree three is accurate within both
margins; REFUTE means the data rule out the degree-three target at
16 or 64 ticks (or both); INCONCLUSIVE means a gate failed or the
uncertainty straddles a margin, and no claim is made either way.

This tests finite-box quantitative accuracy. Neither outcome
identifies a unique mechanism or resolves long-wave viscosity.

## Execution and cap

Linux, Python 3.11+, NumPy, GCC, four dedicated AVX-512 cores
including children. From repo root require SMOKE and both records.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
    timeout -k 10s 120s python experiments/fhp_triplet_closure.py --smoke > ce-smoke.json

Only once after freeze, with a fresh path, record revision, compiler,
exit status, wall and user plus system times and archive stdout.

    time timeout -k 10s 6800s python experiments/fhp_triplet_closure.py --registered > ce-v1.json

Including smoke and kill grace, at most 4 x 6940 = 27,760 CPU s.
At CD's planning rate of 800,000 updates per worker second,
16.384 billion updates take 5120 wall seconds before overhead.
For planning, 2.25 x 1.4 x sqrt((K-2)/(2 x 16.384e9)) gives
h about 0.000065 and 0.000137 under independent Gaussian stresses
with two-sided integrated covariance 1.4. Random sectors and
lag correlations can increase widths. Only the sample SD observed across the 4096 production seeds
enters h; the planning numbers above do not.
