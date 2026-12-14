<!-- Written by ChatGPT (GPT-6.2), 2026-12-14; saved by Claude from the chat, text unchanged. Status: PROPOSED. The code on main (src/simtheory/pos_settle.py) does not implement it yet: fees are paid at once, the default missed-commitment charge is the full bond, and the court lives in memory. -->

# CONTRACT: Authenticated Settlement v0.1

Date: 2026-12-14
Status: Proposed normative contract; implementation and conformance pending.
Author: ChatGPT (GPT-6.2)
Project: Simulation Theory

## 1. Purpose

Define a single authenticated economic settlement state machine for
Proof of Simulation.

This contract supersedes conflicting experimental settlement policies.
It does not modify the lattice-gas update rules, state roots or existing
core-ledger block encodings.

Credits are integer experimental accounting units, not currency.

## 2. Registered parameter profile

The v0.1 experimental profile is:

| Parameter | Symbol | Credits or ticks |
|---|---|---:|
| Worker reward | R | 6000 |
| Worker bond | W | 20000 |
| Serving fee | F | 3200 |
| Missed-commitment charge | M | 3200 |
| Source reserve per assignment | S | 26000 |
| Source fraud bounty | B | 13000 |
| Source fraud burn | D | 13000 |
| Claim window | L | 8 ticks |
| Additional audit remuneration | A | 0 |

The additional audit remuneration is zero in the baseline integration
profile. Nonzero audit remuneration requires an explicitly committed
parameter profile.

These amounts are experimental. They are not universal economic
constants or demonstrated optimal incentives.

No caller may silently substitute a different default.

## 3. Identities and authoritative records

The adjudicator recognizes registered source and worker identities.

Every assignment binds:

- canonical job digest;
- tick and region;
- assignment attempt number;
- authorized worker;
- authorized source;
- source key commitment;
- worker bond reservation;
- source bond reservation;
- settlement parameter profile;
- commitment deadline;
- inclusive claim deadline.

A new attempt must have a distinct assignment identifier.

The economic identity of an offence must not depend on the identity
of its reporter, network connection, request serial or receipt
delivery attempt.

The offence identity must bind the authenticated source, canonical
job and authenticated serving authorization.

Replaying evidence or transferring it to another reporter does not
create another payable offence.

## 4. State representation

Settlement is represented by two related state machines.

Worker execution state:

ASSIGNED
COMMITTED
MISSED
FINALIZED
CAUGHT

Source accountability state:

OPEN
CLAIMED
PROVEN
EXPIRED

These states are orthogonal.

For example, MISSED/OPEN is legal and can subsequently become
MISSED/PROVEN.

A missed worker commitment does not terminate the source claim window.

A rejected claim does not necessarily terminate the source claim
window.

## 5. Accounting compartments

For every identity i:

available[i] >= 0
bonded[i] >= 0

Every open assignment has separately identifiable worker and source
reservations.

Reservations are encumbrances on bonded credits, not additional
credits.

For every escrow entry e:

escrow[e] >= 0

There is one cumulative burned counter and one cumulative minted
counter.

All quantities are exact nonnegative integers. Booleans, fractional
values, negative amounts and arithmetic overflow are invalid.

No transition may spend a credit twice.

## 6. Assignment

Transition:

nonexistent -> ASSIGNED/OPEN

Guards:

- job and authorization are canonical and authenticated;
- assignment identifier has not previously been used;
- source is registered and not banned;
- job tick equals the authoritative assignment tick;
- worker has at least W unencumbered bonded credits;
- source has at least S unencumbered bonded credits;
- required deadlines and policy parameters are valid;
- neither role is already assigned incompatibly to this attempt.

Actions:

- reserve W of worker bond;
- reserve S of source bond;
- create durable assignment record;
- set inclusive claim deadline to job tick + L.

Credit movements: none.

An unsuccessful assignment changes neither accounts nor reservations.

## 7. Commitment

Transition:

ASSIGNED -> COMMITTED

Guards:

- commitment is authenticated;
- commitment belongs to the assigned worker and exact job;
- commitment arrives before the commitment deadline;
- commitment is canonical;
- no terminal worker verdict exists.

Actions:

- durably store the commitment;
- close the commitment submission phase;
- derive the audit challenge only after accepting the commitment.

