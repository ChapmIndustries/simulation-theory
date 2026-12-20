# Quantum chain 5: registration record landed, code review answered (16 December 2026, 8 AM run)

> **Archived code (2026-12-19).** The superseded quantum-block modules, tests and scripts this note runs were retired from the live tree. Its results stand and still describe the implementation that was measured. Reproduce them from a checkout of main at `4df834e`: see `docs/ARCHIVE.md`.

Status: synthetic histograms and a fake beacon table. No quantum hardware was used. Nothing here authenticates a beacon.

## What came in

| From | What | Checked how |
|---|---|---|
| Grok | [`archived: src/simtheory/quantum/qblock_registration.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_registration.py), its tests and 22 mutants, `tests/test_qblock_chain5_conformance.py` (18 strict expected-failures marking where code and contract v0.5 disagreed), a registered column in [`archived: experiments/qblock_genesis_grind_v5.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_genesis_grind_v5.py) | Run here: 74 passed, 18 expected failures, as Grok reported. Each mutant also run against an unchanged copy of the module (0 artifact kills of 22). |
| Grok | A Go verifier for chain 5 | Not landed: by its own report it does not compile. Its useful part was the list of things the golden file did not contain; those are now in the file. |
| ChatGPT | Code review of chain 5 at commit 37d5620 (12 findings, 3 of them blocking) and `docs/contracts/CONTRACT_QuantumBlock_v0.6.md` | Each finding reproduced as a failing test before the fix. |

## Registration: does pinning the schedule stop schedule grinding?

`python experiments/qblock_genesis_grind_v5.py`, 2,000 trials per row, target share of the final basis:

| Schedules to choose from | Chosen after the pulses are public | Predicted 1-(1-p)^R | Chosen blind | Registered before the first pulse |
|---|---|---|---|---|
| 1 | 0.2230 | 0.2217 | 0.2230 | |
| 4 | 0.6335 | 0.6330 | 0.2105 | |
| 16 | 0.9820 | 0.9819 | 0.2100 | 0.2210 |
| 64 | 1.0000 | 1.0000 | 0.1950 | |

A chooser who must register before the first selecting pulse gets the blind share. Limit, stated in the module: the checker is TOLD the latest pulse that existed when the registration became public (from an outside timestamp such as a git commit). The code cannot prove that itself.

## The review findings and what was done

| Finding | Was it real? | Fix | Test |
|---|---|---|---|
| P0-C5-01 record layout in contract v0.5 lacks the kind byte (663 vs 664 bytes) | Yes, contract error | Contract v0.6 adopts the landed 664-byte REVEAL and 129-byte FAIL | golden file |
| P0-C5-02 two beacon lookups per admission; tip hashed from a rebuilt record | Yes | One lookup per admission; the tip is the hash of the original bytes; typed builders go through the same byte admission | `test_fail_bytes_one_lookup_and_original_bytes_committed`, `test_typed_builders_look_up_once` |
| P0-C5-03 reject names and order differ from the contract | Yes | Fixed order of contract v0.6 section 3.0, one name per rule (23 names) | golden file: 30 named rejects, 14 names |
| P1-C5-04 every beacon error reported as "missing" | Yes | Missing, conflict, not authenticated, adapter failure and wrong format are separate | `test_beacon_outcomes_are_not_collapsed_into_missing` |
| P1-C5-05 no upper bounds, booleans accepted, lookup of an index past 2^64 | Yes | Strict unsigned integers; overflow refused before any lookup | `test_schedule_that_runs_out_is_overflow_without_a_lookup` |
| P1-C5-06 sidecars on a FAIL silently ignored | Yes | Refused | `test_fail_with_sidecars_is_rejected` |
| P1-C5-07 FAIL reason other than 0 refused, contract allows any | Yes | Any 32-bit reason admitted: changes the evidence tip, never the basis | `test_any_32_bit_reason_is_admitted_and_changes_only_the_evidence` |
| P1-C5-08 no registration; chain state editable in place | Yes | Registration module (Grok); `Chain5` is frozen. NOT done: the registration hash is not yet part of the chain tip, the beacon identity is not checked against anything | `test_admitted_state_cannot_be_edited` |
| P1-C5-09 steering experiment compares totals, not pairs; some attacks are only labels | Yes | NOT fixed this run. Handed to Grok. The "gain exactly 0" lines of the earlier note are true by construction of the successor function but the experiment does not yet demonstrate each attack |  |
| P2-C5-10 receipt-reuse test could pass without reusing a receipt | Yes | Deterministic test that asserts the receipt is the same | `test_reused_receipt_is_job_reused_even_after_a_fail` |
| P2-C5-11 typed records accept booleans and wrong lengths | Yes | Strict types in both records | `test_typed_fail_refuses_booleans_and_out_of_range` |
| P2-C5-12 registration needs a hardware manifest gate | Open | Not done; belongs to the hardware registration |  |

Conformance tests: 16 of Grok's 18 expected failures passed after the rewrite without edits; the other two (overflow, beacon conflict) were placeholders and are now real tests. No expected failures remain.

## Mutation tests

`tests/test_qblock_chain5_mutants.py`: 36 faults planted in a temporary copy of `qblock_chain5.py`, each killed by a named test. New this run: every killer is also run against an UNCHANGED copy and must pass. That check caught one false kill while writing the list (a test built its exception objects from the real module, so it failed on every copy).

## Golden file

`python experiments/qblock_chain5_golden.py` writes `experiments/golden/qblock_chain5_golden.json`. It now carries every pulse value and sidecar it needs, the tips after each block, 30 named rejects (applied after block 1, so receipt reuse is reachable) and 72 successor vectors. `tests/test_qblock_chain5_golden.py` replays it using only the file's contents and fails if the generator and the file differ. Before this run nothing tested the file.

## Reviewer scores for the whole Quantum dimension

| Reviewer | At | Whole | Hardware | Ledger | Adversarial | Reproducibility |
|---|---|---|---|---|---|---|
| Grok | 37d5620 plus its own registration | 5 | 4 | 6 | 4 | 6 |
| ChatGPT (revised from 8.1) | 37d5620 | 5.1 | 4.0 | 5.5 | 4.5 | 6.5 |

Scorecard row: 5.0 (lower of the two, both at the same commit). Both name the same next steps: conforming code (this run), a registered hardware run of a quantum block, an authenticated beacon.

## Reproduce

```
pytest tests/test_qblock_chain5.py tests/test_qblock_chain5_review.py tests/test_qblock_chain5_conformance.py \
       tests/test_qblock_chain5_golden.py tests/test_qblock_chain5_mutants.py \
       tests/test_qblock_registration.py tests/test_qblock_registration_mutants.py
python experiments/qblock_genesis_grind_v5.py
python experiments/qblock_chain5_golden.py
```
