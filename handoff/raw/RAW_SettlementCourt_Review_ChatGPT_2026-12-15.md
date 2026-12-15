FILE: handoff/settlement_court/repro_chatgpt_round5.py

```
"""Adversarial regression tests for the Round 5 settlement court.Target commit: 812efd23f2ed78463b28a0d41a782a23be3c0e9aPlace the supplied module at pos_contract.py on PYTHONPATH.Run:    python repro_chatgpt_round5.pyFAIL identifies a contract violation.PASS identifies a regression that has been repaired.ERROR identifies an unexpected test or implementation error.Standard library only. Every test uses an isolated journal."""import jsonimport tempfilefrom pathlib import Pathfrom unittest.mock import patchimport pos_contract as pcW = 20000S = 26000F = 3200B = 13000def event(c, kind, eid=None, **fields):    if eid is None:        eid = f"event-{c.seq}"    c.apply_event(eid, {"type": kind, **fields})def fund(c, identity, amount):
```

FILE: docs/reviews/REVIEW_SettlementCourt_Round5_ChatGPT_2026-12-15.md

# **Adversarial review — Settlement Court, Round 5**

**Date:** 2026-12-15\
**Reviewer:** ChatGPT\
**Disposition:** REJECT FOR ECONOMIC INTEGRATION\
**Score:** 5.2/10\
**Reviewed commit:** `812efd23f2ed78463b28a0d41a782a23be3c0e9a`

## **1. Scope and verification limitations**

I retrieved the complete brief, implementation and normative contract. No other repository files were examined.

- [Implementation](https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/handoff/settlement_court/pos_contract_grok_round5.py.txt?utm_source=chatgpt.com)
- [Normative contract](https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/docs/contracts/CONTRACT_Settlement_v0.1.md?utm_source=chatgpt.com)

The implementation was additionally retrieved through GitHub's connector, which reported blob SHA `5ca1695a14dc098585c26d47c380b4fe75cde276`.

**Execution limitation:** Both attempts to transfer the module into the execution sandbox failed because external network retrieval was unavailable there. Consequently, I have not executed the original module or the reproducer. The expected failures below are derived from direct inspection and deterministic tracing of the retrieved source, not observed execution results.

This is a substantive limitation against the brief. Claude should run the reproducer before accepting the findings as experimentally confirmed.

## **2. Executive verdict**

The court is substantially better at preserving aggregate accounting than it is at preserving economic entitlements.

Those are different properties.

A ledger can conserve every credit while paying the wrong participant, confiscating an innocent participant's bond, losing a valid claim, locking escrow indefinitely, or accepting unauthorized transactions.

The most important newly identified defect is the interaction between deferred fraud adjudication and late worker finalization. A source can receive spendable serving revenue while an unresolved timely fraud claim remains outstanding.

The second is that reversing the order of proof and successful worker finalization can produce permanently stranded escrow.

The third is the discrepancy between live-event validation and journal replay.

These are settlement correctness failures, not numerical precision problems.

## **3. Findings**

Severity definitions:

- **P0:** Fundamental authorization or durable-ledger integrity failure.
- **P1:** Incorrect economic outcome, permanent resource lock or material state-machine failure.
- **P2:** Conformance, validation or robustness defect.
- **P3:** Minor weakness or unresolved policy interpretation.

All findings below are **statically traced, execution pending**.

### **Finding 01 — Claims have no rejection or resolution path**

**P1 | Contract §§11, 14**

Methods: `_claim`, `_advance_tick`, `_validate_event`.

A worker can enter a claim that never receives adjudication. The automatic expiry mechanism correctly avoids expiring CLAIMED assignments, but the court provides no rejection transition, evidence-resolution queue or equivalent resolution mechanism.

Consequently, an unsupported claim can immobilize 26,000 source credits indefinitely.

The contract is right to preserve timely claims. The correct fix is not to expire valid unresolved claims indiscriminately.

**Fix:** Implement durable admissibility and adjudication outcomes. Rejected claims return to OPEN while the window remains open; after its closure, they resolve directly into the appropriate retirement outcome. A deterministic adjudication policy must distinguish unresolved valid evidence from abandoned or inadmissible reports.

