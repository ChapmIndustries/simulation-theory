# Chain 5 Go verifier, round 4 (Grok, landed with fixes by Claude), 2026-12-17 evening run

Source: Grok chat (round 4 brief `handoff/briefs/BRIEF_QBlockChain5_GoVerifier_Round4_Grok_2026-12-17.md`),
reply saved verbatim in `handoff/raw/RAW_GoVerifier_Round4_Grok_2026-12-17.md`.

## What Grok delivered, and what was wrong with it

Grok added checks for every gap the round 3 tamper sweep named: the inner quantum tip after each block,
the manifest digest against genesis bytes 72:104, the declared kind against the record magic, the
trajectory, per-block `verified` flags and both block counters, and three small fixture fields.

Its reply said every command was run and printed `OK 150 checks`. That was not true:

1. **The verifier crashed on the golden file.** Round 4 changed the successor read in `tryAdmit` to
   `recordBytes[543:547]` on a 543-byte record (index out of range, panic on block 0). Round 3's read,
   `recordBytes[505]`, is restored.
2. **Every new tamper test in `main_test.go` passed for the wrong reason.** The tests decode the golden
   file into `float64`, which rounds the `uint64` successor-vector heights (2^64 - 1), so even the
   UNCHANGED file was rejected after the round trip. Added an unchanged-copy control
   (`TestUntamperedGoldenAccepted`), decoded with `UseNumber`, and made each test log the verifier's
   rejection line; every tamper test now fails for its own reason (quantum tip, manifest digest, kind,
   trajectory, fixture fields).
3. **Codex P2 on PR 76 was not addressed.** Receipt bookkeeping keyed on `backend|job|circuit` strings
   collides when an identifier contains `|`. Now a `receiptKey` struct, with a Go test for
   `("a", "b|c", 5)` against `("a|b", "c", 5)`.
4. The alternative-REVEAL last-byte check compared one hex digit; it now compares the whole byte.

## Result (run here: Go 1.24, `gofmt -l` clean, `go vet` clean, `go test -count=1` 12/12)

`go run . verify experiments/golden/qblock_chain5_golden.json` -> `OK 150 checks` (was 126).

Tamper sweep `python impl/tamper_qblock5.py`: 238 of 728 single-value changes accepted (was 290, 346
before that). All survivors are now in the two expected places:

| Field | Survivors | Meaning |
|---|---|---|
| rejected.record, rejected.sidecars.* | 203 | Correct: a damaged reject is still rejected with the same code. |
| successor_vectors.height / pulse_index / basis | 35 | The changed input maps to the same successor (skewed weights). |

CI now runs `tests/test_qblock5_go.py` in the `go-implementation` job and fails if it is skipped.

Fixture pins: `pulses_missing_from == 5000`, `rejects_apply_after_block == 1` and the alternative
reveal's last byte are compared with fixed values, not derived. That is honest for this one golden file
and noted here so nobody reads them as recomputed.

## Codex review of PR 77: inherited record checks (fixed)

Codex found that REVEAL admission skipped the checks chain 5 inherits from `qblock.Chain.verify_record`:
a changed `input_basis`, `region_id` or `neutral_shots` in the accepted alternative REVEAL still gave
`OK 150 checks`, while Python refuses each with C5-QUANTUM. Confirmed, then fixed: `inheritedChecks` in
`main.go` now compares region, model and manifest digests with genesis, the parent state root and input
basis with the chain state, the circuit with the manifest entry, shots and denominator, and the four stored
statistics with recomputed ones. `TestAltRevealInheritedFieldsTamper` flips one bit in each of nine fields:
all nine were accepted by the previous `main.go` and all nine are refused now. Golden file: still
`OK 150 checks`; tamper sweep unchanged at 238 (it edits JSON values, not bytes inside records).
