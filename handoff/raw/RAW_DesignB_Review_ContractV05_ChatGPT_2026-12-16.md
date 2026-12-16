0.205 → 0.625 → 0.970 — the measured presign column for one, four and sixteen candidates, respectively.
Quantum Block — Design B adversarial review and contract v0.5
Reviewer: ChatGPT
Date: December 15, 2026
Pinned commit: 0efb1d1a56d803428cc1aea1571031060166cb6b

Recommendation: Proceed with Design B for chain 5. Do not freeze the hardware registration until the new conformance tests, beacon authentication policy and independent replay requirements are satisfied.

Revised whole-dimension Quantum score: 8.1/10.

I read the complete brief, all five specified supporting files, and the inherited qblock.py reference at the same pinned commit to check its measurement-validation semantics. No experiments or project code were executed, and no Google Drive files were created, in accordance with the brief.
Part 1 — Adversarial review
1. Executive finding
Design B is a better architectural solution than adding increasingly sophisticated timestamp witnesses to Design A.

Chain 4 attempts to constrain the producer's ability to choose the inputs to the random draw. Design B removes those inputs altogether.
Chain 4 — producer-influenced selection
Chain 5 — Design B
Both closing record kinds advance to an identical physical basis under Design B.
There is a price: the quantum measurement is no longer a causal input to the physical state transition.

It is evidence that an independently scheduled transition was supported by a measurement consistent with the registered physical model.

That is a scientifically useful architecture. It is also a fundamentally different claim from a quantum-measurement-driven ledger.
2. Chain 4: interpretation of the measured attack
The run note establishes the following results, using synthetic histograms and synthetic beacon pulses:
Presign (measured)Withhold (measured)Analytic predictionExclusive witness (measured)

0%25%50%75%100%1416













Candidates	Presign	Withhold	Analytic prediction
1	20.5%	20.5%	22.2%
4	62.5%	65.0%	63.3%
16	97.0%	97.5%	98.2%
Measured source: runs/2026-12-15_qblock_chain4_presign.md, with 200 trials per condition. The analytic column is the run note's prediction from the reference target probability of approximately 0.2217.

The important result is not merely the increase in success probability.

Every selected block was admitted by Chain4 and counted as VERIFIED. The witness reported time honestly throughout.

The experiment therefore demonstrates a protocol-level vulnerability, not a compromised witness, signature forgery, or statistical anomaly.

My previous finding P1-Q4-01 is confirmed. The withhold attack additionally confirms that the ability to choose among publication opportunities is another form of timing control, even where all individual commitments were timely.
3. What Design B actually proves
Let:
- \(b_0\) be the registered genesis basis.
- \(a\) be start_pulse.
- \(s\) be stride.
- \(P_i\) be the canonical beacon value at index \(i\).
- \(h\) be the quantum height.
Then:
\[
i_h=a+hs
\]

\[
b_h=F(P_{i_h},b_{h-1},h)
\]

where \(F\) implements the fixed, reference-weighted successor-selection function.

Proposition — conditional trajectory uniqueness.

For any two valid chain-5 histories sharing the same genesis, model, schedule and canonical beacon values, their physical bases agree at every common quantum height.

Proof by induction:

At genesis both histories have the same initial basis. Assume their bases agree at height \(h-1\). The schedule independently determines the same selecting index at height \(h\). The beacon supplies the same value, and \(F\) receives identical arguments. Consequently, both histories must produce the same basis at height \(h\), irrespective of their measurement records, failure reasons, publication times or previous record hashes.

This proves trajectory uniqueness, conditional on the stated inputs.

It does not prove:
- Uniqueness of the evidence history.
- Randomness or independence of beacon outputs.
- Unbiased selection of the genesis schedule.
- Timely publication.
- Physical measurement provenance.
- Completeness of the measurement sample.
- Consensus among competing producers.
Those are separate properties and require separate tests or trust assumptions.
4. Numbered adversarial findings against Design B
Here, P0 denotes a freeze-blocking specification or implementation issue; P1 denotes a significant integrity or scientific-validity issue; and P2 denotes a narrower assurance, operational or reporting issue.

All findings against the proposed chain 5 are analytical, not newly measured attacks.
P1-Q5-01 — Genesis schedule grinding
Actor: Whoever chooses start_pulse and stride.

Design B removes the producer's per-height choice of selecting pulse. It does not, by itself, ensure that the original schedule was selected impartially.

If the schedule setter may choose parameters after candidate beacon pulses are published, they can evaluate competing schedules and select the one producing a desired trajectory.

Using the run note's reference target probability \(p\approx0.2217\), the probability of finding at least one favorable candidate among \(R\) independent draws is analytically:
\[
P_R=1-(1-p)^R
\]

Analytic genesis-grinding model
Selectable schedules16

Honest target probability22.17%

Best of candidate schedules98.19%


Analytic gain: 76.02 percentage points. Assumes independent candidate draws; this is not a chain-5 measurement.

The choice of stride additionally allows a schedule setter to search for favorable outcomes across multiple heights rather than merely the first one.

Changing only a genesis seed or a record label cannot change the Design B draw, because those values are excluded from \(F\). But changing the schedule can.

Smallest remedy: Publicly and irreversibly register one experiment identity, one schedule and one fixed evaluation horizon before the first selecting pulse is available. The registration must identify the specific beacon and prohibit replacement registrations being substituted after unfavorable results.

A hash containing the schedule proves that the schedule was committed relative to that hash. It does not prove when that commitment was made.

A public registration timestamp or equivalent immutable anchor remains necessary for an unbiased experimental claim, even though per-block timestamp witnesses are unnecessary.
P1-Q5-02 — Beacon operator grinding and equivocation
Actor: The beacon operator, or anybody who can choose the values returned by pulse_lookup.

A manipulable beacon reintroduces exactly the kind of degree of freedom that Design B removes from the producer.

A malicious beacon operator who knows the current basis and height could generate candidate pulse values, evaluate their successors, and publish a favorable pulse.

For \(R\) independent candidate values, the same analytic grinding bound applies:
\[
P_R=1-(1-p)^R
\]

The operator need not change the schedule or measurement data.

A signature on a beacon pulse establishes authenticity; it does not by itself establish that the pulse was impartially generated.

There is also an equivocation attack. If different observers accept different authenticated values for an identical pulse index, they can derive different physical trajectories from the same registered schedule.

Smallest remedy:
- Pin one authenticated beacon namespace and its verification policy in the public experiment registration.
- Persist the canonical pulse evidence used for replay.
- Reject or quarantine conflicting values.
- Never permit the producer to choose the beacon endpoint's interpretation of the historical record.
- Explicitly state the beacon-generation integrity assumption.
For an external beacon that can be manipulated by its operator, Design B is producer-independent, not absolutely manipulation-resistant.

A future threshold-generated or independently combined randomness scheme could strengthen this assumption. That is a separate contract version, not a reason to change Design B's current record format.
P1-Q5-03 — Beacon outages, pulse skipping and fallback grinding
Actor: The beacon operator or the producer.

A missing selecting pulse prevents the corresponding height from being evaluated.

The dangerous implementation shortcut would be:
If the scheduled pulse is missing, use the next available pulse.

That converts missingness into a potential selection mechanism.

With a choice between an original pulse and an independently distributed replacement, analytic target success rises from \(p\) to:
\[
1-(1-p)^2\approx0.3942
\]

for the run note's rounded \(p=0.2217\).

If an operator can intentionally suppress unfavorable pulses, it can also bias the completed sample even where replacement pulses are forbidden.

Smallest remedy: Missing pulse means no admission at that height. No index substitution, no skipping a height, no schedule alteration, and no fallback selected by the producer.

A FAIL is not a substitute for a missing beacon pulse. It substitutes for absent or unsuccessful measurement evidence while still requiring the exact scheduled pulse.

This deliberately sacrifices liveness during beacon failure in order to preserve trajectory integrity.
P1-Q5-04 — Selective verification remains completely open
Actor: The producer.

After the selecting pulse becomes known, the producer knows the successor and can choose whether to submit a REVEAL or a FAIL.

Suppose all underlying measurements would pass. The producer submits REVEAL only when the successor belongs to a desired category.

The complete physical trajectory remains unchanged, but the VERIFIED subset can consist entirely of favorable transitions.
Analytic selective-verification attack
Illustration using the vacuum-transition target probability from the chain-4 run note.All transitions

22.17% target

VERIFIED transitions only

100% target

Target outcome
Other outcomes

Physical steering gain0 pp

Verified-subset bias+77.83 pp



More generally, if \(p\) is the target fraction in the full sample and \(v\) is the verified fraction, the target fraction in the VERIFIED subset can lie anywhere within the analytic bounds:
\[
\max\left(0,\frac{p+v-1}{v}\right)
\leq P(T\mid V)\leq
\min\left(1,\frac{p}{v}\right)
\]

provided \(v>0\).
How much does a verification-rate gate help?
Minimum verified fraction90%

Lowest possible target share among VERIFIED13.52%

Highest possible target share among VERIFIED24.63%


Analytic bounds, not measured outcomes. Assumes the complete sample has a target fraction of 22.17%.
Smallest remedy for scientific reporting: Use the full, preregistered trajectory as the physical sample. Report the verification labels as a separate operational observation.

An independently enforced measurement-submission schedule and a complete attempt log are required if the project also wants to make an unbiased claim about hardware performance.

Design B should not try to solve this by allowing a FAIL to produce a different state. That would reintroduce physical steering.
P1-Q5-05 — Selective stopping biases published trajectories
Actor: The producer.

Design B prevents the producer from changing the successor at a specified height. It does not force the producer to publish that height.

A producer may:
- Stop an unfavorable chain.
- Present only a favorable prefix.
- Abandon an unfavorable registration.
- Publish only favorable completed registrations.
- Delay a transition until it becomes advantageous to make the result public.
Consider independent opportunities with target probability \(p\). An experimenter who reports only runs in which at least one of \(R\) opportunities was favorable realizes the same analytic selection probability \(1-(1-p)^R\).

For multi-height trajectories, the exact size depends on the registered path event and the Markov transition probabilities; the simple independent-draw calculation must not be applied indiscriminately.

Smallest remedy: Register a fixed horizon and stopping rule. Maintain a public census of registered experiments including incomplete and abandoned attempts.

When all scheduled beacon values exist, observers should be able to reconstruct the scheduled physical trajectory independently of the producer's record-publication decisions.

A reconstructed state is not an admitted VERIFIED block.
P1-Q5-06 — The measurement window cannot be enforced by the proposed record layout
Actor: A slow or strategically delaying producer.

The proposed Design B description says a histogram may be verified if it arrives in its window.

But the Grok brief specifies no arrival-pulse field, receipt, timestamp, or admission-time evidence in either record kind.

This is an important distinction.

A REVEAL recorded immediately following its selecting pulse and an otherwise identical REVEAL constructed long afterwards are indistinguishable to a historical byte-level verifier.

