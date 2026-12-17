Quantum chain 5 — second adversarial review (rewrite)
Date: 2026-12-16 Reviewer: ChatGPT, independent adversarial-review seat Reviewed commit: e6eb3a399081f2c9f30ebf802cd80104d7880207 Contract: CONTRACT_QuantumBlock v0.6 (PROPOSED) Disposition: CORE IMPROVED; REGISTERED ADMISSION NOT CONFORMANT; REGISTRATION A NOT FROZEN
0. Scope, evidence and executive verdict
I read the full brief and all nine specified files at the pinned commit using GitHub's file connector after the raw brief URL failed. The principal sources, relative to that commit, are:
C = src/simtheory/quantum/qblock_chain5.py (449 lines)
R = src/simtheory/quantum/qblock_registration.py (222 lines)
Q = src/simtheory/quantum/qblock.py (410 lines)
T = tests/test_qblock_chain5_review.py
M = tests/test_qblock_chain5_mutants.py
G = tests/test_qblock_chain5_golden.py
E = experiments/qblock_chain5_golden.py
F = runs/2026-12-16_qblock_chain5_review_fixes.md
K = docs/contracts/CONTRACT_QuantumBlock_v0.6.md
I additionally retrieved the tests F names (B = tests/test_qblock_chain5.py, V = tests/test_qblock_chain5_conformance.py, U = tests/test_qblock_registration.py, UM = tests/test_qblock_registration_mutants.py), the actual golden JSON, inherited tests/test_qblock.py (I), the two steering/grinding experiment sources and exact dependency files. No branch-head substitutions. Source links follow the pattern https://github.com/ChapmIndustries/simulation-theory/blob/e6eb3a399081f2c9f30ebf802cd80104d7880207/<path>. Line references below refer to this commit.
This is a source-level review supplemented by executed targeted standard-library probes against the actual Python implementation and its actual Schwinger and ledger dependencies, not a full pytest run. No hardware or authenticated beacon was used. I independently regenerated the committed golden JSON byte for byte, replayed its six accepted blocks, checked all 30 listed reject identifiers and all 72 successor vectors. The repository's pytest suites could not be executed in this environment (pytest unavailable); the run note's claimed test/mutant results are not my own results. Independent-language conformance is not established.
The central repair is real: the supported core byte path now compares the original fields, uses one resolved beacon value, and binds original bytes. Its conditional physical non-steering argument survives. However, the landed registration module is the older QRG5 / 200-byte proof-of-concept, whereas the landed v0.6 contract requires QRG6 / 232-byte registration with policy digest, descriptor validation, authenticated independent publication, unique authoritative identity, complete representable horizon, immutable registration-qualified state and hardware accounting. This is not a naming-only mismatch. In particular the registration wrapper itself remains mutable; the apparent prospective gate trusts a caller-supplied number.
Original findings: 7 CLOSED, 3 PARTLY CLOSED, 2 OPEN (scope of each specified below). New findings include blockers for registered operation. Recommend merge/retain the core repairs for explicitly unregistered synthetic replay, but do not mark v0.6 conformance complete and do not freeze Registration A.
1. Disposition of the original twelve findings
Finding
Status
Evidence, regression and remaining counterexample
P0-C5-01 — wire layout
CLOSED
C49–56,140–164,179–213; K2.6–2.7 now agree on explicit kind at offset 8, 664-byte REVEAL and 129-byte FAIL. B.test_record_length; G.test_generator_reproduces_the_committed_file; golden byte replay executed. QRG5/QRG6 mismatch is a different finding.
P0-C5-02 — double lookup and rebuilt committed record
CLOSED
C309–330,332–368,399–417,419–434: builders pass one immutable snapshot; replay calls _resolve only once; H(outer domain,data), rec.hash() over the canonical original inner bytes. T.test_fail_bytes_one_lookup_and_original_bytes_committed, test_reveal_bytes_one_lookup_and_original_bytes_committed, test_typed_and_byte_paths_give_the_same_state; test_typed_builders_look_up_once actually exercises only FAIL. I executed all four valid entry paths with a changing lookup; one call, original tip, each. Temporary inherited record is permitted by K3.10.9–15 and is not the commitment.
P0-C5-03 — identifiers and precedence
PARTLY CLOSED
C334–395 correctly implements most core order including height before scheduled-index overflow, parent before index and beacon, receipt before acceptance/verdict, successor before root. T.test_wrong_parent_wins_over_wrong_select_index, test_wrong_parent_wins_over_missing_pulse, test_failing_histogram_is_acceptance_before_verdict, test_wrong_successor_is_successor_before_root and G's reject table. Remaining counterexample: at registered horizon, append(b'') yields QRG5-HORIZON, not C5-FORMAT; malformed Sidecars members plus wrong verdict yield C5-VERDICT instead of C5-SIDECAR. See P1-C5R-03.
P1-C5-04 — beacon errors collapsed into missing
PARTLY CLOSED
C289–303 separates typed conflict/auth, other Exception, wrong value format. T.test_beacon_outcomes_are_not_collapsed_into_missing and test_beacon_value_must_be_64_immutable_bytes. But IndexError (an adapter programming fault) inherits LookupError and is classified PULSE-MISSING; R153–157 collapses anchor errors and leaks malformed-return TypeError. Conflict suspension is not persistent. See P1-C5R-07 and P0-C5R-08.
P1-C5-05 — core unchecked integers and overflow
CLOSED for core advancement
C103–105,249–252,280–287,345–351; T.test_schedule_fields_are_real_unsigned_integers, test_schedule_that_runs_out_is_overflow_without_a_lookup; V.test_q5_21_overflow. At a valid height with unrepresentable index there is no lookup; wrong stored height wins first, as required. The old registration helper's full-horizon validation remains open as P1-C5R-05; standalone forced-height code requires a specification clarification.
P1-C5-06 — FAIL ignores Sidecars
CLOSED
C366–368; T.test_fail_with_sidecars_is_rejected, G fail-with-sidecars. Any non-None side object rejected; verified with golden vector.
P1-C5-07 — nonzero core FAIL reason rejected
CLOSED
C185–197,318–326,419–434; T.test_any_32_bit_reason_is_admitted_and_changes_only_the_evidence; B.test_fail_reason_byte_rejected (misleading name, correct assertion). Core permits all uint32s. Registration A's reason=0 policy is separately not implemented.
P1-C5-08 — registration and mutable admitted state
PARTLY CLOSED
C219 frozen and replace-based advances. T.test_admitted_state_cannot_be_edited. R57 frozen Registration and R122–171 conditional schedule/anchor checking exist; U.test_open_ok, test_horizon_exactly_reached_blocks_next. R174 is not frozen: open horizon=1, append FAIL, assign wrapper.registration=replace(reg,horizon=2), append FAIL -> admitted height 2. R lacks QRG6 and external registration qualification. Nested core manifest can also be mutable.
P1-C5-09 — steering evidence not paired
OPEN
F38 explicitly defers. experiments/qblock_steer_v5.py main compares hits, not arrays. presign calls the same selection function sixteen times and admits one record; abort_retry admits later heights; grind_previous computes rather than admits height two; withhold ignores an unexpected accepted return; histogram_shaping constructs one sample, not a paired alteration. See P1-C5R-11.
P2-C5-10 — receipt reuse test may not reuse exact tuple
CLOSED
C380–382,414,426–434; T.test_reused_receipt_is_job_reused_even_after_a_fail lines 169–194 explicitly returns to same input basis, asserts tuple equality and used preservation. G reveal-receipt-of-block-1 tests same exact receipt even if circuit mismatch would otherwise follow. Older B.test_reject_used_job remains weak but no longer sole coverage.
P2-C5-11 — typed outer records accept booleans/wrong lengths
CLOSED for outer serialization
C140–148,179–197 use strict types and widths before packing. T.test_typed_fail_refuses_booleans_and_out_of_range, test_typed_reveal_refuses_wrong_types, test_non_bytes_input_is_format. DTO instantiation itself is unchecked until to_bytes; clarify K2.1.3. QRG5 and inherited manifest/Sidecars have separate defects (P0-C5R-02, P1-C5R-03 and P1-C5R-06).
P2-C5-12 — hardware Manifest gate
OPEN
F41; R160–171 calls ordinary Chain5.start and never checks exactly one designated circuit for each of six bases or 4096 shots. Construct Manifest(tuple()) or replace(m,shots=1), commit its digest in otherwise valid Genesis and matching Registration, open with matching anchor -> accepted at height zero. No U test exercises this requirement.

