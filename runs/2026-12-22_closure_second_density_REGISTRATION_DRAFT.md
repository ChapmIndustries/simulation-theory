# CF-v1 second density | REGISTRATION DRAFT | 2026-12-22

Base 020771b3045bb78f6894dfda7de878eb5d7d2510. Freeze code and text
together before production. GitHub default-branch search CF-v1 returned
zero hits. Literal CF-v1/ scan of all 26 files changed from main to base
found only the GB brief line 22. Repeat git grep -anF 'CF-v1/' at base
before freeze because indexed search can miss files. Reserve smoke IDs.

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
at 1/8 throughout. Stream exactly. No fit. CC and CD informed the
observable and sampling, CE the joint test. GB small boxes warned of
higher orders. Margins are rounded down from half the absolute gaps,
so confirmation requires beating the pair at both endpoints.

## Sampling and estimation

ASCII CF-v1/ plus four digits 0000..4095 once each, T=4,000,000.
Smoke only 9000,9001 with T=100,000. Check distinct gk.key_for(seed,
"run") across all 4098. Initialize six independent Bernoulli fields
in channel order with fhp_obs.rng_for(seed,64,"-","stress"). Retain
random conserved sectors. No burn-in, centering or cross-seed terms.
Use fhp_tail_box.acf_sums with bit-packed fair pseudorandom ties.
At each lag 0..64 average all T+1-t pre-collision products from 0..T
for xy and (xx-yy)/2. Multiply kernels_from_sums by 12/7 to replace
9/16 by 21/64 in the susceptibility denominator (4096 sites).
Save both curves per ID, means, deviations, widths and decision.
Average stresses equally within seed before computing E.

## Single joint decision

Require successful completion, exact ordered IDs and lengths, finite
float64 curves (2,65), endpoint mass and axial momenta conserved per
seed and both component means within 0.001 inclusive of baseline at
each lag 0..2. Any failure or timeout means INCONCLUSIVE. No retries,
extensions, interim decisions or replacement seeds.

For each K use mean seed error m against target and h=2.25 times
sample SD of seed errors (4095 df) divided by 64. Approximate 95%
joint coverage by Bonferroni and independent-seed CLT. With gates met,
CONFIRM if both abs(m)+h <= margin, REFUTE if either abs(m)-h > margin,
otherwise INCONCLUSIVE. This tests finite-box accuracy only.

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
and 0.0000936, gaps 125 and 174 SE. At 3/8 S=1.64 gives about
1.25 and 8.3 SE. Even with tenfold inflation at 1/8, Gaussian
joint confirmation probability at target exceeds 99% by union
bound, conditional on gates and fixed planned widths. Conserved
sectors can invalidate this estimate. Only measured seed SDs vote.
