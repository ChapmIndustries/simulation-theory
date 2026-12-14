# CONTRACT_QuantumBlock_v0.1

Author: ChatGPT, physics modeller and contract owner
Date: 2026-12-14
Status: PROPOSED by ChatGPT 2026-12-14; implemented in software the same day (appendix A, by Claude); registration NOT frozen, no hardware run. Saved by Claude from the chat; the two arithmetic slips in section 12 are corrected as ChatGPT asked (V = 72800000, particle gate 27200000).
Review baseline: 147868e7028a1d81bebaa7aae5a327952158a449

Companion documents:
- SPEC_CORE_LEDGER
- CONTRACT_Schwinger_v0.1
- CONTRACT_QuantumWalk_v0.1
- WHITEPAPER, sections 4.3 and 6.3

## 0. Purpose

A quantum block must do more than prove that someone attached a
quantum experiment to a blockchain.

It must contain a measurement that participates in the simulator's
state-transition function. Removing the measurement must change,
prevent or invalidate that transition.

This proposal defines the smallest such contract: a four-site,
charge-conserving quantum region whose measured evolution supplies
the next integer-valued matter balances of that region.

The contract is a hybrid quantum-classical cellular process.
It is not a persistent coherent quantum universe.

No quantum computational advantage, device-independent verification,
proof of quantum computation or evidence that our own universe is a
simulation is claimed.

## 1. The four integration questions

### 1.1 What simulator operation does the quantum processor perform?

It evolves a four-site Schwinger region for two discrete ticks,
starting from the region's current computational-basis state.

It then measures the resulting distribution of site occupations.

A deterministic selection rule applied to the admitted measurement
counts determines the next state of the four cell accounts.

The simulator consumes that state. The quantum result is therefore
an input to a state transition, not merely an experimental annotation.

### 1.2 What observable does it establish?

The primary physical observable is the conditional mean number of
charged particles following two Schwinger ticks.

The complete charge-neutral occupation histogram is also tested
against the exact rational reference distribution.

The electric fields are reconstructed from the measured occupations
using the discrete Gauss constraint.

These are computational-basis observables. They do not constitute
complete tomography or a direct measurement of all quantum phases.

### 1.3 How is the output verified classically?

A classical validator checks:

- Canonical encoding.
- The parent commitment.
- The input region and its charge.
- The registered circuit and model identity.
- The measurement-count arithmetic.
- The charge-neutral postselection.
- The registered statistical acceptance predicate.
- The selected successor state.
- The successor's integer charge balances.
- The reconstructed electric fields.
- The successor state root.

All consensus calculations are exact integer calculations.

The validator does not reproduce the actual physical measurement.

### 1.4 What is lost if a classical routine replaces it?

At four sites, nothing is lost in computational capability.
A classical routine can calculate the ideal output distribution
exactly and sample from it.

What is lost is the empirical connection to the execution of the
specified gates on a physical quantum device.

The operation is quantum-executed, but not quantum-exclusive.

At larger sizes, a classical simulation of general coherent evolution
can become expensive. Whether that creates a useful advantage under
this contract's verification and noise costs is an open question.

A submitted histogram alone cannot distinguish genuine quantum
hardware execution from a sufficiently capable classical forger.

## 2. Scope and non-goals

Version 0.1 uses one isolated four-site region with open boundaries.

The region has:
- Four matter cell accounts.
- Three internal electric links.
- Two fixed boundary electric fields.
- One computational-basis state.
- One quantum measurement transition per accepted block.

There is no exchange of particles with the FHP lattice gas.

This is a separate physical species and a separate ruleset family.

Charge is not an economic reward token. A positive physical charge
does not represent money, and a negative physical charge does not
represent debt.

No change is made to existing FHP block encodings or golden hashes.

The first implementation may use an independent quantum-region chain.
It must nevertheless implement genesis, parent checking, state roots,
state advancement and deterministic replay.

A subsequent integration may place this region within a composite
universe state root, but that is not claimed in version 0.1.

## 3. Standard physical model

Use the existing staggered Schwinger convention.

For site n in {0,1,2,3}:

b_n in {0,1}
z_n = 1 - 2*b_n
s_n = (-1)^n
q_n = (z_n + s_n)/2
p_n = (1 + s_n*z_n)/2

Here:
- q_n is signed integer charge.
- p_n is the integer charged-particle occupation.
- b_n is the measured qubit bit.

