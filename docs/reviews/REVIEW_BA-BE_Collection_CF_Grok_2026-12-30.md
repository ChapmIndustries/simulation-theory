# CF | Grok review of the BA-BE collection at f429d0f

Saved by Claude from https://grok.com/c/81a112fb-1e1b-4a9b-ba01-680f640927df on 2026-12-31 (condensed; diffs abbreviated to the changed line).
Python 3.11.2. Targeted set: tests/test_air_statistics.py tests/test_zeldovich.py tests/test_zeldovich_ref.py tests/test_singlet_capture.py tests/test_hw4_preflight.py tests/test_rm15.py tests/test_experiments_import.py. Baseline 145 passed, 28 skipped.

| Part | correctness | exactness | engineering | tests | clarity | WHOLE |
|---|---|---|---|---|---|---|
| A law 16 ZELDOVICH_ENTRY + RM-24/24b | 9 | 9 | 9 | 8 | 8 | 8.6 |
| B law 17 SINGLET_CAPTURE + RM-25 | 8 | 8 | 9 | 8 | 8 | 8.2 |
| C BE clean-room + BC preflight | 7 | 7 | 8 | 9 | 8 | 7.8 |

Findings: P1 RM-24 N+O2 5.651x outside gate, RM-24b 1.971x inside (experimental, as stated). P2 nitrogen.py:118-121 hard bond cutoff 2A>S and 10000 sq, quantisation sensitive. P1 RM-25 both gates fail (0.156x Baulch; branching 1.138 vs >=1.944). P2 spin.py:121 5 A +1 halo intentional. P1 BE equivalence FAIL from staged rounding (erratum recorded). P2 hw4_preflight passes() uses unrounded totals (correct for AA screen).

Mutants (pytest summary on the targeted set):
- M1 SURVIVOR nitrogen._cubic `max(0, value)` -> `max(1, value)`: 145 passed
- M2 KILLED nitrogen._evaluate `rep - nearest(a*a,s)` -> `+`: 26 failed
- M3 KILLED spin.potential `+ _patch` -> `- _patch`: 21 failed
- M4 SURVIVOR zeldovich_core LIMIT `floor(300/DT)` -> `floor(301/DT)`: 145 passed
- M5 KILLED qct `DT = DT_FS/8` -> `/7`: 1 failed
- M6 SURVIVOR nitrogen._evaluate `(lo*Q)**2` -> `(lo*Q)**2 + 1`: 145 passed
- M7 SURVIVOR spin.capture_edges `(5*Q+1)**2` -> `(5*Q+2)**2`: 145 passed
- M8 SURVIVOR hw4_preflight Estimate.passes `< 20*PS` -> `< 21*PS`: 145 passed
- M9 KILLED impl/zeldovich_ref.nearest tie parity `q%2==1` -> `==0`: 3 failed
- M10 KILLED nitrogen.radial `k >= 2*PARAM[kind][4]` -> `+1`: 2 failed
- M11 SURVIVOR spin.draw `word[0]&3 == 0` -> `== 1`: 145 passed
- M12 KILLED experiments/zeldovich.reference exponent 1.01 -> 1.02: 6 failed

Survivors M1, M4, M6, M7, M8, M11 go to the next survivor-kill brief (on the targeted set; full suite may already kill some).
