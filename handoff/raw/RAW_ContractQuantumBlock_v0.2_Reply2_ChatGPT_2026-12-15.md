The correction is fundamental: **selection rule 2 prevents certain steering after commitment, but it does not prevent substantial manipulation of the committed probability distribution.** The acceptance tolerance itself determines the worst-case distributional bias.

My recommendation is to retain measurement-dependent successor selection for Registration A, explicitly acknowledge the residual bias, and distinguish physical acceptance from adversarial security. Selecting from the exact theoretical distribution would eliminate histogram-shaping bias, but would materially weaken what the experiment demonstrates about quantum measurements advancing the ledger.

The corrected run note confirms the original search was limited to 30-shot shifts, and that the expanded search finds substantially greater steering power. The selector implementation itself does not need a mathematical correction; the security interpretation and acceptance policy do.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



Below is the consolidated replacement contract. The proposed security policy is deliberately conservative: retain the empirical distribution, enforce its explicit bias budget, and do not claim adversarially unbiased selection.

FILE: docs/contracts/CONTRACT_QuantumBlock_v0.2.md

```
# CONTRACT_QuantumBlock_v0.2

Author: ChatGPT, physics modeller and contract author
Date: 2026-12-15
Status: PROPOSED — implementation and independent review required.
Registration A: NOT FROZEN.
Hardware execution: NOT AUTHORISED.

Contract and selector review baseline: 01e96da
Corrected steering audit baseline: 53b5e4d

Supersedes CONTRACT_QuantumBlock_v0.1 for new rule-2 chains.
Historical rule-1 chains remain independently replayable.

Companion documents:
- SPEC_CORE_LEDGER
- CONTRACT_Schwinger_v0.1
- CONTRACT_QuantumWalk_v0.1
- WHITEPAPER, sections 4.3 and 6.3

## Plain-language summary

A quantum block uses measurements from a physical quantum computer
to determine the next state of a small simulated region.

The original selection rule allowed a dishonest producer to force
any of the six possible neutral successor states.

Version 0.2 requires the producer to commit to its measurement
histogram before an independently published random number becomes
available. That number selects the successor.

This prevents the original certain-steering attack, but does not
eliminate manipulation. The accepted histogram may differ from
the theoretical distribution by up to ten percentage points in
total variation. A dishonest producer can exploit that allowance.

This contract explicitly bounds and reports that remaining bias.

An operator who withholds or invalidly reveals a commitment receives
a permanent failure record. The physical state remains unchanged.

For the first hardware experiment, the recommended policy preserves
measurement-dependent successor selection rather than replacing the
measured distribution with a classical theoretical distribution.

The experiment does not establish quantum advantage, independently
prove hardware provenance, prevent concealed experiments, or
demonstrate a continuously coherent quantum universe.

## Changes since v0.1

1. Preserve the four-site Schwinger physical model.
2. Preserve historical QBL1 encoding and replay.
3. Introduce versioned COMMIT, REVEAL and FAIL records.
4. Bind the complete histogram before successor selection.
5. Require an independently witnessed public commitment.
6. Use a predetermined future beacon pulse.
7. Introduce a beacon sandwich and fixed reveal window.
8. Reserve experiment identities permanently at admission.
9. Advance the chain on failure without advancing physical time.
10. Separate deterministic validation from experimental provenance.
11. Introduce stable rejection codes.
12. Expand independent cross-language conformance requirements.
13. Restate Registration A under rule 2.
14. Preserve Registration B as a separate diagnostic.
15. Correct the previously reported approximately 0.01 steering gain.
16. Derive the residual bias bound from the acceptance tolerance.
17. Compare alternative policies for reducing adversarial bias.
18. Introduce a manifest-bound TV tolerance for future experiments.
19. Explicitly distinguish unconditional settlement probabilities
    from probabilities conditional on successful reveals.
20. Prohibit interpreting a measured steering search as proof of
    a stronger adversarial bound than the search establishes.

## Source and completeness declaration

Sources permitted for this revision:

- At commit 01e96da:
  docs/contracts/CONTRACT_QuantumBlock_v0.1.md
- At commit 01e96da:
  src/simtheory/quantum/qblock_select2.py
- At commit 53b5e4d:
  runs/2026-12-15_qblock_select2_audit_frozen_circuits.md

The corrected run note supersedes its earlier steering figures.

The selector formula was checked against the implementation.

No repository code or hardware experiment was executed by this
author during this revision.

The new record envelopes and settlement requirements are normative
proposals, not claims about functionality already implemented.

OPEN QUESTION QB2-O01:

The authoritative individual texts of amendments QB-01 through
QB-09 must be supplied before their complete incorporation can be
certified. The permitted sources identify QB-06 explicitly but
do not enumerate the remaining amendment texts.

OPEN QUESTION QB2-O02:

The corrected run note reports seven frozen circuit files and
their SHA-256 digests, but does not print the literal digests.
Those values must be inserted from the authoritative frozen
inventory before registration.

No missing digest or amendment attribution may be invented.

## 0. Purpose

A quantum block must make a measurement causally relevant to a
simulator state transition.

Removing the measurement must prevent, invalidate or potentially
change that transition.

The initial application is an isolated four-site charged-matter
region. Measurements of its two-tick evolution determine the next
integer-valued matter balances.

The quantum device supplies empirical information to a classical
ledger. The ledger is not a persistent coherent quantum state.

No claim is made of:

- Quantum computational advantage.
- Device-independent verification.
- Cryptographic proof that a quantum computation occurred.
- Evidence that the universe we inhabit is simulated.
- Unbiased successor selection against arbitrary malicious operators.

Rule 2 separates the producer's choice of committed histogram from
the subsequent selection of an individual successor.

It does not prevent the producer from choosing the distribution
from which that successor will be sampled, subject to the numerical
acceptance predicate.

## 1. Four integration questions

### 1.1 What does the quantum processor do?

It prepares the region's current computational-basis state,
executes two Schwinger ticks and measures four matter qubits.

The resulting histogram is committed, subsequently revealed and
tested against the approved numerical acceptance predicate.

An independently derived selecting number chooses an occupation
state from the accepted empirical distribution.

That state supplies the next matter balances and electric links.

### 1.2 What physical quantities are established?

The primary observable is the conditional mean charged-particle
number after two ticks.

The complete neutral occupation distribution is also compared
with the model's exact rational reference.

Electric fields are reconstructed through the Gauss constraint.

These are occupation-basis observations. They do not measure every
relative quantum phase or provide complete state tomography.

### 1.3 What does a classical verifier establish?

The verifier checks:

- Canonical record encoding.
- Protocol version and chain identity.
- Parent commitment and record height.
- Current physical state and charge.
- Approved model, registration and circuit identities.
- Commitment and reveal correspondence.
- Beacon identity and selecting-pulse index.
- Admission and reveal deadlines.
- Experiment identity reservation.
- Histogram arithmetic and neutral postselection.
- Numerical acceptance and the registered TV tolerance.
- Successor selection.
- Charge and electric-field reconstruction.
- Physical state commitment.
- Settlement and replay protection.

Consensus calculations use exact integer arithmetic.

External witness and provider evidence require additional
authentication under sections 18 and 19.

The verifier does not reproduce the physical measurement.

### 1.4 Why not use a classical calculation instead?

For four sites, exact classical calculation is inexpensive.

A classical program can calculate the reference distribution and
generate plausible counts.

Replacing hardware with that program removes the empirical
connection to physical quantum-gate execution, but does not reduce
computational capability at this scale.

Larger coherent models may become expensive to simulate. Whether
their computational costs yield useful advantages under this
ledger's verification requirements remains unresolved.

An accepted histogram is not, by itself, evidence of quantum origin.

Selecting directly from the theoretical distribution would further
reduce the measurement's role: it would become an admission gate
rather than the source of successor probabilities.

## 2. Scope and non-goals

The supported region consists of:

- Four matter accounts.
- Three internal electric links.
- Two fixed boundary electric fields.
- One computational-basis state at each settled boundary.
- One measurement-driven operation per successful settlement.

This ruleset is separate from the FHP lattice-gas ruleset.

Matter charge is not currency.

There is no particle exchange with FHP under this contract.

Existing FHP encodings and golden hashes remain unchanged.

The quantum region may operate as an independent chain. It must
implement genesis, state commitments, parent validation and replay.

Composition with a larger universe commitment is future work.

A protocol record height is not a physical tick counter.

A commitment or failure advances the record sequence without
advancing physical evolution.

A successful reveal advances physical evolution by exactly two
model ticks.

The initial experiment is an empirical integration demonstration,
not an adversarial production randomness service.

## 3. Standard physical model

For site n in {0,1,2,3}, define:

    b_n in {0,1}
    z_n = 1 - 2*b_n
    s_n = (-1)^n
    q_n = (z_n + s_n)/2
    p_n = (1 + s_n*z_n)/2

Here:

- b_n is the measured occupation bit.
- q_n is signed charge.
- p_n is charged-particle occupation.

All resulting charges and occupations are integers.

The basis index is:

    b = sum(b_n * 2^n)

Printed site strings are ordered site 0 through site 3.

They must not be confused with conventional most-significant-bit-first
rendering of the basis integer.

The vacuum is:

    b = 5
    b_n = [1,0,1,0]
    q = [0,0,0,0]
    p = [0,0,0,0]

The boundary electric fields are zero.

Internal electric fields are:

    L_0 = q_0
    L_1 = q_0 + q_1
    L_2 = q_0 + q_1 + q_2

Neutrality is equivalent to:

    sum(q_n) = 0
    popcount(b) = 2

The complete permitted basis set in canonical order is:

    N = [3,5,6,9,10,12]

The discrete Gauss constraint is:

    L_n - L_(n-1) = q_n

with:

    L_-1 = L_3 = 0

Observables:

    P(b) = sum(p_n)
    E(b) = sum(L_n^2 for n in [0,1,2])

P and E need not be conserved by the prescribed evolution.

Total signed charge is conserved.

## 4. Quantum operation

Registered model parameters:

    sites = 4
    cos(alpha) = 40/41
    sin(alpha) = 9/41
    theta = 2*alpha
    mu = alpha
    kappa = 2*alpha
    ticks_per_operation = 2

One tick performs:

1. Hopping on bonds (0,1) and (2,3).
2. Hopping on bond (1,2).
3. The registered diagonal mass and electric-field phase.

The hopping operator is:

    exp[-i theta (XX + YY)/2]

The diagonal operator is:

    exp[-i (mu P + kappa E)]

One block operation consists of two such ticks followed by
computational-basis measurement.

Two ticks allow the intervening diagonal phase to influence later
occupation probabilities.

The final diagonal phase may be omitted only under a frozen
logical-equivalence rule.

Consensus verification must not evaluate these expressions using
implementation-dependent floating-point trigonometry.

The exact rational reference method in section 7 is authoritative.

This operation discretises Hamiltonian evolution; it is not an
exact continuous-time evolution claim.

## 5. Measurement semantics

At successful settlement boundaries the region has a classical
occupation state.

Coherent evolution is intended within each hardware operation.

The measured counts determine an empirical transition distribution.

Rule 2 selects a single successor using an external beacon.

A later operation prepares that selected basis state anew.

Two successful settlements therefore do not represent uninterrupted
coherent four-tick quantum evolution.

Finite-shot measurement and neutral postselection both affect
the effective transition law.

An unsuccessful settlement is not an additional physical step.

The empirical distribution must remain the source of successor
probabilities under the recommended Registration A profile.

Changing that requirement changes the experiment's scientific claim.

## 6. Canonical encoding

### 6.1 Primitive types

All integer encodings use little-endian byte order.

    u8   unsigned 8-bit
    u16  unsigned 16-bit
    u32  unsigned 32-bit
    u64  unsigned 64-bit
    i64  signed 64-bit two's complement

A digest is exactly 32 bytes.

A beacon output is exactly 64 bytes in the production profile.

Boolean values are not integer inputs.

Reject overflow, underflow, implicit truncation and trailing bytes.

Every reserved field must equal zero.

Concatenation is denoted by ||.

### 6.2 Hash primitive

Define:

    H(person, message) =
        BLAKE2b(
            message,
            digest_size=32,
            key=empty,
            salt=16 zero bytes,
            person=ASCII(person) right-padded with zeros to 16 bytes,
            fanout=1,
            depth=1,
            leaf_size=0,
            node_offset=0,
            node_depth=0,
            inner_size=0,
            last_node=false
        )

Personalisation is a BLAKE2 parameter, not a message prefix.

No digest may be silently padded or truncated.

The following domain strings are defined:

| Domain | Purpose |
|---|---|
| st-qb-genesis | Historical genesis |
| st-qb-state | Physical state root |
| st-qb-block | Historical QBL1 record |
| st-qb-logical | Logical circuit bytes |
| st-qb-executed | Executed circuit bytes |
| st-qb-calib | Calibration bytes |
| st-qb-model | Model bytes |
| st-qb-manifest | Manifest bytes |
| st-qb-select | Historical rule-1 selection |
| st-qb-genesis2 | Rule-2 genesis |
| st-qb-commit2 | Histogram commitment |
| st-qb-select2 | Rule-2 selecting number |
| st-qb-rec2 | Rule-2 chain record |
| st-qb-beacon2 | Beacon evidence tuple |
| st-qb-witness2 | Witness evidence |
| st-qb-provider2 | Provider evidence |
| st-qb-policy2 | External verification policy |
| st-qb-close2 | Settlement closure |
| st-qb-submiss2 | Submitted reveal evidence |

SHA-256 is additionally permitted for reproducing the existing
frozen-circuit inventory and binding the registration document.

A SHA-256 digest is not interchangeable with personalised BLAKE2b.

### 6.3 Genesis

Historical genesis encoding is retained for legacy replay.

Rule-2 genesis bytes:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 0 | 4 | bytes | ASCII QBG2 |
| 4 | 4 | u32 | version = 2 |
| 8 | 32 | bytes | seed |
| 40 | 32 | bytes | model_digest |
| 72 | 32 | bytes | manifest_digest |
| 104 | 32 | bytes | region_id |
| 136 | 1 | u8 | initial_basis = 5 |

Total length: 137 bytes.

    genesis_hash =
        H("st-qb-genesis2", genesis_bytes)

Genesis has record height zero, physical tick count zero and no
pending commitment.

Historical genesis instead uses QBG1, version 1 and st-qb-genesis.

Rule-2 records cannot extend rule-1 genesis, or vice versa.

The seed remains part of chain identity but is not an additional
input to the rule-2 selecting hash.

No existing core-ledger numeric ruleset identifier is allocated
by this contract.

### 6.4 State commitment

For permitted basis b:

    state_bytes = u8(b)
               || u8(L_0 + 2)
               || u8(L_1 + 2)
               || u8(L_2 + 2)
               || u8(0)

    state_root =
        H("st-qb-state", region_id || state_bytes)

The five-byte physical state encoding is unchanged.

Charges, occupations and fields must be reconstructed from b.

A separately supplied inconsistent physical balance is invalid.

The physical state root does not commit to record height, pending
jobs or used experiment labels.

Those are protocol state committed through the replayed chain.

### 6.5 Historical QBL1 record

New rule-2 chains must not admit QBL1 records.

Historical record layout:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 0 | 4 | bytes | ASCII QBL1 |
| 4 | 4 | u32 | version = 1 |
| 8 | 32 | bytes | parent_hash |
| 40 | 8 | u64 | height |
| 48 | 32 | bytes | region_id |
| 80 | 32 | bytes | parent_state_root |
| 112 | 32 | bytes | model_digest |
| 144 | 32 | bytes | manifest_digest |
| 176 | 32 | bytes | logical_circuit_digest |
| 208 | 32 | bytes | executed_circuit_digest |
| 240 | 32 | bytes | calibration_digest |
| 272 | 64 | bytes | backend_name |
| 336 | 64 | bytes | job_id |
| 400 | 1 | u8 | input_basis |
| 401 | 4 | u32 | shots |
| 405 | 64 | u32[16] | counts |
| 469 | 4 | u32 | neutral_shots |
| 473 | 8 | u64 | particle_sum |
| 481 | 8 | u64 | field_energy_sum |
| 489 | 8 | u64 | tv_numerator |
| 497 | 8 | u64 | reference_denominator |
| 505 | 1 | u8 | successor_basis |
| 506 | 32 | bytes | successor_state_root |
| 538 | 1 | u8 | verdict |
| 539 | 4 | u32 | circuit_index |

Length: 543 bytes.

Text identifiers contain between 1 and 64 printable ASCII bytes,
followed by zero padding.

Verdict 0 means FAIL.
Verdict 1 means PASS.

Under historical semantics, a failed record does not advance
the chain.

    block_hash = H("st-qb-block", record_bytes)

The hash is not appended to its own preimage.

### 6.6 Required sidecars

Retain exact bytes of:

- Logical circuit source.
- Submitted or executed circuit representation.
- Backend calibration snapshot.
- Provider result and job metadata.
- Registration manifest.
- Model definition.
- Software versions.
- Physical layout.
- Measurement-to-site mapping.
- All raw measurement counts.
- Every registered control result.
- Beacon pulse evidence.
- Commitment timestamp evidence.
- Reveal submission evidence.
- Closure and failure evidence.

Hash archived bytes directly, without reserialising parsed data.

Model and manifest bytes must be approved before hardware submission.

Missing evidence prevents full experimental acceptance.

Matching a digest does not establish the truth of the underlying
assertion.

### 6.7 Rule-2 identifiers

For backend_name and job_id, the canonical alphabet is:

    printable ASCII 0x20 through 0x7e

Require at least one character.

After the first zero byte, every remaining byte must be zero.

Comparison is exact and case-sensitive.

Do not trim, normalise or reinterpret identifiers.

The frozen provider policy must identify canonical provider-issued
job labels and backend names.

The replay identity is:

    (backend_name[64], job_id[64], circuit_index:u32)

This allows distinct registered circuits within one provider job.

No failed, revealed or pending commitment may release its tuple
for reuse within the chain.

A whole-job reservation policy must additionally prevent the
operator from reintroducing an already settled job under newly
assigned circuit indices.

Only the circuit indices prospectively authorised for that job
may be admitted.

### 6.8 Model bytes

Preserve the existing model encoding:

    ASCII QBMODEL1
    u32(4)
    u32(40)
    u32(9)
    u32(41)
    u32(2)
    u32(1)
    u32(2)
    u32(2)

Length: 40 bytes.

The fields after the angle triple are hopping multiplier, mass
multiplier, field multiplier and tick count.

    model_digest = H("st-qb-model", model_bytes)

### 6.9 Manifest bytes

Historical manifests retain their existing QBM1 encoding.

The rule-2 manifest uses QBM2.

Fixed header:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 0 | 4 | bytes | ASCII QBM2 |
| 4 | 4 | u32 | version = 2 |
| 8 | 4 | u32 | shots = 4096 |
| 12 | 4 | u32 | circuit_count |
| 16 | 4 | u32 | K |
| 20 | 4 | u32 | W |
| 24 | 8 | u64 | beacon_chain_id |
| 32 | 8 | u64 | pulse_period_seconds |
| 40 | 8 | u64 | pulse_zero_time |
| 48 | 8 | u64 | minimum_commit_margin_seconds |
| 56 | 32 | bytes | policy_digest |
| 88 | 32 | bytes | registration_digest |
| 120 | 4 | u32 | tv_tolerance_numerator |
| 124 | 4 | u32 | tv_tolerance_denominator |

Header length: 128 bytes.

The TV tolerance is the exact rational:

    epsilon = tv_tolerance_numerator /
              tv_tolerance_denominator

Require:

    tv_tolerance_denominator > 0
    tv_tolerance_numerator > 0
    10*tv_tolerance_numerator <= tv_tolerance_denominator

The fraction must be reduced to lowest terms.

Registration A uses:

    tv_tolerance_numerator = 1
    tv_tolerance_denominator = 10

A future registration may select a tighter tolerance.

A manifest cannot increase the tolerance above 1/10 under
this version of the contract.

Append circuit_count entries ordered by strictly increasing
circuit_index.

Each entry:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 0 | 4 | u32 | circuit_index |
| 4 | 1 | u8 | input_basis |
| 5 | 32 | bytes | logical_circuit_digest |
| 37 | 32 | bytes | approved_executed_circuit_digest |

Entry length: 69 bytes.

Append the six neutral reference histograms, ordered by input
basis in N.

For each input basis, append six u32 weights ordered by output
basis in N.

Reference table length: 144 bytes.

Total manifest length:

    128 + 69*circuit_count + 144

Require:

    K >= 2
    W >= 1
    pulse_period_seconds > 0
    0 < minimum_commit_margin_seconds < pulse_period_seconds

Every arithmetic operation must be checked.

The manifest digest is:

    H("st-qb-manifest", manifest_bytes)

The registration digest is SHA-256 of the exact frozen registration.

The policy digest is:

    H("st-qb-policy2", exact_policy_bytes)

The policy fixes the external trust and evidence verification profile.

OPEN QUESTION QB2-O03:

Provider evidence parsing, NIST certificate trust anchors and
canonical external policy serialisation must be independently
specified and frozen.

The core verifier may be implemented against the typed evidence
interface in section 18.

Full independent experimental verification requires the external
evidence profile as well.

## 7. Deterministic reference distribution

Use the exact four-site Schwinger model with the prescribed
two-tick operation for every neutral input state.

Represent ideal probabilities as exact rational numbers.

Define:

    D = 1000000

For each neutral output:

    a_b = floor(D * ideal_probability(b))

Distribute remaining units by descending exact fractional
remainder, resolving ties by ascending basis index.

The resulting weights are w_b.

Require:

    w_b >= 0
    sum(w_b for b in N) = D

Non-neutral reference weights are zero.

Total variation error introduced by quantisation is less than:

    6 / D

This rounding belongs to the ledger acceptance construction.

It does not replace the underlying exact physical model.

All six distributions must be generated independently, checked
against the exact implementation and bound into the manifest.

Record validation may consume the frozen integer weights after
their derivation has been independently established.

Do not substitute rounded decimal probabilities.

The vacuum reference in canonical neutral order is:

    [165095,163543,221677,221677,164133,63875]

The weights sum to 1000000.

## 8. Numerical acceptance

For counts c_b, define:

    S = sum(c_b for b in [0..15])
    M = sum(c_b for b in N)
    A = sum(c_b * P(b) for b in N)
    B = sum(c_b * E(b) for b in N)

    V = sum(abs(D*c_b - M*w_b) for b in N)

    A_ref = sum(w_b * P(b) for b in N)

Conditional total variation distance is:

    TV = V / (2*M*D)

Let:

    a = tv_tolerance_numerator
    d = tv_tolerance_denominator

The numerical predicate passes exactly when:

    S == shots == 4096
    M > 0
    5*M >= 4*S
    d*V <= 2*a*M*D
    5*abs(D*A - M*A_ref) <= M*D

For Registration A:

    a = 1
    d = 10

The TV gate reduces exactly to:

    5*V <= M*D

The gates require:

- At least 4/5 of all shots to be neutral.
- Conditional TV distance no greater than epsilon.
- Conditional particle mean discrepancy no greater than 1/5.

Equality passes.

All comparisons use exact integers.

A stored statistic must equal its independently recomputed value.

Field energy is reported and checked for arithmetic consistency,
but has no additional threshold.

For general manifest tolerance fractions, use sufficiently wide
checked intermediates.

Python arbitrary-precision integers and Go big.Int or a verified
wide-integer implementation are acceptable.

Do not assume all products involving arbitrary u32 tolerance
parameters fit within u64.

Validate total shot count before relying on shot bounds.

Use unsigned magnitude subtraction or sufficiently wide signed
intermediates for absolute differences.

These gates are operational acceptance tolerances.

They are not automatically confidence intervals, device fidelity
estimates or formal hypothesis tests.

## 9. Successor selection

### 9.1 Historical selection rule 1

Legacy selection remains:

    digest =
        H("st-qb-select",
          genesis_hash ||
          parent_hash ||
          u64(height) ||
          region_id)

    r = LE64(digest[0:8])
    j = r mod M

Traverse N in ascending order and select the first basis whose
cumulative neutral count is strictly greater than j.

Only a positive-count basis can be selected.

The genesis seed does not make selection unpredictable to the
producer.

The historical exact steering search found that any of the six
neutral successors could be forced.

Rule 1 is prohibited for new experiments under v0.2.

### 9.2 Histogram commitment

Require exactly sixteen integer counts:

    0 <= c_b <= 2^32 - 1

Serialise all bins, including non-neutral bins:

    C = u32(c_0) || ... || u32(c_15)

Length: 64 bytes.

Define:

    h_c = H("st-qb-commit2", C)

No salt, job identifier or chain identifier enters this hash.

The enclosing COMMIT record supplies contextual binding.

Identical histograms have identical h_c values.

This preserves compatibility with qblock_select2.py.

### 9.3 Selecting number

Let beacon_output be the authenticated 64-byte output of the
prescribed selecting pulse.

Compute:

    d = H("st-qb-select2", beacon_output || h_c)

    r = LE64(d[0:8])

    j = r mod M

Traverse:

    [3,5,6,9,10,12]

Start cumulative = 0.

For each b:

    cumulative = cumulative + c_b

Return the first b satisfying:

    cumulative > j

The inequality is strict.

The revealed histogram must match h_c before selection.

The numerical predicate must pass before a successor is admitted.

No additional bytes enter the selecting-number hash.

In particular, do not append:

- Parent hash.
- Genesis seed.
- Job identifier.
- Pulse number.
- Record height.
- Producer-chosen nonce.

These are bound by the surrounding protocol.

This formula matches qblock_select2.py.

The implementation's minimum eight-byte beacon check is weaker
than this contract's production requirement of exactly 64 bytes.

The implementation must enforce the production width at its
consensus-facing admission boundary.

### 9.4 Beacon sandwich

The manifest fixes one beacon source and chain identity.

Registration A recommends the NIST Randomness Beacon, subject to
the external evidence profile being frozen.

Pulse indices must be consecutive within the approved chain.

For pulse index i define:

    T(i) = pulse_zero_time + i*pulse_period_seconds

All times are integer Unix seconds.

The producer identifies the latest authenticated pulse observed, p.

The selecting pulse is fixed at:

    t = p + K

K is manifest-bound and at least 2.

An independent admission witness attests that the exact COMMIT
was received during:

    T(p) <= admission_time < T(p+1)

The witness must authenticate pulse p.

The witness must verify that p is current according to the
registered policy.

Require:

    admission_time + minimum_commit_margin_seconds <= T(p+1)

The COMMIT must be admitted before actual publication of the
selecting pulse.

A producer's local timestamp does not satisfy this requirement.

The witness must not admit competing commitments for the same
chain head or reserved experiment identity.

Once admitted, neither p nor t may change.

A missing selecting pulse must not be replaced by:

- The next available pulse.
- The previous pulse.
- A pulse from another chain.
- Local pseudorandomness.
- An operator-selected alternative source.

The sandwich supersedes the prototype's next-pulse policy without
changing its selecting-number formula.

### 9.5 Reveal window

Define:

    deadline = T(t + W)

W is a manifest constant of at least 1.

Reveal admission requires actual publication of the authenticated
selecting pulse.

Require:

    T(t) <= reveal_time < deadline

At most one authenticated producer reveal submission is admitted
per commitment.

An invalid admitted reveal consumes that opportunity.

Unauthenticated third-party garbage cannot consume it.

The admission witness authenticates the registered producer
before admitting a submission.

An unresolved commitment after deadline must settle as FAIL under
the witnessed closure procedure.

Proposed Registration A constants:

    K = 2
    W = 10
    pulse_period_seconds = 60
    minimum_commit_margin_seconds = 5

These remain proposals until registration freeze.

### 9.6 Exact residual-bias bound

This section is normative for the security interpretation.

Define the quantised reference distribution:

    p_b = w_b / D

and the admitted empirical distribution:

    q_b = c_b / M

Both distributions sum to one over N.

Let:

    delta_b = q_b - p_b

Then:

    sum(delta_b) = 0

Consequently:

    sum(delta_b where delta_b > 0)
      = -sum(delta_b where delta_b < 0)
      = (1/2)*sum(abs(delta_b))
      = TV(q,p)

The numerical gate establishes:

    TV(q,p) <= epsilon

For any target state x:

    q_x - p_x
      <= sum(delta_b where delta_b > 0)
      <= epsilon

Similarly:

    p_x - q_x <= epsilon

Therefore:

    abs(q_x - p_x) <= epsilon

The more precise one-sided distributional bounds are:

    q_x <= min(1, p_x + epsilon)
    q_x >= max(0, p_x - epsilon)

These statements are exact rational inequalities.

They do not rely on a Monte Carlo experiment.

They apply to every histogram admitted by the numerical gate.

For any event A consisting of a subset of neutral states:

    abs(sum(q_b for b in A)
        - sum(p_b for b in A)) <= epsilon

Thus the bound applies to arbitrary successor events, not only
individual basis states.

This is a distributional bound relative to the registered
quantised reference, not an assertion about the actual device's
unknown noiseless or noisy distribution.

#### 9.6.1 Exact finite-u64 selection probability

The preceding result concerns the histogram distribution itself.

The actual selector uses a 64-bit integer followed by reduction
modulo M.

Assume that, for the fixed admitted commitment, the selecting
digest's first 64 bits are uniform and independent of any
producer choice made before admission.

Set:

    U = 2^64
    k = floor(U/M)
    s = U mod M

For target x, define:

    l_x = sum(c_b for b in N where b < x)
    h_x = l_x + c_x

The residues selecting x are exactly:

    [l_x, h_x)

Under modulo reduction, residues below s occur k+1 times among
the U equally likely u64 values.

Other residues occur k times.

Define:

    e_x = max(0, min(h_x,s) - l_x)

The exact selecting probability is:

    Prob(select x | fixed commitment)
      = (k*c_x + e_x) / U

Its difference from the empirical share is:

    Prob(select x) - q_x
      = (M*e_x - s*c_x) / (M*U)

The exact total variation distance between the uniform residue
distribution and the modulo-reduced residue distribution is:

    TV_mod = s*(M-s) / (M*U)

Mapping residues into successor bins cannot increase total
variation.

Therefore:

    TV(selection_distribution, q)
      <= s*(M-s)/(M*U)
      <= M/(4*U)

Combining this with the acceptance predicate:

    TV(selection_distribution, p)
      <= epsilon + s*(M-s)/(M*U)

For every target state:

    Prob(select x)
      <= min(1, p_x + epsilon + s*(M-s)/(M*U))

and:

    Prob(select x)
      >= max(0, p_x - epsilon - s*(M-s)/(M*U))

This is the rigorous uniform-u64 residual-bias bound.

Under the shot cap:

    M <= 4096

so the additional modulo contribution is bounded by:

    4096 / (4*2^64)
      = 1 / 2^54

That is negligible compared with the Registration A tolerance.

When M divides 2^64, including M = 4096:

    s = 0

and modulo bias is exactly zero.

These probability calculations are analytical descriptions.

Consensus does not need to evaluate U = 2^64 as a u64 value.

Any implementation producing security reports must use sufficiently
wide integer arithmetic.

#### 9.6.2 Bound relative to the unquantised physical reference

Let p_exact denote the ideal exact rational distribution.

Section 7 establishes:

    TV(p,p_exact) < 6/D

By the triangle inequality:

    TV(selection_distribution,p_exact)
      < epsilon + TV_mod + 6/D

The report must identify whether its claimed bound is relative
to the quantised or unquantised reference.

#### 9.6.3 Cryptographic assumptions

A cryptographic hash is not a mathematical proof that its output
is uniformly distributed for every possible beacon source.

The probabilistic interpretation requires:

- An unpredictable selecting beacon at admission.
- No producer control over the selecting value.
- No post-admission choice among alternate pulses.
- A hash behaving as an appropriate pseudorandom mapping for
  the committed histogram and beacon inputs.
- No concealed competing admitted commitments.

If these assumptions fail, the TV gate alone does not establish
the probability of the selected successor.

The numerical bound on q remains valid.

The probability bound on the selection process may not.

#### 9.6.4 Tightness and target-specific restrictions

The epsilon bound is the sharp general bound obtained from TV
alone.

It need not be exactly attainable for every reference state,
target, integer shot allocation and additional particle gate.

The particle observable takes values:

    P in {0,2,4}

The particle-mean constraint can restrict some target attacks
further.

The quantised integer shot space also makes the precise feasible
maximum discrete.

For a particular target x, define the exact optimisation problem:

    maximise c_x/M

subject to:

    c_b nonnegative integers
    sum(c_b) = 4096
    3277 <= M <= 4096
    d*V <= 2*a*M*D
    5*abs(D*A - M*A_ref) <= M*D

This problem must be solved exactly, or bounded with an independently
checkable certificate, before claiming a stronger target-specific
security limit.

A candidate histogram proves attainability of its own empirical
share.

A candidate search does not prove global optimality.

### 9.7 Corrected steering audit

The earlier report of approximately 0.01 maximum attacker gain
is withdrawn.

The original candidate search considered shifts of at most 30
shots and did not exhaust the accepted histogram space.

The corrected audit at 53b5e4d reports the following results,
expressed here as integer parts per million.

| Target | Reference | Reported candidate share | Measured frequency |
|---:|---:|---:|---:|
| 3 | 165095 | 265095 | 265220 |
| 5 | 163543 | 247340 | 248730 |
| 6 | 221677 | 321677 | 320550 |
| 9 | 221677 | 321677 | 319000 |
| 10 | 164133 | 248002 | 246900 |
| 12 | 63875 | 163875 | 166810 |

The measured frequencies use 100000 beacon evaluations.

The reported candidate shares are audit-reported values.

They must not be treated as exact feasible integer-shot maxima
without the corresponding histogram certificates.

The corrected results demonstrate substantial distribution shaping.

They do not establish that the particle-mean gate permits the
full epsilon increase for every target.

The security conclusion is:

    rule 1: certain steering was demonstrated

    rule 2: certain steering is removed under the stated
            beacon and commitment assumptions

    rule 2: distributional steering of up to epsilon remains

For Registration A:

    epsilon = 1/10

The general bound is ten absolute percentage points, not a
ten-percent relative increase.

For uncommon reference successors, that absolute change can
represent a large relative increase.

### 9.8 Exact adversarial regression fixture

Use input basis 5 and neutral counts:

    [267,670,908,1317,672,262]

in canonical order:

    [3,5,6,9,10,12]

All other bins equal zero.

The complete histogram is:

    c = [
        0,0,0,267,
        0,670,908,0,
        0,1317,672,0,
        262,0,0,0
    ]

Then:

    S = M = 4096

Using the vacuum reference:

    w = [165095,163543,221677,221677,164133,63875]

The signed scaled differences D*c_b - M*w_b are:

    [
        -409229120,
        279872,
        107008,
        409107008,
        -288768,
        24000
    ]

The absolute differences sum to:

    V = 819035776

The TV gate evaluates:

    5*V = 4095178880
    M*D = 4096000000

Therefore the TV gate passes.

The reference particle numerator is:

    A_ref = 2001180

The empirical particle numerator is:

    A = 8196

The particle gate evaluates:

    5*abs(D*A - M*A_ref)
      = 4166400

which is below:

    M*D = 4096000000

The neutrality gate passes because all shots are neutral.

The histogram is numerically admissible.

For target basis 9:

    p_9 = 221677/1000000

    q_9 = 1317/4096

The exact target increase is:

    q_9 - p_9
      = 409107008 / 4096000000

Approximately:

    p_9 = 0.221677
    q_9 = 0.321533203125
    gain = 0.099856203125

Because:

    M = 4096

divides 2^64, the modulo contribution is exactly zero.

Under the uniform-u64 assumption, the attacker's target
probability is exactly 1317/4096.

This is an accepted-histogram counterexample to any universal
one-percentage-point security claim.

It is not an invalid-reveal test.

It must be accepted by the numerical verifier under the 1/10
tolerance.

Rejecting it specifically because its distribution is undesirable
would violate the frozen numerical predicate.

A tighter prospectively registered tolerance may reject it.

### 9.9 Accumulation across blocks

A per-transition TV bound is not a global lifetime security bound.

Suppose, for every reachable input state and history, the actual
successful selection kernel is within delta of the reference
kernel, with no selective abort or hidden branch choice.

A coupling argument gives, after n transitions:

    TV(path_distribution_actual,path_distribution_reference)
      <= 1 - (1-delta)^n
      <= min(1,n*delta)

This requires the stated conditional per-step assumptions.

At epsilon = 1/10, ignoring negligible modulo bias, illustrative
upper bounds are:

    n = 1:  0.1
    n = 2:  0.19
    n = 5:  0.40951
    n = 10: approximately 0.65132

These are conservative upper bounds, not predictions of actual
trajectory error.

They show why an operational single-block tolerance must not be
silently interpreted as an indefinitely safe adversarial tolerance.

Selective withholding invalidates a claim about the distribution
conditional on successful advancement unless separately controlled.

### 9.10 Comparison of residual-bias remedies

Four alternatives were considered.

#### Alternative A: tighten the histogram tolerance

Keep the current empirical selector.

Reduce epsilon prospectively.

Examples:

    epsilon = 1/20
    epsilon = 1/50
    epsilon = 1/100

These give general distribution-shaping bounds of approximately
five, two and one percentage point respectively, subject to the
negligible modulo contribution and cryptographic assumptions.

Advantages:

- Preserves measurement-dependent successor probabilities.
- Requires no new selection formula.
- Has a transparent mathematical security budget.
- Retains independent exact integer verification.

Disadvantages:

- Honest finite-shot variation consumes some of the tolerance.
- Readout errors, coherent gate errors, decoherence and
  compilation overhead consume additional tolerance.
- Tight tolerances may reject otherwise useful hardware data.
- A malicious producer can still spend the remaining allowance.

##### Finite-shot noise floor

Even an ideal device does not produce exactly the theoretical
histogram in a finite experiment.

For independent multinomial samples from reference p:

    Var(q_b) = p_b*(1-p_b)/M

By Cauchy-Schwarz:

    E[abs(q_b-p_b)]
      <= sqrt(p_b*(1-p_b)/M)

Therefore:

    E[TV(q,p)]
      <= (1/(2*sqrt(M))) *
         sum(sqrt(p_b*(1-p_b)))

A convenient distribution-independent bound for six outcomes is:

    E[TV(q,p)] <= (1/2)*sqrt(5/M)

At M = 4096:

    E[TV] <= approximately 0.01747

At M = 3277:

    E[TV] <= approximately 0.01953

These are upper bounds on the expectation, not acceptance
quantiles.

For the specific vacuum reference, a normal approximation to the
multinomial marginals gives:

    E[TV] approximately
      (1/sqrt(2*pi*M)) *
      sum(sqrt(p_b*(1-p_b)))

At 4096 neutral shots, this is approximately 0.0137.

That approximation is descriptive, not consensus-critical and
not a registered hardware prediction.

A one-percentage-point tolerance is therefore already stringent
for a perfect 4096-shot device.

Real hardware adds systematic effects that do not necessarily
disappear with additional shots.

The permitted sources do not contain an executed Registration A
hardware noise measurement.

No honest claim can yet be made that the particular four-qubit,
two-tick compiled circuit on ibm_fez reliably satisfies a 1/20,
1/50 or 1/100 tolerance.

Circuit depth, executed two-qubit gate count, layout, calibration,
readout performance and actual conditional distributions are
needed to establish that.

In particular, four logical qubits and two model ticks do not
necessarily mean a shallow native-gate circuit.

More shots reduce sampling variation but do not remove systematic
hardware error.

Decision:

Adopt tightening as the preferred future security improvement,
but reject immediate unvalidated tightening for Registration A.

No tolerance may be loosened after observing the registered
hardware result.

A future hardware-characterisation registration may inform a
new tolerance prospectively.

#### Alternative B: select from the theoretical reference

Ignore measured frequencies during successor selection.

Use the exact reference weights and the public beacon to select
a successor.

The histogram remains a numerical pass/fail gate.

If the selecting number is independently derived without allowing
the producer to choose among alternative admitted commitments,
distribution-shaping bias is removed.

Advantages:

- The nominal successor distribution is the theoretical model.
- Manipulating accepted counts does not change its probability
  weights.
- Hardware noise and security tolerances become separable.
- Deterministic verification remains inexpensive.

Disadvantages:

- The measurement no longer determines the relative probabilities
  of candidate successors.
- A classical reference calculation supplies those probabilities.
- The measured hardware result only authorises or blocks execution.
- Selective withholding and concealed experiments remain possible.

A measurement gate still has a causal role in deciding whether a
transition occurs.

However, it does not supply the actual transition distribution.

Holding the selecting randomness fixed, replacing one passing
histogram with another must not change the selected successor.

That is materially weaker than the empirical integration claim
in sections 0, 1 and 5.

If such a future profile is adopted, its selecting number should
not depend on producer-selectable histogram bytes unless the
resulting dependence is explicitly justified.

Otherwise a claim that passing histogram changes cannot change
the selected successor would be false at fixed beacon bytes.

Decision:

Rejected for Registration A.

Potentially appropriate for a separately named reference-driven
ledger with quantum experimental admission.

Do not present that alternative as the same experiment.

#### Alternative C: select a committed individual shot

Require an ordered list of 4096 measurement outcomes.

Commit to the complete ordered list before the beacon becomes
available.

Use the beacon to select an individual neutral shot index.

Advantages:

- The selected successor can be identified with a particular
  recorded measurement event.
- The ordered transcript permits additional sequence-level
  diagnostics.
- Authenticated provider shot records could strengthen provenance.

Disadvantages:

- If the operator controls the committed shot list, it can choose
  the frequencies in that list.
- Uniform index selection reproduces the list's empirical
  distribution.
- The same TV-bound steering remains.
- Reordering outcomes does not change uniform-index probabilities.
- Additional storage and provider integration are required.

Proof:

Let an admitted ordered neutral list have length M.

Suppose exactly c_x entries equal x.

A uniformly selected index has:

    Prob(selected entry = x) = c_x/M

This is identical to the histogram selection probability.

An ordered shot list does not, by itself, close the distribution
shaping attack.

Selecting from all shots and failing on non-neutral outcomes also
does not solve fabrication or pre-commit selection.

It changes settlement semantics instead.

Decision:

Rejected as a standalone bias remedy.

Retain as a possible future provenance improvement when the
provider can authenticate the complete ordered measurement
transcript.

#### Alternative D: independently authenticated provider results

Require independent authenticated retrieval of the prospectively
registered hardware job's complete result.

Bind the histogram to the provider-issued job and circuit identity.

Use the existing rule-2 selector.

Advantages:

- Reduces the operator's ability to replace genuine counts with
  a fabricated adversarial histogram.
- Preserves empirical successor probabilities.
- Separates honest hardware variation from malicious count shaping.
- Improves the scientific meaning of the hardware demonstration.

Disadvantages:

- Requires trust in the provider and retrieval process.
- Does not eliminate systematic hardware deviation.
- Does not cryptographically prove absence of concealed jobs.
- Does not prevent withholding after selection.
- Does not automatically supply a smaller distributional bound.

Decision:

Adopt as a mandatory experimental provenance objective alongside
the numerical bias cap.

If independently authenticated retrieval cannot be implemented,
that limitation must remain visible in the registration verdict.

Do not label self-consistent operator-provided metadata as
independently verified provider provenance.

### 9.11 Recommended normative policy

The recommended v0.2 Registration A profile shall use:

    selection_rule = 2
    successor_source = empirical_neutral_histogram
    tv_tolerance_numerator = 1
    tv_tolerance_denominator = 10

It shall preserve the qblock_select2.py selection formula.

It shall enforce and publish the exact residual-bias bound.

It shall require independently reviewed circuit and provider
provenance.

It shall report all admitted failures and all required registered
hardware results.

It shall not claim adversarially unbiased selection.

It shall not claim the maximum attacker gain is approximately
one percentage point.

It shall not introduce a post hoc rejection rule for accepted
histograms that exhibit substantial but permitted distributional
bias.

For future security-sensitive applications, the manifest tolerance
must be chosen from the application's required bias budget, not
merely from what available hardware can pass.

If the hardware cannot satisfy the required prospective tolerance,
the application is not qualified under this selection profile.

The team must not solve that incompatibility by changing the
scientific claim without explicitly versioning the experiment.

OPEN QUESTION QB2-O04 — scientific objective:

Does Registration A prioritise demonstrating a measurement-driven
state transition, or delivering a successor distribution suitable
for adversarial production use?

The recommended answer is the former.

If the team instead requires substantially smaller adversarial
bias for Registration A, either prospectively tighten the
tolerance using justified hardware evidence or create a distinct
reference-driven experiment.

This choice must be approved before registration freeze.

### 9.12 Abort and selection conditioning

For a fixed admitted commitment, let X be the selected state.

Let R denote successful reveal.

The bound in section 9.6 applies to X before selective withholding.

It also bounds:

    Prob(X=x and R)

from above because:

    Prob(X=x and R) <= Prob(X=x)

It does not imply the same bound for:

    Prob(X=x | R)

For example, an operator that reveals only when X equals a
preferred target can achieve:

    Prob(X=x | R) = 1

while accepting a substantial FAIL rate.

The permanent job reservation makes such withholding costly in
experiment opportunities and publicly attributable.

It does not make conditional steering impossible.

Report transition outcomes including FAIL over all admitted
commitments.

Report frequencies conditional on successful reveal separately.

Neither may be substituted for the other.

## 10. Validator state transition and record formats

### 10.1 Protocol state

Maintain:

    genesis_hash
    head_hash
    record_height
    region_id
    model_digest
    manifest_digest
    basis
    state_root
    physical_ticks
    pending_commit_or_none
    used_experiment_identities

All state must be recoverable from genesis, admitted records and
required evidence.

At most one commitment may be pending on a region chain.

An accepted COMMIT reserves its experiment identity immediately.

No settlement releases that reservation.

### 10.2 Common record header

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 0 | 4 | bytes | ASCII QBL2 |
| 4 | 4 | u32 | version = 2 |
| 8 | 1 | u8 | kind |
| 9 | 3 | bytes | reserved = zero |
| 12 | 32 | bytes | parent_hash |
| 44 | 8 | u64 | height |
| 52 | 32 | bytes | genesis_hash |
| 84 | 32 | bytes | region_id |
| 116 | 32 | bytes | parent_state_root |
| 148 | 32 | bytes | model_digest |
| 180 | 32 | bytes | manifest_digest |

Header length: 212 bytes.

Kinds:

    01 = COMMIT
    02 = REVEAL
    03 = FAIL

Require current parent hash and current physical state root.

Require:

    height = current_record_height + 1

For every kind:

    record_hash = H("st-qb-rec2", complete_record_bytes)

No hash is appended to its own preimage.

### 10.3 COMMIT record

Append:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 212 | 64 | bytes | backend_name |
| 276 | 64 | bytes | job_id |
| 340 | 4 | u32 | circuit_index |
| 344 | 1 | u8 | input_basis |
| 345 | 4 | u32 | shots |
| 349 | 32 | bytes | logical_circuit_digest |
| 381 | 32 | bytes | executed_circuit_digest |
| 413 | 32 | bytes | calibration_digest |
| 445 | 32 | bytes | provider_evidence_digest |
| 477 | 32 | bytes | histogram_commitment |
| 509 | 8 | u64 | observed_pulse_index |
| 517 | 32 | bytes | observed_pulse_evidence_digest |

Total length: 549 bytes.

The record does not contain its own admission timestamp or
witness-statement digest.

The witness attests to the complete record hash in a detached
authenticated statement.

This avoids circular commitments.

On admission:

    head_hash = record_hash
    record_height += 1
    used_experiment_identities.add(experiment_identity)
    pending_commit = admitted_commit

Unchanged:

    basis
    state_root
    physical_ticks

Another COMMIT is prohibited while this one is pending.

Provider evidence available to the admission witness must not
permit the producer to substitute a different histogram after
the selecting pulse.

### 10.4 REVEAL record

Append:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 212 | 32 | bytes | commit_hash |
| 244 | 32 | bytes | commit_witness_digest |
| 276 | 8 | u64 | selecting_pulse_index |
| 284 | 64 | bytes | beacon_output |
| 348 | 32 | bytes | selecting_pulse_evidence_digest |
| 380 | 64 | u32[16] | counts |
| 444 | 4 | u32 | neutral_shots |
| 448 | 8 | u64 | particle_sum |
| 456 | 8 | u64 | field_energy_sum |
| 464 | 8 | u64 | tv_numerator |
| 472 | 8 | u64 | reference_denominator |
| 480 | 1 | u8 | successor_basis |
| 481 | 32 | bytes | successor_state_root |

Total length: 513 bytes.

REVEAL represents successful settlement.

Its kind implies PASS.

The detached reveal witness signs the submitted record hash.

Validate:

1. Common header.
2. Pending commitment identity.
3. Commitment witness identity.
4. Selecting pulse identity and schedule.
5. Beacon authentication and output.
6. Authenticated submission and reveal window.
7. Histogram commitment correspondence.
8. Numerical acceptance under the manifest tolerance.
9. All stored statistics.
10. Selected successor.
11. Charge and electric fields.
12. Successor state root.
13. Checked tick advancement.

On success:

    head_hash = record_hash
    record_height += 1
    basis = successor_basis
    state_root = successor_state_root
    physical_ticks += 2
    pending_commit = none

The experiment identity remains reserved.

### 10.5 FAIL record

Append:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 212 | 32 | bytes | commit_hash |
| 244 | 32 | bytes | commit_witness_digest |
| 276 | 8 | u64 | selecting_pulse_index |
| 284 | 2 | u16 | failure_reason |
| 286 | 32 | bytes | failure_evidence_digest |
| 318 | 1 | u8 | unchanged_basis |
| 319 | 32 | bytes | unchanged_state_root |

Total length: 351 bytes.

Reasons:

| Value | Meaning |
|---:|---|
| 1 | NO_REVEAL |
| 2 | INVALID_REVEAL |
| 3 | NUMERICAL_FAILURE |
| 4 | BEACON_UNAVAILABLE |
| 5 | BEACON_EQUIVOCATION |

For every reason:

    selecting_pulse_index = observed_pulse_index + K

Failure evidence must substantiate the reason.

NO_REVEAL requires witnessed closure at or after deadline
attesting that:

- The commitment was admitted.
- The selecting pulse was available and unambiguous.
- No authenticated reveal was admitted before deadline.

INVALID_REVEAL retains the exact authenticated submission and
its rejection result.

NUMERICAL_FAILURE retains the matching revealed histogram and
evidence that it failed the numerical predicate.

BEACON_UNAVAILABLE requires witnessed closure establishing that
no authenticated selecting pulse was available before deadline.

BEACON_EQUIVOCATION requires incompatible authenticated values
for the same selecting pulse.

A producer's unsigned assertion is insufficient.

FAIL must not discard an otherwise valid timely admitted reveal.

On valid failure settlement:

    head_hash = record_hash
    record_height += 1
    pending_commit = none

Unchanged:

    basis
    state_root
    physical_ticks

The experiment identity remains permanently reserved.

### 10.6 Settlement timing and priority

An invalid authenticated reveal may settle once its failure is
independently established.

A numerical failure may settle once the matching histogram
has been independently checked.

NO_REVEAL and BEACON_UNAVAILABLE cannot settle before deadline.

Established beacon equivocation prevents successful settlement.

A valid timely reveal takes precedence over a contradictory
no-reveal assertion.

Conflicting authenticated witness statements halt experimental
acceptance.

Do not choose the statement favouring the producer.

Later-discovered equivocation must not silently rewrite a
previously accepted settlement.

Suspend acceptance, publish evidence and require an explicitly
versioned recovery procedure.

### 10.7 Reject versus fail

A rejected record does not advance the chain.

An accepted FAIL does.

Unauthenticated malformed network data must not consume a
producer's reveal opportunity.

### 10.8 Atomicity

Complete verification before changing state.

Rejection leaves state unchanged.

Acceptance must atomically persist the record, head, pending
state and reservation state.

Crash recovery must not release a consumed identity.

### 10.9 Historical verifier

The v0.1 verification path remains separate.

It checks:

- Exact 543-byte QBL1 encoding.
- Legacy parent and height.
- Region, manifest and model.
- Parent physical root and input basis.
- Circuit identity and sidecars.
- Counts and reference arithmetic.
- Numerical predicate and verdict.
- Historical selection.
- Charge and Gauss constraints.
- Successor root.
- Receipt replay protection.

Only legacy PASS records advance a legacy chain.

A legacy failure remains an archived nonadvancing receipt.

## 11. Limits of verification

A valid record does not independently establish:

- Physical execution on the named backend.
- Truth of the provider histogram.
- Completeness of disclosed jobs.
- Preservation of coherence throughout execution.
- Neutrality of every raw hardware shot.
- Reproducibility on another device.
- Classical computational hardness.
- Quantum advantage.
- Device-independent quantum randomness.
- Protection against every malicious operator.

Independent authenticated provider retrieval improves confidence
but does not eliminate provider trust.

Provider-signed receipts would require their own specification.

Neutral postselection ensures the selected basis is neutral.

It does not establish neutrality of rejected hardware shots.

Electric links are analytically reconstructed, not independently
measured link-qubit observables.

Rule 2 depends on commitment ordering, witness honesty, beacon
unpredictability and enforcement of permanent identity consumption.

The four-site model remains inexpensive to forge classically.

The numerical TV allowance bounds accepted distribution shaping
but does not identify whether the discrepancy is honest hardware
noise or deliberate manipulation.

A quantum integration pass is not a production randomness
security certification.

## 12. Worked physical example

Permitted states and observables:

| Basis | Sites 0..3 | Charges | Links | P | E |
|---:|---|---|---|---:|---:|
| 3 | 1100 | 0,-1,1,0 | 0,-1,0 | 2 | 1 |
| 5 | 1010 | 0,0,0,0 | 0,0,0 | 0 | 0 |
| 6 | 0110 | 1,-1,0,0 | 1,0,0 | 2 | 1 |
| 9 | 1001 | 0,0,1,-1 | 0,0,1 | 2 | 1 |
| 10 | 0101 | 1,-1,1,-1 | 1,0,1 | 4 | 2 |
| 12 | 0011 | 1,0,0,-1 | 1,1,1 | 2 | 3 |

Every row has total signed charge zero.

Synthetic histogram:

    c_0 = 200
    c_3 = 600
    c_5 = 1200
    c_6 = 800
    c_9 = 500
    c_10 = 496
    c_12 = 300

All remaining counts equal zero.

Then:

    S = 4096
    M = 3896
    discarded = 200

    5*M = 19480
    4*S = 16384

Neutrality passes.

    A = 6384
    B = 3792

Conditional means:

    particle = 6384/3896
    field_energy = 3792/3896

For an arithmetic-only reference fixture use:

    [150000,310000,200000,130000,130000,80000]

These are not actual Schwinger reference weights.

Then:

    D = 1000000
    V = 72800000
    TV = 72800000/7792000000

    5*V = 364000000
    M*D = 3896000000

The illustrative TV gate passes.

    A_ref = 1640000

    5*abs(D*A - M*A_ref) = 27200000

The illustrative particle gate passes.

Suppose the selecting residue is:

    j = 1900

Cumulative counts:

    basis 3: 600
    basis 5: 1800
    basis 6: 2600

Select basis 6.

Transition:

    q: [0,0,0,0] -> [1,-1,0,0]
    p: [0,0,0,0] -> [1,1,0,0]
    L: [0,0,0]   -> [1,0,0]

Two charged particles appear without changing total signed charge.

Successor encoding:

    06 03 02 02 00

This is an arithmetic illustration, not a valid Registration A
receipt evaluated against the actual reference.

## 13. Conformance requirements

All applicable tests must pass before hardware submission.

### 13.1 Inherited tests

Q01. Round-trip all six neutral physical states.

Q02. Reject non-neutral advancing states.

Q03. Exact reference agreement for all six inputs.

Q04. Largest-remainder rounding, including ties.

Q05. Accept equality at every numerical gate.

Q06. Reject the first representable value beyond each gate.

Q07. Mutate every fixed-width record field.

Q08. Reject false stored statistics.

Q09. Reject false verdicts or unjustified settlement kinds.

Q10. Reject incorrectly selected successors.

Q11. Reject incorrect successor roots.

Q12. Reject wrong parent, height, region or input.

Q13. Reject consumed receipt identities.

Q14. Reject corrupted circuit and calibration evidence.

Q15. Replay multirecord synthetic chains deterministically.

Q16. Demonstrate that distinct accepted histograms can produce
     distinct successors at a fixed toy beacon.

Q17. Removing the measurement prevents a successful transition.

Q18. Independent second-language golden-record verification.

Q19. Reject overflow, truncation, trailing bytes and
     noncanonical identifiers.

Q20. Publish failed and successful experimental receipts under
     equivalent provenance requirements.

Q16 and Q17 remain central causal integration tests.

### 13.2 Rule-2 additions

Q21. Python and Go reproduce QBG2 genesis bytes and hash.

Q22. Python and Go reproduce COMMIT bytes and hash.

Q23. Python and Go reproduce REVEAL bytes and hash.

Q24. Python and Go reproduce every FAIL reason and record hash.

Q25. Changing a non-neutral bin changes the commitment.

Q26. Altering committed counts prevents successful reveal.

Q27. COMMIT cannot change physical state or ticks.

Q28. Reject a second pending commitment.

Q29. Reserve the experiment identity at admission.

Q30. Successful reveal does not release the identity.

Q31. FAIL does not release the identity.

Q32. Distinct authorised circuits in one job may be admitted;
     repeated circuit tuples may not.

Q33. Reject missing independent admission evidence.

Q34. Reject self-reported timestamps as substitutes.

Q35. Reject K less than 2.

Q36. Reject incorrect beacon-chain identity.

Q37. Reject a selecting index other than p+K.

Q38. Reject substituted beacon output.

Q39. Reject invalid beacon authentication.

Q40. Reject stale observed pulses under the witness policy.

Q41. Reject admission at the exclusive commitment-window end.

Q42. Accept equality at the commitment margin.

Q43. Reject reveal preceding actual pulse publication.

Q44. Reject reveal at deadline.

Q45. Accept otherwise valid reveal immediately before deadline.

Q46. Valid closure permits NO_REVEAL after deadline.

Q47. Reject premature timeout closure.

Q48. Matching histogram failing a physical gate permits
     NUMERICAL_FAILURE.

Q49. Authenticated mismatching histogram permits INVALID_REVEAL.

Q50. Unauthenticated garbage cannot consume a reveal.

Q51. FAIL cannot overwrite an admitted successful reveal.

Q52. FAIL leaves physical state and ticks unchanged.

Q53. FAIL advances record height and head.

Q54. Successful REVEAL advances exactly two physical ticks.

Q55. Missing beacon does not permit substitution.

Q56. Authenticated equivocation prevents successful settlement.

Q57. Zero-count bins are never selected.

Q58. Cumulative selection comparison is strictly greater-than.

Q59. Hash beacon bytes followed by commitment using the exact
     st-qb-select2 domain.

Q60. Decode the first eight digest bytes little-endian.

Q61. Reject non-64-byte production beacons.

Q62. Reject invalid kind or nonzero reserved bytes.

Q63. Reject cross-version genesis and records.

Q64. Reject replay under different region, chain or parent.

Q65. Reject self-consistent substituted logical circuit files.

Q66. Reject unapproved executed circuit substitution.

Q67. Reject wrong witness target hash.

Q68. Reject pulse-index arithmetic overflow.

Q69. Reject deadline overflow.

Q70. Reject record-height or tick overflow.

Q71. Rejection leaves complete protocol state unchanged.

Q72. Crash recovery preserves reserved identities.

Q73. Replay reproduces pending and reservation state.

Q74. Conflicting closure statements halt acceptance.

Q75. Experimental acceptance fails without mandatory
     authenticated external evidence.

Q76. Independent verifiers return the same first rejection code.

Q77. Verify all seven frozen circuit inventory entries.

Q78. Distinguish frozen-object simulation from independent
     import and execution of archived circuit bytes.

Q79. Never classify a synthetic receipt as hardware evidence.

Q80. Never count classical fallback toward hardware integration.

### 13.3 Bias-specific additions

Q81. Accept the section 9.8 adversarial histogram at epsilon=1/10.

Q82. Reproduce its exact S, M, A, V and A_ref independently.

Q83. Reproduce its exact target share 1317/4096.

Q84. Reject that histogram under epsilon=1/20.

Q85. Verify the general rational tolerance comparison.

Q86. Reject zero tolerance denominator.

Q87. Reject tolerance greater than 1/10.

Q88. Reject non-reduced tolerance representations.

Q89. Reject post-genesis tolerance substitution.

Q90. Exercise wide intermediate products in the general TV gate.

Q91. Exhaustively test small rational distributions for:

         abs(q_x-p_x) <= TV(q,p)

Q92. Exhaustively test small event subsets for the same bound.

Q93. Verify the exact modulo probability formula using a toy
     integer source small enough for exhaustive enumeration.

Q94. Verify modulo bias is exactly zero when M divides 2^64.

Q95. Verify the general modulo-TV upper bound.

Q96. Demonstrate that ordered-shot uniform index selection has
     the same probability weights as histogram selection.

Q97. Demonstrate that revealing only selected favourable
     successors changes conditional success frequencies.

Q98. Verify FAIL outcomes remain in the all-commitment denominator.

Q99. Ensure the registration report never labels the restricted
     30-shot search as a global adversarial bound.

Q100. Ensure a valid high-bias histogram is not rejected by an
      undocumented policy outside the frozen predicate.

Q101. Demonstrate that two passing empirical histograms can
      select different successors using the same beacon bytes.

Q102. Distinguish the measured candidate attack lower bound
      from the universal TV upper bound.

Q103. Verify all published residual-bias statements identify
      the applicable tolerance and assumptions.

Q104. Verify that fabricated provider evidence is not classified
      as authenticated provenance merely because digests match.

Q105. Verify that the approved whole-job circuit mapping prevents
      replay using invented circuit indices.

## 14. Registration draft A — selection rule 2

ID: quantum-block-schwinger-four-site-v2

Status: DRAFT, NOT FROZEN.

### 14.1 Question

Can a physical quantum processor supply an admitted,
measurement-dependent transition of a charge-conserving region
when the histogram is committed before the selecting beacon
becomes available?

This tests operational quantum integration and rule-2 settlement.

It does not test quantum advantage or production-grade unbiased
randomness.

### 14.2 Hardware and allocation

Backend:

    ibm_fez

Maximum aggregate QPU allocation:

    80 seconds

Use one registered provider job.

No replacement backend.

No preparatory hardware scouting shots.

Simulator compilation and resource estimation are permitted
before freeze.

Do not submit if the allocation ceiling cannot be enforced.

Unavailable, unaffordable, aborted or incomplete execution must
be reported without concealing any existing protocol records.

### 14.3 Primary physics circuits

| Circuit | Input basis | Ticks | Shots |
|---:|---:|---:|---:|
| 0 | 5 | 2 | 4096 |
| 1 | 6 | 2 | 4096 |

Measure all four matter qubits.

Circuit 0 supplies the primary transition from vacuum genesis.

Circuit 1 tests another conditional distribution.

It is not automatically the next physical transition.

Do not choose its interpretation after observing the results.

The recommended approach is a predetermined independent
conditional-distribution fixture.

OPEN QUESTION QB2-O05:

A fixture beginning at basis 6 requires a separately specified
fixture genesis or frozen synthetic prefix if it is to advance
an actual chain.

Otherwise treat circuit 1 as a nonadvancing distribution fixture,
with its commitment and selection evaluated in a registered
fixture context.

Freeze the exact approach before submission.

### 14.4 Readout controls

On the same physical qubits:

- Prepare and measure 0000 using 4096 shots.
- Prepare and measure 1111 using 4096 shots.

Require for each:

    10*intended_word_count >= 9*4096

Minimum intended-word count:

    3687

These are coarse full-word readout checks.

They are not complete measurement-error characterisation.

No mitigation is applied to primary counts.

### 14.5 Frozen circuit inventory

The corrected run note reports:

- Seven frozen OpenQASM 3 files with SHA-256 digests.
- Byte-for-byte regeneration.
- Eight passing frozen-physics tests.
- Agreement within two parts per million between the simulated
  frozen circuit objects and reference weights.

It also discloses that the archived OpenQASM files were not
independently imported and simulated because the importer was
absent from the locked environment.

Preserve that qualification.

The authoritative inventory must be inserted before freeze.

| Entry | Filename | SHA-256 | Execution role |
|---:|---|---|---|
| 1 | OPEN QUESTION | OPEN QUESTION | OPEN QUESTION |
| 2 | OPEN QUESTION | OPEN QUESTION | OPEN QUESTION |
| 3 | OPEN QUESTION | OPEN QUESTION | OPEN QUESTION |
| 4 | OPEN QUESTION | OPEN QUESTION | OPEN QUESTION |
| 5 | OPEN QUESTION | OPEN QUESTION | OPEN QUESTION |
| 6 | OPEN QUESTION | OPEN QUESTION | OPEN QUESTION |
| 7 | OPEN QUESTION | OPEN QUESTION | OPEN QUESTION |

No placeholder is a permissible digest.

OPEN QUESTION QB2-O06:

Freeze the exact mapping from the seven-file inventory to the
circuits submitted in the registered job.

The existence of seven frozen files does not establish that
seven circuits are submitted.

### 14.6 Numerical and security profile

The recommended Registration A manifest fixes:

    shots = 4096
    neutrality_minimum = 4/5
    tv_tolerance = 1/10
    particle_mean_tolerance = 1/5

Successor selection is from the empirical neutral histogram.

The selecting number follows section 9.3.

The general histogram-shaping bound relative to the registered
reference is:

    epsilon = 1/10

The actual selecting probability has only the additional
negligible modulo term derived in section 9.6, conditional on
the cryptographic assumptions.

The registration does not claim this tolerance is suitable for
adversarial production use.

Do not tighten or loosen it after observing the registered job.

### 14.7 Publication before hardware expenditure

Publish and independently timestamp:

1. Complete registration and digest.
2. Approved manifest and digest.
3. Model bytes and digest.
4. All six exact reference distributions.
5. All six integer reference histograms.
6. Seven-file SHA-256 inventory.
7. Exact logical circuit bytes and digests.
8. Approved executed circuit bytes and digests.
9. Circuit submission order and shot allocation.
10. Backend and physical layout.
11. Compilation software versions and seed.
12. Measurement-to-site mapping.
13. Provider provenance policy.
14. Estimated QPU allocation and enforcement.
15. Analysis code digest.
16. Python verifier digest.
17. Independent verifier digest.
18. Conformance results and golden vectors.
19. Genesis bytes and chain identity.
20. Fixture policy.
21. Authorised producer identity.
22. Admission witness and trust policy.
23. Beacon source, chain, epoch, period, K and W.
24. Commitment margin and deadline.
25. Failure settlement and submission-log policy.
26. Numerical and control acceptance thresholds.
27. Outcome classification and reporting procedure.
28. Residual-bias derivation and regression fixture results.
29. Explicit scientific-objective approval under QB2-O04.

The provider-issued job ID, actual calibration, measurement
histogram and selecting pulse become available later.

Bind them at their required stages.

### 14.8 Execution sequence

1. Freeze and witness pre-execution artifacts.
2. Submit the single registered hardware job.
3. Archive authenticated job identity and execution metadata.
4. Retrieve complete unmitigated results.
5. Archive all circuit histograms and control results.
6. Prepare required histogram commitments.
7. Admit commitments under the sandwich rule.
8. Obtain prescribed selecting pulses.
9. Submit authenticated reveals within their windows.
10. Validate physics, provenance and selection.
11. Settle all commitments as REVEAL or FAIL.
12. Independently replay the resulting records.
13. Publish the registered verdict and limitations.

The complete job result must be preserved.

No operator selection of a more favourable undisclosed job is
permitted under this registration.

OPEN QUESTION QB2-O07:

Freeze a maximum job-result-to-commit interval and its provider
timestamp semantics.

This is an experimental anti-selection requirement, not a
cryptographic proof that no concealed job exists.

### 14.9 Primary decision

PASS requires:

- Prospectively registered hardware job.
- Device and budget restrictions satisfied.
- Both readout controls pass.
- Both primary distributions pass the frozen predicate.
- Both required commitments and selections verify.
- Every required commitment settles.
- No required commitment settles as FAIL.
- Circuit 0 advances the actual quantum region from genesis.
- Circuit 1 satisfies its predetermined fixture policy.
- Outside witness evidence is valid.
- The experimental provenance auditor accepts.
- Independent verifiers reproduce exact records and successors.
- Mandatory evidence is archived and published.

FAIL applies to a completed analysable experiment violating a
required criterion.

NOT COMPLETED applies when execution or an external dependency
cannot be completed sufficiently to evaluate the experiment.

Producer withholding or invalid reveal after completed hardware
execution is FAIL.

An external beacon outage is not a measured physical-model
failure.

Report separately:

    physical numerical outcome
    control outcome
    provenance outcome
    protocol settlement outcome
    registration outcome

No post hoc threshold, shot subset, job substitution or circuit
selection may change the verdict.

### 14.10 Statistical interpretation

A pass shows that observed counts for the two registered input
states met the prospectively chosen operational tolerances under
the specified run conditions.

It shows that the committed empirical distribution participated
in the state transition.

It also demonstrates, under accepted witness evidence, that the
commitment preceded the selecting pulse and that independent
verifiers reproduced the result.

A pass does not establish:

- A confidence level of 95 percent.
- A particular device process fidelity.
- Agreement of every underlying ideal probability.
- Device-independent provenance.
- Universal performance across devices.
- Protection against arbitrary adaptive operators.
- A one-percentage-point attacker-gain ceiling.
- Absence of distributional manipulation.
- Quantum computational advantage.

Finite-shot uncertainty and systematic hardware error must be
discussed separately.

Additional confidence intervals require a specified method and
must be labelled descriptive or registered.

### 14.11 Reporting

Publish:

- All raw histograms, including failed controls.
- Neutral shot counts and fractions.
- Particle and field-energy statistics.
- Reference weights.
- Exact numerical gate outcomes.
- Conditional TV distances.
- Manifest tolerance and residual-bias bound.
- Commitment bytes and hashes.
- Witness and beacon evidence.
- Selecting digests and residues.
- Selected states.
- Every successful and failed settlement.
- Resulting physical roots and chain hashes.
- Independent verifier results.
- Actual QPU accounting.
- Provenance and security limitations.
- Every deviation from the frozen registration.

When reporting frequencies, retain failures in the
all-commitment denominator.

Do not silently report only successful reveals.

## 15. Registration draft B — phase diagnostic

ID: walk-kingston-phase-diagnostic-v1

Status: DRAFT.

Backend:

    ibm_kingston

Maximum aggregate QPU allocation:

    60 seconds

This is a separate diagnostic, not a Schwinger state transition.

### 15.1 Question

Investigate mechanisms compatible with the earlier unsuccessful
phase-sensitive quantum-walk result.

Nonexclusive hypotheses:

H_R:
Measurement limitations suppress contrast.

H_C:
The coherent operation or witness readout introduces substantial
contrast loss or distortion.

H_D:
Additional depth reduces contrast.

The earlier failed result retains its verdict.

### 15.2 Circuits

Use the lowest-tick previously failed witness.

Freeze its original basis convention, observable sign,
measurement mapping and layout.

Require:

- R0: all-zero preparation and measurement.
- R1: all-one preparation and measurement.
- C+: shallow positive witness eigenstate and readout.
- C-: shallow negative witness eigenstate and readout.
- W: original unsuccessful witness.
- W2: W with an appended logical identity consisting of the
  operation's inverse followed by the operation, before readout.

The appended gates must survive transpilation.

Noiseless W and W2 states must agree up to global phase.

Use 2048 shots per circuit.

All six circuits use the registered physical qubits.

No scouting or repeated hardware attempts.

### 15.3 Observables

For signed witness measurement:

    K = count_positive - count_negative
    C = K/2048

Freeze signs before measurement.

Report R0 and R1 full-word success fractions.

Define:

    C_shallow = (C_plus - C_minus)/2

Orient W and W2 using the nonzero original ideal contrast sign,
fixed before execution.

### 15.4 Diagnostic flags

R flag:

At least one full-word readout fraction is below 9/10.

C flag:

Both readout fractions are at least 9/10, but shallow contrast
is below 3/4.

D flag:

Shallow contrast is at least 3/4 and oriented W contrast
exceeds oriented W2 contrast by at least 3/20.

Use exact integer cross multiplication.

Readout gate:

    intended_word_count >= 1844

Shallow contrast gate:

    K_plus - K_minus >= 3072

Depth contrast gate:

    20*(oriented_K_W - oriented_K_W2) >= 3*2048

Report every applicable flag.

If none applies, report UNRESOLVED.

These are engineering diagnostic thresholds, not independent
statistical tests with controlled familywise error.

The D flag supports depth-dependent loss but does not uniquely
distinguish stochastic decoherence from coherent gate errors.

The R flag does not establish that readout explains the complete
earlier discrepancy.

The C flag indicates the shallow witness path needs investigation.

### 15.5 Recovery

RECOVERED requires the original registered witness acceptance
rule to pass under a prospectively frozen implementation valid
for 2048 shots.

If that rule cannot legitimately be applied at that shot count,
omit the recovery classification.

DIAGNOSTIC INFORMATIVE requires an applicable diagnostic flag
and complete valid provenance.

Report recovery and diagnostic informativeness separately.

An informative diagnostic may contain a failed witness.

### 15.6 Budget

Estimate execution resources from frozen compilation.

Do not submit if the 60-second allocation cannot be enforced
or the prospective estimate exceeds it.

Budget-related inability is NOT COMPLETED.

Do not remove circuits in response to observed data.

## 16. Interpretation boundaries

### Standard physics

- Staggered charged matter.
- Integer electric flux.
- Discrete Gauss constraint.
- Charge-conserving hopping.
- Unitary operations and measurement.
- Occupation observables estimated from frequencies.

### Standard mathematical and cryptographic reasoning

- Total variation distance bounds event-probability differences.
- Finite-shot multinomial sampling variation.
- Modulo reduction bias.
- Commitment binding under hash security assumptions.
- Conditional probability changes under selective withholding.

### Project-specific construction

- Measured and restarted quantum-region chain.
- Canonical binary records.
- Quantised reference probabilities.
- Integer numerical acceptance gates.
- Manifest-bound residual-bias tolerance.
- Histogram commitment.
- Beacon-driven empirical selection.
- Independent timestamp witnessing.
- Permanent experiment identity reservation.
- Advancing nonphysical failure records.
- Ledger binding of selected matter balances.
- Registered hardware diagnostic thresholds.

### Speculation and future work

- Practical quantum advantage.
- Efficient verification of large coherent regions.
- Conserved-quantity exchange between physical rulesets.
- Persistent inter-region entanglement.
- Trust-minimised hardware provenance.
- Production adversarial randomness.
- A continuously coherent quantum ledger universe.
- Implications for the simulation hypothesis.

## 17. Exit criteria

Version 0.2 may be called demonstrated only when:

1. Required conformance tests pass.
2. Blocking OPEN QUESTION items are resolved or removed through
   prospective versioned amendment.
3. Registration A is frozen and independently witnessed.
4. Registration A passes on physical hardware.
5. Its measured distribution advances the simulator state.
6. Independent verification reproduces exact successor,
   physical root and chain head.
7. Complete evidence and limitations are published.

A hardware result merely attached to the ledger is insufficient.

Synthetic demonstration is insufficient.

Teaching-mode classical fallback is permitted only with distinct
provenance designation.

A classical fallback does not count toward hardware integration.

Meeting these exit criteria demonstrates the integration profile.

It does not certify adversarially unbiased successor selection.

## 18. Outside timestamp witness and evidence interface

### 18.1 Purpose

The selecting number is useful only if the producer could not
choose the committed histogram after learning it.

An operator-supplied timestamp establishes no independent ordering.

The witness establishes that exact commitment bytes were
admitted before selecting-pulse publication.

The witness is part of the trust boundary.

### 18.2 Required admission statement

Authenticate the producer and attest:

- Exact COMMIT hash.
- Genesis hash.
- Parent hash.
- Manifest digest.
- Experiment identity.
- Observed pulse p.
- Authentication of pulse p.
- Actual commitment receipt time.
- Satisfaction of the admission window.
- Predetermined selecting pulse p+K.
- Selecting pulse not yet published at admission.
- Witness identity and policy.
- Non-admission of competing commitments.

Retain independently retrievable evidence.

A witness merely signing an operator-supplied timestamp is
inadequate.

### 18.3 Normalised witness body

External authentication is fixed by frozen policy.

After authentication, the core verifier consumes:

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 0 | 4 | bytes | ASCII QBW2 |
| 4 | 4 | u32 | version = 2 |
| 8 | 1 | u8 | statement_kind |
| 9 | 3 | bytes | reserved = zero |
| 12 | 32 | bytes | witness_id |
| 44 | 32 | bytes | policy_digest |
| 76 | 32 | bytes | genesis_hash |
| 108 | 32 | bytes | target_record_hash |
| 140 | 8 | u64 | receipt_time |
| 148 | 8 | u64 | observed_pulse_index |
| 156 | 8 | u64 | selecting_pulse_index |

Length: 164 bytes.

Kinds:

    1 = commitment admission
    2 = authenticated reveal admission

Digest:

    H("st-qb-witness2", witness_body)

External evidence must authenticate every field.

An unauthenticated body is not evidence.

For COMMIT admission, target_record_hash is the COMMIT hash.

For reveal admission, it is the hash of submitted reveal bytes,
including malformed authenticated submissions.

Hashing malformed bytes does not admit them as records.

### 18.4 Closure statement

| Offset | Width | Type | Field |
|---:|---:|---|---|
| 0 | 4 | bytes | ASCII QBX2 |
| 4 | 4 | u32 | version = 2 |
| 8 | 32 | bytes | witness_id |
| 40 | 32 | bytes | policy_digest |
| 72 | 32 | bytes | genesis_hash |
| 104 | 32 | bytes | commit_hash |
| 136 | 8 | u64 | closure_time |
| 144 | 8 | u64 | selecting_pulse_index |
| 152 | 2 | u16 | failure_reason |
| 154 | 2 | bytes | reserved = zero |
| 156 | 32 | bytes | supporting_evidence_digest |

Length: 188 bytes.

Digest:

    H("st-qb-close2", closure_body)

Use this digest as failure_evidence_digest.

Supporting evidence:

- NO_REVEAL: closed submission-log evidence.
- INVALID_REVEAL: exact authenticated submission and rejection.
- NUMERICAL_FAILURE: matching histogram and numerical rejection.
- BEACON_UNAVAILABLE: witnessed availability record.
- BEACON_EQUIVOCATION: both authenticated conflicting pulses.

The exact external supporting-evidence archive format must
be frozen.

A closure assertion is not mathematical proof that no private
submission existed.

### 18.5 Beacon evidence

Normalised tuple:

    beacon_chain_id:u64
    pulse_index:u64
    scheduled_time:u64
    published_time:u64
    output_value:bytes[64]

Length: 96 bytes.

Digest:

    H("st-qb-beacon2", tuple_bytes)

Require authenticated supporting evidence.

Scheduled time must equal T(pulse_index).

Published time must not precede scheduled time under the
admitted production profile.

Decode the published hexadecimal output into 64 bytes.

Do not hash ASCII hexadecimal characters.

Authenticate source signature, chain identity, pulse index and
relevant certificate material.

OPEN QUESTION QB2-O08:

Confirm precise NIST field mapping, signature and certificate
validation, publication-time semantics and availability-log
policy before freeze.

The permitted sources do not establish the complete profile.

### 18.6 Concrete witness methods

#### A. Independently observable GitHub publication

Publish complete COMMIT bytes and hash through a prospectively
designated repository and server-observed event.

Retain evidence of actual server receipt before selecting-pulse
publication.

Git author and committer dates are insufficient.

Weaknesses:

- Trust in GitHub and event timestamps.
- Deletion and access restrictions.
- Limited event retention.
- Timestamp precision.
- Incomplete evidence of unique admission or absence of reveal.

Supplement with admission and closure evidence where necessary.

#### B. OpenTimestamps

Anchor the COMMIT hash using independently verifiable timestamp
evidence.

Verify the completed proof and conservative time bound against
the selecting pulse.

A pending timestamp request is insufficient.

Weaknesses:

- Aggregation and confirmation delays.
- Block timestamps are not precise wall-clock receipts.
- A short beacon sandwich may be incompatible with the proof.
- Existence does not establish unique admission.

Accept only under a profile with defensible ordering and
appropriately chosen K.

Do not assume suitability for the proposed two-pulse profile.

#### C. Independent signed person or service

A second person or independently controlled service receives the
complete commitment, checks the beacon and signs the canonical
statement.

Freeze the witness public key.

Maintain submission logs and sign closure statements.

Weaknesses:

- Trust in witness honesty and clock.
- Possible producer collusion.
- Key compromise.
- Selectively disclosed logs.

Recommended for the first single-operator experiment, optionally
supplemented by public GitHub publication.

Different keys controlled by the same operator do not establish
independence.

### 18.7 Core versus external verification

Both independent core verifiers consume the same authenticated
normalised evidence set.

They reproduce validation, rejection codes and state transitions.

External authentication is part of full experimental acceptance.

Manually injecting trusted evidence into a successful core test
does not demonstrate end-to-end authentication.

Report separately:

    CORE CONFORMANCE
    EXTERNAL EVIDENCE CONFORMANCE
    EXPERIMENTAL PROVENANCE CONFORMANCE

Do not conflate them.

## 19. Threat model

| Capability or failure | Protection | Residual risk |
|---|---|---|
| Learn rule-1 selection before choosing counts | Commit before independent beacon | Distribution shaping remains |
| Change counts after admission | Histogram commitment | Hash security assumption |
| Change non-neutral bins | Commit all 16 bins | Original counts may be false |
| Spend TV allowance on a preferred successor | Manifest-bound epsilon and exact numerical gate | Up to epsilon absolute probability increase, plus modulo term |
| Exploit rare reference outcomes | Explicit absolute-bias reporting | Relative probability increase can be large |
| Accumulate steering across blocks | Publish per-transition and path bounds | Small per-block deviations can accumulate |
| Predict future beacon | Unpredictable external source | Prediction defeats selecting-probability assumption |
| Choose among future pulses | Fixed p+K | Witness enforcement required |
| Name stale observed pulse | Current-pulse policy | Colluding witness |
| Backdate commitment | Independent admission evidence | Timestamp-provider trust |
| Reuse failed experiment identity | Permanent reservation | Concealed or distinct jobs |
| Withhold unfavourable reveal | Advancing FAIL | Conditional success bias remains |
| Submit competing commitments | One pending commitment and witness log | Concealed chains and witness collusion |
| Create parallel forks | Parent and admission checks | No distributed consensus supplied |
| Deliberately submit invalid reveal | Consumed opportunity and FAIL | Denial of progress |
| Third-party malformed submission | Producer authentication | Credential compromise |
| Substitute logical circuit | Frozen digest and auditor | False provider evidence |
| Substitute executed circuit | Approved executed identity | Provider trust |
| Fabricate accepted histogram | Independent provider retrieval objective | Classical forgery otherwise inexpensive |
| Choose which hardware job to commit | Single prospective job registration | Hidden jobs not cryptographically excluded |
| Discard whole jobs before commitment | Independent complete-result audit | Pre-commit post-selection remains possible |
| Reorder committed shot list | Uniform index selection ignores ordering frequencies | List fabrication remains |
| Reintroduce a job under invented circuit index | Frozen job-to-circuit mapping | Cross-registration coordination required |
| Reuse receipt on different chain | Context binding | Chain-local reservation |
| Beacon outage | Witnessed FAIL, no substitution | Liveness loss |
| Delayed beacon | Fixed deadline | NOT COMPLETED experiment |
| Beacon fork or equivocation | Reject ambiguous pulse | Conflict must become visible |
| Beacon-provider collusion | External trust policy | No protection against malicious trusted beacon |
| Witness collusion | Secondary public evidence | Ordering guarantee may fail |
| Witness refuses closure | Independent retention and escalation | Chain halt |
| Witness conceals valid reveal | Public submission log | Trust in log completeness |
| Publish only favourable completed chains | Full reporting requirement | Concealed chains remain possible |
| Rewrite records and evidence | Independently retained anchors | No global immutability without anchors |

### 19.1 Abort bias

A producer can reveal only when its preferred successor is selected.

Therefore distinguish:

    target settlements / all admitted commitments

from:

    target settlements / successful settlements

The second quantity can be arbitrarily distorted by selective
withholding.

FAIL records must remain visible.

Permanent reservation is an accountability mechanism, not proof
that abort bias is eliminated.

### 19.2 What this contract does not prevent

It does not prevent:

- Classical fabrication of plausible counts.
- Pre-commit selection among undisclosed jobs.
- Collusion or compromise of trusted witnesses.
- Advance disclosure of beacon values.
- Selective operation of private chains.
- Cross-chain reuse without coordination.
- Denial of service.
- Registration abandonment.
- Conditional bias among successful reveals.
- Accepted distribution shaping within the manifest tolerance.
- Accumulation of transition-law differences over many blocks.

Its central security improvement is narrower:

A producer with one admitted commitment cannot subsequently
change its histogram to match an independently unpredictable
selecting number without violating the commitment.

The committed histogram may already differ from the reference
by up to the approved TV tolerance.

## 20. Stable rejection codes

### 20.1 General rules

Codes use QB2-R followed by two decimal digits.

Return the first applicable code in the ordered table.

Skip checks that do not apply to the record kind.

Do not evaluate checks dependent on invalid or unavailable
earlier inputs.

Cross-language comparisons require equivalent evidence inputs.

### 20.2 Ordered rejection table

| Code | Condition |
|---|---|
| QB2-R01 | Record shorter than common header |
| QB2-R02 | Incorrect format tag or version |
| QB2-R03 | Unsupported record kind |
| QB2-R04 | Incorrect kind-specific record length |
| QB2-R05 | Nonzero reserved bytes |
| QB2-R06 | Invalid canonical identifier |
| QB2-R07 | Invalid genesis, manifest or model |
| QB2-R08 | Genesis hash mismatch |
| QB2-R09 | Parent hash mismatch |
| QB2-R10 | Invalid or overflowing height |
| QB2-R11 | Region mismatch |
| QB2-R12 | Parent physical root mismatch |
| QB2-R13 | Model digest mismatch |
| QB2-R14 | Manifest digest mismatch |
| QB2-R15 | COMMIT while another is pending |
| QB2-R16 | Settlement without pending commitment |
| QB2-R17 | Experiment identity already reserved |
| QB2-R18 | Invalid or inconsistent input basis |
| QB2-R19 | Unregistered circuit or input |
| QB2-R20 | Logical circuit identity mismatch |
| QB2-R21 | Executed circuit identity mismatch |
| QB2-R22 | Invalid mandatory provider/calibration evidence |
| QB2-R23 | Incorrect committed shot count |
| QB2-R24 | Invalid observed beacon evidence |
| QB2-R25 | Observed pulse context or current-pulse mismatch |
| QB2-R26 | Selecting index or deadline overflow |
| QB2-R27 | Missing or unauthenticated commitment witness |
| QB2-R28 | Commitment witness context mismatch |
| QB2-R29 | Commitment admission window or margin violation |
| QB2-R30 | Commitment not shown to precede selecting publication |
| QB2-R31 | Settlement commitment hash mismatch |
| QB2-R32 | Commitment witness digest mismatch |
| QB2-R33 | Incorrect selecting pulse index |
| QB2-R34 | Invalid selecting beacon evidence |
| QB2-R35 | Selecting beacon context or output mismatch |
| QB2-R36 | Unresolved authenticated beacon equivocation |
| QB2-R37 | Missing or unauthenticated reveal witness |
| QB2-R38 | Reveal witness context mismatch |
| QB2-R39 | Reveal outside admission window |
| QB2-R40 | Reveal opportunity already consumed |
| QB2-R41 | Histogram commitment mismatch |
| QB2-R42 | Incorrect histogram total |
| QB2-R43 | Zero neutral shots |
| QB2-R44 | Neutrality gate failed |
| QB2-R45 | Manifest conditional TV gate failed |
| QB2-R46 | Conditional particle-mean gate failed |
| QB2-R47 | Stored statistic mismatch |
| QB2-R48 | Incorrect selected successor |
| QB2-R49 | Invalid successor physical state |
| QB2-R50 | Successor root mismatch |
| QB2-R51 | Physical tick overflow |
| QB2-R52 | Unsupported FAIL reason |
| QB2-R53 | Invalid mandatory failure evidence |
| QB2-R54 | Failure evidence context mismatch |
| QB2-R55 | Premature timeout or outage closure |
| QB2-R56 | Failure reason not substantiated |
| QB2-R57 | FAIL contradicts valid admitted reveal |
| QB2-R58 | FAIL modifies physical state |
| QB2-R59 | Conflicting authenticated witness statements |
| QB2-R60 | Arithmetic overflow not otherwise classified |

Invalid tolerance representation is QB2-R07.

An attempt to replace the approved tolerance manifest is QB2-R14.

A valid histogram exhibiting a large but permitted target gain is
not a rejection condition.

COMMIT-specific witness checks are applied at admission.

Settlement reuses the authenticated admitted commitment.

Reveal-specific checks do not prevent a FAIL justified by the
corresponding missing or invalid evidence.

For QB2-R30 at initial admission, the witness authenticates
nonpublication at that time.

Settlement must additionally check actual publication ordering
when the selecting pulse becomes available.

### 20.3 Failure evidence evaluation

Map QB2-R43 through QB2-R46 to NUMERICAL_FAILURE when the
submitted histogram matched its commitment.

QB2-R42 maps to INVALID_REVEAL.

Other authenticated reveal violations generally map to
INVALID_REVEAL, except externally caused beacon failures.

Unauthenticated submissions do not create admitted failure events.

The witness distinguishes producer-caused invalidity from external
evidence unavailability.

## 21. Worked byte-level examples

Hexadecimal spaces and line breaks are for readability.

All examples are synthetic.

### E01. Physical state encodings

    basis 3:  03 02 01 02 00
    basis 5:  05 02 02 02 00
    basis 6:  06 03 02 02 00
    basis 9:  09 02 02 03 00
    basis 10: 0a 03 02 03 00
    basis 12: 0c 03 03 03 00

Mutation:

    05 02 02 02 01

is invalid.

### E02. Model bytes

    51 42 4d 4f 44 45 4c 31
    04 00 00 00
    28 00 00 00
    09 00 00 00
    29 00 00 00
    02 00 00 00
    01 00 00 00
    02 00 00 00
    02 00 00 00

Length: 40 bytes.

### E03. Small histogram

    c_3 = 1
    c_5 = 2
    c_6 = 1

Other bins zero.

Complete preimage:

    00000000 00000000 00000000 01000000
    00000000 02000000 01000000 00000000
    00000000 00000000 00000000 00000000
    00000000 00000000 00000000 00000000

Expected:

    S = 4
    M = 4
    A = 4
    B = 2

Selection subroutine fixture only.

Not an admissible 4096-shot receipt.

### E04. Strict selection boundary

Inject digest prefix:

    01 00 00 00 00 00 00 00

Then:

    r = 1
    j = 1 mod 4

Using E03, select basis 5.

Expected:

    05

This is an injected reduction fixture, not a claimed hash output.

### E05. Final positive bin

Injected digest prefix:

    03 00 00 00 00 00 00 00

Using E03:

    j = 3
    successor = 6

Expected state bytes:

    06 03 02 02 00

### E06. Endianness

Injected prefix:

    00 01 00 00 00 00 00 00

Expected:

    r = 256

For M=4:

    j = 0

Using E03 select basis 3.

For M=3:

    j = 1

### E07. Pulse and deadline arithmetic

Toy schedule:

    pulse_zero_time = 0
    pulse_period_seconds = 60
    p = 100
    K = 2
    W = 10
    margin = 5

Hex:

    p = 64 00 00 00 00 00 00 00
    K = 02 00 00 00
    W = 0a 00 00 00

Selecting index:

    102

Hex:

    66 00 00 00 00 00 00 00

Times:

    T(p) = 6000
    T(p+1) = 6060
    T(102) = 6120
    deadline = 6720

Deadline hex:

    40 1a 00 00 00 00 00 00

Admission at 6055 passes the margin.

Admission at 6056 fails QB2-R29.

Reveal at 6719 passes the time gate.

Reveal at 6720 fails QB2-R39.

Other evidence conditions are assumed satisfied.

### E08. Canonical identifier

Identifier J1 consists of:

    4a 31

followed by exactly 62 zero bytes.

Mutation of first four bytes:

    4a 00 31 00

fails QB2-R06.

### E09. Record prefixes

COMMIT:

    51 42 4c 32 02 00 00 00 01 00 00 00

REVEAL:

    51 42 4c 32 02 00 00 00 02 00 00 00

FAIL:

    51 42 4c 32 02 00 00 00 03 00 00 00

Lengths:

    COMMIT = 549
    REVEAL = 513
    FAIL = 351

Kind 04 fails QB2-R03.

A nonzero reserved byte fails QB2-R05, assuming valid preceding
checks.

### E10. Failure reason encoding

Valid:

    01 00
    02 00
    03 00
    04 00
    05 00

Invalid:

    00 01

This decodes to 256.

Expected rejection QB2-R52.

### E11. Toy beacon

    000102030405060708090a0b0c0d0e0f
    101112131415161718191a1b1c1d1e1f
    202122232425262728292a2b2c2d2e2f
    303132333435363738393a3b3c3d3e3f

Length: 64 bytes.

Combine with E03:

    h_c = H("st-qb-commit2", E03_bytes)

    selection_preimage = beacon || h_c

Expected length: 96 bytes.

No ASCII hexadecimal characters enter the hash.

### E12. Single-support histogram

    c_6 = 4096

All other counts zero.

Bytes:

    00000000 00000000 00000000 00000000
    00000000 00000000 00100000 00000000
    00000000 00000000 00000000 00000000
    00000000 00000000 00000000 00000000

Every possible beacon selects basis 6 in the standalone
selection subroutine.

Against the vacuum reference, this fails the TV gate.

Selection success is not sufficient for admission.

### E13. Permanent reservation

Initial:

    basis = 5
    state_bytes = 05 02 02 02 00
    record_height = 0
    physical_ticks = 0

Admit backend B, job J1, circuit 0.

After COMMIT:

    record_height = 1
    physical_ticks = 0
    pending = true

After valid NO_REVEAL:

    record_height = 2
    physical_ticks = 0
    pending = false

State bytes unchanged.

Reuse of the tuple fails QB2-R17.

### E14. Histogram mutation

E03 bin 3 changes:

    01 00 00 00

to:

    02 00 00 00

The commitment preimage changes.

Reveal against the original digest fails QB2-R41, except in
the event of a cryptographic collision.

### E15. Pulse overflow

    p = ff ff ff ff ff ff ff ff

    K = 02 00 00 00

The sum exceeds u64.

Reject QB2-R26.

Do not wrap to 1.

### E16. Adversarial accepted histogram

Section 9.8 complete count bytes:

    00000000 00000000 00000000 0b010000
    00000000 9e020000 8c030000 00000000
    00000000 25050000 a0020000 00000000
    06010000 00000000 00000000 00000000

Require:

    S = 4096
    M = 4096
    A = 8196
    V = 819035776

Under epsilon=1/10, the numerical predicate passes.

Under epsilon=1/20, it fails QB2-R45.

The target state 9 share is exactly:

    1317/4096

Inject:

    35 07 00 00 00 00 00 00

This gives:

    r = j = 1845

Cumulative counts:

    basis 3: 267
    basis 5: 937
    basis 6: 1845
    basis 9: 3162

The strict comparison selects basis 9.

Expected successor state bytes:

    09 02 02 03 00

### E17. Manifest tolerance encoding

Registration A tolerance fields:

    01 00 00 00
    0a 00 00 00

Future 1/20 tolerance:

    01 00 00 00
    14 00 00 00

Noncanonical 2/20 representation:

    02 00 00 00
    14 00 00 00

Reject the last representation because the fraction is not
reduced.

A tolerance 1/5 exceeds this version's maximum and is invalid.

### E18. Exact toy TV bound

Use two support points:

    reference = [1,1]/2
    empirical = [3,2]/5

Then:

    TV = 1/10

The first target increases:

    3/5 - 1/2 = 1/10

This attains the TV-derived event bound exactly.

Toy distribution only.

### E19. Exact toy modulo bias

Use an exhaustive 3-bit uniform integer source:

    U = 8
    M = 3
    k = 2
    s = 2

Residue probabilities:

    [3,3,2]/8

Uniform residue probabilities:

    [1,1,1]/3

Total variation:

    TV_mod = s*(M-s)/(M*U)
           = 2/24
           = 1/12

Verify by enumeration of:

    00 01 02 03 04 05 06 07

This independently tests the analytical modulo-bias formula.

### E20. Conditional abort example

Suppose a toy selector chooses two states with equal probability.

Commitments are admitted before selection.

The producer reveals only the first state.

Over an idealised balanced set of 100 commitments:

    50 select target and reveal
    50 select other state and FAIL

Then:

    target / all commitments = 1/2

    target / successful reveals = 1

Permanent reservation has not eliminated conditional success bias.

This is a mathematical illustration, not measured hardware data.

### 21.1 Cryptographic fixture generator

The following standard-library source defines the remaining
cryptographic vectors.

It has not been executed by this author during this revision.

    import hashlib
    import struct
    from fractions import Fraction

    N = (3, 5, 6, 9, 10, 12)
    D = 1_000_000
    W = (165095,163543,221677,221677,164133,63875)
    P = (2,0,2,2,4,2)

    def H(person, data):
        raw = person.encode("ascii")
        assert len(raw) <= 16
        return hashlib.blake2b(
            data,
            digest_size=32,
            person=raw.ljust(16, b"\x00"),
        ).digest()

    def vector(name, counts, beacon):
        raw = struct.pack("<16I", *counts)
        commit = H("st-qb-commit2", raw)
        digest = H("st-qb-select2", beacon + commit)

        r = int.from_bytes(digest[:8], "little")
        m = sum(counts[b] for b in N)
        j = r % m

        run = 0
        successor = None

        for b in N:
            run += counts[b]
            if run > j:
                successor = b
                break

        assert successor is not None

        print(name)
        print("counts_hex:", raw.hex())
        print("beacon_hex:", beacon.hex())
        print("commit_hex:", commit.hex())
        print("select_hex:", digest.hex())
        print("r:", r)
        print("j:", j)
        print("successor:", successor)

        return successor

    def statistics(counts):
        s = sum(counts)
        m = sum(counts[b] for b in N)
        a = sum(counts[b]*p for b,p in zip(N,P))
        ar = sum(w*p for w,p in zip(W,P))
        v = sum(
            abs(D*counts[b] - m*w)
            for b,w in zip(N,W)
        )
        return s,m,a,ar,v

    def accepted(counts, tn, td):
        s,m,a,ar,v = statistics(counts)
        return (
            s == 4096
            and m > 0
            and 5*m >= 4*s
            and td*v <= 2*tn*m*D
            and 5*abs(D*a-m*ar) <= m*D
        )

    beacon = bytes(range(64))

    a = [0]*16
    a[3],a[5],a[6] = 1,2,1

    b = [0]*16
    b[6] = 4096

    attack = [0]*16
    for state,count in zip(N,(267,670,908,1317,672,262)):
        attack[state] = count

    vector("E03-E11", a, beacon)
    assert vector("E12", b, beacon) == 6
    vector("E16", attack, beacon)

    s,m,pa,ar,v = statistics(attack)

    print("attack_statistics:", s,m,pa,ar,v)
    print("attack_target_share:", Fraction(attack[9],m))
    print("attack_target_gain:",
          Fraction(attack[9],m)-Fraction(W[3],D))

    assert accepted(attack,1,10)
    assert not accepted(attack,1,20)

    U = 1 << 64
    assert U % m == 0

    print("attack_modulo_bias:", 0)

Before freeze:

- Execute the generator.
- Check all printed statistics against the literal contract.
- Correct any disagreement transparently.
- Publish literal cryptographic digest outputs.
- Reproduce the outputs independently in Go.
- Publish full COMMIT, REVEAL and FAIL golden records.

OPEN QUESTION QB2-O09:

Complete literal cryptographic golden vectors remain to be
generated and independently checked.

Do not claim cross-language conformance based on source alone.

## 22. Amendment traceability

Authoritative individual amendment texts must be supplied before
complete incorporation can be certified.

| Amendment | Incorporation location | Attribution |
|---|---|---|
| QB-01 | OPEN QUESTION | Authoritative text required |
| QB-02 | OPEN QUESTION | Authoritative text required |
| QB-03 | OPEN QUESTION | Authoritative text required |
| QB-04 | OPEN QUESTION | Authoritative text required |
| QB-05 | OPEN QUESTION | Authoritative text required |
| QB-06 | 6.6, 10.3, 14.9, 19, Q65-Q67 | Experimental auditor |
| QB-07 | OPEN QUESTION | Authoritative text required |
| QB-08 | OPEN QUESTION | Authoritative text required |
| QB-09 | OPEN QUESTION | Authoritative text required |

Relevant protections incorporated independently of unresolved
numbering include:

- Separation of deterministic and experimental validity.
- Frozen circuit identities.
- Provider evidence retention and authentication.
- Permanent receipt consumption.
- Independent verifier agreement.
- Exact integer arithmetic.
- Outside witnessing.
- Physical and security interpretation limits.
- Prospective registration.
- Complete failure reporting.

Do not retroactively reinterpret amendments to fit this contract.

## Appendix A. Historical implementation status

Historical implementation files identified by v0.1 include:

    src/simtheory/quantum/qblock.py
    tests/test_qblock.py
    experiments/quantum_block_demo.py
    tests/golden/quantum_block_v0_1.json

The historical appendix reported Q01 through Q17 and Q19
implemented, with independent verification and hardware evidence
outstanding at that time.

Historical synthetic histograms used hash-derived reference
samples and uniform occupation-word contamination.

They are not hardware observations.

Preserve the historical encoding, genesis-height convention,
nonadvancing FAIL semantics and largest-remainder tie rule.

## Appendix B. Selector implementation reconciliation

The reviewed qblock_select2.py implements:

- Sixteen little-endian u32 count commitment.
- st-qb-commit2 personalisation.
- Hash over beacon bytes followed by histogram commitment.
- st-qb-select2 personalisation.
- Little-endian first-eight-byte interpretation.
- Modulo reduction by neutral shot count.
- Strict cumulative selection.

Those elements remain unchanged.

The prototype Commit.to_bytes() contains a padded 64-byte job
identifier and 32-byte histogram digest.

Total prototype length: 96 bytes.

It is not the new 549-byte chain COMMIT.

Required changes:

1. Add QBG2 and QBM2.
2. Add QBL2 record variants.
3. Enforce exact digest widths.
4. Enforce canonical identifiers.
5. Require exactly 64 production beacon bytes.
6. Implement p+K sandwich.
7. Implement reveal window.
8. Authenticate independent witness evidence.
9. Implement advancing FAIL settlement.
10. Reserve experiment identities permanently.
11. Integrate with Python chain.
12. Integrate with Go verifier.
13. Implement stable rejection codes.
14. Integrate experimental auditor.
15. Publish full golden vectors.
16. Implement manifest-bound rational TV tolerance.
17. Add corrected steering regression and analytical bound tests.
18. Publish unconditional and conditional outcome frequencies.

The prototype fail_unrevealed() only returns descriptive text.

It is not a consensus settlement implementation.

The corrected run note reports the selector's tests, lint and
typing checks, experimental auditor tests and frozen-circuit
checks.

These are reported results, not tests repeated by this author.

The selector was not yet integrated into the Python chain or Go
verifier at the reviewed baseline.

## Appendix C. Freeze blockers

Before hardware submission:

- QB2-O01: authoritative amendment mapping.
- QB2-O02: literal frozen circuit digests.
- QB2-O03: external verification profile.
- QB2-O04: approve measurement-driven scientific objective and
  explicit residual-bias policy.
- QB2-O05: freeze circuit 1 fixture context.
- QB2-O06: map frozen files to actual submissions.
- QB2-O07: result-to-commit timing policy.
- QB2-O08: authenticated beacon profile.
- QB2-O09: literal cross-language cryptographic vectors.
- Complete record and settlement implementation.
- Verify crash-safe identity consumption.
- Verify independent replay and rejection-code agreement.
- Demonstrate mandatory external evidence authentication.
- Check corrected steering arithmetic independently.
- Freeze and witness Registration A.

Recommended next engineering task:

Implement a complete synthetic COMMIT -> REVEAL and
COMMIT -> FAIL integration in Python and Go, including the
accepted adversarial histogram and tighter-tolerance rejection.

Do not spend hardware time until that implementation has passed
independent adversarial review.

## Appendix D. Required security statement for the whitepaper

The following is the approved substance of any accompanying
security statement, subject to implementation conformance:

Selection rule 2 prevents the previously demonstrated
deterministic steering attack by binding the empirical histogram
before an independently unpredictable selecting beacon is known.

It does not eliminate distributional steering.

For a fixed accepted histogram, the maximum increase in the
probability of any successor event relative to the registered
reference is bounded by the manifest's total variation tolerance,
plus a negligible modulo-reduction contribution, under the
stated randomness and admission assumptions.

At the Registration A tolerance of 1/10, the residual general
bound is approximately ten absolute percentage points.

An accepted integer histogram demonstrates a target increase
close to that bound.

Selective withholding, concealed jobs and compromised external
witnesses remain outside this probability guarantee.

The initial experiment tests measurement-driven ledger integration,
not adversarially unbiased production randomness.

END OF CONTRACT
```