2. New adversarial findings
Severity convention: P0 blocks clearance or allows a supported path to violate a fundamental commitment; P1 materially breaks a specified validation/reporting rule; P2 test/documentation or limited interface defect. A P0 in the experimental wrapper is not a claim that the pure core wire trajectory is steerable under fixed authentic inputs.
Reproducer shorthand: import qblock_chain5 as c, qblock_registration as r, qblock as q; import dataclasses.replace as rep; demo.setup gives g,m and demo.side(b) gives valid sidecars. S=c.Chain5.start(g,m,pulse,1000,1), pulse(i)=BLAKE2b-512(LE64(i),person=b'fake-nist'). raw is golden block 1, ss its Sidecars, inner=c.RevealRec.from_bytes(raw).record. U64=2**64-1. reg is r.Registration(b'e'*32,b'b'*32,g.hash(),1000,1,1,999,pulse(999)); O(reg)=r.open_registered_chain(reg,g,m,pulse,999). These are synthetic fixtures. Unless marked source-only, the following counterexamples were executed.
P0-C5R-01 — Registration format, authentication, qualification and immutability are not implemented together
R30–34,57–116,160–194 versus K2.2,2.3.10–14,2.10,3.16. A QRG6 input built as b'QRG6'+reg.to_bytes()[4:]+bytes(32) is structurally 232 bytes; decoder returns QRG5-LENGTH. QRG5 lacks policy_digest; neither BeaconDescriptor nor ExperimentPolicy is an argument to opening. O(reg) accepts a deterministic fake callback without trust evidence. O(rep(reg,beacon_id=b'B'*32)) with the same callback is also accepted; both legacy first tips and height-one tips equal, while registration hashes differ.
The identical legacy tip is not itself a bug: K2.3.12 deliberately specifies the pair (registration_hash, outer_chain_tip), not a new start hash. The problem is no immutable validated qualification, policy or authenticated adapter binding. R174's wrapper permits ordinary assignment: a=O(reg).append_fail(); a.registration=rep(a.registration,horizon=2); a.append_fail() yields height 2. Similar assignment of a.chain permits schedule substitution; no direct object.setattr or cryptographic collision is needed. Even frozen outer dataclasses do not establish validated construction. R does not implement replay_registered. A wrapper's publicly accessible core remains unregistered and must not be relabeled as registered.
Expected: QRG6 gate; binding descriptor/policy and qualified identity; frozen validated wrapper/configuration; authoritative replay gate. Keep v0.5/QRG5 synthetic history separately versioned. Do not change P_START5 merely to hide the missing identity pair.
P0-C5R-02 — Committed Manifest can be changed after start, allowing an uncommitted circuit
Q114–138 frozen Manifest holds caller's circuits and validates at serialization only; C253–275 retains it by reference; C403–405 passes it to the inherited verifier, Q348–355 compares current entries, not the committed immutable bytes.
Executed: lst=list(m.circuits); mm=q.Manifest(lst); gg=rep(g,manifest_digest=mm.digest()); a=c.Chain5.start(gg,mm,pulse,1000,1). Replace list contents with [(5,5,H(P_LOGICAL,b'not the committed circuit'))]. Create ss2=rep(demo.side(5),logical=b'not the committed circuit'); build otherwise valid Record using q.Chain(gg,mm,a.basis,0,a.quantum_tip,a.used).build(passing_counts,'synthetic','changed',5,ss2), replace inherited successor/root with forced values. mm.digest()!=gg.manifest_digest, yet a.append_reveal(rec.to_bytes(),ss2).verified_blocks==1.
This is a supported Python API ingress bug with an incorrectly typed but admitted mutable list, not a forged wire hash or arbitrary code execution inside the validator. A tuple with mutable bytearray digest is another input class to refuse. Enforce deeply immutable, strictly typed canonical manifest and genesis (or snapshot decoded canonical bytes) before state construction. Add regression that mutates retained caller data after opening and must not affect validated circuit eligibility.
P1-C5R-03 — Compound rejection at the horizon and malformed Sidecars breaks K3.0
R181–194 checks horizon before calling core. Executed at a=O(reg).append_fail(): a.append(b'') => QRG5-HORIZON; expected C5-FORMAT. a.append(FailRec(a.chain.chain_tip,1,1001,pulse(1001),0,5).to_bytes()) => QRG5-HORIZON; expected C5-HEIGHT. Valid next record at horizon => QRG5-HORIZON, not C6-HORIZON. Move horizon check between stored height and selecting-index representability in common kernel, including no lookup for rejected horizon.
C362–365 checks exact Sidecars container type only; Q294–297 has no member validation, Q353 hashes them. Executed S.append(raw,rep(ss,logical='x')) => uncaught TypeError; replacing logical with bytearray(ss.logical) is ACCEPT; replacing inner verdict with zero plus logical='x' => C5-VERDICT instead of earlier C5-SIDECAR. Empty bytes need not be prohibited by framing; type must be exact bytes for every member. Mutation of valid bytes still gets C5-QUANTUM (not SIDECAR). Fix common framing before parsing inner Record.
Important non-finding: C346–351 calls _next after comparing stored height; this is correct. With start=U64,stride=1, outer height=2, correct parent, index=0 and canonical FAIL: C5-HEIGHT. Change height to 1: C5-OVERFLOW, no lookup. Do not move schedule overflow before stored-height validation.
P1-C5R-04 — Typed builder ingress is not a fully staged format boundary
C309–316 resolves the pulse before checking record_bytes type/length. S with missing callback, append_reveal(b'',None) yields C5-PULSE-MISSING and one call; with good callback yields C5-RECORD and one call. Contrast RevealRec(...,record=b'').to_bytes() => C5-FORMAT without lookup (C140–145). C318–326 checks invalid typed reason before _next and uses C5-REASON, while FailRec.to_bytes() uses C5-FORMAT. This is not a second beacon lookup or a way to repair malicious original bytes. It is a typed-ingress contract ambiguity and avoidable environmental work. The byte kernel's prescribed order applies once an outer record exists; distinguish constructor argument errors from semantic record rejection. Proposed K2.9.4/K3.0 text below.
C113–120 returns C5-HEIGHT for forced_successor5(bytes(64),5,2**64), matching T.test_forced_successor_refuses_bad_inputs but contradicting Q5-67 (C5-OVERFLOW). For standalone selector arguments use HEIGHT; for chain arithmetic use OVERFLOW. See replacement.
P1-C5R-05 — Registration arithmetic stops at the first pulse
R133–150 checks first_select only. Executed with reg'=rep(reg,start_pulse=U64-1,stride=1,horizon=2,anchor_pulse_index=0,anchor_pulse_value=pulse(0)); open_registered_chain(reg',g,m,pulse,0) accepts height zero. First selected index fits (U64), final is U64+1. No registered experiment with this horizon can complete. K2.10.7 and 3.16.5 require rejecting before anchor or selecting lookup with C6-REG-SCHEDULE. U.test_first_selecting_overflow is not that test. Add exactly fitting final, one-past final, first overflow, and zero horizon/stride on canonical wire after decoding.
P1-C5R-06 — Legacy registration canonicality, validation order and external ID not enforced
R68–83 uses len and numeric comparison without exact type; R99–113 accepts bytearray; R133 accepts bool/int or floats using comparisons. Executed:
rep(reg,stride=True).to_bytes()==reg.to_bytes().
rep(reg,anchor_pulse_value=bytearray(pulse(999))).to_bytes()==reg.to_bytes().
Registration.from_bytes(bytearray(reg.to_bytes()))==reg.
O(rep(reg,experiment_id=bytes(32))) accepts.
check_registration(rep(reg,anchor_pulse_index=0,anchor_pulse_value=pulse(0)),pulse,True) accepts.
R167 does anchor and publication checks before comparing genesis and before inherited manifest validation. Source-only compound case: reg.genesis_hash=bytes(32), anchor value wrong; open yields QRG5-ANCHOR instead of K3.16.1 C6-REG-GENESIS. R211–221 Book rejects conflicts only if explicitly used; O(reg), book.add(reg), then O(rep(reg,horizon=2)) succeeds even though book.add(rep(reg,horizon=2)) rejects. IDs are local in-memory keys, not authoritative registered uniqueness. Strictly decode/deep-freeze; use separate QRG6 syntax and semantic validators, mandatory verified registry interface, and nonzero ID.
P1-C5R-07 — Malformed genesis, manifest and adapter errors leak or get misclassified
C253–260 does not wrap predictable Q serialization failures: start with rep(g,seed=b'x') => ValueError 'genesis fields are 32 bytes each'; start with Manifest((m.circuits[0],m.circuits[0])) => ValueError 'circuit index listed twice', both expected C5-GENESIS per K3.1.4. Catch predictable canonical-input exceptions without treating unexpected failures as valid rejects. Validate strict types, field lengths, canonical manifest entries and hash commitments before start.
C293 catches LookupError; raising IndexError('adapter bug') yields C5-PULSE-MISSING. Narrow documented missingness to PulseMissing/KeyError (prefer an explicit adapter result); other LookupError subclasses are operational unless documented. R153–157 accepts bytearray anchor equal to canonical bytes, and a callback returning None raises uncaught TypeError. Map anchor authentication, malformed/missing evidence and unexpected operational failure deterministically; ensure authenticated conflicts latch suspension.
P0-C5R-08 — No durable prospective proof or conflict suspension at registered boundary
R122–157 does not verify an external publication event or authenticated pulse release, only the asserted scalar. Construct reg after every synthetic pulse is known and give 999 as published_before_pulse; O(reg).append_fail() accepts height 1. Same past bytes can justify arbitrary retroactive selection if the number is lied about. The code documents this limitation; it is a gate still missing, not evidence the authors concealed it. The anchor proves at most an age lower bound under unpredictability. Even a real Git hash/author timestamp does not prove public availability before selection. K3.16 requires independent event evidence and strict ordering; freeze a trust root external to producer. Missing proof => provisional only; overlapping authenticated intervals => prospective failure.
Additionally executed a lookup returning the anchor normally, throwing BeaconConflict on first selecting attempt, then returning a valid-looking pulse on retry. O(reg,lookup).append_fail() => C5-BEACON-CONFLICT; immediately retry on same state => ACCEPT height 1. The first rejection must suspend affected registered admission, including conflict discovered after an earlier admission (K3.9.4/.10). A trusted adapter/registry may enforce persistent quarantine rather than changing immutable admitted state, but no such gate is integrated. This is not a requirement to persist synthetic operational failures forever.
P0-C5R-09 — Registration A policy and attempt accounting can be bypassed even with valid core bytes
R181–194 forwards directly to core; no policy, provider log, eligibility, deadlines or attempt artifact checks. Executed O(reg).append_fail(7) -> height 1: core valid, under A must reject C5-REASON. Source-only: any valid synthetic REVEAL matched to the core can enter wrapper; no proof of first submission, preselection commitment, authentic timing, provider counts or canonical log is even requested. Twenty such closures can satisfy core count but cannot satisfy K6.6.10. Need explicit registered checker plus complete denominator and all gate results; do not weaken core semantics or discard FAILs. Reject or withhold registered clearance while evidence is missing. Hardware Manifest short/empty and wrong shots (old P2-C5-12) are part of same integration gate.
P1-C5R-10 — Golden and mutant claims overstate coverage
G.fresh lines 45–49 uses demo.setup rather than decoding Genesis/Manifest from JSON. It asserts bytes agree, a useful consistency check, not a standalone independent decoder. E blocks don't record per-height counters/used or exact hash domains, no registration/descriptor/policy/evidence. Golden checks final counters but not full per-reject old state, and E's receipt reuse changes circuit ID if basis differs (correct precedence test, not an otherwise-valid same-basis receipt test; T fixes the latter). E's 30 cases span 14 identifiers, not all 23 named code constants nor all v0.6 vectors. G.test_every_core_byte_identifier_has_a_reject is a set check, not 14 additional executions.
Concrete surviving test gaps: mutate registered horizon check on byte or REVEAL path (UM m08/m16 only FAIL); remove side member type checks (not present); replace inherited manifest with mutable ingress; Q5-41 etc need chain-5 adapter-level negatives. M m08 adds lookup only on pre-resolved builder path, T.test_typed_builders_look_up_once tests FAIL only; m35 replaces tip with old tip and m36 uses wrong domain, neither is a genuine record-reconstruction normalizer mutant. M._killer_passes lines 287–315 catches arbitrary exceptions, including setup failures; unchanged-copy control helps, but does not by itself prove each kill is the intended semantic assertion. UM has unchanged-original controls, not analogous same-copy suite. Require exact expected failure and a compound precedence mutant; do not count test-count assertions.
V.test_q5_49_valid_reveal calls append_fail; V.test_q5_51_reveal_and_fail_same_basis also calls only FAIL (B and G genuinely cover). V.test_q5_08_wrong_model constructs positional Genesis incorrectly, changing manifest too; B.test_reject_model_mismatch is the genuine independent model mutation. Q5-82 is attainable (executed below) and must be a landed regression.
P1-C5R-11 — Steering and registered-grinding experiments still assume their conclusion
Source-only: in experiments/qblock_steer_v5.py presign(trial,target,16) calls identical selector 16 times but constructs one candidate; abort_retry(trial,target,10) calls append_fail on increasing heights rather than attempt reclosure of the settled original; grind_previous admits alternatives at h=1 but never actually admits h=2. Main compares aggregate target counts, so paired arrays [target,other] and [other,target] pass its aggregate check. withhold silently ignores acceptance and does not report genuinely withheld histories. Backdate uses potentially wrong stored successor and catches any Reject rather than C5-SELECT-INDEX; baseline and attacked state pair must be asserted. selective_verification returns constants conditioned on input calculation and publishes baseline as full-target share instead of recomputing from admitted attacked states; zero verified subset should be null.
In experiments/qblock_genesis_grind_v5.py registered_grind constructs sixteen different registrations with the same experiment_id, asserts all first pulses after the supplied scalar, checks each independently, then selects one using a separate hash. It never invokes the Book, never feeds retrospective publication proof and never uses open_registered_chain for the actual branch (first_basis opens unregistered). Replace chosen idx with argmax of target success over valid schedules: all sixteen still pass the same numerical gate under the falsely supplied earlier scalar. The synthetic registered share 0.2210 vs predicted grind 0.9819 in F is a useful illustration of blindness, not verification of public-age or no-schedule-grinding security. Report actual admitted versus withheld paths, all alternatives and per-height pair assertions, and execute prospective/retrospective registry integration under truthful synthetic event proofs before freeze.
3. Conformance matrix (all 141 required vectors)
Legend: D = direct source test of the focal behavior (not a claim the full pytest suite ran); P = partial/proxy, wrong identifier, fixture variation or inherited coverage; MISSING = no test found for required behavior in inspected relevant files. G:<name> means named vector exercised by G.test_each_reject_gives_its_recorded_identifier and executed in my golden loop. V:NN denotes test_q5_NN_*; B/T/U/I prefixes are exact test function suffixes after test_. Every accepted vector additionally requires the full-state assertions of K7.2.5, every reject full prior-state preservation per K7.2.6; even D rows need those cross-cutting assertions where absent. No QRG5 proxy is full QRG6 conformance.
ID
Coverage
Repository test or specific gap
Q5-01
D
V:01 valid_genesis; first tip
Q5-02
D
V:02 negative_start_pulse
Q5-03
D
V:03 zero_stride
Q5-04
D
V:04 start_pulse_too_large
Q5-05
D
V:05 stride_too_large
Q5-06
D
V:06 boolean_schedule; T.schedule_fields_are_real_unsigned_integers tests both
Q5-07
D
B.reject_manifest_mismatch (V:07 compound)
Q5-08
D
B.reject_model_mismatch (V:08 compound)
Q5-09
D
V:09 unknown_magic; G:unknown-magic
Q5-10
D
G:chain-4-commit-magic; V:10 uses QCR4, not actual COMMIT
Q5-11
D
V:11 bad_reveal_version
Q5-12
D
V:12 bad_fail_version; G:fail-version-2
Q5-13
D
G:reveal-truncated; V:13
Q5-14
D
G:fail-truncated; V:14
Q5-15
D
V:15 reveal_trailing
Q5-16
D
G:fail-trailing-byte; V:16
Q5-17
D
B.reveal_prev_head_byte_rejected; G:reveal-wrong-prev-head
Q5-18
D
B.fail_prev_head_byte_rejected; G:fail-wrong-prev-head
Q5-19
D
V:19 repeated_height; G:fail-repeated-height
Q5-20
D
V:20 skipped_height; G:fail-skipped-height
Q5-21
D
V:21 overflow; T.schedule_that_runs_out_is_overflow_without_a_lookup (index overflow; add representability branch unit test)
Q5-22
D
V:22 wrong_select_index_reveal
Q5-23
D
V:23 wrong_select_index_fail
Q5-24
D
V:24 missing_pulse_reveal
Q5-25
D
V:25 missing_pulse_fail
Q5-26
D
V:26 short_pulse
Q5-27
D
T.beacon_value_must_be_64_immutable_bytes (65)
Q5-28
D
B.reveal_select_value_byte_rejected; G:reveal-neighbour-pulse
Q5-29
D
B.fail_select_value_byte_rejected; G:fail-zero-pulse
Q5-30
D
G:reveal-embedded-magic; T.malformed_embedded_record_is_record
Q5-31
D
G:reveal-embedded-height; T.wrong_embedded_height_is_height
Q5-32
D
G:reveal-embedded-parent; B.reject_wrong_parent_record
Q5-33
D
G:reveal-without-sidecars; B.reject_no_sidecars
Q5-34
D
G:fail-with-sidecars; T.fail_with_sidecars_is_rejected
Q5-35
D
T.reused_receipt_is_job_reused_even_after_a_fail; G:reveal-receipt-of-block-1
Q5-36
D
G:reveal-failing-histogram; T.failing_histogram_is_acceptance_before_verdict
Q5-37
D
G:reveal-verdict-0-on-passing-histogram
Q5-38
D
G:reveal-other-successor; T.wrong_successor_is_successor_before_root
Q5-39
D
G:fail-other-successor; B.fail_successor_byte_rejected
Q5-40
D
G:reveal-zero-successor-root; B.reject_wrong_successor_state_root
Q5-41
P
I.q08_to_q12_forged_records input_basis; MISSING exact C5-QUANTUM adapter vector
Q5-42
P
I.q07_every_record_field_is_bound; MISSING explicit wrong parent root on C5
Q5-43
P
I.q08_to_q12_forged_records model_digest; MISSING C5 embedded mutation
Q5-44
P
I.q07_every_record_field_is_bound; MISSING C5 embedded manifest mutation
Q5-45
P
I.q08_to_q12_forged_records wrong circuit; MISSING explicit unregistered index on C5
Q5-46
D
G:reveal-wrong-calibration-sidecar; T.wrong_sidecar_content_is_quantum
Q5-47
P
G:reveal-wrong-shot-count-field; I.q08_to_q12_forged_records covers V,A,B; add actual stored statistic mutation on C5
Q5-48
P
I.q07_every_record_field_is_bound; MISSING C5 reference denominator
Q5-49
D
B.honest_six_block; G.blocks_replay_from_the_file_alone; V:49 is only proxy
Q5-50
D
V:50 valid_fail; G replay
Q5-51
D
B.reveal_and_fail_same_basis; G.the_good_records_the_rejects_were_cut_from_are_accepted; V:51 proxy
Q5-52
P
V:19/G repeated height, constructed different bytes; exact same accepted bytes twice MISSING
Q5-53
P
B.job_label_does_not_affect_successor accepts both but does not assert distinct original tips
Q5-54
D
T.any_32_bit_reason_is_admitted_and_changes_only_the_evidence; B.fail_reason_byte_rejected
Q5-55
MISSING
No paired distinct passing histogram admission+same forced basis assertion; steering shaping proxy insufficient
Q5-56
D
V:56 beacon_conflict; T.beacon_outcomes_are_not_collapsed_into_missing (typed error, not auth/quarantine integration)
Q5-57
D
G:reveal-kind-byte-2
Q5-58
D
G:fail-kind-byte-1
Q5-59
P
G:reveal-truncated; actual removal at offset 8 MISSING
Q5-60
P
G:fail-truncated; actual removal at offset 8 MISSING
Q5-61
D
T.typed_fail_refuses_booleans_and_out_of_range (height)
Q5-62
D
T.typed_fail_refuses_booleans_and_out_of_range (select_index=True is not exact int); add float/string
Q5-63
D
T.typed_fail_refuses_booleans_and_out_of_range; B.reject_reason_nonzero
Q5-64
D
same tests, 2**32 rejected in builder
Q5-65
MISSING
T.forced_successor_refuses_bad_inputs tests pulse/height, not invalid basis
Q5-66
D
T.forced_successor_refuses_bad_inputs (8 bytes)
Q5-67
P
T.forced_successor_refuses_bad_inputs expects HEIGHT vs contract OVERFLOW; executed discrepancy
Q5-68
D
T.beacon_value_must_be_64_immutable_bytes
Q5-69
D
T.beacon_outcomes_are_not_collapsed_into_missing (BeaconAuthError)
Q5-70
D
same (RuntimeError/TypeError); IndexError gap
Q5-71
D
T.fail_bytes_one_lookup_and_original_bytes_committed
Q5-72
D
T.reveal_bytes_one_lookup_and_original_bytes_committed; typed REVEAL additional executed probe, not landed
Q5-73
MISSING
Different valid pulse bytes selecting same basis and different original commitments
Q5-74
D
B.reveal_after_fail; G chain mixed REVEAL/FAIL, tips checked
Q5-75
MISSING
REVEAL after FAIL with stale last REVEAL inner hash
Q5-76
D
T.reused_receipt_is_job_reused_even_after_a_fail
Q5-77
D
same, used equality
Q5-78
D
T.wrong_parent_wins_over_wrong_select_index; G:fail-wrong-parent-and-wrong-index
Q5-79
D
T.wrong_parent_wins_over_missing_pulse
Q5-80
MISSING
reused receipt AND wrong verdict, exact precedence
Q5-81
MISSING
wrong verdict AND wrong successor, exact precedence
Q5-82
MISSING
No landed zero observed support passing fixture; executed feasible probe below
Q5-83
D
T.admitted_state_cannot_be_edited (outer stride; not nested manifest or wrapper)
Q5-84
P
V:21 uses stride 2; exact U64,1 missing (executed separately)
Q5-85
D
T.any_32_bit_reason_is_admitted_and_changes_only_the_evidence; T original-byte hash probes; extend alternatives REVEALs

