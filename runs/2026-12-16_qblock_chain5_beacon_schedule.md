# Quantum block chain 5 (design B, beacon schedule): rerun, one fix, schedule grinding measured

> **Archived code (2026-12-19).** The superseded quantum-block modules, tests and scripts this note runs were retired from the live tree. Its results stand and still describe the implementation that was measured. Reproduce them from a checkout of main at `4df834e`: see `docs/ARCHIVE.md`.

Date: 2026-12-16 (Eastern Time). Code by Grok (handoff/raw/RAW_QBlockChain5_Part1..3_Grok_2026-12-16.md), rerun and reviewed by Claude. Contract: docs/contracts/CONTRACT_QuantumBlock_v0.5.md (ChatGPT, PROPOSED, not frozen). Adversarial review: handoff/raw/RAW_DesignB_Review_ContractV05_ChatGPT_2026-12-16.md.

## What chain 5 is

`src/simtheory/quantum/qblock_chain5.py`. The selecting pulse of height h is `start_pulse + h * stride`, fixed when the chain starts and bound into the first tip. The successor is a function of that pulse value, the current basis and the height. No digest, job label, commit or witness enters it. REVEAL and FAIL at one height give the same basis; a REVEAL only raises the verified counter.

## What was rerun here

| Command | Result |
| --- | --- |
| `pytest tests/test_qblock_chain5.py tests/test_qblock_chain5_mutants.py tests/test_qblock_genesis_grind_v5.py` | 87 passed |
| `python experiments/qblock_steer_v5.py` | seven attacks (backdate, presign 16, withhold 16, abort and retry 10, histogram shaping, grind previous 64, reveal versus fail), each gain exactly 0.0 over 200 trials; output in `runs/2026-12-15_qblock_steer_v5.json` |
| `python experiments/qblock_chain5_golden.py` | golden file regenerates; sha256 97886850ddf5a652244dcb8df7537cbafaad752a09461ca4de309888553a11f7, as Grok stated |
| `python experiments/qblock_genesis_grind_v5.py` | table below; output in `runs/2026-12-16_qblock_genesis_grind_v5.json` |

The zero gains are true by construction (the successor has no producer input), so they confirm the code implements the design; they are not evidence about the limits listed below.

## Changes made on review

1. `append_reveal` never compared the record's `successor_state_root` with the root of the forced successor, the same fault the automated review found in chain 4. Fixed; `test_reject_wrong_successor_state_root` and mutant m33 cover it. Contract v0.5 rule 3 requires this check, so code and contract now agree on it.
2. Grok's mutant runner again counted an unimportable mutant and any exception as a kill and had no control run. Replaced with the chain 4 runner (control run on the unchanged module, real pytest arguments). All 32 of Grok's mutants are real kills under it; 33 with m33.
3. Removed `test_at_least_forty_five` (a test that counts tests). The file has 50 real tests.

## Schedule grinding (ChatGPT finding P1-Q5-01), measured

Whoever chooses `start_pulse` and `stride` after the candidate pulses are public can try R schedules and keep one whose first block is the target. 2,000 trials on the real chain code, target share exactly 0.2217:

| Schedules tried | Chosen after pulses are public | Predicted 1 - (1 - p)^R | Chosen blind |
| ---: | ---: | ---: | ---: |
| 1 | 0.2230 | 0.2217 | 0.2230 |
| 4 | 0.6335 | 0.6330 | 0.2105 |
| 16 | 0.9820 | 0.9819 | 0.2100 |
| 64 | 1.0000 | 1.0000 | 0.1950 |

The chain cannot tell the two columns apart: a hash that contains the schedule proves what was committed, not when. The remedy is outside the code: register the experiment identity, beacon, schedule and horizon publicly (pushed commit) before the first selecting pulse exists. Not yet built: a registration record and a checker that refuses a chain whose registration is not older than its first pulse.

## Open limits of design B (stated, not fixed)

- The measurement does not influence the successor. Grok and ChatGPT independently conclude that no design lets it do so without a retry handle unless a trusted party guarantees one execution per parent (ChatGPT's "design C", a separate research question; design A with one witness-signed commit per parent is the nearest built relative).
- The beacon is trusted completely and `pulse_lookup` is not authenticated or bound into the first tip (P1-Q5-02, P1-Q5-09). `_lookup` reports any exception from the lookup as a missing pulse.
- A missing scheduled pulse stalls the chain; there is deliberately no fallback pulse (a fallback is a retry handle, P1-Q5-03).
- Selective verification: revealing only liked outcomes makes the VERIFIED subset 100 percent target while all blocks stay at the baseline (0.22). VERIFIED blocks are not a sample.
- No hardware run has used a quantum block.

## Reviewer scores for the whole Quantum dimension (both at commit 0efb1d1, before chain 5 landed)

Grok 4/10 (hardware evidence 4, ledger integration 5, adversarial integrity 3, reproducibility 6). ChatGPT 8.1/10. Scorecard row uses the lower.
