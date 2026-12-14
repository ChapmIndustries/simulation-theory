# Unified settlement contract, quantum controls registration v3, tampered-chain conformance

Reviewer: ChatGPT (GPT-6.2, Medium). Date: 2026-12-14. Pinned commit ae3b39d (PR 62). Chat: https://chatgpt.com/c/6b1f9783-46f8-83ea-a542-27396a344561
Saved by Claude from the chat as plain text (formulas appear twice, once one symbol per line and once on one line; tables are one cell per line).

## Claude's check before use

- Checked in the source: `noshow: int | None = None` is the default of the authenticated settlement (full bond when None) and `ClockCourt.record_noshow` documents that the claim is still paid with the bounty. Both of ChatGPT's corrections to its earlier review hold.
- **Scores unchanged by ChatGPT: Proof of Work 9.0, quantum 9.5, engineering 9.2 (provisional).**
- The contract text is also saved on its own as `docs/contracts/CONTRACT_Settlement_v0.1.md` (status: proposed, not implemented). The body of the proposed test file did not survive in the page text (only its header did) and ChatGPT states it was never executed; the tests will be written against the real classes when the contract is implemented.
- The controls registration v3 is a draft, saved on its own under `docs/reviews/DRAFT_Registration_WalkCoherenceControls_v3_ChatGPT_2026-12-14.md`. It is NOT registered: nothing is frozen, no job is submitted, and any IBM job needs Chris's typed yes. Its 3 processor-seconds per circuit is a planning figure, not a measured one.
- Section 3.3's invariant matrix is a source-level reading; the executed matrix is `runs/2026-12-14_validator_mutation_matrix.md` (43 of 44 caught, survivor F2 = ChatGPT's "exact force threshold equality" gap, confirmed).

## Reply as received

ChatGPT said:
Simulation Theory — Settlement, quantum controls and consensus conformance

Reviewer and contract author: ChatGPT (GPT-6.2)
Date: December 14, 2026
Review target: PR 62, commit ae3b39dfe9772cae20628c2e0eb9f9b189c4384e
Escrow comparison: PR 51, commit cfc1003fee74c0742e97448aa88c474f20b5a2ad
Prepared for: Chris and Claude

This review is being delivered in Markdown in the chat, without modifying Google Drive or the repository.

The pinned GitHub sources are accessible. I have also located the previous combined review, including its outstanding quantum, settlement and engineering findings.

The central objectives of the three deliverables are:

Settlement: unify authenticated serving, escrow, missed commitments, fraud adjudication and credit conservation into one normative state machine.

Quantum: move beyond demonstrating that one selected device can pass a coherence witness, toward a controlled and reproducible hardware experiment with a fixed stopping rule.

Engineering: distinguish agreement among three implementations from demonstrable coverage of individual consensus invariants.

The previous scores recorded in the repository are the baseline against which changes must be judged, not scores automatically awarded for writing new contracts.

Dimension

Previous score

Proof of Work

9.0

Quantum

9.5

Engineering

9.2 (provisional)

Scientific value

9.4

Source: docs/reviews/REVIEW_Quantum_PR47_PR60_PoW_ChatGPT_2026-12-14.md, lines 5–20.
GitHub

1. Unified settlement contract
1.1 Corrections to my previous review
Finding POW51-01 — The default no-show charge is not 3,200

The authenticated settlement implementation has the following parameter:

Python
Run
noshow: int | None = None

src/simtheory/pos_settle.py, tool-indexed lines 712–723.

The documented meaning of None is the old full-bond rule. An explicit integer instead invokes the fixed-charge branch, which takes the smaller of the specified charge and the worker's available bond and credits the auditors.

Consequently:

Implementation or proposal

No-show charge

Authenticated settlement function default

Full bond

PR 51 experimental fixed charge

6,000

Proposed unified contract

3,200

The 3,200 figure in my previous review was a proposed policy, not the authenticated function's default. That distinction is now confirmed.

There is a further issue: specifying 3,200 at an experimental call site would not make it the canonical default. The authenticated API must enforce the chosen policy itself.

P1 remains open.
GitHub
+2

Finding POW51-08 — A worker that misses its commitment may still receive a fraud bounty

Confirmed at src/simtheory/pos_settle.py, lines 641–651.

The ClockCourt.record_noshow() documentation explicitly states:

the claim is paid once as any report of a lie is, with the bounty.

The worker's loss is recorded without marking it caught. Thus the intended policy on the authenticated branch already agrees with my earlier recommendation: the missed-commitment charge stands, but legitimate reporting of source fraud remains eligible for compensation.

Important qualification: the documentation establishes the intended policy. It does not independently establish restart safety, exactly-once processing or every inherited claim-accounting path.

GitHub
Finding POW51-09 — Serving-fee escrow is not yet unified

The authenticated play_settle_tick() credits the serving fee directly to the source (pos_settle.py, lines 745–748).

In PR 51, the separate EscrowCourt holds fees in an escrow account (pos_wire.py, lines 848–876).

These are competing settlement paths, not two descriptions of a single implementation.

P1: The authenticated path must become the sole authoritative settlement mechanism. The experimental escrow implementation should either delegate to it or remain explicitly marked noncanonical.

GitHub
+1
Finding POW51-10 — Settlement durability remains an architectural blocker

The authenticated module documents that the adjudicator retains its court in memory (pos_settle.py, lines 34–38). Durable worker receipts and durable source signing-key counters therefore do not imply durable economic settlement.

A crash between payment and acknowledgement must not permit a second payment. A crash between charging a worker and recording that charge must not permit a second charge.

These are consensus-accounting requirements, not merely network reliability improvements.
GitHub

P1 before production settlement.

1.2 Proposed file: docs/contracts/CONTRACT_Settlement_v0.1.md

The following is the normative specification I recommend. Its monetary parameters are explicit design decisions, not claims that these amounts have already been implemented or empirically optimized.

Markdown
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

1.3 Important design decisions in the contract

I deliberately resolved several ambiguities rather than inheriting them from the experimental implementations:

Orthogonal states: a worker's missed commitment cannot erase a source's accountability.

Expiry after tick eight: the original window's final tick remains available for claims.

Source-wide escrow forfeiture: follows PR 51's intended policy, without pretending it defeats rotating identities.

Durable payment authorization: exactly-once settlement depends on persistent court records, not on successfully deleting a receipt.

Fixed experimental fraud allocation: 13,000 bounty and 13,000 burned. Existing worker-loss reimbursement logic must be reconciled explicitly with this proposed allocation rather than silently added to it.

The last point is particularly important. A conservation identity can balance perfectly while the implemented payout differs from the intended economic policy.

1.4 Integration tests — verified API and remaining limitations

The signatures I could verify from the authenticated implementation are:

Python
Run
ClockCourt(books: E.Books, params: E.Params,
reg: S.Registry, window: int)

ClockCourt.record_noshow(self, job: N.Job,
worker: str, fee: int) -> None

ClockCourt.close_expired(self, now: int) -> int

ClockCourt.assign(self, job: N.Job, worker: str,
source: str, reserve: int) -> S.Assignment

