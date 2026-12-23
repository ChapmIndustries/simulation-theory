# CH-v1 RESULT | Blind shear predictions at density 3/8 | CONFIRM | 2026-12-23

Registration: `runs/2026-12-23_three_eighths_REGISTRATION.md` (frozen in commit 0096a75, committed
8:07:43 AM ET; its header says "8:10 AM", the commit time is authoritative). Run once, no retries.

## Launch record
- Revision 0096a75554571e210673b08b30b00a347f3cf58c, clean tree. Python 3.13.18, NumPy 2.5.3, GCC native
  kernel (`ST_FHP_NATIVE=1`), 4 cores, BLAS threads 1.
- Smoke: exit 0, IDs 9000 and 9001, shapes [2, 65] each, as registered.
- Production launched 8:07:53 AM ET with `CH_V1_FROZEN=1 timeout -k 10s 12000s python
  experiments/fhp_three_eighths.py --registered` under `setsid nohup`. Exit 0; wall 53 min 9 s
  (user 211 min), inside the 12,000 s cap.
- Full stdout (9,000 records: ID, initial mass, both curves): 27,020,178 bytes, SHA-256
  93ab6cc2f4c2ad8703e6129b443a5bcc7df78fa922cd6ee0e6d41e1e9d9fcf85; gzip in project files
  `data/ch_v1_three_eighths_stdout_2026-12-23.json.gz` (SHA-256 7424e87d...560e). Everything except the
  records and per-lag means is in `runs/2026-12-23_three_eighths_RESULT_summary.json`.

## Gates
All passed: exit zero inside the cap, 9,000 ordered IDs, finite float64 curves, conservation checked in
every seed by `measure`, largest early-lag deviation from the baseline 0.0000054 (limit 0.001).

## Registered tests (margin 0.000100 at K = 16, 0.000290 at K = 64; h = 2.25 SD / sqrt(9000))

| Test | Prediction | Measured (adjusted) | m | h | Verdict |
|---|---:|---:|---:|---:|---|
| **four16** (primary) | 0.019253609 | 0.019239652 | -0.0000140 | 0.0000430 | **CONFIRM** (0.0000570 <= 0.000100) |
| **three64** (primary) | 0.036821621 | 0.036881255 | +0.0000596 | 0.0001049 | **CONFIRM** (0.0001645 <= 0.000290) |
| three16 | 0.019245872 | | -0.0000062 | 0.0000430 | CONFIRM |
| pair16 | 0.019288273 | | -0.0000486 | 0.0000430 | CONFIRM |
| pair64 | 0.036231248 | | +0.0006500 | 0.0001049 | REFUTE |
| carry16 (the 1/4 value) | 0.020443375 | | -0.0012037 | 0.0000430 | REFUTE |

**Joint verdict: CONFIRM.** Raw (unadjusted) means 0.019254102 and 0.036897150; the control variate
moved them by -0.0000145 and -0.0000159, both well inside h. Observed SDs (0.00181, 0.00442) were smaller
than planned (0.00227, 0.00699), so the intervals are narrower than the power table assumed.

## What it means, in the registration's words
Both finite-window forecasts meet tolerance at a density nobody had simulated before. At 64 ticks the
three-particle prediction is confirmed and the pair-only prediction is refuted (it misses by 0.00065,
about 14 standard errors), so at this density groups of three are needed at later times, as they were
at 1/4 and 1/8. The confirmed pair16 alongside four16 and three16 is "compatible": at 16 ticks the
three predictions differ by less than this run can separate, and the registration bars ranking them.
The refuted carry16 shows the 1/4 value does not carry over to 3/8, so the agreement is not a
density-independent number. No result establishes exactness, monotone convergence, a mechanism or
infinite-box viscosity. One lattice gas, one 64 x 64 periodic box, one run.