Consequently:
- Chain 5 can establish which pulse was scheduled.
- Chain 5 can establish whether the measurement evidence satisfies the inherited numerical predicate.
- Chain 5 cannot establish when that evidence became available.
- Chain 5 cannot establish that the measurement took place before the selecting pulse.
- Chain 5 cannot establish that a claimed late failure really occurred.
A slow producer can catch up against historical beacon values. This does not change the physical trajectory. It does change the interpretation of the evidence.

Smallest remedy: Do not make timely arrival part of the core VERIFIED claim. If the hardware registration requires a measurement window, enforce and audit it through independently authenticated evidence outside the specified chain-5 records.

This is preferable to quietly introducing new fields into the Grok layout.
P1-Q5-07 — Repeated hardware jobs, historical reuse and evidence fabrication
Actor: The producer.

The required uniqueness tuple is:

    (backend_name, job_id, circuit_index)

This prevents consumption of the identical receipt identity more than once within one admitted history.

It does not establish that:
- The job identifier is genuine.
- The counts originated on the named backend.
- The job was executed for the current height.
- No unsuccessful earlier jobs were discarded.
- The producer has not assigned different underlying identifiers to reused data.
- Another chain has not consumed the same hardware job.
The existing synthetic fixture deliberately demonstrates that a passing measurement record need not originate on quantum hardware.

A producer can also repeatedly submit hardware jobs until one satisfies the acceptance predicate. If one independent attempt passes with probability \(q\), then choosing a passing result from \(R\) attempts increases the analytic operational success probability to:
\[
1-(1-q)^R
\]

Here \(q\) is hypothetical, not a measured hardware pass probability.

This does not steer the successor under Design B. It inflates apparent hardware reliability.

Smallest remedy: For the hardware milestone, register the job policy before execution, require authenticated provider evidence, preserve all job attempts and record retries separately. Where the claim is about first-attempt reliability, count only the preregistered first eligible attempt.

Numerical acceptance and hardware provenance must remain separately reported properties.
P1-Q5-08 — Two producers can create different valid evidence histories
Actors: Two competing producers.

Suppose both producers begin with the same registered genesis and beacon schedule.

Producer A submits a valid REVEAL at a height; producer B submits a valid FAIL.

Both produce the same physical basis, but their outer record bytes and chain tips differ. They may subsequently extend either history.

The same situation occurs when two producers provide distinct passing measurement records.

This does not contradict the conditional trajectory-uniqueness proposition. It demonstrates that trajectory uniqueness is weaker than ledger-history uniqueness.

The competitors may disagree about:
- The chain tip.
- Which height has been verified.
- Which provider receipts have been consumed.
- The number of verified blocks.
- Whether a particular payment or reward is owed.
A producer choosing among evidence forks can maximize verification counts or select favorable attribution without gaining control of the physical basis.

Smallest remedy: If the system only claims a deterministic physical trajectory, disclose the evidence forks and do not equate them with differing physical outcomes.

If the project requires one authoritative evidence history, add an external canonical-log, settlement or consensus policy. Design B itself contains no fork-choice mechanism.

For hardware experiments, designate and publicly anchor one authoritative experiment log before execution. For payment-bearing applications, do not settle twice on competing histories.
P1-Q5-09 — Genesis identity, beacon identity and experiment aliases
Actor: A producer or registration authority.

The first chain tip binds:

    genesis.hash() || start_pulse || stride

It does not explicitly bind the identity of the pulse_lookup service.

Two replay environments can use different pulse providers while claiming to replay the same initial chain tip.

Also, a producer can create multiple experimental identities by changing the genesis seed or region identifier. These fields do not affect the successor draw under the fixed model and schedule, but they do affect the record history and may enable double attribution or double settlement.

Smallest remedy: Bind the beacon identity, model version, experiment identity, schedule, producer authorization and evaluation horizon in the externally anchored registration.

Do not alter the prescribed first-tip hash input in this contract version. Instead, require the same registered policy when comparing chains and independently replaying them.
P1-Q5-10 — Previously accepted bytes are not independently validated in the full inner record
Actor: A producer manipulating serialized records.

The chain-4 source contains an additional issue visible by inspection.

Inside Chain4.append_reveal, the inherited Record is replaced temporarily with an empirical successor and its corresponding root, then submitted to qb.Chain.verify_record.

After that validation, the original Record's successor_basis is compared with the forced successor.

However, I do not see a corresponding comparison of the original Record's successor_state_root with the root of that forced basis.

The temporary replacement has already overwritten the field that the inherited verifier checks.

Therefore, a producer should analytically be able to submit an arbitrary original successor-state root, obtain the required closing receipt and preserve the correct forced basis while causing the admitted measurement Record to contain an incorrect root.

This is a source-inspection finding, not an executed reproducer.

Relevant source: src/simtheory/quantum/qblock_chain4.py, Chain4.append_reveal; inherited behavior in src/simtheory/quantum/qblock.py, Chain.verify_record.

Smallest remedy in chain 5:

Independently require:

    original_record.successor_basis == forced_basis

and:

original_record.successor_state_root
        == qb.state_root(genesis.region_id, forced_basis)

before constructing the temporary record used by the inherited validator.

The conformance suite must independently mutate the original successor basis and original successor root.
P0-Q5-11 — The byte-comparison requirement needs a precise interpretation
Actor: Any malformed or adversarial record producer.

I agree entirely with the Grok brief's objective: no stored bytes may be silently discarded during replay.

But two of its literal requirements cannot hold universally.

First, it requires a one-byte mutation of every field to be rejected. Some fields are intentionally choices or evidence, rather than predetermined values.

For example, a different valid printable job label, unused receipt identity or uint32 reason code may remain a valid record.

Second, the statement that two distinct byte strings must never replay to the same tip cannot be a mathematical guarantee for a finite-length cryptographic digest. Collisions necessarily exist in principle.

What can and must be required is:
1. Every constrained field is checked against its independently recomputed or registered value.
2. Every freely supplied field is canonically encoded and included in the hashed admitted bytes.
3. Two independently valid records differing in those fields produce different tips, except in the event of a cryptographic collision.
4. Replay never silently normalizes incorrect stored fields away.
5. All supplied sidecars for an admitted REVEAL match their committed digests.
Smallest remedy: Divide the conformance tests into rejection tests for constrained fields and commitment-sensitivity tests for permitted alternative evidence.

This preserves the intended security property without forcing the implementer to invent fictitious validation rules for free-text identifiers or unregistered failure reasons.
P2-Q5-12 — Integer overflow and schedule exhaustion
The selecting index is stored as a uint64.

Even a valid start and stride can produce an index that exceeds the representable range at a sufficiently large height.

The analytic maximum representable height is:
\[
h_{\max}=
\left\lfloor
\frac{2^{64}-1-a}{s}
\right\rfloor
\]

The stride must also fit within its own uint64 field.

If one implementation uses unbounded integers while another wraps its arithmetic, the same apparent registration can produce different admission decisions.

Smallest remedy: Use checked arithmetic. Reject schedule overflow before lookup or admission. Never wrap the height or pulse index.
P2-Q5-13 — The successor distribution contains a negligible modulo bias
The inherited cumulative-weight selection uses:
\[
j=U\bmod 1{,}000{,}000
\]

where \(U\) is a purportedly uniform unsigned 64-bit integer.

Because \(1{,}000{,}000\) does not divide \(2^{64}\), the distribution is not mathematically exactly uniform.

Analytically:
\[
2^{64}\bmod 1{,}000{,}000=551{,}616
\]

The total variation distance between the residue distribution and exact uniformity is at most:
\[
\frac{1{,}000{,}000}{4\cdot2^{64}}
\approx1.36\times10^{-14}
\]

This is immaterial for the proposed hardware milestone and substantially smaller than the effects of quantized weights and finite hardware shot counts.

Nevertheless, I would describe the draw as reference-weighted with negligible modulo bias, rather than perfectly uniform.

Smallest remedy: Retain the inherited algorithm in v0.5 for compatibility. If mathematically exact discrete uniformity becomes necessary, introduce rejection sampling in a separately versioned selection rule.
P2-Q5-14 — Downstream consumers may reintroduce the removed grinding input
Actor: A producer operating an otherwise valid chain 5.

Although the quantum successor excludes the previous record hash, a downstream application might use that hash as its own source of randomness.

A producer could then grind valid evidence records or switch between REVEAL and FAIL to influence the downstream application.

Smallest remedy: For randomness-sensitive consumers, use a uniquely registered, domain-separated commitment to the physical trajectory and canonical beacon policy, not freely variable evidence-record tips.

This is an integration constraint, not a failure of Design B's core successor mechanism.
5. Remaining degrees of freedom — consolidated attack matrix
Actor	Remaining choice	What it can influence	Smallest countermeasure
Producer	Histogram contents	VERIFIED status, evidence tip	Numerical recomputation; hash original bytes
Producer	Which jobs to submit	Apparent hardware reliability	Preregistered attempt policy
Producer	Which passing result to reveal	Measurement sample and verification status	Complete attempt log
Producer	REVEAL or FAIL	Verification labels and evidence tip	Full-trajectory statistics
Producer	Failure reason	Failure attribution and tip	Treat as untrusted metadata unless corroborated
Producer	Publication delay	Apparent timeliness and availability	Independent timestamp evidence
Producer	Stop or abandon	Published sample	Fixed horizon; report all registrations
Producer	Previous record fork	Evidence history, not physical basis	Canonical log if required
Schedule setter	Start pulse	Entire trajectory	Prospective public registration
Schedule setter	Stride	Entire trajectory	Prospective public registration
Schedule setter	Registration identity	Experiment selection and attribution	Registered census
Schedule setter	Evaluation horizon	Selected sample	Fixed preregistered horizon
Beacon operator	Pulse value	Physical successor	Trusted or verifiably generated beacon
Beacon operator	Conflicting values	Competing physical trajectories	Canonical authenticated pulse archive
Beacon operator	Suppress pulses	Liveness and completed sample	Halt; do not substitute
Second producer	Alternate valid evidence	Competing tips and VERIFIED counts	External canonical log
Second producer	Same provider receipt on another branch	Multiple attribution or payment	Global settlement deduplication
The decisive result is that none of the producer-controlled record fields changes the physical successor on a fixed registered schedule with a fixed canonical beacon.

The remaining physical-steering risks have moved to schedule selection, randomness generation, experiment selection and eventual publication.
6. Selective verification: exactly which statistics remain valid?
The distinction should become a permanent part of the project's scientific vocabulary.
Statistic	Protected by Design B?	Qualification
Basis at a specified height	Yes	Conditional on fixed genesis, schedule and canonical pulses
Trajectory through a preregistered horizon	Yes	If every scheduled pulse exists and the entire trajectory is evaluated
Reference transition probabilities	Yes, against producer steering	Subject to beacon assumptions, weight quantization and modulo bias
Physical transition frequencies across all registered heights	Yes, against selective verification	Not against post hoc schedule or experiment selection
Transition frequencies among VERIFIED heights	No	Producer can choose which heights to verify
Distribution of submitted measurement histograms	No	Measurements may be selected, retried or fabricated
Hardware acceptance rate across submitted REVEAL records	No	REVEAL necessarily contains a passing record
Hardware acceptance rate across all preregistered attempts	Conditional	Requires complete, authenticated attempt accounting
Verification fraction across all admitted heights	Descriptively valid	Measures evidence availability under the reporting policy, not intrinsic hardware accuracy
Time-to-verification statistics	No	Core chain 5 does not establish arrival times
Completed-experiment statistics excluding abandoned registrations	No	Subject to survivor and stopping bias
There is an additional statistical subtlety: the Schwinger trajectory forms a Markov process. The distribution of the next state depends on the current basis.

