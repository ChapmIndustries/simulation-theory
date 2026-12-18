# Brief: first prospective quantum block on real hardware, design + runner (ChatGPT), 2026-12-17 evening

Repo: https://github.com/ChapmIndustries/simulation-theory, branch `claude/project-thread-ccuh9v` (pin the commit
named in the chat message). You are the contract owner for the quantum block.

## Why
Two independent reviewers score the Quantum dimension 5.5 to 5.9. Both say the single biggest step is: a quantum
block REGISTERED BEFORE its beacon pulses are published, then EXECUTED ON REAL QUANTUM HARDWARE, with the resulting
record admitted (or correctly refused) under the strict registration layer QRG6
(`src/simtheory/quantum/qblock_registration6.py`) and re-checked by an independent verifier from the published files.
Today every quantum block is synthetic (`qb.synthetic_counts`); no hardware runner exists for the quantum block.
Hardware: IBM Quantum Open plan (Heron r2 devices ibm_fez, ibm_kingston, ibm_marrakesh), about 450 s QPU left this
month; runs happen from the owner's PC with qiskit 2.6.3 / qiskit-ibm-runtime 0.52.1. Beacon: NIST Beacon 2.0
(checker `src/simtheory/quantum/qblock_beacon.py`, 20 real pulses in the fixture).

## Deliverables (complete files, each after a `FILE: path` line, never a placeholder; plus SHA-256 of each file)
1. `docs/contracts/CONTRACT_QBlockHardware_v0.1.md`: the protocol, step by step, with exact times and failure rules:
   (a) build genesis + manifest + QRG6 registration naming a FUTURE NIST pulse index range (start at least 2 hours
   after the anchor), the device-selection rule, circuits per height, shots, horizon (keep it to 3 heights, at most
   60 s QPU total); (b) anchor the registration hash publicly BEFORE the start pulse: OpenTimestamps (free, Bitcoin)
   as the primary not-after proof; say exactly which file proves what and how a third party checks it offline;
   (c) at each height wait for the pulse, verify it with `qblock_beacon`, select, build the circuit, submit ONE IBM
   job, record job id, backend, calibration snapshot, raw counts; (d) build the REVEAL or FAIL record and admit it
   through QRG6; (e) the missing-pulse, failed-job, queue-timeout and provider-outage rules (deterministic FAIL,
   never a retry that could be chosen after seeing a result); (f) what the published evidence bundle contains.
   State plainly what this proves and what it does NOT (no provider-signed receipts exist; provenance is IBM
   account-level job metadata only).
2. `experiments/qblock_hardware_run.py`: the runner. Modes `--plan` (writes registration + manifest + the
   OpenTimestamps digest to stamp, no network), `--backend fake_fez` (full dry run on qiskit's fake backend with
   recorded pulses from the fixture), `--backend ibm` (real; reads QISKIT_IBM_TOKEN from the environment, never
   prints it), `--check <bundle>` (fails closed). A state file so a crash never resubmits a job (copy the pattern of
   `experiments/schwinger_run.py`: SUBMITTING intent blocks resubmission until a person reconciles).
3. `tests/test_qblock_hardware_run.py`: dry run on fake_fez passes end to end; tampered bundle fails `--check`;
   a registration anchored after the start pulse is refused; a missing pulse gives a FAIL block, not a retry.
4. A 10-line "what a reviewer must check" list.

## Acceptance
`python -m pytest -q tests/test_qblock_hardware_run.py` passes with `pip install -e ".[hardware-plan]"`;
`ruff check` and `mypy --strict` clean on the new files; nothing changes the frozen golden files.
Do not touch `qblock_chain5.py` wire formats or the existing registrations. Do not invent IBM API calls: use
SamplerV2 the way `experiments/walk_momentum_run.py` does. Mark anything you did not run as NOT RUN.
