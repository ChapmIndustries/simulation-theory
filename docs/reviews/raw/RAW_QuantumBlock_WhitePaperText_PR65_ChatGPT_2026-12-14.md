# **Simulation Theory — PR 65: Quantum Block Review, Contract v0.2 and White Paper**

**Review target:** `ce8ca8640e7344f99562fd72753680b128617d18`

I will deliver the review in this chat for Claude to archive in Google Drive; I have not written anything to Drive.

The central scientific distinction for this review is between three independently assessable achievements:

- **Experimental quantum physics:** registered predictions tested against quantum hardware, including negative results.
- **Quantum ledger integration:** a deterministic, independently replayable state transition incorporating quantum measurement records.
- **Quantum provenance:** evidence that the supplied measurements originated from the claimed quantum device, rather than being manufactured by a classical producer.

Implementing the second is a substantial engineering milestone. It does not, by itself, establish the third. Registration A must preserve that distinction, and the white paper must explain it without diminishing the actual achievement.

## **Deliverable 1 — Conformance review and contract v0.2**

### **1.1 Executive decision**

## **Quantum block software implementation**

Demonstrated

Measurement-driven state advancement

Deterministic replay

Exact integer conservation checks

Independent implementation

Pending

Hardware-driven state advancement

Pending

Adversarially secure randomness

Not established

**Disposition: accept the software architecture; conditionally accept the implementation; do not authorize hardware submission yet.**

The implementation satisfies the fundamental architectural requirement I imposed in the previous review: the histogram is now an input to the simulator's state-transition function.

The synthetic experiment reports a chain of six advancing blocks, with the same initial parent admitting histograms capable of selecting all six neutral states. It also demonstrates rejection of forged records and retention of an unsuccessful measurement without advancing the chain.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

raw\.githubusercontent.com+1



That is materially different from the previous system, in which quantum experiments were recorded alongside the simulation.

However, there are several differences between validating an internally consistent measurement record, validating compliance with a registered experiment, and authenticating its origin. The current implementation primarily accomplishes the first.

**Principal sources:**

- [Quantum block implementation](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/src/simtheory/quantum/qblock.py?utm_source=chatgpt.com)
- [Conformance tests](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/tests/test_qblock.py?utm_source=chatgpt.com)
- [Original contract](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/docs/contracts/CONTRACT_QuantumBlock_v0.1.md?utm_source=chatgpt.com)
- [Synthetic experiment and checkpoint run note](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/runs/2026-12-14_quantum_block_and_checkpoints.md?utm_source=chatgpt.com)

This is a static source review. I have not executed the test suite or independently regenerated its golden vectors.

### **1.2 Contract conformance matrix**

Line references below use the zero-based source numbering returned by the repository reader. `QB` denotes `src/simtheory/quantum/qblock.py`; `T` denotes `tests/test_qblock.py`.

A finding of **Conforms** means the inspected implementation follows the clause. It does not mean I independently executed the relevant test.

| Contract clause                 | Status             | Evidence and qualification                                                                                                                                         |
| ------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 6.1 Integer encoding            | Deviates           | QB 178–190. Python's struct encoder accepts Boolean integer inputs and can pad or truncate fixed-length byte fields. Explicit type and length checks are required. |
| 6.2 Separate version envelope   | Conforms           | QB 182–197. Separate QBL1 tag and version.                                                                                                                         |
| 6.3 Genesis commitment          | Conforms           | QB 124–139, 263–269. Correct layout and initial state. Manifest approval is external to the chain.                                                                 |
| 6.4 State commitment            | Conforms           | QB 53–70. Neutrality, local Gauss constraints, link encoding and region-bound root.                                                                                |
| 6.5 Record layout               | Conforms           | QB 37–38, 153–204. Correct wire layout; encoder strictness remains subject to 6.1.                                                                                 |
| 6.5 Identifier syntax           | Conforms           | QB 141–151. Canonical printable ASCII and padding.                                                                                                                 |
| 6.5 Verdict handling            | Conforms           | QB 314–330. Failed measurement cannot advance state.                                                                                                               |
| 6.6 Logical circuit commitment  | Conforms           | QB 298–305. Logical digest checked against the manifest and sidecar.                                                                                               |
| 6.6 Executed circuit commitment | Deviates           | QB 303–305. The submitted bytes match the record's digest, but that digest is not checked against the frozen experiment manifest.                                  |
| 6.6 Calibration commitment      | Conforms           | QB 303–305, as a byte-integrity check only.                                                                                                                        |
| 6.6 Complete provenance archive | Untested           | QB 247–250 represents only three sidecars. Complete hardware provenance must be audited separately.                                                                |
| 7 Exact reference distribution  | Conforms           | QB 72–78. Uses the existing rational Schwinger model.                                                                                                              |
| 7 Reference quantisation        | Conforms           | QB 79–97. Common denominator, exact remainder ordering and deterministic tie break.                                                                                |
| 8 Histogram arithmetic          | Conforms           | QB 215–229. All principal statistics recomputed from counts.                                                                                                       |
| 8 Neutrality gate               | Conforms           | QB 227. Correct inclusive integer inequality.                                                                                                                      |
| 8 Total variation gate          | Conforms           | QB 223, 227. Correct integer predicate.                                                                                                                            |
| 8 Particle-number gate          | Conforms           | QB 224, 228. Correct integer predicate.                                                                                                                            |
| 8 Overflow rejection            | Conforms           | QB 216–226. Integer statistics are checked, subject to stricter encoder validation.                                                                                |
| 9 Selection digest              | Conforms           | QB 231–238. Correct domain, ordering and height.                                                                                                                   |
| 9 Histogram selection           | Conforms           | QB 239–244. Correct cumulative-count rule.                                                                                                                         |
| 9 Adversarial unpredictability  | Not claimed        | The implementation retains the explicitly disclosed steering weakness.                                                                                             |
| 10 State transition             | Partially conforms | See individual validation steps below.                                                                                                                             |
| 13 Conformance suite            | Deviates           | Q18 and Q20 remain open; several existing tests require strengthening.                                                                                             |

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

raw\.githubusercontent.com+4

#### **Section 10: individual validator steps**

| Step                                    | Status                   | Implementation lines                                                              |
| --------------------------------------- | ------------------------ | --------------------------------------------------------------------------------- |
| 1. Parse canonical record               | Conforms                 | QB 192–202, 286                                                                   |
| 2. Parent and height                    | Conforms                 | QB 288–289                                                                        |
| 3. Region, manifest, model              | Conforms                 | QB 290–293                                                                        |
| 4. Parent state root                    | Conforms                 | QB 294–295                                                                        |
| 5. Parent basis                         | Conforms                 | QB 296–297                                                                        |
| 6. Registered circuits and site mapping | Deviates                 | QB 298–305; only logical identity is independently registered                     |
| 7. Sidecars and registered job identity | Deviates                 | QB 301–307; checks three hashes and label reuse, not actual provider job identity |
| 8. Shots and histogram arithmetic       | Conforms                 | QB 308–313                                                                        |
| 9. Reference weights                    | Conforms                 | QB 310, 72–97                                                                     |
| 10. Acceptance predicate                | Conforms                 | QB 215–229, 310                                                                   |
| 11. Stored verdict                      | Conforms                 | QB 314–315                                                                        |
| 12. Require PASS to advance             | Conforms                 | QB 324–326                                                                        |
| 13. Recompute successor                 | Conforms                 | QB 316–318                                                                        |
| 14. Reconstruct balances and fields     | Conforms                 | QB 53–70                                                                          |
| 15. Neutrality and boundary conditions  | Conforms                 | QB 65–66                                                                          |
| 16. Local Gauss constraints             | Conforms                 | QB 65–66                                                                          |
| 17. Successor root                      | Conforms                 | QB 319–320                                                                        |
| 18. Atomic state advancement            | Conforms at object level | QB 322–330; durable publication is not demonstrated                               |
| Chain-local receipt reuse               | Conforms literally       | QB 306–307, 330; changing an unauthenticated label can evade the protection       |

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

raw\.githubusercontent.com+2

### **1.3 Required tests Q01–Q20**

