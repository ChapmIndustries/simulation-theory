# Go chain-5 verifier, round 3 (Grok), checked here 2026-12-17

Source: Grok, chat "Execute Go Verifier Brief from Repo" (the second of two round-3 chats);
raw reply in `handoff/raw/RAW_QBlockChain5_GoVerifier_Round3b_Grok_2026-12-17.md`.
The other round-3 chat delivered no `main.go` (a comment stood in for the file) and is not used.

## What was run here (Go 1.24.7)

- `gofmt -l .` listed `main.go`; formatted here with `gofmt -w` (whitespace only).
- `go vet ./...` clean; `go test ./...` ok.
- `go run . verify ../../../experiments/golden/qblock_chain5_golden.json` exits 0 with `OK 126 checks`.
  Grok's test expected 125; corrected to 126 here.
- Every one of the 30 rejects is decided by the verifier's own admission path and must equal the golden
  code, or the run exits 1 (a changed `rule` field in the golden file is now caught: 0 survivors, was 9).
- Grok's tamper script tried two mutations and then printed "all other fields are covered" as a constant.
  It was replaced with `impl/tamper_qblock5.py`, which changes every scalar in the golden file
  (728 mutations) and lists the ones the verifier still accepts.

## Tamper result (728 mutations, 290 accepted)

| Field | Survivors | Meaning |
|---|---|---|
| rejected.record, rejected.sidecars.* | 203 | Correct: a damaged reject is still rejected with the same code. |
| successor_vectors.height / pulse_index / basis | 35 | Mostly correct: the changed input happens to map to the same successor (weights are skewed, up to 53 %). |
| blocks.quantum_tip_after | 18 | GAP: the inner record hash is not recomputed and compared. |
| trajectory, blocks.verified, verified_blocks, unverified_blocks | 26 | GAP: summary fields are not checked against the replay. |
| manifest | 3 | GAP: the manifest digest is not compared with the one in genesis. |
| blocks.kind | 2 | GAP: the declared kind is not compared with the record magic. |
| pulses_missing_from, rejects_apply_after_block, alternative reveal byte | 3 | GAP, small. |

Round 2 left 346 survivors, including all block sidecars and 9 changed reject codes; round 3 closes those.
The remaining gaps go back to Grok as round 4.
