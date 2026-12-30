# REVIEW UR | Grok | XA-XD + WB collection at 4fb8841 | 2026-12-30

Saved by Claude from https://grok.com/c/197a35c3-df75-487f-a79e-7519ee8a9b81 (condensed; scores, findings and every mutant line kept verbatim in substance).
Brief: handoff/briefs/BRIEF_UR_Grok_ReviewCollection_2026-12-30b.md (5ed8cb7).

Environment: Python 3.11.2. Native kernel NOT built (no gmp.h / Python.h; apt restricted), so native-gated tests skipped.
Baseline targeted suite: `149 passed, 17 skipped in 2.29s`.

| Part | Corr | Exact | Eng | Tests | Clarity | WHOLE |
|---|---|---|---|---|---|---|
| RM-17 TRANSFER_SADDLE | 7 | 9 | 8 | 9 | 7 | 8.0 |
| RM-18 + kinetics_reference | 9 | 9 | 9 | 9 | 9 | 9.0 |
| RM-16 encounters | 7 | 8 | 8 | 8 | 8 | 7.8 |
| gauge-walk hw3 | 8 | 9 | 8 | 9 | 8 | 8.4 |
| clean-room qct (XD) | 6 | 7 | 7 | 8 | 7 | 7.0 |
| reviews UP/UQ (meta) | | | | | 9 | 9.0 |

Findings: P1 transfer.py `_surface/_patch_star` magic constants lack per-constant source anchors. P2 spectator branch re-imports COS8/_bend in the hot path. P2 census.py DWELL=32 / OFF=(135,160,200) hard-coded. P1 XD launch sampler unverifiable without a start map (YC since added start digests).

## Mutants (targeted suite, one-line each)

| # | File / change | Result |
|---|---|---|
| M1 | transfer.py A -139 -> -140 | 6 failed |
| M2 | transfer.py target `8*axial^2` -> 7 | SURVIVOR |
| M3 | transfer.py `_fall(x, 50, 68)` -> 51 | SURVIVOR |
| M4 | kinetics_reference ch1 A 3.6e-16 -> 3.7e-16 | 2 failed |
| M5 | transfer.py 4478 -> 4479 | 1 failed |
| M6 | kinetics_reference ch4 A 7.4e-10 -> 7.5e-10 | 3 failed |
| M7 | transfer.py `max(r, S // 4)` -> `S // 5` | SURVIVOR |
| M8 | transfer.py error scale `5 * U` -> `6 * U` | SURVIVOR |
| M9 | transfer.py 591000 -> 591001 | 1 failed |
| M10 | transfer.py `block = max(...)` -> min | SURVIVOR |
| M11 | transfer.py `U - _fall(x,50,68)` -> `U + ...` | SURVIVOR |
| M12 | transfer.py 890076 -> 890077 | 1 failed |
| M13 | encounter_census DWELL 32 -> 31 | 2 failed |
| M14 | encounter_census OFF 135 -> 136 | 1 failed |
| M16 | gauge_walk_hw3 N 3072 -> 3073 | 43 failed |
| M18 | impl/qct_ref.py RADII 40 -> 41 | SURVIVOR |
| M19 | transfer.py 4800 -> 4801 | 1 failed |
| M20 | kinetics_reference ch5 A 1.75e-10 -> 1.76e-10 | 3 failed |

Survivors M2, M3, M7, M8, M10, M11 (TRANSFER_SADDLE surface) and M18 (clean-room radii). Native-gated tests were skipped in Grok's sandbox, so some may be killed with the native kernel; next brief asks for kills on the native-free suite.
