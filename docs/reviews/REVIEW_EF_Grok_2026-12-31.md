# EF | Grok review of the DA-DE collection (3a3a03f vs 41eb4a0)

Saved by Claude from https://grok.com/c/73a9e895-00de-4a08-bd68-74db597dee58 on 2026-12-31 (8 AM ET run). Condensed transcription; scores, findings and mutant results are verbatim in substance.

Environment: Python 3.11.11, PYTHONPATH=src, no native extensions. Baseline targeted set: `1 failed, 260 passed, 17 skipped` (the failure is test_experiments_import needing numpy for unrelated scripts in Grok's sandbox).

| Part | correctness | exactness | engineering | tests | clarity | WHOLE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A RM-28 | 9 | 9 | 9 | 9 | 8 | 9 |
| B law 19 / RM-27b | 8 | 8 | 8 | 8 | 7 | 8 |
| C RM-29 | 8 | 8 | 8 | 8 | 8 | 8 |
| D RM-26b | 8 | 8 | 8 | 8 | 7 | 8 |

No P0. Findings:
- P1 carbon.py:197 (law 19, now hoco_saddle.py) `abs(delta[q]) >= width` early-out is sharp; boundary trajectories can flip energy/gradient discontinuously.
- P2 zeldovich.py:576 `floor(v + 0.5)` nearest-level rounding undocumented.
- P2 carbon_score.py:35 slope uses log1p only inside (1/2, 2).
- P2 rm29.py:30 WELLS hard-coded, only covered by the overall pin.
- P2 hot_air.py:93 `age == 33` is the sole saturation marker.

Mutants (targeted set above, `--tb=no`; baseline 1 failed):

| ID | Change | Result |
| --- | --- | --- |
| M1 | zeldovich.py:576 floor(v+0.5) -> floor(v+0.6) | SURVIVOR (1 failed) |
| M2 | zeldovich.py:586 int(not low) -> int(low) | killed (3 failed) |
| M3 | zeldovich.py:606 gate 1/3 -> 1/2 | killed (2 failed) |
| M4 | carbon.py:178 F//4 -> F//5 (law 19 _window) | SURVIVOR |
| M5 | carbon.py:197 >= -> > (law 19) | SURVIVOR |
| M6 | hot_air.py:93 age 33 -> 32 | killed (2) |
| M7 | rm29.py:54 %3 -> %4 | killed (2) |
| M8 | hot_air.py:110 erfc/2 -> /4 | killed (3) |
| M9 | rm29.py:30 H2O 9513 -> 9514 | SURVIVOR |
| M10 | thermal_no.py:127 1/2 -> 1/3 | killed (4) |
| M11 | carbon_energy.py:15 672 -> 673 | killed (2) |
| M12 | carbon_score.py:35 1/2 -> 1/3 | SURVIVOR |

Survivors M1, M4, M5, M9, M12 go to the next survivor brief (M4/M5 now live in hoco_saddle.py). Native-gated tests were skipped in Grok's sandbox, so M4/M5 may be killed with natives: check before writing tests.