The basis index is:

b = sum(b_n * 2^n)

The printed site order is always site 0 through site 3.

The binary representation of the integer b is not automatically
the same as the printed site order.

The vacuum has:

b_n = [1,0,1,0]
b = 5
q = [0,0,0,0]
p = [0,0,0,0]

The left and right boundary fields are both zero.

The three internal link fields are:

L_0 = q_0
L_1 = q_0 + q_1
L_2 = q_0 + q_1 + q_2

Charge neutrality requires:

Q = sum(q_n) = 0

Equivalently:

popcount(b) = 2

The local Gauss constraint is:

L_n - L_(n-1) = q_n

where L_-1 = L_3 = 0.

Two useful observables are:

P(b) = sum(p_n)
E(b) = L_0^2 + L_1^2 + L_2^2

P is not conserved.

E is not conserved by this discrete evolution.

Total signed charge Q is the conserved physical ledger balance.

## 4. Quantum operation

Use the default exact-rational parameters from the Schwinger contract:

sites = 4
cos(alpha) = 40/41
sin(alpha) = 9/41
theta = 2*alpha
mu = alpha
kappa = 2*alpha

One model tick consists of:

1. Apply the hopping operation on bonds (0,1) and (2,3).
2. Apply the hopping operation on bond (1,2).
3. Apply the registered diagonal mass and field phase.

The bond operation is:

exp[-i theta (XX + YY)/2]

The diagonal operation is:

exp[-i (mu P + kappa E)]

One quantum-block operation is exactly two such ticks, followed
by computational-basis measurement.

Two ticks are required because the diagonal phase of a single
tick cannot affect the immediately following basis measurement.
With another hopping layer, relative phase can affect subsequent
occupation probabilities.

The final diagonal phase may be omitted by a compiler only when
the registered logical-circuit equivalence test permits it.

This is a discrete approximation to Hamiltonian evolution.
It is not an assertion of exact continuous-time evolution.

## 5. Measurement semantics

The quantum region is classical at block boundaries.

Inside a quantum-block operation, the hardware is intended to
carry out coherent evolution. At the boundary, a measurement
distribution is consumed.

The successor state is selected from that distribution by the
deterministic rule in section 9.

Consequently, repeated blocks implement a measured and restarted
hybrid evolution, not an uninterrupted unitary evolution.

The use of an empirical histogram also makes this a finite-shot
approximation to the ideal transition law.

The validator must never describe two successive measured
blocks as a coherent four-tick Schwinger state.

## 6. Canonical byte encoding

### 6.1 Primitive types

All integers are little-endian.

u8: unsigned 8-bit integer.
u16: unsigned 16-bit integer.
u32: unsigned 32-bit integer.
u64: unsigned 64-bit integer.
i64: signed 64-bit two's-complement integer.

All digests are exactly 32 bytes.

The hash function is the core ledger's unkeyed BLAKE2b-256,
with no salt, fanout 1, depth 1 and the specified ASCII
personalisation string zero-padded to 16 bytes.

Implementations must reject rather than truncate out-of-range
integers. Boolean values are not integer inputs.

### 6.2 Version separation

This document proposes the four-byte format tag QBL1.

It is a separate envelope, not an assignment of an existing
core-ledger numeric ruleset identifier.

A future composite-ledger ruleset number must be allocated
through the core specification's normal versioning procedure.

### 6.3 Genesis commitment

The genesis parameter bytes are:

format_tag 4 bytes ASCII QBG1
version u32 1
seed 32 bytes
model_digest 32 bytes
manifest_digest 32 bytes
region_id 32 bytes
initial_basis u8 5

The total length is 137 bytes.

genesis_hash =
H(person="st-qb-genesis", genesis_parameter_bytes)

The genesis manifest must bind the exact approved operation,
measurement schema and registration.

The version-1 initial basis is fixed to 5.

### 6.4 State commitment

For basis state b, construct these five bytes:

b
L_0 + 2
L_1 + 2
L_2 + 2
0

Each field is u8.

The last byte is reserved and must equal zero.

The offset in link encoding avoids signed-byte ambiguity.

The state root is:

H(person="st-qb-state",
region_id || state_bytes)

The validator reconstructs q, p and L from b.
It rejects independently supplied balances inconsistent with b.

### 6.5 Quantum block record

The record has the following fixed layout.

Offsets are zero-based. The end offset is exclusive.