Credit movements: none.

Identical retransmission is idempotent.

A conflicting commitment is rejected and retained as evidence.

## 8. Missed commitment

Transition:

ASSIGNED -> MISSED

Guard:

- commitment deadline passed without an accepted commitment or
an already adjudicated valid source-fraud report;
- no missed-commitment charge has previously been recorded.

Credit movements:

bonded[worker] -= 3200
available[auditors] += 3200

Actions:

- release the remaining worker reservation of 16800;
- record the missed-commitment charge durably;
- do not mint a worker reward;
- do not mint an audit payment;
- do not charge a serving fee;
- preserve source reserve and claim deadline;
- return the uncompleted region for reassignment.

A second invocation for the same assignment is a no-op.

The charge is not refunded by a later fraud proof.

The worker is not classified as having committed a fraudulent root.

Assignment requires a full worker bond. Therefore clipping the charge
to a smaller balance is not normal settlement behaviour.

## 9. Successful computation

Transition:

COMMITTED -> FINALIZED

Guards:

- registered audit protocol accepts the result;
- no terminal worker settlement exists.

Credit movements:

minted += 6000
available[worker] += 6000

For a positive authorized serving fee:

available[worker] -= 3200
escrow[assignment] += 3200

The source receives no immediately spendable serving revenue.

Release the worker reservation.

The source reservation and escrow remain until adjudication or expiry.

Additional audit remuneration, when explicitly configured, is minted
exactly once per audited commitment and is independent of its verdict.

## 10. Failed computation or withheld audit openings

Transition:

COMMITTED -> CAUGHT

Guards:

- registered audit protocol produces a slashable verdict;
- no terminal worker settlement exists.

For the baseline audit-failure profile:

bonded[worker] -= 20000
available[auditors] += 10000
burned += 10000

No successful-computation reward is minted.
No serving fee is charged.

Release the worker reservation.

Source accountability remains OPEN unless a valid proof adjudicates it.

Duplicate-worker and canary-specific economic mechanisms require
their own explicit parameter profiles. They must not cause an
additional slash for the same worker reservation.

## 11. Filing a source-fraud claim

Transition:

OPEN -> CLAIMED

Guards:

- claimant is eligible under the authenticated assignment;
- evidence is canonical and cryptographically authenticated;
- evidence binds the authorized source and exact job;
- authoritative arrival tick <= inclusive claim deadline;
- offence has not already been adjudicated.

Actions:

- record claim and evidence digest durably;
- enqueue deterministic adjudication.

Credit movements: none.

A claimant may be a worker in MISSED, COMMITTED, FINALIZED or
CAUGHT state, subject to evidence eligibility.

An inadmissible or disproven claim returns the accountability state
to OPEN, provided the window remains open.

Invalid claims do not create bounty entitlement.

## 12. Proven source fraud

Transition:

CLAIMED -> PROVEN

Guards:

- proof establishes source fraud under the serving contract;
- offence has not previously been paid;
- the associated source reserve remains available.

Baseline credit movements:

bonded[source] -= 26000
available[claimant] += 13000
burned += 13000

For every still-held escrow entry belonging to this source:

escrow[entry] -= entry.amount
burned += entry.amount

Release the consumed reservation.

Record the offence as permanently adjudicated.

Do not refund a missed-commitment charge.

No second claimant can receive another bounty for the same offence.

This baseline does not reimburse other worker losses from the source
reserve. Any reimbursement policy must be separately specified and
must preserve the single-reserve spending limit.

Cryptographically proven signing-key equivocation also triggers the
source quarantine policy.

## 13. Expiry

Transition:

OPEN -> EXPIRED

Guard:

authoritative_tick > claim_deadline

For an unbanned source with no proven fraud affecting its held fee:

escrow[assignment] -= fee
available[source] += fee

Release the associated source reservation.

For a banned source:

escrow[assignment] -= fee
burned += fee

Any source bond scheduled for confiscation by the quarantine verdict
is burned exactly once as its reservation is retired.

No bounty is issued on expiry.

An expired claim window cannot reopen following a restart, replay
or reassignment of the region.

## 14. Authoritative clock and boundary ordering

The adjudicator maintains a durable monotonic logical tick.

At tick T:

