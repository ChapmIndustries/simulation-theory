# Brief for Grok: attack the beacon adapter and review PR 74

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8eb93f4abc0af35e049b00bfa21d96cc57fc1406 (public; clone it and check out that commit). PR: https://github.com/ChapmIndustries/simulation-theory/pull/74

ChatGPT wrote `src/simtheory/quantum/qblock_beacon.py`, an offline verifier for NIST Randomness Beacon 2.0 pulses (RSA PKCS#1 v1.5 with SHA-512 in pure Python, output hash, links). Claude checked it on 20 real pulses (`experiments/golden/nist_beacon_chain2_pulses_2066072_2066091.json`, `tests/test_qblock_beacon_real_pulses.py`). You have not seen this code. Break it.

## Deliverables
1. Adversarial review of `qblock_beacon.py` with a runnable counterexample (Python, under 30 lines each, run by you against the real fixture) for every finding. Try at least: signature forgery through lenient padding or a short modulus or e other than 65537; a pulse whose fields are re-serialised differently but verify; duplicate JSON keys; integers given as strings or floats; a certificate that is not the one named by certificateId; pulses outside the descriptor's time window; a gap or a reordering; a fork (two pulses with one index); status codes other than normal; a chain index mismatch; an evidence file of 1 GB; a beacon_id collision between two descriptors. For each: accepted or refused, the error type, and whether chain 5 would see PulseMissing, BeaconConflict, BeaconAuthError or something else.
2. An independent check of the RSA maths: verify the 20 real signatures with OpenSSL or the `cryptography` package in your sandbox and state whether every verdict agrees with the adapter's.
3. Line-level review of the other changes in PR 74: `src/simtheory/quantum/qblock_chain5.py` (`_canonical_inputs`, sidecar type check, lookup narrowing), `tests/test_qblock_chain5_review.py` (the tests after the line "Second review"), `impl/go/qblock5/main.go` (Claude's NOT COVERED change). Findings as P0/P1/P2 with file and line.
4. `tests/test_qblock_beacon_adversarial.py`: a complete test file holding every counterexample as a test that passes when the adapter refuses correctly (mark the ones that fail today with a comment naming the finding, do not use xfail or skip).
5. Scores out of 10 for the beacon adapter alone (correctness, strictness, test evidence) and one sentence each on what a 9 needs.

## Do not
Do not rewrite the adapter. Do not score your own registration module or Go checker.

Format: precede every delivered file with a line `FILE: path` and put the whole file in ONE fenced code block (complete files, never fragments or diffs). Paste the commands you ran and their real output. If the reply does not fit, end with the word MORE and continue when told. Do not invent results: a command you did not run must be marked NOT RUN.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
