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

## Integration by Claude, 2026-12-18 8 AM ET

All five files arrived through the chat copy buttons and matched ChatGPT's SHA-256 values before any edit. Run here (Python 3, ci.lock venv plus qiskit-ibm-runtime 0.52.1, no qiskit-aer):

- `python -m pytest tests/test_qblock_registration6_hw.py`: 23 passed. Each of the 16 rule mutants is paired with an unchanged control that goes through the same `admission()` path and must admit.
- `mypy --strict` found 3 errors (a redundant cast, and `close` not narrowed after `need`); fixed without changing behaviour.
- `python experiments/qblock_hardware_run.py --dry-run` first failed in two ways: it could not import `experiments` when started from a checkout (fixed with a repo-root `sys.path` entry), and with no qiskit-aer the ideal-sampler fallback returned numpy integer counts, which the strict `_counts()` check refuses, so the dry run closed as FAIL (C6H-SHOTS). Converting the counts to `int` fixed it: the dry run now prints `REVEAL ADMITTED: height=1, denominator=(1, 0, 0), backend=fake_fez, test_only=True`.
- Still open before any IBM submission: Grok's independent design and attack tests must be run against this module; the ideal fallback samples the logical circuit, not the frozen transpiled QPY (only Aer runs the executed bytes); the OTS verifier and beacon in the dry run are test doubles; nothing here proves a provider ran the circuit.

## Addendum 2026-12-18 2 PM ET: two Codex P2 fixes from PR 79

- Timeout rule: a RESULT stamped before its INTENT (negative elapsed time) used to pass the timeout check. `check_attempts` now requires `0 <= elapsed <= timeout_seconds` for PASS/FAIL outcomes. Mutant test with an unchanged-copy control: `test_result_stamped_before_intent_refused_with_control`.
- Runner: `experiments/qblock_hardware_run.py` looked up the beacon pulse before saving the counts, so a PENDING pulse lost a paid result. It now writes `result.json` (fsync, never overwritten) right after the RESULT journal event, then looks up the pulse. If the pulse is not yet published it stops with C6H-PENDING; `--resume` later closes height 1 from the saved result, checks it against the journal's SUBMITTED and RESULT events, and never resubmits. Tests: `test_pending_pulse_keeps_paid_result_then_resume_admits`, `test_resume_refuses_saved_result_that_disagrees_with_journal`, `test_saved_result_never_overwritten`. Checked by hand with a FakeFez dry run whose pulse lookup was forced PENDING: the first call refused with C6H-PENDING, `--dry-run --resume` admitted the REVEAL, and the journal holds one SUBMITTED.
