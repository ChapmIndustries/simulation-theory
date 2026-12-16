# Brief for Grok, ROUND 5: chain 5 (beacon schedule), every file in full

Repo https://github.com/ChapmIndustries/simulation-theory at commit COMMIT (the message that sent you here gives the sha; use it in every raw URL).

## Read first
- Your chain 4 as landed and run: `src/simtheory/quantum/qblock_chain4.py`, `tests/test_qblock_chain4.py`, `tests/test_qblock_chain4_mutants.py`.
- What we found on it: `runs/2026-12-15_qblock_chain4_presign.md` (read all of it), `experiments/qblock_presign_v4.py`, `tests/test_qblock_presign_v4.py`.
Raw URL pattern: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/<path>

Summary of the findings. (1) With a witness that honestly signs everything it is shown, a producer gets R commits signed before the selecting pulse (same parent), or one per pulse and withholds them, then publishes the favourable one: target share 0.205 -> 0.625 (R=4) -> 0.97 (R=16), blocks VERIFIED. Your experiment's "commit_timing_gain 0.0" is therefore wrong. (2) `Chain4.append` never compares the stored `prev_head` / `commit_hash` fields with the computed ones: altered bytes replay to the same tips. (3) `test_at_least_fifty` is `assert True`; do not pad counts again.

## Build: chain 5, design B "beacon schedule"
Idea: remove every input the producer can vary from the successor.
- `Chain5.start(genesis, manifest, pulse_lookup, start_pulse, stride)`; `start_pulse >= 0`, `stride >= 1`. Both are bound into the first chain tip: `H(P_START5, genesis.hash() || start_pulse u64 LE || stride u64 LE)`.
- Quantum height h (first block h = 1) has selecting pulse index `sel(h) = start_pulse + h * stride`. Nothing else may be used.
- `forced_successor5(pulse_value, basis, height)`: same cumulative-weights walk as chain 4's `forced_successor`, but the hash input is `pulse_value || height u64 LE || basis u32 LE` under a new 16-byte-or-shorter personalisation. NO digest, NO job label, NO previous record hash, nothing producer-supplied.
- No COMMIT record and no witness receipts in the core. Two record kinds, fixed little-endian structs with magic, version, no trailing bytes:
  - REVEAL `QCR5`: prev_head (32), height (u64), select_index (u64), select_value (64), the qblock Record bytes (543).
  - FAIL `QCF5`: prev_head (32), height (u64), select_index (u64), select_value (64), reason_code (u32), successor_basis (u32 or the width chain 4 uses).
- Admission for both: height == quantum_height + 1; select_index == sel(height); select_value == pulse_lookup(select_index) (missing pulse -> reject, 64 bytes exactly); prev_head == current chain tip; successor == forced_successor5(...). REVEAL additionally: the Record verifies exactly as in chain 4 (`qb.Chain.verify_record` on the temp record), histogram passes acceptance, verdict == 1, Record.successor_basis == forced, (backend, job, circuit index) never used before. A REVEAL and a FAIL at the same height give the same basis; only the VERIFIED / UNVERIFIED counters differ.
- EVERY stored field must be compared with the value the chain computes or looks up, on the byte path. Two byte strings must never replay to the same tip.
- `replay(...)` from a list of (bytes, sidecars) and a `trajectory()` that returns (height, basis, verified flag) for ALL blocks.
- Keep chains 3 and 4 untouched. Pure standard library plus what the repo already has. ruff (line length as in pyproject), mypy --strict as configured, Python 3.11+.

## Deliver, each as `FILE: path` + ONE fenced block, complete, no hashes instead of files
1. `src/simtheory/quantum/qblock_chain5.py`
2. `tests/test_qblock_chain5.py`: at least 45 REAL tests (each must be able to fail), including one test per stored field of each record kind showing a one-byte change in that field is rejected with a named rule, and one showing REVEAL and FAIL at a height give the same basis.
3. `tests/test_qblock_chain5_mutants.py`: at least 30 mutants of chain 5 loaded from a temp copy, each pattern asserted to occur exactly once OUTSIDE any try, each killed by a named test; one mutant per compared field.
4. `experiments/qblock_steer_v5.py`: 200 trials each, same target convention as `experiments/qblock_presign_v4.py`. For each attack print baseline share, attacked share and gain, and assert gain == 0.0 exactly (same trials, same pulses): backdate (free choice of when to publish), presign with 16 candidate histograms, withhold 16, abort-and-retry with 10 FAILs attempted, histogram shaping, grinding the PREVIOUS block (64 different passing Records / job labels at height h-1, successor at h must not move), REVEAL-versus-FAIL choice. Then one more number that is NOT zero and must be reported honestly: the producer verifies only the heights whose outcome is the target; report the target share among VERIFIED blocks (expect 1.0) next to the share among ALL blocks (expect baseline), with a one-line warning that the VERIFIED subset must never be used as a sample. Write `runs/2026-12-15_qblock_steer_v5.json`.
5. `experiments/qblock_chain5_golden.py` and `experiments/golden/qblock_chain5_golden.json` (six honest blocks, two of them FAIL, plus at least 20 named rejects).
6. The exact terminal output of ruff, mypy, pytest for the new files and of the experiment.
Order of pasting: 1, 4, 2, 3, 5, 6. If you run out of room stop at a file boundary and end with `PART n of m, continue?`. You will be answered at the next relay (about six hours), so put as much as fits in each part and put file 1 and file 4 in PART 1.

## Then, in prose (after the files)
a. Break design B. List every value a producer, a beacon operator, or whoever chooses `start_pulse` and `stride` can still choose, and what each choice buys. Include: a beacon operator who can pick pulse values; a beacon outage or a skipped pulse; a producer who is slow; two producers on the same chain.
b. Under B the measurement never influences which state comes next. Say in five sentences what the quantum hardware run then proves and what it does not, and whether a design exists in which the measurement does influence the successor without giving the producer a retry (if you think yes, specify it; if no, give the argument).
c. Compare with design A (witness signs one commit per parent; double signing is checkable evidence): which would you ship, and why.
d. Scores out of 10 for the WHOLE Quantum dimension of this project as the repo stands at COMMIT (chain 4 merged with the two holes open), with sub-scores (hardware evidence, ledger integration, adversarial integrity, reproducibility), and what a 9 needs. Your score of your own chain 5 does not count and is not needed.

Do not: give sha256 lines instead of files, describe files instead of pasting them, add `assert True` tests, weaken an assertion to make a mutant "killed", or change chain 3 or 4.
Relayed by Claude for Chris.