Q5-82 concrete new deterministic vector (not yet a repo test): at basis 5, use counts [0,0,0,722,0,718,969,0,0,969,718,0,0,0,0,0]. S=M=4096, V=523264000, TV=V/(2M10^6)=0.063875; statistics passes including particle gate. Use pulse fake_pulse(1028) as fixture value at scheduled index 1001, height 1. Forced basis 12 has zero observed counts; valid adapted REVEAL accepted, basis 12. This is legitimate under Design B; do not call inherited advance(). Add direct exact assertions.
ID
Coverage
Repository test or gap
Q6-01
P
U.check_ok/open_ok QRG5+scalar only; QRG6 prospective evidence MISSING
Q6-02
P
U.truncated_rejected QRG5-LENGTH
Q6-03
P
U.wrong_version_rejected QRG5-VERSION
Q6-04
P
U.trailing_bytes_rejected QRG5-LENGTH
Q6-05
MISSING
zero experiment ID accepted
Q6-06
P
U.open_wrong_genesis_hash QRG5-GENESIS
Q6-07
P
U.horizon_zero_rejected ValueError, not wire C6-REG-SCHEDULE
Q6-08
P
U.stride_zero_rejected / non_canonical_rejected, wrong stage/code
Q6-09
MISSING
final overflow accepted
Q6-10
P
U.first_selecting_overflow QRG5-RANGE
Q6-11
MISSING
U.beacon_id_mismatch_still_ok_if_not_checked shows opposite
Q6-12
MISSING
trust roots/descriptor absent
Q6-13
MISSING
policy bytes absent
Q6-14
MISSING
policy profile absent
Q6-15
MISSING
anchor=first, otherwise valid authenticated inputs
Q6-16
P
U.anchor_index_newer_than_published (not above first); actual vector missing
Q6-17
P
U.anchor_value_mismatch QRG5-ANCHOR
Q6-18
P
U.anchor_lookup_raises KeyError; no authenticated anchor verification
Q6-19
MISSING
scalar is accepted without publication proof
Q6-20
MISSING
actual Git author-only evidence gate
Q6-21
P
U.published_after_first_selecting_rejected scalar QRG5-PUBLISHED
Q6-22
P
U.published_exactly_first_selecting_rejected scalar QRG5-PUBLISHED
Q6-23
MISSING
event time bounds not implemented
Q6-24
P
U.published_just_before_first_selecting_ok scalar; auth evidence MISSING
Q6-25
P
U.book_identical_readd_silent local Book
Q6-26
P
U.book_conflict_raises local Book QRG5-CONFLICT; opening bypasses
Q6-27
P
U.book_different_experiment_ok retains two local IDs; no census or unfavorable-run test
Q6-28
MISSING
registered qualified identity; alias probe above
Q6-29
MISSING
immutable registration schedule replay/check
Q6-30
P
U.horizon_exactly_reached_blocks_next/horizon_plus_one_blocked only typed FAIL, QRG5-HORIZON
Q6-31
MISSING
QRG6 as advancing bytes; generic unknown magic not actual registration vector
Q6-32
MISSING
auth gate absent
Q6-33
MISSING
timely precommit gate
Q6-34
MISSING
late precommit
Q6-35
MISSING
ineligible passing retry
Q6-36
MISSING
registered no-attempt closing policy
Q6-37
P
V:24/25 core missing pulse; registered evidence case MISSING
Q6-38
MISSING
passing evidence selectively FAIL under registered policy
Q6-39
MISSING
full 20/18 milestone with all other gates
Q6-40
MISSING
20/17 milestone
Q6-41
MISSING
19/19 incomplete milestone
Q6-42
MISSING
numerical 20/18 with no hardware provenance
Q6-43
MISSING
ineligible retry among 18
Q6-44
MISSING
omitted failed job
Q6-45
MISSING
superseded registration retained
Q6-46
P
U.hash_differs_for_different_schedule and registration_does_not_change_successor separate, not paired same schedule distinct registrations
Q6-47
MISSING
missing neutral circuit
Q6-48
MISSING
wrong shots
Q6-49
MISSING
nonzero reason accepted by wrapper
Q6-50
MISSING
late closure
Q6-51
MISSING
synthetic callback misclaim rejected
Q6-52
P
U.anchor_index_newer_than_published scalar; no authentic release/publication evidence
Q6-53
MISSING
canonical log across forks
Q6-54
MISSING
omitted abandoned registration census
Q6-55
MISSING
missing authenticated timing proof
Q6-56
MISSING
mismatch between provider counts and claimed count artifact

