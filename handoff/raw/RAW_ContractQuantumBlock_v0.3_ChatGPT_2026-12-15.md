FILE: docs/contracts/CONTRACT_QuantumBlock_v0.3.md

```
# CONTRACT_QuantumBlock_v0.3

Date: 2026-12-15
Author: ChatGPT
Status: PROPOSED — chain-3 implementation and review required.
Registration A: NOT FROZEN.
Supersedes the proposed v0.2; preserves historical v0.1 replay.

## Plain-language summary

A quantum block connects a physical quantum experiment to a
simulated ledger region.

Earlier designs allowed an operator to manipulate the next state,
either by shaping the measurement histogram or by abandoning
unfavourable outcomes and trying again.

Version 0.3 removes these opportunities from the ordinary
single-chain settlement process. The operator commits to an
experiment before a future public randomness beacon is available.
The beacon selects a successor using the theoretical transition
distribution.

A satisfactory measurement marks that transition VERIFIED.
An absent or unsatisfactory measurement marks the same transition
UNVERIFIED. Neither outcome permits another draw.

This changes the scientific claim: a verified quantum measurement
licenses the step; it does not choose it.

The experiment tests whether physical quantum measurements can
verify transitions of a simulated region. It does not establish
quantum computational advantage, trustless hardware provenance,
or protection against compromised randomness and competing histories.

## 1. Changes and motivation

Rule 1 allowed a producer to force individual neutral successors
by exploiting advance knowledge of the selecting number.

Rule 2 introduced histogram commitment before beacon selection.
It removed that deterministic steering opportunity but retained
two distinct attacks:

1. Histogram shaping. The corrected experiment demonstrated
   approximately +0.10 absolute target probability under the
   existing total-variation tolerance.
2. Selective abort and retry. Failure left the physical state
   unchanged, permitting another draw with a fresh job label.

In 2,000 synthetic trials using the actual chain-2 implementation,
the abort-and-retry experiment reported:

| Retries permitted | Target frequency |
|---:|---:|
| 0 | 0.2225 |
| 1 | 0.3880 |
| 3 | 0.6465 |
| 10 | 0.9385 |

For independent draws with target probability p and r retries,
the corresponding probability is:

    1 - (1-p)^(r+1)

Recording an abort does not remove its advantage.

Rule 3 draws from the registered reference weights. Chain 3
applies the resulting successor whether the measurement is
verified or not.

The combination is necessary: changing the selector without
changing failure settlement would preserve the retry attack.

Version 0.3 therefore:

- Retains the v0.1 physical model and acceptance predicate.
- Uses selection rule 3 inside chain 3.
- Preserves the compact tested chain-2 COMMIT and REVEAL layouts.
- Extends FAIL to carry the forced successor and selecting pulse.
- Advances physical state on both settlement kinds.
- Separates physical progression from experimental verification.
- Makes verified fraction an experimental exit criterion.
- Removes the requirement that the successor appeared in the
  measured histogram.
- Requires public admission and settlement evidence.

The previous v0.2 record layouts and empirical selector are not
adopted.

## 2. Definitions and inherited requirements

The physical model, charge convention, Gauss constraint,
two-tick operation, reference-weight construction, state-root
encoding, model identity, manifest identity and canonical
543-byte measurement Record are inherited from
CONTRACT_QuantumBlock_v0.1.

The permitted neutral basis indices, in selection order, are:

    NEUTRAL = (3,5,6,9,10,12)

The vacuum basis is 5.

A reference distribution consists of the integer weights returned
by qblock.reference_weights(basis), with denominator:

    D = qblock.DENOMINATOR = 1000000

These are the registered, quantised reference weights, not an
assertion that arbitrary exact physical probabilities have
denominator D.

An experiment's histogram contains sixteen occupation counts
in ascending basis-index order.

Definitions:

- COMMIT: admission of one experiment identity and one histogram
  digest against a designated future pulse.
- REVEAL: successful measurement verification and settlement.
- FAIL: unverified settlement using the same forced successor.
- VERIFIED: the measurement satisfies the registered acceptance
  and provenance requirements applicable to that designation.
- UNVERIFIED: no such successful verification is established.
- Chain height: number of admitted outer records.
- Quantum height: number of settled transitions, including FAIL.
- Chain tip: hash of the latest outer record.
- Quantum tip: hash of the latest transition's settlement.
- Physical basis: the current neutral occupation state.
- Verified fraction: verified transitions divided by all settled
  transitions, with no exclusion of FAIL.

A commitment does not advance quantum height.

Each settlement advances quantum height by one and model time
by two ticks.

An open commitment is not a settled transition.

All consensus fields and calculations use fixed-width bytes
or exact integers. Floating-point numbers in explanatory security
statements are not consensus inputs.

## 3. Canonical records

All integers are unsigned and little-endian.

There is no implicit alignment, padding or trailing data.

A job label consists of 1–64 printable ASCII bytes in the range
0x20–0x7e, followed by zero bytes to a total width of 64.

Embedded zero bytes followed by nonzero bytes are invalid.

Hashes use the project's H primitive: BLAKE2b with a 32-byte
digest and the stated ASCII personalisation string, padded with
zeros to sixteen bytes.

Personalisation is a hash parameter, not a message prefix.

The inherited histogram commitment is:

    C = H("st-qb-commit2", LE32(count[0]) || ... ||
                         LE32(count[15]))

All sixteen bins are committed, including non-neutral bins.

The commitment is binding but is not claimed to conceal the
histogram against enumeration.

The outer record version remains 1, following the tested
chain-2 envelope convention. The magic and hash domains
distinguish chain 3.

Confirm this version convention against the pending chain-3
implementation before freezing.

### 3.1 COMMIT

Struct:

    <4sIB64s32sQ64s32s

| Offset | Width | Field |
|---:|---:|---|
| 0 | 4 | Magic: ASCII QCC3 |
| 4 | 4 | Envelope version: 1 |
| 8 | 1 | Kind: 0 |
| 9 | 64 | Job label |
| 73 | 32 | Histogram commitment C |
| 105 | 8 | Observed pulse index p |
| 113 | 64 | Observed pulse output |
| 177 | 32 | Previous chain tip |

Total: 209 bytes.

    commit_hash = H("st-qb-c3-commit", commit_bytes)

The selecting pulse is t = p + K.

K belongs to the frozen chain policy. Its default is 5 and its
minimum permitted value is 2.

### 3.2 REVEAL

Struct:

    <4sIB32s543sQ64s32s

| Offset | Width | Field |
|---:|---:|---|
| 0 | 4 | Magic: ASCII QCR3 |
| 4 | 4 | Envelope version: 1 |
| 8 | 1 | Kind: 1 |
| 9 | 32 | Open COMMIT hash |
| 41 | 543 | Canonical v0.1 measurement Record |
| 584 | 8 | Selecting pulse index t |
| 592 | 64 | Selecting pulse output |
| 656 | 32 | Previous chain tip |

Total: 688 bytes.

    reveal_hash = H("st-qb-c3-reveal", reveal_bytes)

The embedded Record uses inherited encoding and physical fields.
Its selection rule is overridden by section 5 of this contract.

Its successor must equal forced_successor, and its successor
root must correspond to that basis.

Its verdict must be PASS.

A zero measured count in the selected basis is not a rejection
condition.

### 3.3 FAIL

Struct:

    <4sIB32sIQ64sB32s

| Offset | Width | Field |
|---:|---:|---|
| 0 | 4 | Magic: ASCII QCF3 |
| 4 | 4 | Envelope version: 1 |
| 8 | 1 | Kind: 2 |
| 9 | 32 | Open COMMIT hash |
| 41 | 4 | Failure reason |
| 45 | 8 | Selecting pulse index t |
| 53 | 64 | Selecting pulse output |
| 117 | 1 | Forced successor basis |
| 118 | 32 | Previous chain tip |

Total: 150 bytes.

    fail_hash = H("st-qb-c3-fail", fail_bytes)

Proposed failure reasons:

    1 = NO_REVEAL
    2 = INVALID_REVEAL
    3 = NUMERICAL_FAILURE
    4 = PROVENANCE_FAILURE

No other reason is admitted without a versioned amendment.

FAIL requires the actual authenticated selecting pulse.

A missing or equivocating beacon cannot produce a valid FAIL
under this format. Such conditions suspend settlement.

A substitute pulse must not be used.

## 4. Validator state and normative rules

Initial state:

    basis = vacuum
    quantum_height = 0
    chain_height = 0
    verified_count = 0
    unverified_count = 0
    open_commit = none
    used_jobs = empty
    used_receipts = empty
    chain_tip = genesis_hash
    quantum_tip = genesis_hash

Genesis and its manifest use inherited validation, subject to
the additional chain-policy binding requirement below.

The numbered rules are normative MUST clauses. Implementations
return the first applicable rejection code, in numerical order.
Checks that do not apply to the attempted record kind are skipped.

### Common admission

QB3-R01 — FORMAT

The validator MUST require an exact kind-specific record length,
canonical field encodings and no trailing bytes.

QB3-R02 — KIND

The validator MUST require the prescribed magic, envelope version
and kind combination.

QB3-R03 — POLICY

The validator MUST validate the inherited genesis, model and
manifest commitments and the registered chain-3 policy.

The policy binds selection rule, K, reveal window, beacon
identity, witness authority, registration and authorised region.

Policy substitution after genesis is prohibited.

The existing outer records contain no separate policy digest.
A canonical policy binding must therefore be established in
the genesis/manifest context before registration freeze.

QB3-R04 — PARENT

The previous chain tip MUST equal the current chain tip.

QB3-R05 — OPEN

COMMIT MUST be rejected while another commitment is open.

REVEAL or FAIL MUST be rejected unless a commitment is open.

QB3-R06 — OVERFLOW

Every index, height, deadline and fixed-width arithmetic operation
MUST be range-checked before use.

Wraparound is forbidden.

### COMMIT admission

QB3-R07 — JOB

The job label MUST be canonical, authorised by the experiment
policy and absent from used_jobs.

The label is reserved upon admission and never released.

QB3-R08 — OBSERVED_PULSE

The observed pulse MUST authenticate against the registered
beacon chain and match the record's 64-byte output.

QB3-R09 — FRESHNESS

The admission witness MUST establish that p is the current
authenticated pulse under the registered timing policy.

Stale pulse selection is forbidden.

QB3-R10 — WITNESS

The exact commitment MUST be independently witnessed before
the selecting pulse becomes available.

The witness MUST establish unique admission for this chain
position, not merely prior existence of the commitment bytes.

QB3-R11 — ADMISSION

An accepted commitment MUST update chain_tip to commit_hash,
increment chain_height, reserve its label and set open_commit.

It MUST leave basis, quantum_tip, quantum_height and verification
counters unchanged.

### Settlement admission

QB3-R12 — COMMITMENT

A settlement MUST identify the exact open commitment.

Its previous head MUST equal that commitment's admitted hash.

QB3-R13 — SELECTING_INDEX

The selecting pulse index MUST equal:

    t = open_commit.pulse_index + K

QB3-R14 — SELECTING_VALUE

The supplied output MUST be the exact authenticated 64-byte
value of that pulse from the registered beacon chain.

QB3-R15 — EQUIVOCATION

An unresolved conflict between authenticated values for t
MUST prevent settlement.

The validator MUST NOT choose a favourable value or substitute
another pulse.

QB3-R16 — SUCCESSOR

Both settlement kinds MUST apply the successor computed by
section 5 from the current basis, commitment digest and
selecting pulse output.

The same admitted commitment and authenticated selecting pulse
MUST produce the same successor regardless of settlement kind.

### REVEAL-specific requirements

QB3-R17 — REVEAL_TIME

A REVEAL MUST have independently authenticated receipt evidence
showing submission after selecting-pulse publication and before
the reveal deadline.

A claimed pulse index alone is not evidence of timely submission.

QB3-R18 — RECORD

The embedded measurement Record MUST satisfy inherited canonical,
physical, context, model, manifest and circuit requirements.

Its quantum parent MUST equal quantum_tip, its height MUST
equal quantum_height + 1, and its input basis and parent root
MUST match the current physical state.

The inherited rule-1 selection check is replaced, not bypassed
together with unrelated checks.

QB3-R19 — JOB_MATCH

The embedded job identity MUST match the admitted commitment's
registered job label.

Any provider job-to-circuit mapping MUST be frozen and
unambiguous.

QB3-R20 — HISTOGRAM

Recomputation of the sixteen-bin histogram commitment MUST
equal the admitted digest.

QB3-R21 — ACCEPTANCE

The measurement MUST satisfy the unchanged v0.1 numerical
acceptance predicate in section 6.

All stored statistics MUST equal independently recomputed
statistics.

QB3-R22 — PROVENANCE

Required evidence MUST match the registered circuit, layout,
calibration and provider result under the frozen provenance
policy.

Self-consistent hashes alone do not establish hardware origin.

QB3-R23 — RECEIPT

A consumed inherited measurement receipt MUST NOT be replayed.

QB3-R24 — VERDICT_AND_ROOT

The embedded verdict MUST equal PASS.

The embedded successor and successor physical root MUST
match the forced successor.

The validator MUST NOT require the selected basis to occur
among the measured shots.

### FAIL-specific requirements

QB3-R25 — REASON

The failure reason MUST be recognised and supported by the
registered admission/closure evidence.

QB3-R26 — NO_REVEAL

NO_REVEAL MUST NOT settle before the actual reveal deadline.

It requires independently witnessed closure establishing that
no valid timely reveal was admitted.

QB3-R27 — INVALIDITY

INVALID_REVEAL, NUMERICAL_FAILURE and PROVENANCE_FAILURE MUST
be supported by the corresponding authenticated submission and
independently checkable rejection evidence.

Unauthenticated third-party submissions cannot consume the
producer's reveal opportunity.

QB3-R28 — PRIORITY

A FAIL MUST NOT replace an already admitted valid timely REVEAL.

Contradictory authenticated settlement evidence MUST suspend
experimental acceptance pending investigation.

### Atomic settlement

QB3-R29 — ADVANCE

Every accepted REVEAL or FAIL MUST perform:

    basis = forced_successor
    quantum_height += 1
    chain_height += 1
    chain_tip = settlement_hash
    quantum_tip = settlement_hash
    open_commit = none

The physical state root MUST be recomputed from the new basis.

An accepted REVEAL MUST increment verified_count and consume
its inherited measurement receipt.

An accepted FAIL MUST increment unverified_count.

Both MUST retain the permanently reserved job label.

Using the outer settlement hash as quantum_tip for both kinds
is the proposed uniform chain-3 parent convention; confirm
against the pending implementation before freeze.

QB3-R30 — NO_REDRAW

An admitted commitment MUST NOT be cancelled, replaced, reset
or settled without its prescribed successor.

FAIL MUST advance the quantum state even if the selected
basis equals the preceding basis.

An equal basis is a legitimate self-transition, not permission
to retry the same height.

QB3-R31 — ATOMICITY

All validation MUST complete before mutation.

Rejection MUST leave state unchanged.

Acceptance MUST persist the complete record, reservation,
physical state, tips, counters and pending-state change atomically.

Crash recovery MUST preserve admitted commitments.

QB3-R32 — ACCOUNTING

At every replayed state:

    quantum_height == verified_count + unverified_count

The report MUST retain every settled failure in its denominator.

An unresolved commitment MUST be reported separately and MUST
prevent claiming a completed registered chain.

QB3-R33 — UNIQUE_HISTORY

The registered experiment MUST have exactly one admitted history
for each chain position.

Competing commitments or settlements MUST NOT be resolved by
selecting the more favourable resulting physical trajectory.

This requires external admission authority or an independently
specified consensus mechanism. Hash chaining alone is insufficient.
```