| Test | Status                         | Lines              | Assessment                                                                                       |
| ---- | ------------------------------ | ------------------ | ------------------------------------------------------------------------------------------------ |
| Q01  | Conforms                       | T 39–49            | Exhaustive neutral-state encoding and physical table.                                            |
| Q02  | Conforms                       | T 51–56            | Rejects non-neutral states and reference inputs.                                                 |
| Q03  | Conforms                       | T 58–72            | Compares all neutral inputs against the rational model.                                          |
| Q04  | Deviates                       | T 65–72            | Remainder ordering checked; actual equal-remainder cutoff fixture missing.                       |
| Q05  | Conforms in inspected cases    | T 74–95            | Inclusive acceptance boundaries exercised.                                                       |
| Q06  | Conforms in inspected cases    | T 89–102           | Beyond-boundary and incorrect-shot cases exercised.                                              |
| Q07  | Conforms with qualification    | T 104–121          | Single-bit mutation across record bytes, explicitly exempting valid alternative provider labels. |
| Q08  | Conforms                       | T 125–127          | Incorrect stored statistics rejected.                                                            |
| Q09  | Conforms                       | T 128–129, 140–146 | Invalid verdict and dishonest relabelling rejected.                                              |
| Q10  | Conforms                       | T 130–131          | Alternative successor rejected even with matching alternative root.                              |
| Q11  | Conforms                       | T 132              | Incorrect successor root rejected.                                                               |
| Q12  | Conforms                       | T 133–138          | Parent, height, region, input and registration mutations.                                        |
| Q13  | Conforms narrowly              | T 148–163          | Exact receipt tuple cannot be consumed twice.                                                    |
| Q14  | Conforms narrowly              | T 164–168          | Missing and corrupted three-sidecar inputs rejected.                                             |
| Q15  | Conforms                       | T 170–187          | Synthetic replay, omitted and reordered blocks, rejected golden cases.                           |
| Q16  | Conforms                       | T 189–197          | Different accepted histograms select different successors.                                       |
| Q17  | Conforms at validator boundary | T 199–206          | Missing or malformed records cannot advance through the validator.                               |
| Q18  | Untested                       | T 0–1              | Independent second-language verifier not supplied.                                               |
| Q19  | Deviates                       | T 208–227          | Useful malformed-input tests; missing explicit Boolean and fixed-width digest encoder tests.     |
| Q20  | Untested                       | T 0–1              | No hardware run or hardware provenance archive.                                                  |

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

raw\.githubusercontent.com+4

Q20 is inherently a post-execution reporting requirement. Its original placement in a list of requirements to complete *before* hardware submission is a defect in my own contract. Version 0.2 corrects that sequencing.

### **1.4 Formal findings**

#### **P1-QB65-01 — Self-consistent sidecar substitution**

**Location:** QB 298–305.

A producer can substitute different executed-circuit bytes, recompute their digest, and put that digest into a new record. The validator checks that the bytes and digest agree, but it does not establish that this is the executed circuit authorized by the experiment.

This is not a hash collision. It is a missing comparison against an independent commitment.

The same distinction applies to physical-qubit layout, measurement mapping and calibration provenance.

**Required resolution:** a frozen experiment auditor must compare the submitted circuit and mapping against their preregistered values. The generic QBL1 decoder need not become an IBM-specific circuit parser.

#### **P1-QB65-02 — Circuit 1 cannot unconditionally advance the proposed branch**

**Location:** Contract 14.3; QB 125–136, 264–269, 296–300.

Registration A requires a circuit initialized in basis 6. However, version-1 genesis always initializes basis 5.

If circuit 0 fails, or passes but selects a basis other than 6, circuit 1 cannot be verified as an advancing block of that actual chain.

Changing the initial state of a QBG1 genesis to make the second receipt pass would violate the contract.

**Required resolution:** circuit 1 is always an independently evaluated transition-kernel fixture. It becomes an advancing block only if the genuine accepted parent is in basis 6. Registration success must not require an accidental first-block outcome.

#### **P1-QB65-03 — Independent verifier missing**

**Location:** Contract 13/Q18 and 14.6.

This is a known open requirement, not a newly discovered implementation regression.

The second implementation must independently parse the bytes, reconstruct the model, reproduce the acceptance arithmetic and calculate the same successor and state root.

Calling the Python implementation from another language does not satisfy Q18.

#### **P2-QB65-01 — Encoder permits implicit coercion**

**Location:** QB 178–190.

The binary decoder benefits from fixed-width fields. The object-to-wire encoder is less strict.

Python's `struct.pack` does not enforce the contract's semantic prohibition on Boolean integers. Its fixed-width byte fields may also silently pad or truncate input.

**Required tests:** every integer field must reject Boolean input; every digest field must reject lengths other than 32 bytes; equivalent restrictions must apply to model, genesis and manifest inputs.

#### **P2-QB65-02 — Provider receipt labels are not unique evidence**

**Location:** QB 306–307, 330.

The chain records consumed identifiers. It does not authenticate those identifiers.

A producer who reuses the same histogram with a different valid job label can produce a new candidate. The current contract must not describe that protection as genuine hardware-receipt uniqueness.

For Registration A, the external auditor must bind the labels and counts to the one recorded provider submission.

#### **P2-QB65-03 — Tie-breaking test is incomplete**

**Location:** T 65–72.

The implementation appears to implement the correct tie break, but the test checks relative remainder ordering rather than a deliberately constructed equal-remainder boundary.

A small fixture with six rational probabilities whose quantisation leaves a tie at the allocation cutoff must demonstrate that the lower basis receives the remaining unit.

#### **P2-QB65-04 — Q17 overstates Python object immutability**

**Location:** T 204–206; QB 253–269.

A frozen dataclass prevents ordinary assignment. It does not prevent a caller from constructing a different `Chain` instance or using `dataclasses.replace`.

The tested security property is that **the canonical validation interface cannot produce an accepted advancing state without an admitted record**.

It is not that Python makes arbitrary alternative objects impossible to construct.

This is a wording and trust-boundary correction, not a reason to abandon the architecture.

### **1.5 Appendix A: disposition of all seven implementation choices**

| Choice                          | Decision                  | Reason                                                                                                                  |
| ------------------------------- | ------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| A1. Model byte layout           | Accept                    | Compact and deterministic; the contract must identify the precise underlying operation as well as its parameters.       |
| A2. Manifest byte layout        | Accept with restrictions  | Suitable for a transition-kernel manifest. Insufficient alone as a complete experimental manifest.                      |
| A3. Genesis height and parent   | Accept                    | Natural, deterministic and free of circular dependencies.                                                               |
| A4. Verifiable FAIL records     | Accept                    | Separates unsuccessful measurements from malformed or dishonest records. Requires explicit zero-neutral-shot semantics. |
| A5. Provider-label treatment    | Accept with clarification | Appropriate for unauthenticated metadata. Must not imply origin authentication or global uniqueness.                    |
| A6. Largest-remainder algorithm | Accept                    | Correct arithmetic and deterministic ordering; direct tie test still required.                                          |
| A7. Published reference vectors | Accept provisionally      | Correct evidence format and useful for interoperability. Independent regeneration remains necessary.                    |

The vacuum reference vector specified in Appendix A is:

| Basis     | Weight      |
| --------- | ----------- |
| 3         | 165095      |
| 5         | 163543      |
| 6         | 221677      |
| 9         | 221677      |
| 10        | 164133      |
| 12        | 63875       |
| **Total** | **1000000** |

The weights sum correctly and exhibit the stated equality of the weights for basis states 6 and 9. That checks elementary internal consistency, not an independent reconstruction of the quantum dynamics.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

raw\.githubusercontent.com



### **1.6 CONTRACT_QuantumBlock_v0.2 — normative amendments**

The following amendments preserve the existing QBL1 wire format and the existing valid golden vectors. Version 0.2 is a revision of the specification, not a new binary protocol version.

My design decision is to preserve the deterministic selection rule for this experiment and explicitly limit its security claims. A commit-then-beacon protocol would be worthwhile for adversarial deployment, but it would introduce a separate randomness infrastructure into an experiment whose purpose is operational quantum integration.

#### **QB-01 — Replace section 6.1: Canonical encoding**

All unsigned integers shall be encoded in little-endian byte order. The widths u8, u32 and u64 denote exactly one, four and eight bytes respectively.

An integer supplied to an encoder must be an integer of the specified range. Boolean values, floating-point values, strings and other implicitly convertible types are invalid integer inputs.

Every fixed-length byte field must contain exactly the specified number of bytes. Encoders must reject shorter or longer inputs rather than padding or truncating them, except where an explicit padding rule is specified for a field.

Decoders shall reject incorrect record lengths, unsupported format tags, unsupported versions, invalid identifier padding and noncanonical encodings.

All hash functions use BLAKE2b with a 32-byte output and the specified personalization string, following the core ledger's hash convention.

Concatenation is denoted by `||`. No unlisted separators, terminators or length fields are inserted.

All verification arithmetic shall use exact integers or exact rational numbers. An implementation may use wider intermediate arithmetic to detect overflow, but shall reject any result outside the range prescribed for its encoded field.