No Q6 row is full conformance with QRG6 + authentic fixture evidence. The registration tests are still valuable unit tests for legacy primitives. The exact Q6 identifiers and section 3.16 ordering must be tested after implementation, not patched into expected strings while leaving gates absent.
4. Exact proposed v0.6.1 clause replacements
These are proposed replacement clauses embedded in this review document, not a complete new contract file or authorization to freeze. Preserve all remaining v0.6 obligations. Where code is defective, fix code rather than dilute contract. In particular do not downgrade QRG6 to QRG5 or replace authenticated publication with a scalar.
Replace 2.1.3: "Typed serialization and admission interfaces MUST reject booleans and nonintegers in integer fields, integers outside their declared ranges, and incorrectly sized or incorrectly typed binary fields before serialization or admission. In Python require type(x) is int for integer fields and type(x) is bytes for fixed-width binary fields and artifact byte strings. Temporary data-transfer objects MAY exist before validation, but MUST NOT be serialized, admitted or exposed as validated state until these checks pass. Genesis, Manifest, Registration and admitted configuration MUST be deeply immutable or validated immutable snapshots; an immutable outer object alone is insufficient. Decoders accept immutable byte sequences only. No packing may silently wrap, truncate, pad, reinterpret or normalize invalid input."
Replace 2.9.4: "Ordinary byte append and replay use the same admission kernel. A builder MUST first check caller-supplied arguments needed to construct a canonical record, then validate the next height, registered horizon and scheduled index before resolving a pulse. Incorrect type or length of a supplied embedded-record byte string is C5-FORMAT at builder ingress; a canonical-width embedded record failing its decoder is C5-RECORD at the kind-specific byte admission stage. Invalid typed FAIL reason is C5-REASON at append_fail ingress; invalid typed DTO fields at serialization are C5-FORMAT. Serialize the new outer record once and submit those exact bytes to the kernel. The kernel MAY receive a privately held immutable pulse snapshot from the builder; this snapshot MUST correspond to the validated computed index and is not a public bypass. A valid builder admission and replay of the same bytes and artifacts under the same environment MUST establish identical complete admitted state. No second resolution or reconstruction is permitted."
Replace the typed-constructor paragraph in 3.0 with: "The byte-level order above applies to any submitted outer record, including registered records. Builder ingress has no submitted outer record until serialization and uses the argument checks defined in 2.9.4. Invalid argument checks precede environmental work; a builder MUST NOT resolve a beacon merely to discover that its supplied embedded byte string cannot be serialized. The horizon check for canonical byte admission occurs after stored height and before scheduled-index representability. At step 5 use C6-HORIZON, not a format error. A wrapper MUST NOT pre-empt the earlier byte rules."
Replace 2.5.4: "height MUST be a positive uint64. An invalid direct forced_successor5 height argument, including an oversized integer, uses C5-HEIGHT. Arithmetic overflow while computing the next advancing height or selecting index uses C5-OVERFLOW under 3.6." Replace Q5-67 row: "Q5-67 | Oversized direct forced-selection height argument | C5-HEIGHT; no hash computation".
Replace 3.10.1: "C5-SIDECAR: reject absent or malformed required Sidecars. The inherited container contains exactly three immutable byte strings, logical, executed and calibration. Check their types under common framing before parsing the embedded Record. A correctly framed immutable artifact whose digest disagrees with the original embedded Record is C5-QUANTUM at the inherited constraint stage."
Replace 3.12.1: "Decoded records MUST re-encode to the identical original bytes. Format defects that prevent canonical decoding use C5-FORMAT for the outer record or C5-RECORD for the embedded record. C5-CANONICAL is a conformance-invariant label for independently established byte-commitment violations, not a requirement that a correctly implemented canonical decoder expose a separate otherwise-unreachable rejection branch. A public implementation MUST NOT admit bytes when this invariant is violated." Add after 3.14.5: "C5-ATOMIC is a conformance-invariant label. It does not replace the original rejection identifier. Rejections preserve the preceding accepted ledger state; independent operational quarantine of an authenticated conflict is not a change to that ledger state."
Replace 3.9.9: "The approved adapter MUST distinguish missingness, malformed value, disagreement, authentication failure, authenticated conflict and unexpected operational failure with typed results or documented typed errors. Python dictionary fixtures MAY use KeyError; an explicit PulseMissing is preferred. An arbitrary LookupError (for example IndexError from a faulty adapter) is not automatically evidence of pulse nonexistence. A conflict MUST be recorded in an independently retained suspension state for the affected registration, and retry MUST NOT clear it without approved conflict resolution."
Add to 2.3.12: "Preserving the registration-qualified pair does not require inserting the registration hash into the legacy outer tip. Every registered state, replay result, log key and primary claim MUST expose and retain the validated registration hash alongside the outer chain tip; a consumer MUST NOT discard the first member of this pair. The earlier QRG5 format and its hash domain MAY remain available as explicitly legacy unregistered/provisional synthetic artifacts; neither is an admitted QRG6 registration."
Replace 3.16.2 and 3.16.5: "3.16.2. C6-REG-FORMAT: reject incorrect input abstraction, wire length, magic, version, integer representation or noncanonical serialization. Re-encode exact supplied bytes. Decode representable uint64 schedule values even when semantically invalid; zero stride or horizon encoded as uint64 is a schedule defect, not a wire-format defect. Noninteger or out-of-width typed constructor arguments are rejected before serialization." "3.16.5. C6-REG-SCHEDULE: reject invalid semantic start_pulse, stride, horizon or an unrepresentable final selecting index. This includes encoded zero stride/horizon and a first selecting index that cannot be represented. Check the complete horizon before any anchor or selecting lookup; require horizon <= (U64_MAX-start_pulse)//stride after ensuring stride>0."
These changes clarify the intended separation of typed format, semantics, and invariant labels; they do not approve today's deficient wrapper, malformed Sidecars or mutable manifest. The proposed builder-first malformed argument identifier requires a small code correction. The direct selector HEIGHT diagnosis is a deliberate contract correction, not a claim that the current vector passes unchanged.
5. Execution record and limitations
GitHub file reads at pinned ref, staging only into review_checkout/ via Python pathlib.write_text/append of the connector UTF-8 content. Git blob check used SHA-1 over b'blob '+ASCII(length)+b'\x00'+bytes against returned blob SHA: output "Git blob checks: 18 matched". No repo or Drive source modified. Python 3.12.16. The actual ledger.H and exact Schwinger model were used; no stubs.
Commands relevant to test evidence (from scratch directory; first command checked pytest availability): pwd; python --version; python -m pytest --version Output: /workspace/scratch/4f76ee0f40c2 Python 3.12.16 /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python: No module named pytest
cd review_checkout
PYTHONPATH=src python -c 'from simtheory.quantum import qblock; print(qblock.reference_weights(5))'
Output: {3: 165095, 5: 163543, 6: 221677, 9: 221677, 10: 164133, 12: 63875}
PYTHONPATH=src python -m pytest tests/test_qblock_chain5.py tests/test_qblock_chain5_review.py tests/test_qblock_chain5_conformance.py tests/test_qblock_chain5_golden.py tests/test_qblock_chain5_mutants.py tests/test_qblock_registration.py tests/test_qblock_registration_mutants.py
Output: /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python: No module named pytest
I wrote an ad hoc standard-library probe script repro_round2.py in scratch (not a repository change). Invocation: PYTHONPATH=src:experiments python repro_round2.py Real stdout: golden exact True golden replay 6 4 2 12 golden rejects 30 golden successor vectors 72 typed-short-missing Reject C5-PULSE-MISSING typed-short-missing calls [1001] typed-short-good Reject C5-RECORD typed-short-good calls [1001] side-str TypeError Strings must be encoded before hashing side-bytearray 1 side-invalid-plus-verdict Reject C5-VERDICT genesis-short ValueError genesis fields are 32 bytes each manifest-duplicate ValueError circuit index listed twice successor-height-overflow Reject C5-HEIGHT height-before-index-overflow Reject C5-HEIGHT height-valid-index-overflow Reject C5-OVERFLOW horizon-vs-bad-format Reject QRG5-HORIZON horizon-vs-wrong-height Reject QRG5-HORIZON horizon-alone Reject QRG5-HORIZON horizon-mutation 2 reg-final-overflow 0 reg-true True reg-mutable-bytes True reg-decoder-bytearray True reg-zero-id 0 reg-bool-publication ACCEPT reg-mutable-anchor ACCEPT reg-none-anchor TypeError object of type 'NoneType' has no len() reg6-format Reject QRG5-LENGTH historical-scalar 1 reg-alias True True True book-conflict Reject QRG5-CONFLICT open-bypasses-book 0 reg-nonzero-reason 1 reg-conflict Reject C5-BEACON-CONFLICT reg-postconflict 1 lookup-indexerror Reject C5-PULSE-MISSING manifest-digest-now-mismatch True mutated-manifest-reveal 1
The golden loop invoked E.build() in memory (json.dumps(...,indent=2,sort_keys=True)+'\n' == committed text), replayed each original outer/sidecar pair and compared basis/outer/inner tips, then applied each rejection against state after block 1 and compared announced identifiers. Last state height 6, 4 verified, 2 unverified, basis 12. It checked the 72 successor values against the stored table. I did not run the generator CLI (which writes to the file).
Second invocation: PYTHONPATH=src:experiments python - (heredoc), using the exact reference weights, Q5-82 counts constructed by integer proportional redistribution of missing basis 12 weight, scanning fake_pulse(i) from 1000 to 1999 for first forced 12, then four valid admissions with changing callback. Real stdout: weights 3 {3: 534309, 5: 404554, 6: 27481, 9: 27481, 10: 5042, 12: 1133} weights 5 {3: 165095, 5: 163543, 6: 221677, 9: 221677, 10: 164133, 12: 63875} weights 6 {3: 112538, 5: 136620, 6: 279849, 9: 221834, 10: 127865, 12: 121294} weights 9 {3: 112538, 5: 136620, 6: 221834, 9: 279849, 10: 127865, 12: 121294} weights 10 {3: 74386, 5: 153622, 6: 221677, 9: 221677, 10: 80782, 12: 247856} weights 12 {3: 1133, 5: 5042, 6: 27481, 9: 27481, 10: 494313, 12: 444550} zero-support candidate [0, 0, 0, 722, 0, 718, 969, 0, 0, 969, 718, 0, 0, 0, 0, 0] passed True TV numerator 523264000 zero-support accepted 1028 12 typed-reveal [1001] True byte-reveal [1001] True typed-fail [1001] True byte-fail [1001] True
The four paths each used a fresh chain and counter; callback returned fake_pulse(i) once then fake_pulse(i+999); compared H(P_REVEAL5,raw) / H(P_FAIL5,failbytes) to after.chain_tip. Ordinary diagnostic shell commands inspected file heads, test definitions, interpreter/cache and dependency availability; no other test outcomes were obtained. No lint, strict type-check, full suite, mutation runner, steering run, genesis-grind run, independent Go build, real authentication or hardware run executed. Matrix lists source coverage, never fabricated pytest outcomes.
6. Revised Quantum dimension score and freeze order
Previous ChatGPT score in F: whole 5.1, hardware 4.0, ledger 5.5, adversarial 4.5, reproducibility 6.5. New rating for the WHOLE Quantum dimension at the pinned commit, same four components, equal weighting (review judgment, not empirical percentage):
Component
Prior
Now
Rationale
Hardware evidence
4.0
4.0
Earlier hardware experiments unchanged; this rewrite used synthetic evidence only. No authenticated registered chain-5 hardware.
Ledger integration
5.5
6.0
Original outer/inner tips, fail parent, used set, counters and one-lookup core verified; mutable committed manifest and unqualified registration still serious.
Adversarial integrity
4.5
5.0
Real per-record repair under fixed inputs; prospective proof, descriptor binding, conflict suspension and hardware policy still incomplete; no paired experiment clearance.
Reproducibility
6.5
7.0
Exact golden regeneration, 6 valid / 30 rejects / 72 successor values and improved mutant controls; missing expanded vectors, independent verifier and full run in this environment.
Whole Quantum
5.1
5.5 / 10
arithmetic mean of four subscores; incomplete external gates remain.

