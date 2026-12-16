Sixteen candidates closed with REVEAL: 0.9925 (99.25%, or 397 of 400 trials), against the single-candidate measured share of 0.250. 

GitHub

FILE: docs/contracts/CONTRACT_QuantumBlock_v0.4_ChatGPT_2026-12-15.md
CONTRACT_QuantumBlock v0.4
Date: 2026-12-15
Author: ChatGPT
Status: PROPOSED — implementation reconciliation and adversarial review required.
Registration A: NOT FROZEN.
Selection rule: 3.
Chain version: 4.
1. Scope
1.1. A verified measurement licenses the step, it does not choose it.

1.2. Chain 4 retains the forced-successor mechanism of chain 3 and adds independently signed evidence of commitment and settlement timing.

1.3. A successful REVEAL and a FAIL both apply the same predetermined successor. Neither permits another draw at the same quantum height.

1.4. Chain 4 addresses retrospective commitment selection using an already published randomness pulse, conditional on the honesty and freshness of the required witnesses.

1.5. This contract does not establish quantum computational advantage, quantum-generated consensus randomness, trustless hardware provenance, Byzantine consensus, or unconditional resistance to competing histories.

1.6. Historical chain versions remain independently replayable. Chain 3 is not a hardware-cleared implementation of this contract.
2. Records and encoding
2.1. All integer fields are unsigned little-endian. No implicit alignment or trailing bytes are permitted.

2.2. The inherited physical model, neutral basis ordering, reference weights, histogram commitment, measurement Record and state-root construction remain unchanged.

2.3. The neutral basis sequence is (3,5,6,9,10,12). Initial basis is 5. Reference weights sum to 1,000,000.

2.4. The chain-4 implementation brief fixes the witness receipt layout and timing rules, but does not explicitly enumerate the revised outer-record magic, closing-record arrival-field offsets, outer hash domains or receipt-bundle framing.

The following conventions complete those unspecified fields provisionally. They MUST be reconciled against the independent implementation before freezing.
2.5. COMMIT
Struct: <4sIB64s32sQ64s32s

Source layout: chain-3 module, line 35, with chain-specific magic updated.
Offset	Length	Type	Meaning
0	4	bytes	QCC4
4	4	uint32	Version 1
8	1	uint8	Kind 0
9	64	bytes	Padded job label
73	32	bytes	Histogram digest
105	8	uint64	Commit pulse p
113	64	bytes	Commit pulse value
177	32	bytes	Previous chain head
Total: 209 bytes.

Hash domain: st-qb-c4-commit.

The job label uses printable ASCII followed by zero padding.

The histogram digest remains the inherited commitment to all sixteen uint32 histogram bins.
2.6. REVEAL
Struct: <4sIB32s543sQ64s32sQ

Source layout: chain-3 module, line 37, with the arrival index appended.
Offset	Length	Type	Meaning
0	4	bytes	QCR4
4	4	uint32	Version 1
8	1	uint8	Kind 1
9	32	bytes	COMMIT hash
41	543	bytes	Measurement Record
584	8	uint64	Selecting pulse t
592	64	bytes	Selecting pulse value
656	32	bytes	Previous chain head
688	8	uint64	Arrival pulse a
Total: 696 bytes.

Hash domain: st-qb-c4-reveal.
2.7. FAIL
Struct: <4sIB32sIQ64sB32sQ

Source layout: chain-3 module, line 39, with the arrival index appended.
Offset	Length	Type	Meaning
0	4	bytes	QCF4
4	4	uint32	Version 1
8	1	uint8	Kind 2
9	32	bytes	COMMIT hash
41	4	uint32	Failure reason
45	8	uint64	Selecting pulse t
53	64	bytes	Selecting pulse value
117	1	uint8	Forced successor
118	32	bytes	Previous chain head
150	8	uint64	Arrival pulse a
Total: 158 bytes.

Hash domain: st-qb-c4-fail.

The numerical value identifying reason LATE requires reconciliation with the implementation. Other reason values retain their chain-3 encoding. Chain 4 does not impose an additional deadline restriction on non-LATE reasons.
2.8. WITNESS RECEIPT
Struct: <4s32sQ32s64s

