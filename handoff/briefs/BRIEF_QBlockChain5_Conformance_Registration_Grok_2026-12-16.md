# Brief for Grok, ROUND 6: chain 5 against its contract, plus the registration record

Repo https://github.com/ChapmIndustries/simulation-theory at commit COMMIT (the message that sent you here gives the sha; use it in every raw URL: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/<path>). Clone at that commit and RUN things; do not reason from memory of your own draft, the landed files differ.

## Read first
- `runs/2026-12-16_qblock_chain5_beacon_schedule.md` (what we reran, what we changed in your code and why, the schedule-grinding measurement, open limits).
- `src/simtheory/quantum/qblock_chain5.py`, `tests/test_qblock_chain5.py`, `tests/test_qblock_chain5_mutants.py` (note the runner: control run on the unchanged module, real pytest arguments, an unimportable mutant FAILS; use this runner for every mutant file from now on).
- `docs/contracts/CONTRACT_QuantumBlock_v0.5.md` (ChatGPT, written from the design, not from your code).
- `experiments/qblock_genesis_grind_v5.py`, `tests/test_qblock_genesis_grind_v5.py`.

## Deliverable 1: conformance audit (table)
One row per numbered MUST / MUST NOT rule in sections 2, 3 and 7 of the contract: rule number, one-line paraphrase, the code line(s) in qblock_chain5.py that enforce it, the test that would fail if it were removed, and a verdict: CONFORMS / CODE MISSING / TEST MISSING / CONTRACT WRONG (say which is right and why). Check reject identifiers and their ORDER of evaluation against the contract. Run the code to confirm each CODE MISSING claim with a three-line script and paste its output.

## Deliverable 2: `tests/test_qblock_chain5_conformance.py`
Every conformance vector the contract lists in section 7 (Q5-01 ... to the last one) as one real test each, named `test_q5_NN_<slug>`, asserting the exact reject identifier. Where the code does not conform, write the test for what the CONTRACT says and mark it `@pytest.mark.xfail(strict=True, reason="code does not conform: ...")` so we can see the gap; do not bend the test to the code.

## Deliverable 3: `src/simtheory/quantum/qblock_registration.py` + `tests/test_qblock_registration.py` + `tests/test_qblock_registration_mutants.py`
The remedy for schedule grinding (contract findings P1-Q5-01, P1-Q5-02, P1-Q5-09). Design:
- `Registration`: fixed little-endian struct, magic `QRG5`, version, experiment_id (32 bytes), beacon_id (32 bytes: hash of the beacon's name and verification key or URL), genesis_hash (32), start_pulse u64, stride u64, horizon u64 (number of heights the experiment will run, >= 1), anchor_pulse_index u64, anchor_pulse_value (64). Canonical bytes, `hash()` under a new personalisation of at most 16 bytes, `from_bytes` rejecting trailing bytes and non-canonical encodings.
- `anchor_pulse` is a beacon pulse that already existed when the registration was written: it proves the registration is NOT OLDER than that pulse. `check_registration(reg, pulse_lookup, published_before_pulse)` must reject unless: anchor value matches the lookup; `published_before_pulse` (the latest pulse index that existed when the registration became public, supplied by whoever checks the public record, e.g. from the timestamp of the pushed git commit) is < start_pulse + stride (the first selecting pulse); anchor_pulse_index <= published_before_pulse; start_pulse, stride, horizon in range.
- `open_registered_chain(reg, genesis, manifest, pulse_lookup, published_before_pulse) -> Chain5` that refuses a genesis whose hash differs from the registration, and a wrapper `RegisteredChain` (or a function) that refuses any append beyond `horizon` and refuses a second registration for the same (experiment_id) with different contents (`RegistrationBook.add` raising on conflict, returning silently on an identical re-add).
- State plainly in the module docstring what this does NOT prove (the checker must be told `published_before_pulse` by someone who looked at an external timestamp; the beacon itself is still trusted).
- At least 30 real tests (one per field per reject, boundary cases at start_pulse + stride - 1 / exactly / + 1, horizon exactly and + 1, conflict and identical re-add) and at least 20 mutants with the runner described above.

## Deliverable 4: extend `experiments/qblock_genesis_grind_v5.py`
Add a third column: a chooser who grinds over 16 schedules but must pass `check_registration` with `published_before_pulse` fixed BEFORE any candidate's first selecting pulse. It must reproduce the "blind" share (about 0.22), measured on 2,000 trials through the real registration code, and print the table. Keep the existing two columns and the JSON output; add the new column to it.

## Deliverable 5: prose
a. Whole Quantum dimension score out of 10 for the repo AT THIS COMMIT (chain 5 landed with the fix, grinding measured, contract v0.5 proposed), with the same four sub-scores as last time (hardware evidence, ledger integration, adversarial integrity, reproducibility). Last time you gave 4, 5, 3, 6, whole 4, at commit 0efb1d1. Say what moved each number and by how much, and list in order the three cheapest things that would raise the whole score most. Your own code does not earn points for existing; score what the repo proves.
b. You wrote "No hardware run is in the repo". Check `runs/` and `docs/research/` for the IBM Fez and Kingston runs (quantum walk, phase witness) and say exactly what hardware evidence exists and what it does and does not cover.
c. The cheapest honest hardware experiment for chain 5: which circuit from the frozen set, how many shots and seconds of QPU time on IBM Heron, what the pass rule is, and what would count as a registered failure. We have about 450 seconds of QPU time, about 80 of them reserved.

## Format
Each file as `FILE: path` on its own line followed by ONE fenced block with the COMPLETE file. Order: deliverable 3 files, then 2, then 4, then 1 and 5. If you run out of room stop at a file boundary and end with `PART n of m, continue?`; you will be answered at the next relay (about six hours), so fill each part. Paste the exact terminal output of ruff, mypy --strict and pytest for the new files at the end.

Do not: give sha256 lines instead of files, describe files instead of pasting them, add tests that cannot fail, count tests inside a test, weaken an assertion to kill a mutant, or modify chains 3, 4 or qblock.py.
Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
