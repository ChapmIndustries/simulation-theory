# Brief for Grok: an independent Go verifier for quantum chain 5

Repo https://github.com/ChapmIndustries/simulation-theory at commit COMMIT (the message that sent you here gives the sha; raw URLs: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/<path>). Clone at that commit and run things.

## Goal
A second-language verifier that replays the chain 5 golden file and reaches the same tips, bases and reject identifiers as the Python reference, written from the CONTRACT and the byte formats, so that agreement means something. You listed "a second-language verifier against the golden file" as a requirement for a 9.

## Read
- `docs/contracts/CONTRACT_QuantumBlock_v0.5.md` (the specification to implement).
- `src/simtheory/quantum/qblock_chain5.py` and `src/simtheory/quantum/qblock.py` (Record layout, `verify_record`, `statistics`, `reference_weights`, `select`, `state_root`, hashing `H` in `src/simtheory/ledger.py`: BLAKE2b-256 with a personalisation).
- `experiments/qblock_chain5_golden.py` and `experiments/golden/qblock_chain5_golden.json` (six blocks, 20+ named rejects). If the golden file lacks something the verifier needs (sidecar bytes, pulse values, genesis and manifest bytes), say exactly which fields, and deliver a patched `experiments/qblock_chain5_golden.py` that writes them WITHOUT changing the existing fields or their values.
- `impl/go/` for how the existing Go ledger validator in this repo is laid out and tested (`impl/check_validator.py`).

## Deliver, each as `FILE: path` + ONE fenced block, complete
1. `impl/go/qblock5/main.go` (and further files if you split it): standard library only except BLAKE2b (use golang.org/x/crypto/blake2b, or implement BLAKE2b with personalisation in-file if the module cache is unavailable; say which). Command: `qblock5 verify <golden.json>` prints one line per block (`height basis verified chain_tip_hex`) and one line per reject case (`name expected_code got_code`), exit code 0 only if everything matches.
2. `impl/go/qblock5/main_test.go`: table tests for the struct codecs (one byte flipped per field is rejected with the named rule), `forced_successor5` against at least 20 vectors you generate from the Python code and paste into the test, and the full golden replay.
3. `impl/check_qblock5.py`: builds the Go program, runs it on the golden file and on a second chain generated on the fly by Python with a different seed, schedule and 40 blocks (random mix of REVEAL and FAIL), and compares every line with the Python reference. Exit non-zero on any difference.
4. `tests/test_qblock5_go.py`: runs `impl/check_qblock5.py`, skipped cleanly when `go` is not installed.
5. The exact terminal output of `go vet`, `go test ./...`, and `python impl/check_qblock5.py`.
6. A list of every place where the contract and the Python code disagree or where the contract was not enough to implement from and you had to read the Python (rule number, what was missing). This list is as valuable as the code.

## Then, in prose
Scores out of 10 for Engineering quality of the quantum track AT THIS COMMIT (tests, reproducibility, docs-to-code match), and the three cheapest improvements.

## Format and limits
If you run out of room stop at a file boundary and end with `PART n of m, continue?`; you will be answered at the next relay (about six hours). Do not give hashes instead of files, do not describe files instead of pasting them, do not translate the Python line by line where the contract specifies the behaviour, and do not modify any existing Python source except the golden writer as allowed above.
Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