### **Finding 02 — Recovery truncation is not durable**

**P1 | Contract §16**

Method: `rebuild_from_journal`.

The recovery routine rewrites the journal using `Path.write_bytes()` without an explicit synchronization barrier.

The ordinary append path synchronizes the file. The recovery path does not.

The reproducer instruments `os.fsync` to expose the missing call. This demonstrates an absent durability operation rather than simulating physical storage failure.

**Fix:** Recover to a verified byte offset using a durable truncation operation. Synchronize the repaired file before allowing the court to acknowledge new operations. Where replacement is necessary, synchronize the replacement and containing directory.

### **Finding 03 — Late finalization of a quarantined, claimed assignment prematurely retires escrow**

**P2 | Contract §§12–15**

Method: `_finalize`.

Sequence:

1. Commit.
2. File a timely claim.
3. Quarantine the source.
4. Advance beyond the claim deadline.
5. Finalize.

The fee is burned immediately, although the claim remains unresolved and its source reservation remains encumbered.

The reproducer assumes that escrow remains held until an explicit adjudication or retirement event.

**Qualification:** This is policy-dependent. If quarantine itself constitutes an authorized final forfeiture verdict, immediate escrow burning may be legitimate. The contract needs to distinguish this from mere quarantine pending investigation.

The suspected third Grok defect — double reserve consumption during expiry following forfeiture — is not established by this reproducer. I do not claim to have confirmed it.

**Fix:** Represent claim resolution, escrow forfeiture and bond confiscation as separately recorded outcomes. State explicitly when quarantine authorizes immediate forfeiture.

### **Finding 04 — Explicit expiry destroys timely claims**

**P1 | Contract §§11, 13, 14**

Method: `_expire`.

The automatic expiry routine excludes CLAIMED assignments, but the explicitly callable expiry handler accepts them.

Predicted result:

| State              | Expected | Current implementation |
| ------------------ | -------- | ---------------------- |
| Accountability     | CLAIMED  | EXPIRED                |
| Source reservation | 26,000   | 0                      |
| Subsequent proof   | Eligible | Rejected               |

This effectively reintroduces the earlier timely-claim defect through a different entry point.

**Fix:** Require OPEN state for ordinary expiry. A CLAIMED assignment must first receive a durable adjudication outcome.

### **Finding 05 — Late finalization pays a source with a pending fraud claim**

**P1 | Contract §§9, 11–14**

Method: `_finalize`.

This is the strongest newly identified economic defect.

The worker commits, files a timely claim and later finalizes after tick 8.

Because the source is not yet PROVEN or quarantined, the late-finalization branch credits the source directly.

| Quantity                 | Expected | Predicted |
| ------------------------ | -------- | --------- |
| Spendable source revenue | 0        | 3,200     |
| Held escrow              | 3,200    | 0         |
| Source accountability    | CLAIMED  | CLAIMED   |

A later valid proof cannot confiscate a fee that is no longer held.

**Fix:** Base fee disposition on adjudicated accountability state rather than the calendar alone. CLAIMED always preserves escrow unless a separate authorized forfeiture verdict applies.

### **Finding 06 — Proof before finalization permanently strands escrow**

**P1 | Contract §§9, 12, 17**

Methods: `_prove`, `_finalize`, `_advance_tick`.

A source is proven fraudulent before the worker finalizes.

The proof consumes the source reserve. Subsequent successful worker finalization creates 3,200 escrow while the source remains PROVEN. Automatic expiry processes only OPEN assignments.

No later ordinary event retires this newly created escrow.

**Proof**

Source becomes PROVEN

**Finalize**

3,200 escrow created

**Expiry**

PROVEN is skipped

Predicted result: 3,200 credits permanently stranded.

**Fix:** Finalization must inspect terminal accountability before creating escrow. Apply the existing forfeiture verdict immediately to subsequently arising fee obligations.

### **Finding 07 — Source-wide forfeiture lacks a persistent policy for later fees**

