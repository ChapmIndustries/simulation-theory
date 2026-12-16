Delivered in chat for Claude to save to Google Drive. No Drive write was attempted.

# **Simulation Theory — QuantumBlock Chain 5 Review and Contract v0.6**

**Reviewer:** ChatGPT\
**Date:** December 16, 2026\
**Pinned commit:** `37d562091f8aeabf43600468570768f654d65759`

**Recommendation:** Retain Design B. Do not freeze Registration A or clear chain 5 for the registered hardware milestone until the serialization, replay, registration and conformance issues identified below are resolved.

**Revised whole-dimension Quantum score: 5.1/10.**

I retrieved the complete brief, all seven specified files, and the previous Design B review identified by the pinned run note, so that I could reconcile all fourteen earlier findings by their actual identifiers.

This is a source-level review. I did not execute the repository's Python tests or experiments. The reported 87 passing tests, 33 killed mutants and measured schedule-grinding results are Claude's recorded results, not independent reruns by me. The new counterexamples below are derived directly from the pinned implementation.

# **Part 1 — Adversarial code review**

## **1. Executive assessment**

Design B's fundamental mathematical proposition remains sound:

> Given a fixed initial basis, fixed schedule, fixed reference model and one canonical beacon value for every scheduled index, the producer cannot steer the physical trajectory by manipulating measurement records.

However, **the landed implementation does not yet establish all those premises**.

The most important new finding is a double-lookup defect in byte-level replay. The implementation can validate an outer record against one beacon value, then reconstruct and hash the record using a second beacon value.

There is also a material disagreement between the contract and landed wire format, alongside inconsistent rejection semantics and missing prospective registration enforcement.

None of these problems requires abandoning Design B.

## **Schedule grinding — confirmed experimentally**

2,000 synthetic trials per condition, using the landed Chain5 implementation

Retrospective selectionAnalytic predictionBlind selection

0%25%50%75%100%141664

Reference target probability

# **22.17%**

Retrospective grinding, 16 schedules

# **98.20%**

Source: runs/2026-12-16_qblock_chain5_beacon_schedule.md, lines 26–37. These are synthetic beacon experiments, not quantum hardware measurements.

The measured agreement with \\(1-(1-p)^R\\) is excellent. It confirms that binding a schedule to a hash is insufficient unless the schedule was selected prospectively.

## **2. Numbered findings**

Severity definitions:

- **P0:** Blocks specification freeze or interoperable canonical replay.
- **P1:** Significant integrity, scientific-validity or verification problem.
- **P2:** Narrower correctness, assurance or operational problem.

### **P0-C5-01 — The landed wire format differs from the contract**

**Contract:** v0.5 clauses 2.6.1–2.6.4 and 2.7.1–2.7.4.

**Code:** `qblock_chain5.py:33–40, 99–116, 131–156`.

The contract specifies no separate one-byte kind field. The landed implementation introduces one immediately after the format version.

| Property                      | Contract v0.5 | Landed code |
| ----------------------------- | ------------- | ----------- |
| REVEAL length                 | 663 bytes     | 664 bytes   |
| FAIL length                   | 128 bytes     | 129 bytes   |
| First byte of prev_head       | 8             | 9           |
| Height offset                 | 40            | 41          |
| Selecting index offset        | 48            | 49          |
| Selecting value offset        | 56            | 57          |
| Embedded Record/reason offset | 120           | 121         |

**Counterexample:** Take any valid 664-byte landed REVEAL record and remove byte 8, which contains the kind value 1.

The result conforms to the v0.5 outer field layout, assuming the remaining fields are valid. The landed implementation rejects it for incorrect length.

Conversely, an independent verifier implemented strictly from v0.5 would reject the landed record.

The hashes necessarily differ because the serialized inputs differ.

**Smallest fix:** Adopt the landed explicit kind byte as normative in v0.6, correcting both layouts and lengths. This preserves existing landed chain-5 record bytes rather than requiring their migration.

**Disposition:** Freeze-blocking interoperability discrepancy.

### **P0-C5-02 — Double beacon lookup permits validation and commitment of different bytes**

**Contract:** Clauses 2.9.5–2.9.8, 3.9, 3.12 and 3.14.

**Code:** `qblock_chain5.py:220–227, 233–236, 278–285, 310–315, 323–333`.

The byte-level `append()` method looks up the scheduled beacon value and checks it against the stored value.

It then calls `append_reveal()` or `append_fail()`, which performs another lookup for that same index.

### **Current FAIL replay path**

The defect requires a changing or inconsistent lookup adapter. It does not require finding a cryptographic hash collision.

**Concrete call-level counterexample:**

Let `A` and `B` be different 64-byte values. Construct an otherwise valid FAIL using pulse `A` and its correctly computed successor.

Supply a stateful callback equivalent to:

```
values = iter((A, B))def lookup(index):    return next(values)
```

Then invoke:

```
result = chain.append(original_fail_bytes)
```

The following occurs:

1. `append()` retrieves `A`.
2. The supplied pulse field equals `A`.
3. The supplied successor is checked against `A`.
4. `append_fail()` retrieves `B`.
5. It calculates the successor from `B`.
6. It constructs a new FAIL containing `B`.
7. It hashes the reconstructed FAIL.

If the two pulses select different bases, the committed physical successor can differ from the successor in the admitted input bytes.

The REVEAL path contains the same double lookup. If the two values select the same forced basis, the original Record can pass while the outer REVEAL is reconstructed with a different pulse value.

**Two distinct byte strings can therefore replay to the same tip without a hash collision.** In separate fresh replay environments, submit valid FAIL bytes containing respectively `A` and `B`, with the first lookup matching each supplied value and the second returning `B` in both environments. Both can end up hashing the reconstructed `B` record.

This is not an attack against an immutable authenticated beacon. It is a failure to enforce the contract when that prerequisite is violated.

**Smallest fix:**

- Retrieve one immutable authenticated pulse value per admission.
- Pass that value into a common internal validation function.
- Validate the original bytes.
- Compute the outer tip directly from the original outer bytes.
- Never reconstruct a byte-path record for hashing.
- Reject or suspend on known beacon conflict.

**Required regression test:** Use a callback that returns a different value on its second invocation. Successful admission must perform exactly one lookup, validate the correct successor and commit the original bytes.

### **P0-C5-03 — Rejection identifiers and admission order do not conform**

**Contract:** Sections 3.1–3.12 and the exact expectations in section 7.2.

**Code:** `qblock_chain5.py:49–64, 233–265, 296–334`; `qblock.py:334–371`.

There are two separate discrepancies.

First, the landed implementation combines rejection categories that the contract distinguishes.

Second, it performs important checks in a different order.

| Counterexample                      | Required identifier | Landed result by inspection |
| ----------------------------------- | ------------------- | --------------------------- |
| Passing histogram, stored verdict 0 | C5-VERDICT          | C5-QUANTUM                  |
| Reused valid receipt                | C5-JOB-REUSED       | C5-QUANTUM                  |
| Malformed embedded Record           | C5-RECORD           | C5-QUANTUM                  |
| Wrong embedded parent               | C5-PARENT           | C5-QUANTUM                  |
| Wrong embedded height               | C5-HEIGHT           | C5-QUANTUM                  |
| Wrong successor root                | C5-SUCCESSOR-ROOT   | C5-SUCCESSOR                |
| Unsupported format version          | C5-FORMAT           | C5-UNKNOWN-KIND             |
| Wrong beacon length                 | C5-BEACON-FORMAT    | C5-BEACON                   |

In particular, `qb.Chain.verify_record()` rejects receipt reuse and verdict inconsistency before control reaches chain 5's explicit checks at lines 262–265.

For otherwise valid passing histograms, those explicit rejection branches are effectively unreachable.

**Compound mutation:** Give an outer FAIL both an incorrect parent and an incorrect selecting index. The landed byte path reports the selecting-index error before checking the parent. Give it an incorrect parent while the pulse is unavailable, and the missing-pulse result can mask the parent failure.

The v0.5 ordering is not sufficiently explicit about every combination of simultaneous defects. That ambiguity should be removed rather than preserved.

**Smallest fix:** Establish a normative first-failure order, explicitly validate the principal chain-5 fields before invoking the inherited verifier, and align the public rejection identifiers with the conformance matrix.

Internal aliases are acceptable only if the external mapping is unambiguous. A single `C5-QUANTUM` result cannot faithfully represent malformed records, reused receipts, wrong parents and inconsistent verdicts simultaneously.

### **P1-C5-04 — Beacon errors are incorrectly collapsed into missingness**

**Contract:** Clauses 3.9.1–3.9.6 and 4.3.

**Code:** `qblock_chain5.py:220–227`.

The implementation catches any ordinary Python exception raised by the beacon callback and translates it to `C5-PULSE-MISSING`.

For example:

```
def conflicting_beacon(index):    raise BeaconConflict("two authenticated values")
```

The result is treated as a missing pulse rather than a detected conflict.

The same problem affects authentication errors, programming errors and transport failures.

Furthermore, `_lookup()` checks `len(value)` rather than requiring an immutable `bytes` value of exactly 64 bytes.

A 64-character string passes the length check and subsequently fails during hash-input construction with an unrelated type error.

**Impact:** The failure remains fail-closed in many cases — it does not automatically advance the chain — but the validator cannot distinguish ordinary absence from evidence of equivocation or invalid authentication. That distinction matters for experiment suspension and scientific reporting.

**Smallest fix:** Define distinct adapter outcomes for:

- Missing pulse.
- Malformed pulse.
- Authentication failure.
- Authenticated conflict.
- Adapter malfunction.

Require an exact 64-byte immutable value. Unexpected exceptions must propagate as operational errors or receive a separate adapter-error classification, never masquerade as verified missingness.

### **P1-C5-05 — Integer bounds and schedule exhaustion are not enforced before lookup**

**Contract:** Clauses 2.1.3, 2.3.2–2.3.3, 2.4.3–2.4.4, 2.5.4, 3.2 and 3.6.

**Code:** `qblock_chain5.py:67–81, 99–104, 131–144, 189–200, 233–236, 278–285`.

The implementation checks lower bounds on `start_pulse` and `stride` but not their upper bounds or exact integer types.

For example:

```
U64_MAX = (1 << 64) - 1chain = Chain5.start(    genesis,    manifest,    lookup,    U64_MAX,    1,)chain.append_fail()
```

The parameters are individually serializable, but the first selecting index is:

\\[ 2^{64} \\]

The implementation invokes the beacon callback with that invalid index before attempting to serialize the FAIL.

Depending on the callback, the result can be an incorrect missing-pulse classification or a raw serialization exception.

Additional counterexamples:

- `start_pulse=True` is accepted as the integer 1.
- `start_pulse=2**64` reaches `to_bytes()` and raises an overflow exception rather than the specified rejection.
- `forced_successor5(bytes(8), 5, 1)` accepts an eight-byte pulse despite the required length of 64 bytes.
- A typed `FailRec` can pack boolean integer fields.

The maximum representable height for a schedule remains:

\\[ h\_{\max}= \left\lfloor\frac{2^{64}-1-a}{s}\right\rfloor \\]

where \\(a\\) is start_pulse and \\(s\\) is stride.

**Smallest fix:** Use explicit unsigned-integer validators, reject booleans and check height and scheduled-index arithmetic before invoking the beacon adapter. Registration admission must additionally establish that the entire registered horizon fits.

### **P1-C5-06 — FAIL sidecars are silently disregarded**

**Contract:** Clauses 2.7.10, 2.9.3 and 3.11.3.

**Code:** `qblock_chain5.py:296–334`.

The byte-level append interface accepts optional measurement sidecars. Its FAIL branch never checks whether sidecars were supplied.

**Counterexample:**

```
a = chain.append(valid_fail_bytes, None)b = chain.append(valid_fail_bytes, valid_sidecars)
```

The two calls produce the same state and tips, silently disregarding the sidecars in the second call.

The outer byte string is identical in this example, so this is not itself a two-byte-string hash collision. It is nonetheless noncanonical replay framing and a direct violation of Q5-34.

**Smallest fix:** Require `side is None` for FAIL. Reject extra sidecars with `C5-SIDECAR`.

### **P1-C5-07 — FAIL reason semantics disagree with the contract**

**Contract:** Clauses 2.7.7–2.7.8, 3.11.1 and vector Q5-54.

**Code:** `qblock_chain5.py:31, 278–280, 328–329`.

The contract permits arbitrary canonical uint32 reason codes as opaque evidence metadata. The implementation allows only reason code 0.

**Byte-level counterexample:** Start with a valid landed FAIL and change the little-endian reason field at offsets 121–124 from zero to one. Preserve all other bytes.

Under v0.5, the alternative should remain admissible and receive a distinct evidence hash. Under the landed implementation, it is rejected.

This is not a physical-steering vulnerability. It is a consensus disagreement over which records are valid.

**Smallest fix:** Preserve the v0.5 core semantics: permit every canonical uint32 reason, hash it exactly and attach no claim of external truth to it. Registration A can separately require reason 0 and place externally verified failure classifications in its public attempt log.

### **P1-C5-08 — Registration and beacon identity remain unenforced**

**Contract:** Clauses 2.3.11, 4.2 and 7.7.3.

**Code:** `qblock_chain5.py:162–215, 337–348`.

The chain has no Registration record, experiment identity, evaluation horizon or authenticated beacon identity. It accepts arbitrary historical callbacks and schedules.

This was the earlier schedule-grinding finding, and it is now experimentally demonstrated.

A more direct identity counterexample is:

```
a = Chain5.start(g, m, beacon_A, 1000, 1)b = Chain5.start(g, m, beacon_B, 1000, 1)
```

The initial outer tips are identical even if the two beacons have entirely different identities and histories.

Another issue is that `Chain5` is a mutable public dataclass. For example, assigning a new value to `chain.stride` after construction can change its subsequent schedule without recomputing the initial tip.

That direct in-process mutation is not an attack through canonical byte replay, but it is an unsafe public state-management interface.

**Smallest fix:**

1. Introduce a canonical Registration record that binds the experiment, beacon, genesis, schedule, horizon and frozen policy.
2. Require externally authenticated prospective publication evidence.
3. Qualify registered chain identity with the registration hash.
4. Make admitted chain states immutable through the supported public interface.
5. Reject advances beyond the horizon.

Do not confuse preventing object mutation with protecting against arbitrary malicious code executing inside the validator's own process.

### **P1-C5-09 — The steering experiment does not establish its required paired guarantees**

**Contract:** Clauses 6.2.4–6.2.6 and 7.5.

**Code:** `experiments/qblock_steer_v5.py:98–214, 227–273`.

The mathematical result is credible, but the experiment does not fully exercise the attacks described by its own labels.

| Condition                  | Actual implementation limitation                                                                                                               |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Presign 16                 | Calls the same forced-successor function sixteen times; constructs only one candidate Record.                                                  |
| Withhold 16                | Tries alternative indices, ignores successful returns as well as expected rejections, then returns an independently constructed honest result. |
| Abort/retry 10             | Advances ten successive FAIL heights rather than attempting ten alternative closures of the same height.                                       |
| Histogram shaping          | Generates one synthetic histogram; does not exercise multiple crafted passing alternatives.                                                    |
| Previous-block grinding 64 | Builds distinct valid preceding records, but compares computed second successors rather than admitting second blocks for every branch.         |
| Paired comparison          | Compares aggregate target counts, not every attacked basis against its corresponding baseline basis.                                           |