**Continuation of the same contract file:** The following sections belong immediately after QB3-R33. The preceding fence closed prematurely; concatenate these sections with the preceding contract when saving.

```
## 5. Forced-successor function

Selection is independent of reveal validity and availability.

The implementation MUST expose an ungated function:

    forced_successor(beacon, commitment, basis)

Require:

    len(beacon) == 64
    len(commitment) == 32
    basis in NEUTRAL

Compute:

    weights = reference_weights(basis)
    d = H("st-qb-select3", beacon || commitment)
    r = LE64(d[0:8])
    j = r mod D

    cumulative = 0

    for b in NEUTRAL:
        cumulative += weights[b]
        if cumulative > j:
            return b

Require nonnegative integer weights summing exactly to D.

No histogram, verdict, failure reason, receipt timestamp or
settlement hash enters this calculation.

This preserves the selecting formula in qblock_select3.py.
Its existing select3 function also checks the histogram and
commitment. Extract the ungated selection into a shared function
used by both settlement paths.

### 5.1 Modulo bias

Let U = 2^64 and s = U mod D.

For D = 1000000:

    s = 551616

Assuming uniform selecting digest bits, modulo reduction gives
the following exact residue-distribution total variation:

    s*(D-s)/(D*U)

For any successor event, its probability error relative to the
registered reference is bounded above by this quantity.

A simpler universal bound is:

    D/(4*U)

which is less than 1.36e-14.

The implementation must not claim mathematically exact zero
bias relative to the reference.

For a fixed admitted commitment, changing the shape of its
histogram cannot increase the nominal selection probabilities.

Changing the committed digest can change the selected successor
for a particular beacon. Security therefore depends on the
producer committing before learning that beacon, and admitting
only one commitment for each chain position.

The hash's uniform-output behaviour is a cryptographic modelling
assumption, not a consequence of the numerical acceptance gate.

## 6. Measurement acceptance

Use the numerical acceptance predicate of
CONTRACT_QuantumBlock_v0.1 without modification.

In implementation terms, recompute:

    statistics(counts, reference_weights(input_basis))

and require its passed predicate to be true for REVEAL.

Do not introduce a stricter post hoc numerical gate.

Do not require the forced successor to have a positive measured
count.

An invalid measurement cannot receive VERIFIED status, but
cannot alter the forced successor.

The unchanged acceptance predicate is a physical-model
compatibility gate, not a randomness security budget.

## 7. Timestamp witness and settlement authority

Freeze one beacon identity and one independent admission
authority before registration.

The recommended beacon is the NIST Randomness Beacon.

The admission authority MUST attest:

- The registered genesis and policy identity.
- The exact COMMIT bytes and hash.
- The corresponding chain position and previous head.
- The producer's authorised identity.
- The observed pulse index and value.
- Actual independent receipt and publication time.
- The predetermined selecting pulse index.
- Nonavailability of that selecting value at admission.
- Unique admission for that chain position.

The COMMIT MUST be admitted while p is current and strictly
before publication of p+K.

K defaults to 5.

The proposed reveal window is ten pulse periods after the
selecting pulse, rather than ten periods after the observed
pulse.

For an authenticated selecting-pulse publication time T:

    deadline = T + 10*registered_pulse_period_seconds

The reveal interval is:

    T <= authenticated_receipt_time < deadline

These window semantics intentionally repair the chain-2 check,
which compares a supplied pulse index rather than actual
submission time.

A late reveal cannot become VERIFIED merely because its record
names the correct selecting pulse.

The authority MUST maintain an independently retrievable
admission and settlement log.

Once the deadline passes, the authority or another authorised
validator MUST be permitted to construct the deterministic FAIL
without producer cooperation.

No producer signature on the FAIL may be required.

Three acceptable witness mechanisms, subject to their
limitations:

| Mechanism | Requirement | Limitation |
|---|---|---|
| GitHub publication | Independently retrievable server-side receipt of exact bytes | Author timestamps are insufficient; does not alone establish unique admission |
| OpenTimestamps | Completed proof establishing sufficiently early existence | Confirmation delay may exceed five pulse periods; does not establish unique admission |
| Independent signed witness | Authenticated receipt, public admission log and closure | Depends on witness honesty and clock |

For Registration A, an independent signed witness supplemented
by public publication is recommended.

The witness must not merely attest that some commitment existed.
It must establish which single commitment was admitted.

A producer cannot select retrospectively among several
independently timestamped commitments.

## 8. Threat model

Let p_x denote the registered reference probability of target x.

All bounds below assume a fixed input basis and concern the next
physical transition unless stated otherwise.

| Capability | Control | Maximum target-probability effect |
|---|---|---|
| Single producer shapes histogram before unique timely admission | Reference-driven selection | Zero nominal gain; reference error below 1.36e-14 from modulo reduction |
| Single producer withholds reveal | Same successor on FAIL | Zero gain in physical successor probability |
| Producer selectively verifies favourable successors | Report all settlements | VERIFIED-only target frequency can reach 1; gain up to 1-p_x |
| Producer attempts fresh job after failure | FAIL consumes transition height | Zero redraws at the same admitted position |
| Producer stalls after learning successor | Independent FAIL authority | Zero gain if forced closure occurs; otherwise unbounded delay |
| Producer abandons or hides whole chains | Public registration and independent retention | Published-only target frequency can reach 1 |
| Colluding witness permits m competing commitments | Unique admission policy violated | Under independent draws, gain can reach 1-(1-p_x)^m-p_x |
| Colluding witness permits unrestricted backdating | Trust boundary violated | Target probability can approach 1 |
| Beacon operator predicts or chooses outputs | Authenticated independent beacon assumption | Target probability can approach 1 |
| Beacon outage or unresolved equivocation | Suspend; never substitute | No additional draw; potentially unbounded delay |
| Producer fabricates plausible measurement results | Independent provider provenance | Physical selection unaffected; false VERIFIED fraction could reach 1 |
| Operator discards hardware jobs before admission | Single-job registration and independent audit | Physical nominal distribution unchanged under unpredictable beacon; verification evidence may be selectively biased |

For collusion or compromised beacon cases, the numerical
acceptance gate does not restore the selecting-probability bound.

Authentication of a beacon output is not proof that its producer
could not manipulate it.

The single-chain result does not establish security across
unregistered competing histories.

## 9. Scientific interpretation

### 9.1 Why histogram-driven selection was rejected

Let p be the registered reference distribution and q the accepted
empirical histogram distribution.

If the acceptance tolerance is epsilon:

    TV(q,p) <= epsilon

Because the sum of positive probability differences equals TV,
any individual target or event can gain at most epsilon in
probability. This is the sharp general TV-only bound, although
additional constraints and integer counts may reduce particular
feasible gains.

At the existing tolerance of 1/10, an accepted adversarial
histogram can nearly attain a ten-percentage-point increase.

A practical tolerance cannot be arbitrarily smaller than honest
device discrepancies and finite-shot variation without rejecting
honest measurements at an unacceptable rate.

The actual hardware discrepancy is not established by synthetic
noise tests.

Rule 3 separates these incompatible requirements: the physical
acceptance tolerance accommodates measurement noise, while
the reference distribution supplies successor probabilities.

### 9.2 What VERIFIED means

VERIFIED establishes that the registered measurement satisfies
the frozen physical acceptance and provenance requirements.

It does not establish that a particular measured shot produced
the selected successor.

It does not establish that quantum hardware chose the successor.

The measurement licenses the VERIFIED designation; the beacon
and reference distribution determine the physical successor.

An UNVERIFIED transition remains an actual ledger transition
but is not successful experimental evidence.

### 9.3 What is not claimed

This contract does not demonstrate:

- Quantum computational advantage.
- Device-independent randomness.
- Cryptographic proof of hardware execution.
- Continuous quantum coherence across blocks.
- Hardware-derived successor probability weights.
- Protection against beacon or witness collusion.
- Guaranteed liveness during external outages.
- Unbiased selection conditional on VERIFIED status.
- Evidence for the simulation hypothesis.

At four sites, the successor calculation is inexpensive
classical arithmetic.

## 10. Registration A — chain 3, rule 3

Registration A inherits the prospectively specified Schwinger
physics circuits, shot allocation, controls, backend restrictions,
budget and acceptance gates of v0.1.

The previous working plan specifies the ibm_fez backend, two
primary input states, 4096 shots per circuit and an 80-second
aggregate QPU allocation.

These inherited operational particulars MUST be checked against
the authoritative v0.1 registration before freeze.

No new hardware settings are inferred from the chain-2 audit.

### 10.1 Registered question

Can physical measurements of the registered two-tick four-site
Schwinger operation verify the corresponding reference-driven
ledger transition while preserving forced settlement under
producer withholding?

### 10.2 Before hardware execution

Publish and independently timestamp:

1. This approved contract and implementation digests.
2. Genesis, manifest and chain-policy commitment.
3. Exact reference weights for every permitted input.
4. Frozen circuit inventory and execution mapping.
5. Physical layout and compilation configuration.
6. Hardware budget and shot allocations.
7. Authorised provider job/circuit identity policy.
8. Beacon source, K, reveal window and witness identity.
9. Required chain positions and total settlement count.
10. Exact measurement, control and provenance acceptance rules.
11. Verified-fraction threshold and outcome classification.
12. Independent verifier conformance evidence.

No undisclosed scouting job is permitted.

The authorised witness must record all required experiment
attempts and admitted commitments.

The number of required settlements must not depend on the
observed successor or measurement verdict.

### 10.3 Verified-fraction threshold

For Registration A, propose the minimum verified fraction:

    VERIFIED_MIN = 1/1

Require two independently registered primary measurement
settlements, with:

    settled_count = 2
    verified_count = 2
    unverified_count = 0
    pending_count = 0

Equivalently:

    verified_count == settled_count == 2

The strict threshold is appropriate for a first integration
demonstration with only two required primary measurements.

It is not an estimated production reliability threshold.

An experiment containing one VERIFIED and one UNVERIFIED
settlement may still demonstrate correct forced settlement,
but does not pass this hardware integration registration.

The second fixed-input circuit may not automatically match the
successor selected from the first.

Before execution, register either two predetermined independent
fixture histories or another exact fixture policy consistent with
the physical input basis.

Do not select the fixture interpretation after measurement.

At least one primary measurement must verify an actual
registered ledger transition.

### 10.4 Decision

PASS requires:

- Completion of every required measurement and control.
- Compliance with hardware and allocation restrictions.
- All inherited numerical and control gates passing.
- Every required commitment settling at the forced successor.
- The minimum verified fraction being satisfied.
- Complete authenticated circuit, provider and witness evidence.
- Independent reproduction of record hashes and physical states.

FAIL applies to an analysable completed registration that misses
a required acceptance criterion, including producer withholding.

NOT COMPLETED applies when an external dependency prevents
completion or evaluation.

An unresolved commitment prevents PASS.

A protocol FAIL and a registration FAIL are distinct:
the former advances the physical chain; the latter classifies
the experiment.

Synthetic tests must exercise deliberate withholding and
invalid reveals. Do not require artificial failure during the
primary hardware experiment.

### 10.5 Statistical statement

A pass establishes that the specified observed measurements met
the registered operational tolerances and that independent
validators reproduced their reference-driven settlements.

Two verified primary measurements do not establish a high
population-wide verification rate.

The result does not supply an automatic confidence level,
device process fidelity or general estimate of hardware noise.

Publish both successful and unsuccessful experimental evidence.

The audit's synthetic noise pass rates are not forecasts of
performance on the registered physical backend.

## 11. Worked hexadecimal examples

These are wire-format fixtures, not hardware evidence.

Notation:

    Z(n) = n literal zero bytes
    R(x,n) = byte x repeated n times

Concatenate listed fields without separators.

### 11.1 COMMIT

Toy job J, observed pulse 1, selecting pulse 6 with K=5.

    magic/version/kind:
        51434333 01000000 00

    job:
        4a || Z(63)

    commitment:
        R(11,32)

    observed index:
        0100000000000000

    observed output:
        R(22,64)

    previous head:
        R(33,32)

Expected length: 209.

The fixture commitment is opaque and is not claimed to match a
particular measurement.

Its hash is:

    H("st-qb-c3-commit", complete_bytes)

### 11.2 REVEAL

For an encoding-only fixture:

    magic/version/kind:
        51435233 01000000 01

    commitment hash:
        R(44,32)

    measurement Record:
        Z(543)

    selecting index:
        0600000000000000

    selecting output:
        R(55,64)

    previous head:
        R(44,32)

Expected length: 688.

The outer encoding is canonical.

The all-zero embedded measurement is deliberately invalid.
A fully validating implementation must reject it rather than
treating successful envelope parsing as measurement validity.

This tests byte boundaries, not a successful physical transition.

### 11.3 FAIL

For the same toy selecting index:

    magic/version/kind:
        51434633 01000000 02

    commitment hash:
        R(44,32)

    reason:
        01000000

    selecting index:
        0600000000000000

    selecting output:
        R(55,64)

    claimed successor:
        06

    previous head:
        R(44,32)

Expected length: 150.

The example must decode as NO_REVEAL with claimed successor 6.

It is admissible only if its referenced commitment, beacon,
deadline and forced-successor calculation validate.

Do not treat the illustrative successor byte as a computed
cryptographic golden result.

### 11.4 Encoding test generator

The following standalone fixture generator checks the three
outer layouts. Full valid-chain vectors additionally require
the inherited measurement Record and reference implementation.

    import hashlib
    import struct

    def H(person, data):
        return hashlib.blake2b(
            data, digest_size=32, person=person
        ).digest()

    c = struct.pack(
        "<4sIB64s32sQ64s32s",
        b"QCC3", 1, 0, b"J",
        bytes.fromhex("11") * 32, 1,
        bytes.fromhex("22") * 64,
        bytes.fromhex("33") * 32,
    )

    r = struct.pack(
        "<4sIB32s543sQ64s32s",
        b"QCR3", 1, 1,
        bytes.fromhex("44") * 32,
        bytes(543), 6,
        bytes.fromhex("55") * 64,
        bytes.fromhex("44") * 32,
    )

    f = struct.pack(
        "<4sIB32sIQ64sB32s",
        b"QCF3", 1, 2,
        bytes.fromhex("44") * 32, 1, 6,
        bytes.fromhex("55") * 64, 6,
        bytes.fromhex("44") * 32,
    )

    assert (len(c), len(r), len(f)) == (209, 688, 150)

    for person, raw in (
        (b"st-qb-c3-commit", c),
        (b"st-qb-c3-reveal", r),
        (b"st-qb-c3-fail", f),
    ):
        print(raw.hex())
        print(H(person, raw).hex())

The author has not executed this generator. Run it independently
in Python and reproduce its outputs in Go before freeze.

## 12. Minimum additional conformance requirements

In addition to applicable v0.1 tests:

1. Encode and decode all three outer record formats.
2. Reject wrong magic, version, kind, length and parent.
3. Reproduce the exact forced-successor hash and residue.
4. Verify REVEAL and FAIL produce identical successors from
   the same admitted commitment.
5. Verify both settlement kinds advance quantum height.
6. Verify FAIL permits the next physical operation.
7. Verify a self-transition consumes its quantum height.
8. Reject all attempts to replace an open commitment.
9. Reject reused job identities.
10. Reject incorrect selecting index or output.
11. Reject incorrect FAIL successor.
12. Reject early NO_REVEAL closure.
13. Reject late REVEAL despite its correct selecting index.
14. Reject substituted chain policy and K.
15. Reject conflicting authenticated beacon evidence.
16. Accept a valid REVEAL whose selected basis has zero counts.
17. Verify permanent reservation across restart.
18. Reproduce all counters and physical roots on replay.
19. Demonstrate independent forced settlement without producer.
20. Attempt the original ten-retry attack and establish that
    it cannot redraw at the same admitted quantum height.
21. Reject competing independently timestamped commitments at
    one registered chain position.
22. Verify rejection does not mutate any state.
23. Publish valid COMMIT/REVEAL and COMMIT/FAIL golden histories.
24. Reproduce those histories in an independent implementation.
25. Verify the registration cannot pass with hidden, unresolved
    or unverified required settlements.

## 13. Open questions and freeze blockers

O01. Confirm envelope version and quantum-tip convention against
the pending chain-3 implementation. The latter deliberately
differs from chain 2, which uses the embedded Record hash for a
successful measurement.

O02. Specify the canonical genesis-bound chain policy. Existing
record formats need not grow if this binding is unambiguous.

O03. Freeze authenticated NIST pulse identity, certificate
verification, publication evidence and outage policy.

O04. Implement real admission timing and unique commitment
authority. A lookup function and timestamp-description helper
are insufficient.

O05. Freeze the reveal-window origin, proposed failure reason
enumeration and canonical closure-evidence representation.

O06. Implement independent FAIL construction and public closure
authority. Without it, an operator can stall indefinitely.

O07. Resolve provider job labels versus per-circuit receipts.
A single hardware job containing multiple circuits must have
an unambiguous, non-reusable experiment identity mapping.

O08. Confirm inherited Registration A device, budget, circuit
inventory, controls and fixture mapping. The permitted brief
does not include the authoritative v0.1 document.

O09. Approve the proposed two-of-two verified-fraction threshold.
It is a new registration decision, not an inherited result.

O10. Approve the changed scientific claim explicitly. Hardware
measurements verify reference-driven transitions; they no
longer determine successor probability weights.

O11. Generate full valid-chain hexadecimal vectors and execute
the adversarial conformance suite.

No hardware execution is authorised until these blockers are
resolved prospectively.

## Source record

Reviewed at commit
812efd23f2ed78463b28a0d41a782a23be3c0e9a:

- runs/2026-12-15_qblock_chain2_select3_abort_retry.md
- experiments/qblock_abort_retry.py
- src/simtheory/quantum/qblock_select3.py
- src/simtheory/quantum/qblock_chain2.py

Authoritative task brief at commit
d0bc8b3ec6a0f7c17d4c28c6df3e3e76d110f58d:

- handoff/briefs/BRIEF_ContractQuantumBlock_v0.3_ChatGPT_2026-12-15.md

The reported test and experiment results were inspected, not
independently rerun. No other repository files were opened.

END OF CONTRACT
```

