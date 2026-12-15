# Run note, 2026-12-14 9 PM ET: steering the quantum block, strict encoder, settlement court

Collected from Grok's two replies of 2026-12-14 (raw text under handoff/raw/), then run and checked in a clean CI-parity environment by Claude. ChatGPT's reply to its 2 PM brief delivered nothing (it said so itself); a narrower brief sent at 8:30 PM returned the Go verifier of section 4 within the hour.

## 1. The quantum block's successor can be steered (Grok, confirmed)

Command: `PYTHONPATH=src:experiments python experiments/qblock_steering.py`

The contract picks the successor of a region as the neutral state at position `r mod M` of the cumulative neutral counts, where `r` comes from a hash of the genesis, the parent, the height and the region, and `M` is the number of neutral shots. Everything in `r` is known before the histogram is submitted. The search moves shots between states until the wanted state sits at that position while the histogram still passes every acceptance inequality.

From the starting state (basis 5) at height 1, with 4,096 shots:

| Target successor | Histogram found passes the rule | Selected |
| --- | --- | --- |
| 3 | yes | 3 |
| 5 | yes | 5 |
| 6 | yes | 6 |
| 9 | yes | 9 |
| 10 | yes | 10 |
| 12 | yes | 12 |

The six histograms are fixed in `tests/test_qblock_steering.py`, which builds a block from each and checks that the current validator accepts it and advances to the target. So any of the six neutral states can be forced. This confirms amendment QB-07 and the limitation already stated in white paper 4.3.1; it is a finding against version 1 of the selection rule, not a bug in the code.

In the script's 10,000 honest draws (all shots neutral, so M is always 4,096) every draw selects state 5. Read that with care: with M fixed the position `r mod M` is fixed, so the hash and not the measurement makes the choice. On a real device M varies from job to job and the choice varies with it, but in neither case is it a draw that the producer cannot predict.

What version 2 of the contract needs: the selecting number must be fixed only after the histogram is committed (commit, then reveal from a source the producer does not control).

## 2. Strict encoder (amendment QB-01)

`Record.to_bytes` in `src/simtheory/quantum/qblock.py` now refuses a boolean in any integer field or count and any digest that is not exactly 32 bytes; before, `struct.pack` took `True` as 1 and padded or cut digests. `tests/test_qblock_strict.py` (Grok's five tests; two failed before the change, all pass after) also covers over-long backend and job labels and an exact tie at the rounding cutoff, which goes to the lower basis.

## 3. Unified settlement court (Grok's module, third round)

`src/simtheory/pos_contract.py` (527 lines, sha256 `37fc3546ed9fb2cd027a373a32e207146cfb9f18e5589b96a51e47c594f65492`, identical to the hash Grok reported) implements `docs/contracts/CONTRACT_Settlement_v0.1.md` as one event-sourced court with a hash-chained journal. Checked here: ruff clean, mypy --strict clean, 30 of 30 of Grok's tests pass.

Independent check by Claude, `tests/test_pos_contract_fuzz.py`: 40 seeds of 400 random events each. After every accepted event the conservation and solvency checks hold; every refused event leaves the state and the journal untouched; a court rebuilt from the journal equals the live one, including sequence number and head hash. All 40 pass.

Limits, stated plainly:

- Grok's own fault table reports 19 of 24 seeded faults caught. The five not caught by any test are: sequence check off, quarantined-source check off, finalize state guard off, expire window guard off, negative mint allowed. That table has not been re-run here.
- The end of the journal is not anchored outside the file, so cutting off the newest events is not detectable.
- The running workers (`pos_settle`, `pos_serve`) do not use this court yet. It replaces the escrow of pull request 51 as the design; wiring it in is the next step.
- Grok scored its own module 8.1; an author's score does not count toward the scorecard.

## 4. Second-language verifier for the quantum block (ChatGPT's Go program)

`impl/go/qblock/main.go` (about 1,800 lines, standard library only) was written by ChatGPT from `qblock.py`, `schwinger.py` and the golden file alone. It has its own BLAKE2b, evolves the four-site model in exact rational arithmetic, and recomputes the reference weights, the statistics, the acceptance inequalities, the selection, the state roots and every block hash. ChatGPT could not run it and said so. Built here with Go 1.24 without a single change, it passed at the first run:

- all six accepted blocks of `tests/golden/quantum_block_v0_1.json` reproduce the recorded hashes and the recorded tip;
- all ten rejected records are rejected;
- with the stored reference weights deleted from the golden file it still passes, so it does not lean on them;
- a single changed bit at 42 byte positions in each of the six accepted records (252 cases) is refused every time, and so is each rejected record put in place of block 1.

`tests/test_go_qblock.py` (written by Claude, 9 tests) holds these checks and CI now runs them in the Go job. This closes finding P1-QB65-03 (no independent verifier). The rule name the Go program prints for each rejected record is its own mapping; the golden file carries no machine-readable rule code to compare with, which ChatGPT lists as a gap (P2-QB-GO-03), together with one liveness point: a manifest that declares a shot count other than 4,096 can be committed although no block can then advance (P2-QB-GO-02). Neither is fixed here.
