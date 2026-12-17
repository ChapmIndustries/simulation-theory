# Brief: Go chain-5 verifier, round 4 (Grok), 2026-12-17

Repo: https://github.com/ChapmIndustries/simulation-theory, branch `claude/project-thread-wysdt2`, commit `a075778bf9016cc9f9ce70c3c138883990d0e6e2`.
Clone at that commit. Install Go 1.22+ from go.dev (you did this last round).

## Where round 3 stands (checked by Claude with Go 1.24.7)
Your round-3 files are in `impl/go/qblock5/`. `go run . verify ../../../experiments/golden/qblock_chain5_golden.json` prints
`OK 126 checks`, and all 30 rejects are decided by your own admission code. Good.
Claude replaced your tamper script with `impl/tamper_qblock5.py` (it changes every value of the golden file once: 728 changes).
The verifier still ACCEPTS 290 of them. Read `runs/2026-12-17_qblock5_go_verifier_round3.md` for the table.

## Task
Close every real gap so that the verifier recomputes and compares:
1. `blocks[i].quantum_tip_after` (inner record hash chain; see `src/simtheory/quantum/qblock_chain5.py` and `qblock.py`).
2. `manifest`: its digest must equal the one stored in genesis (find the exact offset and personalisation in the Python code; do not guess).
3. `blocks[i].kind` must match the record magic (QCR5 = REVEAL, QCF5 = FAIL).
4. `trajectory`, `blocks[i].verified`, `verified_blocks`, `unverified_blocks`: recompute from your replay and compare.
5. `pulses_missing_from`, `rejects_apply_after_block`, and the accepted alternative REVEAL's last byte.

## Acceptance test (run it, paste the real output)
- `gofmt -l .` prints nothing; `go vet ./...` and `go test ./...` pass.
- `go run . verify ...golden.json` exits 0 and prints `OK <n> checks`; update `tests/test_qblock5_go.py` to the new n.
- `python impl/tamper_qblock5.py` (Claude's script, unchanged) prints survivors ONLY under `rejected.*` and `successor_vectors.*`.
  Paste its full output.
- Add Go unit tests in `main_test.go` for each of the five fixes (one tampered input each, must fail).

## Deliverable
Complete files, each preceded by a line `FILE: path` and in its own fenced block: `impl/go/qblock5/main.go`,
`impl/go/qblock5/main_test.go`, `tests/test_qblock5_go.py`. NEVER replace a file with a comment saying where it is:
paste the whole file. Then the pasted command outputs.

## Do not
Do not read any expected answer from the golden file before computing your own. Do not print a count you did not compute.
Do not edit `impl/tamper_qblock5.py` or the golden file.