I do not score my own contract or review. The score is not evidence of achieved hardware performance; the external review scorecard may retain the lower independent reviewer value until updated on the same commit.
Ordered remaining work before Registration A freeze:
Make core start/Sidecars/configuration strict and deeply immutable; fix builder preflight, error mapping, compound horizon precedence, and explicitly choose the standalone selector identifier. Land the v0.6.1 clarification via Chris's approval. Preserve original core wire bytes and historical hashes.
Implement actual QRG6 canonical format, policy digest/descriptor validation, both schedule bounds, nonzero namespace identity, immutable qualified state and common registered admission/replay. Keep QRG5 explicitly legacy; use mandatory authoritative registry identity and census.
Select and integrate independent authenticated beacon descriptor, trust roots, archive, release proofs, persistent conflict suspension, and independently authenticated registration-publication event policy. Prove anchor <= publication < first release; no scalar self-attestation.
Implement Registration A's policy/manifest gate (six exact eligible circuits, 4096 shots, horizon 20), attempt artifact encoding, provider authentication/audit scope, first eligible submission, preselection commitment, measurement windows, closing reason/deadline, canonical public log and missingness/denominator/pass predicate. Test all gates with synthetic independently verifiable fixtures.
Complete every Q5/Q6 vector including malformed/compound paths and full-state preservation; land zero-support Q5-82; close field/mutant coverage incl. reconstructed hashing and precedence mutants, unchanged controls, actual assertion reasons. Run full pytest/lint/types with exact logs.
Correct paired steering, selective verification and prospective registration-grinding tests with real candidate admissions, reclosure rejection, exact paired states, accurate counts, complete public census; preserve historic artifacts.
Produce a standalone golden registration+core fixture (canonical artifacts and identities, all per-height counters/used, hash domains, rejects), and independently implemented verifier (Go or another language) that compiles and agrees on all normative acceptance, rejection, byte/hash/state, registration and policy decisions. Same Python regeneration is not independence.
Select the experiment-specific inputs with Chris, publicly freeze exact version, Genesis, Manifest, descriptor, policy, provider backend/scope, auditor, cadence, window/closing deadlines, authority and prior conformance results; independently verify prospective publication and registration. Only then clear hardware execution. No postselection changes.
After freeze, run 20 consecutive registered heights; require >=18 timely, eligible, authenticated numerical REVEALs and every other K6.6.10 gate, report all attempts, FAILs, missingness, and independent replay. Do not count this future milestone as a pre-freeze result.
Bottom line: the rewrite earns credit for fixing the original per-admission vulnerability and conditional physical trajectory protection. It does not yet turn synthetic registration into a prospective authenticated experiment. The next critical milestone is implementing and testing the actual registration contract, not increasing the number of fake-beacon blocks.
Appendix — exact executed ad hoc probe source
Save the following as repro_round2.py at the root of the pinned checkout and run the command in section 5. It uses Python standard library and existing project modules only. This is included for reproducibility, not a second deliverable or a landed test.
import dataclasses as dc, json, hashlib
from pathlib import Path
from simtheory.quantum import qblock_chain5 as c, qblock_registration as r, qblock as q
from quantum_block_demo import setup, side, SEED, NOISE
from qblock_chain5_golden import build, make_record
g,m=setup()
U=c.U64_MAX
def pulse(i): return hashlib.blake2b(i.to_bytes(8,'little'),digest_size=64,person=b'fake-nist').digest()
def start(lookup=pulse,a=1000,s=1,manifest=m,genesis=g): return c.Chain5.start(genesis,manifest,lookup,a,s)
def reg(**kw):
    return dc.replace(r.Registration(b'e'*32,b'b'*32,g.hash(),1000,1,1,999,pulse(999)),**kw)
