# Review: schwinger-n4-v2 FREEZE/AMEND, PR 49 merge, quantum re-score | Grok 2026-12-24

Saved by Claude from Grok's chat (brief OA, https://grok.com/c/c19613a4-c52b-4f97-b1e6-f88200d1aa50); lightly
condensed, findings and numbers verbatim. Grok worked in a clean clone at commit 8d2e6897 (PR 104).

## 1. Protocol read of the v2 draft: FREEZE (no edits)
- Device rule: accepts Claude's choice (v1's fewest-pending-jobs rule, `ibm_kingston` excluded) over Grok's own
  earlier "lowest two-qubit error" proposal: the error field differs between Heron families (CZ vs ECR), so that
  rule would need a parsing decision made after seeing calibration data. The exclusion is written before any v2
  counts exist; the checker rejects a record whose eligible list contains an excluded device.
- Fields: only id, status, selection, exclude, prior, reading differ from v1; every scientific constant is identical.
- Integrity: excluded device in the eligible list fails `_backend_problems`; v1 records do not verify under v2;
  v1 is closed (`CLOSED`, `closed()`, refusal in `run_hardware`); v2 refused hardware until frozen.
- Reading text does not over-claim (PASS = "one more device and calibration", does not undo v1 FAIL; FAIL does
  not show the model or circuit wrong; either result published).

## 2. PR 49 merge check
3-way merge intact; v1 hash `12da7e5a...d2fb` recomputed. `pytest tests/test_schwinger_v1.py
tests/test_schwinger_v2.py tests/test_schwinger_run.py`: 34 passed. `--check` of the archived Kingston run:
FAIL as registered (single miss test A at tick 4).
Killer tests `tests/test_schwinger_v2_grok.py` (5): pass on unchanged code; dropping the exclude clause fails 2,
making `closed()` always False fails 1. (Claude re-ran this mutant harness here and got the same result.)

## 3. WHOLE quantum-integration score: 7.5 / 10
Hardware history: 2026-12-12 walk ibm_fez PASS; 2026-12-13 walk replication ibm_kingston PASS; 2026-12-13
phase witness v1 ibm_kingston FAIL; 2026-12-14 phase witness v2 ibm_fez PASS; 2026-12-23 Schwinger v1
ibm_kingston FAIL (16 of 17). Protocol stack exercised on hardware five times. Not higher because: free
Open-plan Heron r2 devices with no mitigation; modest depth; Schwinger 0 of 1; no third device or larger system
or registered classical-noise-model comparison.
What a 9 needs: another independent device (or a second Schwinger registration passing on a different device)
under the same frozen margins, plus a registered demonstration that the same circuits fail on a classical noise
model of comparable strength, or a deeper / higher-shot run with the identical protocol.