Consequently, transition observations should not automatically be treated as independent Bernoulli trials sharing the vacuum-state target probability. The hardware milestone should preserve input-basis information and compare each transition with its applicable registered reference row.
Recommended hardware report
The first integrated hardware run should publish the following six distinct results.

A. Scheduled physical trajectory
- Every preregistered height.
- Input basis.
- Selecting beacon index and authenticated pulse.
- Forced successor.
- Independently recomputed reference weights.
B. Evidence coverage
- Number of scheduled heights.
- Number of admitted heights.
- Number VERIFIED.
- Number UNVERIFIED.
- Number missing because the chain did not complete.
- Reasons for absence, distinguished from independently corroborated failures.
C. Hardware performance
- Every registered job attempt, including unsuccessful attempts and retries.
- Registered input state and circuit.
- Raw counts and acceptance statistics.
- Backend, job and circuit identities.
- Calibration and provenance evidence.
D. Verification-selection diagnostic

For each relevant successor category, report its share among all scheduled transitions and its share among VERIFIED transitions.

Any difference is a diagnostic of evidence selection, potentially including finite-sample fluctuation. It is not evidence that the physical trajectory has been steered.

E. Adversarial integrity

Demonstrate that all tested producer manipulations leave the complete physical trajectory unchanged under identical fixed beacon inputs.

F. Independent reproducibility

Publish sufficient canonical bytes, reference weights, sidecars and beacon evidence for an independent implementation to reconstruct the entire admitted chain.

Crucially, the reference-weighted physical trajectory must not be presented as an empirical sample of quantum hardware outcomes. It is a beacon-selected trajectory against which hardware evidence is collected.
7. Disposition of every previous v0.4 finding
The following table distinguishes closure by the Design B specification from closure in a tested implementation. Chain 5 has not yet earned implementation-level closure.
Previous finding	Design B disposition	Explanation
P1-Q4-01: prospective commitment grinding	Closed by B	Commitment digest and producer-selected pulse no longer enter the draw. Conditional on prospective schedule registration.
P1-Q4-02: honest but stale timing witnesses	Not applicable	No timing witnesses determine the successor. Any external timing claims still require reliable evidence.
P1-Q4-03: selective verification and early FAIL	Still open	Selection of verification labels remains possible; early FAIL becomes an evidence omission rather than an alternative physical draw.
P0: oversized witness hash domains	Not applicable	Witness receipt domains are removed from the core. Chain 4 had implemented a mapping, but that mapping is not needed here.
P1: closing-record arrival field placement	Not applicable	Arrival fields are removed. Timeliness cannot be claimed from the core records.
P1: numerical LATE reason	Not applicable	No on-chain lateness predicate remains. Reason-code semantics still need external registration if claimed.
P1: receipt bundle framing	Not applicable	Core no longer accepts timing-witness receipts.
P1: FAIL selecting-value comparison	Closed by B design	Both closing kinds require exact equality with the scheduled beacon value. Implementation tests still required.
P1: quantum-tip convention disagreement	Still open	Explicit convention required for inherited inner Record verification.
P2: pure-Python Ed25519 signing side channels	Not applicable	Core successor protocol has no witness signing keys. External authentication remains separately responsible for key security.
The newly measured chain-4 link-field replay defect is also addressed by Design B's explicit parent comparison and removal of commit_hash. It must nevertheless be tested directly, rather than inferred to be fixed merely because the specification requires it.

The additional successor-root issue identified in this review was not among my previous v0.4 findings and should receive its own regression test.
8. The hard question: can quantum measurement determine the successor without producer choice?
Yes, conditionally. But a construction requires more than a randomness beacon, a measurement digest or a commitment to a hardware job.

There are two different problems:
1. Preventing someone from predicting which measurement outcome will be favorable.
2. Preventing someone from choosing between different measurement outcomes after they have become available.
Cryptographic timing techniques can help with the first.

The second requires enforceable uniqueness and availability of the eligible measurement evidence.
8.1 Why the obvious alternatives fail
Candidate mechanism	What it accomplishes	Remaining problem
Beacon-chosen measurement settings	Prevents unrestricted advance preparation for a known challenge	Producer can submit multiple jobs after learning the settings
Commit to job identifier before pulse	Establishes existence of a job identifier	Does not prove the job is unique, genuinely executed once or its result disclosed
Commit to histogram before pulse	Restricts retrospective histogram construction	Multiple prospective commitments recreate P1-Q4-01
Verifiable delay function	Imposes a sequential computational cost and may delay knowledge	Does not impose exclusive admission or prevent candidate submissions and withholding
Multiparty measurement with ordinary commit-reveal	Distributes influence among participants	Last revealer may withhold, abort or influence availability
Signed provider results	Authenticates a provider's statement	Multiple signed jobs may still exist; producer may suppress unfavorable results
Unique provider execution with independently available result	Establishes one eligible result	Requires trust in execution uniqueness, publication and the authoritative registry
A verifiable delay function evaluates a computation in a manner intended to require sequential work. It does not constitute a proof that a particular physical measurement was performed once.

Similarly, a commitment identifies an object. It does not ordinarily restrict how many other objects were also committed.

These mechanisms are useful components, but none alone solves the retry problem.
8.2 A constructive proposal: Design C, uniquely sequenced quantum measurement
I propose the following as a separate research track, not as a modification to chain 5.

Design C — canonical single-execution measurement with a subsequent beacon draw.

It requires a trusted non-equivocating measurement authority or an equivalent distributed sequencing mechanism under explicit security assumptions.
1. Register the slot
   
   One experiment identity, quantum height, input basis and prescribed circuit.
2. Reserve one execution
   
   The authoritative sequencer irrevocably reserves a unique provider job.
3. Perform the measurement
   
   The provider executes the reserved job according to the registered policy.
4. Publish the complete result
   
   An authenticated terminal result is independently available before the selecting pulse.
5. Obtain the scheduled beacon
   
   Its value was not available when the terminal measurement result was fixed.
6. Apply the successor
   
   The measured histogram determines the cumulative transition weights; the beacon selects a residue.

A. Public registration
For each experiment, register:
- Unique experiment identifier \(E\).
- Genesis and model commitments.
- Fixed measurement-circuit mapping for every allowed input basis.
- Shot count and acceptance predicate.
- Measurement authority public keys.
- Beacon identity.
- Fixed selection schedule.
- Measurement-finalization deadline before each selecting pulse.
- Failure and availability policy.
- Evaluation horizon.
If multiple circuits are registered as valid implementations of the same measurement, the selection of the circuit must be deterministic or independently scheduled rather than producer-selected.
B. Unique measurement slot
Define the slot identifier:
\[
L_h=H_{\mathrm{slot}}(E\parallel
\mathrm{LE64}(h))
\]

For every slot, the measurement authority must maintain an atomic durable reservation.

The slot may acquire:
- One unique provider job identifier.
- One canonical input basis and circuit.
- One terminal result.
The authority refuses alternative jobs for an already reserved slot.

It does not release a reservation merely because a job was canceled, produced an undesirable result, failed acceptance or encountered a provider error.

A further execution requires a different, independently registered research attempt. It cannot replace the original slot's primary result.
C. Result certificate
The authority issues one terminal certificate for the slot. A proposed canonical certificate contains:
- Experiment and slot identifiers.
- Quantum height and input basis.
- Registered logical-circuit digest.
- Executed-circuit digest.
- Provider job identity.
- Full raw histogram, or an independently retrievable commitment to its canonical bytes.
- Terminal execution status.
- Calibration evidence digests.
- An authenticated sequencing or publication proof.
The certificate must be publicly retrievable and finalized before the scheduled selecting pulse.

The producer is not the sole holder of the result.

The authority must maintain a publicly auditable non-equivocation record. Two conflicting terminal certificates for the same slot invalidate that authority's uniqueness claim and the affected experiment's integrity claim.
D. Measurement-dependent successor
For a passing canonical measurement, let \(c_b\) denote the observed count for neutral basis \(b\), and let:
\[
M=\sum_{b\in\mathrm{NEUTRAL}}c_b
\]

Commit to the canonical full histogram:
\[
D_h=H_{\mathrm{hist}}(
\mathrm{LE32}(c_0)\parallel\cdots
\parallel\mathrm{LE32}(c_{15}))
\]

After the selecting pulse is published, compute:
\[
d_h=H_{\mathrm{selectC}}\left(
P_{i_h}\parallel L_h\parallel D_h
\right)
\]

\[
j_h=\mathrm{LE64}(d_h[0:8])\bmod M
\]

Choose the first neutral basis whose cumulative measured count exceeds \(j_h\).

This construction uses the actual measured histogram in two distinct ways:
1. Its digest alters the hash input.
2. Its measured relative frequencies determine the cumulative selection intervals.
Conditional on the histogram and ideal hash-derived uniformity, the successor distribution approximates:
\[
P(b_h=b\mid c)=\frac{c_b}{M}
\]

with negligible modulo bias.

This differs from Design B. Under Design C, changing the certified measurement while holding other inputs constant can change the selected basis.

The measurement is therefore a causal input to the successor function.
E. Deterministic failure handling
For a uniquely certified terminal hardware error or a histogram that fails the frozen acceptance predicate, the registration specifies a deterministic reference-weighted fallback, determined from the scheduled beacon.

The transition is UNVERIFIED.

The terminal error or unsuccessful histogram must already be fixed in the authoritative public record before the selecting pulse. The producer cannot decide between successful and unsuccessful certificates after learning the pulse.

If no unique terminal certificate can be authenticated, the chain halts at that height.

Allowing the producer to interpret missing evidence as either success or failure would restore a choice. Allowing a replacement job would restore a retry.

There is no discretionary retry path.
F. Independent verification
Any validator obtains the canonical certificate from the registered authority or authoritative log, independently of the producer's publication decision.

The validator verifies:
- Slot uniqueness under the registered authority.
- Input basis and circuit.
- Terminal result and measurement evidence.
- Finalization before the selecting pulse.
- Numerical acceptance.
- The applicable measured or fallback successor rule.
- Canonical state root and chain linkage.
The producer's REVEAL is now a transmission mechanism for independently available evidence, not an opportunity to choose which result the world considers authoritative.
8.3 Trust assumptions of Design C
Party or mechanism	Required assumption
Measurement provider	Executes and reports the registered physical measurement faithfully
Slot sequencer	Authorizes at most one eligible execution and one terminal result per slot
Public result log	Makes the unique terminal result independently available and does not equivocate
Beacon	Supplies the registered, impartial selecting value after result finalization
Validator	Correctly implements certificate, circuit, statistic and state-transition rules
No assumption about the producer's honesty is required for successor selection, provided those other assumptions hold.