The final aggregation at lines 238–247 would accept the following hypothetical outcomes:

```
Baseline:  [target, non-target]
Attacked:  [non-target, target]
```

Both arms contain one target. Aggregate gain is zero, but neither paired observation agrees.

The selective-verification diagnostic also reports zero rather than undefined if no VERIFIED blocks exist, and reports full-sample target share using the baseline counter instead of independently asserting attacked-arm equality.

**Smallest fix:** Store every paired trial result and assert equality of actual admitted physical bases. Generate genuine alternative evidence records, exercise the same-height replay rejection, verify every unexpected acceptance is fatal and publish rejection identifiers and counts.

The reported zero gains should be described as preliminary confirmation of the selection design, not full satisfaction of the adversarial gate.

### **P2-C5-10 — Receipt consumption is correct, but its regression test is inconclusive**

**Contract:** Clauses 2.7.9, 3.10.3, 3.13.5–3.13.6.

**Code:** `qblock_chain5.py:252–265, 273, 286–294`; `tests/test_qblock_chain5.py:295–310`.

The landed state update correctly:

- Consumes an admitted REVEAL's receipt identity.
- Preserves that set through FAIL.
- Passes the preserved set to the inherited verifier.

I do **not** find a core receipt-reset vulnerability across FAILs.

The test, however, advances up to twelve FAILs while waiting for a particular basis to recur. It never asserts that this recurrence occurred.

Because the circuit index participates in receipt identity, constructing another record at a different basis can produce a different receipt tuple. The test therefore does not deterministically establish the condition it intends to exercise.

It also accepts `C5-QUANTUM` as a general rejection, without proving that receipt reuse was the reason.

**Smallest fix:** Construct a deterministic fixture that reaches the required basis and explicitly assert:

```
assert receipt in chain.usedassert attempted_receipt == receipt
```

Then require `C5-JOB-REUSED` and complete prior-state preservation. Also demonstrate that FAIL leaves the set exactly unchanged.

A separately archived unsuccessful attempt is not consumed by the core FAIL, as required. Cross-experiment and cross-fork reuse remains an external accounting issue.

### **P2-C5-11 — Typed constructors and byte parsers do not fully enforce canonical types**

**Contract:** Clauses 2.1.2–2.1.3, 3.3.4 and 3.12.1.

**Code:** `qblock_chain5.py:99–116, 131–156`; compare `qblock.py:202–242`.

The inherited Record serializer has stronger type validation than the new outer-record serializers.

For example:

```
FailRec(parent, True, 105, pulse, 0, 5)
```

can serialize `True` as a height of one.

The parsers also do not require the incoming object to be exactly immutable bytes before unpacking.

**Smallest fix:** Match the inherited Record's strict typing discipline, translate predictable format exceptions into normative rejection identifiers, and independently test constructor behavior as well as canonical byte replay.

This is principally an API and portability problem, rather than evidence of a malformed canonical byte string being accepted as another canonical byte string.

### **P2-C5-12 — Registration needs a hardware-usable manifest gate**

**Contract:** Clauses 3.1, 6.1.2 and 6.3.

**Code:** `qblock_chain5.py:193–196`; `qblock.py:114–138, 348–365`.

The implemented start function checks the manifest commitment and model commitment, but that alone does not establish that the manifest can support the registered hardware experiment.

A self-consistent manifest can commit an unsuitable shot count or omit the circuit corresponding to a neutral basis that the scheduled trajectory later reaches.

Such a chain could continue through FAILs while being unable to produce valid REVEALs at particular heights.

**Smallest fix:** Preserve the inherited manifest format but require registration-level hardware eligibility checks:

- Exactly 4,096 shots per measurement.
- At least one valid registered circuit for every neutral input basis.
- One unambiguous designated circuit per basis for Registration A.
- Frozen logical circuit artifacts and execution policy.

## **3. Suspected defects that are not findings**

These distinctions are important. Not every surprising design choice is a vulnerability.

### **3.1 Inner quantum tip after FAIL**

**Result: Correct under the landed v0.5 contract.**

Clause 2.8.4 explicitly makes the inner quantum tip equal to the outer FAIL hash.

Clause 2.8.2 requires the next embedded Record's parent to equal that new inner tip.

The implementation follows this:

- `qblock_chain5.py:290–291`: both tips become the FAIL hash.
- `qblock_chain5.py:252`: the inherited verification chain receives the current inner tip.
- `qblock.py:338–339`: the incoming Record must bind that tip and the next height.

The test at `tests/test_qblock_chain5.py:433–436` exercises a REVEAL following FAIL.

The inherited Record's parent hash is therefore a commitment to the preceding chain-5 closure, not necessarily a hash of an earlier measurement Record. This is unusual, but well defined.

### **3.2 The temporary Record adaptation**

**Result: The principal vulnerability has been fixed.**

The implementation replaces the successor basis and successor root when adapting the original Record to the inherited empirical-selection verifier.

The original fields are subsequently checked at `qblock_chain5.py:258–261`, including Claude's successor-root correction.

I do not find another original measurement field silently overwritten by the adaptation.

However, the checks must be reordered to implement the normative rejection semantics, and the original Record must remain the one persisted and hashed.

Importantly, the implementation calls `verify_record()`, not `advance()`. It therefore does not accidentally enforce the inherited requirement that the forced successor was observed in the measured histogram. Design B intentionally has no such requirement.

### **3.3 Distinct legitimate evidence histories**

A REVEAL and a FAIL can have:

- Identical physical successors.
- Different evidence-chain tips.
- Different verification flags.
- Different consumed-receipt sets.

That is allowed.

Likewise, alternative valid job identifiers may produce distinct valid evidence records.

The error in P0-C5-02 is not that legitimate forks exist. The error is that replay can normalize different supplied outer bytes into the same reconstructed commitment.

## **4. Disposition of the fourteen previous Design B findings**

I checked the previous review at the same pinned repository commit:

`handoff/raw/RAW_DesignB_Review_ContractV05_ChatGPT_2026-12-16.md`

The status below concerns the actual finding, not merely whether its subject appears in documentation.

| Previous finding                                    | Disposition        | Evidence at this commit                                                                                                  |
| --------------------------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| P1-Q5-01 — Genesis schedule grinding                | **MEASURED**       | Measured on Chain5 over 2,000 trials per condition. Registration enforcement remains absent.                             |
| P1-Q5-02 — Beacon grinding and equivocation         | **OPEN**           | Callback unauthenticated; no beacon identity or conflict-specific handling.                                              |
| P1-Q5-03 — Missing-pulse fallback grinding          | **CLOSED IN CODE** | Both closing kinds require the scheduled pulse; no replacement-index fallback. Outage and suppression risks remain.      |
| P1-Q5-04 — Selective verification                   | **MEASURED**       | Synthetic diagnostic reports a target-only VERIFIED subset. Reporting restrictions remain essential.                     |
| P1-Q5-05 — Selective stopping                       | **OPEN**           | No registered horizon, public experiment census or enforced stopping rule.                                               |
| P1-Q5-06 — Measurement-window enforcement           | **STATED ONLY**    | Correctly excluded from core VERIFIED semantics; no external timing checker is supplied.                                 |
| P1-Q5-07 — Hardware retries, reuse and fabrication  | **OPEN**           | Per-history receipt uniqueness exists; provenance, attempt completeness and global reuse remain unverified.              |
| P1-Q5-08 — Competing evidence histories             | **STATED ONLY**    | Legitimate forks are intentional; no authoritative experiment-log or settlement mechanism is established.                |
| P1-Q5-09 — Experiment and beacon aliases            | **OPEN**           | First tip does not bind the beacon; no external Registration record exists.                                              |
| P1-Q5-10 — Original successor-root bypass           | **CLOSED IN CODE** | Original root compared at lines 260–261; dedicated test at lines 499–508. Run note reports mutant m33 killed.            |
| P0-Q5-11 — Canonical byte-commitment interpretation | **OPEN**           | Contract interpretation is correct, but double lookup permits normalization; FAIL framing and reason semantics disagree. |
| P2-Q5-12 — Integer overflow                         | **OPEN**           | Upper-bound, exact-type and checked-schedule validation missing.                                                         |
| P2-Q5-13 — Negligible modulo bias                   | **STATED ONLY**    | Algorithm retains the intended modulo reduction; the analytic limitation is correctly documented, not eliminated.        |
| P2-Q5-14 — Downstream evidence-tip grinding         | **STATED ONLY**    | Correct exclusion from physical successor; downstream consumers and settlement are not independently audited here.       |

### **Overall count**

# **2**

Closed

# **2**

Measured

# **4**

Stated

# **6**

Open

# **14**

Total

A measured vulnerability is not necessarily a repaired vulnerability. P1-Q5-01 illustrates this distinction particularly well.

# **Part 2 — Reconciliation of the Quantum dimension scores**

## **1. My revised score**

Grok and I were effectively evaluating different things.

My earlier 8.1 gave too much credit to the quality of the proposed architecture, registered experiments, formal reasoning and planned integration. Grok gave considerably more weight to demonstrated, independently verifiable integration.

For a project-level scorecard, Grok's interpretation is closer to the correct standard.

We should score what the project has established at the pinned commit, not what its architecture should establish when completed.

Previous ChatGPT score

# **8.1/10**

Revised ChatGPT score

# **5.1/10**

DimensionGrok / ChatGPT

Hardware evidence

4 / **4**

Ledger integration

5 / **5.5**

Adversarial integrity

3 / **4.5**

Reproducibility

6 / **6.5**

Grok

ChatGPT, revised

Equal weighting gives an unrounded revised score of 5.125. Grok's scores refer to the earlier commit; my scores refer to the pinned landed chain-5 commit.

Under the project's lower-reviewer-score policy, the official scorecard row should remain **4.0/10** until Grok reassesses the new commit.

My revised score should not be substituted for a second independent review.

## **2. Hardware evidence — 4.0/10**

I agree with Grok.

The previously registered hardware experiments are scientifically useful. They do not establish an integrated physical-hardware-to-quantum-block pipeline under this contract.

The strongest argument for Grok's score is the pinned run note's explicit statement that **no hardware run has used a quantum block**.

Synthetic measurement records establish that verification can be computed. They do not establish that an admitted histogram came from a quantum processor.

A higher score requires an actual registered chain run in which the hardware provenance and complete attempt accounting can be independently checked.

## **3. Ledger integration — 5.5/10**

The project deserves meaningful credit for:

- Canonical inherited measurement Records.
- State-root verification.
- Explicit REVEAL and FAIL transitions.
- Two evidence-tip commitments.
- Receipt consumption.
- Deterministic chain replay.
- Advancement of the physical model through unsuccessful measurement heights.

The strongest argument for Grok's 5 is that this remains a specialized quantum-region chain rather than demonstrated end-to-end integration with the project's authoritative ledger and settlement apparatus.

The wire-format disagreement and double-lookup normalization defect also prevent awarding mature interoperability credit.

There is a deeper distinction: Design B integrates measurement **verification** into the ledger, but does not make measurement outcomes causally determine the physical successor.

## **4. Adversarial integrity — 4.5/10**

The increase over Grok's 3 is justified by three developments:

1. The conditional physical-steering resistance of Design B has a short, convincing induction proof.
2. The landed implementation excludes producer-variable evidence from the successor hash.
3. The residual schedule-grinding attack has been measured and agrees with its analytic prediction.

The strongest argument for Grok's 3 is that the attacked system is still missing the very registration and authenticated-beacon enforcement needed to make its main guarantee operationally meaningful.

A producer who can retrospectively select a schedule can still obtain a favorable first transition with probability approaching one. The fact that the per-height attack was removed is not sufficient to establish whole-experiment adversarial integrity.

The newly identified canonical replay defect also warrants a substantial penalty.

## **5. Reproducibility — 6.5/10**

The recorded 87-test result, corrected mutant runner, 33 reported mutant kills, golden artifact regeneration and explicit schedule-grinding experiment justify moderate credit.

The strongest argument for Grok's 6 is that:

- I have not independently rerun those results.
- The golden artifact's successful regeneration is not equivalent to independent second-language verification.
- The steering experiment does not satisfy the full paired-comparison requirement.
- The contract and canonical byte layout still disagree.
- The registered external evidence needed for hardware replay has not yet been produced.

The project has a promising reproducibility culture. That is different from complete reproducibility of this particular protocol.

## **6. Ordered path to a 9/10 Quantum dimension**

The following are acceptance gates, not merely development suggestions.

| Priority | Required achievement             | Test demonstrating completion                                                                                                                                                                    |
| -------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1        | Canonical protocol closure       | Every required vector, including conflicting lookup, original-byte hashing, invalid framing, type bounds and compound rejection order, passes in two implementations.                            |
| 2        | Prospective registration         | A registration publicly recorded before its first selecting pulse is accepted; an otherwise identical retrospectively presented registration is rejected despite valid historical beacon values. |
| 3        | Authenticated beacon replay      | Independent validators authenticate archived pulses, reject substituted values, distinguish missingness and authentication failure, and suspend on authenticated conflict.                       |
| 4        | Genuine adversarial experiments  | Run 200 or more paired trials per registered condition using distinct actual candidate records. Assert per-height physical equality, not just equal aggregate target share.                      |
| 5        | Independent verifier             | A second implementation reproduces all canonical accepted bytes, registration commitments, tips, states, counters, receipt sets and rejection identifiers.                                       |
| 6        | Hardware integration milestone   | Complete Registration A: twenty consecutive registered heights, at least eighteen authenticated first-attempt passing REVEALs, and full accounting of all twenty heights.                        |
| 7        | Independent hardware audit       | An auditor independently obtains or authenticates every provider job, raw histogram, circuit mapping, execution status and timing record; all registered attempt decisions reproduce.            |
| 8        | Authoritative ledger integration | Demonstrate a quantum-region transition being committed to the main ledger, with atomic crash recovery and independent validation of the corresponding physical state root.                      |
| 9        | Settlement and fork safety       | Competing evidence histories or experiment aliases cannot produce duplicate settlement. Test identical provider receipts across branches and registrations.                                      |
| 10       | External replication             | Repeat the frozen hardware protocol under independently operated audit infrastructure, reporting every registration and all failed or abandoned attempts.                                        |

### **What a 9 requires if the original goal is a quantum-measurement-driven universe**

There is one qualification that cannot be solved by accumulating more tests of Design B.

If the Quantum dimension is intended to measure whether physical quantum measurements **causally determine the ledger's state transitions**, Design B alone cannot satisfy that goal.

A 9 on that stronger definition requires a separately validated protocol in which the authentic measurement is a causal input and the producer cannot select among alternative measurements without violating an independently enforced rule.

That could be investigated under Design C or another appropriately constrained design. It should not be represented as an accomplishment of chain 5.

# **Part 3 — CONTRACT_QuantumBlock v0.6**

FILE: docs/contracts/CONTRACT_QuantumBlock_v0.6.md

