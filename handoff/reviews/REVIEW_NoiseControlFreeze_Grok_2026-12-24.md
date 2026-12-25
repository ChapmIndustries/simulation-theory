# Outside read 1 of schwinger-n4-noise-v1 (Grok, brief QA, 2026-12-24) — saved by Claude

Chat: https://grok.com/c/f0119b6d-8e07-479c-855e-2f21c3ada588 · read commit 25c2931 (noise logic unchanged since).

- **Verdict: FREEZE**, no scientific edits.
- Protocol inheritance: PREREG_NOISE deep-copies every shared key; `check_shared` compares against both hardware registrations.
- Decision rule closed: ordered grid, first synthetic FAIL or NONE, snapshots ignored, incomplete/reordered rows give "no decision".
- Depolarizing conversion checked numerically in Aer 0.18.4: lambda = 4r/3 gives measured infidelity 0.0020000000 at r = 0.002 (lambda = r would give 0.0015).
- Basis fix correct; only CZ errors, no readout or one-qubit error, density-matrix method.
- Ran: 22 passed (tests/test_schwinger_noise.py); `--dry-run` chain and circuit audit OK. Production sweep not run.
- Mutants: (a) first_failure counting snapshots — killed; (b) lambda = r — killed; (c) check_shared skipping PREREG_V2 — survived. Grok's killer was a source grep; Claude replaced it with a behavioural killer in tests/test_device_rules_property.py (fails on the mutant, passes on the unchanged copy).
- Property tests for both device rules (2,000 seeded cases each) adapted by Claude into tests/test_device_rules_property.py.
- **Whole quantum score 7.5.** A 9 needs: this control frozen and run and published, the v2 hardware result in hand, and a short integration note placing all of it against the original claims with no open drafts.