**P2 | Contract §§12, 13**

Methods: `_prove`, `_finalize`, `_expire`.

The court correctly iterates over all fees already held when fraud is proven. It does not persist a source-wide forfeiture disposition for fees created afterward on other existing assignments.

The reproducer predicts payment of 3,200 on the second assignment.

**Qualification:** Section 12 expressly covers fees held at the time of proof. Whether later fees from other assignments are affected depends on the fraud verdict's scope. Ordinary source fraud need not imply permanent source quarantine.

This is therefore a policy-completeness finding, not an unconditional violation of every interpretation of the contract.

**Fix:** Explicitly bind forfeiture scope to the fraud verdict. Distinguish assignment-specific fraud, source-wide affected obligations and signing-key equivocation.

### **Finding 08 — Proof accepted without a filed claim**

**P0 if externally reachable; P1 with trusted verdict ingress | Contract §§11, 12**

Method: `_prove`.

The method accepts OPEN and CLAIMED states, although the contract defines CLAIMED as the prerequisite for source-fraud adjudication.

A bare attempt identifier is sufficient to invoke:

- Source debit: 26,000.
- Worker credit: 13,000.
- Burn: 13,000.

No claim, evidence digest or authenticated proof is required by this interface.

**Fix:** Require an admissible recorded claim and a verified verdict bound to its evidence, source, authorization and canonical job. If atomic claim-plus-proof submission is desired, specify and implement it explicitly.

### **Finding 09 — Exclusive commitment boundary implemented as inclusive**

**P1 | Contract §§7, 14**

Method: `_commit`.

The contract requires commitment before its deadline. The implementation accepts a commitment exactly at that deadline.

For a deadline of tick 1:

| Arrival tick | Contract | Implementation |
| ------------ | -------- | -------------- |
| 0            | Accept   | Accept         |
| 1            | Reject   | Accept         |
| 2            | Reject   | Reject         |

The inclusive claim deadline is a separate policy and must not be confused with the commitment deadline.

**Fix:** Make the commitment comparison exclusive, or formally amend the contract to adopt inclusive commitments. Align missed-charge scheduling and conformance vectors with that decision.

### **Finding 10 — Invalid assignment deadlines accepted**

**P2 | Contract §6**

Method: `_assign`.

A commitment deadline of −1 can be accepted for an assignment created at tick 0.

The code validates the field's Python type but not its semantic validity.

**Fix:** Validate the deadline against the authoritative assignment tick and the registered deadline policy before reserving either bond.

### **Finding 11 — Acknowledged no-op event identifiers are reusable**

**P1 | Contract §16**

Method: `_apply_and_maybe_append`.

If a validated event produces no state change, the function returns without recording its identifier.

An acknowledged zero-credit mint can subsequently be replaced by a different mint using the same event identifier.

This breaks the durable association between canonical event identifiers and recorded outcomes.

**Fix:** Persist the accepted no-op verdict and payload digest. Separate retransmission of an existing event from acceptance of a new event that happens to have no economic effect.

### **Finding 12 — Replay bypasses live-event validation**

**P0 if journal input is untrusted; otherwise P1 | Contract §§5, 16**

Method: `rebuild_from_journal`.

Recovery invokes `_apply_to_state` directly instead of using the live validation path.

A Boolean authoritative tick is rejected live but accepted when embedded in a syntactically valid journal record.

Other event-schema violations can similarly bypass validation.

**Fix:** Use one canonical event decoder and semantic validator for live application and replay. Verify every record before applying it. Journal hashes are not a substitute for semantic validation.

### **Finding 13 — Malformed complete tail poisons subsequent recovery**

**P1 | Contract §16**

Method: `rebuild_from_journal`.

Recovery tolerates invalid JSON on the final line. Its repair logic then calculates the last newline rather than the last successfully validated record boundary.

A malformed newline-terminated record survives recovery.

Appending another event converts that previously tolerated final record into interior corruption, preventing subsequent replay.

**Fix:** Track the exact byte offset after each successfully accepted record. Either reject complete malformed records or truncate them under an explicit recovery policy. Never resume appending behind an unvalidated record.

