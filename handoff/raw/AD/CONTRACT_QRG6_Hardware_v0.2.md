# QRG6-HW/0.2 | Hardware admission and provenance

Proposed 2026-12-18 against 02da3737abfd6f8e1988f63f0d5752b5779034d0.
Scope is one prospective IBM height. An admission establishes consistency under the stated trust inputs. IBM supplies no signed result receipt in this profile.

## Registration

C6H-REGISTRATION, C6H-POLICY, C6H-BEACON. Publish the canonical 232-byte QRG6 v1 registration, genesis, manifest, pinned BND1 descriptor, policy, six logical and six transpiled QPY files before selection. Retain original registration and policy hash domains. Check genesis, manifest, nonzero experiment ID, uniqueness, horizon, authenticated anchor value and schedule. Height h selects start + h * stride with positive stride, no uint64 overflow and anchor index strictly below selection 1. Use the independent authenticated beacon archive, schedule and gap authority. Never use the synthetic registry.

Policy is QHW2 followed by 32 ID bytes, LE64 horizon, LE32 shots (4096), LE16 attempts (1 to 255), LE32 positive timeout seconds, u8 length, lowercase backend matching [a-z][a-z0-9_]{2,63}, then six u8 basis and SHA-256 pairs over exact transpiled QPY, ordered 3,5,6,9,10,12. Hardware requires ibm_ prefix. QHW1 remains available only in test mode for old vectors. Never upgrade old evidence. Changing circuits, layout, compiler, backend or policy requires fresh publication.

C6H-BUDGET. Refuse estimates above 60 seconds. Multiply max(6,horizon) by attempts and by (0.001 * shots + 0.5) seconds. Independently review actual cost. This estimate cannot cap billing.

## Publication

C6H-PUBLICATION, C6H-PROSPECTIVE, C6H-DUAL-ANCHOR. Both commitments concern the same raw 32 bytes R = registration.hash(). An independent installed make_authority(descriptor) pins its own descriptor, keys, checkpoints and clocks. Never load trust code or roots from the producer. Bundle fields registration, genesis, manifest, descriptor, policy, ots, header_path, rekor, tsa and pub6 are hex. logical_qpy and transpiled_qpy map decimal basis strings to hex.

OtsVerifier.verify(R, ots, header_path) validates source digest, OTS operations, Bitcoin inclusion, header linkage, work, confirmation policy and independently witnessed canonical tip. Return a conservative Unix upper bound on observed inclusion. Header time and MTP alone are insufficient.

The registry rekor(R, rekor, tsa) callback verifies the v2 entry and artifact signature over R under pinned identity policy, exact RFC 3161 imprint on the associated signed object, TSA signature, certificate path, timestamping purpose, validity, revocation and accuracy. Verify entry inclusion against a signed checkpoint under pinned log identity and require independent pre-pulse observation of that checkpoint. Return the later conservative UTC bound for timestamp and inclusion, rounding up. A timestamp on a signature alone cannot date log inclusion. Missing evidence, unverifiable linkage or verifier failure refuses admission.

Each bound must be an unsigned integer at least the anchor time and strictly earlier than the first selection. With t their maximum, reconstruct PUB6 using (t,t,t,t,first,last) and log ID H(st-qb-c6h-dual, R || SHA256(ots) || SHA256(header_path) || SHA256(rekor) || SHA256(tsa)). Accept only those exact bytes under QRG6 check_publication. Both real verifiers are external trusted dependencies. Neither commitment proves execution, sole registration or journal completeness.

## Attempts

C6H-JOURNAL, C6H-ATTEMPT, C6H-JOB, C6H-TIMEOUT. One writer per registration. BEGIN names R in lowercase hex. Each ASCII compact sorted JSON line ends in LF and has seq starting at zero, prev starting at 32 zero bytes in hex, event and hash. Hash is hex H(st-qb-c6h-log, decoded prev || compact sorted event JSON). Reject duplicate members, changed prefixes and broken links. Witness each head externally to detect replacement or truncation across restarts.