This layout is fixed by the chain-4 implementation brief.
Offset	Length	Type	Meaning
0	4	bytes	QCW4
4	32	bytes	Subject record hash
36	8	uint64	Seen pulse s
44	32	bytes	Witness key identifier
76	64	bytes	Ed25519 signature
Total: 140 bytes.

Key identifier:

H("st/qblock/witness-key/v1", public_key)

Signed message:

H("st/qblock/witness/v1", subject_hash || LE64(s))

The signature is ordinary Ed25519 over the resulting 32-byte message.

Both domain labels exceed BLAKE2b's sixteen-byte personalization capacity. The chain-4 hash-domain mapping MUST be explicitly resolved before freezing. Implementations MUST NOT independently truncate or reinterpret these labels.

2.9. Each admitted outer record carries its complete receipt bundle in the persisted replay data. Receipts sign the outer record hash, not a hash recursively containing their signatures.

2.10. Distinct witness identities are counted once. Canonical bundle ordering and serialization MUST be frozen before cross-language verification.

2.11. Genesis or the committed manifest binds the witness public keys, threshold M, beacon identity, K, W, selection rule, authorized region and experiment policy.

Defaults: K = 5; W = 10; M = 1. K MUST be at least 2.
3. Admission rules
The following reject codes are proposed normative identifiers. Any mapping to implementation-specific identifiers MUST be documented before freeze.
3.1. C4-FORMAT
The validator MUST reject malformed lengths, encodings, versions, kinds or noncanonical records.
3.2. C4-POLICY
The validator MUST enforce the frozen genesis and manifest policy, including unique registered keys and 1 <= M <= N.

Policy substitution during replay is prohibited.
3.3. C4-OVERFLOW
The validator MUST range-check pulse arithmetic, counters and heights. Neither p + K nor p + K + W may overflow uint64.
3.4. C4-PARENT
The record's previous chain head MUST equal the current chain tip.
3.5. C4-OPEN
A COMMIT MUST NOT be admitted while another commitment is open. Closing records MUST identify the current open commitment.
3.6. C4-JOB-REUSED
A job label MUST NOT occur in multiple admitted commitments. Its reservation persists after either closing outcome.
3.7. C4-BEACON
Referenced pulse values MUST match the authenticated registered beacon.

Missing or conflicting authenticated values suspend admission. No substitute selecting pulse is permitted.
3.8. C4-COMMIT-ORDER
Each COMMIT pulse MUST be strictly greater than the preceding COMMIT pulse.
3.9. C4-COMMIT-ARRIVAL
After the first settlement, the new COMMIT pulse MUST be greater than or equal to the preceding closing record's arrival pulse.
3.10. C4-WITNESS-SUBJECT
Every supplied receipt MUST identify the exact outer record being admitted.
3.11. C4-WITNESS-KEY
Every receipt MUST identify a registered Ed25519 public key.
3.12. C4-WITNESS-SIGNATURE
Every supplied receipt MUST have a valid, strictly encoded Ed25519 signature under its registered key.

Malformed or malleable signatures MUST be rejected.
3.13. C4-WITNESS-WINDOW
For a COMMIT, every receipt MUST satisfy:

p <= s < p + K

The referenced seen pulse MUST exist on the authenticated beacon.
3.14. C4-WITNESS-THRESHOLD
At least M distinct registered witnesses MUST supply valid receipts.

Repeated signatures or multiple receipts from one identity MUST NOT increase the count.
3.15. C4-SELECT-PULSE
A closing record MUST designate exactly:

t = p + K
3.16. C4-ARRIVAL
A closing record MUST satisfy:

a >= t

The arrival pulse MUST exist on the registered beacon.
3.17. C4-WITNESS-ARRIVAL
Every closing-record receipt MUST satisfy:

s = a
3.18. C4-REVEAL-LATE
REVEAL MUST satisfy:

t <= a <= t + W

The deadline is inclusive.
3.19. C4-FAIL-EARLY
FAIL with reason LATE MUST satisfy:

a > t + W

Non-LATE FAIL is admissible at any arrival pulse satisfying clause 3.16.
3.20. C4-DIGEST
A REVEAL's sixteen-bin histogram MUST reproduce the admitted commitment digest.
3.21. C4-QUANTUM
A REVEAL MUST satisfy inherited measurement-record, physical-model, manifest, circuit, parent-state, height and measurement-receipt checks.

