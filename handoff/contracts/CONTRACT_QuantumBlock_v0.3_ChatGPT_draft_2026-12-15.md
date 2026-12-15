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
