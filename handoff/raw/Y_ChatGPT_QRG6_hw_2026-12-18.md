# **QRG6-HW/0.1 — Hardware Admission Profile**

**Implementation status:** Five files created against the specified QRG6 and chain-5 interfaces at commit `8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2`.

The Python files passed `compileall` under Python 3.13. A separate, stubbed smoke test passed for policy serialization, PUB6 construction, journal integrity, receipt matching, and missing-job rejection.

**The four requested acceptance commands are NOT RUN.** The execution environment could not clone GitHub or install the unavailable Qiskit, mypy, and ruff dependencies. No real IBM submission was attempted. The production OTS verifier is intentionally a required external trust component, not a fabricated implementation.

The five complete source files follow, with SHA-256 values calculated from their saved UTF-8 bytes.

FILE: docs/CONTRACT_QRG6_Hardware_v0.1.md

SHA-256: `e7f2ed04a1a370ba92264e5ed24e57b248697eaa0f3f5fb62b33c59c0ed71659`

```
# QRG6 Hardware Admission Profile v0.1 (QRG6-HW/0.1)

Date: 2026-12-18  
Status: proposed, test-only demonstration; NOT approval to submit or claim a quantum result  
Reference: `ChapmIndustries/simulation-theory` at `8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2`.

## 1. Scope and trust boundary

This is a *separately versioned* profile for a hardware-shaped chain-5 quantum result. It does not modify `qblock_registration6.py`, chain-5, any existing wire record, or the NIST synthetic golden. A `QRG6` `Registration` (`QRG6`, version 1, 232 bytes) is reused verbatim, as are its registration hash domain (`st-qb-c6-reg`), policy digest domain (`st-qb-c6-policy`) and PUB6 wire. Its `policy_digest` now commits to canonical `QHW1` hardware policy bytes rather than `SYN6` policy bytes. **QRG6's synthetic `MemoryRegistry.open` MUST NOT be used to open this policy**; the reference `HardwareRegistry.open` is an independent verifier-side gate that delegates all physical transitions to existing `Chain5.append`.

This profile is an admission convention; it does **not** cryptographically prove an IBM processor executed a circuit, that the job ID is an authentic provider receipt, that the measurements were not filtered before entering the local journal, or that local timestamps and journal completeness have independent witnesses. A successful result means: *the provided data, externally checked registration/publication, immutable circuit commitments, local accounting, and chain-5 transition are mutually consistent*. Production attribution needs signed provider receipts or independently verifiable provider records and a separately audited witness for submission history.

A trusted verifier receives the descriptor, authenticated beacon lookup, independently approved pulse clock and gap-status evidence, independently verified Bitcoin/OTS inclusion evidence, and full local journal. These are **verifier inputs**, not untrusted producer fields interpreted as proof. Test doubles and FakeFez evidence are unambiguously TEST ONLY and categorically ineligible for an IBM publication claim.

## 2. Registration and immutable policy

**C6H-POLICY.** Before the first selecting pulse, publish the original QRG6 registration, exact genesis and manifest, beacon descriptor, and hardware policy bytes. The policy is `QHW1 || 32-byte experiment_id || LE64 horizon || LE32 shots || LE16 max_attempts || LE32 timeout_seconds || u8 backend_len || ASCII backend_name || six [u8 basis || 32-byte SHA-256]` in ascending `q.NEUTRAL` order `(3,5,6,9,10,12)`. This is **not** a change to QRG6's registration wire. The SHA-256 digest for each basis is over the **exact frozen transpiled QPY bytes** later supplied as the `executed` sidecar; do not hash a regenerated or normalized QASM representation. Each logical circuit is committed separately by the existing QBM1 manifest (`H(st-qb-logical, exact logical QPY bytes)`). The policy must specify one exact backend name (e.g., `fake_fez` for dry-run, `ibm_fez` for IBM), six frozen digests, `shots=4096` (required by existing chain-5 acceptance), a positive timeout in seconds, and `1 <= max_attempts <= 255` (default **one**). Different backend, layouts, durations, shot counts, Qiskit transpilation versions or optimizations require an entirely new registration before its pulse, never a silent alteration or repair.

**C6H-REGISTRATION.** Check canonical QRG6 bytes, nonzero identity, matching policy experiment ID and horizon, genesis hash, manifest, height and overflow schedule, and immutable experiment-ID uniqueness. Reuse the original QRG6 registration hash. Anchor index must precede the first selecting pulse; its value must match one authenticated beacon lookup. No retroactive upgrade of a synthetic registration to hardware.

**C6H-BEACON.** Match the independently pinned descriptor and its QRG6 beacon hash; validate its `BND1` structure and anchor value. `Chain5._resolve` continues to authenticate and compare the selecting pulse. Descriptor structure validation and a callable returning bytes **alone** do not establish NIST authenticity: a real run must use the pinned authenticated `BeaconAdapter` and verified archive, not a toy `sha512(index)` table.

**C6H-BUDGET.** Before submitting, conservatively estimate the *whole registered six-circuit plan*: `shots * circuits * 0.001 seconds + 0.5 seconds * circuits`, with `circuits = max(6, horizon) * max_attempts`. At 4096 shots and six circuits the planning estimate is 27.576 s; refuse when it exceeds 60 s. These constants are a conservative planning model, **not a certified IBM billed-time estimate**. Independently check current backend/runtime limits and actual estimated QPU usage before spending credits. No spending occurs during reference tests.

## 3. Bitcoin-anchored registration publication

**C6H-PUBLICATION.** The producer supplies the raw 32-byte QRG6 registration hash as `registration_hash.bin`, an OTS proof `registration_hash.bin.ots`, the corresponding Bitcoin header path/checkpoint evidence, and an exact PUB6 wire event. A *trusted offline* `OtsVerifier.verify(reg_hash, ots_bytes, header_path_bytes)` validates that the OTS digest commits to the exact source bytes, the calendar/Merkle path, Bitcoin anchoring, block-header chain and work, confirmation policy and an independently pinned canonical tip. It returns an **independently supported conservative upper bound** in UTC Unix seconds for when Bitcoin inclusion was publicly observable. **A Bitcoin header timestamp or MTP is not, by itself, a trustworthy upper bound on publication time**: header times can predate actual block discovery; use an independently retained public chain checkpoint/witness, or do not make a prospective claim. The 32-byte hash is the OTS source-file content; it is not interchangeable with stamping the 232-byte registration itself. Offline replay bundles the raw hash source, `.ots`, header-path bytes, exact PUB6 event, registration, policy, genesis, manifest and authenticated beacon evidence.

A verified proof generates precisely one allowed PUB6: `log_id = H(st-qb-c6h-ots, reg_hash || SHA256(ots) || SHA256(header_path))`, with six QRG6 bounds `(t,t,t,t,first_pulse_time,last_pulse_time)` where `t` is the *verified* conservative upper bound and first/last are independently approved UTC pulse schedule times. Check exact PUB6 serialization and original `qblock_registration6.check_publication(reg, pub6, trusted_set)` using **only** the reconstructed PUB6 as trusted event. Merely handing over a `.ots` file, an arbitrary producer timestamp, a `PUB6` magic string, or a claimed log URL is insufficient.

**C6H-PROSPECTIVE.** Require `anchor_pulse_time <= t < first_select_pulse_time <= last_select_pulse_time`. The start pulse, stride and horizon are the QRG6 registration values. If an offline verifier cannot establish conservative time bounds, canonical Bitcoin ancestry, and the independent pulse clock, mark the publication **PROVISIONAL/UNVERIFIED**, never admit a prospective hardware block. Confirmations or independent pre-pulse observation must be in place before the selecting pulse. A separate test verifier accepts only `TEST-OTS/1:` followed by the registration hash and `TEST-HEADERS/1`; that explicitly fictional evidence is rejected by hardware-mode registry. The reference code intentionally delegates real OTS/Bitcoin verification to the `OtsVerifier` interface (no counterfeit ad hoc Bitcoin verification is supplied).

Third-party offline reproduction: (1) parse QRG6 and QHW1 exactly and hash them; (2) derive the exact 32-byte OTS source file; (3) inspect `.ots` and validate all hash links and Bitcoin inclusion with pinned header chain/checkpoint; (4) establish the **independent** upper-bound time; (5) recover authenticated pulse schedule times; (6) reconstruct PUB6 byte for byte, require `C6-REG-PROSPECTIVE`; (7) replay journal and chain 5 using the bundled header path and full block/sidecar series. No network access is required if independent trust anchors and authenticated archive are included.

## 4. Attempts, persistent journal, receipts and abstention

**C6H-JOURNAL.** A local append-only JSONL journal starts with `BEGIN(registration_hash)`. Each canonical line has exact keys `seq`, `prev`, `hash`, `event`, with sequential zero-based sequence, lower-case 32-byte hexadecimal predecessor and `hash = H(st-qb-c6h-log, previous_hash || compact_sorted_JSON(event))`. Reject altered, truncated, noncanonical, duplicate-key, or disconnected lines. The runner performs an `os.fsync` of an `INTENT` event **before** calling IBM Runtime. Each intent names height, ordinal attempt, registered backend, input basis, shots, frozen circuit SHA-256, and local Unix time. The local journal has a one-writer operational prerequisite. The local time is *not* cryptographically authenticated. External notarization of successive journal heads remains necessary to exclude after-the-fact rewrite/truncation.

**C6H-ATTEMPT.** Max attempts is registered per height; all ordinals start at one without gaps. An `INTENT` is a submitted-attempt *risk* from the moment it is fsynced. Never automatically retry a timeout, network error, process crash or unknown provider acknowledgment. After returning from `sampler.run`, append and fsync `SUBMITTED(height, ordinal, provider_job_id)` before waiting for results. Append `RESULT(height, ordinal, outcome, at)` for each known job, including `PASS`, `FAIL`, `TIMEOUT`, or `ERROR`. In v0.1 a REVEAL requires **exactly one** persisted intent, matching job ID, and one `PASS` result. If multiple attempts were legitimately preauthorized, they may only produce a fully exposed FAIL in v0.1; the profile deliberately does not enable selecting the luckiest of several histograms. A known `PASS` cannot be silently discarded as a FAIL. The local code cannot discover a provider job ID that was created during a crash between network acceptance and `SUBMITTED`: it retains an unresolved INTENT and closes FAIL with an explicit unknown-receipt caveat. This is a residual provider-attestation gap, not proof of zero jobs.

**C6H-JOB.** Job IDs must be 1–64 ASCII characters matching `[A-Za-z0-9][A-Za-z0-9_-]*` (IBM-returned strings or clearly fake test IDs), unique within the registered height and matching the selected QBL1 `job_id` in a REVEAL. Do not substitute the height, a fabricated ID or the string `synthetic`. The profile checks format/consistency but does not cryptographically authenticate a job ID against IBM.

**C6H-CLOSE.** The journal's single `CLOSE(height, result, outer_sha256, jobs)` matches the **original** QCR5/QCF5 bytes byte-for-byte by SHA-256 and lists *every* known `SUBMITTED` job ID, in ordinal order. A REVEAL carries its selected job ID in QBL1; a FAIL has no job field in chain-5's frozen 129-byte wire, so its **mandatory associated external FAIL audit envelope** is the CLOSE event and full hash-chain journal. The bundle must publish that envelope beside the FAIL. This is the only way to expose every ID without illegal changes to the frozen chain-5 wire. The chain-5 tip does **not** commit to this external journal; therefore independently anchor journal tips/closures to make journal deletion detectable. No attempt whose receipt is known may be omitted from the published evidence.

**C6H-TIMEOUT.** The registered timeout is measured from the fsynced INTENT timestamp; a result marked PASS/FAIL after the deadline is refused. Timed-out/errored attempts may be disclosed but never silently converted into a new attempt. Production wall-clock measurement and receipt times need independent trust for stronger proof.

## 5. Hardware REVEAL / FAIL and unchanged physics

**C6H-BACKEND.** QBL1 `backend_name` must be exactly the registered backend, including `fake_fez` only for a test run; dry-run data is never represented as IBM. No arbitrary backend substitution.

**C6H-CIRCUIT.** QBL1 `circuit_index` must equal the chain's actual parent basis (one registered circuit per neutral basis). The exact `executed` sidecar bytes must SHA-256 to the digest frozen for that basis; QBL1's `executed_circuit_digest` must also equal `H(st-qb-executed, sidecar)`; the existing manifest binds the logical QPY circuit. The existing full `Chain5.append` then checks logical, calibration and measurement sidecars, region, model, parent, height, record digest and original-wire bytes. This binds disclosure to frozen executable bytes but does not prove a provider executed those bytes.

**C6H-SHOTS.** QBL1 `shots=4096` and sum of all **16** nonnegative integer histogram bins equals 4096. No silent postselection, shot adjustment or missing bins. Chain 5 independently recomputes the unchanged histogram acceptance, neutral-shot fraction, TV threshold, charge observable and statistics; an insufficient histogram becomes FAIL, not a forged passing REVEAL. Extra constraints are checked before inherited chain-5 acceptance so the hardware-specific rejection codes remain observable.

**C6H-CHAIN5.** The outer REVEAL remains `QCR5` version 1 length **664**, and FAIL remains `QCF5` version 1 length **129**, reason code zero. Parent hash, selecting pulse, expected height, forced successor basis and state root, one beacon lookup, verified/unverified counters, immutable byte tips and existing chain-5 rejection codes remain authoritative. A REVEAL's forced successor does **not** depend on measured histogram, job ID, failure choice or journal. Replaying a different histogram that fails chain-5 tests must not advance, however plausible the IBM receipt looks. A FAIL preserves identical forced successor but increments unverified rather than verified count. QRG6 synthetic golden must remain byte-for-byte identical and replay under the *original* synthetic registry.

## 6. Missing pulse semantics (never fabricate a FAIL)

**C6H-PENDING.** If chain-5 selects a pulse which has not yet arrived and the *trusted authenticated* beacon status service reports `PENDING`, admission returns PENDING, keeps the chain tip, height and denominator unchanged, and awaits the exact pulse. Pending is **not** an omitted chain block and does not consume a successor. A submitted job, if any, remains in the journal and must later be fully accounted for; no automatic resubmission.

**C6H-UNRESOLVED.** If the authenticated beacon service definitively declares a gap, admission returns UNRESOLVED and quarantines the registration. The chain cannot calculate its forced successor and therefore **cannot append either REVEAL or FAIL** for that height. It stays halted; the missing height and all following heights remain in the registered horizon denominator, explicitly marked unresolved rather than accepted failures. Resuming requires new governance rules and prospective re-registration, not inventing a selecting value.

**C6H-PULSE.** Missing pulse accompanied by absent, contradictory, or unauthenticated status is an operational error and likewise cannot advance. An authenticated conflicting pulse quarantines the registration; the inherited `C5-BEACON-CONFLICT` is preserved. The existing 664/129-byte chain-5 wire is never extended or modified for pending/gap flags.

## 7. Conformance and disposition

The independently runnable tests cover an honest test-only hardware-shaped passing QCR5, a QCF5 exposing the job ID in its mandatory audit envelope, and one carefully reserialized mutant for each `C6H-` rule used by the reference module. **Each mutant has a separate unmodified-copy control passed through the identical loader**; an inability to load is never scored as a mutant kill. Other tests assert original chain-5 forced successor and the unchanged retrospective NIST QRG6 golden. Public runner CLI: `--dry-run` uses FakeFez transpilation with QPY-committed circuits and FakeFez/Aer if available (otherwise explicitly ideal Statevector sampling); production `--hardware` requires `--allow-submit`, a *prior* frozen public bundle, an approved `--trust-module` implementing `make_authority(descriptor)` with independently verified OTS and authenticated beacon, and a durable journal location. Missing dependencies or a local test proof fail closed. No IBM submission is part of this deliverable.

**Not yet proven:** actual Bitcoin/OTS verification in the reference, trusted journal-timestamp publication, signature-backed IBM provenance, signed receipt completeness, absolute 60-second QPU consumption, or physics beyond the inherited four-site acceptance predicate. Nothing here should be called a prospective validated hardware experiment until those external checks exist and a real run is reviewed.
```

