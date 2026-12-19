# Quantum chain 4 collected and run; two new holes measured (15 December 2026, 8 PM run)

> **Archived code (2026-12-19).** The superseded quantum-block modules, tests and scripts this note runs were retired from the live tree. Its results stand and still describe the implementation that was measured. Reproduce them from a checkout of main at `4df834e`: see `docs/ARCHIVE.md`.

## What landed

Grok's chain 4 (round 4 of the quantum-block chat; the first reply gave one file and seven hashes, the files arrived after a second ask, in three parts). Run unchanged at our end:

| File | Result here |
| --- | --- |
| `src/simtheory/quantum/ed25519.py` (pure Python, no dependency) | RFC 8032 section 7.1 vectors 1 to 3 pass in a test written here (`tests/test_ed25519.py`, 12 tests); 60 random keys and messages agree with the `cryptography` library on public key, signature and verification (one-off check, not in CI) |
| [`archived: src/simtheory/quantum/qblock_chain4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain4.py) | ruff and mypy clean |
| [`archived: tests/test_qblock_chain4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_chain4.py) | 50 passed as received (one, `test_at_least_fifty`, was `assert True`; removed). 51 pass after the review fixes below |
| [`archived: tests/test_qblock_chain4_mutants.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_chain4_mutants.py) | 33 passed as received, but see the review below: 8 of those kills were not real. 31 real mutants pass after the harness was rewritten |
| [`archived: experiments/qblock_chain4_golden.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_chain4_golden.py) | regenerates [`archived: experiments/golden/qblock_chain4_golden.json`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/golden/qblock_chain4_golden.json) byte for byte |
| [`archived: experiments/qblock_backdate_v4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_backdate_v4.py) | honest witness: 200 of 200 backdated commits rejected; one colluding witness under a 1-of-1 rule: share 0.995; 2-of-3 rule: 50 of 50 rejected |

So chain 4 does what it was asked to do: with an honest witness, the backdated commit that broke chain 3 (`runs/2026-12-15_qblock_chain3_backdate.md`) is rejected.

Grok's own replacement `tests/test_ed25519.py` was not used; the test file in the repo was written here before its file arrived.

## Hole 1: commits signed in advance (predicted by ChatGPT, measured here)

ChatGPT's review of the chain 4 design (`handoff/raw/RAW_ContractQuantumBlock_v0.4_ChatGPT_2026-12-15.md`, finding P1-Q4-01) said that proving a commit existed before the random draw is not the same as proving it was the only commit that could have used that draw. [`archived: experiments/qblock_presign_v4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_presign_v4.py) measures it. The witness is honest in the sense chain 4 asks for: it signs whatever it is shown, with the pulse it has really seen. Nobody lies about time.

- **presign**: before the selecting pulse, show the witness R commits on the same parent block (R passing histograms). After the pulse is published, append only the one whose forced successor is the wanted state.
- **withhold**: one commit per pulse, each witnessed on time, none appended; look at each outcome as its selecting pulse appears and append the first favourable one.

Share of trials in which the wanted state (exact share 0.2217) is reached, 200 trials, every block passing Chain4's own checks and counted VERIFIED (`runs/2026-12-15_qblock_presign_v4.json`):

| Candidates | presign | withhold | bound 1 - (1 - p)^R | witness that signs one commit per parent (both attacks) |
| --- | --- | --- | --- | --- |
| 1 | 0.205 | 0.205 | 0.222 | 0.205 |
| 4 | 0.625 | 0.650 | 0.633 | 0.205 |
| 16 | 0.970 | 0.975 | 0.982 | 0.205 |

Grok's experiment reports "commit_timing_gain 0.0" for chain 4. The withhold column shows that is wrong: the producer's choice of which witnessed commit to publish is a timing choice, and it is worth as much as backdating was.

## Hole 2: replay ignores the link fields stored in a record

`Chain4.append` rebuilds each record from the chain's own state and never compares the `prev_head` stored in a COMMIT, REVEAL or FAIL, or the `commit_hash` stored in a REVEAL or FAIL, with what it computed. A file whose records carry wrong link fields replays to the same tips as the honest file ([`archived: tests/test_qblock_presign_v4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_presign_v4.py), two tests). No steering gain, but two different byte files stand for one chain, so a published file's hash does not pin its content. Same class as the FAIL-record finding the automated review made on chain 3.

## Automated review of pull request 71 (three findings, all real, all fixed in this pull request)