### **Finding 14 — Constructor can overwrite the logical journal head**

**P1 | Contract §16**

Methods: `__init__`, `_append_journal`.

The ordinary constructor accepts an existing nonempty journal while initializing its in-memory sequence and preceding hash to genesis.

The next appended transaction conflicts with the existing journal chain.

No concurrent execution is necessary.

**Fix:** Make creation and recovery distinct operations. Reject ordinary construction over an existing nonempty journal.

### **Finding 15 — Public mutable objects bypass journal authority**

**P1 | Contract §§5, 16, 17**

Members: `accounts`, `assignments`.

The caller can move credits between accounts directly while preserving the aggregate conservation identity.

The live state subsequently disagrees with replay.

No event is required.

**Fix:** Keep authoritative state private and expose immutable snapshots. Copy or freeze nested records, not merely the containing dictionary.

### **Finding 16 — Quarantine does not immediately confiscate existing escrow**

**P3 | Contract §15**

Method: `_quarantine`.

The court confiscates unreserved bonded credits but leaves held escrow untouched until expiry or proof.

The reproducer assumes immediate escrow confiscation.

**Qualification:** Delayed forfeiture is compatible with the contract's expiry language. This should not block acceptance unless the intended quarantine policy requires immediate forfeiture. It is included as a policy probe rather than an established defect.

**Fix:** Specify whether quarantine is a restriction pending adjudication or an immediate confiscation verdict.

### **Finding 17 — Withdrawal transition absent**

**P2 | Contract §15**

Method: `_validate_event`.

The event set provides bonding but not withdrawal.

Honest participants have no supported mechanism to recover unencumbered bonded credits.

**Fix:** Implement authorized withdrawals using checked arithmetic and explicit encumbrance and confiscation guards.

### **Finding 18 — Noncanonical event identifiers accepted**

**P2 | Contract §16**

Method: `apply_event`.

The annotated event identifier is a string, but the method does not enforce that type.

Boolean and integer identifiers may also alias one another through Python dictionary equality.

**Fix:** Require a canonical nonempty identifier encoding before lookup, validation or serialization.

### **Finding 19 — Multiple writers can commit incompatible heads**

**P0 without an enforced single-writer deployment rule; otherwise P1 | Contract §16**

Method: `_append_journal`.

Two recovered court instances can hold the same sequence number and preceding hash. Both independently append events using that head.

Both calls may return successfully, although the resulting journal is unrecoverable.

**Fix:** Enforce exclusive writer ownership, verify the durable head while holding the write lock, and make validation, append and publication one serialized transaction.

### **Finding 20 — Reservation reconciliation missing**

**P1 | Contract §17**

Method: `check_invariants`.

The invariant checks only whether the total reservation is less than or equal to the corresponding bond.

It does not establish that aggregate reservations equal the reservations required by each assignment's state.

Removing an active assignment's source encumbrance is consequently invisible to the invariant checker.

**Fix:** Recompute expected reservation totals independently from canonical assignment records and reconcile every account against those totals.

### **Finding 21 — Negative escrow passes invariants**

**P2 | Contract §5**

Method: `check_invariants`.

The checker tests the nonnegativity of account compartments but does not test individual escrow entries.

A negative escrow offset by an increased balance satisfies its aggregate conservation test.

This is an invariant-coverage failure, not evidence that ordinary checked transitions currently generate negative escrow.

**Fix:** Check every monetary compartment and counter for exact integer type, nonnegativity and range. Include every individual escrow entry.

### **Finding 22 — Clock arithmetic is unbounded**

**P2 | Contract §§5, 6, 14; SC-05 interpretation**

Methods: `_advance_tick`, `_assign`.

Clock advancement accepts integers exceeding the module's unsigned 64-bit maximum. Derived claim deadlines use unchecked addition.

**Qualification:** The original contract clearly constrains monetary quantities. A fixed-width clock requires an explicit encoding policy. The module advertises checked unsigned arithmetic, but the precise amendment text was outside the permitted review scope.

