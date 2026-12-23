# CH-v1 | Blind shear predictions at channel density 3/8 | REGISTRATION (FROZEN 2026-12-23)

FROZEN 2026-12-23 at 8:10 AM ET by Claude, code and text together in this commit (base ff662d8);
production runs once after it. RESULT: CONFIRM, runs/2026-12-23_three_eighths_RESULT.md (commit time 8:07:43 AM ET is authoritative; "8:10 AM" below was written before committing). Reviews: Grok (brief LA) FREEZE WITH EDITS: one P1, raise the wall
cap or cut seeds; applied as a 12,000 s cap, seeds unchanged; its own pair recompute matched to all
digits (triplet/quad blocked by its 1.9 GB sandbox; Claude reproduced all theory numbers bit for bit
on 2026-12-23); registration 8, runner 9, 4 killer tests landed and each kills its mutant. Gemini
(brief LB) FREEZE WITH EDITS: both edits applied; its wording that any INCONCLUSIVE primary makes
the joint verdict INCONCLUSIVE was not adopted, because the rule (and code) give REFUTE precedence;
registration 9. Nothing in the text below changed at freeze except this header and the file name.
Seed-domain check, git grep -n 'CH-v1/' at freeze outside handoff/: experiments/fhp_three_eighths.py
(DOMAIN), this registration text, tests/test_fhp_three_eighths.py (seed-format asserts only).


Base `5514011f184a9c7357f9594d775c57590512ca39`. Freeze this text and
`experiments/fhp_three_eighths.py` together before any production draw.

## Prior information

A search of the pinned tree, including compressed runs, found no empirical
E16 or E64 at 3/8. The GB, HA, IA and JB handoffs contain theory or code
checks. The table in `runs/2026-12-22_degree_four.md` says "not measured".
In `experiments/fhp_density.py` the 3/8 option is theory only. Its smoke
uses 1/8. The only prior `CH-v1/` occurrence was in brief KB.

Disclosure. `tests/test_fhp_closure.py` lines 17-29 ran a 3/8 equivalence
check on CE-v1/9000. It asserted equality of two code paths. Nobody
computed, printed or read E16 from it. A pass conveys no E16 value or
direction. It used 113 updates on one seed versus 36 billion planned here.
It contributes nothing to design or inference. Its key is excluded.
CH smoke likewise reports validation metadata only.

## Question and predictions

In stationary periodic 64 x 64 FHP-I, does the highest available closure
predict the shear excess at both windows? At 16 ticks test the change
from the nearest previous density. At 64 ticks test the triplet correction.

E_K = sum from t = 3 through K of [c(t) - (2971/4096)^t / 4], in cells
squared per tick. At d = 3/8, 1 - 3d(1-d)^3 = 2971/4096. Use the printed
constants. With PYTHONPATH=src run
`python experiments/fhp_three_eighths.py --theory`. The shared pair,
triplet and quad predictors project the fair collision onto centered
Bernoulli products up to each total degree and stream on the torus.
No fit or spatial cutoff. See the JB cost note for the missing
unrestricted degree-four E64.

| K | Pair | Degree three | Degree four | Primary | Absolute margin |
|---:|---:|---:|---:|---|---:|
| 16 | 0.019288272939657 | 0.019245871907964 | 0.019253608852939 | Four | 0.000100 |
| 64 | 0.036231247504303 | 0.036821621249958 | unavailable | Three | 0.000290 |

At 16, carrying forward the 1/4 degree-four prediction 0.020443374913970
from `handoff/raw/RAW_IA_ChatGPT_2026-12-22.md` unchanged gives a gap
of 0.001189766061031. Require accuracy to about 0.52% of the new
prediction, well inside half that gap. At 64, the gap
above pair is 0.000590373745655, half 0.0002951868728275. Neither primary
can confirm a mean as close to its specified comparator as to its target.

At 16 the three 3/8 predictions span just 0.000042401031693. Report
their accuracy against the same margin, with no ranking claim. Separating
degrees three and four would require a margin below 0.0000038684724875.
At 0.0000038 even 80% confirmation power at target would need about
4.43 million independent seeds under the planning model below.

## Sample and estimator

ASCII `CH-v1/d0375/` plus four digits. IDs 0000..8999 once each in order,
T = 4,000,000 updates each. Only 9000 and 9001 for smoke at T = 100,000.
Require all 9,002 run keys distinct and disjoint from every four-digit
suffix of CE-v1/, CF-v1/ and CG-v1/d0125/, including CE-v1/9000.
Repeat the domain search at freeze to rule out intervening use.

Use `simtheory.fhp_closure.measure(seed,T,64,3/8,64)`. Keep the six iid
Bernoulli fields in channel order, random conserved sectors and fair
bit-kernel ties. No burn-in or centering. Use all T+1-t pre-collision
products at each lag t = 0..64. The effective denominator is 4096 times
3d(1-d) = 4096 times 45/64. Average xy and (xx-yy)/2 equally within
each seed, then use `fhp_closure.excess` to obtain both raw excesses.

Use a fixed control variate for random total mass M. Replay only the
identical initial draw to count M. For inference use per-seed
Y_K = E_K - beta_K (M/24576 - 3/8), beta = (2.0, 2.2) in window order.
A 64x64 six-channel lattice has 24,576 sites, so the expected initial
mass is E[M] = 24,576 x 3/8 = 9,216. M/24576 - 3/8 therefore has exact
mean zero, and subtracting a fixed multiple of it cannot move the true
average even if beta is a poor slope estimate. It only cancels part of
the seed-to-seed noise: seeds that happen to start denser than 3/8 tend
to shift E_K the same way, and the subtraction removes that shift. Report raw means too. Never switch
estimators or estimate coefficients from CH.