FILE: src/simtheory/quantum/qblock_registration6_hw\.py

SHA-256: `c8a8890ccf17db993d0c0e1d7c3dbc7d96bdf61caa26ac6a0b459ba919fc7e2d`

```
"""QRG6-HW/0.1: offline hardware-shaped admission, not provider attestation.QRG6 synthetic admission and chain-5 wire formats are deliberately untouched.The verifier and beacon/clock callbacks are trust inputs, not producer claims."""from __future__ import annotationsimport hashlibimport jsonimport osimport reimport structfrom collections.abc import Callablefrom dataclasses import dataclassfrom pathlib import Pathfrom threading import RLockfrom typing import Protocol, castfrom simtheory.ledger import Hfrom simtheory.quantum import qblock as qfrom simtheory.quantum import qblock_chain5 as cfrom simtheory.quantum import qblock_registration6 as rfrom simtheory.quantum.qblock_beacon import BeaconDescriptorPOLICY = "C6H-POLICY"REGISTRATION = "C6H-REGISTRATION"BEACON = "C6H-BEACON"PUBLICATION = "C6H-PUBLICATION"PROSPECTIVE = "C6H-PROSPECTIVE"JOURNAL = "C6H-JOURNAL"ATTEMPT = "C6H-ATTEMPT"CLOSE = "C6H-CLOSE"BACKEND = "C6H-BACKEND"JOB = "C6H-JOB"CIRCUIT = "C6H-CIRCUIT"SHOTS = "C6H-SHOTS"
```

