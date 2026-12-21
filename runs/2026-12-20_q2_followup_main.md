# Q2 follow-up (BQ v2) main run | 2026-12-20 | INCONCLUSIVE

Plan: `runs/2026-12-20_q2_followup_REGISTRATION.md` (frozen and pushed at
e41f907 before any main seed was drawn). Code: `experiments/fhp_residual_vr.py --main`.
Data: `runs/2026-12-20_q2_followup_main.json`; per-seed rows (242 MB) in the
project data folder as `bq_q2_followup_main_per_seed_rows_2026-12-20.npz`
(SHA-256 e4eb9b409bdcccc18feea1b090d52ea2dbe4028f0032815a0a5df02baf0ca051).

Run: commit e41f907, launched 2026-12-20 19:08 UTC (2:08 PM ET), Linux
6.18 x86_64, four workers, gcc 13.3.0, Python 3.13.18, NumPy 2.4.6. Counts
2272 (L=64) and 1136 (L=128), zero centering, 16 consecutive groups. One
session, no resume. Wall 6972 s (cap 7800). Worker CPU 27694 s (7686 + 20007),
7% above the planned 25920 because this host ran the large box about 15%
slower than the pilot host. Seed digest SHA-256 5ece3d06...faca.
Closure max 8.1e-20 (limit 1e-10). All seeds conserved mass and momentum.

## Registered decision

d = RQ window (lags 64..256) at 128 minus 64 = **-5.50e-7 ± 7.41e-7**
(d/SE = -0.74). Rule 1 (|d| > 3 SE): no. Rule 2 (is |d| + 2.131 SE =
2.13e-6 below the margin 2.07e-7?): no. **Decision: INCONCLUSIVE.** Approximate 95% interval
[-2.13e-6, +1.03e-6].

What would have changed the decision (added 2026-12-20 8:30 PM ET after Grok's
PR 91 review, descriptive): DIFFERENCE needed |d| > 3 SE = 2.22e-6, about 4x
the observed |d|. NONE AT THIS SCALE needed |d| + 2.131 SE < 2.07e-7; even with
d = 0 that means SE < 9.7e-8, about 7.6x smaller than achieved, or roughly
58x the compute. The 16 delete-one-group jackknife replicates are published in
`runs/2026-12-20_q2_followup_jackknife.json` (recomputed from the archived
per-seed rows; d and SE reproduce the JSON exactly), so SE can be checked
without re-running the two-hour job.

The run missed its precision target. SE 7.41e-7 against the planned
projection 5.74e-7 and target 6.27e-7. The pilot's 32-seed variance
estimates were too low for the large box: per-seed variance of the RQ window
was 4.44e-10 at L=128 in the main run against 2.37e-10 in the pilot (L=64:
2.44e-10 against 2.74e-10). The registration warned that the 32-seed
projection was noisy; this is that risk realized, not a change of plan.

Registered sensitivity report (cross centering, which does not assume
symmetric zero means; added after the run by rescoring the archived rows,
primary numbers checked identical): RQ 128-64 = -5.496e-7 ± 7.41e-7
(zero centering: -5.499e-7). The symmetry assumption behind zero centering
makes no visible difference.

## All windows (full estimate ± 16-group jackknife SE)

| box | QQ | QR | RQ | RR | JJ |
|---|---|---|---|---|---|
| 64 | 4.024e-06 ± 2.09e-08 | 7.29e-08 ± 3.47e-07 | 1.83e-07 ± 3.28e-07 | 1.05e-07 ± 3.94e-06 | 4.38e-06 ± 3.88e-06 |
| 128 | 6.049e-06 ± 5.12e-08 | 1.61e-07 ± 3.15e-07 | -3.67e-07 ± 6.25e-07 | -8.15e-06 ± 6.39e-06 | -2.31e-06 ± 6.37e-06 |
| 128-64 | 2.025e-06 ± 5.56e-08 | 8.80e-08 ± 4.31e-07 | -5.50e-07 ± 7.41e-07 | -8.25e-06 ± 5.01e-06 | -6.69e-06 ± 5.23e-06 |

RQ band means (descriptive; cannot change the decision): L=64: 64..89
+3.9e-8, 90..180 +9.5e-7, 181..256 -6.8e-7. L=128: 64..89 -1.3e-7,
90..180 -8.6e-7, 181..256 +1.5e-7.

## What this does and does not show (descriptive, not registered)

- No width dependence of the ordered RQ term was detected, and none was
  excluded at the registered 10% margin.
- Q2 (December 20, 250000 ticks, pooled centering) gave RQ = -1.81e-6 ±
  0.62e-6 in the 64 box and a 128-64 difference of +1.88e-6 ± 0.85e-6
  (2.21 SE). On fresh seeds neither is reproduced: 64 box +0.18e-6 ±
  0.33e-6, difference -0.55e-6 ± 0.74e-6. Taken together the most likely
  reading is that the Q2 hint was a fluctuation, but this comparison was
  not registered and uses a different centering and trajectory length.
- QQ (the modelled stress alone) grows with box width as before
  (+2.03e-6 ± 0.06e-6), so the box-size effect sits in the modelled
  stress, as the registered mode-coupling tests already found. RR stays
  too noisy (5e-6 SE) to say anything.
- Even if the true difference were exactly zero, showing equivalence at
  this margin needs SE below 2.07e-7 / 2.131 = 9.7e-8, about 58 times the
  present compute (some 110 four-core hours). Not worth running now. The
  residual-stress line (Q2) is closed as INCONCLUSIVE with no detected
  effect.
