# DF | Grok review of the CA-CE collection (8ca7460 vs 7aa4880)

Saved by Claude from https://grok.com/c/2a117d0b-478c-45c4-bebc-2e8207f747cd on 2026-12-31 (condensed; scores, findings and mutant results transcribed exactly).

Baseline targeted suite (Python 3.11, native extensions absent): `253 passed, 27 skipped`.

| Part | correctness | exactness | engineering | tests | clarity | WHOLE |
|---|---|---|---|---|---|---|
| A RM-26 hot-air box | 8 | 9 | 8 | 9 | 8 | 8 |
| B RM-27 carbon law 18 | 7 | 8 | 8 | 8 | 8 | 8 |
| C CB erratum, zeldovich_ref_v2, hw4 preflight | 9 | 9 | 9 | 9 | 8 | 9 |

No P0/P1. P2: hot_air.library() needs little-endian + native _air_box.so (tests skip); thermal_no geometry loop slow for larger boxes; carbon PARAM perturbations invisible to tolerances; nitrogen MASS/KINDS coupling; hw4 review_for conjunction (guarded by tests). Witnessed flag confirmed: no submit path without witnessed, physical_ok and approved all True.

Mutants (failure counts from Grok's summary lines; SURVIVOR = suite passed):

| # | file | change | result |
|---|---|---|---|
| 1 | heat_bath._accepted | `u >= _grid(k)` -> `u > _grid(k)` | SURVIVOR |
| 2 | carbon A0 | 44192422881 -> 44192422882 | SURVIVOR |
| 3 | carbon.table | `< len(PARAM)` -> `<=` | 1 failed |
| 4 | nitrogen._drift | `> Q*Q` -> `>= Q*Q` | SURVIVOR |
| 5 | carbon LAW | 18 -> 19 | 1 failed |
| 6 | carbon C | 3 -> 4 | 2 collection errors |
| 7 | heat_bath._probability | `>> 96` -> `>> 97` | 23 failed |
| 8 | heat_bath._accepted | `u < _probability` -> `<=` | SURVIVOR |
| 9 | carbon MASS | 12288 -> 12289 | 12 failed |
| 10 | heat_bath._mass_parameters | 16*scale -> 15*scale | 1 failed |
| 11 | carbon.radial | `r < 0` -> `r <= 0` | SURVIVOR |
| 12 | hw4_preflight.review_for | `and physical_ok` -> `or` | 6 failed |
| 13 | hot_air.audit | `<= air.DEN` -> `<` | 1 failed |
| 14 | zeldovich_ref_v2.nearest | ties-to-odd | 1 failed |

Survivors: M1, M2, M4, M8, M11 (27 native-gated tests skipped in Grok's sandbox).