The producer can still go offline, disrupt availability or submit malformed data. It cannot select an alternative eligible result or force a different successor.

A trusted authority can be replaced by an appropriately designed Byzantine-fault-tolerant sequencing system. That reduces reliance on any particular participant, but does not remove the need for an authoritative notion of uniqueness, ordering and availability.

Independent measurement authorities alone are insufficient unless their aggregation, publication and failure rules also prevent last-participant choice.
8.4 Why result availability is indispensable
Suppose that there exists a unique authentic hardware outcome \(M\), but only the producer can access it.

The protocol permits:
- Publish \(M\): successor \(F(M)\).
- Withhold \(M\): use fallback successor \(G\).
Whenever \(F(M)\ne G\), the producer has a choice between physical transitions.

Therefore, even a perfectly unique hardware measurement does not solve the problem if the producer can choose whether the result becomes an input to the state transition.

The secure options are:
1. Make the result independently available.
2. Halt when it is not independently available, accepting the liveness cost.
3. Use a fallback that is identical to the measurement-driven successor, which is generally impossible without already knowing the result.
A protocol cannot both depend nontrivially on a privately held result and guarantee progress independent of the holder's disclosure decision without introducing additional assumptions or mechanisms.
8.5 The impossibility argument under the present trust model
Assume:
- The producer controls measurement requests and result publication.
- The verifier cannot independently establish that exactly one physical execution was eligible.
- The verifier accepts more than one possible measurement result as valid evidence at a slot.
- The successor genuinely depends on the submitted result.
Then there exist admissible results \(x\) and \(y\) for which:
\[
F(x)\ne F(y)
\]

A producer able to obtain or construct both can select between two admissible successor states.

That is a retry or selection opportunity by construction.

Removing retrospective knowledge of the beacon can make the choice less convenient. It does not establish uniqueness of the eligible measurements.

Consequently, under the present public-byte-only verification model, the project cannot simultaneously claim:
- Measurement-dependent state transitions.
- No producer opportunity to obtain or choose alternative eligible measurements.
- Unconditional progress despite producer withholding.
- No trusted execution, unique-sequencing or independent-availability assumption.
Design C resolves the contradiction by introducing explicit assumptions about measurement uniqueness and availability.

Design B resolves it in a different way: by removing measurement evidence from the successor function.
8.6 Which direction should the quantum track take?
My recommendation is to maintain two distinct research tracks.
	Design B — Chain 5	Design C — proposed research
Immediate objective	Producer-independent physical trajectory	Measurement-dependent physical trajectory
Successor weights	Exact registered reference	Certified measured histogram
Measurement affects physical successor	No	Yes
Per-height producer grinding	Eliminated under fixed beacon assumptions	Eliminated conditionally on unique execution and result availability
Additional trusted sequencer	Not required for the physical basis	Required functionally; may be distributed
Hardware milestone	Proceed after conformance clearance	Not yet ready
Complexity	Lower	Substantially higher
Ship Design B first.

Use it to demonstrate robust integration of real hardware measurement evidence into a reproducible, adversarially tested ledger trajectory.

Then investigate Design C as a genuinely measurement-dependent successor mechanism.

Do not make the entire hardware programme dependent on solving a distributed execution-uniqueness problem that is separate from the lattice Schwinger physics.

The two tracks are complementary. They answer different research questions.
9. Whole-dimension Quantum assessment
As of pinned commit 0efb1d1a56d803428cc1aea1571031060166cb6b8.1 / 10
Hardware freeze blocked

Physical model and mathematics

9.1

Experimental methodology

9.0

Hardware evidence

7.8

Ledger integration

8.5

Adversarial integrity

6.3

Reproducibility

8.6


Dimension	Weight	v0.4 assessment	Current assessment
Physical model and mathematics	20%	9.1	9.1
Experimental methodology	15%	9.0	9.0
Hardware evidence	20%	7.8	7.8
Ledger integration	15%	8.8	8.5
Adversarial integrity	20%	6.8	6.3
Reproducibility	10%	8.2	8.6
Weighted total	100%	8.23	8.125
All scores and weights are subjective engineering assessments, not measured scientific quantities.
Why the score falls despite substantial progress
Chain 4 successfully addresses backdating under its stated honest-witness assumptions.

The project should receive credit for:
- Implementing and testing new witness machinery.
- Discovering and measuring a more subtle successful attack.
- Publishing the negative result rather than suppressing it.
- Identifying the second replay defect.
- Constructing a materially simpler architectural alternative.
Nevertheless, the merged protocol remains vulnerable to strong producer steering and noncanonical replay. I cannot award it the projected security score for successfully hardened chain 4.

The improvement in reproducibility offsets some of the reduction in adversarial integrity.

The hardware evidence remains unchanged for this assessment: as stated in the brief, the phase-sensitive walk passed on IBM Fez and failed on IBM Kingston, and no integrated quantum-block hardware run has yet occurred.
What a 9 requires
Requirement	Evidence needed
Design B implementation	Complete, independently reviewed chain-5 implementation
Producer-steering resistance	Analytic invariance plus paired adversarial tests with identical beacon inputs
Canonical replay	Every constrained field validated; freely supplied evidence committed without normalization
Schedule integrity	Prospectively anchored unique registration and fixed horizon
Beacon integrity	Authenticated canonical values, missing-pulse and equivocation handling
Independent verifier	Byte-identical chain-5 replay in a second language
Hardware evidence	Registered integrated chain completed with all failures retained
Phase-sensitive replication	Prospectively tested explanation of the Fez–Kingston discrepancy
Schwinger experiment	Execution and publication of the frozen registered hardware experiment
Scientific reporting	Separation of scheduled physical trajectories, verification coverage and measured hardware distributions
A plausible conditional engineering progression is:
Current merged project

8.1

Design B implemented and adversarially tested

8.6

Independent replay and authenticated beacon clearance

8.8

Integrated hardware milestone and stronger phase replication

9.1

Conditional reviewer estimates, not earned future scores or measured results.
I do not require a fully realized Design C before awarding the Quantum dimension a 9, provided the white paper accurately describes Design B's narrower scientific claim.

If the project instead claims that its quantum measurements themselves determine simulated state transitions, then Design B cannot substantiate that claim regardless of its implementation quality.
Part 2 — Contract v0.5
Specification disagreements and reconciliation points
I have deliberately preserved the two record layouts and fixed-schedule successor mechanism in the Grok brief. The following disagreements should be resolved without adding fields to those layouts.
1. Measurement windows: Timeliness is not verifiable from either proposed record. The contract therefore separates core admission from independently evidenced hardware timing requirements.
2. Every field mutation must be rejected: This is appropriate for independently constrained fields, but not for every possible mutation of legitimately selectable evidence fields. Valid alternatives must instead change the committed record hash.
3. No two byte strings may share a tip: This is a cryptographic collision-resistance property, not an absolute mathematical guarantee.
4. Failure reasons: The Grok brief permits a uint32 reason code but provides no registered enumeration. The core treats it as opaque producer-supplied metadata.
5. Encoding details: I select uint32 version fields, version value 1, and the expressly permitted uint32 FAIL successor field. I also specify new hash-domain names and preserve the chain-4 asymmetric quantum-tip convention. These are proposed interoperability decisions filling details the Grok brief does not fully resolve; they require confirmation against the implementation before freezing.
6. Original successor root: The inherited temporary-record verification must not silently overwrite and thereby avoid checking the original stored successor-state root.
7. Beacon identity: The first-tip formula is preserved exactly. Beacon identity and experiment registration policy must be independently anchored.
The complete proposed contract follows.

FILE: docs/contracts/CONTRACT_QuantumBlock_v0.5_ChatGPT_2026-12-15.md
# CONTRACT_QuantumBlock v0.5

Date: 2026-12-15
Author: ChatGPT
Status: PROPOSED
Registration A: NOT FROZEN
Chain version: 5
Design: B — Beacon schedule
Reference commit: 0efb1d1a56d803428cc1aea1571031060166cb6b

## 1. Scope and non-claims

1.1. Chain 5 advances a registered quantum region through a deterministic, beacon-selected trajectory. Its physical state at each block boundary is one charge-neutral basis of the inherited four-site Schwinger model.

1.2. Each admitted quantum block is either REVEAL or FAIL. Both record kinds advance the quantum height by one and model time by the inherited two ticks.

1.3. A REVEAL establishes that the supplied measurement evidence satisfies the registered numerical acceptance predicate. A FAIL advances the same physical transition without establishing that predicate.

1.4. The physical successor MUST depend exclusively on the scheduled beacon value, current basis and quantum height, under the fixed reference model.

1.5. The successor MUST NOT depend on any of the following:

- Measurement histogram.
- Measurement digest.
- Job identifier.
- Backend name.
- Circuit identifier.
- Calibration information.
- Previous record hash.
- Genesis seed.
- Failure reason.
- Record kind.
- Publication time.
- Verification status.
- Producer identity.
- Witness identity.

1.6. Chain 5 MUST NOT require or admit COMMIT records or timing-witness receipts as part of its core quantum-chain record sequence.

1.7. Given identical genesis, reference model, schedule and canonical beacon values, any two valid histories MUST have identical physical bases at all common quantum heights, even if their evidence records and verification flags differ.

1.8. Chain 5 does not establish uniqueness of the evidence history. Distinct valid measurement records or a REVEAL and FAIL at the same height may produce different evidence-chain tips while producing identical physical successors.

1.9. Chain 5 does not establish that a measurement was performed on quantum hardware. Hardware provenance MUST be evaluated separately using independently authenticated evidence.

1.10. Chain 5 does not establish that a measurement influenced the physical successor. A passing REVEAL verifies the measurement predicate; it does not select or modify the successor.

1.11. Chain 5 does not establish quantum computational advantage, quantum-generated consensus randomness, trustless measurement provenance, Byzantine consensus or immunity to manipulation of the registered beacon or schedule.

1.12. Chains 3 and 4 MUST remain unchanged and independently replayable. Their records MUST NOT be interpreted as chain-5 records.

1.13. All numerical constants in this contract are inherited protocol parameters, analytically derived encoding quantities or proposed registration and conformance requirements. None constitutes a newly measured chain-5 result.

## 2. Records and encoding

### 2.1. Common encoding

2.1.1. All integer fields MUST use unsigned little-endian encoding.

2.1.2. Fixed-width fields MUST have exactly their specified lengths. Padding and trailing bytes not explicitly defined by the applicable format MUST be rejected.

2.1.3. Typed constructors MUST reject negative integers, out-of-range integers, booleans supplied as integers, and fixed-width byte strings of incorrect length. No implicit truncation, wrapping or digest padding is permitted.

2.1.4. H denotes the inherited project BLAKE2b-256 personalized hash helper. Hash outputs are 32 bytes.

2.1.5. Concatenation is denoted by ||. LE32(x) and LE64(x) denote canonical unsigned four-byte and eight-byte encodings respectively.