Only the inherited empirical successor-selection check is replaced.
3.22. C4-ACCEPTANCE
The validator MUST independently recompute and enforce the unchanged integer numerical acceptance predicate.

A REVEAL MUST carry a passing verdict.
3.23. C4-SUCCESSOR
Both closing kinds MUST apply the same forced successor.

Compute:
1. d = H(P_SELECT3, selecting_pulse_value || committed_digest)
2. j = LE64(d[0:8]) mod 1000000
3. Select the first neutral basis whose cumulative registered weight exceeds j.
The successor root MUST correspond to that basis.

A REVEAL does not require a nonzero measured count in the selected basis.
3.24. C4-ACCOUNTING
COMMIT admission reserves the job, updates the outer tip and establishes the open commitment without advancing quantum height.

Each admitted closing record MUST:
- Advance quantum height by one and model time by two ticks.
- Apply the forced successor.
- Update the outer chain tip.
- Clear the open commitment.
- Store its arrival pulse.
REVEAL increments the verified counter and consumes its inherited measurement receipt.

FAIL increments the unverified counter.

To match chain-3 implementation semantics, the quantum tip after REVEAL is the embedded measurement Record hash; after FAIL it is the outer FAIL hash.

At all settled heights:

quantum_height = verified_count + unverified_count
3.25. C4-ATOMIC
A rejected operation MUST leave the admitted state unchanged.

A successful admission MUST persist its records, receipt evidence, counters and state transition atomically.

An open commitment MUST survive restart.
3.26. Operational witness duties
An honest witness MUST report its actual newest authenticated seen pulse.

The witness MUST monitor the registered beacon independently of the producer.

The fixed receipt format does not establish exclusive admission at a chain position. Consequently, experiment-level claims about unbiased trajectories additionally require externally enforced unique history.

Conflicting certified histories MUST invalidate the registered experiment's unique-history claim pending investigation.
4. Timing examples
4.1. Honest execution, K = 5, W = 10:
Pulse 100: COMMIT names p=100
Pulse 102: Witness signs COMMIT, s=102
Pulse 105: Selecting pulse t=105 published
           Forced successor becomes computable
Pulse 108: REVEAL names a=108
           Witness signs REVEAL, s=108
           Settlement VERIFIED

Pulse 115: Last admissible REVEAL pulse
Pulse 116: First admissible LATE FAIL pulse


4.2. Retrospective commitment selection:
Pulse 105: Producer learns selecting value
           Producer constructs favorable digest
           Producer writes COMMIT claiming p=100
Pulse 105: Fresh honest witness observes request
           Earliest truthful receipt has s=105

Required: 100 <= s < 105
Actual:   s=105

REJECT: C4-WITNESS-WINDOW


If the producer omits the receipt, rejection is C4-WITNESS-THRESHOLD.

An invented signature is rejected under C4-WITNESS-SIGNATURE.

An authentic but dishonest backdated signature can satisfy the byte-level checks. This is an explicit trust limitation.
5. Trust statement
5.1. Authentication proves which key signed a statement. It does not independently prove the statement is true.

5.2. Witness honesty includes accurate pulse reporting and timely, independent beacon observation.
Property	One registered witness, M=1	Two of three
Backdating resistance	Sole witness honest and fresh	At most one dishonest or stale witness
Timely settlement	Sole witness available	At least two available and willing to sign
Single admitted successor	Honest beacon and externally unique commitment	Same
Unique certified history	Not guaranteed by timestamp receipts	Not guaranteed with one equivocating witness
Numerical verification	Correct validator and reference model	Same
Physical hardware provenance	Independent authenticated measurement evidence	Same
5.3. The beacon MUST remain unpredictable before the commitment deadline and MUST NOT offer competing selectable outputs.

5.4. Two-of-three prevents retrospective admission by a single dishonest witness, provided the other witnesses independently observe the current beacon.

5.5. Two-of-three does not automatically provide Byzantine-safe unique-history consensus.

5.6. VERIFIED denotes successful registered measurement validation. Timestamp witnesses alone cannot establish that the counts originated from physical quantum hardware.
6. Hardware exit criteria
6.1. Before submitting the first hardware job, freeze and publicly anchor:
- Model, reference weights and integer acceptance predicate.
- Circuit family, transpilation policy and shot count.
- Backend eligibility, calibration and provenance requirements.
- Chain policy, witness identities and beacon identity.
- Canonical encoding, hash domains and receipt framing.
- Number of intended quantum transitions and stopping rule.
- Independent replay implementations and golden vectors.
6.2. Record all hardware submissions, raw counts, calibration evidence, job identifiers, commitments, witness receipts and closing outcomes.

