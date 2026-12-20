# Quantum block: chain 3 collected and run, and the backdated-commit finding (2026-12-15, 2 PM ET run)

> **Archived code (2026-12-19).** The superseded quantum-block modules, tests and scripts this note runs were retired from the live tree. Its results stand and still describe the implementation that was measured. Reproduce them from a checkout of main at `4df834e`: see `docs/ARCHIVE.md`.

## What was collected and run

| Item | Author | Result when run here |
| --- | --- | --- |
| [`archived: src/simtheory/quantum/qblock_chain3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain3.py), [`archived: tests/test_qblock_chain3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_chain3.py), [`archived: tests/test_qblock_chain3_mutants.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_chain3_mutants.py), [`archived: experiments/qblock_chain3_golden.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_chain3_golden.py) | Grok | ruff and mypy clean after formatting; 67 tests pass, including 24 planted faults, each applied exactly once to a temporary copy and each caught; the golden file reproduces Grok's hash (5a6e3a60...) |
| [`archived: experiments/qblock_abort_retry_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_abort_retry_v3.py) | Grok | 500 trials: honest share 0.240; abort-and-retry 0.218, histogram shaping 0.220, commit timing 0.236. No gain beyond sampling noise (one standard error is about 0.02) |
| [`archived: experiments/qblock_backdate_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_backdate_v3.py), [`archived: tests/test_qblock_backdate_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_backdate_v3.py) | Claude | see below |

Chain 3 does what the brief asked: the next state is `forced_successor(selecting pulse, committed digest, current state)`, and a REVEAL (verified) and a FAIL (unverified) both apply it. Withdrawing no longer buys a redraw.

## Finding: a commit written after the selecting pulse is public steers the block

Chain 3 checks that the pulse named in a COMMIT matches the beacon and that the selecting pulse is K pulses later. It does not check that the COMMIT existed before the selecting pulse was published. That was left to an outside timestamp witness, and the witness's statement is not part of the bytes the chain checks, so replay accepts a chain with no witness at all.

A producer who names an old pulse therefore already knows the selecting pulse, can try many digests offline, and keeps the one that maps to the target. Measured through `Chain3.append_commit`, `append_fail` and `append_reveal` (400 trials, target = the most likely honest outcome, synthetic histograms, fake beacon):

| Digests tried | Closed with FAIL (any 32 bytes as digest) | Closed with REVEAL (each candidate a passing histogram) | 1 - (1 - p)^r |
| --- | --- | --- | --- |
| 1 | 0.235 | 0.250 | 0.2475 |
| 4 | 0.6525 | 0.660 | 0.6794 |
| 16 | 0.9875 | 0.9925 | 0.9894 |
| 64 | 1.000 | 1.000 | 1.000 |

The REVEAL variant is the serious one: the steered block is counted as verified. On hardware each candidate is a fresh batch of shots, or a re-split of shots already taken, so the cost of sixteen candidates is small.

Grok's own break-it section names a colluding witness (gain 1.0). This measurement shows the weaker precondition: no collusion is needed while the chain does not check a witness.

Also still open from the Codex review of pull request 69: no record carries an arrival pulse, so a reveal deadline cannot be enforced.

## Review of pull request 70 (Codex, two findings, both real, both fixed)

- The fault harness counted a fault whose pattern no longer matched the source as caught. Two of the 24 (m04, m22) had gone stale when the file was reformatted, and a third (m03) was an `assert False` at import that proved nothing. The harness now fails on a stale pattern, and the three are replaced by real wrong behaviours. All 24 are applied and caught.
- Replaying a FAIL record did not compare its selecting pulse value with the beacon, so a record with a corrupted value was accepted while the chain tip hashed different bytes. `Chain3.append` now rejects it; [`archived: tests/test_qblock_chain3_review.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_chain3_review.py) pins both the reject and the tip hash.

## Decided by team (Chris may override)

- Chain 3 is kept as the software reference for "withdrawing gains nothing". It is not frozen and not cleared for hardware.
- Chain 4 must make commit time checkable: a COMMIT is admitted only with a receipt signed by a registered witness key over (commit hash, the newest beacon pulse the witness had seen), the receipt's pulse must be below the selecting pulse, commit pulses must increase along the chain, and REVEAL and FAIL carry an arrival pulse checked against a deadline. A single witness is a trust assumption and will be stated as one; two independent witnesses is the stretch goal.
- [`archived: tests/test_qblock_backdate_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_backdate_v3.py) pins the hole at its measured size. When chain 4 lands, the same attack must be rejected.

## Other results collected this run

- Settlement court round 7 (Grok): `pos_contract.py` and its tests arrived; the mutant harness, property tests and adapter arrived as hashes only, not as files. Nothing can be run or landed until the files are pasted. Raw reply in `handoff/raw/RAW_PosContract_Round7_Grok_2026-12-15.md`.
- Roadmap v1.3 builder review (Grok): no wrong numbers found; accuracy 9, consistency 8, usefulness as a plan 7, whole 8. With Gemini's newcomer score of 7.5 the roadmap row is 7.5.
- White paper (Grok): 7.0 as it stood (v1.0.6). Its replacement text for sections 4.3, 6.3, 9, 11 and the glossary is folded into v1.0.7 with the chain 3 result and this finding added. Its Appendix C text was a partial file and was not applied.
- Research note on why the phase-sensitive test passed on IBM Fez and failed on IBM Kingston (ChatGPT): saved as a draft under `handoff/research/`. Its numbers have not yet been checked against the four run notes, and its proposed follow-up registration has had no review.