FILE: tests/test_qblock_registration6_hw\.py

SHA-256: `c183b64169fa2c3d6839d03ca3d8c6de16c0cab6c893ef78d5482648b89032b2`

```
"""QRG6-HW mutations: each mutant is paired with an identical-loader control."""from __future__ import annotationsimport copyimport hashlibimport jsonfrom dataclasses import replacefrom pathlib import Pathfrom typing import Anyimport pytestfrom experiments import qblock_registered_nist_demo as demofrom simtheory.ledger import Hfrom simtheory.quantum import qblock as qfrom simtheory.quantum import qblock_chain5 as cfrom simtheory.quantum import qblock_registration6 as rfrom simtheory.quantum import qblock_registration6_hw as hwfrom simtheory.quantum.qblock_beacon import BeaconDescriptorDESC = BeaconDescriptor(2, 0, 999999999, b"d" * 64, 2**2047 + 1).to_bytes()JOB_ID = "FAKEFEZ0000000001"def pulse(index: int) -> bytes:    return hashlib.sha512(b"QRG6-HW-TEST" + index.to_bytes(8, "little")).digest()def clock(index: int) -> int:    return index * 60def bytes_copy(x: bytes) -> bytes:    return bytes(bytearray(x))
```

FILE: experiments/qblock_hardware_run.py

