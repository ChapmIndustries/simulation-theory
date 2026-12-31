# GF | Grok review of the FA-FE collection (0ab0d45 vs dbc17ff)

Saved by Claude from https://grok.com/c/075dad39-5647-43b1-923d-577429f86f17 (2026-12-31, collected in the 4 PM ET run). Grok ran Python 3.11, no natives (no gmp headers in its sandbox). Baseline targeted set: 136 passed, 56 skipped.

| Part | correctness | exactness | engineering | tests | clarity | WHOLE |
|---|---|---|---|---|---|---|
| A law 21 ZELDOVICH_SADDLE | 9 | 9 | 8 | 9 | 8 | 8.5 |
| B RM-27d | 8 | 8 | 8 | 8 | 8 | 8 |
| C RM-32 | 7 | 7 | 7 | 8 | 7 | 7 |
| D FC tests and drafts | 8 | 8 | 8 | 8 | 8 | 8 |

Findings: P1 RM-31 case-7 forward slope 47% steeper than reference (temperature dependence is the main gap; GB/law 22 addresses it). P1 RM-27d 1000 K lifetime gate FAIL (only failed component). P1 RM-32 INCONCLUSIVE from self-heating (GA/RM-33 addresses it). P2 taper boundary cases untested; HEIGHT formula not derived in file. No P0.

Mutants on targeted set (tests/test_zeldovich_saddle.py test_rm31 test_rm30 test_zeldovich test_carbon_observer test_thermal_no test_ef_survivors test_law19_windows test_hho2_stationary):

| # | file | mutation | result |
|---|---|---|---|
| 1 | zeldovich_saddle | HEIGHT 11F -> 10F | 2 failed |
| 2 | zeldovich_saddle:30 | `3*Q//2 < r` -> `<=` | **SURVIVOR** |
| 3 | zeldovich_saddle:38 | early return ds 0 -> dr | 1 failed |
| 4 | zeldovich_saddle:71 | energy += 2v | 3 failed |
| 5 | zeldovich_saddle:92 | flip scale -1 -> +1 | 2 failed |
| 6 | carbon:713 | median `<=` -> `<` | 2 failed |
| 7 | carbon:705 | survival off-by-one | 3 failed |
| 8 | thermal_no:1076 | turnover 9 -> 8 | 3 failed |
| 9 | thermal_no:1066 | inventory other_N -1 | 7 failed |
| 10 | zeldovich_saddle:44 | taper switch `<=` -> `<` | **SURVIVOR** |
| 11 | zeldovich_saddle:77 | kick sign | 6 failed |
| 12 | zeldovich_saddle:46 | force ds -> 0 | 1 failed |
| 13 | carbon:707 | remaining extra decrement | 2 failed |

Survivors 2 and 10 are boundary-equality cases in the law-21 window and taper; next brief must kill them (or show them equivalent).
