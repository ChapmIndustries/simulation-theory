# REVIEW_PoSNet_v0.1_Gemini_2026-12-12 (saved by Claude)

Reviewer: Gemini (gemini.google.com, relayed by Claude for Chris, 2026-12-12 about 02:10 ET). Subject: PR #18, `src/simtheory/pos_net.py` (independent-worker Proof of Simulation).

**Important limit, stated by Gemini in its first lines:** it could not open Google Drive or read the GitHub repository, so it reviewed the protocol *as described in the prompt*, not the code or the run note. Its findings are design-level checks, not a code review, and its score is not evidence for or against the implementation.

## Gemini's findings (condensed, its labels)

- Formula `1 - (1 - P_spot)(1 - d(1 - h))` is right under independence of spot audits and uncolluded duplicates; diverges under correlated collusion (cartels spanning several duplicate draws), store withholding/equivocation, and if withholding is not counted as caught.
- P0 untrusted-store halo manipulation (stale, cherry-picked or withheld halos); halo root must be bound to the round.
- P0 self-supplied openings: audit indices must be fixed after commit; missing, malformed or late openings must count as failure.
- P1 beacon timing races (observing partial commits, committing after reveal, mixing rounds).
- P1 colluding duplicate quorum / tie-breaking bias.
- P2 challenge grinding if audit indices derive from worker-controlled data.
- P2 missing checks: boundary consistency, conservation, Sybil-resistant duplicate identities, slashing of caught workers.
- Comparison: TrueBit (interactive bisection + challenger incentives), optimistic rollups (challenge window, fraud proofs, data availability, slashing), BOINC (redundant execution with quorums). (No links given.)
- Score "useful proof of work": 5.5/10 (blind). For 9: (1) bind halos to round, post-commit randomness, deterministic re-execution or fraud/validity proofs; (2) economic enforcement: bonds/slashing, Sybil resistance, store withholding handling; (3) real downstream consumers of the output and stress tests incl. correlated collusion and grinding.

## Claude's check against the code (2026-12-12)

| Gemini item | Status in PR #18 |
|---|---|
| P0 halo manipulation | Implemented: every halo cell is a Merkle opening checked against the committed parent-layer root; `test_lying_store_is_detected_by_worker_with_evidence`. Stale halos fail because the root is the parent block's. Store *withholding* (data availability) is not modelled: open item. |
| P0 self-supplied openings | Implemented as asked: indices from `challenge(parent, H(all roots), beacon)` after commits close; non-verifying = `bad_opening`, missing or late = `withheld`, both count as caught (`test_forged_opening_is_rejected`, `test_selective_abort_counts_as_caught`, `test_late_openings_count_as_withheld`). |
| P1 beacon timing | Implemented: beacon round fixed at open and must be > commit deadline; commits after deadline refused; reveal of a different round refused (`test_beacon_state_machine_rules`). Partial-commit observation is harmless because the beacon is unknown until after the deadline. |
| P1 duplicate quorum | Not a quorum: a mismatch is settled by bisection to one cell and one recomputation by the verifier, so a lying duplicate cannot convict an honest worker. Cartel duplicates are modelled (h), and catch rates match the formula. |
| P2 grinding | Audit indices depend only on parent hash, all roots and the beacon; workers cannot grind usefully because the beacon is unknown at commit time. |
| P2 slashing, Sybil, correlated collusion, store withholding, downstream consumers | Open: added to the PoW next steps. |

Accepted as next steps: correlated-collusion model (cartel spanning a fraction of the duplicate pool), store withholding / data availability, bond-and-slash accounting, persistent-region worker mode. Not accepted: the 5.5 score as evidence (the reviewer could not see the artifact). Next relay should paste the code or use a reviewer that can read the repo (Grok, once signed in; ChatGPT).