ClockCourt.claim(self, job: N.Job, claimant: str,
r: S.Response | None,
cost: P.Cost | None = None) -> S.Claim

ClockCourt.release(self, job: N.Job) -> None

ClockCourt.withdraw(self, source: str, amount: int) -> int

Source: pos_settle.py, lines 637–688. The settlement function itself is defined at lines 712–716, and receipt recovery at lines 759–774.

The existing test suite contains a reusable authenticated source/worker test rig, tests/test_pos_settle.py, lines 31–47 onward.

I have not yet established every constructor and fixture dependency needed to provide twelve genuinely runnable integration tests. In particular, marking an invented interface xfail would be a poor solution: those tests could fail because the test author guessed the API, rather than because the implementation violated the contract.

The appropriate distinction is:

Test

Expected contract behaviour

Current assessment

T01

One charge per missed assignment

Idempotency not established

T02

Charge stands after proof

Intended behaviour present

T03

Duplicate proof pays nothing

Requires inherited court verification

T04

Two claimants, one slash

Requires inherited court verification

T05

Late proof rejected

Clock enforcement present

T06

Rotating identities preserve escrow evasion result

Experimental evidence exists

T07

Restart between charge and proof

Expected failure: court is in memory

T08

Insufficient worker bond refuses assignment

Not established

T09

Insufficient source reserve refuses assignment

Requires inherited assignment verification

T10

Claim at deadline accepted, next tick rejected

Clock ordering present

T11

Collusion loses exactly 16,200

Depends on actual payout waterfall

T12

Conservation after every transition

Existing partial enforcement

GitHub
+3

A central issue for Claude: the test suite must exercise the monetary operations themselves, not only the court's record of those operations. Calling record_noshow() alone is not equivalent to charging a worker. Currently, the debit and credit occur outside that method.

Additional verification of the no-show bounty

The existing integration test at tests/test_pos_settle.py, lines 611–643, resolves the remaining uncertainty about actual payment behaviour.

With its experimental amounts, that test checks that a worker:

Pays a 250-credit no-show charge.

Subsequently receives a 500-credit bounty against a 1,000-credit source reserve.

Does not recover the original 250-credit charge.

Cannot obtain another payment by submitting the same evidence.

This is stronger evidence than the method documentation alone. The relevant policy is already implemented and has an existing integration test.

The saved previous review's proposed 3,200/26,000/13,000 profile therefore changes the amounts and durability requirements, not this particular bounty eligibility rule.
GitHub

1.5 Proposed file: tests/test_pos_settlement_contract.py

The following candidate uses the existing authenticated test rig and its real methods. Rig.play(), lie_for(), ClockCourt.claim_at(), Wr.file_claim() and SS.recover_claims() are all present in the pinned repository.

Sources: tests/test_pos_settle.py, lines 31–92, 424–453 and 595–643.

The code is intended to run with the existing pytest suite. I have not executed it against a local checkout, so it is an unexecuted integration-test candidate, not a certified passing test file.

The strict expected-failure markers deliberately expose implementation gaps. A future unexpected pass requires review and removal of its marker.

Python
Run
"""Integration requirements for CONTRACT_Settlement_v0.1.

Run:
PYTHONPATH=src pytest -q tests/test_pos_settlement_contract.py

The authenticated Rig supplies real source and worker processes
implemented as threads, real signed evidence, and real court books.

Strict xfails identify known contract gaps. They are not permission
to weaken the specification.
"""

import pytest

from test_pos_settle import Rig, lie_for, rig # noqa: F401
from test_pos_wire import world # noqa: F401

from simtheory import pos_econ as E
from simtheory import pos_serve as S
from simtheory import pos_settle as SS
from simtheory import pos_wire as Wr

WORKER_BOND = 20_000
SOURCE_RESERVE = 26_000
MISS = 3_200
BOUNTY = 13_000
FEE = 3_200
WINDOW = 8

def total(books, who):
"""Economic holdings, counting available and bonded credits."""
return books.balance.get(who, 0) + books.bond.get(who, 0)

Test-file acceptance limitations

Claude should not close the settlement finding solely because this file runs with expected failures.

Three tests remain deliberately narrower than the final acceptance requirements:

Test

Remaining work

T06

Port the actual nine-identity E6 experiment into the canonical authenticated settlement path.

T07

Replace the reconstruction probe with real durable persistence and crash-injection tests.

T12

Instrument internal atomic transactions, not merely public method boundaries.

T01 also needs a second replay scenario that succeeds idempotently instead of merely rejecting the duplicate assignment.

The two-worker test establishes replay protection against a different claimant using the same evidence. It does not establish general offence deduplication across legitimate reassignments.

These distinctions prevent us from claiming complete integration coverage prematurely.

2. Quantum controls registration
2.1 The central physics decision

The correct control is not another isolated Ramsey experiment. It must execute the same walk, erase coherence between position-register basis states at the end of the walk, and then apply the same momentum-measurement transform.

The simplest exact construction is complete computational-basis dephasing of the position register.

Let the walk's final density operator be

𝜌
=
∑
𝑦
,
𝑧
,
𝑐
,
𝑐
′
𝜌
𝑦
𝑐
,
𝑧
𝑐
′
∣
𝑦
,
𝑐
⟩
⟨
𝑧
,
𝑐
′
∣
.
ρ=
y,z,c,c
′
∑
​

ρ
yc,zc
′
​

∣y,c⟩⟨z,c
′
∣.

For each position-register qubit, apply the complete dephasing channel

𝐷
𝑗
(
𝜌
)
=
1
2
(
𝜌
+
𝑍
𝑗
𝜌
𝑍
𝑗
)
.
D
j
​

(ρ)=
2
1
​

(ρ+Z
j
​

ρZ
j
​

).

Applying this independently to every position qubit removes every term with distinct position indices:

𝐷
(
𝜌
)
=
∑
𝑦
,
𝑐
,
𝑐
′
𝜌
𝑦
𝑐
,
𝑦
𝑐
′
∣
𝑦
,
𝑐
⟩
⟨
𝑦
,
𝑐
′
∣
.
D(ρ)=
y,c,c
′
∑
​

ρ
yc,yc
′
​

∣y,c⟩⟨y,c
′
∣.

After the Fourier transform, the probability of momentum
𝑘
k and coin
𝑐
c becomes

𝑝
𝐷
(
𝑘
,
𝑐
)

=
∑
𝑦
∣
⟨
𝑘
∣
𝐹
∣
𝑦
⟩
∣
2
𝜌
𝑦
𝑐
,
𝑦
𝑐

=
1
𝑁
∑
𝑦
𝜌
𝑦
𝑐
,
𝑦
𝑐

=
𝑃
(
𝑐
)
𝑁
=
𝑑
(
𝑘
,
𝑐
)
.
p
D
​

(k,c)
​

=
y
∑
​

∣⟨k∣F∣y⟩∣
2
ρ
yc,yc
​

=
N
1
​

y
∑
​

ρ
yc,yc
​

=
N
P(c)
​

=d(k,c).
​

This is exact for every momentum bin, not an asymptotic approximation.