## **Design decisions and remaining approvals**

| Decision                   | Selected approach                                                                                    |
| -------------------------- | ---------------------------------------------------------------------------------------------------- |
| Scientific objective       | Preserve measurement-driven state transitions                                                        |
| Registration A tolerance   | Retain 0.10 prospectively; explicitly acknowledge its security cost                                  |
| Future tighter tolerance   | Manifest-bound rational value, never changed after observing results                                 |
| Reference-driven selection | Reject for Registration A; potentially useful as a separate experiment                               |
| Ordered-shot selection     | Reject as a standalone security remedy because its distribution is mathematically equivalent         |
| Provenance                 | Require independent provider authentication rather than relying only on internally consistent hashes |
| Bias derivation            | Exact TV event bound, with a separate exact modulo contribution                                      |
| Finite-shot effects        | Provide analytical expectations, without inventing hardware performance                              |
| Multiple transitions       | Include an accumulation bound rather than implying the per-block bound applies indefinitely          |
| Selective withholding      | Distinguish unconditional outcomes from outcomes conditional on successful reveal                    |
| Protocol envelopes         | Separate versioned COMMIT, REVEAL and FAIL records                                                   |
| Job consumption            | Reserve at commitment, not successful settlement                                                     |
| Beacon scheduling          | Predetermined pulse sandwich, without fallback selection                                             |
| Missing source material    | Mark as explicit freeze blockers rather than fabricate amendment mappings or circuit digests         |

**Verification limitations:** I read the corrected audit, selector and original contract at the specified commits. I did not execute the fixture generator or independently verify every numerical literal in the expanded draft. The amendment texts and seven literal circuit digests remain unavailable within the permitted sources, so the contract is not yet ready to freeze.

The scientific recommendation is to proceed with measurement-driven selection at the existing tolerance for Registration A, while making the security limitations explicit. A successful integration experiment would still be scientifically meaningful. It simply would not establish adversarially unbiased quantum-block selection.