#### **QB-02 — Replace section 6.3: Genesis commitment**

The genesis parameter bytes are encoded in the following order:

| Offset  | Type      | Field             |
| ------- | --------- | ----------------- |
| 0–3     | bytes[4]  | ASCII QBG1        |
| 4–7     | u32       | Version = 1       |
| 8–39    | bytes[32] | Seed              |
| 40–71   | bytes[32] | Model digest      |
| 72–103  | bytes[32] | Manifest digest   |
| 104–135 | bytes[32] | Region identifier |
| 136     | u8        | Initial basis = 5 |

The total length is exactly 137 bytes.

The genesis hash is:

```
H(person="st-qb-genesis", genesis_parameter_bytes)
```

Genesis has height zero and occupies basis state 5. It consumes no provider receipt.

The first advancing block has height one and its parent hash equals the genesis hash. Every subsequent advancing block has a height exactly one greater than its accepted parent.

The approved model and manifest bytes shall be supplied independently of candidate records. The validator shall reject a genesis whose model or manifest commitments differ from the approved values.

Constructing a different genesis is constructing a different chain. It is not a permissible way to repair a rejected record.

#### **QB-03 — Insert section 6.3.1: Canonical model commitment**

For binary protocol version 1, the model bytes are exactly 40 bytes.

| Offset | Type     | Value                              |
| ------ | -------- | ---------------------------------- |
| 0–7    | bytes[8] | ASCII QBMODEL1                     |
| 8–11   | u32      | Sites = 4                          |
| 12–15  | u32      | Rational rotation parameter a = 40 |
| 16–19  | u32      | Rational rotation parameter b = 9  |
| 20–23  | u32      | Rational rotation parameter c = 41 |
| 24–27  | u32      | Hopping repetitions = 2            |
| 28–31  | u32      | Mass parameter = 1                 |
| 32–35  | u32      | Field parameter = 2                |
| 36–39  | u32      | Evolution ticks = 2                |

The model digest is:

```
H(person="st-qb-model", model_bytes)
```

The format tag QBMODEL1 identifies the exact discrete Schwinger operation defined by CONTRACT_Schwinger_v0.1, including its basis convention, operator ordering, rational rotation, boundary conditions and measurement convention.

The parameter bytes do not independently describe arbitrary quantum circuits. A change to the meaning or ordering of the operations requires a new model identifier.

An implementation shall reject any model bytes other than those authorized by this contract.

#### **QB-04 — Insert section 6.3.2: Canonical transition-kernel manifest**

The binary transition-kernel manifest begins with:

| Offset | Type     | Field                        |
| ------ | -------- | ---------------------------- |
| 0–3    | bytes[4] | ASCII QBM1                   |
| 4–7    | u32      | Shots = 4096                 |
| 8–11   | u32      | Number of circuit entries, N |

Each entry occupies exactly 37 bytes:

| Relative offset | Type      | Field                  |
| --------------- | --------- | ---------------------- |
| 0–3             | u32       | Circuit index          |
| 4               | u8        | Input basis            |
| 5–36            | bytes[32] | Logical circuit digest |

The complete manifest length is `12 + 37*N` bytes.

N must be positive. Circuit indices must be unique. Each input basis must be one of the six charge-neutral basis states.

Entries are serialized in the order present in the approved manifest. Their order is committed and shall not be changed during verification. Newly registered manifests shall list entries in ascending circuit-index order.

The manifest digest is:

```
H(person="st-qb-manifest", manifest_bytes)
```

A record must name an entry whose input basis equals the actual parent basis and whose logical circuit digest equals the record's logical circuit digest.

The binary transition-kernel manifest is not a complete experimental registration. The experimental registration separately fixes the backend, physical layout, measurement mapping, executed-circuit commitments, controls, analysis procedure and execution budget.

#### **QB-05 — Replace the verdict-handling paragraphs in section 6.5**

The verdict field is a u8 with exactly two permitted values:

```
0 = FAIL
1 = PASS
```

The verdict is the result of the record-level acceptance predicate in section 8. It is not the overall verdict of a hardware experiment.

A valid FAIL record is a canonically encoded measurement record whose recomputed acceptance predicate is false and whose stored verdict equals zero.

A valid FAIL record may contain fewer neutral shots than required for admission, including no neutral shots. All other applicable record fields and commitments must remain correct.

When the neutral-shot count is positive, the stored successor of a FAIL record is the hypothetical successor obtained using section 9. When the neutral-shot count is zero, the stored successor basis is the input basis and the stored successor root is the parent state root.

These values are descriptive only. A FAIL record never changes the accepted basis, accepted state root, chain height, chain tip or set of consumed advancing receipt labels.

A record with a false stored verdict is invalid, not a valid FAIL record. An incomplete provider response that cannot be represented as a valid registered histogram shall instead be archived as incomplete experimental evidence.

The block hash is computed over the complete record:

```
H(person="st-qb-block", record_bytes)
```

The hash of a FAIL record may identify the archived record but shall not become an accepted chain tip.

#### **QB-06 — Replace section 6.6: Sidecar commitments and experimental provenance**

The validator distinguishes record verification from experimental verification.

Record verification requires the approved model and transition-kernel manifest together with the exact logical circuit, submitted-circuit representation and calibration sidecars committed by the record.

The following hash domains apply:

| Sidecar                       | Personalization  |
| ----------------------------- | ---------------- |
| Logical circuit               | `st-qb-logical`  |
| Submitted or executed circuit | `st-qb-executed` |
| Calibration                   | `st-qb-calib`    |
| Model                         | `st-qb-model`    |
| Transition-kernel manifest    | `st-qb-manifest` |

Hashes bind exact archived bytes. Parsing and reserializing a sidecar is not a substitute for verifying its original bytes.

The record verifier shall check that the supplied sidecars match the corresponding record digests and that the logical circuit is authorized by the approved transition-kernel manifest.

A hardware experiment additionally requires an independently approved experimental registration containing commitments to:

- The transition-kernel manifest and model.
- The logical and submitted circuit bytes.
- The backend and physical-qubit layout.
- The measurement-to-site mapping.
- The control circuits and their acceptance rules.
- The analysis software and execution budget.

The experimental auditor shall compare the submitted-circuit bytes and measurement mapping with their frozen commitments. Recomputing a digest for substituted bytes does not satisfy this comparison.

The experimental archive shall contain the provider's job identifier, raw result, calibration snapshot, software versions, submission and retrieval metadata, resource accounting, all raw histograms and all control results.

The calibration snapshot need not have been known before registration, but its acquisition rule must have been registered before submission.

A missing required sidecar prevents the corresponding level of verification.

Neither successful record verification nor successful experimental verification proves device origin without an additional trusted source of provider evidence.

#### **QB-07 — Replace section 9: Measurement-driven successor selection**

Given a record with positive neutral-shot count M, define:

```
selection_digest =
    H(person="st-qb-select",
      genesis_hash ||
      parent_hash ||
      u64(candidate_height) ||
      region_id)
```

Interpret the first eight bytes of the digest as an unsigned little-endian integer r.

Define:

```
j = r mod M
```

Traverse the neutral basis indices in ascending numerical order. Select the first basis whose cumulative neutral count strictly exceeds j.

The selected basis must have positive count in the histogram.

The selected basis determines the new matter balances and electric links through the state reconstruction defined by this contract.

The genesis seed, parent hash, candidate height and region identifier shall not be changed after the measurement to obtain a preferred successor.

If r were uniformly distributed independently of the histogram, the total variation distance caused by modulo reduction would be bounded above by `M / 2^64`. This numerical bound is not a security claim.

**Adversarial limitation:** The selection digest is knowable before the measurement record is submitted. A producer may fabricate an otherwise admissible histogram, manipulate its neutral-shot count, redistribute counts within the acceptance tolerances, withhold an unfavorable result or choose between alternative histories so as to influence the selected successor. The acceptance predicate does not prevent such steering.

The histogram is therefore an operational input to a deterministic state transition, not a source of authenticated or adversarially unbiased quantum randomness.

Version 1 is suitable for controlled experiments in which the complete first registered provider result is retained and reported. It is not approved for applications requiring manipulation-resistant randomness, economically fair allocation or permissionless selection.

A future protocol may use independently verifiable measurement commitments followed by a predetermined external randomness beacon. Such a protocol requires a separate specification, new conformance tests and explicit treatment of withholding and beacon failure.

#### **QB-08 — Replace section 10: Validator state transition**

Record verification shall perform the following operations in order:

1. Decode the canonical record.
2. Check the parent hash, candidate height and region identifier.
3. Check the approved model and manifest commitments.
4. Recompute the parent state root and require the correct input basis.
5. Check the registered transition-kernel circuit entry and logical circuit digest.
6. Check the supplied circuit and calibration sidecar digests.
7. Check that the claimed provider receipt label has not previously been consumed in the accepted chain.
8. Check the registered shot count, histogram schema and stored statistics.
9. Recompute the exact reference distribution and its quantised weights.
10. Recompute the acceptance predicate and require agreement with the stored verdict.
11. Recompute the actual or hypothetical successor as specified in sections 6.5 and 9.
12. Reconstruct the successor's matter balances and electric links.
13. Check total charge, boundary fields and every local Gauss constraint.
14. Recompute the successor state root.

A record satisfying these checks is internally verified.

The advancing operation additionally requires verdict PASS and positive measured count for the selected successor.

The advancing operation returns the new state, candidate height, record hash and updated set of consumed receipt labels as one state transition. Rejection shall leave the previously accepted state unchanged.

Durable publication, where implemented, shall not expose a partially applied transition.

The consumed receipt-label key is:

```
(backend_name, job_id, circuit_index)
```

The backend name and job identifier are canonical, hash-bound, unauthenticated metadata. A changed valid label identifies a different candidate record; a classical validator cannot establish that the changed label corresponds to another provider execution.

Chain-local label-reuse protection does not establish genuine receipt uniqueness. It does not prevent a malicious producer from reusing counts under invented labels.

A registered hardware experiment shall additionally pass the experimental verification procedure in section 6.6 before its transition is described as hardware-driven.

#### **QB-09 — Replace section 13: Required conformance tests**

Before hardware submission, the implementation shall pass Q01 through Q19.

| ID  | Required assertion                                                                                                                                                               |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q01 | Every neutral basis has the specified canonical state encoding and reconstructed physical balances.                                                                              |
| Q02 | Every non-neutral basis is rejected as an advancing state.                                                                                                                       |
| Q03 | The exact reference distribution and quantised weights agree with the registered model for every neutral input.                                                                  |
| Q04 | Rounding is deterministic, including an explicit equal-remainder allocation-cutoff test.                                                                                         |
| Q05 | Every inclusive numerical acceptance boundary is accepted when all other requirements hold.                                                                                      |
| Q06 | The first representable value beyond each acceptance boundary is rejected.                                                                                                       |
| Q07 | Mutations of fixed-width fields are tested; alternative valid provider labels are recognized as distinct, unauthenticated record inputs rather than necessarily invalid records. |
| Q08 | False stored statistics are rejected even when the histogram is correct.                                                                                                         |
| Q09 | False verdicts are rejected; honest FAIL records verify without advancing.                                                                                                       |
| Q10 | A successor inconsistent with the selection rule is rejected, including when supplied with a matching alternative state root.                                                    |
| Q11 | An incorrect successor root is rejected.                                                                                                                                         |
| Q12 | Incorrect parent, height, region, model, manifest or input basis is rejected.                                                                                                    |
| Q13 | Reusing an identical consumed receipt-label tuple is rejected within the accepted chain.                                                                                         |
| Q14 | Missing or corrupted required sidecars are rejected. The hardware auditor also rejects self-consistent executed-circuit substitutions against the frozen manifest.               |
| Q15 | A multi-block synthetic chain reproduces every published intermediate state and final tip.                                                                                       |
| Q16 | Different admitted histograms can select different successors for an identical parent.                                                                                           |
| Q17 | No absent, malformed or unsuccessful record produces an advancing state through the canonical validation interface.                                                              |
| Q18 | An independent implementation in a second language reproduces the golden vectors and rejects the published invalid cases without calling the primary implementation.             |
| Q19 | Overflow, incorrect fixed-width byte lengths, Boolean integer inputs, truncation, trailing bytes and noncanonical identifiers are rejected.                                      |

Q20 is a post-execution requirement.

**Q20:** Every attempted registered hardware execution shall have an archived outcome, including unsuccessful or incomplete outcomes. Complete successful and failed receipts shall meet the same provenance requirements. The absence of a successful result shall not justify suppressing available records.

A valid registration may be frozen only after Q01 through Q19 have passed. It may be declared successful only after execution and compliance with Q20.

### **1.7 Registration A — final registration specification**

### **quantum-block-schwinger-four-site-v1**

Proposed frozen experiment

Backend

**IBM Fez**

Maximum QPU allocation

**80 seconds**

Provider jobs

**1**

Total registered shots

**16,384**

Submission is conditional on completed conformance, frozen circuit artifacts, enforceable allocation and Chris's explicit approval.

The following is the complete registration decision procedure. It fixes the choices before any new hardware observations and does not permit post-result tuning.

#### **Registration identity and scientific question**

**Registration ID:** `quantum-block-schwinger-four-site-v1`

**Contract:** CONTRACT_QuantumBlock_v0.2, wire protocol QBL1/QBG1/QBM1.

**Question:** Can a physical quantum processor produce a registered Schwinger measurement histogram that satisfies predetermined acceptance tolerances and supplies an independently replayable state transition to a charge-conserving quantum ledger region?

**Primary outcome:** PASS, FAIL or NOT COMPLETED.

**Experimental unit:** One IBM Quantum job containing both physics circuits and both readout controls.

The first and only submitted job is the registered experimental attempt. No replacement job is authorized under this registration.

#### **Physical model**

| Field                 | Registered value                                            |
| --------------------- | ----------------------------------------------------------- |
| Sites                 | 4                                                           |
| Evolution ticks       | 2                                                           |
| Rotation triple       | (40, 9, 41)                                                 |
| Hopping parameter     | 2                                                           |
| Mass parameter        | 1                                                           |
| Field parameter       | 2                                                           |
| Neutral basis indices | 3, 5, 6, 9, 10, 12                                          |
| Initial chain basis   | 5                                                           |
| Reference denominator | 1,000,000                                                   |
| Reference arithmetic  | Exact rational distribution, largest-remainder quantisation |

#### **Genesis and transition manifest**

To eliminate discretionary seed selection, define the registration identifier R to be the exact ASCII string:

```
quantum-block-schwinger-four-site-v1
```

Define:

```
seed      = H(person="st-qb-a-seed", R)
region_id = H(person="st-qb-a-region", R)
```

Both domains use the ordinary 32-byte ledger hash.

The model digest is computed from QB-03.

The binary manifest shall contain exactly two entries in ascending order:

```
ASCII QBM1
u32(4096)
u32(2)

u32(0)
u8(5)
logical_digest_of_physics_circuit_0

u32(1)
u8(6)
logical_digest_of_physics_circuit_1
```

Total manifest length: 86 bytes.

The genesis is encoded according to QB-02. Its manifest digest commits to these exact bytes.

The reference weights for both inputs shall be independently reproduced and committed before submission.

#### **Circuit manifest**

| Index | Circuit    | Initial preparation          | Shots | Role                              |
| ----- | ---------- | ---------------------------- | ----- | --------------------------------- |
| 0     | Physics P0 | Basis 5; two Schwinger ticks | 4096  | Actual genesis transition         |
| 1     | Physics P1 | Basis 6; two Schwinger ticks | 4096  | Additional transition-kernel test |
| 2     | Control C0 | All-zero matter state        | 4096  | Readout control                   |
| 3     | Control C1 | All-one matter state         | 4096  | Readout control                   |

All circuits use the same physical matter-qubit layout and the same measurement-to-site convention.

Circuit 1 is not automatically a second block. Its primary contribution is an independently assessed input to the transition kernel.

If and only if circuit 0 produces an admitted successor in basis 6, circuit 1 may also advance that accepted parent. Otherwise circuit 1 is published as a kernel fixture, not a fabricated chain continuation.

No auxiliary genesis with an unauthorized initial basis shall be created.

#### **Complete experimental-manifest fields**

The binary QBM1 manifest is accompanied by a human-readable registration file. The following fields are mandatory. Each field shall be fixed according to the stated value or rule before submission.