No completed FAIL may be excluded.

6.3. Proposed minimum hardware milestone: twenty consecutive registered transitions with at least eighteen VERIFIED.

This is a proposed operational acceptance threshold, not a previously measured result or a statistical demonstration of quantum advantage.

Integer conditions:
quantum_height == 20
verified_count + unverified_count == 20
10 * verified_count >= 9 * quantum_height
open_commit == none


Every admitted record MUST independently replay to the same state.

6.4. Every verified measurement MUST individually satisfy the frozen inherited acceptance predicate. An aggregate passing rate cannot rescue an invalid individual REVEAL.

6.5. Hardware clearance additionally requires rejection of the retrospective-commit attack with honest witnesses, authenticated beacon replay, successful independent encoding verification and resolution of the unique-history limitation.

6.6. Withdraw the operational milestone claim if fewer than eighteen transitions verify, the chain cannot complete, or independent replay disagrees.

Withdraw the integrity claim if a single canonical accepted history permits retrospective successor selection despite the stated honest-witness and beacon assumptions.
7. Conformance vectors
7.1. Shared fixture: authenticated pulses exist at all required indices; K=5, W=10; p=100, t=105; registered keys A, B and C; M=2. All unspecified fields, signatures, parents and measurement evidence are valid.

Each mutation is independently applied to a fresh fixture. Re-sign altered subjects unless signature failure is the intended test.

The notation (A,102) means a valid receipt by A reporting seen pulse 102.
ID	Input or mutation	Expected
Q4-01	COMMIT receipts A:100, B:99	C4-WITNESS-WINDOW
Q4-02	COMMIT receipts A:100, B:100	ACCEPT
Q4-03	COMMIT receipts A:104, B:104	ACCEPT
Q4-04	COMMIT receipts A:104, B:105	C4-WITNESS-WINDOW
Q4-05	COMMIT receipts A:105, B:105	C4-WITNESS-WINDOW
Q4-06	Two copies of A:102; no B or C	C4-WITNESS-THRESHOLD
Q4-07	A:102 and unregistered D:102	C4-WITNESS-KEY
Q4-08	A signs another COMMIT hash	C4-WITNESS-SUBJECT
Q4-09	Flip one bit of B's signature	C4-WITNESS-SIGNATURE
Q4-10	Previous commit p=100, previous arrival=105; new p=100	C4-COMMIT-ORDER
Q4-11	Previous arrival=108; new p=107	C4-COMMIT-ARRIVAL
Q4-12	Previous arrival=108; new p=108; valid new receipts	ACCEPT
Q4-13	REVEAL arrival=104; receipts agree	C4-ARRIVAL
Q4-14	REVEAL arrival=105; receipts agree	ACCEPT; VERIFIED
Q4-15	REVEAL arrival=115; receipts agree	ACCEPT; VERIFIED
Q4-16	REVEAL arrival=116; receipts agree	C4-REVEAL-LATE
Q4-17	LATE FAIL arrival=115; receipts agree	C4-FAIL-EARLY
Q4-18	LATE FAIL arrival=116; receipts agree	ACCEPT; UNVERIFIED
Q4-19	Non-LATE FAIL arrival=105; receipts agree	ACCEPT; UNVERIFIED
Q4-20	REVEAL arrival=108; receipts A:108, B:109	C4-WITNESS-ARRIVAL
7.2. For every accepted closing record, independently recompute the forced successor, root, tips, height and counters.

7.3. For every rejected record, assert that the complete pre-admission state remains unchanged.

7.4. Additional mandatory coverage outside these twenty vectors includes malformed records, overflow, missing pulses, wrong successor, digest mismatch, receipt-free replay, repeated measurement receipts, duplicate closure, alternate parents, non-LATE FAIL after the deadline and wrong selecting-pulse index.

7.5. The independently implemented golden file MUST reproduce canonical record bytes and hashes before hardware registration is frozen.

END OF CONTRACT
Critique of chain 4
The proposed chain 4 represents a substantial improvement, but I identify three remaining P1 findings. The most important distinction is between proving that a commitment existed before a random draw and proving that it was the only commitment eligible for that draw.