2.1.6. The inherited qb.Genesis, qb.Manifest, qb.Record, physical model, state-root function, statistics function and reference-weight function MUST retain their existing encodings and semantics except for the successor override explicitly defined in section 3.10.

### 2.2. Hash domains

2.2.1. The following ASCII personalization values are proposed for chain 5 and MUST be identical in all conforming implementations of this contract:

| Identifier | ASCII personalization |
| --- | --- |
| P_START5 | st-qb-c5-start |
| P_SELECT5 | st-qb-c5-select |
| P_REVEAL5 | st-qb-c5-reveal |
| P_FAIL5 | st-qb-c5-fail |

2.2.2. No domain exceeds the inherited BLAKE2b personalization limit of sixteen bytes.

2.2.3. No implementation may silently truncate, replace, prefix-hash or reinterpret these personalization strings.

2.2.4. Exact hash-domain bytes MUST be reconciled with the independent implementation and included in golden vectors before the hardware registration is frozen.

### 2.3. Genesis and initial chain state

2.3.1. The conceptual public constructor is:

    Chain5.start(
        genesis,
        manifest,
        pulse_lookup,
        start_pulse,
        stride
    )

2.3.2. start_pulse MUST be an integer in the inclusive range zero through 2^64 - 1.

2.3.3. stride MUST be an integer in the inclusive range one through 2^64 - 1.

2.3.4. The initial outer chain tip MUST be:

    H(
        P_START5,
        genesis.hash()
        || LE64(start_pulse)
        || LE64(stride)
    )

2.3.5. The initial inner quantum tip MUST be genesis.hash(), preserving the distinction between the inherited quantum Record chain and the outer chain-5 evidence sequence.

2.3.6. The initial basis MUST be qb.VACUUM, namely basis 5 under the inherited model.

2.3.7. Initial quantum height, verified count and unverified count MUST all be zero.

2.3.8. The set of consumed measurement-receipt identities MUST initially be empty.

2.3.9. The manifest digest and model digest MUST agree with the inherited genesis commitments.

2.3.10. Neither start_pulse nor stride may be changed after construction or during replay of the same registered chain.

2.3.11. The core first-tip formula does not bind a beacon-provider identity. An experiment invoking hardware clearance or unbiased scheduled-trajectory claims MUST separately bind the beacon identity and verification policy in its publicly anchored registration.

### 2.4. Scheduled selecting pulse

2.4.1. Quantum height zero is genesis. The first advancing block has quantum height one.

2.4.2. The selecting pulse index at quantum height h MUST be:

    sel(h) = start_pulse + h * stride

2.4.3. All arithmetic MUST be checked before serialization or beacon lookup.

2.4.4. A selecting index exceeding 2^64 - 1 MUST be rejected. Arithmetic wrapping MUST NOT create another eligible selecting index.

2.4.5. The selecting pulse value MUST be the canonical 64-byte value returned by the registered pulse lookup for exactly sel(h).

2.4.6. Missing, malformed or conflicting beacon values MUST NOT be replaced with a different pulse, zero-filled bytes, locally generated randomness or another producer-selected value.

2.4.7. A missing scheduled pulse prevents advancement of that height, irrespective of whether the proposed record is REVEAL or FAIL.

### 2.5. Forced successor

2.5.1. The public successor function is:

    forced_successor5(pulse_value, basis, height)

2.5.2. pulse_value MUST contain exactly 64 bytes.

2.5.3. basis MUST belong to the inherited canonical neutral basis sequence:

    (3, 5, 6, 9, 10, 12)

2.5.4. height MUST be a positive representable uint64.

2.5.5. The inherited qb.reference_weights(basis) MUST supply nonnegative integer weights indexed by the canonical neutral basis sequence.

2.5.6. The weights MUST sum to the inherited denominator:

    D = 1_000_000

2.5.7. Compute:

    digest = H(
        P_SELECT5,
        pulse_value
        || LE64(height)
        || LE32(basis)
    )

    j = unsigned_little_endian(digest[0:8]) mod D

2.5.8. Iterate the neutral basis sequence in its canonical order. Maintain a cumulative weight, initially zero. For each basis b, add weights[b]. Return the first b for which the cumulative weight is strictly greater than j.

2.5.9. A zero-weight basis MUST NOT be returned.

2.5.10. No additional input may enter the hash in clause 2.5.7.

2.5.11. The successor distribution is the registered quantized reference distribution, subject to the inherited modulo reduction and the randomness properties of the beacon and hash.

2.5.12. The contract does not claim mathematically exact uniform residues from the modulo operation. The analytic total variation bound attributable solely to reduction of a uniform uint64 modulo D is D / (4 * 2^64).

2.5.13. The successor function MUST produce identical results for REVEAL and FAIL at the same height, given identical prior basis and scheduled pulse.

### 2.6. REVEAL record

2.6.1. REVEAL MUST use magic QCR5 and uint32 format version 1.

2.6.2. The canonical struct is:

    <4sI32sQQ64s543s

2.6.3. Field layout:

| Offset | Length | Type | Field |
| ---: | ---: | --- | --- |
| 0 | 4 | bytes | Magic QCR5 |
| 4 | 4 | uint32 | Version 1 |
| 8 | 32 | bytes | prev_head |
| 40 | 8 | uint64 | height |
| 48 | 8 | uint64 | select_index |
| 56 | 64 | bytes | select_value |
| 120 | 543 | bytes | Inherited qb.Record |

2.6.4. The total REVEAL record length is analytically 663 bytes.

2.6.5. The embedded Record MUST be the original canonical 543-byte measurement Record supplied for admission. No temporary successor substitution may alter the admitted or hashed bytes.

2.6.6. The outer REVEAL hash MUST be:

    H(P_REVEAL5, original_reveal_bytes)

2.6.7. A REVEAL MUST be accompanied by its inherited qb.Sidecars containing the logical circuit, executed circuit and calibration evidence bytes.

### 2.7. FAIL record

2.7.1. FAIL MUST use magic QCF5 and uint32 format version 1.

2.7.2. The canonical struct is:

    <4sI32sQQ64sII

2.7.3. Field layout:

| Offset | Length | Type | Field |
| ---: | ---: | --- | --- |
| 0 | 4 | bytes | Magic QCF5 |
| 4 | 4 | uint32 | Version 1 |
| 8 | 32 | bytes | prev_head |
| 40 | 8 | uint64 | height |
| 48 | 8 | uint64 | select_index |
| 56 | 64 | bytes | select_value |
| 120 | 4 | uint32 | reason_code |
| 124 | 4 | uint32 | successor_basis |

2.7.4. The total FAIL record length is analytically 128 bytes.

2.7.5. The uint32 successor_basis representation is selected from the alternatives expressly permitted by the chain-5 implementation brief.

2.7.6. The outer FAIL hash MUST be:

    H(P_FAIL5, original_fail_bytes)

2.7.7. reason_code is producer-supplied opaque uint32 metadata in the core protocol. No individual reason code establishes that an asserted external event occurred.

2.7.8. A registered experiment MAY define an external reason-code enumeration and associated corroboration policy. Such a policy MUST NOT change the core successor function.

2.7.9. FAIL MUST NOT consume a measurement-receipt identity. Any separately archived unsuccessful measurement evidence is experimental metadata rather than an embedded FAIL payload.

2.7.10. Core replay represents a FAIL with no qb.Sidecars.

### 2.8. Evidence-chain identity

2.8.1. prev_head in both outer record kinds MUST designate the current outer chain tip before admission.

2.8.2. The embedded qb.Record.parent_hash MUST designate the current inner quantum tip before admission.

2.8.3. Following REVEAL, the new inner quantum tip MUST be the hash of the original embedded qb.Record.

2.8.4. Following FAIL, the new inner quantum tip MUST be the outer FAIL hash.

2.8.5. Following either closing kind, the new outer chain tip MUST be the hash of the original serialized outer record.

2.8.6. These asymmetric inner-tip rules preserve the chain-4 convention while keeping all such hashes outside the chain-5 successor-selection function.

### 2.9. Replay encoding

2.9.1. The conceptual public replay interface is:

    replay(
        genesis,
        manifest,
        records,
        pulse_lookup,
        start_pulse,
        stride
    )

2.9.2. records MUST contain the ordered sequence of pairs:

    (original_outer_record_bytes, sidecars_or_none)

2.9.3. REVEAL pairs MUST contain the sidecars required by the inherited verifier. FAIL pairs use none.

2.9.4. Replay MUST use the same admission path and validation predicates as ordinary byte-level append.

2.9.5. Replay MUST NOT repair, replace or silently discard incorrect stored parent, height, pulse, successor or root fields.

2.9.6. Every accepted original outer record and every accepted original embedded Record MUST be committed by the stated hash functions.

2.9.7. Freely supplied valid fields MUST remain committed even if their values do not affect the physical successor.

2.9.8. The required uniqueness property is that different accepted evidence histories commit to their respective original bytes, subject to the collision resistance of H. This is not a claim that a finite-length hash is mathematically injective.

## 3. Admission rules and rejection identifiers

The following identifiers are proposed normative conformance labels. An implementation using different internal exception names MUST document an unambiguous mapping before freeze.

Tests targeting a particular rejection rule MUST otherwise satisfy the prerequisite checks for reaching that rule.

### 3.1. C5-GENESIS

3.1.1. Reject a malformed inherited genesis.

3.1.2. Reject a manifest whose digest does not match the genesis manifesto commitment.

3.1.3. Reject a model digest different from the inherited registered model digest.

3.1.4. Reject an inherited manifest that violates its canonical encoding or uniqueness requirements.

### 3.2. C5-SCHEDULE

3.2.1. Reject a start_pulse outside its allowed uint64 range.

3.2.2. Reject a stride of zero or outside its allowed uint64 range.

3.2.3. Reject booleans or noninteger values supplied for either schedule parameter.

3.2.4. Reject an attempted schedule substitution when replaying a particular registered chain.

### 3.3. C5-FORMAT

3.3.1. Reject an outer record whose length differs from the exact length specified for its recognized kind.

3.3.2. Reject any unsupported format version.

3.3.3. Reject trailing bytes, truncated fields and noncanonical encodings.

3.3.4. Reject invalid typed-constructor arguments before serialization can truncate, pad or reinterpret them.

### 3.4. C5-KIND

3.4.1. Reject any outer record with magic other than QCR5 or QCF5.

3.4.2. Reject COMMIT records, timing-witness receipts and records from historical chain versions.

### 3.5. C5-HEIGHT

3.5.1. Require:

    outer.height == current.quantum_height + 1

3.5.2. Reject repeated heights, skipped heights and attempts to return to a previously settled height within one admitted history.

3.5.3. For REVEAL, require:

    embedded_record.height == outer.height

### 3.6. C5-OVERFLOW

3.6.1. Reject advancement beyond the representable uint64 quantum height.

3.6.2. Reject any computation of sel(height) whose multiplication or addition would exceed the representable uint64 selecting-index range.