SHA-256: `e5117fb8a6593629ca575a20fe99441f47d66a69b42e883f5d1128d2d93cd0a9`

```
"""QRG6-HW/0.1 one-height runner. --dry-run never contacts IBM.--hardware needs a prospectively published frozen bundle AND an independentlyreviewed trust module. It refuses submission unless --allow-submit is explicit.The trust module is a verifier-side dependency and cannot be replaced with aproducer-supplied timestamp. QRG6 synthetic admission is never called."""from __future__ import annotationsimport argparseimport hashlibimport importlibimport ioimport jsonimport sysimport timefrom dataclasses import replacefrom pathlib import Pathfrom typing import Any, castfrom simtheory.ledger import Hfrom simtheory.quantum import qblock as qfrom simtheory.quantum import qblock_chain5 as cfrom simtheory.quantum import qblock_registration6 as rfrom simtheory.quantum import qblock_registration6_hw as hwfrom simtheory.quantum.qblock_beacon import BeaconDescriptorSEED_TRANSPILER = 11SEED_SIMULATOR = 20261218MAX_QPU_SECONDS = 60.0# Conservative planning floor, NOT an assertion about billed actual QPU time.MILLISECONDS_PER_SHOT = 1.0FIXED_CIRCUIT_SECONDS = 0.5def qpu_budget(policy: hw.HardwarePolicy, milliseconds_per_shot: float = MILLISECONDS_PER_SHOT) -> float:
```

