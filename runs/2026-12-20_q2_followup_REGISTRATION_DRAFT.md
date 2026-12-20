# BQ v1 | DRAFT | 2026-12-20

Claude may freeze only after both reviewers have read this draft. No main
seed before public freeze of plan, code, tests, pilot JSON, winning row,
exact counts and build. Base 04f7577. Keep the Q2 outcome inconclusive.

## One question

Is the mean of RQ at 128 minus that at 64 different from zero over integer
lags 64 through 256? Q2 puts R later and Q earlier. The brief reverses
the words. QR is descriptive only. Use equal weights 1/193, including
when the lag profile changes sign. Keep cutoff 0.3. Lag reweighting and
cutoff changes could alter the answer even at infinite precision.

Use Q2 dynamics, periodic FHP-I at 1/4, equilibrium_zero, burn 4000,
T=100000 measured ticks per seed, burn and meas4 keys. Keep all T+1-k
origins per seed at lag k. Use both stresses, ordinary and staggered Q,
R=J-Q, direct JJ, and divide the component average by L^2 times 0.5625.
Stride 65536 thins unused propagators only. Verify against stride 4 in
the tests. Shorter trajectories than Q2 allow more independent starts.
Check equilibration separately before freeze if that change is disputed.

## Design pilot and freeze

Run from root on idle four-core Linux with Python 3.12, NumPy and C99.

    PYTHONPATH=src python -m pytest -q tests/test_fhp_residual*.py tests/test_registration_review_grok.py
    PYTHONPATH=src python experiments/fhp_residual_vr.py --smoke
    PYTHONPATH=src python experiments/fhp_residual_vr.py --pilot > bq-pilot.json

Smoke is plumbing only. The unregistered pilot has 32 seeds per width
and a worker timeout at 890 seconds. On timeout or error publish failure,
discard partial rankings and stop. No reranking on new seeds.

Seed bytes are SHA-256 of ASCII BQ-v1/ followed by the decimal offset,
unpadded. Offsets below are inclusive, in width order 64 then 128.

- Smoke 9100000..9100003 and 9110000..9110003.
- Pilot 9200000..9200031 and 9210000..9210031.
- Main reserved 9300000..9309999 and 9310000..9319999.
  Take exactly the first n_L of each, no substitutions or extensions.
  Record both inclusive ends at freeze. Check reservations against the
  project seed inventory, including uncommitted jobs, before use.

For each width let m_i be the seven series means for seed i and S their
sum over n seeds. Subtract the following matrix from pooled raw lag
products before contraction, recomputing inside each deletion.

- pooled uses SS' / n^2 as in Q2. This has finite-sample centering bias
  equal to minus Cov(m_i)/n for independent identically distributed seeds.
- cross uses H = (SS' - sum_i m_i m_i') / [n(n-1)]. Independent seeds
  give the product of population means without the diagonal bias.
- zero adds H back to the cross-centered covariance. This control has
  expectation zero in stress contractions under sixfold rotational
  symmetry, since the traceless stresses have zero ensemble means.
  This assumes isotropic initialization, retained shells and dynamics.
  Report the cross estimate alongside it to expose sensitivity.

These target the same equilibrium quantity under the stated symmetry.
Differences from centering can be tiny. Allocation and skipping unused
propagators may provide most of the savings. No assumed gain.

Choose the one with the smallest SE per CPU in the VR pilot, chosen
before any new main-run data. Specifically use the first sorted row,
ties in METHODS then RATIOS order. For each method estimate v_L as 32
times the squared delete-one-seed jackknife SE of its window. Use
independent widths. For ratios r=(1,1),(3,2),(2,1),(3,1) in width order,
rank by sqrt(sum(v_L/r_L) times sum(c_L r_L)), where c_L is mean worker
plus child CPU seconds per seed. This is a projection using 1/n variance
scaling, not twelve independent measurements. The equal-count paired
Q2 jackknife is also printed. Exclude compilation and orchestration.
Target SE is the absolute historical Q2 RQ center divided by three,
6.270144814466887e-7. Divide squared score by squared target for CPU
seconds. This is neither a power guarantee nor the E2 amplitude target.

Budget 12960 worker CPU seconds planned, four workers, hard wall limit
3600 seconds including overhead. Freeze n_L=16 r_L floor(12960 /
(16 sum(c_L r_L))), capped at 16 r_L floor(9999 / (16 max(r))).
If counts are zero or projected main SE exceeds target, do not launch
as decisive. Report infeasibility and require a new plan. Archive the
commit, compiler flags and versions, host, timing, seed digests and
per-seed rows. Use collect with tag main in index order and evaluate
with groups=16. No interim scoring, main refitting or pooling with Q2
or the pilot. At the wall cap or with missing rows report INCOMPLETE.

## Decision

Fail closed on duplicate seeds, wrong counts, nonfinite data, failed
final mass or momentum, or absolute QQ+QR+RQ+RR-JJ above 1e-10 for
any lag in either width or difference, full or delete estimates. Print
first failure. Divide each width into 16 equal consecutive groups.
Delete matching group indices jointly. For delta window replicates d_i
use SE=sqrt((15/16) sum_i (d_i-mean(d))^2). Invalid or nonpositive SE
means no decision. Publish all five curves, windows, SEs and closure.

One primary test, full delta d. In this order apply the following.

1. DIFFERENCE if abs(d)>3 SE. Report sign and whether the entire
   approximate 95% interval d +/- 2.131 SE is also practically small.
2. Otherwise NONE AT THIS SCALE if abs(d)+2.131 SE < 2.0705614578339132e-7.
   The margin is 10% of historical Q2 QQ contrast, fixed in raw units.
   This is equivalence at that tolerance, not proof of exact zero.
3. Otherwise INCONCLUSIVE, including boundary ties. Precision for
   equivalence is considerably more demanding than the planning target.

A difference establishes width sensitivity of this ordered mixed term
only. Report descriptive means for 64..89, 90..180 and 181..256 in
each box to flag possible sound returns near 90 and 181 ticks. Both
returns lie inside the primary window. No band can change the decision.
Neither a detection nor equivalence separates wrap-around from other
finite-size effects, excludes cancellation, resolves RR, or establishes
a viscosity mechanism. The December 13 E3 amplitude agreed within its
band while E1 and E2 remained undecided. E2 uses both orders and a
template projection. This test cannot identify the missing amplitude.
