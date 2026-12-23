# CG-v1 | Degree-four shear closure, fresh seeds, density 1/8, K = 16 | RESULT: CONFIRM | 2026-12-22

Registration: runs/2026-12-22_degree_four_REGISTRATION.md, frozen at 7efd6d6 (Grok FREEZE, Gemini FREEZE WITH EDITS).
Runner: `CG_V1_FROZEN=1 PYTHONPATH=src python experiments/fhp_degree_four.py --registered`, run once to completion.

**Launch record (disclosed).** The first launch at 7efd6d6 (8:06 PM ET) was stopped at about 9:40 PM ET by the
session tool's 90-minute limit on background commands, before the runner wrote anything (stdout and stderr were empty;
the runner prints only at the end, so no partial result existed or was seen). It was relaunched unchanged at 9:40 PM ET
on the same commit and finished at 11:19 PM ET (exit 0). The decision below is from that single completed run.

## Registered decision

| Item | Value |
|---|---:|
| Seeds | CG-v1/d0125/0000..4095, 4,000,000 updates each, all present in order |
| Gates | all pass (exit 0; IDs, ticks, finite length-65 curves; conservation; max lag 0-2 mean deviation 0.0000525 <= 0.001) |
| Target (degree four) | 0.063091327066754 |
| Measured mean E16 | 0.063179613 |
| m = mean error | +0.0000883 |
| h = 2.25 SD / 64 | 0.0001189 |
| abs(m) + h | 0.0002072 <= margin 0.000220 |
| **Verdict** | **CONFIRM** |

## Post hoc (not part of the registered rule)

- Standard error of the mean 0.0000529. Degree four leaves +1.67 SE; degree three (0.062646074) leaves +0.000534,
  10.1 SE, so this fresh ensemble again rejects degree three and replicates the CF-v1 finding on new seeds.
- The confirmation is close to the margin (0.000207 of 0.000220). The residual is positive in both ensembles
  (CF-v1 +0.0000183, CG-v1 +0.0000883); pooled about +0.000053 +- 0.000037 (1.4 SE), so no significant shortfall, but a
  small missing degree-five piece of that sign cannot be excluded at this precision.
- Grok's independent simulator (brief KA, code the project did not write, 16 seeds x 40,000 ticks) gave
  0.06366 +- 0.00523: consistent, but ten times too noisy to separate the closures.
- What it does not show: K = 64 at degree four is not computable (runs/2026-12-22_degree_four_K64_cost.md); the 4 x 4 box
  still rejects degree four; the long-wave viscosity plateau near 0.704 is untouched; all checks are against our own
  calculation, not published experiments.

Data: full stdout (4.9 MB gz) in project files data/cg_v1_degree_four_stdout_2026-12-22.json.gz,
SHA-256 bcc57af95a4dfcff026f27c7c7891d36b0bcc424bcb41fc8f5cce4912e6c1c3a (uncompressed 974745fd...280ff).
Per-seed E16 in runs/2026-12-22_degree_four_RESULT_per_seed_E16.json.
