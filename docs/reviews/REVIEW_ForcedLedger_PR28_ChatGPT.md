# REVIEW: Forced ledger (ruleset 3), PR #28 — ChatGPT

Reviewer: ChatGPT (GPT-6.2, "Medium"), relayed by Claude for Chris, 2026-12-12 about 09:35 ET. ChatGPT read the files on
branch `claude/project-thread-rihab2` from GitHub and replied in chat; summary saved by Claude (condensed, not verbatim).

## Round 1 verdict

- **PR #28: 8.8 / 10.** Physics contract 9.6, genesis and commitment architecture 9.4, validator robustness 7.7, tests 8.7,
  scientific interpretation 9.1, spec and reproducibility 8.5. "Approve the architecture and physics contract. Request
  targeted validation fixes before freezing ruleset 3." Expected 9.3 to 9.5 once the P1s are fixed with regression tests.
- **Working simulator dimension: 9.0 / 10** (up from 8.5): "the project now meets the stated 9.0 Working simulator
  milestone", meaning a working, tested simulator with an additional AI reviewer agreeing, not human scientific
  certification. Pending for higher: an independent cross-language ruleset 3 implementation; external human replication.
- **FORCING v0.1:** approval maintained at 9.2.
- Passed: domain separation (genesis personalisation `st-genesis-frc`, ruleset field, separate force key); header layout
  (181 bytes, keep the redundant cumulative impulse); collide → stream → force ordering; tick index t = n − 1; momentum
  book signs; viscosity arithmetic (0.751 ± 0.101 recomputed from the four seeds) and the word "consistent".
- P0: none.

## Findings and what was done

| ID | Finding | Status |
|---|---|---|
| P1-01 | Validator accepted numerically equal floats/bools (1 == 1.0) in header fields; such a block cannot be encoded | Fixed: strict type and wire-range check on every field before anything else (`check_fields`), in encode and both validators (ruleset 1 too) |
| P1-02 | producer checked for length only; a 32-character string passed | Fixed (same check: type bytes, length 32) |
| P1-03 | `validate` does not authenticate the supplied parent state against the parent's state root | Fixed: new `validate_checkpoint` (genesis commitment, hash-linked header history, parent root and totals); `validate` documented as the trusted internal step |
| P1-04 | Cumulative firings / force impulse can leave u64 / i64 | Fixed: such a transition is invalid, checked when building and validating; tests at the i64 boundary |
| P2-01 | Threshold 0: six directions, six identities, one physics | Documented, behaviour kept |
| P2-02 | Ledger-level tests for all six directions | Fixed: 6 directions × thresholds 0, 0.3, 2^32, NumPy = reference, replay |
| P2-03 | More forgeries (parent hash, height, mass, obstacle impulse, malformed types), producer positive control | Fixed |
| P2-04 | Misleading test docstring | Fixed |
| P2-05 | Ruleset 3 not yet in the C ledger | Open |
| P2-06 | Publish genesis commitment, terminal height and tip hash for runs | Fixed (JSON + run note) |
| P2-07 | Time-varying force needs its own cumulative-impulse rule and schedule commitment | Open, noted in spec |

Wording adopted from the review (run note): the narrow box and few seeds "prevent a precise equivalence claim"; the run
demonstrates replayable driven flow, not a new confirmation of the viscosity prediction.

## Round 2 (commit 5b86959)

- **PR #28: 9.2 / 10** (up from 8.8). **Working simulator: 9.0, milestone approved.** P1-01, P1-02, P1-04 and P2-02/03/04
  closed; P2-06 addressed. Physics approval and full-replay approval granted; external-checkpoint approval conditional.
- **P1-03-R2:** "authenticating a state against a supplied header is not equivalent to authenticating the header itself
  against a trusted history": a forger can rebuild a self-consistent hash-linked history around a fabricated state.
  Fixed: `validate_checkpoint` requires `trusted_parent_hash` and checks the history ends there, and that every header
  keeps ruleset 3 and the genesis force parameters; test rebuilds exactly that forgery.
- **P2-R2-01:** ruleset 1 `Block.encode` still did only length checks (Claude's round-2 summary had overstated this).
  Fixed: it now calls `check_block`; test for bool height, 3-vector momentum, out-of-range mass, string producer.
- Reviewer's note: no further simulator-score increase for hardening the same feature; the next increase needs new
  capability or independent conformance (ruleset 3 in the C ledger).

## Round 3 (commit a98d40d): APPROVED, recommend merge

- **PR #28: 9.5 / 10. Working simulator: 9.0 / 10, milestone approved.** P1-03-R2 and P2-R2-01 closed; remaining P0 0,
  P1 0; no further review round required. FORCING v0.1 approval maintained at 9.2.
- Reviewer's limits: static inspection; test counts, coverage and unchanged golden vectors are reported, not executed by
  the reviewer. Checkpoint security is conditional on the caller obtaining its trust anchor independently of the
  untrusted history. Remaining gaps for higher scores: cross-language conformance (ruleset 3 in C) and external
  experimental replication, not blocking defects.
