# Brief: QRG6 hardware admission profile (contract + code + tests) — ChatGPT, 2026-12-18

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2 (branch claude/project-thread-tgsjoa).
Use your strongest reasoning model (Thinking / Pro), not Instant. Expect this to take hours; that is fine.

## Why
Your 17 December reply (chat "Hardware validation blocker") was right and Claude confirmed it in the code: QRG6
(`src/simtheory/quantum/qblock_registration6.py`) admits only synthetic REVEALs (`backend_name == "synthetic"`,
`job_id == str(h)`, counts equal to `synthetic_counts`), so a genuine IBM result is refused with C6-ATTEMPT. We adopt
your recommendation: write a separately versioned hardware admission profile FIRST, keep synthetic QRG6 unchanged,
then build the runner against it. Your blocker summary is saved at
`handoff/raw/U_QBlockHardware_ChatGPT_2026-12-18_summary.md`.

## Deliverables (all complete files, each after a `FILE: path` line, each with its SHA-256; paste in THIS chat; no zip, no Drive)
1. `docs/CONTRACT_QRG6_Hardware_v0.1.md` — the hardware profile. Must define, with rule codes (C6H-...):
   - Registration policy that commits, before the start pulse, to: backend name, exact transpiled circuit digests per
     basis, shots, max attempts per height (default 1), timeout, and what counts as an attempt.
   - Admission of a hardware REVEAL: which record fields are checked and how (backend name equals registered,
     job id format, counts sum to shots, histogram acceptance from chain 5 unchanged, forced successor unchanged).
     State plainly what is NOT proven (that IBM ran it: provider attestation gap) and how the record is still useful.
   - Attempt accounting: submission intent persisted (hash-chained local journal) before calling IBM; every job id
     that was ever submitted must appear in the block or its FAIL; no automatic resubmission.
   - Publication: how an OpenTimestamps proof (Bitcoin-anchored) of the registration hash becomes an accepted PUB6
     event, and what a third-party verifier checks offline (bundle the .ots file and the block header path). If full
     OTS verification is too heavy for the reference code, specify a verifier interface plus a test double and say so.
   - Missing pulse: PENDING (pulse not yet available) vs UNRESOLVED (beacon declares gap) outcomes, and what the
     chain does in each, without changing the chain-5 wire format.
2. `src/simtheory/quantum/qblock_registration6_hw.py` — reference implementation of the profile on top of QRG6 and
   chain 5 (import them; do not edit them). Python 3.11, mypy --strict clean, ruff clean, standard library + numpy
   only (qiskit must NOT be imported here).
3. `tests/test_qblock_registration6_hw.py` — tests for every rule code: one honest hardware-shaped run accepted;
   one mutant per rule refused with its code; and a CONTROL that loads an unchanged copy the same way as each
   mutant and passes (fake kills are the most common failure we see). Synthetic QRG6 golden file
   `experiments/golden/qblock_registered_nist6.json` must still verify unchanged.
4. `experiments/qblock_hardware_run.py` — the runner design against the profile: `--dry-run` uses qiskit's
   FakeFez (fake backend) and must produce a record that the profile ADMITS (backend name in the dry-run registration
   is `fake_fez`); `--hardware` path is written but never run by you. Budget guard: refuse if registered shots x
   circuits would exceed 60 s QPU estimate. Journal written before submit.
5. A short run note `runs/2026-12-18_qrg6_hardware_profile.md`: what is proven, what is not, open questions.

## Acceptance (Claude will run these exactly)
`pytest -q tests/test_qblock_registration6_hw.py`, `mypy --strict src/simtheory/quantum/qblock_registration6_hw.py`,
`ruff check`, `python experiments/qblock_hardware_run.py --dry-run` (with qiskit + qiskit-ibm-runtime installed).
If you cannot run code, say NOT RUN for each and still deliver complete files; do not claim results you did not see.

## Do not
Do not weaken or edit QRG6, chain 5 or any golden file. Do not label hardware data as synthetic. No secrets, no API
keys, no real job submission. No placeholders or "..." in delivered files.
