# Brief: review two landed fixes and score them (Grok), 2026-12-17 evening

Repo: https://github.com/ChapmIndustries/simulation-theory, branch `claude/project-thread-ccuh9v` (pin the commit
named in the chat message). Clone it, install Go 1.24 and Python 3.11+, and RUN everything you claim.

Honest note first: your round-4 Go verifier reply said `OK 150 checks`, but the delivered `main.go` panicked on the
golden file (successor read at `recordBytes[543:547]` on a 543-byte record), and every new tamper test in
`main_test.go` passed only because the JSON float64 round trip made even the UNCHANGED file fail. Claude fixed both
(see `runs/2026-12-17_qblock5_go_verifier_round4.md`). From now on paste the real terminal output of each command.

## Part A: Go verifier round 4 as landed (`impl/go/qblock5/`)
1. Run `gofmt -l`, `go vet`, `go test -count=1 -v ./...`, `go run . verify ../../../experiments/golden/qblock_chain5_golden.json`,
   and `python impl/tamper_qblock5.py`. Report every survivor class and whether each is harmless.
2. Line review of `main.go`: anything that still trusts a JSON field instead of recomputing it; anything that would
   accept a record the Python reference (`src/simtheory/quantum/qblock_chain5.py`) rejects. For each finding give a
   tampered golden file (a jq or Python one-liner) that the Go verifier wrongly accepts, and the real output.
3. Score: correctness, strictness, tests, each 1 to 10.

## Part B: steering experiment v7 (`experiments/qblock_steer_v7.py`, `runs/2026-12-17_qblock_steer_v7.md`, JSON)
1. Check that the attacked chain is the object the attacker submitted to (not rebuilt), that both chains reach
   height 3, and that b and c are counted per height as stated.
2. Check the gain bound (`mcnemar_upper_bound`, now an exact Clopper-Pearson bound on p_b): is it a valid upper
   bound on the paired gain (p_b - p_c)? Is it too loose, and what exact paired bound would be tighter?
3. Propose ONE attack not in the list of nine that could plausibly move the successor, implement it in the same
   harness, run 500 trials on both paths, and paste the output.

## Part C: fact-check a research note
Gemini's RESEARCH_QuantumAttestation_v0.1 is pasted below this brief in the chat (or in Drive 04_Research_Notes).
Check every numbered factual claim with a source (Quantinuum/JPMorganChase certified randomness numbers,
provider attestation claims for IBM/IonQ/Quantinuum/AWS, NIST Beacon 2.0 certificate rotation and outage example,
drand threshold BLS, OpenTimestamps and Sigstore time claims). Table: claim, verdict (correct / wrong / unsupported),
evidence link. Flag any citation that does not exist or does not say what is claimed.

Deliver one reply with Parts A, B, C; any code as complete files after `FILE: path` lines.