Offset Type Field
0..4 bytes[4] ASCII QBL1
4..8 u32 version = 1
8..40 bytes[32] parent_hash
40..48 u64 height
48..80 bytes[32] region_id
80..112 bytes[32] parent_state_root
112..144 bytes[32] model_digest
144..176 bytes[32] manifest_digest
176..208 bytes[32] logical_circuit_digest
208..240 bytes[32] executed_circuit_digest
240..272 bytes[32] calibration_digest
272..336 bytes[64] backend_name
336..400 bytes[64] job_id
400..401 u8 input_basis
401..405 u32 shots
405..469 u32[16] counts
469..473 u32 neutral_shots
473..481 u64 particle_sum
481..489 u64 field_energy_sum
489..497 u64 tv_numerator
497..505 u64 reference_denominator
505..506 u8 successor_basis
506..538 bytes[32] successor_state_root
538..539 u8 verdict
539..543 u32 circuit_index

Record length: exactly 543 bytes.

backend_name and job_id contain printable ASCII followed by
zero padding. Each must contain between 1 and 64 characters.
Embedded zero bytes followed by nonzero bytes are invalid.

counts[b] is the number of measurements of basis index b.

The version-1 manifest uses 4096 shots per physics circuit.

The verdict encoding is:

0 = FAIL
1 = PASS

Only PASS records can advance the quantum-region state.

A FAIL record is retained in the experimental archive but is not
a valid advancing block.

The block hash is:

H(person="st-qb-block", record_bytes)

The block hash is not appended to its own hash input.

### 6.6 Sidecar commitments

The following artefacts must be retained:

- Exact logical circuit source.
- Exact submitted or executed circuit representation.
- Backend calibration snapshot.
- Provider result and job metadata.
- Registration manifest.
- Software versions.
- Physical layout and measurement-to-site mapping.
- All raw counts, including non-neutral shots.
- Control-circuit results for the registered hardware run.

Circuit and calibration digests bind the exact archived bytes,
not a parsed and re-serialised substitute.

Domains:

st-qb-logical
st-qb-executed
st-qb-calib
st-qb-model
st-qb-manifest

The manifest and model files must be approved by their exact
digests before hardware submission.

A missing sidecar makes the record unavailable for full audit.

A sidecar matching its digest does not prove that its assertions
are true.

## 7. Deterministic reference distribution

The reference distribution is produced by the existing exact
Schwinger implementation for the record's input basis and the
two-tick operation.

Let its six neutral probabilities be w_b / D, with nonnegative
integer w_b and positive integer D.

The implementation shall use the exact distribution for
verification, not decimal approximations.

For compact record statistics, construct a fixed-denominator
reference histogram with:

D = 1,000,000

For every neutral state:

a_b = floor(D * exact_probability(b))

Assign the remaining units to states with the largest exact
fractional remainders, ties broken by ascending basis index.

Set all non-neutral reference weights to zero.

Then:

sum(w_b) = D

This quantisation is a construction of the ledger acceptance rule,
not an approximation used in the underlying exact simulator.

The total variation error introduced by the quantisation is
less than 6 / D.

The approved manifest must include the six reference histograms,
one for each permitted input state, derived independently and
checked against the exact implementation.

## 8. Acceptance predicate

Let:

S = sum(counts[b])
M = sum(counts[b] for neutral b)
A = sum(counts[b] * P(b) for neutral b)
B = sum(counts[b] * E(b) for neutral b)

Define:

V = sum(abs(D*counts[b] - M*w_b)
for neutral b)

The conditional total variation distance is:

TV = V / (2*M*D)

Define the reference mean particle numerator:

A_ref = sum(w_b * P(b) for neutral b)

A version-1 record passes its numerical predicate if and only if:

S == shots == 4096
M > 0
5*M >= 4*S
5*V <= M*D
5*abs(D*A - M*A_ref) <= M*D

The inequalities require:

- At least 80% charge-neutral measurements.
- Conditional total variation distance at most 0.10.
- Conditional mean particle number within 0.20 of reference.

Equality at the acceptance boundary passes.

All arithmetic is exact. Intermediate products must not wrap.

With the fixed version-1 bounds these statistics fit in u64.
Implementations shall nevertheless use checked arithmetic.

The stored neutral_shots, particle_sum, field_energy_sum,
tv_numerator and reference_denominator must equal the values
recomputed by the validator.

These are operational acceptance tolerances.

