# Q2 follow-up design pilot (unregistered), 2026-12-20

Code: experiments/fhp_residual_vr.py (ChatGPT brief BQ, SHA-256 7ad17f7e...; tests
tests/test_fhp_residual_vr.py, 12/12 related tests pass). Plan: runs/2026-12-20_q2_followup_REGISTRATION_DRAFT.md
(still DRAFT). Raw output: runs/2026-12-20_q2_followup_pilot.json.

Run by Claude on the project container (4 cores, Python 3.11), 2026-12-20 about 8:08 AM ET:
`PYTHONPATH=src python experiments/fhp_residual_vr.py --pilot`. 32 seeds per width, 100000 measured
ticks, burn 4000; elapsed 164 s; CPU per seed 3.27 s (64 wide) and
16.18 s (128 wide); maximum closure error 5.4e-19 (limit 1e-10).
No main-run seed was touched. This pilot measures precision per CPU second only; it says nothing about the physics.

| centering | seeds 64:128 | SE x sqrt(CPU s) | CPU s to target SE | frozen counts (64 / 128) | projected main SE |
|---|---|---|---|---|---|
| zero | 2:1 | 9.22e-05 | 21622 | 1120 / 560 | 8.18e-07 |
| pooled | 2:1 | 9.22e-05 | 21641 | 1120 / 560 | 8.18e-07 |
| cross | 2:1 | 9.22e-05 | 21645 | 1120 / 560 | 8.18e-07 |
| zero | 3:1 | 9.24e-05 | 21713 | 1488 / 496 | 8.14e-07 |
| pooled | 3:1 | 9.24e-05 | 21732 | 1488 / 496 | 8.14e-07 |
| cross | 3:1 | 9.24e-05 | 21735 | 1488 / 496 | 8.14e-07 |
| zero | 3:2 | 9.41e-05 | 22516 | 912 / 608 | 8.31e-07 |
| pooled | 3:2 | 9.41e-05 | 22536 | 912 / 608 | 8.32e-07 |
| cross | 3:2 | 9.41e-05 | 22541 | 912 / 608 | 8.32e-07 |
| zero | 1:1 | 9.97e-05 | 25291 | 656 / 656 | 8.83e-07 |
| pooled | 1:1 | 9.98e-05 | 25312 | 656 / 656 | 8.83e-07 |
| cross | 1:1 | 9.98e-05 | 25319 | 656 / 656 | 8.83e-07 |

Target SE = 6.27e-07 (historical Q2 RQ centre / 3). Budget 12960 CPU s (one hour on four workers).

## What it shows

- The three centering choices are indistinguishable (they differ in the fourth digit). As the draft
  warned, centering buys nothing here.
- The projection rests on 32 seeds per width, so the variance estimate itself is uncertain by roughly
  a quarter; a budget with margin is safer than one sized exactly to the target.
- Allocation helps a little: two 64-wide seeds per 128-wide seed is about 8% better than equal counts.
- The draft's winning row is zero 2:1. Its projected SE with the one-hour budget is
  8.18e-07, ABOVE the target 6.27e-07. Reaching the target needs about 21622 CPU s,
  about 1.67 times the budget (about 90 minutes of wall time on four cores).

## Decision under the draft's own rule

"If counts are zero or projected main SE exceeds target, do not launch as decisive. Report infeasibility
and require a new plan." **INFEASIBLE at the one-hour budget.** The main run is not launched. The next
step is a revised plan, reviewed by two agents before freezing: either a two-hour budget (25920 CPU s,
projected SE about 5.73e-07, below target), or a cheaper estimator. Nothing here changes
the Q2 result (still INCONCLUSIVE).