## **Adversarial assessment of chain 3**

I support the team's rejection of rule 2. The abort-and-retry result establishes why merely recording failure is insufficient. The proposed forced-settlement architecture addresses that specific attack.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub Raw+1



However, I identify the following remaining issues.

| Priority | Finding                                                                                                                                                                                                                        |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| P1       | **Timestamping is not unique admission.** A producer could timestamp 100 competing commitments, then publish the favourable history. An independent admission log must establish one commitment per position before selection. |
| P1       | **The tested reveal-window check does not measure reveal time.** `append_reveal` passes the selecting index to `_check_window`. An arbitrarily late submission can therefore appear timely.                                    |
| P1       | **Policy substitution.** Chain 2 exposes `k` and `window` as parameters without binding them into its records. Changing K after commitment permits pulse shopping unless the parameters are prospectively committed.           |
| P1       | **Forced settlement needs independent authority.** An operator who controls all appends can still terminate an unfavourable history. FAIL construction must not require cooperation.                                           |
| P1       | **Quantum-parent semantics need resolution.** Chain 2 updates the quantum tip using the embedded measurement hash. FAIL has no embedded measurement. I propose using outer settlement hashes uniformly.                        |
| P1       | **Provider identity is insufficiently bound.** Chain 2 reserves the COMMIT job label, but its reveal path does not explicitly compare that label against the embedded measurement job identity.                                |
| P2       | **Rule 3 is not exactly unbiased.** Its modulo operation introduces a negligible but nonzero discrepancy from the theoretical weights.                                                                                         |
| P2       | **VERIFIED-only selection remains steerable.** A producer can selectively reveal favourable outcomes, even though the full physical chain is no longer subject to that retry mechanism.                                        |

These findings follow from inspection of the tested chain-2 code and rule-3 selector, rather than testing the unfinished chain-3 implementation.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub Raw+1



### **Security-relevant fields from v0.2**

I withdraw my earlier recommendation for substantially larger record envelopes. Most additional fields can be bound through existing records and authenticated sidecars.

The fields that still matter are:

- **Chain policy digest:** binding K, window, beacon identity and witness authority.
- **Commitment and closure witness evidence:** authenticating admission, timing and failure justification.
- **Provider experiment identity:** binding the commitment to the actual registered job and circuit.

These need not enlarge the proposed 209-, 688- and 150-byte records if their external bindings are canonical and independently verifiable.

**Limitations:** All five authorised source files were accessed. No code was executed. The examples are encoding fixtures, not verified successful-chain golden vectors. The contract proposes several explicit implementation decisions requiring team approval. Additionally, the response formatting split the contract across two fenced blocks; Claude should concatenate them into one file.

**Recommendation:** Adopt chain 3 for implementation and adversarial review, but withhold registration freeze until unique admission, real reveal deadlines, policy binding and independent forced closure are implemented.