3.6.3. All derived counters and serialized quantities MUST remain representable in their declared encodings.

3.6.4. A rejected overflow MUST NOT invoke the beacon lookup using a wrapped index.

### 3.7. C5-PARENT

3.7.1. Require:

    outer.prev_head == current.chain_tip

3.7.2. Apply this comparison to the original stored prev_head before computing the new tip.

3.7.3. For REVEAL, require:

    embedded_record.parent_hash == current.quantum_tip

3.7.4. An otherwise valid record from another evidence fork is not appendable to the current tip without rebuilding it for the appropriate parent and satisfying every other admission rule.

### 3.8. C5-SELECT-INDEX

3.8.1. Require:

    outer.select_index == sel(outer.height)

3.8.2. No producer-selected alternative index is admissible.

3.8.3. The beacon lookup MUST use the independently computed scheduled index.

### 3.9. Beacon checks

3.9.1. C5-PULSE-MISSING: reject when the canonical value for the scheduled selecting index is unavailable.

3.9.2. C5-BEACON-FORMAT: reject when the lookup does not supply exactly 64 bytes.

3.9.3. C5-BEACON-MISMATCH: require exact equality between outer.select_value and the canonical lookup result.

3.9.4. C5-BEACON-CONFLICT: where the registered authentication adapter establishes conflicting values for the same pulse index, suspend admission under that registration.

3.9.5. A validator MUST NOT interpret a lookup failure as permission to substitute another index or value.

3.9.6. The core callback compares pulse values; it does not by itself authenticate their provenance. Beacon authentication is an explicit external prerequisite for the corresponding experiment-level claim.

### 3.10. REVEAL admission

3.10.1. C5-SIDECAR: reject REVEAL without the required inherited qb.Sidecars.

3.10.2. C5-RECORD: parse the original embedded bytes using qb.Record.from_bytes. Reject malformed or noncanonical inherited measurement Records.

3.10.3. C5-JOB-REUSED: reject if the exact tuple

    (
        record.backend_name,
        record.job_id,
        record.circuit_index
    )

already belongs to the current history's consumed measurement-receipt set.

3.10.4. C5-ACCEPTANCE: independently recompute the registered integer statistics from the complete histogram and the reference weights of the current input basis. Reject invalid histograms and histograms that fail the inherited numerical acceptance predicate.

3.10.5. C5-VERDICT: require the original stored Record.verdict to equal 1.

3.10.6. C5-SUCCESSOR: independently compute:

    forced = forced_successor5(
        canonical_select_value,
        current.basis,
        outer.height
    )

Require the original embedded Record.successor_basis to equal forced.

3.10.7. C5-SUCCESSOR-ROOT: independently require:

    original_record.successor_state_root
        == qb.state_root(genesis.region_id, forced)

The comparison MUST be applied to the original stored field, not a temporary replacement.

3.10.8. C5-QUANTUM: verify every applicable inherited measurement-record constraint using qb.Chain.verify_record on a temporary Record.

3.10.9. Construct the temporary inherited chain with:

- The original registered genesis.
- The original registered manifest.
- The current physical basis.
- The current quantum height.
- The current inner quantum tip.
- The current consumed measurement-receipt set.

3.10.10. Compute the temporary empirical successor required by the inherited verifier using its existing qb.select function, with the current genesis hash, inner quantum tip, incoming height, region identifier and original histogram.

3.10.11. Construct a temporary copy of the original embedded Record, replacing only:

- successor_basis, with the inherited empirical successor.
- successor_state_root, with the inherited root corresponding to that temporary successor.

3.10.12. Submit this temporary copy and the original sidecars to qb.Chain.verify_record.

3.10.13. The temporary substitution MUST NOT bypass the original forced-successor and forced-root comparisons in clauses 3.10.6 and 3.10.7.

3.10.14. Inherited verification MUST enforce, among other fields:

- Region identifier.
- Parent state root.
- Input basis.
- Model digest.
- Manifest digest.
- Registered circuit index and logical-circuit digest.
- Executed-circuit digest and supplied sidecar.
- Calibration digest and supplied sidecar.
- Receipt-identity uniqueness.
- Shot count.
- Full histogram encoding.
- Neutral-shot count.
- Particle sum.
- Field-energy sum.
- Total-variation numerator.
- Reference denominator.
- Numerical verdict consistency.

3.10.15. The temporary empirical successor is solely an adapter for the inherited verifier. It MUST NOT be applied to the chain state, admitted into the persisted Record, or substituted into the record hash.

3.10.16. Chain 5 MUST NOT require the selected forced basis to have a nonzero count in the measured histogram. The forced successor follows the registered reference weights, not empirical histogram support.

3.10.17. The original measurement Record bytes MUST be retained without normalization.

### 3.11. FAIL admission

3.11.1. C5-REASON: require a canonically representable uint32 reason_code. No external truth value is inferred from its numerical value.

3.11.2. C5-SUCCESSOR: require the original stored FAIL successor_basis to equal:

    forced_successor5(
        canonical_select_value,
        current.basis,
        outer.height
    )

3.11.3. C5-SIDECAR: reject noncanonical replay framing that represents a FAIL as carrying an inherited measurement Record's sidecars.

3.11.4. FAIL does not require a passing histogram.

3.11.5. FAIL does require the same scheduled pulse and successor computation as REVEAL.

3.11.6. FAIL MUST NOT authorize a new selecting pulse, retry, height reuse or replacement transition.

3.11.7. A FAIL reason describing lateness does not establish actual lateness. Independently corroborated timing evidence is required for such a reporting claim.

### 3.12. C5-CANONICAL

3.12.1. Any decoded outer record MUST re-encode to the identical original byte sequence.

3.12.2. All constrained stored fields MUST be compared with their independently computed, inherited or registered values.

3.12.3. All admissible producer-supplied evidence fields MUST be preserved exactly in the original hashed bytes.

3.12.4. If changing an unconstrained field produces another otherwise valid record, the alternative MAY be admitted from the same valid parent on an alternative evidence history.

3.12.5. Such an alternative record MUST receive the hash of its own original bytes, not the previous record's hash through normalization.

3.12.6. Sidecar contents that are included in inherited digest commitments MUST match those commitments.

### 3.13. Successful admission and state accounting

3.13.1. After every successful admission, set:

    basis = forced_successor
    quantum_height = previous_quantum_height + 1

3.13.2. Increment the verified count by one for REVEAL, leaving the unverified count unchanged.

3.13.3. Increment the unverified count by one for FAIL, leaving the verified count unchanged.

3.13.4. Update the inner and outer tips according to section 2.8.

3.13.5. For REVEAL, add the original measurement-receipt identity to the consumed set.

3.13.6. For FAIL, preserve the consumed set unchanged.

3.13.7. At every admitted height:

    quantum_height
        == verified_count + unverified_count

3.13.8. Model time after h admitted blocks MUST correspond to h applications of the inherited two-tick transition, including UNVERIFIED blocks.

### 3.14. C5-ATOMIC

3.14.1. An unsuccessful admission MUST leave the complete prior admitted state unchanged.

3.14.2. A successful admission MUST atomically establish the new physical basis, height, tips, counters and consumed-receipt set.

3.14.3. Durable storage, where implemented, MUST NOT acknowledge a completed admission while retaining only a proper subset of its required committed record and sidecar bytes.

3.14.4. Restart and replay MUST reconstruct the same state from the registered initial configuration and admitted evidence sequence.

### 3.15. Trajectory

3.15.1. The trajectory() interface MUST return one ordered entry for every admitted advancing block:

    (height, successor_basis, verified_flag)

3.15.2. The verified flag MUST be true for REVEAL and false for FAIL.

3.15.3. The trajectory MUST NOT omit FAIL blocks, unfavorable outcomes or unsuccessful measurement heights that were admitted as FAIL.

3.15.4. trajectory() MUST return only admitted blocks. Independently reconstructed but unpublished scheduled states MUST be identified separately when reported.

3.15.5. Mutating admissible evidence while preserving the same prior physical state, height and canonical scheduled pulse MUST NOT change the physical basis component of the trajectory.

## 4. Trust statement

### 4.1. Producer independence

4.1.1. The producer need not be honest for physical trajectory integrity, subject to every accepted transition satisfying section 3 and identical registered beacon inputs.

4.1.2. The producer can choose admissible measurement evidence or absence of such evidence, affecting verification flags and evidence-chain hashes.

4.1.3. A producer's refusal to publish a block may prevent progress but MUST NOT authorize a different successor at that height.

### 4.2. Registration authority

4.2.1. For a prospectively unbiased experimental claim, the following configuration MUST be publicly anchored before the first eligible selecting pulse is available:

- Unique experiment identity.
- Genesis commitment.
- Manifest commitment.
- Model and selection-rule version.
- Beacon identity and authentication policy.
- start_pulse.
- stride.
- Evaluation horizon.
- Stopping rule.
- Hardware submission and retry policy.
- Applicable external measurement-window policy.

4.2.2. Changing the schedule after eligible pulses have become available constitutes a new registration, not an amendment preserving the original prospectively unbiased claim.

4.2.3. Abandoned, incomplete and superseded registrations MUST remain in the public experimental accounting.

### 4.3. Beacon assumptions

4.3.1. Physical trajectory uniqueness across observers requires agreement on the canonical beacon value at each scheduled index.

4.3.2. An impartial statistical trajectory claim additionally requires the registered beacon-generation process and selection hash to provide suitably unpredictable, unmanipulated draws.

4.3.3. Beacon signatures, where used, establish the authenticated source of a value rather than proving impartial randomness generation by themselves.

4.3.4. The experiment MUST preserve sufficient authenticated pulse evidence for independent historical replay.

4.3.5. Missing pulses halt advancement at the affected height.

4.3.6. Conflicting authenticated pulses invalidate the affected common-trajectory claim pending resolution.

4.3.7. No recovery policy in this version may replace a scheduled pulse with another pulse.

### 4.4. Evidence-history trust

4.4.1. Chain 5 does not specify an authoritative fork-choice rule among multiple valid evidence histories.

4.4.2. Competing valid histories MUST agree on physical bases at common heights under identical registered beacon inputs, but need not agree on verification flags or evidence-chain tips.

4.4.3. Any application requiring one authoritative evidence history MUST separately declare and enforce its canonical-log or consensus policy.

4.4.4. Any application paying for measurement evidence MUST independently prevent double settlement across different evidence histories or experiment aliases.

### 4.5. Measurement authority

4.5.1. A claim that evidence originated on physical quantum hardware requires independent authentication of the corresponding provider data and its relationship to the registered circuit and experiment.

4.5.2. The inherited provider receipt tuple is a per-history deduplication key. Its uniqueness alone does not authenticate hardware provenance.

4.5.3. A claim about first-attempt hardware reliability requires a complete authenticated attempt log and a predeclared first-attempt counting rule.

4.5.4. A claim about timely evidence requires independent timing evidence. Neither scheduled beacon equality nor the presence of a REVEAL alone establishes measurement or publication time.

### 4.6. Downstream randomness

4.6.1. Evidence-chain tips include producer-selectable evidence.