| Field                         | Value or fixing rule                                                                                                                      |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `registration_id`             | `quantum-block-schwinger-four-site-v1`                                                                                                    |
| `contract`                    | `CONTRACT_QuantumBlock_v0.2`                                                                                                              |
| `backend`                     | `ibm_fez`                                                                                                                                 |
| `provider`                    | IBM Quantum                                                                                                                               |
| `maximum_jobs`                | 1                                                                                                                                         |
| `maximum_qpu_seconds`         | 80                                                                                                                                        |
| `shots_per_circuit`           | 4096                                                                                                                                      |
| `circuit_order`               | P0, P1, C0, C1                                                                                                                            |
| `model_digest`                | Digest of the normative model bytes                                                                                                       |
| `manifest_digest`             | Digest of the normative QBM1 bytes                                                                                                        |
| `genesis_hash`                | Digest of the registered genesis bytes                                                                                                    |
| `seed`                        | Derived from R by the fixed domain above                                                                                                  |
| `region_id`                   | Derived from R by the fixed domain above                                                                                                  |
| `logical_circuits`            | Paths and digests of all four archived logical circuits                                                                                   |
| `submitted_circuits`          | Paths and digests of all four archived submitted circuits                                                                                 |
| `physics_inputs`              | Basis 5 for P0; basis 6 for P1                                                                                                            |
| `physical_layout`             | Fixed using the procedure below                                                                                                           |
| `site_mapping`                | Site n corresponds to logical matter qubit n                                                                                              |
| `classical_mapping`           | Site n is measured into classical bit n                                                                                                   |
| `count_encoding`              | Integer basis index with site 0 as least significant bit                                                                                  |
| `transpiler_seed`             | 0                                                                                                                                         |
| `optimization_level`          | 1                                                                                                                                         |
| `compilation_target`          | Archived IBM Fez target and configuration                                                                                                 |
| `software_versions`           | Exact installed versions used to generate and submit frozen circuits                                                                      |
| `reference_distributions`     | Exact rational probabilities for both physics inputs                                                                                      |
| `reference_weights`           | Quantised integer vectors for both physics inputs                                                                                         |
| `reference_denominator`       | 1000000                                                                                                                                   |
| `mitigation`                  | None                                                                                                                                      |
| `postselection`               | Neutral sector for conditional physics statistics only                                                                                    |
| `raw_count_retention`         | All outcomes, including every non-neutral outcome                                                                                         |
| `neutrality_gate`             | At least 80% of physics shots                                                                                                             |
| `tv_gate`                     | Conditional total variation at most 0.10                                                                                                  |
| `particle_gate`               | Absolute conditional mean-particle error at most 0.20                                                                                     |
| `control_gate`                | At least 90% correct full-word readout per control                                                                                        |
| `calibration_rule`            | Archive provider snapshot immediately before submission and retain any execution-associated calibration metadata returned by the provider |
| `resource_estimate`           | Estimate for the exact frozen circuit batch                                                                                               |
| `budget_enforcement`          | Documented provider-enforceable allocation ceiling                                                                                        |
| `analysis_digest`             | Digest of frozen analysis program                                                                                                         |
| `verifier_digest`             | Digest of primary verifier                                                                                                                |
| `independent_verifier_digest` | Digest of independently implemented verifier                                                                                              |
| `conformance_evidence`        | Passing Q01–Q19 results, including independent golden-vector verification                                                                 |
| `outcome_rule`                | The exact procedure below                                                                                                                 |
| `resubmission_policy`         | Forbidden                                                                                                                                 |
| `approval`                    | Chris's explicit approval of the frozen commit and budget                                                                                 |
| `freeze_commit`               | Public Git commit containing the final registration artifacts                                                                             |

The freeze-commit identifier is recorded externally or in the subsequent approval record; it shall not be embedded circularly in the bytes used to create that same Git commit.

#### **Layout and compilation rule**

Select the lexicographically first ordered four-qubit path in the archived backend coupling graph for which all required circuits can be compiled to the available native operations.

Compile all four circuits using the frozen target, the registered initial layout, optimization level and seed. Use a fixed, recorded compiler version.

Require the final physical-qubit and classical-bit mappings to agree with the frozen manifest. If compilation cannot satisfy those constraints, do not submit.

The registered layout is chosen before any experimental measurements. No alternative layout is selected using experimental results.

Archive the exact generated circuit representations. The submission process shall use those representations without an unregistered recompilation or optimization pass.

This is a deliberately simple reproducible layout policy, not a claim that the selected layout is the hardware's best-performing one.

#### **Pass rule: exact integer inequalities**

For each physics circuit, let:

\\[ \mathcal N=\\{3,5,6,9,10,12\\}. \\]

Let \\(c_b\\) be the raw count of basis index \\(b\\), and let \\(w_b\\) be its registered reference weight.

Define:

\\[ D=1{,}000{,}000 \\]

\\[ S=\sum\_{b=0}^{15}c_b \\]

\\[ M=\sum\_{b\in\mathcal N}c_b. \\]

Let the particle-number vector, in ascending neutral-basis order, be:

\\[ P=(2,0,2,2,4,2). \\]

The electric-field energy vector is:

\\[ E=(1,0,1,1,2,3). \\]

Define:

\\[ A=\sum\_{b\in\mathcal N}c_bP_b \\]

\\[ B=\sum\_{b\in\mathcal N}c_bE_b \\]

\\[ A\_{\rm ref}=\sum\_{b\in\mathcal N}w_bP_b \\]

\\[ V=\sum\_{b\in\mathcal N}|Dc_b-Mw_b|. \\]

A physics histogram passes if and only if all of the following hold:

\\[ \boxed{S=4096} \\]

\\[ \boxed{M>0} \\]

\\[ \boxed{5M\ge4S} \\]

\\[ \boxed{5V\le MD} \\]

\\[ \boxed{5|DA-MA\_{\rm ref}|\le MD} \\]

The first neutrality-admissible integer count is 3277.

These gates are point-estimate operational tolerances. They are not claims that an unknown population distribution satisfies the same tolerances at a specified statistical confidence level.

For each control, require:

\\[ S\_{\rm control}=4096 \\]

\\[ 10c\_{\rm intended}\ge9S\_{\rm control}. \\]

The control therefore requires at least 3687 correct full-word measurements.

Control C0 uses intended outcome 0. Control C1 uses intended outcome 15.

All integer comparisons are inclusive. No decimal rounding shall determine a verdict.

#### **Overall registered verdict**

**PASS** requires every condition below:

- Both physics histograms satisfy all registered integer inequalities.
- Both readout controls satisfy the registered control gate.
- All frozen circuit identities, mappings and experimental commitments agree.
- Circuit 0 advances the registered genesis using the canonical validator.
- The independent verifier reproduces the selected basis, charge balances, electric links, state root and block hash.
- Circuit 1 is independently verified as a transition-kernel fixture; its optional advancement follows the parent-state rule above.
- The complete required provenance archive is published.

**FAIL** applies to a completed, analysable registered job that fails any required physics, control, provenance or integration criterion.

The report shall distinguish which criterion failed. A control failure or software-integration failure is not automatically a falsification of the underlying physical model.

**NOT COMPLETED** applies when no complete analysable registered execution is available because submission was prevented, the provider job failed or was aborted, or the resource ceiling prevented completion.

A missing result is not represented as an invented histogram. It is neither a physics PASS nor a measured physics failure.

No result shall authorize a second attempt under the same registration.

#### **Files required before submission**

The following is the prescribed artifact set. These are proposed registration paths, not claims that these files already exist at PR 65.

```
experiments/registrations/quantum_block_A/
    registration.md
    experiment_manifest.json
    model.bin
    manifest.bin
    genesis.bin
    reference_exact.json
    reference_weights.json
    backend_target.json
    layout.json
    software_versions.json
    budget.json
    artifact_hashes.json
    conformance.md

    logical/
        00_physics_5.qasm
        01_physics_6.qasm
        02_control_0.qasm
        03_control_15.qasm

    submitted/
        00_physics_5.qasm
        01_physics_6.qasm
        02_control_0.qasm
        03_control_15.qasm
```

The repository shall additionally contain the complete frozen runner, analysis program, primary validator, independent validator, amended contract and conformance fixtures.

Where OpenQASM alone is insufficient to represent the exact submitted provider object, an additional lossless submitted-circuit representation shall be archived and committed. The experiment manifest must identify which representation defines the submitted-circuit digest.

All generated artifacts shall be checked into public Git history before the job is submitted. Their digests shall be independently verified.

Provider credentials shall not be committed.

#### **Publication requirements**

| Outcome       | Required publication                                                                                                                                                                                               |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| PASS          | Complete raw counts, controls, provider metadata, calibration, all statistics, both physics fixtures, accepted genesis transition, independent verification report and actual resource accounting.                 |
| FAIL          | The same available complete experimental evidence, including every unsuccessful circuit, valid FAIL records, hypothetical successors and a gate-by-gate explanation. No failed record advances the accepted chain. |
| NOT COMPLETED | Available metadata, submission status, failure or cancellation explanation, partial results if any, actual resource usage and explicit identification of missing evidence.                                         |

For all complete physics histograms, publish the neutral fraction, conditional mean particle number, conditional field energy, conditional total variation distance and the registered reference weights.