def opened(rr=None,lookup=pulse,published=999): return r.open_registered_chain(rr or reg(),g,m,lookup,published)
def outcome(label,fn):
    try:
        x=fn()
        print(label, 'ACCEPT' if x is None else x)
    except Exception as e:
        print(label, type(e).__name__,getattr(e,'code',str(e)))
def miss(i): raise c.PulseMissing('missing')
# golden, no writing
D=json.loads(Path('experiments/golden/qblock_chain5_golden.json').read_text())
print('golden exact',json.dumps(build(),indent=2,sort_keys=True)+'\n'==Path('experiments/golden/qblock_chain5_golden.json').read_text())
def sc(entry): return None if entry is None else q.Sidecars(*(bytes.fromhex(entry[k]) for k in ('logical','executed','calibration')))
def golden_start(): return start(lambda i:bytes.fromhex(D['pulses'][str(i)]),D['start_pulse'],D['stride'])
ch=golden_start()
for entry in D['blocks']:
    raw=bytes.fromhex(entry['record']); ch=ch.append(raw,sc(entry['sidecars']))
    assert (ch.basis,ch.chain_tip.hex(),ch.quantum_tip.hex())==(entry['basis_after'],entry['chain_tip_after'],entry['quantum_tip_after'])
print('golden replay',ch.quantum_height,ch.verified_blocks,ch.unverified_blocks,ch.basis)
base=golden_start().append(bytes.fromhex(D['blocks'][0]['record']),sc(D['blocks'][0]['sidecars']))
n=0
for x in D['rejected']:
    try: base.append(bytes.fromhex(x['record']),sc(x['sidecars']))
    except c.Reject as e: assert e.code==x['rule'];n+=1
    else: raise AssertionError(x['name'])