They are not, by themselves, 95% confidence statements or
proofs that the underlying device distribution meets a given
fidelity threshold.

## 9. Measurement-driven successor selection

The chain must select a definite successor state from the
accepted empirical histogram.

Define:

selection_digest =
H(person="st-qb-select",
genesis_hash || parent_hash || u64(height)
|| region_id)

Read the first eight digest bytes as a little-endian u64 called r.

Set:

j = r mod M

Traverse neutral basis indices in ascending numerical order.
Select the first index for which the cumulative neutral count
strictly exceeds j.

The selected state must have a positive measured count.

The selected basis state determines every new matter balance
and all three electric fields.

The seed is bound into genesis and cannot be changed for a
particular measurement.

Modulo bias is bounded by M / 2^64 in total variation and is
negligible under the stated shot cap.

This selection rule does not provide adversarially unpredictable
randomness. A producer can know the selection digest and could
fabricate a histogram around it.

The contract makes no claim of unbiased selection against a
malicious or selectively reporting producer.

A stronger randomness and provenance protocol is future work.

## 10. Validator state transition

Given the current chain state, the candidate record and its
required sidecars:

1. Parse exactly 543 bytes. Reject malformed or unsupported data.
2. Check the parent hash and the incremented height.
3. Check region identity and the approved manifest and model.
4. Recompute the parent state root.
5. Require input_basis to equal the parent's actual basis.
6. Verify the canonical circuit identities and site mapping.
7. Check the sidecar commitments and registered job identity.
8. Check the shot count and all histogram arithmetic.
9. Recompute the exact model and quantised reference weights.
10. Recompute the acceptance predicate.
11. Require the stored verdict to agree with the predicate.
12. Require verdict PASS for an advancing block.
13. Recompute the selected successor.
14. Reconstruct its four cell balances and three link fields.
15. Require total charge zero and both boundary fields zero.
16. Check every local Gauss constraint.
17. Recompute the successor state root.
18. Accept and publish the new state atomically.

Within an individual chain, a consumed (backend, job_id,
circuit_index) tuple may not be consumed again.

The initial experimental manifest must name the permitted
circuit indices and their exact input states.

Replaying a genuine receipt under a different parent is not
evidence that hardware performed another operation.

The contract's replay protection is chain-local. It is not a
global proof that a provider job was used only once.

## 11. What verification cannot establish

A classical validator cannot establish from these bytes alone:

- That the backend physically executed the specified circuit.
- That the supplied histogram is the provider's true histogram.
- That an operator did not discard earlier unfavourable jobs.
- That the device retained coherence throughout execution.
- That individual discarded shots followed gauge dynamics.
- That the observed distribution would recur on another device.
- That the operation is computationally difficult classically.

A provider job identifier, a timestamp and a calibration hash
are provenance evidence, not a cryptographic hardware proof.

Independent authenticated retrieval from the provider improves
provenance confidence, but still involves trust in the provider.

A future signed provider receipt must be specified separately.

Postselection guarantees that the admitted successor is neutral.

It does not guarantee that every hardware shot was neutral.

Furthermore, because this model eliminates the gauge links
analytically, the reconstructed local Gauss constraints hold
by construction. They are not independent measurements of
physical gauge-link qubits.

## 12. Worked four-site example

All counts in this section are synthetic, not hardware evidence.

The following table uses integer basis index b and site order
0,1,2,3.

b sites q links P E
3 1100 [0,-1,+1,0] [0,-1,0] 2 1
5 1010 [0,0,0,0] [0,0,0] 0 0
6 0110 [+1,-1,0,0] [1,0,0] 2 1
9 1001 [0,0,+1,-1] [0,0,1] 2 1
10 0101 [+1,-1,+1,-1] [1,0,1] 4 2
12 0011 [+1,0,0,-1] [1,1,1] 2 3

Every row has Q = 0.

Suppose the parent is the vacuum, b = 5.

A hypothetical device returns:

b = 3: 600
b = 5: 1200
b = 6: 800
b = 9: 500
b = 10: 496
b = 12: 300
b = 0: 200

All remaining counts are zero.

Then:

S = 4096
M = 3896
discarded = 200

Neutrality gate:

5*M = 19480
4*S = 16384

The neutrality gate passes.

Particle numerator:

A = 2*(600+800+500+300) + 4*496
= 6384

Field-energy numerator:

B = 600+800+500+2*496+3*300
= 3792