## Power before sampling

For density d define F_K(x) as the sum of pair_prediction(64,64,x)
over lags 3..K times x(1-x)/[d(1-d)]. This converts the predicted
stress to the fixed measurement normalization. The baseline stays at d.
Take the centered difference at d with step 0.00001 and round the slope
to one decimal. At 3/8 the slopes are 1.96317 and 2.18355.

Keep the CE/CF trajectory length so no assumption about variance decay
with T is needed. Use the 4,096 per-seed errors from each of
`runs/2026-12-22_triplet_closure_registered.json` and
`runs/2026-12-22_closure_second_density_registered.json`. For each ID
replay M with `fhp_closure.initial` at its original seed and density.
Subtract beta times (M/24576 - d) from the two errors before taking
sample variances (ddof 1). Constant targets leave variances unchanged.

| d | beta | Raw SD 16, 64 | Adjusted SD 16, 64 | S |
|---|---|---|---|---:|
| 1/4 | 0.6, 0.5 | 0.002308, 0.004318 | 0.00164010, 0.00404495 | 1.396307 |
| 1/8 | -0.8, -3.3 | 0.003383, 0.011758 | 0.00292213, 0.00901003 | 2.118790 |

Use S(d) = 2 [0.25/(3d(1-d)^3) - 0.125 + pair E64(d)], with
S(3/8) = 1.642907. In a Gaussian approximation the variance of a sum
of autocovariances scales roughly with integrated stress covariance
squared for fixed windows and length. Scale each adjusted variance by
[S(3/8)/S(d)]^2 and take the larger per window. This is a planning
heuristic. Conserved modes and non-Gaussian errors can invalidate it.

| K | Planned SD | SE at 9000 | Half-width | Power at target |
|---:|---:|---:|---:|---:|
| 16 | 0.00226582 | 0.000023884 | 0.000053739 | 94.7% |
| 64 | 0.00698636 | 0.000073643 | 0.000165696 | 90.9% |

Conditional on passing gates and fixed planned widths, normal power
is max(0, 2 Phi(margin sqrt(n)/SD - 2.25) - 1). For 90% per window
one needs 7,789 and 8,805 seeds. Round up to 9,000. Joint power at both
targets is at least 85.5% by union bound under this approximation.
If pair is true at 64, the chance of refuting three there is about
96.6%. With 25% larger SDs, confirmation powers fall to 73% and 63%.

## Gates and single joint verdict

Require exit zero within cap, complete valid output, correct ordered
IDs and counts, two finite float64 curves of length 65 per ID and exact
endpoint conservation of mass and both axial momenta in every seed.
Each unadjusted component mean must be within 0.001 inclusive of the
baseline at each lag 0, 1, 2. Any failure, including an exception,
invalid archive or timeout, means INCONCLUSIVE for all tests.

At each K form one interval around mean Y with half-width h equal to
2.25 times the observed sample SD of Y (8999 df) divided by sqrt(9000).
The 0.9875 Student quantile is about 2.242. Bonferroni gives approximately
95% simultaneous coverage for independent seeds across the two windows.
All comparisons use those same two intervals, without assuming independent
lags, components or windows.

For each printed target and comparator let m = mean Y minus that value.
With gates passed, CONFIRM if abs(m) + h <= margin, REFUTE if
abs(m) - h > margin, otherwise INCONCLUSIVE. Apply the K-specific
margin to every comparison at that K. Only four16 and three64 count
toward the joint verdict.

- CONFIRM if both confirm. Both finite-window forecasts meet tolerance.
- REFUTE if either refutes, whatever the other says. Spelled out for
  the two primaries (four16, three64), with gates passed:
  (1) CONFIRM + CONFIRM: joint CONFIRM, both finite-window forecasts
  meet tolerance. (2) CONFIRM + REFUTE: joint REFUTE, only the early
  K=16 forecast succeeds. (3) REFUTE + CONFIRM: joint REFUTE, only the
  later K=64 forecast succeeds. (4) REFUTE + REFUTE: joint REFUTE,
  neither suffices. A REFUTE paired with an INCONCLUSIVE is a joint
  REFUTE.
- Otherwise (a failed gate, or no REFUTE and at least one INCONCLUSIVE)
  report INCONCLUSIVE. Preserve the individual verdicts.

A confirmed pair64 with three64 refuted favors pair at 64. If both
refute at 64, neither meets tolerance. A confirmed carry16 with four16
refuted supports the unchanged 1/4 value at this precision. If three16
confirms and four16 refutes, degree four misses despite triplet accuracy.
Multiple early confirmations are compatible. No result establishes
exactness, monotone convergence, a mechanism or infinite-box viscosity.

## Execution and archive

Linux, four dedicated AVX-512 cores including children, Python 3.11+,
NumPy, GCC. Use fresh paths at the checkout root. Require SMOKE with the
two specified IDs and shapes. Run production once only after freeze.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
    timeout -k 10s 120s python experiments/fhp_three_eighths.py --smoke > ch-smoke.json
    time CH_V1_FROZEN=1 timeout -k 10s 12000s python experiments/fhp_three_eighths.py --registered > ch-v1.json

CE and CF took about 1,200 wall seconds each on four cores. Linear
scaling suggests about 2,640 seconds, but container speed has varied
about 4x between runs (CG-v1 took 99 minutes), so the wall cap is
12,000 seconds (raised from 6,800 on Grok's review, before the freeze).
A timeout is INCONCLUSIVE; there is no resume path. No interim decisions, retries, replacements
or extensions. Archive revision, versions, logs, times, exit status,
full stdout with SHA-256 and outcome regardless of verdict. Production
records contain ID, initial mass and both curves, in that order.