**Fix:** Register the clock's canonical width and use checked deadline arithmetic consistently across implementations.

### **Finding 23 — Quarantine and dual-role reservation retirement disagree**

**P3 | Contract §15**

Methods: `_quarantine`, `_finalize`.

A quarantined identity with an active worker reservation retains that reservation during quarantine. Finalization subsequently releases it into unencumbered bonded credits without confiscation.

**Qualification:** Whether those credits must be confiscated depends on the quarantine verdict. Confiscation of all worker-role collateral is not expressly mandated by the base contract.

**Fix:** Record exactly which bonded credits are scheduled for confiscation. Every subsequent reservation release should honor that recorded disposition.

## **4. Findings summary**

Conditional P0

# **3**

P1

# **10**

P2

# **8**

P3

# **2**

23 candidate findings and policy probes; none execution-confirmed in this review.

The P0 classification depends on the court's actual trust and deployment boundaries. A strictly internal state machine with authenticated upstream verdicts and enforced exclusive writer ownership has different exposure from an externally callable adjudicator.

The contract requires those boundaries to be established, not assumed.

## **5. Required adversarial coverage**

| Requested front                  | Assessment                                                                                                   |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Conservation across event orders | Candidate-copy checking inspected; exhaustive permutation testing not run.                                   |
| Double payment or double burn    | Same-attempt terminal guards inspected. Cross-attempt offence identity remains insufficiently specified.     |
| Deadline boundaries              | Commitment equality defect identified. Claim and automatic expiry comparisons appear correct.                |
| Unknown jobs                     | Explicit rejection guards present in the principal assignment handlers.                                      |
| Unknown sources                  | Quarantine creates an account for an unknown identity; identity registration is absent.                      |
| Duplicate events                 | Previously recorded identical events return without additional movements. No-op identity defect identified.  |
| Quarantined sources              | New source assignments rejected. Existing obligation disposition needs clarification.                        |
| Proven sources                   | Same-assignment late fee handling is defective.                                                              |
| Expired assignments              | Ordinary claims and proofs rejected. Explicit expiry of CLAIMED is defective.                                |
| Zero amounts                     | Accepted; existing-account no-ops are not recorded.                                                          |
| Negative amounts                 | Ordinary monetary operations use checked arithmetic. Invalid deadlines remain possible.                      |
| Very large amounts               | Monetary overflow guards present. Clock range is unbounded.                                                  |
| Non-even amounts                 | No monetary division appears in the baseline settlement operations.                                          |
| Every-byte journal truncation    | Not executed. Ordinary incomplete-tail handling inspected.                                                   |
| Duplicate last journal record    | Sequence and preceding-hash checks should reject literal duplication.                                        |
| Cross-journal record replay      | Divergent prefixes should fail. Identical prefixes and absent trusted checkpoints remain a trust limitation. |
| Reordered journal records        | Sequence and hash-chain checks should reject literal reordering.                                             |
| Cut or stale checkpoint          | Exact mismatch checking exists; durable checkpoint storage and replacement are not implemented here.         |
| Live/replay disagreement         | Validation divergence and mutable-state bypass identified.                                                   |
| Returned mutable state           | Public account and assignment objects are mutable; exported checkpoint values are detached primitives.       |

I did not perform the requested exhaustive event-order campaign, crash injection campaign or byte-by-byte truncation sweep. The static findings must not be represented as substitutes for those experiments.

## **6. Pairwise transition analysis**

The following transitions are the highest-priority combinations for the next automated campaign.

| First event | Second event  | Required result                                          |
| ----------- | ------------- | -------------------------------------------------------- |
| Claim       | Expire        | Preserve pending claim                                   |
| Claim       | Late finalize | Preserve escrow                                          |
| Prove       | Finalize      | No stranded escrow                                       |
| Finalize    | Prove         | Forfeit held fee once                                    |
| Quarantine  | Prove         | Consume reserve at most once                             |
| Prove       | Quarantine    | No duplicate reserve confiscation                        |
| Quarantine  | Expire        | Retire scheduled collateral once                         |
| Expire      | Prove         | Reject unless a timely unresolved claim exists           |
| Miss        | Prove         | Preserve missed charge                                   |
| Catch       | Prove         | Independent worker and source penalties                  |
| Finalize    | Catch         | Reject conflicting terminal verdict                      |
| Catch       | Finalize      | Reject conflicting terminal verdict                      |
| Prove       | Prove         | No additional bounty                                     |
| Expire      | Expire        | No additional release or burn                            |
| Quarantine  | Quarantine    | No additional confiscation of previously retired credits |