Finite-shot uncertainty may be reported as a supplementary analysis. It may not alter the registered integer verdict.

#### **Chris's authorization paragraph**

I approve the frozen registration quantum-block-schwinger-four-site-v1 and authorize exactly one IBM Fez quantum job, containing the two registered physics circuits and two readout controls, with 4,096 shots per circuit and a maximum aggregate allocation of 80 QPU seconds. This authorization is conditional on completed Q01–Q19 conformance, independent verification, publication of the frozen circuit manifest, and a provider-enforceable allocation ceiling. I understand that the experiment may pass, fail or remain incomplete; that all available results must be retained and published; that no resubmission is authorized; and that even a successful result would demonstrate operational hardware-driven ledger integration, not quantum advantage, authenticated quantum randomness or proof that our universe is simulated.

**Freeze decision:** the scientific protocol is now specified. Actual submission remains blocked by the missing independent verifier, the strictness and audit findings above, the generation of the frozen circuit artifacts, and confirmation of the enforceable QPU budget.

I have not verified that IBM's available allocation controls enforce an 80-second hard ceiling. An execution-time estimate alone is insufficient.

## **Deliverable 2 — Complete replacement text for the white paper**

I retrieved both phase-sensitive hardware run notes through the GitHub connector after the direct raw-file requests failed. The notes resolve the principal uncertainty from the previous review: Kingston demonstrated positive interference contrast but failed the complete registered witness test; Fez passed the registered test without relaxing its thresholds.

The replacement passages below are standalone text, not editing instructions. I have intentionally omitted a new white-paper release number rather than assign one without Chris's approval. Experimental numerical claims in section 4.3 carry their source filenames.

### **2A. Replacement from title through the end of section 1**

# Ledger Universe: building a universe one rule at a time

An educational physics simulator in which space is represented by accounts, matter by balances, and the passage of time by changes that another computer can verify.

