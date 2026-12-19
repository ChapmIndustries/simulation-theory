# Brief for ChatGPT: QRG6 hardware admission profile v0.2 (provenance rules) plus a fresh whole-Quantum score

Repo https://github.com/ChapmIndustries/simulation-theory at commit COMMIT (the message that sent you here gives the sha). Fetch (replace COMMIT):
- raw .../COMMIT/src/simtheory/quantum/qblock_registration6_hw.py (your v0.1 module, with three fixes since: RESULT before INTENT refused; journal heights must be in order; job IDs unique across the journal)
- raw .../COMMIT/experiments/qblock_hardware_run.py (runner; now saves result.json before the pulse lookup and has --resume)
- raw .../COMMIT/tests/test_qblock_registration6_hw.py and raw .../COMMIT/tests/test_qrg6_hw_attacks_grok.py (Grok's 21 attacks; A9 "post-run histogram editing" still survives as a strict xfail)
- raw .../COMMIT/runs/2026-12-18_qrg6_hardware_profile.md and raw .../COMMIT/docs/CONTRACT_QRG6_Hardware_v0.1.md if present (else the contract text inside the run note)
- raw .../COMMIT/handoff/briefs/RESEARCH_IBMJobProvenance_v0.1_Gemini_2026-12-18.md (Gemini's research: what a third party can verify about an IBM job; five ranked rule additions)
(raw = https://raw.githubusercontent.com/ChapmIndustries/simulation-theory)

## Goal
Raise what an outsider can check about ONE real IBM run, within what IBM actually offers (no signed receipts exist; see the research). Grok scored the profile correctness 8, strictness 7, readiness for one real run 6, whole Quantum 7. A 9 needs the A9 gap narrowed and evidence an auditor can pull from IBM directly.

## Deliver, in ONE reply, each file as a line `FILE: <path>` followed by one fenced block with the COMPLETE file, then a SHA-256 list of every file
1. `docs/CONTRACT_QRG6_Hardware_v0.2.md`: v0.1 plus provenance rules, each with a rule code: (a) PROVIDER-RECORD: the runner fetches and journals IBM's job metadata (job id, backend, calibration_id, metrics() created/running/finished timestamps and quantum_seconds, private must be false) and a SHA-256 of the raw results JSON exactly as IBM returned it, BEFORE computing statistics; the record's counts must be derived from those bytes by a pinned function; (b) AUDITOR: optional read-only auditor attestation (a separate file an auditor signs after re-fetching job and results from IBM with a read-only IAM role) and what the verifier checks when present; (c) DUAL-ANCHOR: the registration commitment is anchored in OpenTimestamps and in Rekor v2 with an RFC 3161 timestamp, and both must predate the selection pulse; (d) NOISE-GATE: a sanity gate comparing counts to ideal and to a calibration-matched noise model, labelled as a flag, never as proof. State plainly what each rule still cannot prove.
2. `src/simtheory/quantum/qblock_registration6_hw.py`: complete updated module implementing (a) and (c) checks verifier-side (b and d may be stubs with clear TODO and tests that they are optional), keeping every v0.1 test passing.
3. `experiments/qblock_hardware_run.py`: complete updated runner that writes the provider record files; the dry run (FakeFez) must still end "ADMITTED"; IBM submission still needs --hardware --allow-submit --bundle --trust-module.
4. `tests/test_qrg6_hw_provenance.py`: one mutant per new rule code, each with an unchanged-copy control loaded the same way; plus a test that A9 (edited counts with the raw-results digest unchanged) is now refused, so `test_a9_post_run_histogram_editing` can drop its xfail.
5. A short note: line-level findings on the current code (severity P0/P1/P2, file:line, fix) that you found while doing this.

Then, outside the blocks: your scores out of 10 (after your v0.2) for correctness, strictness, readiness for one real IBM run, and the WHOLE Quantum dimension (project-wide: walk and phase-witness hardware runs, Schwinger contract, chains 1-5, QRG6, steering bounds, Go verifier), with what a 9 needs. Your own work's score is advisory; Grok will score it independently.

Rules: code must be complete (no "..." or placeholders), mypy --strict clean, no network calls in tests, no real keys, no em-dash chains. Do not weaken any existing check.
Relayed by Claude for Chris. Paste everything in this chat (no Drive, no zip). If you cannot open the pinned GitHub files, say so in your first line.