1. **A REVEAL with the right successor but any successor state root was accepted as VERIFIED.** `append_reveal` now also compares the record's `successor_state_root` with the root of the forced successor (`test_reject_wrong_successor_state_root`, mutant m33).
2. **The mutant harness counted kills that were not kills.** It called parametrized tests without their arguments (the TypeError counted as a kill: m10, m11), and it counted a mutant that failed to import as killed (four mutants were syntax errors: m12, m15, m19, m27; two raised at import: m02, m04). The harness now runs each killer with the arguments pytest would give it, requires it to pass on the unchanged module first, and fails on a mutant that cannot be imported. Under the honest harness three more mutants survived for a real reason and were replaced or removed: the `verdict != 1` check in `append_reveal` cannot be reached, the first threshold check is covered by the second, and the successor comparison is now backed by the state-root comparison. 31 real mutants remain, all killed.
3. **The golden file could not be replayed from its own bytes**: the two FAIL blocks lacked their receipts. They are now stored, and `test_golden_file_replays_from_its_own_bytes_without_the_witness_secret` replays all four blocks through `Chain4.append`.

Lesson for chain 5 (already in Grok's brief in part): a mutant must import, the killer must pass on the unchanged module, and parametrized killers must run with their parameters.

## What this means for the design (decided by team, Chris may override)

1. Chain 4 is kept as a software reference, like chain 3. Not frozen, not cleared for hardware.
2. The cause of both the backdating hole and hole 1 is the same: the successor is `forced_successor(selecting pulse, committed digest, current state)`, and the producer chooses the digest and the pulse. Every input the producer can vary is a handle for trying again. A witness only helps if it also limits the producer to one try, which makes the witness a sequencer that must be trusted or checked for double signing.
3. Two candidate fixes go to the reviewers and to Grok for chain 5:
   - **A, one commit per parent**: receipts name the parent block; a witness signs at most one commit per parent; two receipts from one key for one parent are a proof of cheating that anyone can check. Keeps the trust in the witness (or in 2 of 3).
   - **B, beacon schedule**: the selecting pulse for quantum height h is fixed at genesis (start pulse plus h times a stride) and the successor is computed from that pulse, the current state and the height only, not from anything the producer supplies. The producer then has no choice that can change the successor: a block is VERIFIED if a passing histogram for the right state arrives in its window, and UNVERIFIED otherwise, with the same successor either way. No witness is needed for the successor; receipts would only attest lateness. The cost is stated plainly: the measurement then never influences which state comes next, it only labels the step as checked on hardware or not. That is already what selection rule 3 says ("a verified measurement licenses the step, it does not choose it").
   B is the team's preferred direction because it removes the trusted party rather than adding rules for it. It is a proposal: not implemented, not reviewed.
4. Hole 2 is fixed in chain 5 by comparing every stored field with the computed value, with one mutant per field.
5. No quantum-block hardware time until chain 5 and its contract are reviewed.

## Reviewer scores collected this run (whole dimension)

| Row | Reviewer | Score | Note |
| --- | --- | --- | --- |
| Quantum | Grok | 6 (chain 3 as merged), 8 (its own chain 4, does not count) | `handoff/raw/RAW_QBlockChain4_Grok_2026-12-15.md` |
| Quantum | ChatGPT | 8.2 now, about 8.6 after a tested chain 4 | given before hole 1 was measured |
| White paper v1.0.7 | Grok | 8 (accuracy 8, honesty 9, first-time reader 7) | `handoff/raw/RAW_PhaseNoteCheck_WhitePaperReview_Grok_2026-12-15.md` |
| White paper v1.0.7, sections 1 to 4 | Gemini, as a newcomer | 6 (clarity 4, honesty 9) | `handoff/raw/RAW_WhitePaper_v1.0.7_NewcomerRead_Gemini_2026-12-15.md` |
| Useful proof of work (settlement court draft) | Grok, own work | 8.5, does not count | round 8 delivered part 3 of 3 only; its 42 mutant tests failed in its own run |

Also saved: `docs/research/RESEARCH_PhaseWitness_FezVsKingston_v1.0_2026-12-15.md` (ChatGPT draft, numbers re-checked by Grok, spot-checked here). Grok's replacement Appendix C was partial again (6 kB against 17 kB) and was not used.

## Reproduce

    pip install -e . --no-deps
    python -m pytest -q tests/test_ed25519.py tests/test_qblock_chain4.py tests/test_qblock_chain4_mutants.py tests/test_qblock_presign_v4.py
    python experiments/qblock_chain4_golden.py     # rewrites the golden file unchanged
    python experiments/qblock_backdate_v4.py       # Grok's backdating experiment
    python experiments/qblock_presign_v4.py        # about two minutes; rewrites the JSON above