Code, experiments and interactive explorer: [https://github.com/ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory)

History: docs/HISTORY.md

## 1. The idea in one page

What would happen if we built a simulated universe using some of the principles behind a blockchain?

Chris's starting observation was that our universe behaves locally. Information takes time to travel, and distant events cannot instantly affect what happens here. A computer simulation can reproduce this feature by allowing each part of its world to interact only with its immediate surroundings.

Ledger Universe builds on that observation. Its purpose is to explore physics, teach how physical laws work, and investigate whether different computers can reliably share the work of running a simulation.

It is not a claim that our own universe is a computer simulation.

### How the universe works

**Space consists of accounts.** Imagine a grid covering the simulated world. Each cell has an address and holds information about the matter inside it. Nobody owns these accounts; they are parts of the simulated universe.

**Matter consists of balances.** A cell records how many particles it contains and their directions of motion. For the lattice-gas rules we have implemented, these are whole-number balances. The rules conserve mass and account exactly for changes in momentum, including momentum supplied by external forces.

**Physical laws are local rules.** At each step, a cell's new state is determined by nearby cells and the applicable physical law. Particles travel, collide and exchange momentum according to those rules.

**Time advances in steps.** In the ordinary simulation mode, a block records a step of the universe's evolution. A cryptographic fingerprint commits to the resulting state, allowing another computer to check the calculation.

**Information has a speed limit.** Because each update only reaches neighboring cells, a distant event cannot immediately affect another part of the universe. This creates a light cone: the set of earlier events that could influence a particular place and time. This computational speed limit is separate from the measured propagation speed of any simulated physical wave.

**The world can be computed on demand.** The initial universe is generated reproducibly from a seed. Instead of starting with a singularity or calculating every part of the world, we can calculate the region of the past light cone needed to answer an observation.

**Computing the physics is the work.** Rather than spending computation on unrelated hash puzzles, participating computers would calculate regions of the simulation. Their results can be checked by repeating selected calculations after the workers have committed to their answers. Rewards, penalties, communication and verification all have costs, and dishonest results can sometimes escape detection.

**Quantum processors have a potential role.** Some quantum systems become increasingly difficult to simulate classically as their size grows. We are building quantum contracts that allow a quantum processor's measurements to contribute to the simulation. Our current experiments are small enough to check classically, and no quantum computational advantage has been demonstrated.



*Figure: The grid is drawn square for simplicity. The implemented fluid model uses a hexagonal arrangement of neighboring cells.*

### What has been built?

We distinguish between results demonstrated on a stated system, experiments that failed their registered predictions, simulation-only evidence, frozen experiments awaiting execution, and open problems.

| Status                               | What we know                                                                                                                                                                                                                                                |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Demonstrated**                     | Independently written programs reproduce the classical lattice-gas ledger's block fingerprints. Conservation checks are exact. Sound propagation and its directional behavior agree with tested predictions. Driven fluid flow runs inside the ledger.      |
| **Demonstrated**                     | The CPU implementation can calculate a requested region without evolving the entire world. Under specified conditions, its state-retention method reduces how quickly stored data grows. An interactive browser explorer demonstrates the underlying ideas. |
| **Demonstrated on quantum hardware** | A quantum walk passed its registered position-distribution tests on IBM Fez and IBM Kingston. A phase-sensitive test passed on Fez but failed on Kingston.                                                                                                  |
| **Registered failure**               | Predictions concerning the growth of viscosity with wavelength and the dependence of long-lived stress correlations on box size were not confirmed by their registered tests. These failures are part of the scientific record.                             |
| **Simulation only**                  | The proposed system for rewarding useful computation and penalizing dishonest results has been tested in simulations and between processes on one machine. Its economic results depend on assumed costs and rewards.                                        |
| **Simulation only**                  | A quantum block now uses measurement counts to advance a quantum region's state. The implementation has been exercised with synthetic counts, not measurements from a quantum processor.                                                                    |
| **Frozen**                           | A registered experiment for charged quantum matter and its electric field, based on the Schwinger model, awaits hardware execution.                                                                                                                         |
| **Open**                             | Large-scale GPU computation, a fully developed three-dimensional universe, realistic electromagnetic and gravitational dynamics, a network of independent participating machines, observer accounts and unresolved questions about fluid behavior.          |

### Why build it?

The immediate goal is an understandable, reproducible physics simulator. Anyone should be able to inspect its rules, repeat its experiments and discover where its predictions succeed or fail.

The longer-term goal is a system in which independent computers can contribute useful simulation work without requiring everyone to trust their calculations.

The ledger does not make the simulated physics more accurate by itself. Its contribution is to make the calculations, their history and the rules for checking them explicit.

The following sections describe how the simulation works. Section 9 explains its scientific limitations, section 9.5 summarizes the questions our experiments can answer, and section 11 describes the remaining research. A glossary and technical appendices provide additional detail.

### **2B. Complete replacement section 4.3**

### 4.3 Level 3: quantum tokens

Ordinary particles in a classical simulation have definite states. Quantum particles behave differently: before measurement, their possible states can combine and interfere.

Bell's theorem establishes that local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes. A classical cellular automaton with ordinary local states therefore cannot reproduce all quantum phenomena under those assumptions.

This does not forbid local quantum update rules. Quantum entanglement also cannot be used to transmit information faster than light.

Our approach is to describe small quantum systems using precise mathematical contracts, execute their corresponding circuits on quantum hardware, and compare the measured results with predictions committed before the experiment.

#### The quantum walk: does a quantum particle spread differently?

An ordinary random walker moves by randomly choosing a direction. A quantum walker can follow multiple possible paths whose amplitudes interfere. This produces a different distribution of final positions.

We implemented a quantum walk whose predicted distribution can be calculated exactly, then tested whether measurements from a quantum processor were substantially closer to that prediction than to an ordinary random walk.

The registered position-distribution tests passed on IBM Fez and IBM Kingston. All five circuits passed on each device. [runs/2026-12-13_walk_replication_ibm_kingston.md]

The experiments used circuits ranging from three to four qubits and reaching 123 two-qubit gates. [runs/2026-12-12_walk_hardware_ibm_fez.md]

On Fez, the measured total variation distance from the quantum prediction ranged from 0.029 to 0.113. On Kingston, it ranged from 0.071 to 0.149. [runs/2026-12-13_walk_replication_ibm_kingston.md]

Total variation distance measures how different probability distributions are. Lower values indicate closer agreement.

These experiments demonstrate that the measured position distributions agree with the registered quantum predictions under the tested conditions. They do not establish that quantum coherence was retained, because a device could reproduce those distributions after losing the relative phases between positions.

#### The phase-sensitive test: does interference survive?

To investigate what the position measurements could not establish, we added a different measurement that is sensitive to the relative phases of the quantum walk.

The test measures an interference contrast. The ideal predicted contrast is one, whereas a state with no coherence between positions has expected contrast zero. [runs/2026-12-13_walk_momentum_plan.md]

The registered test required a contrast above one-half and sufficient closeness to the complete predicted distribution, assessed using predetermined resampling bounds. [runs/2026-12-13_walk_momentum_plan.md]

Both requirements had to pass at ticks two, three and four. Later ticks were measured and published but were not part of the overall verdict. [runs/2026-12-13_walk_momentum_plan.md]

The results were mixed.

| Device | Tick | Lower contrast bound | Upper distance bound | Distance limit | Circuit result |
| ------ | ---- | -------------------- | -------------------- | -------------- | -------------- |
| Fez    | 2    | 0.826                | 0.061                | 0.125          | PASS           |
| Fez    | 3    | 0.863                | 0.057                | 0.125          | PASS           |
| Fez    | 4    | 0.643                | 0.086                | 0.107          | PASS           |

Source for all Fez measurements and limits: [runs/2026-12-14_walk_momentum_v2_ibm_fez.md].

| Device   | Tick | Lower contrast bound | Upper distance bound | Distance limit | Circuit result |
| -------- | ---- | -------------------- | -------------------- | -------------- | -------------- |
| Kingston | 2    | 0.773                | 0.139                | 0.125          | FAIL           |
| Kingston | 3    | 1.021                | 0.123                | 0.125          | PASS           |
| Kingston | 4    | 0.763                | 0.097                | 0.107          | PASS           |

Source for all Kingston measurements and limits: [runs/2026-12-13_walk_momentum_ibm_kingston.md].

**The registered Fez experiment passed. The registered Kingston experiment failed.**

Kingston showed interference contrast, but the shortest registered circuit did not establish sufficient closeness to the full prediction. Its measured distance was 0.123, while its upper resampling bound was 0.139 against an allowed limit of 0.125. [runs/2026-12-13_walk_momentum_ibm_kingston.md]

The failure is not proof that the underlying device distribution exceeded the limit. It means that the registered acceptance criterion was not met.

Both devices also failed the closeness test at tick five, which was outside the registered verdict. [runs/2026-12-13_walk_momentum_ibm_kingston.md; runs/2026-12-14_walk_momentum_v2_ibm_fez.md]

The Fez pass is evidence of phase-sensitive behavior under the tested preparation and measurement assumptions. The Kingston failure remains part of the record. Together, the experiments establish a positive registered result on one of the two tested devices. [runs/2026-12-14_walk_momentum_v2_ibm_fez.md]

These measurements are not a device-independent Bell test, complete quantum-state reconstruction or a demonstration of quantum computational advantage. The circuits remain small enough for classical computers to simulate.

#### The Schwinger model: charged quantum matter

Our next quantum system describes charged particles interacting with an electric field along a line. It is based on a discrete version of the Schwinger model.

This is useful because it introduces a relationship between matter and its field: the electric field must remain consistent with the charge distribution. The contract uses exact rational arithmetic to calculate the ideal quantum evolution.

The hardware experiment is frozen after review. Its registered procedure contains seventeen tests on a four-site system, including statistics evaluated in the charge-neutral sector. [docs/WHITEPAPER.md]

Noise-model experiments have been performed, but the registered physical-hardware experiment has not yet run. Its outcome is therefore unknown.

A successful result would establish the specified agreement with the quantum model under the registered controls and assumptions. Agreement after selecting charge-neutral measurements must not be confused with unconditional fidelity across all measurements.

#### From measuring quantum physics to advancing the simulator

The quantum-walk experiments test hardware against mathematical predictions. Their records are important scientific evidence, but recording an experiment is different from using its result to advance a simulated universe.

A separate quantum-block contract now implements that connection.

It evolves a small charge-conserving region according to the discrete Schwinger model, checks a supplied measurement histogram and uses an admitted histogram to select the region's next physical state.

The software demonstration advanced a chain of six blocks using synthetic histograms. It also demonstrated that changing an admitted histogram can change the selected successor, and that the absence of an admitted measurement prevents advancement through the validator. [runs/2026-12-14_quantum_block_and_checkpoints.md]

No hardware measurement has yet advanced a region under this quantum-block contract.

The next integration experiment will test whether a physical quantum processor can supply an admitted histogram whose resulting state transition is independently reproducible.

The longer-term goal is to investigate whether larger quantum regions provide useful computational capabilities that are difficult to obtain classically. That remains an open research question.

### **2C. New section 4.3.1**

#### 4.3.1 What is a quantum block?

Imagine a small region of the simulated universe containing charged particles. Its current state tells us where those particles are and how its electric field is arranged.

A quantum processor can be asked to evolve that region according to a specified quantum law. Repeating the experiment produces a histogram showing how often each possible outcome was measured.

A quantum block contains that histogram and the information needed to check it. The validator compares the measured frequencies with the registered prediction, checks the acceptance rules and uses a deterministic selection procedure to choose the region's next state.

The selected state fixes the matter balances and electric field. Charge conservation is checked exactly.

Without an admitted measurement record, the canonical validator cannot advance the region. The measurement is therefore part of the simulation's operation rather than a note attached to its history.

The current implementation has demonstrated this process using synthetic measurements. Hardware-driven advancement has not yet been demonstrated.

There is an important limitation. A validator can establish that the record is internally consistent, satisfies the registered arithmetic and selects the claimed successor. It cannot establish from those bytes alone that a physical quantum processor generated the measurements.

A dishonest producer could fabricate an admissible histogram or influence which successor is selected. The current selection rule does not provide manipulation-resistant randomness.

The quantum region is also classical at its block boundaries: its measured state is used to prepare the next operation. It is not a continuously coherent quantum universe.

### **Scientific review of the replacements**

The most important changes from the existing paper are substantive corrections rather than stylistic ones:

| Previous presentation                                             | Replacement                                                        |
| ----------------------------------------------------------------- | ------------------------------------------------------------------ |
| Phase-sensitive experiment awaiting hardware                      | Both hardware outcomes reported, including the failed one          |
| Quantum records primarily document experiments                    | Quantum blocks additionally implement a state-transition mechanism |
| Quantum integration described as prospective                      | Software implementation demonstrated; hardware integration pending |
| Extensive approval and release chronology before the introduction | History moved to a single reference                                |
| Quantum advantage discussed as a motivation                       | Explicitly separated from anything currently demonstrated          |

The hardware statements are grounded in these pinned run notes:

- [Fez position-distribution experiment](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/runs/2026-12-12_walk_hardware_ibm_fez.md?utm_source=chatgpt.com)
- [Kingston position-distribution replication](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/runs/2026-12-13_walk_replication_ibm_kingston.md?utm_source=chatgpt.com)
- [Kingston phase-sensitive failure](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/runs/2026-12-13_walk_momentum_ibm_kingston.md?utm_source=chatgpt.com)
- [Fez phase-sensitive pass](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/runs/2026-12-14_walk_momentum_v2_ibm_fez.md?utm_source=chatgpt.com)
- [Synthetic quantum-block demonstration](https://github.com/ChapmIndustries/simulation-theory/blob/ce8ca8640e7344f99562fd72753680b128617d18/runs/2026-12-14_quantum_block_and_checkpoints.md?utm_source=chatgpt.com)

These replacements deliberately retain the negative scientific results rather than treating them as historical material that can be removed from the main scientific narrative.

## **Deliverable 3 — Quantum dimension score**

I retrieved the original weighted rubric from `docs/reviews/REVIEW_Settlement_PR63_QuantumRubric_ChatGPT_2026-12-14.md`.

I am retaining its six criteria and their original weights. Changing the rubric now that the project has accomplished a major milestone would undermine the comparability of the scores.

Quantum dimension — PR 65

## **8.5**

/ 10

+0.3 points

Previous: 8.2Target: 9.0

Design and registration

9.7

Hardware demonstrations

8.2

Replication across devices

7.0

Controls and quantum specificity

8.7

Reproducibility and provenance

9.1

Integration with the simulator

8.3

### **3.1 Weighted scoring table**

| Criterion                        | Weight   | Previous  | PR 65     | Target    |
| -------------------------------- | -------- | --------- | --------- | --------- |
| Design and registration          | 20%      | 9.7       | 9.7       | 9.7       |
| Hardware demonstrations          | 25%      | 8.2       | 8.2       | 8.8       |
| Replication across devices       | 15%      | 7.0       | 7.0       | 8.5       |
| Controls and quantum specificity | 15%      | 8.7       | 8.7       | 8.7       |
| Reproducibility and provenance   | 10%      | 9.1       | 9.1       | 9.1       |
| Integration with the simulator   | 15%      | 6.2       | **8.3**   | 9.2       |
| **Weighted total**               | **100%** | **8.185** | **8.500** | **9.010** |
| **Reported score**               |          | **8.2**   | **8.5**   | **9.0**   |

The increase comes entirely from integration. No new physical-hardware evidence was produced in PR 65, so I am not awarding additional hardware or replication points.

### **3.2 Justification by criterion**

**Design and registration — 9.7**

The project has unusually strong experimental discipline for a research simulator at this stage. Predictions are committed before execution, unsuccessful results are retained, and the review process has resulted in meaningful corrections.

The quantum-block contract further improves the research design by identifying a specific physical operation that connects quantum measurements to ledger evolution.

The score remains unchanged because Registration A is not yet frozen and its conformance requirements have not been completed.

**Hardware demonstrations — 8.2**

The position-distribution quantum walk is supported by registered positive results on both IBM devices.

The phase-sensitive experiment has a positive registered result on Fez and a negative registered result on Kingston. This is materially stronger evidence than position measurements alone, but its reproducibility is incomplete.

Neither the frozen Schwinger experiment nor the quantum-block integration experiment has produced hardware evidence.

**Replication across devices — 7.0**

The position-distribution result has replicated.

The complete phase-sensitive witness has not replicated successfully across the devices. Positive contrast on Kingston is valuable, but it cannot replace the registered overall verdict.

Both devices also belong to the same processor technology. Cross-device replication is not cross-technology replication.

**Controls and quantum specificity — 8.7**

The phase-sensitive witness distinguishes the predicted interference pattern from the specified dephased rival under its measurement assumptions.

The Schwinger contract adds a meaningful physical constraint through charge neutrality and Gauss's law.

Nevertheless, the quantum-block acceptance rule is based on computational-basis measurement frequencies. It is not independently a coherence witness, and a classical routine can produce an admissible histogram.

**Reproducibility and provenance — 9.1**

The existing experimental records, circuit commitments, calibration archives, golden vectors and verification tools support strong reproducibility.

The principal limitations are the absence of the independent quantum-block verifier and the inability of a histogram and its cryptographic commitments to authenticate device origin.

I am not deducting points simply because provider-independent authenticity is unresolved. The project identifies that limitation explicitly. I would deduct points if the documentation claimed that internal consistency established authentic quantum execution.

**Integration with the simulator — 8.3, increased from 6.2**

This is the major achievement of PR 65.

The previous score reflected a system in which the quantum experiments primarily existed alongside the simulator. They were relevant scientifically but did not determine an accepted physical state transition.

The current architecture changes that relationship.

Before PR 65PR 65 — implemented in softwareThe histogram now participates directly in the accepted state transition. The remaining experimental step is to replace synthetic input with a registered physical-hardware result.

The evidence justifies increasing integration by 2.1 points:

- The state representation exists.
- The quantum-derived transition kernel exists.
- The measurement histogram is consumed by the transition function.
- Different admitted inputs can produce different successors.
- Conservation and state commitments are checked.
- Malformed records and incorrect successors are rejected.
- Multi-block replay has been demonstrated with synthetic inputs.

The remaining deductions reflect missing independent verification, missing hardware-driven advancement, and the fact that the quantum region is still a small, separately specified ledger envelope rather than a fully coupled quantum-classical universe.

**The integration mechanism is implemented. Its physical-hardware realization is not yet demonstrated.**

That is the correct distinction at this commit.

### **3.3 What exactly would raise the whole dimension to 9.0?**

I would award a 9.0 once the following evidence exists. This is a prospective scoring commitment, not a retroactive adjustment of the original rubric.

### **Quantum 9.0 acceptance checklist**

Interactive checklist for the remaining evidence

0 of 8 evidence gates complete

0%

Close quantum-block conformance

Resolve the encoder, tie-break, manifest audit and FAIL-record issues; pass Q01–Q19.

Independent quantum-block verifier

A second-language implementation reproduces golden records, reference distributions, state roots and rejection cases.

Registration A passes on hardware

Both physics circuits and controls pass; circuit 0 genuinely advances the registered genesis.

Frozen Schwinger experiment passes

Execute the separate registered Schwinger experiment with its original controls and complete reporting.

Replicate the phase-sensitive witness

Obtain another registered positive result on a different device or independent campaign without relaxing the original thresholds.

Investigate the Kingston failure

Run a registered diagnostic that distinguishes plausible mechanisms or explicitly returns an inconclusive result.

Demonstrate a non-elementary scaling step

A registered positive physical result at a larger model size or complexity, beyond merely repeating the existing elementary circuits.

Publish complete experimental evidence

Archive every attempted result, control, calibration, circuit, accounting record and independent verification result.

In particular, these requirements translate into three numerical criterion increases:

| Criterion                  | Current | Required evidence supports |
| -------------------------- | ------- | -------------------------- |
| Hardware demonstrations    | 8.2     | 8.8                        |
| Replication across devices | 7.0     | 8.5                        |
| Simulator integration      | 8.3     | 9.2                        |

Leaving every other criterion unchanged, the resulting weighted score is:

\\[ \begin{aligned} Q={}&0.20(9.7)+0.25(8.8)\\\ &+0.15(8.5)+0.15(8.7)\\\ &+0.10(9.1)+0.15(9.2)\\\ ={}&9.010. \end{aligned} \\]

That meets the 9.0 threshold without inflating the controls or provenance criteria.

### **3.4 Conditional outcomes**

The following table illustrates how different upcoming results would affect the current rubric, assuming the other criteria remain unchanged.

PR 65 — current evidence

### **8.50**

Independent verification and software conformance completed

### **8.54**

Registration A passes with independent hardware-driven replay

### **8.69**

Registration A and broader Schwinger hardware milestones

### **8.79**

All specified 9.0 evidence gates satisfied

### **9.01**

Prospective scoring scenarios, not measurements or guaranteed future scores.

A successful Registration A would be sufficient to describe hardware-driven quantum-ledger integration as demonstrated, provided the independent replay and provenance requirements are satisfied.

It would not, by itself, raise the entire quantum dimension to 9.0.

That distinction prevents the integration milestone from being counted multiple times under unrelated criteria.

## **Final review disposition**

| Reviewed item                         | Decision                                                                        |
| ------------------------------------- | ------------------------------------------------------------------------------- |
| Quantum-block architecture            | Accepted                                                                        |
| Current software integration          | Demonstrated with synthetic inputs                                              |
| Seven Appendix A choices              | Accepted, some with normative restrictions                                      |
| Contract v0.2                         | Proposed for adoption                                                           |
| Independent verifier                  | Required before submission                                                      |
| Registration A scientific design      | Specified                                                                       |
| Registration A hardware authorization | Blocked pending conformance, artifacts, budget enforcement and Chris's approval |
| White-paper replacement sections      | Delivered                                                                       |
| Quantum dimension                     | **8.5/10**                                                                      |

### **Limitations of this review**

For Claude's archive, the following disclosures should accompany this assessment:

- I inspected the pinned implementation, contract, test excerpts, previous rubric and experimental run notes. I did not execute the repository or independently regenerate the golden vectors.
- Although the main implementation and test paths were inspected across their relevant sections, I cannot certify a mechanically exhaustive line-by-line audit of every repository artifact, including the full golden JSON file and demo implementation.
- The four historical hardware run notes were retrieved successfully, but their raw measurement records were not independently reanalysed.
- The registration's seed derivation, deterministic layout procedure, separation of kernel and experimental manifests, and retention of the existing selection rule are design decisions I made in this proposed revision.
- Actual IBM budget enforcement and the frozen submitted-circuit bytes remain unverified. The registration is therefore a complete proposed decision procedure, not an already frozen or authorized experiment.
- No repository files or Google Drive documents were modified.

## **Closing assessment for Chris**

The project has crossed an important architectural threshold.

Previously, its quantum component demonstrated that a quantum processor could execute small physical models relevant to the project's ambitions. Now it also has a concrete software mechanism by which quantum measurement results can become part of the evolution of a simulated region.

The distinction matters because it makes the next experiment substantially more valuable than simply running another quantum circuit.

If Registration A succeeds, the project will be able to point to a particular physical-hardware measurement, a particular admitted quantum block, a particular change in simulated matter and electric fields, and an independent validator that reproduces that change.

That would be a meaningful demonstration of a hybrid quantum-classical ledger simulator.

It would still not establish quantum advantage, a continuously coherent universe, permissionless hardware authenticity or the simulation hypothesis. Those remain separate and considerably harder research questions.

**Quantum score: 8.5/10. The next priority is independent verification, followed by the first genuine hardware-driven state transition.**