Matched coherent and dephased experiments
The coin distribution is retained. Only coherence between distinct positions is removed.

A crucial implementation detail is that applying one deterministic pattern of Z gates does not dephase a pure state. It merely changes its phases.

An exact channel can instead be implemented with ancillas: one fresh ancilla initialized to zero per position qubit, a CNOT from each position qubit to its ancilla, and no measurement conditioning on those ancillas.

This construction avoids requiring eight separately submitted phase-mask circuits for a three-qubit position register.

The earlier registration establishes the unchanged coherent witness, measurement encoding, shot count and verdict ticks (momentum_record.py, lines 56–78 and 88–116).
GitHub

2.2 Exact finite-sample bounds

The earlier bootstrap-extreme procedure does not furnish a distribution-free finite-sample confidence guarantee.

We can replace it with a conservative, mathematically guaranteed concentration bound.

Define the per-outcome contrast weight

𝑤
𝑖
=
𝑞
𝑖
−
𝑑
𝑖
∑
𝑗
(
𝑞
𝑗
−
𝑑
𝑗
)
2
.
w
i
​

=
∑
j
​

(q
j
​

−d
j
​

)
2
q
i
​

−d
i
​

​

.

Then

𝐶
(
𝑝
)
=
∑
𝑖
𝑝
𝑖
𝑤
𝑖
,
𝐶
^
=
1
𝑛
∑
ℓ
=
1
𝑛
𝑤
𝑋
ℓ
.
C(p)=
i
∑
​

p
i
​

w
i
​

,
C
=
n
1
​

ℓ=1
∑
n
​

w
X
ℓ
​

​

.

Writing
𝑅
𝑤
=
max
⁡
𝑖
𝑤
𝑖
−
min
⁡
𝑖
𝑤
𝑖
R
w
​

=max
i
​

w
i
​

−min
i
​

w
i
​

, Hoeffding's inequality gives the one-sided lower bound

𝐿
𝐶
=
𝐶
^
−
𝑅
𝑤
ln
⁡
(
1
/
𝛼
)
2
𝑛
.
L
C
​

=
C
−R
w
​

2n
ln(1/α)
​

​

.

Under independent, identically distributed shots,

Pr
⁡
(
𝐿
𝐶
>
𝐶
)
≤
𝛼
.
Pr(L
C
​

>C)≤α.

For total variation, use its characterization as the maximum discrepancy over subsets of outcomes. If there are
𝑚
m possible outcomes,

Pr
⁡
⁣
[
TV
⁡
(
𝑝
^
,
𝑝
)
>
𝜖
]
≤
(
2
𝑚
−
2
)
𝑒
−
2
𝑛
𝜖
2
.
Pr[TV(
p
​

,p)>ϵ]≤(2
m
−2)e
−2nϵ
2
.

Thus

𝜖
𝑚
=
ln
⁡
(
(
2
𝑚
−
2
)
/
𝛼
)
2
𝑛
,
ϵ
m
​

=
2n
ln((2
m
−2)/α)
​

​

,

and a guaranteed upper bound is

𝑈
𝑞
=
TV
⁡
(
𝑝
^
,
𝑞
)
+
𝜖
𝑚
.
U
q
​

=TV(
p
​

,q)+ϵ
m
​

.

At 8,192 shots and a one-sided error allocation of 0.001:

Outcome count

TV uncertainty allowance

8

0.0276

16

0.0331

These are non-asymptotic coverage guarantees, not claims that the intervals are shortest possible or have exactly 99.9% coverage. The guarantees are conservative.

For control circuits, use the same machinery to establish proximity to
𝑑
d and an upper contrast bound. Do not merely declare that a noisy control failed the coherent test: noise alone could produce such a failure.

2.3 Proposed file: runs/2026-12-14_walk_coherence_controls_v3_registration.md
Markdown
# Controlled replication of the momentum coherence witness

Registration: hwalk-coherence-controls-v3
Date: 2026-12-14 UTC
Status: DRAFT — no hardware submission authorized before freeze.
Author: ChatGPT (GPT-6.2)

## 1. Background

The first registered momentum experiment failed on IBM Kingston.
The second passed on IBM Fez.

The historical headline remains one of two devices passed.

This experiment tests reproducibility across a fixed device panel
and introduces an end-to-end deliberately dephased control.

It also replaces approximate bootstrap-extreme decision bounds
with guaranteed finite-sample coverage bounds.

The previous registrations remain closed and their outcomes
are not overwritten.

## 2. Primary question

Can the registered Hadamard walk produce a momentum distribution
with the required interference contrast and closeness to the
contract prediction, while an otherwise matched deliberately
dephased walk produces the expected phase-erased distribution?

The claim concerns the observed circuits and measurement apparatus.

It is not a device-independent quantum witness, demonstration
of quantum advantage, or evidence that the universe is simulated.

## 3. Device panel

The panel contains exactly three devices:

1. ibm_kingston
2. ibm_fez
3. A third operational IBM Heron r2 or newer device.

Choose the third device from the eligible devices at the first
recorded discovery snapshot, excluding Kingston and Fez.

Selection:

- fewest pending jobs;
- ties broken by ascending lexicographic backend name.

Commit the complete discovery snapshot and resulting three
device names before submitting any circuit.

Once fixed, there are no substitutions.

An unavailable panel device produces an incomplete programme,
not permission to select a more favourable replacement.

## 4. Calibration replication

Two completed jobs are required from each panel device.

The two jobs must:

- use distinct provider calibration snapshots;
- have distinct calibration timestamps;
- be submitted at least 24 hours apart;
- use the same logical circuit definitions;
- use the same physical-qubit mappings where available.

Record all calibration identifiers, timestamps, mappings and hashes.

If the original physical mapping becomes unavailable, do not
silently select another mapping. Record the affected slot as
incomplete under this registration.

No intervening unregistered experimental jobs may inform changes
to the circuit, layout, compiler configuration or decision rule.

## 5. Experimental configurations

The full programme uses:

ticks = [2, 3, 4, 5, 6]
verdict_ticks = [2, 3, 4]
shots_per_circuit = 8192
start_coin = L

For each tick, retain the steps-grow position-register encoding
and the Fourier transform without swaps from
hwalk-momentum-L-v2.

The integer-contract momentum prediction is q_t(k,c).

The fully position-dephased rival is

d_t(k,c) = P_t(c) / N_t

where N_t is the encoded position-register dimension.

Use the exact registered contract predictions.

Do not fit either prediction to hardware observations.

## 6. Coherent circuit

For each tick t:

1. Initialize the original walk register and coin.
2. Prepare the registered start state L.
3. Apply the original registered Hadamard walk for t steps.
4. Insert a compiler barrier across position and coin.
5. Apply the registered momentum measurement transform.
6. Measure the position register and coin.

The measured outcome order must agree with the existing
momentum record encoding.

No readout mitigation, postselection or noise extrapolation.

## 7. Dephased control circuit

Let the position register contain r qubits.

Allocate r additional ancillas, all initialized to |0>.

Execute:

