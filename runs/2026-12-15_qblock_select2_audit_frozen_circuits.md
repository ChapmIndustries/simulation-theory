# Quantum block: selection that cannot be steered, experimental auditor, frozen circuits; settlement court round 5 (2026-12-15, 2 AM ET run)

> **Archived code (2026-12-19).** The superseded quantum-block modules, tests and scripts this note runs were retired from the live tree. Its results stand and still describe the implementation that was measured. Reproduce them from a checkout of main at `4df834e`: see `docs/ARCHIVE.md`.

Collected from the agents' background work, then run here before anything was believed. Raw replies are under `handoff/raw/` (files dated 2026-12-15).

## What was added to the repository

| File | Author | What it does | Checked here |
| --- | --- | --- | --- |
| [`archived: src/simtheory/quantum/qblock_select2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_select2.py) | Grok | Commit-then-reveal selection: the producer publishes a digest of the histogram, then a public beacon value (recommended: the next NIST Randomness Beacon pulse after the commit) picks the successor | 3 tests pass, ruff and mypy clean after small lint fixes |
| [`archived: experiments/qblock_steering_v2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_steering_v2.py) | Grok | Best attack when the attacker may prepare any histogram but must commit to one, over 100,000 beacon values | Run here, 15 s, numbers below |
| [`archived: src/simtheory/quantum/qblock_audit.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_audit.py) | Grok | Experimental auditor (amendment QB-06): rejects self-consistent but substituted circuit files and reused job labels; accepts the six golden blocks | 4 tests pass |
| `experiments/qblock_freeze_circuits.py`, `experiments/frozen_circuits_regA/` | Grok | Seven OpenQASM 3 files for Registration A with sha256 digests | Regenerates byte for byte |
| `tests/test_qblock_frozen_physics.py` | Claude | Independent check: each frozen physics circuit, simulated exactly, gives `qblock.reference_weights` | 8 tests pass, agreement within 2 parts in 1,000,000 |

## Steering under selection rule 2 (run here; corrected after review)

| Target state | Honest probability | Best committed histogram found | Gain | Measured over 100,000 beacons |
| --- | --- | --- | --- | --- |
| 3 | 0.165095 | 0.265095 | +0.100 | 0.265220 |
| 5 | 0.163543 | 0.247340 | +0.084 | 0.248730 |
| 6 | 0.221677 | 0.321677 | +0.100 | 0.320550 |
| 9 | 0.221677 | 0.321677 | +0.100 | 0.319000 |
| 10 | 0.164133 | 0.248002 | +0.084 | 0.246900 |
| 12 | 0.063875 | 0.163875 | +0.100 | 0.166810 |

Under rule 1 any of the six states could be forced with certainty (`experiments/qblock_steering.py`). Under rule 2 the attacker can still raise a chosen state's chance by up to 0.10, because the acceptance rule lets a histogram differ from the reference by a total variation of 1/10 and the attacker can spend all of that slack on one state. The best found values are a lower bound; the ceiling is the honest probability plus 0.10.

**Correction.** The first version of this note, and the first message to Chris, said the gain was about 0.01. That number came from Grok's search, which only tried shifts of up to 30 shots; Claude re-ran it and repeated the number without checking the search range. The automated review of pull request 68 produced a passing histogram with a gain of 0.10 (now a regression test in [`archived: tests/test_qblock_select2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_select2.py)), and the search was widened. Rule 2 therefore removes the certain steer but leaves a bias of up to 0.10 per block. Closing that is a contract question for v0.2: tighten the tolerance (limited by real hardware noise), or select from the reference distribution with the histogram only as a pass or fail gate, or bound the bias and state it.

Still open, and why this is not yet a frozen registration:

1. The rule exists as code only. CONTRACT_QuantumBlock v0.2 must state it, including how the commit time is proven to precede the beacon pulse (a self-reported timestamp is not enough) and that an unrevealed commit is a FAIL block that uses up the job label. `fail_unrevealed` only returns a sentence; no chain code enforces it yet.
2. `qblock_select2` is not yet wired into `qblock.Chain` or the Go verifier.
3. The frozen-physics test simulates the circuit object the freezer serialises, because the OpenQASM 3 importer is not in the locked environment; the manifest test ties the files to that object.

## Settlement court round 5 (not accepted)

Grok's round 5 `pos_contract` module was run against the five findings of the automated review of pull request 67 (`handoff/settlement_court/repro_five_findings.py.txt`): all five no longer reproduce, and the 40-seed stream test passes. It is still held under `handoff/settlement_court/` because the evidence around it is thin:

- its own round 5 test file has 12 tests (round 4 had 31; two of those now fail on changed error messages);
- the round 4 mutant file run against the round 5 module catches 14 of 24 seeded faults with the tests it names.

Next step sent back to Grok: one consolidated test file, 24 of 24 faults caught by named tests, then an independent adversarial review by ChatGPT before the module returns to `src/`.

## Roadmap v1.2

`docs/ROADMAP.md` is now ChatGPT's two-layer rewrite (plain-language Part 1, evidence record Part 2). A script confirmed every number of v1.1.1 is present and no new number was introduced; Claude then added a dated block for the results above. Reviews of v1.1.1: Grok 7.0, Gemini as a first-time reader 5.5 (7.0 for the opening pages alone).