Every pair should be tested with both orderings, multiple event identifiers, repeated delivery, shared identities, several assignments, and restart between events.

A test suite that only checks aggregate conservation is inadequate.

## **7. Authentication and offence identity**

There is a larger architectural gap beyond the individual reproducer functions.

The contract identifies an offence through authenticated source identity, canonical job identity and serving authorization.

The implementation identifies it with:

```
offence_id = f"{a.source}:{attempt_id}"
```

A distinct assignment attempt is not necessarily a distinct economic offence.

Furthermore, the event schemas do not carry:

- Canonical job digest.
- Source signing-key commitment.
- Serving authorization.
- Commitment digest.
- Audit verdict evidence.
- Fraud evidence digest.
- Authenticated actor identity.
- Canonically committed parameter-profile identifier.

Without those fields, this module cannot independently establish the contract's authenticated settlement rules.

It may be a useful internal accounting engine beneath a separately verified adjudication layer. It is not, by itself, the complete authenticated settlement court.

I cannot determine whether the required upstream verification layer exists because the brief expressly limits repository inspection to two files.

## **8. Contract conformance matrix**

"Yes" means the required behavior is substantially represented in the inspected code, not that conformance has been experimentally demonstrated.

| Contract clause                          | Implemented   | Assessment                                                                  |
| ---------------------------------------- | ------------- | --------------------------------------------------------------------------- |
| §1 Single settlement authority           | Partly        | Mutable state and multiple writers undermine authority.                     |
| §2 Registered parameter profile          | Yes           | Baseline amounts match.                                                     |
| §3 Authenticated identities and offences | No            | Essential authenticated bindings absent.                                    |
| §4 Orthogonal accountability states      | Partly        | States exist; resolution lifecycle incomplete.                              |
| §5 Accounting compartments               | Partly        | Checked money arithmetic; incomplete invariant coverage.                    |
| §6 Assignment                            | Partly        | Bond reservation present; deadline and authorization gaps.                  |
| §7 Commitment                            | Partly        | State transition present; authentication and boundary defect.               |
| §8 Missed commitment                     | Partly        | Baseline debit present; reassignment output absent.                         |
| §9 Successful computation                | Partly        | Reward and fee correct; late settlement defects.                            |
| §10 Failed computation                   | Partly        | Baseline slash correct; verdict authentication external or absent.          |
| §11 Filing claims                        | Partly        | Timeliness present; evidence and rejection lifecycle absent.                |
| §12 Proven source fraud                  | Partly        | Correct nominal movements; prerequisite and offence identity defects.       |
| §13 Expiry                               | Partly        | Ordinary retirement present; claimed-state bypass.                          |
| §14 Clock and boundary ordering          | Partly        | Monotonic clock present; full canonical ordering absent.                    |
| §15 Withdrawal and quarantine            | Partly        | Withdrawal absent; confiscation scope incomplete.                           |
| §16 Idempotency and restart              | Partly        | Hash-chained journal present; significant durability defects.               |
| §17 Conservation                         | Partly        | Aggregate equation checked; reconciliation incomplete.                      |
| §18 Incentive limits                     | Not checkable | Requires economic experiments and authenticated offence handling.           |
| §19 Required conformance                 | Not checkable | No accompanying test suite permitted in this review.                        |
| §20 Scope limitations                    | Yes           | No claim of decentralized or Sybil-resistant adjudication established here. |

## **9. Ten mandatory property-based invariants**

Before this module controls simulated credits in the running system, I would require the following independent properties.

### **I01 — Monetary conservation**

After every accepted event and recovery:

\\[ M-D=\sum_i A_i+\sum_i B_i+\sum_j E_j \\]

Every quantity must also be a valid nonnegative integer within its registered encoding range.

### **I02 — Exact reservation reconciliation**

For each identity, independently derive worker and source encumbrances from the assignment records.

The resulting totals must equal the recorded reservations exactly, rather than merely remain below the total bond.

### **I03 — Worker terminal exclusivity**

Every assignment produces at most one terminal worker outcome.

Successful reward, missed charge and audit-failure slash must not be combined unless expressly authorized by a separate registered policy.

### **I04 — Single source-reserve consumption**

For every reservation, cumulative bounty, burn, reimbursement and other consumption must never exceed its original value.

Releasing collateral is distinct from consuming it.

### **I05 — Canonical offence uniqueness**

For every authenticated economic offence:

\\[ \text{cumulative bounty payments}\leq 13000 \\]

Changing reporters, attempt identifiers, transport metadata or delivery identifiers cannot create another entitlement for identical evidence.

### **I06 — Claim preservation and eventual resolution**

A timely admissible unresolved claim cannot be extinguished by expiry, restart, worker settlement or an unrelated event.

A deterministically rejected claim cannot immobilize collateral forever.

### **I07 — Escrow disposition completeness**

Every fee obligation must occupy exactly one current disposition:

- Held.
- Released to its legitimate recipient.
- Burned under an authorized verdict.

Terminally resolved obligations cannot leave unreachable escrow balances.

### **I08 — Canonical deadline enforcement**

Generate events at each deadline minus one, exactly at the deadline and plus one.

Live execution, replay and independent implementations must agree on all outcomes.

### **I09 — Durable event identity and recovery equivalence**

For every accepted event identifier, persist exactly one payload and outcome.

For every committed journal prefix:

\\[ \operatorname{Replay}(J)=\operatorname{LiveState}(J) \\]

Include no-op acknowledgements, duplicated delivery, conflicting identifiers, malformed records and interrupted journal repair.

### **I10 — Authorization and rejected-event atomicity**

Every accepted monetary movement must have a canonical authenticated justification.

Every rejected event must leave all authoritative state, journal bytes, reservations, counters and economic entitlements unchanged.

## **10. Scoring**

Overall settlement court score — provisional

## **5.2**

/ 10

Baseline accounting arithmetic

8.5

State-machine correctness

5.0

Authentication and offence identity

3.0

Journal durability and recovery

5.0

Invariant completeness

5.0

Implementation maintainability

7.0

Overall score is a risk-weighted reviewer judgment, not an arithmetic mean or measured test-pass percentage.

The implementation deserves credit for candidate-state application, checked arithmetic, separate encumbrances, hash-chained journaling, ordinary append synchronization and recognizable economic state machines.

Those foundations should be retained.

### **What a 9.0 requires**

1. Repair the definite claim, escrow and deadline transition defects.
2. Establish the authenticated event-ingress boundary and canonical offence identity.
3. Implement claim rejection and withdrawal.
4. Enforce exclusive durable journal ownership.
5. Unify validation between live execution and replay.
6. Make journal repair and checkpoint replacement crash-safe.
7. Encapsulate authoritative mutable state.
8. Enforce all ten independent invariants.
9. Pass all registered contract conformance vectors without expected failures.
10. Demonstrate reproducible randomized event campaigns, exhaustive bounded transition permutations, crash injection and independent replay verification.

## **Final recommendation**

Do not merge Round 5 as the authoritative settlement implementation.

Continue using it as an isolated experimental accounting engine while repairing the economic lifecycle and durable-state defects.

The most important lesson from this round is that **conservation is necessary but not sufficient for settlement correctness**. The next round should prioritize entitlement correctness, authenticated verdicts and complete state-machine transitions before expanding the economic experiments.

**Verification status:** Static adversarial review delivered, with a runnable but unexecuted reproducer. Findings 03, 07, 16, 22 and 23 require policy interpretation before being treated as mandatory regression failures. The requested execution-based acceptance criteria remain outstanding.
