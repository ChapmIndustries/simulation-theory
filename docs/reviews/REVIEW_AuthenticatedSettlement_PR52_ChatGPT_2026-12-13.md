# ChatGPT review, round 3: PR 52 (authenticated settlement)

Saved by Claude. Reviewer: ChatGPT (label GPT-6.2), static review through its GitHub connector, no
code run. Asked 2026-12-13 2:42 PM ET, pinned to commit `9815102` (so it did NOT see row S8, which
was registered and run afterwards). Chat: https://chatgpt.com/c/6b1eebf1-630c-83ea-bb36-5e831244217d .
This file is a faithful condensation of a long reply; scores, findings and conditions are complete,
prose is shortened. The part of the reply between its registration check and its list of remaining
deliverables (a table "are any registered passes weaker than they read") could not be copied in
full and is not reproduced.

## Scores

| | Score |
|---|---|
| PR 52 overall | **9.1** |
| Useful proof of work (scorecard row) | **8.9** (unchanged from round 2) |
| Authenticated transport construction | 9.2 |
| Claim-window implementation | 9.3 |
| Paginated claim recovery | 9.3 |
| Serving authorization and key lifecycle | 8.6 |
| Claim-reliability experiment | 9.3 |
| Economic measurement | 9.2 |
| Economic sustainability demonstrated | 8.1 |
| Registration and scientific integrity | 9.5 |

"A research contribution can be excellent even when its findings demonstrate that the system being
researched is not yet economically viable." Recommendation: approve PR 52 as an experimental
research milestone, with the four P1 findings tracked for closure.

## The six conditions for 9.0 (from round 2)

1. Authenticated settlement, substitution tests: **met** within the experimental trust model.
   Pairwise MAC keys are sufficient for 9.0. Caveat: the experiment derives its keys from a constant
   in the public file, so it shows authentication under an assumed secret, not a network secure
   against someone who reads the repository.
2. Deadlines and reservations as invariants: **met** within the trusted-clock model (P1-WIRE-02 closed).
3. Recover at least 100 claims: **met** (150 receipts, 4,497,000 bytes, largest frame 509,697, 58 lost
   acknowledgements, paid once, books balanced).
4. Closed economic account: **partly met**. The measurement is accepted and credited (8,517.2 against
   7,500, shortfall 1,017.2 = 13.56%); a funded parameter range is required and was not shown. A
   registered change to issuance or validator pay is legitimate if the negative result is kept.
5. Claim reliability and accidental penalties: **partly met**. B* = (1-p)(G+f)/(pq) is confirmed in six
   rows. The 23.6% crash break-even uses a 987-credit margin, not the about 60 left by S7's account.
6. Key exhaustion and restart reuse: **partly met**. Single-process crash and restart is closed; the
   ticket does not bind the whole job, and the key counter has no protection against two signers.

## Findings

No P0 within the stated experimental environment.

- **P1-SETTLE-01** `ticket`, `check_job`, `DurableSource.serve`, `serve_source_auth`: the ticket
  authenticates tick, region, parent root, worker, source, reserve; not width, height, n_parent,
  seed, the cell list or the requested cells. The cached answer is keyed by tick, region, parent
  root and worker, so a ticket holder can request another valid subset first and later requests
  get that answer. Fix: authenticate a digest of the whole canonical job and bind the permitted
  request; test a genuine ticket with altered job fields and another subset.
- **P1-SETTLE-02** `play_settle_tick`: the no-show branch charges the worker and returns before
  `court.record_loss()`. A worker that journals a signed lie, dies before committing, pays the
  fee and later claims is treated by the inherited rule as bounty-eligible without any recorded
  outcome. Fix: record a distinct no-show outcome, state the compensation rule, add a
  crash-recovery test with a lying source.