```
# CONTRACT_QuantumBlock v0.6

Date: 2026-12-16
Author: ChatGPT
Status: PROPOSED
Registration A: NOT FROZEN
Chain version: 5
Registration format version: 1
Design: B — Beacon schedule
Reference commit: 37d562091f8aeabf43600468570768f654d65759

## Changes since v0.5

This contract supersedes CONTRACT_QuantumBlock_v0.5.md for
future chain-5 implementation and registered experiments.

Existing chain-5 hash domains and the landed REVEAL and FAIL
wire formats are preserved. Registration is an additional
admission layer, not an additional physical transition.

The following rules are changed or added:

- 1.14: Distinguishes registered admission from unregistered
  core replay.
- 2.1.3: Strict constructor and decoder type requirements.
- 2.2.1: Adds registration, beacon, policy and attempt hash
  domains.
- 2.3.1, 2.3.10–2.3.14: Registered construction, immutable
  configuration and registration-qualified chain identity.
- 2.4.3–2.4.8: Checked arithmetic and registered horizon.
- 2.5.2–2.5.4: Strict successor-function input validation.
- 2.6.1–2.6.4: Corrects REVEAL layout to include the landed
  explicit kind byte. Total length 664 bytes.
- 2.7.1–2.7.4: Corrects FAIL layout to include the landed
  explicit kind byte. Total length 129 bytes.
- 2.7.7–2.7.10: Clarifies opaque reason codes and prohibits
  measurement sidecars on FAIL.
- 2.8.7: Explicitly defines parent binding after FAIL.
- 2.9.1–2.9.9: Original-byte replay and single beacon lookup.
- 2.10: New canonical Registration record.
- 3.0: Normative admission order.
- 3.1–3.10: Exact rejection classes, checked bounds, original
  input validation and typed beacon-adapter outcomes.
- 3.11: Canonical FAIL admission.
- 3.12.7–3.12.9: Prohibits byte normalization and multiple
  beacon observations during one admission.
- 3.13.9–3.13.10: Registered state accounting.
- 3.14.5: Immutable admitted state.
- 3.16: Registration admission and external evidence.
- 4.2 and 4.3: Prospective registration and authenticated
  beacon assumptions.
- 4.4.5 and 4.5.5: Public experiment-log and attempt accounting.
- 5.3.9: Registered denominator and missingness.
- 6.1–6.5: Registered hardware policy, reporting and withdrawal
  criteria.
- 6.6: What a hardware run under this contract would and
  would not show; proposed Registration A.
- 7.1–7.8: Updated conformance requirements and additional
  regression tests.
- 7.9: Registration and hardware-accounting vectors.

Surviving rule numbers retain their prior meanings.
Where a clause is expanded, its original obligation remains
unless this changes list expressly identifies a replacement.

The landed v0.5 implementation is not presumed to satisfy
this contract merely because it is identified as chain 5.

No hardware experiment is cleared by the publication of this
proposed contract.

## 1. Scope and non-claims

1.1. Chain 5 represents a registered quantum region whose
boundary state is one charge-neutral basis of the inherited
four-site Schwinger model.

1.2. An admitted REVEAL or FAIL advances quantum height by
one and model time by two inherited ticks.

1.3. REVEAL establishes numerical acceptance of supplied
measurement evidence. FAIL advances without establishing
that acceptance.

1.4. The physical successor MUST depend exclusively on the
scheduled beacon value, current basis and quantum height
under the fixed reference model.

1.5. The physical successor MUST NOT depend on:

- Measurement histogram or measurement digest.
- Job identifier, backend or circuit identifier.
- Calibration information.
- Previous record hash.
- Genesis seed.
- Failure reason.
- Record kind.
- Publication time.
- Verification status.
- Producer or witness identity.
- Registration hash or experiment identity.

The registration determines which schedule is authorized.
It does not introduce another input into the successor
function.

1.6. COMMIT records and per-height timing-witness receipts
MUST NOT be admitted as chain-5 advancing records.

External evidence used for registration or scientific
interpretation does not constitute an advancing record.

1.7. Two valid histories with identical initial physical
basis, reference model, schedule and canonical beacon values
MUST have identical physical bases at every common height.

1.8. Distinct valid evidence histories need not have
identical evidence tips, verification flags or consumed
receipt sets.

1.9. Numerical verification does not authenticate quantum
hardware provenance.

1.10. The measurement does not causally determine the
physical successor in Design B.

1.11. This contract does not establish quantum advantage,
quantum-generated consensus randomness, trustless hardware
provenance, Byzantine consensus, or resistance to a
manipulated beacon or retrospectively chosen schedule.

1.12. Chains 3 and 4 remain independently replayable and
unchanged. Their advancing records are not chain-5 records.

1.13. Thresholds and fixtures specified here are inherited
parameters, analytic quantities or proposed requirements,
not claims of newly observed hardware performance.

1.14. Implementations MAY retain unregistered chain-5 core
replay for historical records, local development and
synthetic fixtures.

Such replay MUST be explicitly identified as unregistered.
It MUST NOT qualify for Registration A, prospective
trajectory claims or authenticated hardware clearance.

## 2. Records and encoding

### 2.1. Common encoding

2.1.1. All encoded integers are unsigned little-endian.

2.1.2. Every fixed-width field has its declared width.
Reject undefined padding, truncation and trailing bytes.

2.1.3. Typed constructors MUST reject booleans and
nonintegers in integer fields, integers outside their
declared ranges, and incorrectly sized or incorrectly typed
byte fields.

A Python implementation MUST require type(x) is int for
integer fields and type(x) is bytes for fixed-width binary
fields. Equivalent strict requirements apply in other
languages.

Record decoders accept immutable byte sequences, not
implicit text encodings.

No serialization operation may silently wrap or truncate
an integer, pad a digest or reinterpret a boolean.

2.1.4. H is the inherited personalized BLAKE2b-256 helper.
Every H result is exactly 32 bytes.

2.1.5. The notation || means concatenation.
LE32(x) and LE64(x) are canonical unsigned encodings.

Define:

    U32_MAX = 2^32 - 1
    U64_MAX = 2^64 - 1

2.1.6. Inherited Genesis, Manifest, Record, state-root,
reference-weight and statistics encodings and semantics
remain unchanged except for the explicitly specified
chain-5 successor adaptation.

### 2.2. Hash domains

2.2.1. Use the following exact ASCII personalization
values:

| Identifier | Personalization |
| --- | --- |
| P_START5 | st-qb-c5-start |
| P_SELECT5 | st-qb-c5-select |
| P_REVEAL5 | st-qb-c5-reveal |
| P_FAIL5 | st-qb-c5-fail |
| P_REG6 | st-qb-c6-reg |
| P_BEACON6 | st-qb-c6-beacon |
| P_POLICY6 | st-qb-c6-policy |
| P_ATTEMPT6 | st-qb-c6-attempt |

2.2.2. Each personalization fits the sixteen-byte inherited
limit.

2.2.3. Implementations MUST NOT truncate, replace or
reinterpret these ASCII bytes.

2.2.4. Golden vectors MUST include the exact domain bytes
and independently reproduced hash results.

### 2.3. Genesis and initial chain state

2.3.1. The unregistered core constructor remains:

    Chain5.start(
        genesis,
        manifest,
        pulse_lookup,
        start_pulse,
        stride
    )

Its result is not eligible for a registered hardware claim.

The registered constructor is conceptually:

    Chain5.start_registered(
        genesis,
        manifest,
        registration_bytes,
        beacon_descriptor_bytes,
        experiment_policy_bytes,
        registration_evidence,
        authenticated_beacon_adapter
    )

The registered constructor obtains schedule parameters only
from the admitted Registration. It accepts no overriding
schedule arguments.

2.3.2. start_pulse is a uint64.

2.3.3. stride is a positive uint64.

2.3.4. The initial outer tip remains:

    H(
        P_START5,
        genesis.hash()
        || LE64(start_pulse)
        || LE64(stride)
    )

2.3.5. The initial inner quantum tip remains genesis.hash().

2.3.6. The initial basis is inherited VACUUM, basis 5.

2.3.7. Initial height, verified count and unverified count
are zero.

2.3.8. The initial consumed-receipt set is empty.

2.3.9. Genesis MUST commit the supplied canonical Manifest
and the approved inherited model.

2.3.10. Schedule parameters, genesis, manifest, registered
horizon, beacon identity and registration identity MUST NOT
change within an admitted registered history.

2.3.11. The legacy first-tip formula does not itself bind
the beacon identity. Registered admission SHALL bind it
through the Registration record.

2.3.12. The externally meaningful identity of a registered
chain is:

    (registration_hash, outer_chain_tip)

An application MUST NOT identify a registered chain using
only its legacy outer tip.

Registration-qualified identity preserves the existing
chain-5 record hashes while preventing an application from
equating differently registered beacon policies.

2.3.13. A registered chain MUST carry the admitted immutable
Registration or its independently verified commitment and
configuration.

2.3.14. Core initialization MAY occur prospectively after
public registration but before the first selecting pulse
has appeared.

Such initialization is provisional with respect to the
prospective-publication gate until the publication ordering
relative to the first selecting pulse can be independently
established.

No admitted registered height may precede successful
completion of that gate.

### 2.4. Scheduled selecting pulse

2.4.1. The first advancing height is one.

2.4.2. For height h:

    sel(h) = start_pulse + h * stride

2.4.3. Check all arithmetic before beacon lookup or
serialization.

For positive stride, a suitable precondition is:

    1 <= h <= U64_MAX

    h <= (U64_MAX - start_pulse) // stride

2.4.4. Reject an unrepresentable selecting index.
No wrapping, saturation or alternative index is permitted.

2.4.5. Use the canonical 64-byte beacon value for exactly
sel(h).

2.4.6. No missing, malformed, unauthenticated or conflicting
pulse may be replaced by another pulse, local randomness,
zero bytes or producer-selected evidence.

2.4.7. A missing scheduled pulse prevents both record kinds
from advancing that height.

2.4.8. For registered chains:

    1 <= h <= registration.horizon

An otherwise valid transition beyond the registered
horizon MUST be rejected.

### 2.5. Forced successor

2.5.1. Public function:

    forced_successor5(pulse_value, basis, height)

2.5.2. pulse_value MUST be an immutable byte string of
exactly 64 bytes.

2.5.3. basis MUST be an integer belonging to:

    (3, 5, 6, 9, 10, 12)

This is the canonical ordered neutral basis sequence.

2.5.4. height MUST be a positive uint64.

2.5.5. Obtain exact nonnegative integer weights from the
inherited reference-weight function for the input basis.

2.5.6. The weights sum to:

    D = 1_000_000

2.5.7. Compute:

    digest = H(
        P_SELECT5,
        pulse_value
        || LE64(height)
        || LE32(basis)
    )

    j = unsigned_little_endian(digest[0:8]) mod D

2.5.8. Starting with cumulative weight zero, traverse the
canonical neutral sequence. Add the corresponding weight
and return the first basis whose cumulative weight
strictly exceeds j.

2.5.9. A zero-weight basis MUST NOT be returned.

2.5.10. No additional input may enter the selection hash.

2.5.11. Under suitable beacon and hash assumptions, the
successor follows the quantized reference distribution,
subject to modulo reduction.

2.5.12. Modulo reduction is not mathematically uniform.
For a uniform uint64 input its residue-distribution total
variation distance from exact uniformity is at most:

    D / (4 * 2^64)

For D = 1,000,000 this bound is approximately 1.36e-14.

2.5.13. REVEAL and FAIL from the same physical state,
height and canonical beacon value MUST select the same
basis.

### 2.6. REVEAL record

2.6.1. REVEAL uses magic QCR5, uint32 version 1 and uint8
kind value 1.

2.6.2. Canonical struct:

    <4sIB32sQQ64s543s

2.6.3. Exact layout:

| Offset | Length | Type | Field |
| ---: | ---: | --- | --- |
| 0 | 4 | bytes | QCR5 |
| 4 | 4 | uint32 | Version 1 |
| 8 | 1 | uint8 | Kind 1 |
| 9 | 32 | bytes | prev_head |
| 41 | 8 | uint64 | height |
| 49 | 8 | uint64 | select_index |
| 57 | 64 | bytes | select_value |
| 121 | 543 | bytes | Inherited Record |

2.6.4. Total canonical length: 664 bytes.

The 663-byte format stated in v0.5 does not describe the
landed chain-5 format and is not admitted by this contract.

2.6.5. The embedded Record MUST retain the original
canonical 543 bytes submitted for admission.

2.6.6. The outer record hash is:

    H(P_REVEAL5, original_reveal_bytes)

2.6.7. REVEAL requires the inherited three Sidecars:
logical circuit, executed circuit and calibration evidence.

### 2.7. FAIL record

2.7.1. FAIL uses magic QCF5, uint32 version 1 and uint8
kind value 2.

2.7.2. Canonical struct:

    <4sIB32sQQ64sII

2.7.3. Exact layout:

| Offset | Length | Type | Field |
| ---: | ---: | --- | --- |
| 0 | 4 | bytes | QCF5 |
| 4 | 4 | uint32 | Version 1 |
| 8 | 1 | uint8 | Kind 2 |
| 9 | 32 | bytes | prev_head |
| 41 | 8 | uint64 | height |
| 49 | 8 | uint64 | select_index |
| 57 | 64 | bytes | select_value |
| 121 | 4 | uint32 | reason_code |
| 125 | 4 | uint32 | successor_basis |

2.7.4. Total canonical length: 129 bytes.

The 128-byte format stated in v0.5 is not the landed
format and is not admitted by this contract.

2.7.5. successor_basis is represented by uint32.

2.7.6. The outer record hash is:

    H(P_FAIL5, original_fail_bytes)

2.7.7. Any canonical uint32 reason_code is valid opaque
core metadata. No code independently establishes that an
asserted external event occurred.

2.7.8. A registered experiment MAY restrict reason codes
for its own admission profile and define corroborated
external failure classifications.

Such restrictions do not change the core successor.

Registration A requires reason_code = 0 for all FAILs.

2.7.9. FAIL consumes no measurement receipt. Separately
archived unsuccessful measurements are experiment metadata.

2.7.10. FAIL MUST be framed with no inherited Sidecars.
A caller-supplied sidecar object is rejected, not ignored.

### 2.8. Evidence-chain identity

2.8.1. Outer prev_head identifies the preceding outer tip.

2.8.2. An embedded Record's parent_hash identifies the
preceding inner quantum tip.

2.8.3. After REVEAL:

    quantum_tip = H(P_BLOCK, original_embedded_record)

where P_BLOCK is the inherited Record hash domain.

2.8.4. After FAIL:

    quantum_tip = H(P_FAIL5, original_fail_bytes)

2.8.5. After either closing kind, chain_tip is the hash of
the original serialized outer record.

2.8.6. Neither inner nor outer tip determines the
chain-5 physical successor.

2.8.7. Following FAIL, the parent_hash of the next valid
embedded Record MUST equal the preceding FAIL hash, and
its parent_state_root MUST identify the physical basis
selected by that FAIL.

The parent need not itself be an inherited measurement
Record. A verifier MUST NOT search backwards for the last
REVEAL and substitute its hash.

### 2.9. Replay encoding

2.9.1. Preserve unregistered replay:

    replay(
        genesis,
        manifest,
        records,
        pulse_lookup,
        start_pulse,
        stride
    )

Provide registered replay:

    replay_registered(
        genesis,
        manifest,
        registration_bytes,
        beacon_descriptor_bytes,
        experiment_policy_bytes,
        registration_evidence,
        records,
        authenticated_beacon_adapter
    )

2.9.2. records is an ordered sequence of pairs:

    (original_outer_record_bytes, sidecars_or_none)

2.9.3. REVEAL requires its Sidecars. FAIL requires None.

2.9.4. Ordinary byte append and replay use the same
admission kernel.

An API that builds a new record MUST serialize it once
and submit those bytes to that kernel.

An internal prevalidated immutable pulse snapshot MAY be
passed to the kernel so that building and admission
constitute one logical lookup operation.

2.9.5. Reject rather than repair incorrect original
parent, height, selecting index, selecting value, successor,
root or other constrained field.

2.9.6. Commit every accepted original outer record and
embedded Record using the specified hash domains.

2.9.7. Preserve admissible variable evidence exactly,
irrespective of its effect on physical state.

2.9.8. Distinct accepted evidence histories receive
commitments to their actual bytes, subject to cryptographic
collision resistance. No finite-length hash is asserted
to be mathematically injective.

2.9.9. One logical admission MUST use one immutable
resolved beacon value for the scheduled index. No subsequent
lookup may replace it during validation, hashing or state
construction.

### 2.10. Registration record

#### 2.10.1. Purpose

A Registration declares one experiment, one genesis, one
beacon namespace, one schedule, one horizon and one frozen
experimental policy.

It is an admission prerequisite for registered experiments,
not an advancing quantum record.

Its existence alone does not prove its public age.

#### 2.10.2. Encoding

Magic: QRG6.
Version: uint32 value 1.

Canonical struct:

    <4sI32s32s32sQQQQ64s32s

Exact layout:

| Offset | Length | Type | Field |
| ---: | ---: | --- | --- |
| 0 | 4 | bytes | QRG6 |
| 4 | 4 | uint32 | Version 1 |
| 8 | 32 | bytes | experiment_id |
| 40 | 32 | bytes | beacon_id |
| 72 | 32 | bytes | genesis_hash |
| 104 | 8 | uint64 | start_pulse |
| 112 | 8 | uint64 | stride |
| 120 | 8 | uint64 | horizon |
| 128 | 8 | uint64 | anchor_index |
| 136 | 64 | bytes | anchor_value |
| 200 | 32 | bytes | policy_digest |

Canonical length: 232 bytes.

There are no optional or variable-length fields, padding
or extension bytes.

All typed constructor and decoder requirements from
section 2.1 apply.

#### 2.10.3. Registration hash

    registration_hash = H(
        P_REG6,
        original_registration_bytes
    )

The checker MUST hash exactly the supplied canonical
Registration bytes.

#### 2.10.4. Experiment identity

experiment_id is a nonzero, fixed 32-byte identifier.

It MUST be allocated in the registered public experiment
namespace before the selecting schedule becomes eligible.

The authoritative experiment registry MUST associate that
identifier with exactly one Registration hash.

A display name, repository branch name or mutable document
URL is not an experiment identity.

Distinct experiment IDs do not prove statistically
independent experiments. All related registrations remain
part of the public experiment census.

#### 2.10.5. Beacon identity

The frozen BeaconDescriptor is an exact published byte
artifact.

    beacon_id = H(
        P_BEACON6,
        beacon_descriptor_bytes
    )

The descriptor MUST specify:

- Beacon protocol and source.
- Stable beacon namespace or chain identity.
- Definition of pulse index.
- Extraction rule producing the canonical 64-byte value.
- Authentication algorithm and trust roots.
- Authorized key rotation and certificate policy.
- Authenticated pulse-publication evidence.
- Archive and conflict handling.
- Verification adapter version.
- Any assumptions about unpredictability and operator trust.

The actual descriptor bytes, not merely an endpoint name
or website, are committed.

A descriptor is accepted only under an independently
approved beacon trust policy. An experiment producer cannot
authorize an arbitrary beacon by writing a descriptor for it.

#### 2.10.6. Genesis commitment

    registration.genesis_hash == genesis.hash()

The Genesis commitment transitively binds the inherited
Manifest and model commitments.

The full canonical Genesis and Manifest artifacts MUST
remain available.

#### 2.10.7. Schedule and horizon

Require:

    0 <= start_pulse <= U64_MAX

    1 <= stride <= U64_MAX

    1 <= horizon <= U64_MAX

    horizon <= (U64_MAX - start_pulse) // stride

The first selecting index is:

    first_select = start_pulse + stride

The final selecting index is:

    final_select = start_pulse + horizon * stride

The complete horizon MUST be representable before accepting
the Registration.

#### 2.10.8. Anchor pulse

Require:

    0 <= anchor_index < first_select

The anchor_value MUST equal the authenticated canonical
64-byte beacon value for anchor_index, under beacon_id.

The anchor value is included in the original Registration
bytes and consequently in registration_hash.

Subject to the anchor value being unavailable and
unpredictable before its authentic release, this provides
a lower bound on the age of the Registration: it could not
ordinarily have been constructed with that value before
the anchor became known.

This is not an upper bound on Registration age.

An old authentic anchor can be inserted into a newly
constructed retrospective Registration. Therefore the
anchor does not dispense with the prospective-publication
requirement.

#### 2.10.9. Experiment policy commitment

The frozen ExperimentPolicy is an exact published byte
artifact.

    policy_digest = H(
        P_POLICY6,
        experiment_policy_bytes
    )

The policy MUST identify:

- Applicable contract and implementation versions.
- Experiment identity and scientific or operational purpose.
- Horizon and stopping rule.
- Hardware backend and authorization policy.
- Logical circuit and transpilation policy.
- Shot count and numerical acceptance predicate.
- Measurement window and authoritative timing source,
  when applicable.
- Job-attempt count and retry policy.
- Provider provenance and complete-attempt-log requirements.
- Authoritative experiment log.
- Publication deadlines.
- Failure and missingness classifications.
- Reporting and withdrawal rules.
- Applicable conformance evidence.

The exact policy artifact and its semantic interpretation
MUST be frozen together.

The checker MUST NOT accept an unrecognized policy profile
merely because its digest matches.

In this proposed contract the hardware profile is
Registration A, specified in section 6.6.

#### 2.10.10. Publication proof

Registration bytes and committed policy artifacts MUST
be publicly available before the first selecting pulse
becomes available.

The public registration evidence MUST authenticate the
exact registration_hash and identify the public
publication event.

A claimed timestamp inside a Registration, a Git author
date, a locally generated commit hash, a file creation time
or an unauthenticated producer statement does not satisfy
this requirement.

The evidence requirements are defined in section 3.16.

## 3. Admission rules and rejection identifiers

### 3.0. Normative ordering

The following are public conformance identifiers.

Implementations MAY use internal exceptions, provided their
external rejection mapping is deterministic and unambiguous.

The first failed rule in the ordered sequence below
determines the public rejection identifier.

Unexpected environment failures are separately reported
operational errors. They MUST NOT be counted as successful
validation or as the rejection of a different condition.

For byte-level advancement:

1. Check input abstraction and recognized outer magic.
2. Check exact recognized-kind length, version, kind byte
   and canonical encoding.
3. Check next-height representability.
4. Check stored outer height.
5. Check registered horizon.
6. Check scheduled-index representability.
7. Check original outer parent.
8. Check original selecting index.
9. Resolve and authenticate one scheduled beacon value.
10. Compare original stored selecting value.
11. Check record-kind sidecar framing.
12. Apply kind-specific admission rules in the order below.
13. Compute new state and original-byte commitments.
14. Publish or persist the advancement atomically.

REVEAL kind-specific order:

1. Parse original embedded Record.
2. Check embedded height.
3. Check embedded parent.
4. Check receipt reuse.
5. Recompute and check numerical acceptance.
6. Check original verdict.
7. Check original forced successor.
8. Check original forced successor root.
9. Verify remaining inherited quantum constraints.

FAIL kind-specific order:

1. Check canonical reason and applicable registered policy.
2. Check original forced successor.

Typed constructors perform format and type checks before
producing bytes. These constructor checks do not authorize
bypassing byte admission.

Registration admission has the separate order specified
in section 3.16.

3.0.1. A test targeting a later rule MUST satisfy all
earlier rules unless expressly testing rejection precedence.

3.0.2. Compound mutations MUST receive the first applicable
identifier, not an arbitrary later rejection.

3.0.3. An internal error message MUST NOT be parsed as
the sole means of identifying a normative rejection.

### 3.1. C5-GENESIS

3.1.1. Reject a malformed or noncanonical inherited Genesis.

3.1.2. Reject a Manifest that disagrees with the Genesis
manifest commitment.

3.1.3. Reject a Genesis containing an incorrect model
commitment.

3.1.4. Reject malformed inherited Manifest encodings,
including invalid or repeated circuit indices.

Constructor, serialization and inherited validation errors
establishing one of these defects MUST map to C5-GENESIS.

### 3.2. C5-SCHEDULE

3.2.1. Reject a start_pulse outside uint64.

3.2.2. Reject stride outside positive uint64.

3.2.3. Reject schedule fields supplied as nonintegers,
including booleans.

3.2.4. Reject schedule substitution within a registered
history.

### 3.3. C5-FORMAT

3.3.1. Reject incorrect length for a recognized record kind.

3.3.2. Reject unsupported format version.

3.3.3. Reject a kind byte inconsistent with recognized
record magic, truncation, trailing bytes or noncanonical
encoding.

3.3.4. Reject invalid typed record arguments before pack
or serialization can reinterpret them.

Public APIs MUST translate predictable input-format
serialization errors to the appropriate rejection rather
than leaking uncontrolled implementation exceptions.

### 3.4. C5-KIND

3.4.1. Reject advancing record magic other than QCR5 or QCF5.

3.4.2. Reject COMMIT, timing-witness and historical chain
records as chain-5 advancing records.

QRG6 is recognized only by the Registration admission
interface, not by advancing append.

### 3.5. C5-HEIGHT

3.5.1. Require:

    outer.height == current.quantum_height + 1

3.5.2. Reject repeated or skipped heights.

3.5.3. For REVEAL, require:

    embedded_record.height == outer.height

Apply this check explicitly before invoking the inherited
measurement verifier.

### 3.6. C5-OVERFLOW

3.6.1. Reject unrepresentable next quantum height.

3.6.2. Reject selecting-index multiplication or addition
that leaves uint64.

3.6.3. All declared counters and encoded integers remain
representable.

3.6.4. Rejected overflow MUST NOT invoke the beacon
adapter, even with an unwrapped out-of-range index.

3.6.5. Bounds MUST be checked using nonwrapping arithmetic
or division-based preconditions equivalent to section 2.4.

### 3.7. C5-PARENT

3.7.1. Require:

    outer.prev_head == current.chain_tip

3.7.2. Compare the original stored field before computing
a new tip.

3.7.3. For REVEAL, explicitly require:

    embedded_record.parent_hash == current.quantum_tip

3.7.4. An otherwise valid record from a different evidence
fork is not appendable unless rebuilt for the current
parent and independently satisfies every admission rule.

### 3.8. C5-SELECT-INDEX

3.8.1. Require:

    outer.select_index == sel(outer.height)

3.8.2. No producer-selected alternative selecting index
is accepted.

3.8.3. The lookup uses the independently computed index,
not an unchecked submitted index.

### 3.9. Beacon checks

3.9.1. C5-PULSE-MISSING: the scheduled pulse is unavailable
according to the approved adapter.

3.9.2. C5-BEACON-FORMAT: the supplied canonical pulse is
not an immutable 64-byte value.

3.9.3. C5-BEACON-MISMATCH: the original outer select_value
differs from the independently obtained canonical value.

3.9.4. C5-BEACON-CONFLICT: the approved adapter establishes
conflicting authenticated values for one pulse identity.

Suspend affected registered admission. The validator MUST
NOT choose whichever value favors the producer.

3.9.5. No lookup failure authorizes pulse substitution.

3.9.6. A raw callback returning 64 bytes does not establish
beacon provenance.

Registered replay requires an authenticated adapter
approved under the frozen BeaconDescriptor and external
trust policy.

3.9.7. C5-BEACON-AUTH: the adapter cannot authenticate
purported pulse evidence or its identity.

3.9.8. C5-BEACON-ERROR: unexpected operational adapter
failure that is not established pulse missingness,
malformation, authentication failure or conflict.

A Python implementation MUST NOT catch every Exception and
translate it into C5-PULSE-MISSING.

3.9.9. The adapter MUST distinguish these outcomes through
typed results or documented typed errors.

3.9.10. Cache or otherwise retain the single immutable
resolved value throughout one logical admission.

Known authenticated conflicts suspend the registration
even if one of the conflicting values was previously
accepted.

3.9.11. Under unregistered synthetic replay a fixture
adapter MAY provide unauthenticated deterministic pulses.
The result retains its unregistered status.

### 3.10. REVEAL admission

3.10.1. C5-SIDECAR: reject absent or malformed required
Sidecars.

The three artifact byte strings MUST be supplied in the
inherited framing.

3.10.2. C5-RECORD: parse the original embedded Record
using the inherited canonical decoder. Reject malformed
or noncanonical Record bytes.

Apply the embedded height and parent checks in sections
3.5 and 3.7 before the remaining kind-specific checks.

3.10.3. C5-JOB-REUSED: reject when the exact receipt tuple
already belongs to the consumed set:

    (
        record.backend_name,
        record.job_id,
        record.circuit_index
    )

3.10.4. C5-ACCEPTANCE: independently calculate the
statistics of the complete original histogram using the
reference weights for the current physical basis.

Reject invalid histograms or histograms failing the
inherited numerical predicate.

3.10.5. C5-VERDICT: require the original stored verdict
to equal 1.

3.10.6. C5-SUCCESSOR: compute:

    forced = forced_successor5(
        canonical_select_value,
        current.basis,
        outer.height
    )

Require:

    original_record.successor_basis == forced

3.10.7. C5-SUCCESSOR-ROOT: require:

    original_record.successor_state_root
        == qb.state_root(genesis.region_id, forced)

The comparison is against the original stored field.

3.10.8. C5-QUANTUM: verify every remaining applicable
inherited measurement constraint.

A reference implementation MAY adapt qb.Chain.verify_record
as specified in clauses 3.10.9–3.10.15.

Independent implementations MAY check the equivalent
predicates directly.

3.10.9. The temporary inherited chain consists of:

- Original Genesis.
- Original Manifest.
- Current physical basis.
- Current quantum height.
- Current inner quantum tip.
- Current consumed-receipt set.

3.10.10. Compute the inherited empirical successor using:

    qb.select(
        genesis.hash(),
        current.quantum_tip,
        validated_embedded_height,
        genesis.region_id,
        original_record.counts
    )

The recomputed passing histogram has positive neutral
shot count.

Do not let a claimed but unrecomputed neutral_shots field
determine whether the empirical selection is performed.

3.10.11. Construct a temporary copy replacing exactly:

- successor_basis, with the inherited empirical successor.
- successor_state_root, with its inherited state root.

No other original measurement field may be replaced.

3.10.12. Submit that temporary copy and original Sidecars
to the inherited verify_record function.

3.10.13. Temporary adaptation occurs only after the
original forced successor and original root checks.

It MUST NOT substitute for either check.

3.10.14. Remaining inherited constraints include:

- Region identity.
- Parent state root.
- Input basis.
- Model commitment.
- Manifest commitment.
- Registered circuit identity and logical digest.
- Executed circuit digest.
- Calibration digest.
- Required Sidecar content integrity.
- Receipt uniqueness.
- Shot count.
- Complete histogram.
- Neutral-shot count.
- Particle sum.
- Field-energy sum.
- Total-variation numerator.
- Reference denominator.
- Numerical verdict consistency.

The stored fields MUST agree with recomputation.

3.10.15. The temporary empirical successor is an adapter
only. It MUST NOT determine the chain-5 physical state,
replace persisted evidence or enter the admitted inner
or outer record hash.

3.10.16. Chain 5 does not require the forced successor to
have a nonzero observed measurement count.

Do not call inherited advance() as a substitute for the
specified verification adapter.

3.10.17. Persist the original embedded Record unchanged.

3.10.18. Registration A's authenticated attempt policy is
additional to numerical core admission.

A numerically valid REVEAL alone does not establish that
the registration-level attempt policy was satisfied.

### 3.11. FAIL admission

3.11.1. C5-REASON: enforce canonical uint32 reason encoding
and any reason restriction in the admitted experiment
profile.

Unregistered core replay permits all uint32 reason values.

3.11.2. C5-SUCCESSOR: require the original stored FAIL
successor to equal:

    forced_successor5(
        canonical_select_value,
        current.basis,
        outer.height
    )

3.11.3. C5-SIDECAR: reject FAIL framed with measurement
Sidecars. Check this under the common framing rule before
kind-specific validation.

3.11.4. FAIL does not require a passing histogram.

3.11.5. FAIL requires the same valid scheduled pulse and
successor computation as REVEAL.

3.11.6. FAIL does not authorize a new selecting pulse,
retry, height reuse or replacement physical transition.

3.11.7. A FAIL reason is not independent proof of timing,
hardware execution or an external failure cause.

### 3.12. C5-CANONICAL

3.12.1. Decoded records MUST re-encode to the identical
original bytes.

Format defects that prevent canonical decoding use the
applicable earlier C5-FORMAT rejection.

C5-CANONICAL identifies other independently established
violations of byte-commitment integrity.

3.12.2. Compare every constrained stored field with its
independently computed, inherited or registered value.

3.12.3. Preserve every admissible variable evidence field
in its original encoded commitment.

3.12.4. Changing a valid variable field MAY produce a
different valid record on an alternative evidence history.

3.12.5. Hash the alternative's original bytes, not a
normalized or reconstructed version of the original record.

3.12.6. Every committed Sidecar digest MUST match its
supplied artifact.

3.12.7. Byte-path admission computes:

    new_outer_tip = H(
        appropriate_outer_domain,
        original_outer_bytes
    )

It MUST NOT call a public builder that reconstructs those
bytes from a second observation of the environment.

3.12.8. If a logical admission resolves a scheduled pulse
once, all ensuing checks and commitments use that exact
immutable resolution.

3.12.9. Distinct accepted original byte strings MUST NOT
be collapsed into one reconstructed commitment by internal
normalization.

This obligation is distinct from cryptographic collision
resistance.

### 3.13. Successful admission and state accounting

3.13.1. On successful admission:

    basis = forced_successor

    quantum_height = previous_quantum_height + 1

3.13.2. REVEAL increments only verified_count.

3.13.3. FAIL increments only unverified_count.

3.13.4. Update both tips according to section 2.8.

3.13.5. REVEAL adds the original receipt tuple to used.

3.13.6. FAIL preserves used exactly.

3.13.7. At every admitted height:

    quantum_height == verified_count + unverified_count

3.13.8. Model time corresponds to two inherited ticks per
admitted height, including FAIL.

3.13.9. Registered advancement preserves registration_hash
and all registered configuration.

3.13.10. A registered history MUST end at or before its
horizon. C6-HORIZON identifies attempted advancement
beyond that horizon.

Stopping early is not completion of the registered
experiment.

### 3.14. C5-ATOMIC

3.14.1. A rejected admission leaves the complete prior
admitted state unchanged.

3.14.2. Successful admission atomically establishes basis,
height, both tips, counters, receipt set and trajectory
entry.

3.14.3. Where durable storage is implemented, do not
acknowledge advancement while retaining only part of its
required committed records and Sidecars.

3.14.4. Restart and replay reproduce the complete admitted
state under the same configuration and evidence.

3.14.5. Supported public APIs expose immutable admitted
chain states and configuration.

A Python reference MAY use frozen dataclasses and private
validated construction.

This rule protects the supported state-management
interface, not against arbitrary code execution inside
the validator process.

### 3.15. Trajectory

3.15.1. trajectory() provides an ordered entry for every
admitted block:

    (height, successor_basis, verified_flag)

3.15.2. The flag is true for REVEAL and false for FAIL.

3.15.3. Do not omit admitted FAILs or unfavorable outcomes.

3.15.4. Distinguish admitted trajectory entries from
independently reconstructed scheduled states.

3.15.5. Admissible evidence variation MUST NOT change the
physical basis at a fixed height under identical prior
physical state and canonical scheduled pulse.

### 3.16. Registration admission

#### 3.16.1. Admission order

A registered checker applies:

1. Registration format and canonical encoding.
2. Experiment identity syntax.
3. Inherited genesis and manifest validation.
4. Registration genesis commitment.
5. Schedule and horizon validation.
6. BeaconDescriptor and policy digest validation.
7. Approval of the beacon trust policy and experiment
   policy profile.
8. Anchor index and authentication.
9. Public experiment registry and identity checks.
10. Independently authenticated publication evidence.
11. Prospective ordering relative to the first selecting
    pulse.
12. Registration-specific hardware eligibility checks.

A registration with incomplete prospective ordering
evidence may only remain provisional. It MUST NOT support
admitted registered advancement.

#### 3.16.2. C6-REG-FORMAT

Reject incorrect Registration type, length, magic,
version, integer representation or canonical encoding.

The checker MUST re-encode to the original bytes.

#### 3.16.3. C6-REG-ID

Reject a zero experiment_id or an identifier invalid
under the approved external namespace.

#### 3.16.4. C6-REG-GENESIS

Reject if the supplied canonical Genesis hash differs from
registration.genesis_hash.

Inherited malformed Genesis or Manifest checks use
C5-GENESIS.

#### 3.16.5. C6-REG-SCHEDULE

Reject invalid start_pulse, stride, horizon or an
unrepresentable final selecting index.

This includes a schedule whose first selecting index
cannot be represented.

#### 3.16.6. C6-REG-BEACON

Reject if the supplied exact BeaconDescriptor bytes do not
produce registration.beacon_id, or if the registered
beacon trust policy is not independently approved.

The registered adapter MUST use that descriptor.

#### 3.16.7. C6-REG-POLICY

Reject a missing, incorrect, unsupported or semantically
inconsistent ExperimentPolicy.

Reject an incompatible hardware Manifest under the
applicable registered profile.

#### 3.16.8. C6-REG-ANCHOR

Require anchor_index strictly below first_select.

Resolve and authenticate the designated anchor pulse
under the registered beacon policy.

Require exact equality with registration.anchor_value.

Reject an absent or mismatched anchor, an invalid anchor
ordering or unauthenticated anchor evidence.

An independently established authenticated conflict
suspends the affected registration.

#### 3.16.9. C6-REG-DUPLICATE

The authoritative experiment registry MUST establish that
experiment_id is associated with exactly one
registration_hash.

A repeat delivery of the identical Registration is
idempotent, not another experiment.

A conflicting Registration under that same ID is rejected.

Distinct IDs created for successive trials do not erase
earlier IDs or permit retrospective replacement of a
registered experiment.

#### 3.16.10. C6-REG-PUBLICATION

The checker MUST be supplied with independently verifiable
evidence that the exact Registration and its committed
policy artifacts were publicly available.

An approved public append-only log or equivalent trusted
publication attestation MAY supply that evidence.

The publication evidence MUST identify:

- Registry or publication-log identity.
- experiment_id.
- registration_hash.
- Committed artifact identities.
- Authenticated public publication event.
- Verifiable event ordering or time bounds.
- Required signature, inclusion proof or equivalent
  authentication under the approved publication policy.

If public accessibility or the publication event cannot be
established, reject or retain provisional status as
appropriate.

A repository commit MAY be the published artifact.
A commit hash or self-declared Git timestamp alone
is insufficient evidence of public publication.

#### 3.16.11. C6-REG-PROSPECTIVE

Require:

    anchor_release
        <= registration_publication
        < first_selecting_pulse_release

The right-hand inequality is strict.

The selecting pulse MUST NOT already have been available
through an authorized source when the Registration became
public.

Where independently authenticated event ordering is
available, the checker MUST verify this ordering directly.

Where time bounds are used, define:

    anchor_release_interval = [A_min, A_max]

    registration_publication_interval = [R_min, R_max]

    first_select_release_interval = [F_min, F_max]

Require:

    A_max <= R_min

    R_max < F_min

These bounds MUST derive from approved evidence, not from
unverified producer times.

Overlapping uncertain publication and release intervals
do not establish prospective registration.

The condition is checked against the first selecting
pulse, not against the first successful measurement or
first published REVEAL.

The first pulse need not exist when provisional
registration initialization occurs. Its independently
authenticated release evidence MUST be available when
registered advancement is cleared.

#### 3.16.12. What the checker can verify locally

With the required artifacts and trusted verification
inputs, the checker can independently verify:

- Canonical Registration bytes and hash.
- Genesis and Manifest commitments.
- Exact descriptor and policy digests.
- Schedule arithmetic and horizon.
- Anchor index and anchor-value equality.
- Pulse signatures or other registered authenticity proofs.
- Publication-log signatures or inclusion evidence.
- Authenticated publication ordering.
- Experiment identity consistency within the supplied
  authoritative registry view.
- Every chain record, statistic, successor and state root.
- Every local receipt-consumption decision.
- The complete registered acceptance predicate.

#### 3.16.13. What must be provided externally

The checker MUST be told or furnished:

- The authoritative experiment namespace and registry.
- Registry authentication roots and verification policy.
- Which beacon descriptors and trust roots are approved.
- Authentic anchor and selecting-pulse evidence.
- Authentic beacon release ordering or time bounds.
- Authentic public registration-publication evidence.
- The authoritative public experiment census, including
  relevant abandoned and superseded registrations.
- Approved hardware provider and timing-evidence policies.
- Authenticated job evidence and complete attempt-log
  evidence for hardware claims.

The checker cannot derive any of these trust decisions
from a producer-supplied registration hash alone.

A producer cannot satisfy an independent-authentication
requirement merely by declaring its own public key trusted.

#### 3.16.14. Limits of the anchor

Including a canonical unpredictable anchor is evidence
against an excessively early construction date.

It does not prove the upper bound needed to exclude
retrospective schedule grinding.

The prospective-publication evidence supplies that upper
bound.

Neither condition proves that a dishonest beacon operator
did not privately disclose future values early.

Prospective unbiasedness remains conditional on the
registered beacon unpredictability and noncollusion
assumptions.

#### 3.16.15. Registration immutability

An admitted Registration cannot be amended in place.

Changing schedule, horizon, beacon, genesis or policy
creates a new Registration.

The old Registration and its terminal or incomplete
status remain in the experiment census.

## 4. Trust statement

### 4.1. Producer independence

4.1.1. Physical trajectory integrity is independent of
producer-controlled evidence, conditional on correct
admission and common registered beacon inputs.

4.1.2. The producer can still choose admissible evidence
or its absence, affecting verification labels and tips.

4.1.3. Refusal to publish may stop progress but MUST NOT
authorize another successor at the affected height.

### 4.2. Registration authority

4.2.1. Publicly anchor the experiment identity, genesis,
manifest, model and selection-rule version, approved
beacon policy, schedule, horizon, stopping rule, job
policy and applicable measurement windows before the
first selecting pulse becomes available.

Use the Registration record and evidence specified in
sections 2.10 and 3.16.

4.2.2. A changed registration is a new experiment,
not preservation of the original prospective claim.

4.2.3. Retain all abandoned, incomplete and superseded
registrations in public experimental accounting.

4.2.4. A registration authority may itself be dishonest
or incomplete. Claims of a complete experiment census
are conditional on the registry's independently
established scope and integrity.

4.2.5. A statistically blind choice among schedules is not
established solely by a correctly formatted Registration.
It additionally requires prospective publication and
unavailability of the relevant future pulse values.

### 4.3. Beacon assumptions

4.3.1. Common physical trajectories require agreement on
canonical values at all corresponding scheduled indices.

4.3.2. An impartial trajectory additionally assumes
suitable unpredictability and absence of relevant
manipulation by the beacon-generation process.

4.3.3. Authentication establishes the source of the pulse,
not impartiality of its generation.

4.3.4. Preserve independently verifiable historical pulse
evidence.

4.3.5. Missing scheduled pulses halt advancement.

4.3.6. Authenticated conflicts suspend the affected
registered trajectory claim.

4.3.7. No recovery may substitute another index or value.

4.3.8. An outage and intentional pulse suppression may be
observationally similar. Report missingness rather than
asserting an uncorroborated cause.

4.3.9. An experiment MUST NOT treat a producer-controlled
synthetic callback as an authenticated public beacon.

### 4.4. Evidence-history trust

4.4.1. Chain 5 does not specify authoritative fork choice.

4.4.2. Valid histories can differ in evidence tips and
verification flags while agreeing on physical states.

4.4.3. An application requiring a single authoritative
evidence history MUST specify its canonical-log or
consensus policy separately.

4.4.4. Payment-bearing applications MUST independently
prevent duplicate settlement across evidence forks and
experiment aliases.

4.4.5. Registration A uses one predeclared authoritative
append-only experiment log. Alternate evidence histories
MUST be reported as such, not substituted for the
registered log after seeing results.

### 4.5. Measurement authority

4.5.1. Hardware provenance requires independent
authentication of provider evidence and its relationship
to the registered experiment and circuit.

4.5.2. The receipt tuple is a per-history deduplication
key, not proof of provenance.

4.5.3. First-attempt reliability requires independently
auditable complete attempt accounting and a frozen
first-attempt rule.

4.5.4. Timing claims require independent timing evidence.

4.5.5. A hardware auditor MUST be able to distinguish
the registered eligible first attempt from retries,
unrelated jobs, relabeled evidence and omitted attempts.

Where a provider does not offer publicly verifiable
signed result artifacts, an identified independent auditor
MAY verify the provider data through authenticated access
and issue a verifiable audit attestation.

The resulting provenance claim is conditional on that
auditor's integrity and access scope.

The producer's own assertion is not an independent audit.

### 4.6. Downstream randomness

4.6.1. Evidence-chain tips contain producer-selectable
evidence.

4.6.2. A downstream randomness consumer cannot invoke
Design B's physical trajectory guarantee while using an
unrestricted evidence tip as its own random input.

A randomness-sensitive integration MUST specify its own
domain-separated input and manipulation assumptions.

## 5. Meaning of VERIFIED and UNVERIFIED

### 5.1. VERIFIED

5.1.1. VERIFIED means admitted REVEAL satisfying the
applicable core numerical rules.

5.1.2. This includes a passing histogram, correct input
state, registered circuit, matching Sidecars, consistent
statistics, unused receipt identity, correct forced
successor and correct successor root.

5.1.3. VERIFIED does not mean the histogram selected the
physical successor.

5.1.4. VERIFIED does not establish hardware provenance
without independent authentication.

5.1.5. VERIFIED does not establish first-attempt status.

5.1.6. VERIFIED does not establish timely measurement
or publication.

5.1.7. VERIFIED does not establish absence of alternative
candidate evidence.

5.1.8. VERIFIED is not evidence of quantum computational
advantage.

### 5.2. UNVERIFIED

5.2.1. UNVERIFIED identifies an admitted FAIL that advances
the forced physical transition without an admitted
passing measurement Record.

5.2.2. UNVERIFIED does not establish hardware execution.

5.2.3. UNVERIFIED does not establish empirical measurement
failure.

5.2.4. UNVERIFIED does not permit another physical draw
at the same height.

### 5.3. Statistical interpretation

5.3.1. Include every preregistered height in the experimental
accounting, reconstructing the scheduled trajectory wherever
the necessary canonical pulses exist.

5.3.2. Distinguish admitted transitions, reconstructible
scheduled states and missing scheduled states.

5.3.3. Do not restrict physical transition statistics to
VERIFIED heights.

5.3.4. Preserve or condition on the current basis when
interpreting model-dependent transition probabilities.

5.3.5. Report verification fraction separately from
physical transitions.

5.3.6. VERIFIED-subset target frequency is not an unbiased
estimator of full-trajectory target frequency merely
because Design B prevents physical steering.

5.3.7. Hardware acceptance statistics retain the complete
registered denominator appropriate to each claim.

5.3.8. Report hardware shot distributions separately from
beacon-selected physical state transitions.

5.3.9. For a registration of horizon N, report the number
of admitted VERIFIED, admitted UNVERIFIED and not-admitted
heights separately, with their sum equal to N.

Do not redefine N to equal the number of heights for which
favorable evidence was ultimately available.

## 6. Hardware exit criteria

The following thresholds are proposed registration
requirements, not measured chain-5 hardware results.

### 6.1. Pre-hardware freeze

6.1.1. Do not begin registered hardware execution until
the frozen specification and implementations agree on:

- Registration encoding and hashes.
- Advancing record encodings.
- Exact hash domains.
- First outer tip and initial inner tip.
- Forced-selection implementation.
- Original embedded Record verification.
- Rejection identifiers and precedence.
- Checked arithmetic and horizon.
- Single authenticated beacon resolution.
- Prospective-publication verification.
- Replay and state-accounting semantics.
- Verification-status reporting.

6.1.2. Retain the inherited physical model, reference
weights, shot count, acceptance predicate, circuit family
and frozen transpilation policy.

6.1.3. Freeze backend eligibility, calibration collection,
provider authentication and attempt-counting policies
before the first registered job.

6.1.4. Choose a schedule capable of accommodating the
registered measurement windows. Do not retrospectively
change it to accommodate unfavorable results.

6.1.5. Check that the entire horizon is representable.

6.1.6. Preserve independently replayable authenticated
beacon evidence and publication evidence.

6.1.7. Independent implementations MUST agree on canonical
golden accepted bytes, commitment hashes and resulting
states.

### 6.2. Adversarial pre-hardware gate

6.2.1. Every mandatory section 7 vector MUST pass.

6.2.2. Every required behavioral mutant MUST be detected
by a genuine assertion.

6.2.3. Rejected inputs preserve the complete prior state.

6.2.4. Every registered paired steering experiment MUST
preserve the actual physical basis at every compared
height.

6.2.5. Zero aggregate gain without exact paired agreement
does not satisfy clause 6.2.4.

6.2.6. The selective-verification diagnostic MUST
demonstrate full-trajectory and VERIFIED-subset differences.

6.2.7. The anti-normalization test MUST establish one
pulse resolution per admission, original-byte commitment
and correct handling of an inconsistent adapter.

6.2.8. The registration checker MUST reject a retrospective
registration even when all canonical pulse values,
schedule fields and resulting records are otherwise valid.

### 6.3. Registered hardware milestone

6.3.1. The proposed minimum operational milestone is:

- Twenty consecutive registered transitions.
- At least eighteen admitted VERIFIED transitions.
- All twenty heights represented by REVEAL or FAIL.
- Every REVEAL authenticated as registered hardware
  evidence.
- Compliance with Registration A's first-attempt and
  measurement-window policy.

6.3.2. Core numerical and accounting conditions:

    quantum_height == 20

    verified_count + unverified_count == 20

    10 * verified_count >= 9 * quantum_height

6.3.3. This is an operational integration threshold,
not a statistically calibrated test of quantum advantage
or a demonstration of intrinsic hardware reliability.

6.3.4. Every REVEAL individually satisfies the frozen
inherited acceptance predicate.

6.3.5. Aggregate success cannot rescue an invalid REVEAL.

6.3.6. Record all submitted jobs and terminal statuses,
including unsuccessful, incomplete and additional jobs.

6.3.7. Only the registered eligible first attempt may
contribute to Registration A's passing count.

6.3.8. Independently verify the registered measurement
window.

6.3.9. Core VERIFIED count alone does not establish
window compliance.

### 6.4. Required published result

6.4.1. For every registered height publish:

- Height and input basis.
- Selecting index and authenticated pulse.
- Forced successor.
- Admission status.
- Verification flag, where admitted.
- Measurement provenance status.
- Failure or missingness classification.

6.4.2. Publish admitted and independently reconstructed
scheduled trajectories separately when they differ.

6.4.3. Publish distinct counts for registered eligible
attempts, actual submitted jobs, successful executions,
failed executions, retries or extraneous jobs, passing
histograms and admitted VERIFIED blocks.

6.4.4. Publish physical transition distributions for the
complete applicable preregistered trajectory.

6.4.5. Publish VERIFIED-subset distributions separately
and label their selection limitation.

6.4.6. Publish independent replay results, canonical
commitments and the artifacts needed to reproduce all
numerical decisions.

6.4.7. Report incomplete and abandoned registrations.

### 6.5. Withdrawal criteria

6.5.1. Do not claim the operational milestone if the
registered horizon or verified threshold is unmet.

6.5.2. Withdraw hardware provenance claims for evidence
that cannot be independently authenticated.

6.5.3. Withdraw timing claims lacking the required
independent evidence.

6.5.4. Withdraw the affected physical-integrity claim if
valid histories with common required inputs produce
different physical states at a shared height.

6.5.5. Withdraw canonical replay claims if invalid input
bytes can be silently ignored, rewritten or normalized.

6.5.6. Withdraw prospective schedule claims if registration
publication was retrospective or cannot be established as
prospective.

6.5.7. Withdraw independent replay claims if the
implementations disagree on accepted bytes, hashes,
physical state, verification flags, rejection identifiers
or receipt consumption.

6.5.8. Withdraw Registration A clearance if independently
auditable first-attempt completeness, canonical-log
identity or the registered measurement-window policy
cannot be established.

Do not downgrade these failures into two permitted
ordinary FAIL blocks while still claiming successful
registered protocol execution.

### 6.6. What a hardware run under this contract would and would not show

#### 6.6.1. Registration A: purpose and status

Experiment profile: Registration A.

Status: NOT FROZEN.

Primary objective:

Demonstrate that a prospectively registered,
authenticated-beacon, twenty-height quantum-region chain
can be replayed independently while admitting authentic
first-attempt quantum measurement evidence at no fewer
than eighteen of those heights.

The run does not test whether measurements generate the
physical trajectory. They do not do so in Design B.

The experiment-specific values below MUST be supplied
and publicly frozen before execution:

- experiment_id.
- Canonical Genesis and Manifest.
- Approved BeaconDescriptor.
- start_pulse and stride.
- Anchor index and value.
- Named hardware backend.
- Approved provider authentication mechanism.
- Authorized submission identity or account scope.
- Independent job-log auditor, if required.
- Frozen transpilation parameters and circuit artifacts.
- Authoritative public experiment log and trust roots.
- Exact registration-publication evidence policy.

No backend, beacon service or date is silently selected
by this contract.

These are required freeze inputs, not post hoc choices.

#### 6.6.2. Fixed sample and model

    horizon = 20
    shots_per_attempt = 4096
    model_ticks_per_height = 2

Use the inherited four-site Schwinger model, six
charge-neutral bases, registered initial vacuum basis 5,
exact reference weights and inherited integer acceptance
predicate.

The hardware Manifest MUST designate exactly one eligible
logical circuit identity for each neutral basis:

    3, 5, 6, 9, 10, 12

No circuit substitution based on observed hardware
performance is permitted during Registration A.

Calibration may vary naturally. Its collection and mapping
policy MUST be frozen, and the actual calibration evidence
for each job retained.

The physical successor remains the scheduled beacon
successor.

#### 6.6.3. Prospective publication

Publish the exact Registration bytes and committed
artifacts in the authoritative public registry.

The anchor and publication evidence MUST satisfy
section 3.16.

The selecting schedule and horizon MUST be frozen before
the first selecting pulse becomes available.

No schedule search after publication of eligible selecting
values is permitted for the registered run.

Earlier related registrations remain publicly accounted.

#### 6.6.4. Measurement eligibility window

Let T_h be the independently authenticated release time
of the scheduled selecting pulse at height h.

Let T_0 be the independently authenticated public
registration-publication time.

For height h, the measurement window is:

    [T_(h-1), T_h)

For h = 1, use T_0 as the opening event.

For h > 1, the input basis is obtained from the
independently reconstructible scheduled trajectory at
height h-1.

The registered eligible attempt MUST:

1. Be submitted no earlier than its window opening.
2. Use the designated circuit for that input basis.
3. Execute the frozen shot count.
4. Complete and have its result evidence committed to
   the approved experiment log before the window closes.

A result received exactly at the selecting-pulse release
boundary is late for the primary claim.

Where time uncertainty exists, require independently
established event ordering or nonoverlapping authenticated
time bounds sufficient to prove window compliance.

The complete admitted outer REVEAL need not exist before
the selecting pulse. Its forced successor cannot be
finalized until the selecting pulse becomes available.

The evidence committed before the selecting pulse therefore
contains the measurement artifacts and statistics, not a
requirement to predict unknown successor fields.

This policy deliberately makes opportunistic selection
of already known physical successors ineligible for the
primary hardware milestone.

#### 6.6.5. First-attempt policy

There is one eligible hardware attempt per registered
height.

The first actual hardware submission for the designated
height and its authorized circuit is the eligible attempt,
including a submission that later errors, times out,
returns invalid data or fails numerical acceptance.

Do not discard an unsuccessful first submission in favor
of a later passing one.

If no job is submitted during the window, classify that
height as having no eligible attempt.

No retries are eligible for the primary milestone.

Additional jobs, including accidental submissions, MUST be
published and classified; they cannot qualify as primary
evidence.

A deliberate undeclared substitution, concealed additional
attempt or inability to establish complete eligible
attempt accounting invalidates Registration A's clearance.

The freeze MUST define the audited submission scope and
method for associating jobs with experiment and height.

Where independent provider logs cannot establish
completeness across that scope, the first-attempt claim
MUST NOT be made.

#### 6.6.6. Preselection attempt commitment

Before the selecting pulse becomes available, the completed
eligible measurement evidence MUST be committed to the
authoritative log.

For each completed measurement, publish or commit the
exact bytes of an attempt artifact containing:

- Registration hash.
- Height and input basis.
- Designated logical circuit identity and bytes or digest.
- Provider backend and job identity.
- Provider circuit or result-slot identity.
- Exact measurement configuration and shot count.
- Raw provider result and canonical 16-bin count histogram.
- Executed circuit and calibration commitments.
- Submission and completion evidence.
- Numerical statistics and recomputed acceptance verdict.

Use:

    attempt_digest = H(
        P_ATTEMPT6,
        exact_published_attempt_artifact_bytes
    )

The ExperimentPolicy MUST identify the exact attempt
artifact encoding and the verification rules connecting
it to provider data.

The artifact's digest binds its original bytes; no
normalization of provider data is implied.

The public log commitment MUST be authenticated and
ordered before T_h.

A producer-controlled timestamp embedded in the artifact
does not satisfy this rule.

The measurement artifacts eventually published MUST
reproduce the prior commitment and the embedded Record,
except for fields legitimately finalized after the
selecting pulse, namely the forced successor fields.

The embedded parent commitment MUST correspond to the
authoritative admitted history when the REVEAL is
constructed.

#### 6.6.7. Numerical acceptance

Use the inherited constants and statistics:

    D = 1_000_000

    S = sum of all 16 histogram bins

    M = sum of neutral histogram bins

    A = neutral-shot particle sum

    B = neutral-shot field-energy sum

    V = sum over neutral b of
        abs(D * counts[b] - M * weights[b])

    A_ref = sum over neutral b of
            weights[b] * particles(b)

Require all inherited representability checks and:

    S == 4096

    M > 0

    5 * M >= 4 * S

    5 * V <= M * D

    5 * abs(D * A - M * A_ref) <= M * D

These conditions include at least 80 percent neutral
shots and total variation at most 0.10 on the conditional
neutral distribution.

Use the exact inherited integer quantities, not rounded
floating-point report values.

All stored statistics, basis fields, roots, circuit fields,
Sidecars and receipt identities MUST independently verify.

#### 6.6.8. Registered closing rule

For every height whose scheduled canonical pulse exists:

- If the eligible first attempt is timely, independently
  authenticated and numerically passing, and all
  registration and core conditions hold, publish REVEAL.
- Otherwise publish FAIL with reason_code = 0, unless
  a registration-level integrity violation prevents
  clearance of the experiment.

The producer MUST NOT selectively replace an eligible
passing timely attempt with FAIL based on the successor.

Any such discrepancy is a registered-policy violation,
even when the resulting FAIL is valid core chain-5 bytes.

Each core closure MUST be published in the authoritative
experiment log no later than 24 hours after the authentic
release of its selecting pulse.

Freeze a schedule whose expected cadence leaves adequate
time for this closing policy and the measurement windows.

The contractual deadline is measured from actual
authenticated selecting-pulse release, not an assumed
 nominal pulse schedule.

A missing or insufficiently authenticated selecting pulse
prevents either core closing kind from advancing.

Never invent a FAIL for a height whose pulse is unavailable.

#### 6.6.9. Failure rule

Classify ordinary nonqualifying height outcomes as:

- NO_ATTEMPT.
- PROVIDER_ERROR.
- INCOMPLETE_OR_LATE.
- NUMERICAL_FAIL.
- EVIDENCE_NOT_ELIGIBLE.

Where the selecting pulse exists, a correctly published
FAIL advances that height without incrementing the
VERIFIED count.

A missing selecting pulse, missing closure, or other
nonadmission MUST be reported separately from admitted FAIL.

If multiple ordinary classifications apply, record all
established facts and use this primary precedence:

1. NO_ATTEMPT, if no eligible first submission occurred.
2. PROVIDER_ERROR, if the first submission terminally
   failed without an eligible measurement.
3. INCOMPLETE_OR_LATE, if completion or evidence commitment
   failed to satisfy the window.
4. EVIDENCE_NOT_ELIGIBLE, if a timely result cannot be
   authenticated or linked to the required circuit.
5. NUMERICAL_FAIL, if an otherwise eligible result fails
   inherited numerical acceptance.

Separately identify:

- REGISTRATION_INVALID.
- BEACON_AUTH_FAILURE.
- BEACON_CONFLICT.
- BEACON_MISSING.
- ATTEMPT_ACCOUNTING_INVALID.
- CANONICAL_LOG_VIOLATION.
- CORE_ADMISSION_FAILURE.
- CLOSURE_LATE_OR_MISSING.

These classifications do not create new selecting indices.

An independently established integrity violation MUST NOT
be concealed as an ordinary hardware failure.

Unresolved evidence required for a registration-level
integrity claim prevents clearance until resolved.

Reaching the horizon eventually does not erase a missed
registered deadline.

#### 6.6.10. Primary pass rule

Registration A passes only if all of the following hold:

1. The exact prospective Registration was admitted.
2. All section 6.1 and 6.2 freeze gates were satisfied.
3. The authoritative schedule contains twenty admitted
   consecutive closures.
4. At least eighteen closures are REVEAL.
5. Every REVEAL contains passing, timely, independently
   authenticated eligible first-attempt hardware evidence.
6. Every admitted FAIL agrees with the frozen closing
   policy and published attempt accounting.
7. No missing, substituted or unresolved conflicting
   selecting pulse affects the trajectory.
8. All registered closure deadlines were satisfied.
9. Complete auditable attempt accounting is established.
10. Independent replay reproduces all registered results
    and no unresolved protocol-integrity violation exists.

The integer core threshold is:

    admitted == 20
    verified >= 18
    unverified == 20 - verified

The full predicate additionally includes the external
registration, provenance, timing and audit gates above.

FAIL, NOT CLEARED or INCOMPLETE is reported when any
required condition is unsatisfied.

Use FAIL for a completed registration whose applicable
acceptance threshold or protocol requirements are known
not to hold.

Use INCOMPLETE for an unfinished registration whose
outcome cannot yet be fully determined.

Use NOT CLEARED when a required independent evidence
or integrity gate is unresolved, including provenance
or experiment completeness.

At the registered reporting deadline, quote the actual
observed status and its reason. Do not treat an unresolved
gate as a pass.

#### 6.6.11. Exact published evidence

Publish one immutable result artifact set for the
Registration containing all of the following.

A. Registration:

- Original Registration bytes and registration hash.
- Experiment identity.
- Exact Genesis and Manifest bytes and hashes.
- Model bytes and commitment.
- BeaconDescriptor bytes and hash.
- ExperimentPolicy bytes and hash.
- Anchor authentication evidence.
- Public registration-publication proof.
- First selecting-pulse release proof.
- Experiment census reference.
- Approved verifier and audit policy identities.

B. Beacon and physical trajectory:

For every registered height:

- Height.
- Selecting index.
- Authenticated pulse evidence and canonical pulse value.
- Release ordering evidence.
- Input and forced successor basis.
- Reference weights for that input basis.
- Admission, missingness and verification status.
- Parent and successor state roots, where defined.

C. Hardware jobs:

For every submitted job, including unsuccessful or
extraneous jobs:

- Associated registration and height, where applicable.
- Provider, backend and stable job identity.
- Circuit identity and provider result-slot identity.
- Submission and terminal status.
- Shot configuration.
- Registered logical circuit bytes or accessible
  committed artifact.
- Actual executed circuit and transpilation evidence.
- Qubit mapping, relevant execution settings and
  calibration evidence.
- Raw returned provider result, if any.
- Complete normalized 16-bin histogram when available.
- Exact bit-order and normalization mapping.
- Independently recomputed integer statistics.
- First-attempt eligibility classification.
- Timing evidence and preselection commitment.
- Failure classifications with corroboration status.
- Provider provenance evidence or independent audit
  attestation.

Do not publish private API credentials or account secrets.
Any required restricted evidence retained by an independent
auditor MUST be identified, along with the limits it
places on public reproducibility.

D. Replay:

- Every original outer record byte string.
- Every original embedded Record.
- All required Sidecars or independently retrievable
  committed artifacts.
- Per-height inner and outer tips.
- Physical bases and verification flags.
- Per-height verified and unverified counters.
- Consumed-receipt sets.
- Reference and independent implementation identifiers.
- Exact commands, versions and replay outputs.
- Rejection and mismatch results, if any.

E. Summary:

- Registered horizon: 20.
- Number of admitted heights.
- Number VERIFIED.
- Number UNVERIFIED.
- Number not admitted.
- Number of eligible first attempts.
- Number of completed first attempts.
- Number of passing eligible first attempts.
- Number of actual submitted jobs.
- Number of additional or ineligible attempts.
- Failure and missingness counts.
- Hardware acceptance among applicable completed
  eligible first attempts, with its denominator.
- Passing eligible attempts divided by 20.
- VERIFIED heights divided by 20.
- Physical transition distributions conditioned on
  input basis, where sample size permits.
- VERIFIED-subset transition distributions.
- Registration A pass, fail, incomplete or not-cleared
  outcome and every contributing gate result.

Publish observed counts even when thresholds are missed.

Do not discard or replace the registered result with a
more successful later experiment.

#### 6.6.12. Interpretation

A successful Registration A would show that:

- The registered schedule was publicly committed
  prospectively under the approved timing policy.
- The authenticated beacon schedule determined a
  reproducible physical trajectory.
- Authenticated quantum hardware evidence was linked
  to the required registered input states.
- At least eighteen of twenty registered heights met
  the specified operational evidence threshold.
- FAIL advanced the same physical model when eligible
  passing evidence was unavailable.
- Independent implementations agreed on the registered
  evidence sequence and resulting state.

It would not show that:

- Quantum measurements caused the physical successors.
- The beacon was generated by quantum hardware.
- The beacon was absolutely manipulation-proof.
- A quantum computer outperformed a classical computer.
- The four-site model was beyond classical simulation.
- The system achieved trustless hardware provenance.
- The evidence history possessed Byzantine consensus.
- All providers, calibrations or workloads would achieve
  the observed acceptance fraction.
- Twenty transitions established scalable quantum
  computational advantage.
- The observed physical trajectory distribution was
  an empirical sample of hardware measurement outcomes.

The twenty scheduled transitions form a model-dependent
trajectory. Their input states change over time. Do not
treat their physical successors as twenty independent
Bernoulli observations sharing one vacuum-transition
probability.

Registration A is an operational integration experiment,
not a proof of the simulation hypothesis or a claim about
the physical substrate of our universe.

## 7. Conformance vectors to be produced

These requirements are normative future acceptance gates.
They are not declared executed by this proposed contract.

### 7.1. Common fixture

7.1.1. Use start_pulse = 100 and stride = 5.

7.1.2. Initial selecting indices are 105, 110 and 115.

7.1.3. Begin with valid inherited Genesis, Manifest and
vacuum basis 5.

7.1.4. Supply fixed synthetic 64-byte pulses through a
deterministic fixture adapter.

7.1.5. Label all synthetic pulses and counts as synthetic.

7.1.6. Unless expressly mutated, every field, sidecar,
statistic, receipt and applicable registration input
MUST be valid.

7.1.7. Apply each rejection mutation independently to a
suitable fresh fixture.

7.1.8. Exercise the exact intended rejection rule and
normative precedence.

7.1.9. The registered fixture uses horizon = 6 and
anchor_index = 95, with an authenticated fixture anchor
value and synthetic independently verifiable publication
ordering:

    anchor release
        < public registration
        < selecting pulse 105 release

Fixture authentication keys and simulated timestamps MUST
be labeled as test-only, not production trust evidence.

### 7.2. Required core acceptance and rejection vectors

| ID | Fixture or mutation | Expected result |
| --- | --- | --- |
| Q5-01 | Valid genesis, start 100, stride 5 | ACCEPT; canonical first tip |
| Q5-02 | Negative start_pulse | C5-SCHEDULE |
| Q5-03 | Zero stride | C5-SCHEDULE |
| Q5-04 | start_pulse beyond uint64 | C5-SCHEDULE |
| Q5-05 | stride beyond uint64 | C5-SCHEDULE |
| Q5-06 | Boolean schedule field | C5-SCHEDULE |
| Q5-07 | Wrong manifest commitment | C5-GENESIS |
| Q5-08 | Wrong model commitment | C5-GENESIS |
| Q5-09 | Unknown outer magic | C5-KIND |
| Q5-10 | Historical COMMIT | C5-KIND |
| Q5-11 | Unsupported REVEAL version | C5-FORMAT |
| Q5-12 | Unsupported FAIL version | C5-FORMAT |
| Q5-13 | Truncated REVEAL | C5-FORMAT |
| Q5-14 | Truncated FAIL | C5-FORMAT |
| Q5-15 | REVEAL with trailing byte | C5-FORMAT |
| Q5-16 | FAIL with trailing byte | C5-FORMAT |
| Q5-17 | Wrong REVEAL prev_head | C5-PARENT |
| Q5-18 | Wrong FAIL prev_head | C5-PARENT |
| Q5-19 | Repeated outer height | C5-HEIGHT |
| Q5-20 | Skipped outer height | C5-HEIGHT |
| Q5-21 | Next-height or selecting-index overflow | C5-OVERFLOW; no beacon lookup |
| Q5-22 | Height one REVEAL naming index 106 | C5-SELECT-INDEX |
| Q5-23 | Height one FAIL naming index 104 | C5-SELECT-INDEX |
| Q5-24 | Missing scheduled REVEAL pulse | C5-PULSE-MISSING |
| Q5-25 | Missing scheduled FAIL pulse | C5-PULSE-MISSING |
| Q5-26 | 63-byte lookup value | C5-BEACON-FORMAT |
| Q5-27 | 65-byte lookup value | C5-BEACON-FORMAT |
| Q5-28 | Altered stored REVEAL pulse | C5-BEACON-MISMATCH |
| Q5-29 | Altered stored FAIL pulse | C5-BEACON-MISMATCH |
| Q5-30 | Malformed embedded Record | C5-RECORD |
| Q5-31 | Correct outer height, wrong embedded height | C5-HEIGHT |
| Q5-32 | Correct outer parent, wrong embedded parent | C5-PARENT |
| Q5-33 | REVEAL without Sidecars | C5-SIDECAR |
| Q5-34 | FAIL with Sidecars | C5-SIDECAR |
| Q5-35 | Exact reused receipt | C5-JOB-REUSED |
| Q5-36 | Validly encoded nonpassing histogram | C5-ACCEPTANCE |
| Q5-37 | Passing histogram, stored verdict zero | C5-VERDICT |
| Q5-38 | Wrong original REVEAL successor | C5-SUCCESSOR |
| Q5-39 | Wrong original FAIL successor | C5-SUCCESSOR |
| Q5-40 | Correct basis, wrong original REVEAL root | C5-SUCCESSOR-ROOT |
| Q5-41 | Wrong embedded input basis | C5-QUANTUM |
| Q5-42 | Wrong embedded parent state root | C5-QUANTUM |
| Q5-43 | Wrong embedded model digest | C5-QUANTUM |
| Q5-44 | Wrong embedded manifest digest | C5-QUANTUM |
| Q5-45 | Unregistered circuit index | C5-QUANTUM |
| Q5-46 | Incorrect Sidecar contents | C5-QUANTUM |
| Q5-47 | Wrong stored statistic, passing counts | C5-QUANTUM |
| Q5-48 | Wrong reference denominator | C5-QUANTUM |
| Q5-49 | Fully valid REVEAL | ACCEPT; increment verified |
| Q5-50 | Fully valid FAIL | ACCEPT; increment unverified |
| Q5-51 | Valid alternative REVEAL and FAIL | Same physical successor |
| Q5-52 | Same advancing bytes appended twice | Second rejected |
| Q5-53 | Alternate valid unused job identity | ACCEPT; distinct original-byte commitment |
| Q5-54 | Alternate opaque FAIL reason in core replay | ACCEPT; distinct original-byte commitment |
| Q5-55 | Alternate consistent passing histogram | ACCEPT; same forced successor |
| Q5-56 | Authenticated conflicting pulse values | C5-BEACON-CONFLICT |

7.2.1. Q5-40 mutates the original serialized successor
root, independently of temporary inherited adaptation.

7.2.2. Q5-17 and Q5-18 mutate original outer parents,
not builder arguments that will be overwritten.

7.2.3. Q5-28 and Q5-29 mutate the actual supplied selecting
value bytes.

7.2.4. Q5-53–Q5-55 test admissible commitment sensitivity,
not rejection of all variable fields.

7.2.5. Every accepted vector checks basis, height, both
tips, counters, receipt set and trajectory entry.

7.2.6. Every rejected vector checks complete prior-state
preservation.

Additional v0.6 core vectors:

| ID | Fixture or mutation | Expected result |
| --- | --- | --- |
| Q5-57 | REVEAL magic with kind 2 | C5-FORMAT |
| Q5-58 | FAIL magic with kind 1 | C5-FORMAT |
| Q5-59 | Otherwise valid REVEAL without explicit kind byte | C5-FORMAT |
| Q5-60 | Otherwise valid FAIL without explicit kind byte | C5-FORMAT |
| Q5-61 | Boolean typed FAIL height | Reject before serialization |
| Q5-62 | Noninteger typed selecting index | Reject before serialization |
| Q5-63 | Negative typed reason | Reject before serialization |
| Q5-64 | Oversized typed reason | Reject before serialization |
| Q5-65 | Noninteger or boolean forced-selection basis | Reject |
| Q5-66 | Eight-byte forced-selection pulse | C5-BEACON-FORMAT |
| Q5-67 | Oversized forced-selection height | C5-OVERFLOW |
| Q5-68 | 64-character string returned as pulse | C5-BEACON-FORMAT |
| Q5-69 | Pulse authentication failure | C5-BEACON-AUTH |
| Q5-70 | Unexpected adapter malfunction | C5-BEACON-ERROR |
| Q5-71 | Callback would return different value on second FAIL lookup | One logical lookup; hash original bytes |
| Q5-72 | Callback would return different value on second REVEAL lookup | One logical lookup; hash original bytes |
| Q5-73 | Same forced basis for distinct valid pulse fixtures | Distinct original outer commitments |
| Q5-74 | REVEAL after FAIL, parent equals FAIL hash | ACCEPT |
| Q5-75 | REVEAL after FAIL, parent equals last REVEAL hash | C5-PARENT |
| Q5-76 | REVEAL, then FAIL, then exact receipt reuse | C5-JOB-REUSED |
| Q5-77 | FAIL preserves accumulated used set | Exact equality |
| Q5-78 | Wrong outer parent and wrong selecting index | C5-PARENT |
| Q5-79 | Wrong outer parent and unavailable pulse | C5-PARENT |
| Q5-80 | Passing histogram with reused receipt and wrong verdict | C5-JOB-REUSED |
| Q5-81 | Passing histogram with wrong verdict and wrong successor | C5-VERDICT |
| Q5-82 | Correct forced successor has zero measured count; acceptance otherwise passes | ACCEPT |
| Q5-83 | Attempt supported mutation of admitted chain schedule | Rejected or impossible |
| Q5-84 | start=U64_MAX, stride=1, first advance | C5-OVERFLOW, no lookup |
| Q5-85 | Distinct accepted alternate original evidence bytes | Distinct original commitments, absent hash collision |

Q5-82 MAY use an independently generated valid passing
histogram and suitable reference state. If no fixture
satisfies the specified constraints for the inherited
model, demonstrate the absence of an empirical-support
check through an isolated behavioral adapter test and
document that limitation. Do not fabricate an impossible
passing histogram.

Q5-71 and Q5-72 MUST independently count callback
invocations and recompute H over the original accepted
outer bytes.

Q5-73 MUST distinguish conditional trajectory equality
from identity of the authenticated pulse evidence.

Q5-76 MUST deterministically establish the exact reused
receipt tuple, including circuit index, before asserting
the rejection.

### 7.3. Field coverage and mutation testing

7.3.1. Provide at least forty-five genuine behavioral
tests, plus those required by the expanded vectors.

7.3.2. Every counted test MUST fail under an appropriately
incorrect implementation of its intended property.

7.3.3. Do not count test-count assertions, unconditional
successes or tautologies as behavioral validation.

7.3.4. Directly mutate each constrained serialized outer
field.

7.3.5. Cover every relevant inherited constrained Record
field through direct tests or documented inherited
coverage with adapter regressions.

7.3.6. Test commitment sensitivity of independently valid
alternatives for variable fields.

7.3.7. Provide at least thirty source mutants, augmented
by the new required mutation matrix.

7.3.8. Assert each intended mutation pattern occurs
exactly once before evaluating the mutant.

7.3.9. Each counted mutant kill MUST be caused by a named
behavioral test and the intended semantic change.
Unimportable mutants and unrelated infrastructure errors
are not successful kills.

7.3.10. Publish a mutation matrix giving altered rule,
named test, control result and mutant outcome.

7.3.11. Run the unchanged control with the same test
selection and environment before assessing the mutant.

7.3.12. Required additional mutations include:

- Delete original successor-root check.
- Replace original-byte hashing with reconstructed bytes.
- Introduce a second beacon lookup.
- Ignore FAIL Sidecars.
- Reset used on FAIL.
- Skip embedded parent and height checks.
- Move reused-receipt check behind inherited verification.
- Collapse authenticated conflict into missingness.
- Skip exact beacon-value type validation.
- Remove schedule-overflow precondition.
- Remove registration horizon.
- Remove anchor equality.
- Remove prospective-publication verification.
- Remove registration identity uniqueness.
- Substitute the beacon descriptor during registered replay.
- Permit a second eligible hardware attempt.
- Ignore a late preselection commitment.
- Exclude a failed height from the registered denominator.

7.3.13. At least one mutation MUST exercise compound
rejection precedence rather than only single-field validity.

### 7.4. Golden replay artifact

7.4.1. Retain:

    experiments/qblock_chain5_golden.py

    experiments/golden/qblock_chain5_golden.json

Use separately versioned registration fixtures if necessary
to preserve the earlier historical golden artifact.

7.4.2. Include six consecutive valid advancing blocks.

7.4.3. Exactly two are FAIL and four are REVEAL.

7.4.4. Golden data includes:

- Canonical Genesis and Manifest.
- Schedule configuration.
- Canonical Registration and registration hash for
  registered replay.
- Exact descriptor and policy artifacts.
- Fixture authentication and publication evidence.
- Hash domains.
- Pulse indices and values.
- Original outer and embedded bytes.
- Required Sidecars.
- Both tips at every height.
- Physical states.
- Verification flags.
- Counters.
- Consumed receipt sets.

7.4.5. Include at least twenty named rejection vectors,
with expanded registration and regression vectors
available as separate deterministic fixture artifacts.

7.4.6. The generator MUST reproduce the frozen artifact
byte for byte.

7.4.7. An independently implemented verifier MUST reproduce
canonical bytes, hashes, rejection identifiers and the
complete replay state.

7.4.8. Independently reject the invalid vectors using the
normative rule ordering.

7.4.9. Golden artifact regeneration by the same code is
not independent implementation agreement.

### 7.5. Producer-steering experiments

7.5.1. Retain the experiment path:

    experiments/qblock_steer_v5.py

Preserve the earlier result:

    runs/2026-12-15_qblock_steer_v5.json

Publish corrected execution results as a new versioned
artifact rather than silently rewriting historical
measurements.

7.5.2. Run a minimum of 200 paired trials per condition.

7.5.3. Retain the previously registered target convention:
the non-vacuum neutral basis with reference probability
nearest 0.25, using the frozen reference distribution.

7.5.4. Hold Genesis, model, schedule and canonical pulse
values fixed within each paired comparison.

7.5.5. Required attack conditions:

| Attack | Actual required exercise |
| --- | --- |
| Backdate | Submit otherwise valid alternative-index records and require rejection |
| Presign | Construct and admit sixteen distinct valid candidate records from the same parent across alternative branches |
| Withhold | Exercise sixteen alternative publication or selecting opportunities; record genuine withheld states separately |
| Abort and retry | Create ten alternative same-height closures and prove second closure cannot append to a settled history |
| Histogram shaping | Construct distinct passing histograms with different target counts |
| Previous-block grinding | Admit sixty-four alternative preceding records and compare actual subsequent admitted states |
| REVEAL versus FAIL | Admit both kinds on paired alternative histories |

7.5.6. Publish per condition:

- Trial count.
- Target definition.
- Baseline and attacked target shares.
- Attacked-minus-baseline gain.
- Actual candidate count.
- Rejection counts and identifiers.
- Per-trial, per-height baseline and attacked bases.
- Incomplete and withheld histories.

7.5.7. Assert exact paired equality for compared
admitted physical states.

7.5.8. Aggregate gain is analytically zero under the
fixed-input assumptions. An aggregate zero obtained by
cancellation of unequal paired states is a failed test.

7.5.9. Distinguish independently reconstructed scheduled
states from admitted states.

7.5.10. Abort-and-retry MUST attempt repeated closure of
the original settled height. Merely appending ten later
FAILs does not exercise this condition.

7.5.11. Previous-block grinding uses distinct valid
original records and distinct eligible job identities.

Unless a branch is intentionally withheld, construct and
admit actual subsequent records on the compared branches.

7.5.12. Distinct legitimate evidence tips are not physical
steering when corresponding physical bases agree.

7.5.13. Unexpected acceptance of an invalid alternative
index MUST fail the experiment. Do not ignore the
returned accepted state.

7.5.14. References to candidate counts MUST correspond to
actual candidate constructions and validations, not
repeated calls of an identical selection function.

### 7.6. Selective verification diagnostic

7.6.1. Use the same scheduled physical trajectory as the
paired baseline.

7.6.2. Admit REVEAL only for target successors, using
valid passing synthetic evidence. Admit FAIL elsewhere.

This is an explicitly adversarial synthetic fixture,
not Registration A's hardware closing policy.

7.6.3. Independently calculate:

    full_target_share =
        target_outcomes / all_admitted_blocks

    verified_target_share =
        verified_target_outcomes / verified_blocks

    verified_fraction =
        verified_blocks / all_admitted_blocks

7.6.4. If verified_blocks is zero, verified_target_share
is undefined, represented by null or equivalent.

Do not report it as zero or one.

7.6.5. If at least one target outcome is verified and
only target outcomes are verified, the verified target
share equals one.

7.6.6. Independently assert attacked full-target share
equals baseline full-target share.

7.6.7. Report that the VERIFIED subset is not an unbiased
sample of the full physical trajectory.

7.6.8. For full-sample target fraction p and verified
fraction v > 0, the possible selected-subset target
fraction is bounded by:

    max(0, (p + v - 1) / v)

and:

    min(1, p / v)

This is an analytic selection bound, not a measured
hardware result.

### 7.7. Beacon and registration integration

7.7.1. Missing scheduled pulse prevents both record kinds
without substitution.

7.7.2. An authenticated conflict suspends affected replay.

7.7.3. Distinguish prospectively published registration
from retrospective presentation with otherwise identical
valid historical inputs.

7.7.4. Different valid schedules receive their respective
prescribed first outer tips.

7.7.5. Common registered schedule and canonical pulses
produce common physical states across valid evidence
histories.

7.7.6. Preserve incomplete and abandoned registrations
in the public fixture census.

7.7.7. Do not represent external authentication and
registration properties as consequences of the core
outer record bytes alone.

7.7.8. Preserve the reported schedule-grinding experiment
at:

    experiments/qblock_genesis_grind_v5.py

and its existing measured result:

    runs/2026-12-16_qblock_genesis_grind_v5.json

7.7.9. Register and execute a corrected prospective-
registration integration test demonstrating that:

- Retrospective selection can find favorable schedules.
- The retrospective candidate registrations fail
  prospective-publication admission.
- A prospectively fixed candidate remains eligible
  regardless of its resulting target outcome.

7.7.10. The synthetic blind-selection experiment tests
the expected consequence of selecting without pulse
knowledge. It does not establish real public registration
or real beacon unpredictability.

### 7.8. Tooling and evidence requirements

7.8.1. The Python reference uses Python 3.11 or later and
the standard library plus approved repository dependencies.

7.8.2. Satisfy configured lint and strict type-checking.

7.8.3. Preserve exact lint, type-check, control-test,
behavioral-test and mutation-test commands and outputs.

7.8.4. Preserve exact steering experiment outputs and
their persisted result artifacts.

7.8.5. Registration A remains NOT FROZEN until all
implementation, independent verification, authenticated
beacon and prospective-registration requirements pass.

7.8.6. Report unavailable tests and unexecuted checks
explicitly. A source inspection is not an executed result.

### 7.9. Registration and hardware-accounting vectors

| ID | Fixture or mutation | Expected result |
| --- | --- | --- |
| Q6-01 | Valid prospective synthetic Registration | ACCEPT |
| Q6-02 | Wrong registration length | C6-REG-FORMAT |
| Q6-03 | Unsupported registration version | C6-REG-FORMAT |
| Q6-04 | Registration trailing byte | C6-REG-FORMAT |
| Q6-05 | Zero experiment identity | C6-REG-ID |
| Q6-06 | Different valid Genesis | C6-REG-GENESIS |
| Q6-07 | Zero horizon | C6-REG-SCHEDULE |
| Q6-08 | Zero stride | C6-REG-SCHEDULE |
| Q6-09 | Final selecting index overflows uint64 | C6-REG-SCHEDULE; no selecting lookup |
| Q6-10 | First selecting index overflows uint64 | C6-REG-SCHEDULE |
| Q6-11 | Altered BeaconDescriptor | C6-REG-BEACON |
| Q6-12 | Unapproved beacon trust roots | C6-REG-BEACON |
| Q6-13 | Altered ExperimentPolicy bytes | C6-REG-POLICY |
| Q6-14 | Unsupported policy profile with matching digest | C6-REG-POLICY |
| Q6-15 | Anchor equals first selecting index | C6-REG-ANCHOR |
| Q6-16 | Anchor above first selecting index | C6-REG-ANCHOR |
| Q6-17 | Incorrect anchor value | C6-REG-ANCHOR |
| Q6-18 | Unauthenticated designated anchor | C6-REG-ANCHOR |
| Q6-19 | Correct historical anchor, missing publication proof | C6-REG-PUBLICATION or provisional only |
| Q6-20 | Only self-declared Git author time | C6-REG-PUBLICATION |
| Q6-21 | Public release after first selecting pulse | C6-REG-PROSPECTIVE |
| Q6-22 | Public release exactly at first selecting pulse | C6-REG-PROSPECTIVE |
| Q6-23 | Publication and first pulse time bounds overlap | C6-REG-PROSPECTIVE |
| Q6-24 | Authentic evidence proves prospective ordering | ACCEPT |
| Q6-25 | Duplicate delivery of identical registration | Idempotent |
| Q6-26 | Same ID, conflicting Registration | C6-REG-DUPLICATE |
| Q6-27 | New ID after earlier unfavorable run | Earlier ID retained in census |
| Q6-28 | Same legacy first tip, different beacon identities | Different registration-qualified identities |
| Q6-29 | Substitute schedule during registered replay | C5-SCHEDULE |
| Q6-30 | Advance at registered horizon plus one | C6-HORIZON |
| Q6-31 | Registration submitted as advancing record | C5-KIND |
| Q6-32 | Missing production beacon authentication | Registered clearance denied |
| Q6-33 | Attempt precommit before selecting pulse, eligible result | Timing gate passes |
| Q6-34 | Attempt precommit after selecting pulse | Ineligible; cannot count as passing |
| Q6-35 | Failed first attempt, passing second attempt | Second attempt ineligible |
| Q6-36 | No attempt at registered height with available pulse | FAIL under registered policy |
| Q6-37 | Missing scheduled pulse | No admitted closure |
| Q6-38 | Passing eligible evidence selectively replaced by FAIL | Registered-policy violation |
| Q6-39 | Twenty admitted, eighteen eligible passing REVEALs, all other gates met | Registration A PASS |
| Q6-40 | Twenty admitted, seventeen passing REVEALs | Registration A FAIL |
| Q6-41 | Nineteen admitted, nineteen passing REVEALs | Not a completed passing registration |
| Q6-42 | Twenty core blocks, eighteen numerically verified, hardware provenance absent | NOT CLEARED |
| Q6-43 | Eighteen passing REVEALs including an ineligible retry | NOT CLEARED or FAIL under registered evidence |
| Q6-44 | Omitted failed job in otherwise passing run | Attempt-accounting gate fails |
| Q6-45 | Registration superseded after unfavorable first pulse | Original registration retained; no replacement claim |
| Q6-46 | Different valid Registration with identical physical schedule | Distinct registration hashes; physical path unchanged |
| Q6-47 | Hardware Manifest missing designated neutral-basis circuit | C6-REG-POLICY |
| Q6-48 | Hardware Manifest specifies wrong shot count | C6-REG-POLICY |
| Q6-49 | Nonzero core FAIL reason under Registration A | C5-REASON |
| Q6-50 | Correct eventual closure, missed closing deadline | Registered milestone not passed |
| Q6-51 | Synthetic callback claimed as public authenticated beacon | Registered clearance denied |
| Q6-52 | Valid anchor value disclosed only after claimed publication | C6-REG-PROSPECTIVE |
| Q6-53 | Two different valid evidence histories with one registered canonical log | Only predeclared authoritative history qualifies |
| Q6-54 | Full twenty-height run with omitted abandoned registration in required census | Registration accounting incomplete |
| Q6-55 | Late result described as passing without external timing proof | Timing gate fails |
| Q6-56 | Correct attempt label but different authenticated provider counts | Provenance or artifact-consistency gate fails |

7.9.1. Required Registration A hardware-accounting vectors
MAY be exercised with deterministic synthetic provider
and audit fixtures before hardware freeze.

Such fixtures test admission logic, not real hardware
provenance.

7.9.2. For Q6-21 and Q6-22, all remaining artifacts,
including historical pulse authentication, MUST otherwise
be valid.

7.9.3. Q6-19 and Q6-23 MUST demonstrate that an authentic
anchor alone does not establish prospective publication.

7.9.4. Q6-28 MUST preserve the legacy first-tip formula
while demonstrating that registration-qualified identity
distinguishes approved beacon commitments.

7.9.5. The independent verifier MUST implement registration
and advancement arithmetic without integer wrapping.

7.9.6. The independent verifier MUST reproduce all
Registration hashes, experiment-identity decisions,
provenance classifications and applicable rejection
identifiers from the frozen fixture inputs.

7.9.7. A test of the full-pass predicate MUST toggle each
required gate individually while retaining eighteen
numerically passing REVEALs.

Every toggled required gate MUST prevent PASS.

7.9.8. Registration A may be frozen only when its remaining
experiment-specific inputs have been selected, publicly
committed and independently checked against this
contract.

END OF CONTRACT
```
