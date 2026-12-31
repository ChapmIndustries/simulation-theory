# FF | Grok review of the EA-EE collection (5d05fd0 vs c5280d9)

Saved by Claude from https://grok.com/c/1c4d75e9-f036-4be9-96ea-90376034d05d on 2026-12-31 (12 PM ET run). Condensed transcription; scores, findings and mutant results are verbatim in substance.

Environment: Python 3.11, built `_carbon.so` (and `_carbon_db.so` copy); could not build `_air_box.so` (no gmpxx.h). Baseline targeted set with the carbon native: `315 passed, 19 skipped in 24.80s` (without native: 292 passed / 42 skipped).

| Part | correctness | exactness | engineering | tests | clarity | WHOLE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A law 20 HOCO_PATH / RM-27c | 8 | 9 | 8 | 7 | 6 | 7.6 |
| B RM-26c hot-air NO | 8 | 8 | 7 | 7 | 7 | 7.4 |
| C single Zeldovich reference | 8 | 9 | 8 | 8 | 7 | 8.0 |
| D RM-30 reverse Zeldovich | 7 | 8 | 7 | 7 | 7 | 7.2 |

No P0. P1 (A): the code implements the registered failing construction (slope gate FAIL recorded). P1 (D): law 16 reverse rates not detailed-balanced (recorded). P2: native-gated tests (air box, zeldovich native) stayed skipped in Grok's sandbox; dense constants in hoco_path hard to audit without the run notes.

## Mutants (13, all killed, none SURVIVOR, none UNRUN)

| ID | Target | Change | Summary line |
| --- | --- | --- | --- |
| M1 | hoco_path `_basin` | `5*F//2` -> `5*F//3` | 1 failed, 314 passed, 19 skipped |
| M2 | hoco_path taper | `win == F` -> `win != F` | 3 failed, 312 passed, 19 skipped |
| M3 | hoco_path pulse | 4096 -> 2048 | 9 failed, 306 passed, 19 skipped |
| M4 | hoco_saddle motif sign | `+=` -> `-=` | 12 failed, 303 passed, 19 skipped |
| M5 | hot_air age bound | 33 -> 32 | 1 failed, 314 passed, 19 skipped |
| M6 | hot_air energy band | `*10` -> `*5` | 3 failed, 312 passed, 19 skipped |
| M7 | zeldovich_ref halo | `<=` -> `<` | 3 failed, 312 passed, 19 skipped |
| M8 | qct reduced mass | `+1` | 4 failed, 34 passed, 11 skipped (rm30+zeldovich subset) |
| M9 | hoco_path mix | 2 -> 3 | 9 failed, 17 passed (hoco_saddle subset) |
| M10 | hoco_path depth | `//4` -> `//5` | 1 failed, 25 passed (subset) |
| M11 | hoco_path radial win | `win` -> `win+1` | 1 failed, 25 passed (subset) |
| M12 | carbon ea_seed | `+1` | 1 failed, 50 passed (carbon subset) |
| M13 | zeldovich_core channel | `case` -> `case+1` | 1 failed, 10 passed, 5 skipped (rm30 subset) |

Claude note: lower of the two outside reviews is what counts for scoring; WHOLE here 7.2-8.0.
