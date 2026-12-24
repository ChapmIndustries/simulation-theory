# Brief RC (Grok): outside review of PR 106 and the noise-control result, whole quantum and engineering scores

Clone https://github.com/ChapmIndustries/simulation-theory and check out e7d138419ba8d56097b517108cc0b8e0784ee2b2 (branch claude/project-thread-8ucgwj, PR 106).

1. Result: runs/2026-12-24_schwinger_noise_v1_RESULT.md and records runs/quantum/schwinger-n4-noise-v1/. Re-derive the
   table from the stored JSONL (verdicts, failing ticks, discards); check the run was made from the frozen commit
   (status-only freeze e14f770, hash 88aa82eb...) and that the note does not overclaim (the "effective error ~0.005"
   line is marked exploratory: is that fair?). Optionally rerun one depolarizing row with the pinned versions
   (qiskit 2.6.3, aer 0.18.4, runtime 0.52.1, qasm3-import 0.6.0) and compare counts byte-for-byte.
2. Engineering fixes from ChatGPT's review QG (handoff/reviews/REVIEW_EngRoadmap_QG_ChatGPT_2026-12-24.md) in
   experiments/schwinger_run.py and .github/workflows/tests.yml: for each of A02, A04 (snapshot part), A07, A09,
   A14, A15 say whether the fix is correct, and write a mutant that reverts it plus the existing test that kills it.
   Run tests/test_schwinger_run.py, tests/test_record_threats.py, tests/test_device_rules_property.py.
3. ChatGPT's docs/THREAT_MODEL_QuantumRecords.md: are its 8 strict xfail gaps the right ones? Name any threat it misses.
4. Scores: WHOLE quantum-integration and WHOLE engineering-quality, 1-10, with sub-scores, and what each needs for a 9.

Paste real output. Any new test COMPLETE after FILE: path, one fenced block, SHA-256; no `assert True`, no placeholders.
You cannot write to Drive or GitHub; give everything in this chat. Do not submit any IBM job.