Use consecutive heights and attempt ordinals from one. Fsync INTENT with height, attempt, backend, basis, shots, circuit_sha256 and local Unix second at before submission. Fsync SUBMITTED with the same coordinates and unique job_id immediately on receipt. IDs match [A-Za-z0-9][A-Za-z0-9_-]{0,63} and exclude synthetic. Never automatically retry. Unacknowledged intent remains exposed as unknown. Each known job needs RESULT with outcome and at. Elapsed from INTENT must be nonnegative and within timeout for PASS or FAIL. ERROR and TIMEOUT without usable evidence can only yield unverified closure. Disclose partial files. Invalid evidence cannot support REVEAL. Local time and completeness are assertions.

## Evidence

C6H-PROVIDER-RECORD. Pin Qiskit 2.6.3 and IBM Runtime 0.52.1 for this adapter. Export the frozen ISA circuit to OpenQASM 3, retain request.json, submit one plain Sampler PUB with private false, then re-fetch the job. The SDK maps omitted private to false. Reject explicit non-false values. Read calibration_id from the job response. Retain metrics.json and use usage.quantum_seconds or the SDK charge-time field qpu_charge_time_seconds, never an estimate. Require positive finite seconds and ordered UTC created, running and finished timestamps inside the local intent and result seconds. Missing mandatory data prevents verification.

Before statistics save the exact identity-encoded results response body as results.raw.json, its compact metadata as provider.json and fsync PROVIDER(height,attempt,record,raw_hex). The record holds job_id, backend, private, calibration_id, created, running, finished, quantum_seconds, raw_sha256 and parser ibm-c/1. Bind its canonical bytes as the QBL1 calibration sidecar. This is a metadata commitment. Archive job properties separately for any noise analysis.

Rehash the bytes. Decode UTF-8 JSON without duplicate keys or nonfinite numbers. Require one results element, sole data register c, width four if declared, exactly 4096 flat samples matching 0x0?[0-9a-fA-F]. Increment bin int(sample,16) for every shot. Verify all 16 bins and recompute the outcome including statistical FAIL. No postselection or SDK reserialization. A coherent replacement of body, metadata, journal and chain remains possible without independent evidence.

C6H-AUDITOR. Optional auditor.sig is a detached signature on ASCII QHW2-AUDIT, one zero byte, R, SHA256(outer) and SHA256(journal through that CLOSE including LF), concatenated in binary. An independent reader with instance-scoped quantum-computing.job.read retrieves job, inputs, results and metrics using their own IAM credentials. Check account, time window, listed jobs, backend, calibration, privacy, request against frozen QPY export, exact body digest, bins, outcomes and closure. Sign only after agreement. A changed response serialization needs investigation. Never sign based only on equal counts. The verifier supplies the file to append and pins a signature verifier and auditor identity independently. Require literal True if supplied. Absent means unaudited. A signature cannot exclude hidden accounts, collusion or a dishonest provider.

C6H-NOISE-GATE. Optional diagnostic only. Freeze a model, seed, layout and calibration snapshot before inspecting counts. Compare full-bin total variation against ideal weights and calibration-matched model frequencies. Flag invalid calibration, noisy distance above 0.10 or noisy distance exceeding ideal by more than 0.03. These are heuristic review thresholds. No model means UNASSESSED. Never change admission or infer hardware authenticity. Model construction and real auditor key management remain external.

## Closure

C6H-CLOSE, C6H-BACKEND, C6H-CIRCUIT, C6H-SHOTS, C6H-CHAIN5. Require one passing first attempt for REVEAL, exact backend, job, parent basis, frozen executed digest and logical manifest. Preserve all Chain5 checks and original 664-byte QCR5 and 129-byte QCF5 reason zero. No recorded PASS may become FAIL. Multiple attempts permit only fully disclosed FAIL subject to that restriction. CLOSE binds height, result, outer_sha256 and every job in ordinal order. Publish full journal even on FAIL. The chain tip alone omits that envelope. Forced successor is identical for both outcomes. Report verified, unverified and missing heights.

C6H-PENDING, C6H-UNRESOLVED, C6H-PULSE. Save result.json before pulse lookup. Pending waits for the exact pulse. Resume checks saved evidence without resubmission. Permanent gap or beacon conflict quarantines registration. Unknown status halts. Never fabricate a successor or remove missing heights from the denominator. Persist quarantines and registration uniqueness outside the in-memory registry.

Dry mode uses FakeFez with Aer or ideal logical sampling and fictional anchors. Live submission requires --hardware --allow-submit --bundle and --trust-module. No test proof authorizes it. Rehearse the API and both real trust adapters independently before spending credits.
