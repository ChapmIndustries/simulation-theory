# Brief AH (Grok): adversarial pass on QRG6-HW v0.2 + ledger overhead check

COMMIT: 3afe7072c1d1c8354498afdc82a2a98202caa9f6 (branch claude/project-thread-cjtv5d, PR 81). Clone and run everything yourself.

## Context
QRG6-HW is the admission profile for one real IBM quantum block. v0.2 (written by ChatGPT) adds provider-record provenance: the verifier rebuilds the 16-bin histogram from the preserved IBM response bytes (policy version 2, "QHW2"), dual publication anchors (OTS + Rekor/TSA), resume re-checks. Your attack A9 (edited counts) is now refused. Your round-2 file (tests/test_qrg6_hw_attacks_grok_r2.py, from your PR 80 review) was written against v0.1 and is NOT in the repo; your N8 finding was fixed by Claude (tests/test_qrg6_hw_resume_missing.py).

Read: docs/CONTRACT_QRG6_Hardware_v0.2.md, src/simtheory/quantum/qblock_registration6_hw.py, experiments/qblock_hardware_run.py, tests/test_qrg6_hw_provenance.py, runs/2026-12-19_qrg6_hw_v0.2.md.

## Deliverable 1: tests/test_qrg6_hw_attacks_grok_r3.py (complete file)
- Retarget your r2 attacks N1-N9 onto QHW2 specimens (use tests/test_qrg6_hw_provenance.py:specimen()).
- At least 8 NEW attacks: coherent replacement of raw response + counts + statistics + closure; malformed or non-canonical provider JSON (duplicate keys, CRLF, BOM, extra fields, samples as ints vs hex strings, out-of-range sample values, wrong shot count); anchor callback that lies about time or object; one anchor missing; journal events after CLOSE; ERROR/TIMEOUT claimed while a response exists; resume with swapped provider.json from another job; job id reuse across registrations.
- Every attack: run an honest control first (must admit), then mutate, expect a specific Reject code. Survivors use the DECORATOR @pytest.mark.xfail(strict=True, reason=...) (not pytest.xfail() in the body).
- Run it: python -m pytest -q tests/test_qrg6_hw_attacks_grok_r3.py from the repo root; paste the real output.

## Deliverable 2: ledger overhead check
Rerun PYTHONPATH=src python experiments/ledger_overhead.py --quick, read runs/2026-12-19_ledger_overhead_registration.md (registered before the run) and runs/2026-12-19_ledger_overhead.md. Say whether the result note matches the JSON and the registration, and whether anything in the comparison is unfair.

## Deliverable 3: scores 1-10 with one-line reasons
v0.2 correctness, strictness, tests, readiness for one real IBM run, WHOLE Quantum dimension; WHOLE white paper (docs/WHITEPAPER.md v1.0.10, Appendix F Q5 changed).

Format: a FILE: path line before each fenced block; complete files only. Do not rewrite other files. Relayed by Claude for Chris. You cannot write Drive or GitHub; give everything in the chat.