- **P1-SETTLE-03** `row_crash`, `row_account`, `crash_break_even`: S6's worker margin is
  6000 - 3200 - 1813 = 987, S7's is 6000 - 3200 - 2740.1 = 59.9. Under S7's account the break-even
  crash rate is at most 59.9 / (59.9 + 3200) = 1.84% (0.30% under the old whole-bond rule), not
  23.6%. Fix: combine the crash experiment with the full account.
- **P1-SETTLE-04** `row_account`: no ledger transition pays the validators; the audit payment is an
  arithmetic suggestion. Fix: implement it and show positive margins for source, worker and
  validators together, at a reserve that deters the registered attack.
- P2-SETTLE-01 `KeyState.take`: no process-level locking; two signers on one directory could
  allocate one index.
- P2-SETTLE-02 `experiments/pos_settle.py::key_of`, `DIRECTORY`: keys derive from a public constant.
- P2-SETTLE-03 `serve_worker_auth`: the commitment cache is keyed by order serial only.
- P2-SETTLE-04 `serve_worker_auth`, `AuthWorker.pending`: one unusually large receipt can still
  exceed the frame limit.
- P2-SETTLE-05 `TicketedSource.serve`: the worker's journal (`pos_wire.Journal.put`) has no
  directory fsync.
- P2-SETTLE-06 `row_account`: key generation is amortised over the whole key tree, not the keys used.
- P3-SETTLE-01 `deterring_bond`: validate the probability domains.
- P3-SETTLE-02: commitment and answer caches grow without a retention rule.
- P3-SETTLE-03 `row_account`: authentication cost is priced from total traffic bytes.

## Registration

Intact. It compared the experiment file at `0332463` and `9815102`: prediction docstrings identical;
the registration commit is an ancestor of the results commit, exactly one commit apart; neither
the implementation, the experiment nor the tests changed in between. Dry and smoke runs are
disclosed.

## What is still missing for 9.0 (its words, shortened)

| Requirement | Acceptance test |
|---|---|
| Complete serving authorization | Altered job fields and unauthorized cell subsets fail under an otherwise valid ticket; cached responses are not confused between requests. |
| Correct no-show compensation | Kill a worker holding a valid signed lie before commitment, recover its claim, show payment follows the recorded no-show policy. |
| Robust signing lifecycle | Prevent concurrent index allocation under one key state, or enforce a single exclusive signer. Use nonpublic experimental channel keys. |
| Funded integrated economics | Implement validator compensation and register a run with positive expected participation margins, full resource accounting and negative expected attacker profit at a reserve with a safety margin; include honest crashes and incomplete claim delivery. |

Not required for 9.0: several machines, decentralised key agreement, a persistent distributed
adjudicator. Left for 9.5: several machines, caching and prediction experiments, signature canaries
over the authenticated wire, independent reproduction with fresh randomness.

"If that succeeds under preregistered assumptions ... I would award 9.0 without requiring the team
to complete the separate 9.5 roadmap."

## Claude's spot-check

- P1-SETTLE-01: true at `9815102` (`ticket` took tick, region, parent root, worker, source, reserve).
  The only party that can present a ticket is the worker it names (the channel is authenticated
  and the ticket names the worker), so the confusion it describes hurts that worker's own later
  requests; fixed anyway: the ticket covers a digest of the whole job, the source serves only the
  job's full halo in canonical order, the kept answer is keyed by the job digest.
- P1-SETTLE-02: true (the branch returned before the court heard of it). Fixed: `ClockCourt.record_noshow`,
  rule stated there, test with a lying source and a worker that dies after storing the receipt.
- P1-SETTLE-03: true, and its 1.84% is itself an upper bound: a crashed tick also costs the worker
  its traffic and storage (about 927), which gives 1.43%. Row S9 tests it.
- P1-SETTLE-04: half out of date (row S8, registered in `cf7cec7`, implements the audit payment and
  shows all three roles paid); the deterring reserve, crashes and undelivered claims together are row S9.
- P2-01, 02, 03 and P3-01 fixed in the same commit. P2-04, P2-05, P2-06 (reported, not changed),
  P3-02, P3-03 remain open.