print('golden rejects',n)
print('golden successor vectors',sum(c.forced_successor5(bytes.fromhex(D['pulses'][str(v['pulse_index'])]),v['basis'],v['height'])==v['successor'] for v in D['successor_vectors']))
s=start()
raw=bytes.fromhex(D['blocks'][0]['record']); ss=sc(D['blocks'][0]['sidecars']); inner=c.RevealRec.from_bytes(raw).record
def seen(label,lookup,fn):
    calls=[]
    def counter(i): calls.append(i);return lookup(i)
    outcome(label,lambda: fn(start(counter)))
    print(label,'calls',calls)
seen('typed-short-missing',miss,lambda x:x.append_reveal(b'',None))
seen('typed-short-good',pulse,lambda x:x.append_reveal(b'',None))
outcome('side-str',lambda:s.append(raw,dc.replace(ss,logical='x')))
outcome('side-bytearray',lambda:s.append(raw,dc.replace(ss,logical=bytearray(ss.logical))).verified_blocks)
outcome('side-invalid-plus-verdict',lambda:s.append(raw[:121]+dc.replace(q.Record.from_bytes(inner),verdict=0).to_bytes(),dc.replace(ss,logical='x')))
outcome('genesis-short',lambda:start(genesis=dc.replace(g,seed=b'x')))
outcome('manifest-duplicate',lambda:start(manifest=dc.replace(m,circuits=(m.circuits[0],)*2)))
outcome('successor-height-overflow',lambda:c.forced_successor5(bytes(64),5,U+1))
x=start(a=U,s=1)
outcome('height-before-index-overflow',lambda:x.append(c.FailRec(x.chain_tip,2,0,bytes(64),0,5).to_bytes()))
outcome('height-valid-index-overflow',lambda:x.append(c.FailRec(x.chain_tip,1,0,bytes(64),0,5).to_bytes()))
one=opened().append_fail()
outcome('horizon-vs-bad-format',lambda:one.append(b''))
outcome('horizon-vs-wrong-height',lambda:one.append(c.FailRec(one.chain.chain_tip,1,1001,pulse(1001),0,5).to_bytes()))
outcome('horizon-alone',lambda:one.append_fail())
one.registration=dc.replace(one.registration,horizon=2)
outcome('horizon-mutation',lambda:one.append_fail().quantum_height)
outcome('reg-final-overflow',lambda: opened(reg(start_pulse=U-1,stride=1,horizon=2,anchor_pulse_index=0,anchor_pulse_value=pulse(0)),published=0).quantum_height)
outcome('reg-true',lambda:reg(stride=True).to_bytes()==reg(stride=1).to_bytes())
outcome('reg-mutable-bytes',lambda:reg(anchor_pulse_value=bytearray(pulse(999))).to_bytes()==reg().to_bytes())
outcome('reg-decoder-bytearray',lambda:r.Registration.from_bytes(bytearray(reg().to_bytes()))==reg())
outcome('reg-zero-id',lambda:opened(reg(experiment_id=bytes(32))).quantum_height)
outcome('reg-bool-publication',lambda:r.check_registration(reg(anchor_pulse_index=0,anchor_pulse_value=pulse(0)),pulse,True))
outcome('reg-mutable-anchor',lambda:r.check_registration(reg(),lambda i:bytearray(pulse(i)),999))
outcome('reg-none-anchor',lambda:r.check_registration(reg(),lambda i:None,999))
outcome('reg6-format',lambda:r.Registration.from_bytes(b'QRG6'+reg().to_bytes()[4:]+bytes(32)))
outcome('historical-scalar',lambda:opened().append_fail().quantum_height)
a=opened(); b=opened(reg(beacon_id=b'B'*32))
print('reg-alias',a.chain.chain_tip==b.chain.chain_tip,a.registration.hash()!=b.registration.hash(),a.append_fail().chain.chain_tip==b.append_fail().chain.chain_tip)
book=r.RegistrationBook();book.add(reg())
outcome('book-conflict',lambda:book.add(reg(horizon=2)))
outcome('open-bypasses-book',lambda:opened(reg(horizon=2)).quantum_height)
outcome('reg-nonzero-reason',lambda:opened().append_fail(7).quantum_height)
def lookup_conflict(i):
    if i==999:return pulse(i)
    if not state[0]:state[0]=True;raise c.BeaconConflict('conflicting')
    return pulse(i)