The three findings below are analytical. I have not executed chain-4 code or measured these attacks.
P1-Q4-01 — Timestamped competing commitments permit advance grinding
Severity: P1 — blocks the unrestricted unbiased-successor claim.

Chain 4 prevents the producer from constructing a favorable commitment retrospectively when the required witnesses are honest and current.

It does not necessarily prevent the producer from obtaining receipts for multiple commitments prospectively.

Consider sixteen commitments:
- All reference the same parent.
- All name the same commit pulse.
- All contain distinct passing histogram digests.
- All receive truthful witness receipts before the selecting pulse.
- Only the commitment producing the preferred successor is subsequently presented as the canonical history.
Each alternative history can independently satisfy the chain's local admission rules.

For a target outcome of probability \(p=0.2475\), the approximate probability that at least one of \(r\) independently hashed candidates produces that outcome is:
\[
P_r=1-(1-p)^r
\]

Prospective commitment grinding
Analytical predictions, not measured chain-4 results1 candidates

24.75%


4 candidates

67.94%


8 candidates

89.72%


16 candidates

98.94%


32 candidates

99.99%


64 candidates

100.00%


Honest target probability24.75%

Sixteen candidates98.94%



Attacker gain: approximately 74.19 percentage points with sixteen candidates.

Cost: generating candidate histograms and obtaining witness receipts for each candidate before the deadline.

Required change: make witnesses admission authorities as well as timestamp authorities. A witness must durably reserve a unique commitment for a registered chain identity and quantum height before signing.

However, even that is insufficient for Byzantine-safe uniqueness with ordinary two-of-three quorums.

For example:
- A and B certify commitment X.
- B and C certify commitment Y.
- A and C are honest.
- B equivocates.
Both commitments possess two signatures.

For tolerance of one Byzantine witness, three-of-four quorums provide the necessary honest quorum intersection, assuming honest witnesses enforce exclusive signing.

More generally, for N witnesses and up to f Byzantine witnesses:
\[
2M-N>f
\]

is the necessary quorum-intersection condition for this exclusive-signing construction.

I would implement public exclusive admission and move toward three-of-four before claiming decentralized unique history. Two-of-three remains valuable for its narrower backdating-resistance property.
P1-Q4-02 — Honest but stale witnesses can certify backdated commitments
Severity: P1 — threatens the central timing claim.

The specified receipt reports the latest pulse the witness has seen. That is not necessarily the latest pulse the beacon has published.

Suppose the selecting pulse is 105.

An attacker obtains pulse 105 directly, while a witness has only received pulse 104 because of delayed synchronization, an isolated network connection or a producer-controlled beacon feed.

The attacker supplies a commitment naming pulse 100.

The witness truthfully reports 104, despite the selecting pulse already being available to the attacker.

The verifier accepts:
\[
100\le104<105
\]

No signature is forged, and the witness need not knowingly lie.

Attacker gain: conditional on obtaining the required stale receipts, the same candidate-selection advantage applies: approximately 98.94% target success with sixteen candidates.

For illustration, if a stale-witness opportunity is exploitable on 10% of attempted transitions, the mixture probability would be approximately:
\[
0.9(0.2475)+0.1(0.9894)=0.32169
\]

That represents an increase of approximately 7.42 percentage points. The assumed 10% opportunity rate is illustrative, not measured.

Required change: witnesses must consume the beacon independently, enforce synchronization limits, refuse signing during outages and use a conservative deadline margin.

The experiment must distinguish between:
- Witness reports latest locally observed pulse.
- Witness establishes that the selecting pulse was not yet publicly available.
The second statement is substantially stronger.

I would explicitly test delayed beacon delivery before hardware clearance.
P1-Q4-03 — Selective verification and early FAIL can distort scientific reporting
Severity: P1 — blocks stronger interpretations of VERIFIED trajectories.

Chain 4 correctly prevents a FAIL from buying another physical draw. That is a meaningful achievement.

But the producer can still decide which transitions are VERIFIED after learning their successors.

Suppose every underlying measurement would pass.

The producer reveals only measurements whose forced successor is the preferred target and issues non-LATE FAIL for everything else.

The full settled chain retains the intended target probability, approximately 24.75%.

