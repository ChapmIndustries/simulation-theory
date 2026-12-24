# Brief QD (ChatGPT): threat model for the quantum run records, with tests that pin each defence

Repo ChapmIndustries/simulation-theory, commit 25c29318d01abf229fab6ef658078335ae91de31. Record machinery: src/simtheory/quantum/record.py, schwinger_v1.py (accept, hardware audit), momentum_run.py, experiments/schwinger_run.py. Records are hash-chained JSONL with a gzipped calibration blob, registration hash, manifest hash, raw counts and the circuit text.

Deliver:
1. docs/THREAT_MODEL_QuantumRecords.md (plain language, under 1,500 words): who might want a record to say PASS when the device did not; what each could change (counts, circuits, calibration, registration, device choice, retries, selective publishing, software versions, clock); which existing check catches each, quoting the function and line; what no check can catch (for example, a fabricated job on a device we cannot query, or counts altered before they reach us) and what would close it (IBM job retrieval by a second read-only identity, already planned for Jan 10 in docs/ROADMAP.md).
2. tests/test_record_threats.py: one test per row of your table, each altering a valid stored record (use the files under runs/quantum/ and the existing loaders) and asserting the named check reports it. Rows with no check get an xfail with the reason. COMPLETE file, real pytest output from your Python tool, SHA-256.
Every file COMPLETE after a line FILE: path, one fenced block, then its SHA-256; no placeholders. Deny any Google Drive write prompt. Relayed by Claude for Chris.