1. The identical initial preparation and t-step walk.
2. A barrier across the walk register, coin and ancillas.
3. For j = 0, ..., r-1, apply CNOT(position[j], ancilla[j]).
4. A barrier across all qubits.
5. The identical Fourier measurement transform on position.
6. Measure the position register and coin exactly as in the
coherent circuit.

The ancillas are not part of the scored output.

If measured for provider or diagnostic reasons, marginalize
over every ancilla outcome without postselection.

The coin must not be copied or dephased.

Do not replace the CNOT operation by a deterministic Z mask.

## 8. Proof of the ideal control

The walk can be written

|psi> = sum_(y,c) a_(y,c) |y,c>.

The ancilla-copy operation produces

sum_(y,c) a_(y,c) |y,c>|y>_A.

Tracing out the ancillas produces

rho_D =
sum_(y,c,c')
a_(y,c) conjugate(a_(y,c'))
|y,c><y,c'|.

Every coherence term between different positions is zero.

For the Fourier transform,

|<k|F|y>|^2 = 1/N.

Therefore the joint measured distribution is

p_D(k,c)
= sum_y |a_(y,c)|^2 / N
= P(c)/N
= d(k,c).

This equality holds exactly in the ideal circuit.

The absence of final swaps only permutes the momentum labels
and does not alter the flat conditional distribution.

## 9. Physical implementation and validation

Choose layouts and transpilation settings before hardware
submission.

The coherent and dephased variants must share the same physical
position qubits, coin qubit and measurement-transform mapping.

The dephased variant additionally requires reachable ancillas.

Publish the ancilla mapping and additional two-qubit gate counts.

Compiler optimization must not remove the dephasing operations
or move them across the Fourier transform.

Before freezing:

- simulate every coherent circuit noiselessly;
- verify equality to the contract distribution q;
- simulate every dephased circuit noiselessly;
- verify equality to d after marginalizing ancillas;
- verify logical and transpiled measurement bit ordering;
- retain and hash all compiled circuit descriptions.

Use exact arithmetic where possible.

For numerical statevector checks use maximum absolute
probability error <= 1e-10.

A failed ideal check prevents hardware submission.

## 10. Readout controls and phase diagnostics

For each verdict tick and each physical measurement mapping,
include the v2 all-zero and all-one readout circuits.

Include the v2 momentum-one phase-check circuit in the full
programme.

These remain diagnostics and do not alter the registered
primary decision thresholds.

Publish ideal-outcome rates and bitwise error rates.

Good performance on these diagnostics does not exclude
state-dependent or correlated measurement errors.

## 11. Interleaving

For each tick t the full circuit bundle contains:

coherent walk
dephased walk
all-zero readout
all-one readout
momentum-one phase check

Each circuit has 8192 shots.

Construct the ordered submission manifest before obtaining
hardware counts.

For first-calibration jobs use ascending tick order.

For second-calibration jobs use descending tick order.

Within each bundle alternate coherent-first and dephased-first
as a function of tick parity and calibration slot.

The readout and phase diagnostics follow the paired walk
circuits in their fixed order.

This is submission-order interleaving.

Do not claim provider execution-order interleaving unless
execution metadata establishes that ordering.

## 12. Per-circuit statistics

Let p_hat be the normalized raw outcome counts.

For every tick define

v_i = q_i - d_i
D = sum_i v_i^2
w_i = v_i / D

The contrast statistic is

C_hat = sum_i p_hat_i * w_i.

It is a normalized projection and may exceed one.

It is not a literal percentage or fraction of coherence.

Define

TV(a,b) = sum_i |a_i-b_i| / 2

and

delta_t = TV(q_t,d_t) / 2.

The coherent thresholds are unchanged from v2:

true C > 1/2
true TV(p,q) < delta_t

## 13. Guaranteed finite-sample bounds

Use one-sided alpha = 1/1000.

The sampling assumption is independent, identically distributed
outcomes within a circuit conditional on its compiled circuit
and physical device state.

Let n = 8192 and m = 2*N_t.

Define

R_w = max_i(w_i) - min_i(w_i)

h_C = R_w * sqrt(log(1/alpha)/(2*n))

h_TV = sqrt(log((2^m-2)/alpha)/(2*n)).

The guaranteed contrast bounds are

L_C = C_hat - h_C
U_C = C_hat + h_C.

The guaranteed upper distance bounds are

U_q = TV(p_hat,q) + h_TV
U_d = TV(p_hat,d) + h_TV.

Each relevant one-sided bound has failure probability at most
alpha under the stated sampling assumptions.

Proof for contrast: Hoeffding's inequality for bounded
independent random variables.

Proof for distance: total variation is the maximum discrepancy
over outcome subsets. Apply the one-sided Bernoulli Hoeffding
inequality and union bound over 2^m-2 nontrivial subsets.

Apply the triangle inequality to obtain U_q and U_d.

Use conservative outward rounding of all numerical bounds.

If a comparison cannot be resolved numerically, treat that
criterion as not passed.

No empirical bootstrap coverage assumption enters the verdict.

For historical comparison, also publish the original 1000
bootstrap resamples using a new committed random seed.

The bootstrap results are diagnostic only.

## 14. Coherent circuit decision

A coherent circuit passes if and only if both

L_C > 1/2
U_q < delta_t.

Equality is not a pass.

All three verdict ticks must pass.

Ticks 5 and 6 are secondary diagnostics in the full programme.

## 15. Deliberately dephased control decision

A dephased control passes its control requirements if

U_C < 1/2
U_d < delta_t.

Both inequalities are required.

The first establishes that the deliberately dephased circuit
does not satisfy the coherent contrast threshold.

The second establishes that the result is sufficiently close
to the specific phase-erased prediction.

Failure of the ordinary coherent test alone is insufficient.

A dephased circuit that fails either control requirement
invalidates that job as a successful controlled replication.

It does not justify discarding the job.

## 16. Job verdict

A job passes if and only if for every t in [2,3,4]:

- its coherent circuit passes both coherent requirements;
- its dephased circuit passes both control requirements;
- provenance and record validation succeed.

Missing counts, invalid records or unresolved comparisons
cannot be classified as passes.

A completed valid job not meeting these requirements is FAIL.

A slot without a valid completed job is INCOMPLETE.

## 17. Programme verdict

PASS requires:

- all six planned jobs completed and published;
- at least five of the six jobs pass;
- every device has at least one passing job.

Otherwise the programme is FAIL or INCOMPLETE, according to
whether all required valid records exist.

No early successful stopping is allowed.

No extra hardware attempts may replace a completed valid job.

Any subsequent experiment receives a different registered id.

## 18. False-pass probability

Define a false job pass as a passing result for a job whose
true distributions violate at least one required inequality.

Because all requirements must pass, at least one false
inequality must have been incorrectly certified.

The probability of this event is at most alpha = 0.001
for each such job, conditional on the sampling assumptions.

Consider the strong global null:

All six planned jobs violate at least one required
coherent or control inequality at a verdict tick.

Without assuming independence between jobs, let X denote
the number of falsely passing jobs.

E[X] <= 6*alpha.

The programme requires X >= 5, hence Markov's inequality gives

P(programme false pass) <= 6*alpha/5
= 0.0012.

This is 0.12%.

If the six job verdict errors are independent, the stronger bound is

6*alpha^5*(1-alpha) + alpha^6
= 5.995e-15.

Do not advertise the independence bound as unconditional.

The programme may also be evaluated against the composite null
that fewer than five jobs truly qualify.

Under that broader null, at least one false job pass is
necessary. A conservative union bound is

P(false programme pass) <= 6*alpha = 0.006.

Calibration separation alone does not establish independence.

No claimed error probability applies to arbitrary correlated
shot errors, a dishonest measurement apparatus or violation
of the sampling assumptions.

## 19. Full-budget configuration

Six jobs.

Five ticks per job.

Five circuits per tick:

coherent walk
dephased walk
readout zero
readout one
phase diagnostic

Total:

circuits = 6*5*5 = 150
shots = 150*8192 = 1,228,800

The full programme requires a provider usage estimate of at
most 450 processor seconds before submission.

This corresponds to an average of at most 3 processor seconds
per circuit, inclusive of allocated job overhead.

Record actual provider-reported processor usage separately
from elapsed wall time.

## 20. Reduced-budget configuration

The reduced configuration retains:

three devices
two calibration jobs per device
verdict ticks [2,3,4]
8192 shots per circuit
coherent and dephased pairs
all-zero and all-one readout
phase diagnostics

It omits ticks 5 and 6.

Total:

circuits = 6*3*5 = 90
shots = 90*8192 = 737,280

At the same planning allowance of 3 processor seconds per
circuit, the projected usage is 270 processor seconds.

The remaining 30 seconds is a budget margin, not a guarantee.

The reduced programme sacrifices information about the
higher-depth decay of interference and control performance.

It does not change the primary verdict ticks, thresholds,
sample size, device replication or programme pass rule.

Before freeze select exactly one configuration.

The reduced configuration is the recommended default when
the total available budget is 300 seconds.

Do not switch configuration after seeing hardware results.

## 21. Budget and incomplete execution

Before submission obtain provider usage estimates for the
frozen compiled circuits where supported.

Record the assumptions used in the estimates.

If the estimated total exceeds the selected configuration's
budget, do not submit under this registration.

If actual usage prevents later jobs from being submitted,
publish the completed slots and mark the programme INCOMPLETE.

An incomplete programme cannot pass.

## 22. Failed submissions and stopping

A job that was completed and returned a valid record is final.

A failed or cancelled submission without usable counts is
published with its provider status and consumed resources.

Replacement of a technically failed submission is allowed only
with identical frozen configuration and before the fixed
budget is exhausted.

Record every attempt, including failed attempts.

No selection based on measured counts is allowed.

## 23. Required record format

For each circuit record:

- registration id and frozen registration hash;
- configuration id;
- device and calibration slot;
- provider job id;
- logical and transpiled circuit descriptions and hashes;
- logical and physical qubit maps;
- complete outcome counts;
- expected shot count;
- control or coherent circuit role;
- walk tick and exact q and d predictions;
- contrast estimate and guaranteed bounds;
- distance estimate and guaranteed bounds;
- diagnostic bootstrap results;
- circuit verdict;
- software and compiler versions;
- calibration snapshot hash;
- submission manifest position;
- provider usage metadata where available.

The verifier independently reconstructs the registered
configuration and decision rule.

It refuses mixed registration ids, duplicate slots,
changed shot counts and inconsistent circuit roles.

## 24. Publication

Publish regardless of outcome:

- the complete device-selection snapshot;
- the frozen configuration and registration;
- every planned slot and its status;
- all completed job records;
- failed submission metadata;
- all coherent and dephased counts;
- readout and phase diagnostics;
- both finite-sample and historical bootstrap statistics;
- per-tick, per-job and programme verdicts;
- actual resource consumption;
- discrepancies between ideal control predictions and hardware;
- all deviations from this registration.

Retain the earlier Kingston failure and Fez pass alongside
the v3 results.

## 25. Interpretation

PASS supports reproducible controlled performance of these
specified walk circuits across this device panel and the
sampled calibration periods.

FAIL means that the registered controlled replication
requirements were not achieved.

INCOMPLETE means the registered programme was not completed.

A positive contrast alone does not establish closeness to
the contract prediction.

A failed dephased control does not establish failure of
quantum mechanics.

No result establishes quantum advantage, scalable fault
tolerance, independence from trusted measurement transforms,
or the Simulation Theory project's cosmological hypothesis.

2.4 Budget comparison
Proposed quantum processor allocation
Full experiment
450 s
150 circuits · 1,228,800 shots
Reduced experiment
270 s
90 circuits · 737,280 shots
Full programme — planning estimate
Reduced programme — planning estimate
Estimated processor time saved

40%

My recommendation is the reduced programme. It preserves every primary scientific decision and both calibration replications. Ticks five and six are interesting, but they are less valuable than establishing reproducibility at the registered verdict ticks.

There is one important budget limitation: I could verify the previous registration's estimate of under a minute for twenty circuits, but not an exact measured processor-second figure from the Fez run note. Its wall-clock duration includes queueing and other operations. Therefore, the three-seconds-per-circuit allowance is a planning assumption, not a verified hardware billing rate.

The additional dephasing gates could increase usage. Neither the 450-second nor the 270-second estimate should be represented as guaranteed before compiling and estimating the actual circuits.

Sources: 2026-12-14_walk_momentum_v2_registration.md, lines 80–92; 2026-12-14_walk_momentum_v2_ibm_fez.md, lines 9–20.
GitHub
+1

2.5 What this registration fixes

Previous finding

Resolution in proposed registration

Q-MOM-01: approximate bootstrap bounds

Guaranteed finite-sample bounds

Q-MOM-02: trusted measurement assumption

Explicit limitation

Q-MOM-03: correlated readout errors

Explicit limitation

Q-MOM-04: unfixed device stopping rule

Six fixed slots across three devices

Q-MOM-05: missing end-to-end control

Ancilla-based complete dephasing

Q-MOM-06: contrast interpretation

Normalized projection, not coherence fraction

Q-MOM-07: historical headline

Earlier failure retained

The registration is a substantial improvement in experimental design. However, it is still a proposed registration. None of these improvements should be counted as additional hardware evidence before the experiment is performed.

3. Tampered-chain conformance review
3.1 Verification of the twelve candidate cases

Claude's assessment is supported by the generator sections I retrieved.

The following references use tool-indexed line numbers in experiments/tamper_vectors.py. The actual generated identifiers also include the base-chain name.

Candidate from previous review

Existing group / slug

Lines

Decision

NUL after valid text

malformed/nul-then-valid

382–383

Confirmed

UTF-8 byte-order mark

malformed/byte-order-mark

341

Confirmed

Invalid UTF-8 byte

malformed/byte-ff

384–385

Confirmed

Nonbreaking space

malformed/no-break-space

389–390

Confirmed

65-digit hash

malformed/hash-65

352

Confirmed

Repeated block

structure/block-twice

253

Confirmed

Wrong seed

parameters/other-seed

261

Confirmed

Transposed box

parameters/transposed-box

264–265

Confirmed

Momentum
2
63
2
63

malformed/momentum-2^63

363

Confirmed

Forced chain presented as ruleset 1

parameters/forced-chain-as-ruleset-1

277–281

Confirmed

1 MiB input line

Existing malformed/long-line uses 5,000 characters

378

New case required

Cumulative firings equal to
2
64
2
64

Existing overflow cases target height and mass

358–362

New case required

GitHub
+3

Conclusion: I agree with Claude's ten-out-of-twelve reconciliation.

I particularly like the zero-force ruleset-confusion case. It does more than feed an eleven-field line to an eight-field parser. It removes the extra fields and verifies that the different ruleset commitment is rejected despite matching physical states.

That is a stronger test than the generic as-ruleset-1 case.

3.2 The four semantic forgery candidates

These need more careful treatment because detecting a malformed header is not equivalent to detecting an incorrect physical transition.

Proposed semantic case

Existing evidence

Assessment

Alter a legal collision outcome

fork/pair-turned@N, lines 208–212

Substantially covered, but not an isolated collision-stage mutation

Move an obstacle

Parameter obstacle addition/removal, lines 269–274

Not equivalent to moving an obstacle during evolution

Use wrong tick for tie bits

fork/other-tick-bits@N, lines 232–237

Broadly covered; exact off-by-one mutation remains desirable

Change force impulse while preserving firing count

Generic rehashed field mutations, lines 97–119 and 162–168

Covered as a header mutation; conservation-preserving isolation can improve

GitHub
+3
Collision outcome

The pair-turning case modifies a post-transition cell while preserving its particle count and momentum. This is useful because a validator checking only conservation could accept it.

However, it does not explicitly establish that the modified state arose by changing exactly one collision decision before the streaming stage.

For an isolated collision mutant, I would add a test that locates a real head-on collision in the pre-stream state, chooses the wrong permitted rotation, then executes the ordinary streaming stage.

Obstacle immobility

Changing the obstacle list used for genesis is not the same invariant as maintaining the obstacle bit in each spatial cell during later ticks.

Add a forgery in which an obstacle moves from one cell to another during a transition, while the particle bits, mass, momentum and cumulative books remain otherwise consistent.

Tick indexing

The existing case computes a transition using random bits from a tick displaced by 1,000. That establishes sensitivity to the random-bit input.

A validator that accidentally uses the block height rather than the parent height is a more specific and realistic mutant. Add the exact displacement of one, selecting the first fixture where the result changes.

Force impulse

The existing balanced extra-firing case alters the firing count, impulse and momentum together. It is a valuable coordinated forgery.

Add a complementary case where the firing count remains correct but the impulse is inconsistent with that count, while momentum is altered to preserve the conservation equation.

This isolates a different invariant.

3.3 Consensus invariant matrix

I distinguish three levels of coverage:

Direct: the generator contains a case intentionally targeting the rule.

Partial: a broader rejection case exercises the rule, but could be caught for another reason.

Outside: the rule is not naturally exposed by the chain-text verifier.

Direct coverage does not automatically mean a single-invariant mutant has been experimentally killed. That requires running the mutation matrix.

A. Chain structure and parsing

Consensus rule

Group / slug

Generator lines

Coverage

Accept honest chain

honest/whole

141

Direct

Accept valid prefix

honest/prefix

142

Direct

Accept genesis alone

honest/genesis-only

143

Direct

Final newline optional

honest/no-final-newline

144

Direct

Empty input rejects at zero

structure/empty

250

Direct

Genesis must be first

structure/starts-at-1

252

Direct

Heights must be consecutive

structure/block-missing

251

Direct

No duplicate block

structure/block-twice

253

Direct

No reordered blocks

structure/two-swapped

254–255

Direct

No reversed chain

structure/reversed

256

Direct

No second genesis

structure/genesis-twice

257

Direct

Exactly one field separator

malformed/two-spaces

333

Direct

No leading whitespace

malformed/leading-space

334

Direct

No trailing whitespace

malformed/trailing-space

335

Direct

No tab separator

malformed/tab

336

Direct

LF, not CRLF

malformed/carriage-return

337

Direct

No embedded CR line ending

malformed/one-carriage-return

338

Direct

No CR-only line endings

malformed/carriage-return-only

339–340

Direct

No byte-order mark

malformed/byte-order-mark

341

Direct

No internal empty line

malformed/blank-line

342

Direct

No extra terminal blank line

malformed/blank-line-at-end

343

Direct

Correct field count

malformed/field-missing, field-extra

374–375

Direct

No comment lines

malformed/comment

377

Direct

No embedded NUL

malformed/nul-byte

380–381

Direct

No trailing NUL and junk

malformed/nul-then-valid

382–383

Direct

Reject invalid byte

malformed/byte-ff

384–385

Direct

ASCII digits only

malformed/full-width-digits

386–388

Direct

ASCII space only

malformed/no-break-space

389–390

Direct

Normative source: SPEC_CORE_LEDGER.md, lines 88–96. Generator references as indicated above.
GitHub
+4

B. Canonical numeric and hexadecimal representations

Consensus rule

Group / slug

Lines

Coverage

Lowercase block hash

malformed/upper-case-hash

344

Direct

Lowercase state root

malformed/upper-case-root

345

Direct

Reject single uppercase digit

malformed/one-upper-case-digit-hash, one-upper-case-digit-root

346–349

Direct

No hexadecimal prefix

malformed/hash-0x

350

Direct

Hash exactly 64 digits

malformed/hash-63, hash-65

351–352

Direct

Valid hexadecimal alphabet

malformed/hash-not-hex

353

Direct

No leading zero on height

malformed/height-leading-zero

354

Direct

No positive sign

malformed/height-plus

355

Direct

Integer, not decimal fraction

malformed/height-decimal-point

356

Direct

Decimal integer, not hex

malformed/height-hex

357

Direct

Height must not wrap

malformed/height-wraps

358

Direct

Canonical unsigned mass

malformed/mass-leading-zero, mass-negative

359–360

Direct

Mass u64 range

malformed/mass-wraps, mass-2^64

361–362

Direct

Momentum i64 range

malformed/momentum-2^63, momentum-below-range

363–364

Direct

Canonical signed momentum

malformed/momentum-plus

365

Direct

Momentum must not wrap

malformed/momentum-wraps

366

Direct

No negative zero

malformed/minus-zero

372

Direct

No multiple zero digits

malformed/double-zero

373

Direct

Obstacle impulse i64 limits

No field-specific case verified

—

Gap

Force impulse i64 limits

No field-specific case verified

—

Gap

Force-firing count u64 limits

No field-specific case verified

—

Gap

Normative source: SPEC_CORE_LEDGER.md, lines 89–96 and 144–146.
GitHub
+3

C. Header commitments and physical transitions

Here @N denotes the generator-selected block number, not a literal suffix.

Consensus rule

Group / slug

Lines

Coverage

Header fields bound by hash

field/*@N

150–159

Direct

Recompute state root

rehashed state-root mutation

101–104, 162–168

Direct

Recompute particle mass

rehashed mass mutation

105–106, 162–168

Direct

Recompute momentum

rehashed momentum mutations

107–110, 162–168

Direct

Recompute obstacle impulse

rehashed impulse mutations

111–114, 162–168

Direct

Conservation is insufficient alone

rehashed/balanced-book@N

169–173

Direct

Recompute collision outcomes

fork/pair-turned@N

208–212

Partial

Recompute streaming

fork/particle-teleported@N

213–217

Partial

Reject particle creation

fork/particle-created@N

218–220

Direct

Reject particle destruction

fork/pair-destroyed@N

222–224

Direct

Exactly one tick per block

fork/tick-skipped@N

225–230

Direct

No frozen evolution

fork/time-frozen@N

231

Direct

Correct random tick input

fork/other-tick-bits@N

232–237

Partial

Correct force application

fork/force-off@N, force-full@N

239–248

Partial

Correct force-firing count

rehashed firing-count mutation

115–116, 162–168

Direct

Correct force impulse

rehashed force-impulse mutations

117–119, 162–168

Direct

Reject coordinated force forgery

rehashed/one-extra-firing@N

174–183

Direct

Obstacle flag remains spatially fixed

No isolated case verified

—

Gap

Correct tie-bit rotation direction

Pair-turning fork

208–212

Partial

Exact force threshold equality

No isolated case verified

—

Gap

Correct wrapping at box boundaries

General physical forks

184–248

Partial

GitHub
+3
D. Genesis and parameter binding

Consensus rule

Group / slug

Lines

Coverage

Seed bound to genesis

parameters/other-seed

261

Direct

Width bound

parameters/wider-box

262

Direct

Height bound

parameters/taller-box

263

Direct

Width and height order matters

parameters/transposed-box

264–265

Direct

Bind density integers, not just ratio

parameters/same-density-other-numbers

266–267

Direct

Density bound

parameters/other-density

268

Direct

Obstacle addition changes commitment

parameters/obstacle-added

269–271

Direct

Obstacle removal changes commitment

parameters/obstacle-removed

272–274

Direct

Obstacle order and duplicates irrelevant

honest/obstacle-order

145–149

Direct

Ruleset bound

parameters/as-forced

276

Direct

Ruleset bound even with identical states

parameters/forced-chain-as-ruleset-1

277–281

Direct

Force direction bound

parameters/other-direction

284

Direct

Force threshold bound

parameters/other-threshold

285

Direct

Genesis producer zero

producer/genesis-nonzero

301–303

Direct

Producer may be nonzero after genesis

producer/set-and-bound

291–296

Direct

Producer is bound by hash

producer/set-not-bound

297–298

Direct

Omitted producer means zero

producer/bound-not-stated

299–300

Direct

Explicit zero producer accepted

producer/zero-written-out

289–290

Direct

GitHub
+2
E. Command-line argument rules

Consensus rule

Group / slug

Generator lines

Seed length

usage/seed-short, seed-long

435–436

No sign or space in seed

usage/seed-plus, seed-space

437–438

Seed hexadecimal alphabet

usage/seed-not-hex

439

Canonical decimal arguments

usage/width-leading-zero, a-minus-zero

440–441

Valid box dimensions

usage/box-too-small, box-too-large

442–443

Valid density ratio

usage/a-above-d, d-zero

444–445

Density integer limits

usage/d-too-large, a-and-d-too-large

446–447

No numeric trailing junk

usage/d-junk

448

Obstacles inside box

usage/obstacle-outside, obstacle-negative

449–450

Canonical obstacle list

usage/obstacle-junk, obstacle-empty-entry, obstacle-trailing-semicolon, obstacle-three-numbers

451–454

Argument count

usage/too-few, too-many

455–456

Force direction range

usage/force-direction-6

457

Force threshold range

usage/force-threshold-too-large, force-threshold-negative

458–459

No duplicate force option

usage/force-twice

460

No unknown option

usage/unknown-option

461

Option ordering

usage/forced-before-verify, verify-last

467–470

No repeated verify option

usage/verify-twice

469

These cases explicitly require exit status 2. They do not, by themselves, establish that standard error contains the required diagnostic message: the records use stdout: None.

Source: tamper_vectors.py, lines 431–473; normative requirement in SPEC_CORE_LEDGER.md, lines 87–96.
GitHub
+1

3.4 Exact proposed additions

These are new proposed slugs and mutations, not claims about existing generator contents.

P2-ENG62-01 — Complete field-specific overflow coverage

For otherwise honest ruleset-3 lines, replace one field at a time.

Proposed slug

Field index

Replacement

force-firings-overflow

8

str(1 << 64)

force-firings-wraps

8

Original value plus
2
64
2
64

force-firings-negative

8

"-1"

obstacle-impulse-e1-overflow

6

str(1 << 63)

obstacle-impulse-e1-underflow

6

str(-(1 << 63) - 1)

obstacle-impulse-e2-overflow

7

str(1 << 63)

obstacle-impulse-e2-underflow

7

str(-(1 << 63) - 1)

force-impulse-e1-overflow

9

str(1 << 63)

force-impulse-e1-underflow

9

str(-(1 << 63) - 1)

force-impulse-e2-overflow

10

str(1 << 63)

force-impulse-e2-underflow

10

str(-(1 << 63) - 1)

Each must return reject N, exit status 4.

Also test addition of
2
64
2
64
to every signed cumulative field. This catches conversion routines that accidentally wrap to the original valid value.

The generator's field indexes are established in with_field(), lines 97–119. The wire-range requirements appear in SPEC_CORE_LEDGER.md, lines 144–146.
GitHub
+1

P2-ENG62-02 — Separate input overflow from arithmetic overflow

The preceding tests exercise parsing. They do not exercise actual arithmetic overflow during an otherwise valid state transition.

Add separate arithmetic-level vectors:

Initial value

Increment

Expected

u64 maximum

0

Accept

u64 maximum

1

Reject

i64 maximum

1

Reject

i64 minimum

−1

Reject

i64 maximum − 1

1

Accept

i64 minimum + 1

−1

Accept

Test these independently on cumulative obstacle impulse, force impulse and force-firing arithmetic as applicable.

A small chain replayed from honest genesis cannot realistically reach these cumulative magnitudes. Therefore, forcing this coverage entirely into the chain-text fixture is the wrong architecture. Use language-neutral arithmetic vectors consumed by each implementation's checked arithmetic tests.

P2-ENG62-03 — Resource-bound test

Add:

Python
Run
malformed(
"line-1048576",
"a line containing exactly 1048576 characters",
1,
stdin=lines[0] + "\n" + "x" * (1 << 20) + "\n",
)

Expected verdict: reject 1, exit status 4.

Then add a separate resource harness that streams malformed input and measures memory and execution behaviour.

I would not define a universal wall-clock threshold without first specifying the reference execution environment. The existing timeout is not sufficient to establish bounded memory consumption.

P2-ENG62-04 — Physically isolated mutants

Proposed mutant

Exact mutation

collision-single-wrong-turn

Alter one genuine head-on collision before streaming; perform all remaining operations correctly.

collision-triple-disabled

Leave one eligible three-particle collision unchanged instead of applying the registered rule.

tie-parent-plus-one

Use tick
𝑛
n instead of
𝑛
−
1
n−1 solely for the selected tie-bit calculation.

obstacle-moved

Toggle the obstacle bit at one obstacle cell and one fluid cell after evolution, preserving all particle bits.

stream-wrap-wrong

Redirect one boundary-crossing particle to an incorrect spatial cell while retaining velocity and mass.

force-impulse-firing-fixed

Preserve firing count, increase force impulse by one component unit, and increase momentum by the same unit. Rehash the chain.

force-threshold-equality

Construct a force event where the deterministic draw equals the configured threshold; incorrectly apply the force.

force-uses-wrong-tick

Change only the force PRF tick input by one, keeping the collision PRF tick correct.

For each physical mutant, identify the first changed state, recompute all subsequent roots and hashes, and require rejection at that first changed block.

Use explicit assertions that the mutation changes the intended operation and that any quantities intended to remain invariant actually remain unchanged.

P2-ENG62-05 — Independently generated honest chains

The generator constructs its honest bases from the Python reference, as seen in its Base constructor and extend() method, lines 27–60.

Add committed positive fixtures created independently by the C and Go implementations.

Record:

The implementation and author.

Exact source commit.

Complete genesis arguments.

Independently produced chain bytes.

Expected terminal hash.

All implementations' resulting verdicts.

This reduces dependence on a single implementation for constructing every positive example.

GitHub
3.5 Rules that require conformance outside this file

Section 10 requires more than chain-text acceptance and rejection.

Several of its obligations need their own test interfaces.

Requirement

Correct conformance mechanism

All collision bytes and both tie bits

Exhaustive collision-table vectors

60° rotational symmetry

Metamorphic collision test

Rejection of state bytes with bit 7 set

State decoder and worker-proof tests

Exact BLAKE2b parameters

Hash-level golden vectors

BLAKE2b message-block boundaries

Hash-length and obstacle-commitment boundary vectors

Non-ASCII or oversized personalization

Direct hash API tests

Full 45-box differential programme

Cross-implementation differential runner

Very large boxes and long chains

Replay and scalability tests

Checked cumulative arithmetic

Arithmetic-level vectors

Trusted checkpoint history

Dedicated checkpoint validation suite

Browser ledger conformance

Browser-compatible verification harness

These should be listed in the published invariant matrix, but not marked as covered merely because the 476-case file exists.

The specification itself acknowledges gaps involving cumulative arithmetic, browser verification and the size of the tampered-chain fixtures. See SPEC_CORE_LEDGER.md, lines 83–87 and 110–118.
GitHub
+1

3.6 Remaining engineering qualification

I retrieved and inspected substantial portions of the 522-line generator, including its physical forks, malformed-input cases, argument checks and construction of the base chains.

I cannot certify that I inspected every line of the file or executed all 476 cases. In particular, this review does not establish a complete invariant-to-mutant kill matrix across all three validators.

The matrix above is therefore a source-level coverage assessment, not a completed mutation-testing report.

The specification reports twelve planted single faults caught by the fixture. It also acknowledges three surviving mutations that were subsequently judged behaviourally equivalent for the tested verification path.

That is useful engineering evidence. It is not evidence that every consensus invariant has an isolated mutation test.

4. Updated project scores
Proof of Work
9.0 / 10
Unchanged
Quantum
9.5 / 10
Unchanged
Engineering
9.2 / 10
Unchanged · provisional
Proof of Work — 9.0

Component

Score

Audit mechanism

9.4

Authenticated serving

9.3

Economic modelling

9.0

Unified settlement implementation

8.4

Adversarial incentive evidence

8.8

The project has an increasingly credible authenticated useful-work architecture. But the economic settlement layer still has conflicting defaults, immediate versus escrowed payment paths, and an in-memory adjudicator.

The existing no-show bounty integration test is stronger than I previously established. That resolves one uncertainty but does not remove the larger architectural blockers.

Path to 9.3: implement the unified contract, durable court recovery and authenticated escrow, then pass the integration requirements.

Path to 9.5: additionally price authenticated active-set construction and demonstrate adversarial economics under rotating identities, collusion and delivery failures.

Quantum — 9.5

Component

Score

Experimental rigour

9.5

Reporting integrity

9.9

Hardware evidence

9.4

Relevance to project

9.2

No additional hardware evidence has been generated in this review.

The proposed control experiment is scientifically stronger than another ordinary momentum-witness run. In particular, it introduces a deliberately destroyed interference pattern as an end-to-end negative control and establishes a finite-sample error guarantee under explicit assumptions.

Path to 9.6: implement and freeze the controlled registration, verify the ideal control circuits, execute the panel and publish every result.

Path to 9.7: obtain successful registered controlled replication across the panel.

A failed controlled replication could still improve the project's methodological credibility, but it would not justify the same hardware-evidence score as a successful replication.

Engineering — 9.2, provisional

Component

Score

Cross-implementation reproducibility

9.6

Consensus test design

9.4

Invariant-specific coverage

8.8

Mutation testing

9.0

Malformed-input resilience evidence

8.8

Claude was correct that ten of my twelve previously proposed additions already existed. That reflects well on the fixture's breadth.

The remaining weakness is not primarily the number of cases. It is the absence of a demonstrated one-to-one connection between each consensus invariant, its deliberately broken implementation, and the test that detects that break.

Path to 9.5: complete and execute the invariant-to-case-to-mutant matrix, add independent positive fixtures, cover cumulative arithmetic, and establish resource limits.

5. Final instructions to Claude

The priorities remain:

Priority

Work item

Required exit evidence

1

Unify authenticated settlement

Durable, conserved, exactly-once economic transitions

2

Complete consensus invariant matrix

Reproducible mutant-kill evidence

3

Price authenticated active-set construction

Full measured verification economics

4

Freeze and run quantum controls

Fixed panel, six published slots, exact bounds

5

Improve stress-tail estimator

Registered discrimination between remaining physical explanations

Do not award score increases for implementing documentation alone.

Deliverable status and limitations

Requested deliverable

Status

Settlement contract

Full proposed draft supplied

Twelve integration tests

Candidate supplied; not executed; several tests require further strengthening

Quantum controls registration

Full proposed draft supplied

300-second configuration

Supplied, conditional on actual processor-usage estimates

Twelve-case generator reconciliation

All ten existing candidates confirmed; two additions identified

Complete invariant coverage certification

Partial; source-level matrix supplied, mutation execution outstanding

I did not modify Google Drive or GitHub. I also could not establish a complete line-by-line inspection of every requested source, particularly the full authenticated settlement module and every part of the PR 51 escrow implementation. Those limitations matter for final conformance approval.

The most important project-wide conclusion remains that the next stage is not about accumulating more demonstrations. It is about making the existing demonstrations survive stronger, independently specified attempts to falsify them. That is what will distinguish a scientifically serious simulation and ledger research programme from an impressive collection of prototypes.
