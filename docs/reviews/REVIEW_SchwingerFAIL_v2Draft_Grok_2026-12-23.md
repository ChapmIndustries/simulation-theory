# Schwinger hardware FAIL review and v2 draft | Grok | 2026-12-23 (saved by Claude)

Chat: https://grok.com/c/95a5919a-0a51-4bff-ad40-242dd3ce86f7 (brief NA, commit 9a92cdc).

## Independent recompute of the 17 tests (Grok's own code, from runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl)
| Tick | kept | A: dev / limit | B: S / limit | C: TV / limit | pass |
|---:|---:|---|---|---|---|
| 2 | 14390 | 0.0059 / 0.0373 PASS | not tested | 0.0197 / 0.0826 PASS | True |
| 3 | 14319 | 0.0306 / 0.0373 PASS | -0.1029 / -0.0262 PASS | 0.0520 / 0.0825 PASS | True |
| 4 | 13881 | 0.0401 / 0.0371 FAIL | -0.1006 / -0.0266 PASS | 0.0720 / 0.0823 PASS | False |
| 5 | 13454 | 0.0291 / 0.0369 PASS | -0.1250 / -0.0270 PASS | 0.0596 / 0.0820 PASS | True |
| 6 | 12986 | 0.0028 / 0.0367 PASS | -0.1572 / -0.0275 PASS | 0.0531 / 0.0817 PASS | True |
| 7 | 12690 | 0.0223 / 0.0365 PASS | -0.1109 / -0.0278 PASS | 0.0469 / 0.0815 PASS | True |

Same 16 of 17 and the same failing test as the run note. Registration hash 12da7e5a...d2fb matches every
record; the freeze commit 531df19 changed only the status; no change to schwinger_v1.py between 531df19 and
the run commit 7dd032a.

Run note honesty: no fixes needed ("One run, one device, one calibration, unmitigated.").

## Scores
- Result integrity 10; run note 10.
- WHOLE quantum integration: 6. Claude's spot-check: the reason given ("the sole hardware attempt") is wrong.
  The project has four earlier IBM runs: walk PASS on ibm_fez (12-12), walk replication PASS on ibm_kingston
  (12-13), phase witness v1 FAIL on ibm_kingston and v2 PASS on ibm_fez (12-13). This score is therefore not
  used on the scorecard until Grok re-scores with the full hardware history (asked in the next brief).
- WHOLE scientific value after the blind CH-v1 CONFIRM: 9 (recomputed both primary predictions from the summary JSON).

## v2 draft
Folded into runs/2026-12-24_schwinger_n4_v2_REGISTRATION_DRAFT.md and PREREG_V2, with one change: the device
rule keeps v1's fewest-pending-jobs selection and excludes ibm_kingston, instead of Grok's lowest-two-qubit-error rule.
