# CF-v1 second density | REGISTRATION (FROZEN 2026-12-22)

Base 020771b3045bb78f6894dfda7de878eb5d7d2510. FROZEN 2026-12-22 by Claude,
code and text together in this commit; production runs once after it.
Reviews: Grok FREEZE (independent recomputation at 1/8 matched to 2e-16,
L = 4, 6, 8, 16; registration 9), Gemini FREEZE WITH EDITS (all applied
below). Seed-domain check, git grep -anF 'CF-v1/' at freeze, outside
handoff/: experiments/fhp_density.py:16 (DOMAIN) and this file only; at
base 020771b it occurred only in brief text, never in code or results.
Smoke IDs 9000 and 9001 are reserved and excluded from the production
sample, the decision and the archive verdict.

Labels: CC-v1 runs/2026-12-21_excess_viscosity.md; CD-v1
runs/2026-12-21_pair_closure_long_lag.md; CE-v1
runs/2026-12-21_triplet_closure_REGISTRATION.md; GB is ChatGPT's package
handoff/raw/RAW_GB_ChatGPT_2026-12-22.md, which computed degree four on
4 x 4 to 8 x 8 boxes at density 1/4 only (not at 1/8).

## One question

Does degree three predict both running shear excesses in equilibrium
periodic 64 x 64 FHP-I at channel density 1/8 within these margins?

## Frozen prediction

E_K sums c(t) minus (3067/4096)^t / 4 from t=3 through K inclusive.
Use the printed targets in cells squared per tick.

| K | Pair | Degree three | Absolute margin |
|---:|---:|---:|---:|
| 16 | 0.057090768821926 | 0.062646073829441 | 0.0025 |
| 64 | 0.189254149636240 | 0.205567180148864 | 0.0075 |

Run PYTHONPATH=src python experiments/fhp_density.py --theory 0.125
with g++ and OpenMP. Use FA's total-degree projection after every
collision, with Bernoulli weights and centered normalized products
at 1/8 throughout. Stream exactly. No fit. CC-v1 and CD-v1 informed the
observable and sampling, CE-v1 the joint test. GB's small boxes at
density 1/4 warned that higher orders may matter; that was not
computed at 1/8. Margins are rounded down from half the absolute gaps,
so confirmation requires beating the pair at both endpoints.

## Sampling and estimation

ASCII CF-v1/ plus four digits 0000..4095 once each, T=4,000,000.
Smoke only 9000,9001 with T=100,000. Check distinct run keys
(simtheory.fhp_closure.run_key, the gk.key_for(seed, "run") BLAKE2b key)
across all 4098. Initialize six independent Bernoulli fields
in channel order with fhp_obs.rng_for(seed,64,"-","stress"). Retain
random conserved sectors. No burn-in, centering or cross-seed terms.
Use simtheory.fhp_closure.acf_sums (shared library since 2026-12-22, HA;
same unchanged C kernel experiments/c/fhp_kernel_bits.c; its integer outputs
equal fhp_tail_box.acf_sums, enforced by tests/test_fhp_closure.py)
with bit-packed fair pseudorandom ties.
At each lag 0..64 average all T+1-t pre-collision products from 0..T
for xy and (xx-yy)/2. Multiply the normalized output of kernels_from_sums (which divides by
4096 * 9/16) by 12/7 so the effective susceptibility denominator is
4096 * 21/64.
Save both curves per ID, means, deviations, widths and decision.
Average the xy and (xx-yy)/2 autocorrelation curves equally within
each seed before computing E_K.

## Single joint decision

Require successful completion, exact ordered IDs and lengths, finite
float64 curves (2,65), endpoint mass and axial momenta conserved per
seed and both component means within 0.001 inclusive of the Boltzmann
baseline (3067/4096)^t / 4 at each lag t = 0, 1, 2. Any failure or timeout means INCONCLUSIVE. No retries,
extensions, interim decisions or replacement seeds.

For each K use mean seed error m against target and h=2.25 times
sample SD of seed errors (4095 df) divided by 64. 2.25 rounds up the
0.9875 Student-t quantile at 4,095 df, giving about 95% simultaneous
two-sided coverage over the two endpoints by Bonferroni. With gates met,
CONFIRM if both abs(m)+h <= margin, REFUTE if either abs(m)-h > margin,
otherwise INCONCLUSIVE. This tests finite-box accuracy only.

In plain words: CONFIRM means the data support degree three within the
margins at both K = 16 and K = 64 at this second density. REFUTE means
the data rule out the degree-three target at one endpoint or both; any
attribution to higher orders would then be a new hypothesis needing its
own registered test. INCONCLUSIVE means a gate failed or the interval
straddles a margin, and no claim is made.

## Execution and cap

Four dedicated AVX-512 cores including children, Linux, Python 3.11+,
NumPy and GCC. Require SMOKE and both records before production.
Use fresh paths at repo root. Run production once only after freeze.
Archive revision, compiler, stdout, status, wall and CPU times.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
    timeout -k 10s 120s python experiments/fhp_density.py --smoke > cf-smoke.json
    time timeout -k 10s 6800s python experiments/fhp_density.py --registered > cf-v1.json

Including grace, 27,760 CPU seconds maximum. At 800,000 updates per
worker second allow 5120 wall seconds plus overhead. Planning only,
use S=2*(Boltzmann viscosity + triplet E64) as a finite-window
covariance scale. Gaussian independent stresses give approximate
SE=S*sqrt((K-2)/(2*16.384e9)). At 1/8 S=2.15 gives SE 0.0000445
and 0.0000936, gaps 125 and 174 SE. For context only (not part of
CF-v1), the same planning calculation at 3/8 with S=1.64 gives gaps of
about 1.25 and 8.3 SE. As an idealized iid Gaussian benchmark (an upper bound on power, not
a guarantee for conserved-sector dynamics), even with tenfold
inflation at 1/8 the joint confirmation probability at target
exceeds 99% by union bound, conditional on gates and fixed planned widths. Conserved
sectors can invalidate this estimate. Only the sample standard deviation
observed across the 4,096 production seeds enters h.
