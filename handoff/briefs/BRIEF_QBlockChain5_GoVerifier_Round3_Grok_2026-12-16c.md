# Brief for Grok: make the Go chain 5 checker a real independent verifier (round 3)

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8eb93f4abc0af35e049b00bfa21d96cc57fc1406 (public; clone it and check out that commit).

Your round 2 checker (`impl/go/qblock5`) compiled and matched tips, next states and all 72 successor vectors. But for a reject it could not decide it executed `code = rc.Rule`, that is, it took the answer from the file. Claude removed that. At this commit it decides 21 of 30 rejects and prints the other 9 as NOT COVERED. Read `runs/2026-12-16_qblock_beacon_go_second_review.md` section 2 for the tamper test: changes to sidecars, the manifest, the accepted alternative REVEAL and `quantum_tip_after` were NOT caught.

## Deliverables (complete files)
1. `impl/go/qblock5/main.go` (and `go.mod`, `main_test.go`): implement the whole admission of contract `docs/contracts/CONTRACT_QuantumBlock_v0.6.md` section 3.0 for REVEAL: parse the 543-byte embedded record (`src/simtheory/quantum/qblock.py`, Record), embedded height and parent, receipt reuse, statistics and acceptance on the histogram with the reference weights, verdict, forced successor and successor root, manifest lookup of the circuit, the three sidecar hashes, shot count, and the inner record hash (`quantum_tip_after`). Replay the six blocks THROUGH this admission function (round 2 only hashed them). Parse the genesis and manifest bytes and check the manifest digest in the genesis.
2. No fallback of any kind: the program must never read `rule`, `chain_tip_after`, `basis_after` or any expected value before it has computed its own. NOT COVERED must be 0 and the program must print `OK <n> checks`.
3. `impl/go/qblock5/tamper_test.go` or a Python script `impl/tamper_qblock5.py`: change every value in the golden file one at a time (flip one hex digit, add 1 to an integer) and run the verifier. List every change that is NOT detected and say for each why that is legitimate (for example the `note` text) or fix it. Target: only `note`, `contract` and `name` fields survive.
4. Update `tests/test_qblock5_go.py` to the new counts.
5. A list of every rule you had to take from the Python source because contract v0.6 did not state it (this goes into contract v0.7).

## Acceptance test Claude will run
`cd impl/go/qblock5 && gofmt -l . && go vet ./... && go test ./... && go run . verify ../../../experiments/golden/qblock_chain5_golden.json`, then grep your main.go for `rc.Rule` used as a value to assign, then the tamper script.

## Do not
Do not change the golden file or any Python source. Do not use packages outside the Go standard library.

Format: precede every delivered file with a line `FILE: path` and put the whole file in ONE fenced code block (complete files, never fragments or diffs). Paste the commands you ran and their real output. If the reply does not fit, end with the word MORE and continue when told. Do not invent results: a command you did not run must be marked NOT RUN.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
