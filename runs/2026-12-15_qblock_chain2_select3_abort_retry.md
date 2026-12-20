# Quantum block: chain 2, selection rule 3, and the abort-and-retry finding (2026-12-15, 8 AM ET run)

> **Archived code (2026-12-19).** The superseded quantum-block modules, tests and scripts this note runs were retired from the live tree. Its results stand and still describe the implementation that was measured. Reproduce them from a checkout of main at `4df834e`: see `docs/ARCHIVE.md`.

## What was collected and run

| Item | Author | Result when run here |
| --- | --- | --- |
| [`archived: src/simtheory/quantum/qblock_chain2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain2.py), [`archived: tests/test_qblock_chain2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_chain2.py), [`archived: tests/test_qblock_chain2_mutants.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_chain2_mutants.py), [`archived: experiments/qblock_chain2_golden.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_chain2_golden.py) | Grok | ruff and mypy clean; 38 tests and 20 seeded faults pass; golden file regenerated twice, sha256 99e0234b...aca924 both times, equal to the value Grok reported |
| [`archived: src/simtheory/quantum/qblock_select3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_select3.py), [`archived: tests/test_qblock_select3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_select3.py), [`archived: experiments/qblock_steering_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_steering_v3.py) | Grok | 7 tests pass; rule 2 gain +0.0999 (share 0.3215 against 0.2217), rule 3 gain 0 by construction; honest pass rate 1.000 up to noise 200 per mille, 0.980 at 300 |
| [`archived: experiments/qblock_abort_retry.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_abort_retry.py), [`archived: tests/test_qblock_abort_retry.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_abort_retry.py) | Claude | see below |

## Finding: a FAIL that leaves the state unchanged lets the producer redraw

In `qblock_chain2` a FAIL closes the open COMMIT, uses up its job label and leaves basis, height and tip as they were. A new job label costs nothing, so a producer who sees an unwanted pick at the selecting pulse can issue a FAIL and commit again. Each retry is an independent draw. Every histogram in the attack is honest, so neither the acceptance test nor the commit-then-reveal sandwich objects.

Measured through the real chain code (`python experiments/qblock_abort_retry.py 2000`, output in `runs/2026-12-15_qblock_abort_retry.json`), one block from the vacuum state, target state 6:

| Retries allowed | Share of target | 1 - (1 - p)^(r+1) | Mean FAIL records |
| --- | --- | --- | --- |
| 0 | 0.2225 | 0.2225 | 0 |
| 1 | 0.3880 | 0.3955 | 0.777 |
| 3 | 0.6465 | 0.6346 | 1.861 |
| 10 | 0.9385 | 0.9372 | 3.191 |

Grok's tests check that every abort leaves a FAIL record (visibility). They do not bound what the aborts buy. Rule 3 placed in the same chain would be steered the same way, because the retry acts on the gate.

## Decision (by team, Chris may override)

Registration A will use rule 3 inside a chain in which withdrawing gains nothing ("chain 3", not built):

1. The successor is a function of the committed digest, the selecting pulse and the current basis only. It is known to everyone once the pulse is out, whether or not the producer reveals.
2. A REVEAL with a passing histogram applies that successor and marks the block verified.
3. A FAIL (no reveal within the window, or a failing histogram) applies the same successor and marks the block unverified. It cannot be used to redraw.
4. Exit criteria count the fraction of verified blocks. A producer can still stall by never closing a commit; that is a liveness fault, visible to all, and not a steering fault.
5. The check "selected state was measured at least once" from chain 2 is dropped, since under rule 3 the successor does not come from the counts.

The claim made for the quantum block changes accordingly: a verified measurement licenses the step; it does not choose it. The reason is a bound, not a preference: when the reported histogram chooses the successor, the producer's per-block bias equals the acceptance tolerance (0.10 here), and the tolerance cannot go below device noise.

## Not adopted

ChatGPT's draft `CONTRACT_QuantumBlock_v0.2` (16,000 words, kept in `handoff/raw/`) keeps rule 2 with a stated bias budget and specifies record lengths of 549, 513 and 351 bytes; the tested code uses 209 (COMMIT), 688 (REVEAL) and 77 (FAIL). A shorter v0.3 that follows the decision above and the tested layouts has been requested.

## Settlement court, round 6 (not in `src/`)

Grok delivered tests only; the module is byte-identical to round 5. Run here: 48 named tests pass, the property tests pass, 34 of 36 seeded faults are caught. The two survivors (`easy_reward2`, `easy_miss2`) change a constant that the named test never asserts. The harness edits the module file in place and leaves a backup beside it, which would race under parallel test runs. Files are under `handoff/settlement_court/*_round6.py.txt`.

## Added after the automated review of pull request 69

- The chain 2 fault harness counted a fault whose pattern was no longer in the source as caught. One of the 20 (`m19`) was in that state, so only 19 had really been applied. The pattern is corrected, the exact-once check now runs outside the exception handler, and all 20 are applied and caught.
- Chain 2 cannot enforce its reveal window. A reveal must name pulse p + K, and the window check compares that fixed number with p + 10, so it can never fail; the chain has no independent record of when a reveal arrived. A producer can therefore leave a commit open as long as it likes and still reveal. This is left as it is in chain 2, which will not be registered, and is added to the requirements for chain 3: a FAIL or REVEAL must carry a later pulse that proves when it was made.