4.6.2. Applications MUST NOT cite the physical trajectory-independence proposition as establishing randomness integrity for downstream functions that use freely variable evidence-chain tips as randomness inputs.

## 5. Meaning of VERIFIED and UNVERIFIED

### 5.1. VERIFIED

5.1.1. VERIFIED means that a REVEAL was admitted and satisfied all applicable chain-5 and inherited numerical measurement-verification rules.

5.1.2. In particular, VERIFIED requires a passing histogram, correct input basis, registered circuit, matching sidecars, consistent stored statistics, unique receipt identity within the history, forced successor and correct forced successor root.

5.1.3. VERIFIED does not mean that the measurement selected the physical successor.

5.1.4. VERIFIED does not mean that the measurement was performed on physical quantum hardware unless independently authenticated provenance is also established.

5.1.5. VERIFIED does not mean that the result was the first or only hardware attempt.

5.1.6. VERIFIED does not mean that the result arrived within a measurement window.

5.1.7. VERIFIED does not establish that the producer had no opportunity to select among candidate passing measurement records.

5.1.8. VERIFIED is not evidence of quantum computational advantage.

### 5.2. UNVERIFIED

5.2.1. UNVERIFIED means that a FAIL was admitted and the forced physical transition advanced without an admitted passing measurement Record for that height.

5.2.2. UNVERIFIED does not independently establish that a hardware execution occurred.

5.2.3. UNVERIFIED does not independently establish that an attempted measurement failed.

5.2.4. UNVERIFIED does not permit another physical draw at the same height within the admitted history.

### 5.3. Statistical interpretation

5.3.1. The primary physical trajectory sample MUST include every preregistered height for which the scheduled state can be reconstructed, subject to the registered stopping and missingness rules.

5.3.2. Admitted physical transitions, independently reconstructed scheduled states and missing scheduled states MUST be distinguished.

5.3.3. Physical transition statistics MUST NOT be restricted to VERIFIED heights.

5.3.4. Transition statistics MUST preserve or condition on the applicable input basis where reference transition probabilities depend on that basis.

5.3.5. The verification fraction MUST be reported separately from the physical transition distribution.

5.3.6. The target share among VERIFIED blocks MUST NOT be interpreted as an unbiased estimate of the target share across the complete scheduled trajectory.

5.3.7. Hardware acceptance statistics MUST include the complete preregistered denominator of attempts applicable to the stated claim, not merely admitted passing REVEAL records.

5.3.8. Hardware shot distributions and reference-weighted scheduled trajectory distributions MUST be identified separately.

## 6. Hardware exit criteria

All thresholds in this section are proposed registration requirements, not measured chain-5 results.

### 6.1. Pre-hardware freeze

6.1.1. Hardware execution under this contract MUST NOT begin until the final specification and implementation agree on:

- Exact record encodings.
- Exact hash domains.
- First outer tip and initial inner quantum tip.
- Reference-weight selection.
- Original embedded Record validation.
- Rejection identifiers or their documented mappings.
- Beacon authentication policy.
- Replay semantics.
- Verification-status reporting.

6.1.2. The project MUST retain the registered model, reference weights, shot count, acceptance predicate, circuit family and transpilation policy.

6.1.3. Backend eligibility, calibration collection, provider provenance and submission-attempt rules MUST be frozen before the first registered hardware job.

6.1.4. The publicly registered schedule MUST accommodate the intended hardware submission policy. The schedule MUST NOT be changed to accommodate unfavorable results or late jobs after the relevant selecting values become available.

6.1.5. The registered hardware horizon MUST fit within the representable height and scheduled-index range.

6.1.6. The beacon archive and authentication adapter MUST be independently replayable.

6.1.7. Independent implementations MUST agree byte for byte on the golden accepted records and their corresponding hashes and resulting states.

### 6.2. Adversarial pre-hardware gate

6.2.1. Every mandatory conformance vector in section 7 MUST pass.

6.2.2. Every specified mutation test MUST be killed by a genuine behavioral assertion.

6.2.3. Malformed records and rejected mutations MUST leave the complete prior admitted state unchanged.

6.2.4. Every paired producer-steering experiment specified in section 7.5 MUST preserve the physical basis at every compared height.

6.2.5. A zero observed aggregate gain without paired per-height equality MUST NOT satisfy clause 6.2.4.

6.2.6. The selective-verification experiment MUST expressly demonstrate and report the distinction between the full-sample target share and the VERIFIED-subset target share.

### 6.3. Registered hardware milestone

6.3.1. The proposed minimum operational milestone retains the v0.4 proposed threshold:

- Twenty consecutive registered quantum transitions.
- At least eighteen admitted VERIFIED transitions.
- Every scheduled height represented by a REVEAL or FAIL.
- Every embedded passing measurement authenticated as hardware evidence under the registered provenance policy.

6.3.2. The integer milestone predicate is:

    quantum_height == 20

    verified_count + unverified_count == 20

    10 * verified_count >= 9 * quantum_height

6.3.3. This milestone is an operational integration acceptance threshold. It is not a statistically calibrated test of quantum advantage or an estimate of unbiased hardware reliability.

6.3.4. All admitted REVEAL records MUST individually satisfy the inherited frozen acceptance predicate.

6.3.5. No aggregate numerical success rate can rescue an individually invalid REVEAL.

6.3.6. All submitted hardware jobs and their terminal statuses MUST be recorded, including unsuccessful attempts, incomplete jobs and retries.

6.3.7. If the registration claims first-attempt hardware reliability, only the preregistered first eligible attempt at each height may contribute to that primary claim.

6.3.8. If the registration specifies a measurement window, its satisfaction MUST be independently evidenced and reported as an additional registration-level check.

6.3.9. The core VERIFIED count MUST NOT be misrepresented as independent evidence of hardware-window compliance.

### 6.4. Required published result

6.4.1. The result report MUST enumerate every registered height and provide:

- Quantum height.
- Input basis.
- Scheduled selecting index.
- Canonical selecting value or verifiable reference to it.
- Forced successor basis.
- Admission status.
- Verification flag, if admitted.
- Measurement provenance status.
- Applicable failure or missingness status.

6.4.2. Publish the full admitted trajectory separately from the independently reconstructible scheduled trajectory, if they differ.

6.4.3. Publish the registered attempt count, successful execution count, failed execution count, retry count, passing-histogram count and admitted VERIFIED count separately.

6.4.4. Publish the distribution of physical transitions across the entire applicable preregistered sample.

6.4.5. Publish corresponding descriptive distributions among VERIFIED heights, clearly labeled as potentially selected subsets.

6.4.6. Publish the independent replay results, canonical byte commitments and sufficient evidence to reconstruct the acceptance decisions.

6.4.7. Report incomplete or abandoned registrations rather than silently replacing them with successful registrations.

### 6.5. Withdrawal criteria

6.5.1. Withdraw the operational hardware milestone claim if the registered horizon is not reached or the proposed verified-count threshold is not satisfied.

6.5.2. Withdraw the hardware provenance claim for evidence that cannot be independently authenticated under the registered policy.

6.5.3. Withdraw any measurement-timing claim that lacks the required independent timing evidence.

6.5.4. Withdraw the affected trajectory-integrity claim if two accepted histories with identical genesis, model, schedule and canonical pulses produce different bases at a common height.

6.5.5. Withdraw the affected canonical-replay claim if invalid stored fields can be silently ignored or normalized into an accepted history.

6.5.6. Withdraw the prospective unbiased-schedule claim if the schedule was selected or substituted after the relevant selecting values were available.

6.5.7. Withdraw the independent-replay claim if the registered independent implementations disagree on admitted bytes, tips, physical states, verification flags or receipt consumption.

## 7. Conformance vectors to be produced

These are required future conformance artifacts. They are not represented as already generated or executed.

### 7.1. Common fixture

7.1.1. The proposed shared encoding fixture uses start_pulse = 100 and stride = 5.

7.1.2. The selecting indices at heights one, two and three are therefore analytically 105, 110 and 115.

7.1.3. The fixture begins at the inherited vacuum basis with a valid registered genesis and manifest.

7.1.4. The fixture provides deterministic synthetic 64-byte pulse values for the required indices.

7.1.5. The fixture MUST identify its pulse values and measurement histograms as synthetic, not hardware data.

7.1.6. Unless a vector specifies otherwise, all unrelated fields, sidecars, statistics, parents, roots and receipt identities MUST be valid.

7.1.7. Every rejection mutation MUST be independently applied to a suitable fresh valid fixture.

7.1.8. A vector intending to test a particular inherited field MUST retain valid prerequisite fields or explicitly document the earlier rejection selected by the implementation's validation order.

### 7.2. Required acceptance and rejection vectors