FILE: runs/2026-12-18_qrg6_hardware_profile.md

SHA-256: `0e2825aaebb1bf2555dc9d38acd59c5af006bc34fe691a771ad28c0fbe4624a0`

```
# QRG6 hardware admission profile — implementation handoff, 2026-12-18

Pinned source commit: `8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2`; brief: `85c338f4bd985c126eaf31cd32eed9d390bf81b8`.

## Delivered

- `docs/CONTRACT_QRG6_Hardware_v0.1.md`: separate, non-synthetic QRG6 hardware policy, publication rule, attempt accounting, unchanged chain-5 acceptance, missing-pulse states and explicit trust limits.
- `src/simtheory/quantum/qblock_registration6_hw.py`: policy serialization, OTS verifier protocol and test double, reconstructed PUB6, append-only journal and admission checker, chain-5 delegation.
- `tests/test_qblock_registration6_hw.py`: unmodified-loader controls paired with mutants, FAIL envelope, forced successor, fake-proof refusal, fsync and existing golden replay.
- `experiments/qblock_hardware_run.py`: FakeFez QPY-frozen dry run and fail-closed opt-in IBM path. Never automatically retry an intent; refuse a 60-second QPU budget overrun.

## Execution evidence and limitations

The source files were created locally and syntax compiled with Python 3.13 (`compileall`). A separate local stubbed smoke harness was executed successfully against the profile module: QHW1 binary round-trip, policy hash, test PUB6, journal hash-chain acceptance, and corrupted journal rejection. The harness used minimal explicitly fabricated dependency stubs and is **NOT** a substitute for executing the project tests against the pinned repository. The pinned full repository and dependencies were inspected through public GitHub sources; cloning into the execution container failed because DNS/network access to GitHub was unavailable. This container has `pytest` and NumPy but **not** Qiskit, Qiskit Aer, Qiskit IBM Runtime, mypy or ruff. Attempts to install mypy/ruff were unsuccessful due to DNS. Therefore the four specified project acceptance commands against the full pinned repository **were NOT RUN** here:

1. `pytest -q tests/test_qblock_registration6_hw.py` — NOT RUN against full checkout.
2. `mypy --strict src/simtheory/quantum/qblock_registration6_hw.py` — NOT RUN (not installed).
3. `ruff check` — NOT RUN (not installed).
4. `python experiments/qblock_hardware_run.py --dry-run` — NOT RUN (Qiskit unavailable).

No IBM hardware submission was attempted or made. In particular, the dry-run producing an admitted actual FakeFez histogram is a **claim to verify in Claude's environment**, not a result observed here. Neither a test-only fake-OTS PUB6 nor an apparently provider-shaped job ID is evidence of authentic hardware.

## Scientific and security disposition

What the design enforces, *conditional on executing the validator correctly and on trusted inputs*: exact QHW1 policy commitment in original QRG6 bytes; frozen per-basis circuit digests; all-16-bin 4096-shot record consistency; full inherited chain-5 acceptance; forced successor independent of submit/retry choice; no silent known-job omission from attached closure; no advancement on missing pulse; separate test-only versus trusted-publication modes.

What remains unproved: prospective Bitcoin/OTS inclusion under an independent observed publication upper bound; production header-chain verification and pre-pulse checkpoints; provider-signed proof of IBM job execution and measurement completeness; unlogged provider submissions; journal truncation without a separately witnessed journal tip; authenticated real-NIST archive and pulse clocks for the first hardware registration; and actual IBM QPU time estimates. The `OtsVerifier` is a protocol with an explicitly **test-only** implementation. A reviewed independent production verifier implementing the protocol and trusted beacon authority is a **hard prerequisite** for live submission. The CLI needs `--hardware --allow-submit --bundle ... --trust-module ...`; absence refuses rather than improvises proof.

## Open questions for freeze review

1. What independently retained Bitcoin block checkpoint establishes an upper bound on real publication time (not merely header MTP), and which header-work/confirmation rule is trusted?
2. Which signed IBM Runtime job and circuit identity evidence will bind the advertised `backend_name`, QPY and count payload to provider output?
3. Where will every fsynced journal head and CLOSE envelope be witnessed publicly so a local file cannot be rewritten after a crash?
4. Is the 60-second estimator conservative enough for the chosen real Heron backend, and how will an operator preflight actual QPU estimated usage?
5. What independent NIST pulse-clock schedule and terminal-gap declaration will the production adapter implement?
6. Does the production team want to permit more than one precommitted attempt for a height? v0.1 conservatively disallows multi-attempt REVEAL and allows only fully disclosed FAIL.

Disposition: **REFERENCE DRAFT — not cleared for hardware** until the four acceptance commands succeed, OTS and beacon trust anchors are provided, and the remaining provenance risks are explicitly accepted or mitigated.
```

**Handoff complete:** All five files have been pasted in full, each with its SHA-256. No Google Drive changes, GitHub commits, or IBM hardware submissions were made. The appropriate next step is integration testing and independent security review before prospective hardware registration.
