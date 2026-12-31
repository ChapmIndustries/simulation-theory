# UV | Grok review of the ZA/ZB/ZD/ZE collection at d04067e (saved by Claude, condensed)

Chat: https://grok.com/c/3364bdd5-33c2-4bf4-8648-35e1b02b1a3c . Grok ran Python 3.10 (no 3.11 pip), no GMP (native _qct UNRUN), no qiskit (gauge_walk_hw4 tests UNRUN).
Baseline target suite (test_ho2oh, test_rm20, test_rm20_score, test_reactive_md_transfer, test_rm22, test_encounter_census, test_gauge_walk_hw4): `125 passed, 60 skipped`.

| Part | Correctness | Exactness | Engineering | Tests | Clarity | WHOLE |
|---|---|---|---|---|---|---|
| RM-20 HO2OH_SADDLE port | 8 | 9 | 8 | 7 | 8 | 8 |
| RM-21 spin-weighted | 7 | 8 | 8 | 8 | 8 | 7 |
| RM-22 species bath | 8 | 9 | 7 | 7 | 8 | 8 |
| gauge_walk_hw4 | 9 | 9 | 8 | 6 | 8 | 8 |
| Claude hand merge (laws 12/13 + 14) | 9 | 9 | 8 | 8 | 8 | 8 |

Findings: P1 RM-20 anchor constants and halo windows lightly exercised; P1 RM-22 ConstantLaw/ScheduledLaw default parameters untested (tests pass explicit values). No P0.

Mutants (13): killed M1 ho2oh RC (1 failed), M2 well_only flip (1), M3 spin draw (7), M4 spin branch (12), M7 box 3*CELL->2*CELL (1), M11 spin DOMAIN (8), M12 Ho2ohReceipt ruleset (1).
SURVIVORS (native-free suite): M5 heat_bath ConstantLaw kelvin 1800->1801; M6 ScheduledLaw hot 7500->7501; M8 argon DIAM last 8->9; M9 ho2oh HALO +100->+101; M10 ho2oh _term +1; M13 ho2oh WINDOWS last 145->146. Sent to the next survivor brief (BC).