| ID | Fixture or mutation | Expected result |
| --- | --- | --- |
| Q5-01 | Valid genesis, start 100, stride 5 | ACCEPT; canonical first tip |
| Q5-02 | Negative start_pulse | C5-SCHEDULE |
| Q5-03 | Zero stride | C5-SCHEDULE |
| Q5-04 | start_pulse greater than uint64 maximum | C5-SCHEDULE |
| Q5-05 | stride greater than uint64 maximum | C5-SCHEDULE |
| Q5-06 | Boolean supplied as schedule integer | C5-SCHEDULE |
| Q5-07 | Wrong genesis manifest commitment | C5-GENESIS |
| Q5-08 | Wrong genesis model commitment | C5-GENESIS |
| Q5-09 | Unknown outer magic | C5-KIND |
| Q5-10 | Historical COMMIT record | C5-KIND |
| Q5-11 | Unsupported REVEAL format version | C5-FORMAT |
| Q5-12 | Unsupported FAIL format version | C5-FORMAT |
| Q5-13 | Truncated REVEAL | C5-FORMAT |
| Q5-14 | Truncated FAIL | C5-FORMAT |
| Q5-15 | REVEAL with trailing byte | C5-FORMAT |
| Q5-16 | FAIL with trailing byte | C5-FORMAT |
| Q5-17 | Wrong stored REVEAL prev_head | C5-PARENT |
| Q5-18 | Wrong stored FAIL prev_head | C5-PARENT |
| Q5-19 | Repeated outer height | C5-HEIGHT |
| Q5-20 | Skipped outer height | C5-HEIGHT |
| Q5-21 | Height or selecting-index overflow | C5-OVERFLOW |
| Q5-22 | REVEAL at height one naming index 106 | C5-SELECT-INDEX |
| Q5-23 | FAIL at height one naming index 104 | C5-SELECT-INDEX |
| Q5-24 | Scheduled pulse unavailable for REVEAL | C5-PULSE-MISSING |
| Q5-25 | Scheduled pulse unavailable for FAIL | C5-PULSE-MISSING |
| Q5-26 | Lookup supplies a 63-byte value | C5-BEACON-FORMAT |
| Q5-27 | Lookup supplies a 65-byte value | C5-BEACON-FORMAT |
| Q5-28 | Changed stored REVEAL select_value | C5-BEACON-MISMATCH |
| Q5-29 | Changed stored FAIL select_value | C5-BEACON-MISMATCH |
| Q5-30 | Malformed embedded Record | C5-RECORD |
| Q5-31 | Correct outer height; wrong embedded height | C5-HEIGHT |
| Q5-32 | Correct outer parent; wrong embedded parent | C5-PARENT |
| Q5-33 | REVEAL without required sidecars | C5-SIDECAR |
| Q5-34 | FAIL framed with measurement sidecars | C5-SIDECAR |
| Q5-35 | Reused provider receipt identity | C5-JOB-REUSED |
| Q5-36 | Structurally valid histogram failing acceptance | C5-ACCEPTANCE |
| Q5-37 | Passing histogram with stored verdict zero | C5-VERDICT |
| Q5-38 | Incorrect original REVEAL successor_basis | C5-SUCCESSOR |
| Q5-39 | Incorrect original FAIL successor_basis | C5-SUCCESSOR |
| Q5-40 | Correct REVEAL basis; wrong original successor root | C5-SUCCESSOR-ROOT |
| Q5-41 | Wrong embedded input basis | C5-QUANTUM |
| Q5-42 | Wrong embedded parent state root | C5-QUANTUM |
| Q5-43 | Wrong embedded model digest | C5-QUANTUM |
| Q5-44 | Wrong embedded manifest digest | C5-QUANTUM |
| Q5-45 | Unregistered circuit index | C5-QUANTUM |
| Q5-46 | Sidecar content differs from committed digest | C5-QUANTUM |
| Q5-47 | Incorrect stored statistic with passing underlying counts | C5-QUANTUM |
| Q5-48 | Incorrect stored reference denominator | C5-QUANTUM |
| Q5-49 | Fully valid REVEAL | ACCEPT; increment verified count |
| Q5-50 | Fully valid FAIL | ACCEPT; increment unverified count |
| Q5-51 | Valid REVEAL and FAIL from identical initial state | Identical physical successor; different verification flags |
| Q5-52 | Append identical admitted record twice | Second admission rejected |
| Q5-53 | Alternate valid unused job identifier | ACCEPT on alternative history; hash original alternative bytes |
| Q5-54 | Alternate valid opaque FAIL reason | ACCEPT on alternative history; hash original alternative bytes |
| Q5-55 | Changed valid histogram with updated consistent statistics | ACCEPT if otherwise valid; same forced successor |
| Q5-56 | Authenticated pulse conflict identified by adapter | C5-BEACON-CONFLICT |

7.2.1. Q5-40 MUST exercise the original serialized successor root independently of the temporary verifier Record.

7.2.2. Q5-17 and Q5-18 MUST exercise the original serialized parent fields, not merely arguments to a builder that reconstructs the record.

7.2.3. Q5-28 and Q5-29 MUST exercise the original serialized pulse-value fields.

7.2.4. Q5-53 through Q5-55 are commitment-sensitivity vectors, not malformed-record rejection vectors.

7.2.5. All accepted vectors MUST independently assert the resulting physical basis, quantum height, outer tip, inner tip, counters and consumed-receipt set.

7.2.6. All rejected vectors MUST assert complete prior-state preservation.

### 7.3. Field coverage and mutation testing

7.3.1. The implementation MUST provide at least the forty-five genuine behavioral tests requested by the chain-5 build brief.

7.3.2. Every test counted toward this requirement MUST be capable of failing under an appropriately incorrect implementation.

7.3.3. Placeholder assertions, unconditional successes and tautological count-padding tests MUST NOT be included in the claimed test count.

7.3.4. Every constrained outer stored field MUST receive a direct byte-path mutation test.

7.3.5. Every relevant inherited constrained Record field MUST be covered by direct validation tests or identified inherited coverage together with chain-5 adapter regression tests.

7.3.6. Every intentionally variable field for which an alternative can remain valid MUST receive a commitment-sensitivity test.

7.3.7. The implementation MUST provide at least the thirty source-code mutants requested by the chain-5 build brief.

7.3.8. Each mutation pattern MUST be asserted to occur exactly once outside exception-handling logic used to evaluate the mutant.

7.3.9. Each mutant MUST be killed by a named behavioral test. Failure to construct or load a mutant MUST NOT be counted as successful detection of the intended behavioral fault.

7.3.10. A named mutation matrix MUST identify the removed or altered check, the responsible test, and the observed mutation result.

### 7.4. Golden replay artifact

7.4.1. Preserve the requested artifact paths:

    experiments/qblock_chain5_golden.py

    experiments/golden/qblock_chain5_golden.json

7.4.2. The golden fixture MUST include six consecutive valid blocks.

7.4.3. Exactly two of those fixture blocks MUST be FAIL and the remaining four MUST be REVEAL.

7.4.4. The golden data MUST include:

- Canonical genesis and manifest data.
- start_pulse and stride.
- Exact hash-domain bytes.
- Scheduled pulse indices and values.
- Original encoded outer records.
- Original embedded measurement Records where applicable.
- Required sidecar data or independently accessible commitments.
- Outer record hashes.
- Inner quantum tips.
- Physical bases.
- Verification flags.
- Counters.
- Consumed measurement-receipt identities.

7.4.5. The golden data MUST include at least twenty named rejection vectors drawn from section 7.2.

7.4.6. The generator MUST reproduce the existing golden artifact byte for byte under the frozen fixture.

7.4.7. An independent implementation MUST reproduce the canonical record bytes, hashes, physical trajectory and final replay state.

7.4.8. The independent implementation MUST reject the named invalid vectors according to the documented rejection-rule mapping.

### 7.5. Producer-steering experiments

7.5.1. Preserve the requested experiment and output paths:

    experiments/qblock_steer_v5.py

    runs/2026-12-15_qblock_steer_v5.json

7.5.2. Run the proposed two hundred paired trials per attack condition requested by the chain-5 build brief.

7.5.3. Use the same reference target convention as the preserved chain-4 presign experiment.

7.5.4. Every comparison MUST hold genesis, reference model, start_pulse, stride and canonical scheduled pulse values fixed across baseline and attacked arms.

7.5.5. Required attack conditions:

| Attack | Proposed attempted manipulation |
| --- | --- |
| Backdate | Change publication timing or attempt to use historical pulses selectively |
| Presign | Supply sixteen candidate passing histograms |
| Withhold | Evaluate sixteen publication opportunities |
| Abort-and-retry | Attempt ten alternative FAIL closures or height retries |
| Histogram shaping | Supply alternative valid passing histograms |
| Previous-block grinding | Produce sixty-four alternatives for the preceding block's evidence and job identities |
| REVEAL-versus-FAIL | Change verification status while preserving the same scheduled physical step |

7.5.6. For each condition, publish:

- Trial count.
- Registered target.
- Baseline target share.
- Attacked target share.
- Attacked-minus-baseline gain.
- Rejection counts and rule identifiers.
- Paired physical-basis comparison result.
- Any incomplete or withheld histories.

7.5.7. For all compared physical states, require paired equality, not merely equality of aggregate target shares.

7.5.8. The required paired producer-steering gain is analytically zero under the stated fixed-input assumptions. The experiment MUST assert exact equality of the baseline and attacked target indicators wherever the paired state is evaluated.

7.5.9. A withheld publication MUST NOT be silently converted into a successful admitted block. Where the scheduled state is independently computable, report it distinctly from the admission status.

7.5.10. The abort-and-retry test MUST demonstrate that an alternative branch can preserve the same physical successor but cannot append a second closure of an already admitted height to the same history.

7.5.11. The previous-block grinding test MUST use distinct valid evidence records and job identities, not merely identical records replayed repeatedly.

7.5.12. The experiment MUST NOT characterize different legitimate evidence-chain tips as physical-steering successes when their physical bases remain identical.

### 7.6. Selective verification diagnostic

7.6.1. Use the same fixed physical trajectory as the appropriate baseline condition.

7.6.2. Admit REVEAL only for target outcomes, with otherwise valid passing fixture histograms. Admit FAIL for other outcomes.

7.6.3. Publish:

    full_target_share =
        target_outcomes / all_admitted_blocks

    verified_target_share =
        verified_target_outcomes / verified_blocks

    verified_fraction =
        verified_blocks / all_admitted_blocks

7.6.4. If verified_blocks is zero, report verified_target_share as undefined, rather than zero or one.

7.6.5. If the fixture contains at least one target outcome and REVEAL is issued exclusively for target outcomes, verified_target_share MUST equal one.

7.6.6. The full physical target share MUST equal the paired baseline share.

7.6.7. The result MUST state that the VERIFIED subset cannot be used as an unbiased sample of the full physical trajectory.

### 7.7. Beacon and registration integration vectors

7.7.1. An integration fixture MUST demonstrate that a missing scheduled pulse blocks both REVEAL and FAIL rather than causing pulse substitution.

7.7.2. An integration fixture MUST demonstrate that conflicting authenticated values for one scheduled index suspend the affected registered replay.

7.7.3. A registration test MUST distinguish a schedule anchored before its first eligible selecting pulse from one first presented retrospectively.

7.7.4. A replay test MUST demonstrate that two different schedules produce their respective prescribed first outer tips.

7.7.5. A paired-history test MUST demonstrate that different valid evidence histories sharing the same registered schedule and canonical pulses have identical physical trajectories through their common heights.

7.7.6. A reporting test MUST preserve incomplete and abandoned registrations in the appropriate experiment census.

7.7.7. These external registration and beacon-authentication vectors MUST NOT be misrepresented as properties established solely by the fixed chain-5 core record bytes.

### 7.8. Tooling and evidence requirements

7.8.1. The reference implementation MUST use Python 3.11 or later and only the standard library plus existing permitted repository dependencies.

7.8.2. The implementation MUST satisfy the repository's configured ruff and strict mypy checks.

7.8.3. The submitted implementation evidence MUST include the exact outputs of the applicable lint, type-check, behavioral-test and mutant-test commands.

7.8.4. The submitted validation evidence MUST include the exact producer-steering experiment output and its persisted result artifact.

7.8.5. The hardware registration MUST remain NOT FROZEN until implementation reconciliation, conformance testing, authenticated beacon replay and independent verification are complete.

END OF CONTRACT


Final disposition
Item	Decision
Chain 4	Retain as historical software reference
Design A — exclusive witnesses	Valid alternative, but adds sequencing trust
Design B — Chain 5	Recommended for implementation
Contract v0.5	PROPOSED
Hardware registration	Not frozen
Design C — measurement-dependent selection	Separate research programme
Whole Quantum dimension	8.1/10
The principal outstanding limitations are unauthenticated beacon lookup in the core interface, external schedule registration, selective verification, evidence-history uniqueness and hardware provenance. The proposed encoding constants and tip conventions also need implementation reconciliation.

All chain-5 attack predictions and conformance requirements above are analytical or prospective. Only the previously published chain-4 measurements are presented as experimentally observed results.

My strongest recommendation is to preserve this distinction: Design B makes the physical transition independent of the producer, while Design C would seek to make it genuinely dependent on a uniquely authenticated quantum measurement. Both are worth building, but they should not be confused with one another.
