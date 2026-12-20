# BQ v2 | FROZEN | 2026-12-20 2:30 PM ET

BQ is the Q2 follow-up (Q2 = the December 20 residual-stress run, which
was INCONCLUSIVE). v1 was the draft (`runs/2026-12-20_q2_followup_REGISTRATION_DRAFT.md`).
Both reviewers read it and said FREEZE WITH EDITS: Grok (chat
https://grok.com/c/e695ad4b-2f92-453e-8f6b-6761a34c6890; plan 7, code 9,
tests 8) and Gemini (Drive REVIEW_Q2FollowUp_Registration_Gemini_2026-12-20;
plan clarity 6, honesty 9, whole 7). v2 applies every edit both asked for:
method and ratio frozen from the archived pilot JSON, two-hour budget,
equilibration sentence resolved, Python version, seed inventory check,
wall-time definition, "practically small" defined, closure scope, and
boundary ties. No main seed was touched before this file, the code
(`experiments/fhp_residual_vr.py --main`) and its tests were pushed.

Glossary. Q is the ordinary plus staggered lattice stress, J the total
stress, R = J - Q the residual; XY is the lag correlation of X now with
Y at a later time (for RQ, the order used in Q2 is given under One question).
FHP-I at 1/4: the six-velocity hexagonal lattice gas, mean occupancy 1/4
per link. L is the box width (64 or 128). 0.5625 = 1/4 x 3/4 x 3, the
occupancy variance factor CHI used by the code. VR = variance reduction.
2.131 = two-sided 95% t quantile with 15 degrees of freedom (16 groups).
E1 to E3 are the December 13 tail experiments in runs/.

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
Burn 4000 is the Q2 setting; neither reviewer disputed it, so no extra
equilibration check is run (recorded here as "no dispute").

## Design pilot and freeze

Run from root on idle four-core Linux with Python 3.11 or later (the
pilot ran on 3.11; record the exact version in the result JSON), NumPy
and C99. The kernel is integer C; the Python version only affects
floating-point summation order far below the 1e-10 closure tolerance.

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
  Used ends: 9300000..9302271 and 9310000..9311135.
  Inventory check done at freeze: `git grep -n "BQ-v1\|93[01][0-9]\{5\}"`
  over *.py and *.md finds only this experiment and these notes (plus
  digit runs inside the Ed25519 base-point constant, which are not
  seeds), and no other job in this project is running.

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

Pilot (archived, `runs/2026-12-20_q2_followup_pilot.json`, unregistered
seeds only). Ranking as in v1: projected SE times sqrt(CPU s), rows for
METHODS = (pooled, cross, zero) and RATIOS = (1,1), (3,2), (2,1), (3,1).
Its unique first row is zero centering at 2:1 (64:128). Because CPU
times are host dependent, the ranking is NOT re-run: zero, 2:1 is
frozen now from that JSON. Target SE is the absolute historical Q2 RQ
center divided by three, 6.270144814466887e-7 (neither a power guarantee
nor the E2 amplitude target).

Budget 25920 worker CPU seconds (90% of two hours on four workers).
Hard wall limit 7800 seconds, measured from the launch of the main pool
to the last saved seed row, summed across resumed sessions (stored in
the run folder's wall.json); compilation before launch is excluded.
Counts from the pilot's mean costs c_64 = 3.2651 s, c_128 = 16.1786 s:
n_L = 16 r_L floor(25920 / (16 sum(c_L r_L))), capped at 16 r_L
floor(9999 / (16 max r)): n_64 = 2272, n_128 = 1136. Projected main SE
at the pilot noise is 5.74e-7, below the target. If any count were zero
or the projection above target, no decisive run; neither holds.

    PYTHONPATH=src python experiments/fhp_residual_vr.py --main RUNDIR > bq-main.json

Archive the commit, compiler and versions, host, timing, seed digest and
per-seed rows (RUNDIR, tarred to the project data folder). Collect with
tag main; score in index order with groups=16. No interim scoring, main
refitting or pooling with Q2 or the pilot. At the wall cap or with
missing rows report INCOMPLETE and no decision.

## Decision

Fail closed on duplicate seeds, wrong counts, any nonfinite value, any
change in final mass or momentum (exact integer conservation, checked
per seed), or abs(QQ+QR+RQ+RR-JJ) above 1e-10 at any integer lag
64..256 in either width or the difference, full or delete estimates. Print
first failure. Divide each width into 16 equal consecutive groups.
Delete matching group indices jointly. For delta window replicates d_i
use SE=sqrt((15/16) sum_i (d_i-mean(d))^2). Invalid or nonpositive SE
means no decision. Publish all five curves, windows, SEs and closure.

One primary test, full delta d. In this order apply the following.

1. DIFFERENCE if abs(d)>3 SE. Report sign and whether the entire
   approximate 95% interval d +/- 2.131 SE lies inside
   (-2.0705614578339132e-7, +2.0705614578339132e-7), the margin of rule 2.
2. Otherwise NONE AT THIS SCALE if abs(d)+2.131 SE < 2.0705614578339132e-7.
   The margin is 10% of historical Q2 QQ contrast, fixed in raw units.
   This is equivalence at that tolerance, not proof of exact zero.
3. Otherwise INCONCLUSIVE, including exact equalities abs(d) = 3 SE and
   abs(d)+2.131 SE = 2.0705614578339132e-7. Precision for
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