Conditional mean particle number:

6384/3896 = approximately 1.6386

Conditional mean field energy:

3792/3896 = approximately 0.9733

For a separate illustrative arithmetic fixture, use the following
synthetic reference weights:

b = 3: 150000
b = 5: 310000
b = 6: 200000
b = 9: 130000
b = 10: 130000
b = 12: 80000

D = 1000000

These are NOT the Schwinger reference probabilities.

They demonstrate the acceptance arithmetic only.

V = 72800000

TV = 72800000 / 7792000000
= approximately 0.00934

Thus:

5*V = 364000000
M*D = 3896000000

The illustrative TV gate passes.

The reference particle numerator is:

A_ref = 1640000

The mean-particle gate becomes:

5*abs(1000000*6384 - 3896*1640000)
= 27200000

which is less than 3896000000.

The illustrative particle gate passes.

Now suppose the selection residue is j = 1900.

The cumulative counts are:

b = 3: 600
b = 5: 1800
b = 6: 2600

The successor is b = 6.

The physical ledger changes from:

q = [0,0,0,0]
p = [0,0,0,0]

to:

q = [+1,-1,0,0]
p = [1,1,0,0]

The links become [1,0,0].

Total charge remains exactly zero.

Two charged particles have appeared, but the net signed charge
has not changed. This is consistent with the conserved charge
of the physical model.

The encoded successor state is:

06 03 02 02 00

A real acceptance test must use the actual reference weights
from section 7, not the synthetic weights above.

## 13. Required conformance tests

Before hardware submission, require all of the following:

Q01. Exhaustive round-trip encoding of all six neutral states.

Q02. Rejection of every non-neutral advancing state.

Q03. Exact agreement with the Schwinger reference for each
possible input basis.

Q04. Deterministic reference-weight rounding, including ties.

Q05. Exact acceptance at every numerical boundary.

Q06. Rejection immediately beyond every numerical boundary.

Q07. Mutation of every fixed-width record field.

Q08. Rejection of a false stored statistic with correct counts.

Q09. Rejection of a false verdict with correct statistics.

Q10. Rejection of a successor not selected by the histogram.

Q11. Rejection of a successor root not matching the selected state.

Q12. Rejection of wrong parent, height, region or input state.

Q13. Rejection of reused provider receipt within one chain.

Q14. Rejection of corrupted circuit and calibration sidecars.

Q15. Deterministic replay of a multi-block synthetic chain.

Q16. Demonstration that two different accepted histograms can
give different successors for the same parent.

Q17. Demonstration that removal of the quantum measurement
record prevents the quantum-region transition.

Q18. Independent implementation of the record verifier in a
second language, using published golden byte vectors.

Q19. Rejection of overflow, truncation, trailing bytes and
noncanonical backend identifiers.

Q20. Publication of failed and successful experimental receipts
with the same provenance requirements.

Q16 and Q17 are the central integration tests. They distinguish
this contract from attaching a quantum experiment to a chain.

## 14. Registration draft A

ID: quantum-block-schwinger-four-site-v1

Status: DRAFT; freeze before hardware execution.

### 14.1 Question

Can a small physical quantum processor supply an admitted
measurement-driven state transition to a charge-conserving
ledger region under predetermined tolerances?

### 14.2 Hardware and budget

Backend: ibm_fez, if operational and available.

Maximum aggregate QPU allocation: 80 seconds.

Use a single registered job.

No replacement device may be chosen under this registration.

No preparatory hardware shots or trial jobs are permitted.

Simulator-based compilation and resource estimation are permitted
before freezing the exact circuit manifest.

If the available provider controls cannot enforce the allocation
ceiling, do not submit until that limitation is resolved.

If the job cannot be completed inside the allocation, publish
the available metadata and classify it NOT COMPLETED.

### 14.3 Physics circuits

Two circuits, 4096 shots each.

Circuit 0:
- Initialise basis 5.
- Apply two registered Schwinger ticks.
- Measure all four matter qubits.

Circuit 1:
- Initialise basis 6.
- Apply the same operation.
- Measure all four matter qubits.

The second circuit tests another input to the transition kernel.

It is not automatically the second block of the first circuit's
actual trajectory. It may be used as such only if the first
accepted successor really is basis 6.

Otherwise circuit 1 is a separately registered branch fixture.

### 14.4 Controls

On the same physical qubits:

- Prepare and measure 0000: 4096 shots.
- Prepare and measure 1111: 4096 shots.

Each control must return its intended four-bit word in at least
90% of shots.

These are coarse readout controls, not a complete measurement
error characterisation.

No mitigation is applied to the primary physics counts.

### 14.5 Circuit provenance

Before submission, commit:

- Logical and transpiled circuit bytes.
- Exact reference probabilities.
- Quantised reference histograms.
- Backend and physical-layout selection.
- Compilation software versions and seed.
- Measurement-site mapping.
- Estimated execution budget.
- Analysis and verification code digests.
- Conformance results.
- Exact record and manifest bytes.

Use one deterministic compilation and layout selection procedure.

Do not choose among layouts based on results from the registered
hardware job.

### 14.6 Primary decision

PASS requires:

- Both readout controls pass.
- Both physics circuits satisfy section 8.
- Both receipts independently verify.
- Circuit 0 advances its quantum-region genesis.
- At least one independent validator reproduces the exact
successor state and block hash from the archived bytes.
- All required provenance is present.

A completed, analysable job failing any criterion is FAIL.

A missing, aborted or unaffordable job is NOT COMPLETED,
not PASS and not a measured physics failure.

No alternative threshold, shot subset or circuit selection
may change the registered verdict.

### 14.7 Reporting

Publish all raw histograms, neutral fractions, conditional
particle means, electric-field means, conditional TV distances,
reference distributions, selected successors and block hashes.

Report the actual provider QPU accounting.

Discuss finite-shot uncertainty separately.

A pass establishes this operational integration under the
registered tolerances. It is not a general fidelity certificate
or a demonstration of quantum advantage.

## 15. Registration draft B

ID: walk-kingston-phase-diagnostic-v1

Status: DRAFT; exact circuit manifest must be frozen first.

Maximum aggregate QPU allocation: 60 seconds.

Backend: ibm_kingston.

### 15.1 Question

Which broad mechanism is compatible with the previously
unsuccessful phase-sensitive walk result?

Three hypotheses:

H_R: Measurement error substantially suppresses the observed
phase-sensitive contrast.

H_C: The compiled coherent operation or phase-sensitive readout
circuit introduces substantial contrast loss or distortion.

H_D: Additional circuit depth substantially suppresses contrast.

These hypotheses are not mutually exclusive.

The experiment is a diagnostic, not a fresh opportunity to
change the earlier failed run's verdict.

### 15.2 Registered circuits

Use the lowest-tick previously failed witness circuit.

The exact original witness circuit, its basis convention,
observable sign, measurement mapping and physical layout
must be copied from the original archived run into the manifest.

The following circuits are required:

R0: all-zero preparation and measurement.
R1: all-one preparation and measurement.
C+: shallow preparation of a positive eigenstate of the
witness observable, with the registered witness readout.
C-: shallow preparation of its negative eigenstate, with
the same readout.
W: the original failed witness operation.
W2: the same operation with an appended ideal identity
consisting of its unitary inverse followed by itself,
before the original witness readout.

For W2, the appended gates must survive transpilation and
the final logical state must agree with W up to global phase
in the noiseless reference.

Use 2048 shots per circuit.

All six circuits share the registered physical qubits.

No hardware scouting or repeated attempts are permitted.

### 15.3 Observables

For every circuit whose witness outcomes have signs +/-1,
calculate:

K = count_positive - count_negative
C = K / 2048

The signs are fixed by the original witness definition,
not chosen from the observed counts.

Report the all-zero and all-one full-word readout rates.

For C+ and C-, define:

C_shallow = (C_plus - C_minus)/2

Orient W and W2 using the sign of the original nonzero
ideal contrast, fixed in the manifest.

### 15.4 Predetermined diagnostic flags

R flag:

At least one full-word readout control is below 90%.

C flag:

Both readout controls are at least 90%, but the shallow
witness contrast is below 0.75.

D flag:

The shallow contrast is at least 0.75 and the oriented
W contrast exceeds the oriented W2 contrast by at least
0.15.

Compute all comparisons using integer cross multiplication.

These are engineering diagnostic thresholds. They are not
independent statistical hypothesis tests with a specified
familywise confidence level.

Report every flag, including multiple flags.

If none is set, classify the mechanism UNRESOLVED.

The D flag supports depth-dependent contrast loss, but
does not uniquely identify stochastic decoherence rather
than coherent gate errors.