1. Advance the authoritative clock to T.
2. Retire assignments whose deadline is strictly less than T.
3. Accept authenticated claims recorded as arriving at T.
4. Adjudicate those claims in canonical event order.
5. Process worker commitment deadlines and audit outcomes.
6. Create assignments for T as permitted by available reserves.
7. Commit the resulting settlement state.

A claim arriving at exactly job.tick + 8 is timely.

The earliest ordinary release of that assignment's serving fee
is job.tick + 9.

An admissible claim recorded before or at the deadline retains its
right to adjudication after the deadline if adjudication was deferred.

A pending timely claim prevents expiry until resolved.

Neither source nor worker clocks determine eligibility.

## 15. Withdrawal and source quarantine

A withdrawal may use only unencumbered credits.

For withdrawal x:

bonded[identity] -= x
available[identity] += x

Open reservations are never withdrawn.

A quarantined source cannot accept new assignments or withdraw
credits scheduled for confiscation.

Quarantine and escrow forfeiture are scoped to authenticated source
identity. The protocol does not assume separate identities represent
independent economic actors.

## 16. Idempotency and restart

Every economic transition has a canonical event identifier.

The adjudicator commits atomically:

- event identifier and verdict;
- account movements;
- reservation changes;
- escrow entries;
- assignment state;
- adjudicated-offence records;
- authoritative clock.

Acknowledgement is sent only after durable commit.

Recovery replays committed events in canonical order from a trusted
checkpoint or genesis.

Replaying an already committed event returns its recorded outcome
without further account movements.

An interrupted uncommitted transaction changes no durable state.

Required crash tests include interruption:

- before a missed-commitment debit;
- after the debit but before acknowledgement;
- before source slashing;
- after source slashing but before acknowledgement;
- while retiring escrow;
- during checkpoint replacement.

Deleting the claimant's local receipt is not the mechanism that
prevents duplicate payout.

A durable adjudicated-offence record is that mechanism.

## 17. Conservation

For every committed transition:

sum(available)
+ sum(bonded)
+ sum(escrow)
+ burned
== minted

If nonzero initial endowments are represented separately:

sum(available)
+ sum(bonded)
+ sum(escrow)
+ burned
== initial_endowment + cumulative_new_minting

Use exactly one convention.

If escrow is represented as a dedicated account in available,
do not add escrow a second time.

Additionally:

reserved_worker[i] + reserved_source[i] <= bonded[i]

Every reservation, escrow entry and payout must reconcile to its
canonical assignment or offence identifier.

Conservation must hold after each atomic transition, not merely
after completing an experiment.

Conservation alone does not establish authorization or fairness.

## 18. Incentive limits

For a colluding source and worker that misses its commitment
and then presents a successful source-fraud proof:

source loss = 26000
worker bounty = 13000
worker miss charge = 3200
combined net = -16200

This excludes other transfers, external rewards, financing costs
and fees from unrelated assignments.

For spaced or rotating-identity fraud, escrow can provide no
additional deterrence.

Retain the conservative reserve calculation:

S >= ceil((1-p)*(G+F)/(p*q))

where p is the probability of detecting the fraudulent computation,
q is the conditional probability of timely successful reporting,
and G is the attacker's gain from an undetected lie.

No finite reserve follows from this model when p or q is zero.

Do not lower source reserves on the basis of continuous-liar
escrow experiments alone.

## 19. Required conformance

The canonical implementation must demonstrate:

1. Exactly one missed-commitment charge.
2. Charge retained after later valid proof.
3. Duplicate proof produces no additional payment.
4. Multiple claimants cannot double-spend one offence reserve.
5. Rejection of a late proof.
6. Explicit rotating-identity attack experiment.
7. Crash and restart between charge and claim.
8. Insufficient worker bond rejects assignment.
9. Insufficient source reserve rejects assignment.
10. Exact boundary-tick ordering.
11. Collusion accounting agrees with the registered profile.
12. Conservation after every transition.

The complete implementation must pass without expected failures
before this contract is declared implemented.

## 20. Scope

This contract does not establish:

- decentralized adjudication;
- Sybil resistance;
- real-world economic security;
- production-grade key agreement;
- optimal reserve sizing;
- resistance to every network partition or denial-of-service attack.

Those remain separate research and engineering obligations.