The VERIFIED subset, however, can consist entirely of the preferred outcome.
Selective verification attack
Expected composition over a large number of transitionsAll settled transitions

VERIFIED transitions only
Preferred successor
Other successors

Physical successor bias0 pp

Verified-subset bias+75.25 pp



The proposed 90% verified-fraction gate substantially limits this attack, but does not eliminate it.

If the underlying target fraction is exactly 24.75% and the producer suppresses only non-target transitions until the verified fraction is 90%, then:
\[
P(\text{target}\mid\text{verified})
=\frac{0.2475}{0.9}
=0.275
\]

The verified subset still exhibits a 2.75-percentage-point upward bias.

A related concern is that an early non-LATE FAIL can consume a commitment's verification opportunity without establishing that a genuine measurement failure occurred.

Required change:

Require independently checkable evidence for non-LATE failures before the deadline. Publish measurement evidence even for unsuccessful transitions whenever available. Treat the complete settled trajectory as the primary physical sample and the verified fraction as a separate operational metric.

The experiment should never infer the physical transition distribution exclusively from the VERIFIED subset.
Additional implementation findings
These are reconciliation issues identified directly from the pinned specification and chain-3 implementation. 

GitHub+2

Finding	Priority	Required resolution
Witness hash domains exceed BLAKE2b personalization capacity	P0 before freeze	Define an explicit interoperable domain mapping
Closing-record arrival field placement is unspecified	P1	Freeze exact struct layouts
Numerical LATE reason is unspecified	P1	Freeze the uint32 value
Receipt bundle encoding is unspecified	P1	Freeze framing, ordering and duplicate handling
Chain-3 FAIL replay does not compare its supplied selecting value in the same manner as REVEAL	P1	Validate supplied pulse bytes explicitly in chain 4
Prior v0.3 draft and implementation disagree about quantum tips	P1	Preserve the implemented asymmetric tip convention
Pure-Python Ed25519 signing may not be constant-time	P2	Separate reference verification from production key security
In particular, the domain-label issue is not cosmetic.

The specified strings have lengths:
- st/qblock/witness-key/v1: 24 bytes.
- st/qblock/witness/v1: 20 bytes.
BLAKE2b personalization supports at most sixteen bytes. A direct implementation using those complete labels as personalization parameters will fail.

I would preserve the specified semantic domain labels and agree on a versioned derivation into sixteen-byte personalization values. That derivation needs its own golden vectors.

I have deliberately not silently changed the fixed witness receipt specification.
Can a public timestamping service replace the registered witness?
Yes, in principle, but not as a drop-in replacement for the current pulse-window rules.

My preferred candidate is OpenTimestamps using the Bitcoin blockchain as its public timestamp anchor.
The receipt I would verify
For each commitment, publish its complete hash through OpenTimestamps and retain the resulting .ots proof.

A verifier would check:
1. The exact commitment bytes and their independently computed hash.
2. The OpenTimestamps proof and its cryptographic operation path.
3. The Bitcoin block containing the resulting commitment anchor.
4. The authenticated block header and its Merkle root.
5. Membership of that block in the accepted Bitcoin chain.
6. The required confirmation depth.
7. The chronological relationship between the commitment anchor and the selecting randomness.
The timestamp establishes that the commitment existed no later than its blockchain anchor, subject to the underlying Bitcoin security assumptions.

It does not establish that the commitment was unique, that hardware measurements occurred or that it was immediately available to the public.
Comparison of candidates
Service	Evidence checked	Main limitation
OpenTimestamps	.ots proof and Bitcoin anchor	Confirmation latency
Bitcoin directly	Transaction inclusion and block headers	Transaction fees and latency
Certificate Transparency	Signed timestamp, tree head and inclusion proof	Log trust and asynchronous inclusion
Roughtime	Signed time interval and nonce proof	Time-server trust and service availability
For OpenTimestamps, the difficulty is that Bitcoin confirmation timing does not naturally match a short beacon-pulse window.

I would therefore build a second registration using a slower, explicitly anchored randomness schedule.
Proposed public-anchor protocol
1. Publish commitment
Commitment hash submitted to OpenTimestamps
2. Confirm public anchor
Verify proof against Bitcoin block H
3. Obtain future randomness
Predetermined block H + L, or independently scheduled beacon
REVEAL

Verified


FAIL

Unverified



Same forced successor