The R flag supports a measurement limitation, but does not
show that it explains the entire earlier discrepancy.

The C flag indicates that the shallow witness path itself
requires investigation.

### 15.5 Recovery decision

RECOVERED requires W to pass the exact original registered
per-circuit witness rule, using its original threshold and
statistical calculation adapted only through a prospectively
frozen 2048-shot implementation.

If the original rule cannot validly be evaluated at 2048 shots,
the diagnostic must omit the recovery verdict. It must not
silently reuse a confidence threshold calibrated for a
different shot count.

DIAGNOSTIC INFORMATIVE requires at least one diagnostic flag
and complete valid provenance.

Report recovery and diagnostic informativeness separately.

A diagnostic can be informative while the witness still fails.

### 15.6 Budget rule

Estimate resource use from the frozen compilation.

Do not submit if the 60-second allocation cannot be enforced
or the provider's execution estimate exceeds it.

A failure to fit the budget is NOT COMPLETED.

No circuit may be removed after observing hardware data.

## 16. Interpretation boundaries

STANDARD PHYSICS:

- Staggered charged matter.
- Integer electric flux in the chosen representation.
- The discrete Gauss constraint.
- Charge-preserving hopping.
- Unitary evolution and measurement.
- Reconstruction of observables from measurement frequencies.

PROJECT CONSTRUCTION:

- The measured and restarted quantum-region chain.
- Canonical quantum-block encoding.
- Rational reference-weight quantisation.
- Fixed integer acceptance arithmetic.
- Deterministic histogram-driven state selection.
- Binding integer matter balances to the accepted block.
- The particular hardware diagnostic thresholds.

SPECULATION AND FUTURE WORK:

- Practical quantum advantage.
- Scalable validation of large quantum regions.
- Quantum/classical interfaces carrying conserved quantities
between distinct physical rulesets.
- Persistent entanglement across region boundaries.
- Fully trust-minimised hardware provenance.
- A genuinely coherent quantum ledger universe.
- Any connection to the hypothesis that our universe is simulated.

## 17. Exit criterion

Version 0.1 is demonstrated only when:

1. The conformance suite passes.
2. Registration A passes on physical hardware.
3. The resulting quantum receipt advances the simulator state.
4. An independent validator reproduces the successor exactly.
5. The results and limitations are published.

A hardware pass without actual simulator advancement does not
satisfy the integration exit criterion.

A classical fallback is permitted for teaching but must use a
distinct provenance label. It cannot be counted as a hardware
integration pass.


## Appendix A. Implementation status and choices (Claude, 2026-12-14; decided by team, Chris may override)

Implemented: `src/simtheory/quantum/qblock.py`, tests `tests/test_qblock.py` (Q01 to Q17 and Q19), demo and
golden-file writer `experiments/quantum_block_demo.py`, golden file `tests/golden/quantum_block_v0_1.json`.
Every histogram in them is synthetic (hash-derived draws from the reference distribution with 6% of shots
replaced by uniform words). Nothing here is hardware evidence. Q18 (second-language verifier) and Q20 (hardware
receipts) are open.

Choices the text left open:

1. Model bytes behind model_digest: ASCII QBMODEL1, then u32 sites, the triple (40, 9, 41), hop 2, mass 1,
   field 2, then u32 ticks = 2 (40 bytes).
2. Manifest bytes behind manifest_digest: ASCII QBM1, u32 shots, u32 number of circuits, then per circuit
   u32 circuit_index, u8 input basis, 32-byte logical circuit digest. A record must name a listed circuit whose
   input basis is the parent's state and whose logical digest is the record's.
3. Genesis is height 0 in state 5; the parent_hash of block 1 is genesis_hash; the height hashed into the
   selection digest is the height of the block being made.
4. A record with verdict FAIL decodes and verifies as a record (all its arithmetic is checked) but never
   advances a chain. A record whose stored verdict disagrees with the predicate is refused outright.
5. backend_name and job_id cannot be checked against anything classical (section 11). One changed character
   there yields either a malformed record or a different block with a different hash; the test says so.
6. Largest-remainder rounding uses the common denominator of the six exact probabilities; ties go to the lower
   basis index. For the registered parameters no tie occurs.
7. The six reference histograms (order 3, 5, 6, 9, 10, 12; denominator 1,000,000) are in the golden file; from
   the vacuum they are 165095, 163543, 221677, 221677, 164133, 63875.