state=[False];a=opened(lookup=lookup_conflict)
outcome('reg-conflict',lambda:a.append_fail())
outcome('reg-postconflict',lambda:a.append_fail().quantum_height)
outcome('lookup-indexerror',lambda:start(lambda i:(_ for _ in ()).throw(IndexError('adapter bug'))).append_fail())
# demonstrate mutable manifest rebinding without finding a hash collision
lst=list(m.circuits);mm=q.Manifest(lst); gg=dc.replace(g,manifest_digest=mm.digest()); aa=start(manifest=mm,genesis=gg)
newside=dc.replace(side(5),logical=b'not the committed circuit')
lst[:]=[(5,5,q.H(q.P_LOGICAL,newside.logical))]
rec=q.Chain(gg,mm,aa.basis,0,aa.quantum_tip,aa.used).build(q.synthetic_counts(5,SEED+b'\x00',NOISE),'synthetic','changed',5,newside)
forced=c.forced_successor5(pulse(1001),5,1)
rec=dc.replace(rec,successor_basis=forced,successor_state_root=q.state_root(gg.region_id,forced))
print('manifest-digest-now-mismatch',mm.digest()!=gg.manifest_digest)
outcome('mutated-manifest-reveal',lambda:aa.append_reveal(rec.to_bytes(),newside).verified_blocks)