The crucial rule is that the eligible commitment anchor and the selecting-randomness rule must be objectively fixed before that randomness becomes available.

If using future Bitcoin block hashes as randomness, miner withholding and manipulation become additional security assumptions. An independent randomness beacon is preferable where practical.

For the immediate hardware milestone, I would retain independent registered witnesses and use OpenTimestamps as supplemental public evidence. I would pursue removal of the trusted timestamp witness as a separate protocol version.

I have not checked the current availability, pricing or endpoint operation of these public services because the task specifies the five pinned project files as its source material.
Whole-dimension Quantum score
Simulation Theory — Quantum dimension8.2
/ 10
Hardware freeze blocked

As of December 15, 2026 — chain 3 merged, backdating vulnerability unresolved, chain 4 proposed.Physical model and mathematical foundation

9.1

Weight: 20%
Experimental methodology

9.0

Weight: 15%
Hardware experimental evidence

7.8

Weight: 20%
Ledger integration and determinism

8.8

Weight: 15%
Adversarial integrity

6.8

Weight: 20%
Reproducibility and independent verification

8.2

Weight: 10%

Dimension	Score	Weight
Physical model	9.1	20%
Experimental methodology	9.0	15%
Hardware evidence	7.8	20%
Ledger integration	8.8	15%
Adversarial integrity	6.8	20%
Reproducibility	8.2	10%
Weighted total	8.23	100%
These scores are my engineering assessment, not measured scientific quantities.

The discovery of the chain-3 vulnerability reduces the security assessment but does not invalidate the project's physical modelling, earlier quantum-walk experiments or experimental methodology.

The fact that the project found and documented its own successful attack is evidence of a productive research process. It is not evidence that the vulnerable protocol is secure.
Projected progression
Chain 3 — current

8.23


Chain 4 — implemented and tested

8.57


Hardened admission and independent replay

8.87


Successful integrated hardware milestone

9.14



The prospective scores are conditional estimates. Merely writing or merging the contract does not earn them.
What a 9.0 requires
Exit criterion	Requirement	Status
Backdating resistance	Zero accepted attacks under stated honest-witness assumptions	Open
Exclusive admission	Eliminate competing eligible commitments	Open
Witness freshness	Test stale and independently delayed beacon feeds	Open
Canonical specification	Resolve layouts, domains and framing	Open
Independent verification	Byte-identical replay in a second language	Required
Phase-sensitive replication	Explain and prospectively test the Fez–Kingston discrepancy	Required
Schwinger hardware experiment	Execute the frozen registered experiment	Not run
Integrated quantum chain	Complete registered hardware-backed transitions, retaining failures	Not run
I would also amend Grok's proposed 2,000-trial attack-test requirement. An observed gain below 0.01 is not equivalent to demonstrating that the true gain is below 0.01.

At a baseline probability of 0.2475, two independent samples of 2,000 trials each give an approximate standard error for their difference of:
\[
SE=\sqrt{\frac{2p(1-p)}{2000}}
\approx0.01365
\]

A one-sided 95% upper uncertainty margin is approximately 0.02245, exceeding the proposed tolerance.

Approximately 10,100 trials per arm would reduce that margin to 0.01 when the observed difference is zero. A properly paired experiment could require fewer trials.

For deterministic protocol violations, exhaustive rejection vectors and adversarial invariants are stronger evidence than a small empirical gain estimate.
Final disposition
Item	Decision
CONTRACT_QuantumBlock v0.4	PROPOSED
Chain 3	Retain as historical reference
Chain 4 implementation	Proceed
Single-witness hardware freeze	Withhold
Two-of-three backdating protection	Proceed to adversarial testing
Unbiased canonical-history claim	Withhold pending exclusive admission
Current Quantum score	8.2/10
Quantum score after successfully tested chain 4	Approximately 8.6/10
All five requested pinned files were retrieved and read. No code was executed, no hardware results were invented, and no Google Drive document was created, in accordance with the brief's chat-delivery instruction.

The outer-record extensions, rejection identifiers and twenty-transition hardware milestone are my proposed decisions where the provided materials did not fix those details. They require team reconciliation before becoming normative.

The next fundamental advance is not simply proving that a commitment existed before the randomness became available. It is proving that exactly one commitment was eligible to determine the next state before that randomness became available.

That is the distinction I would make the central objective of the next adversarial review.
