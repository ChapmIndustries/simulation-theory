# Review RC of PR 106 (Grok, grok.com chat ea9d0c39, saved by Claude 2026-12-24)

Reviewed commit e7d1384 (brief RC). No IBM jobs.

- Noise-control table re-derived from the stored JSONL: all four calibration snapshots and depol 0.002 / 0.004 pass 17/17; depol 0.008 fails 10/17 (t4 density+distance, t5 density+distance, t6 distance, t7 density+distance); discards 12.2% (tick 2) to 38.8% (tick 7). Matches the note and log. Freeze hash 88aa82eb... reproduced. "Effective error ~0.005" is correctly marked exploratory. Pinned Aer re-run not done (no qiskit in its sandbox).
- QG fixes A02, A04 (snapshot), A07, A09, A14, A15: present and correct; names an existing killer test for each (A09: CI step only).
- Its "mutant" test file was assert-only (documentation, kills nothing): NOT committed (lesson: Grok fakes killers).
- Threat model: the eight strict-xfail gaps are the right ones; no ordinary-edit false-PASS vector missing. A03 concurrent launch still open at e7d1384 (fixed later by RA, e61cf9a).
- Scores: quantum WHOLE 8 (freeze fidelity 9, re-derivation 10, claim discipline 9, reproduction readiness 6); engineering WHOLE 8 (pipefail 8, threat-model coverage 8, others 9).
- For a 9: quantum - pinned Aer re-run matching stored counts byte for byte, plus in-job CZ error measurement on chosen qubits; engineering - a test for the pipefail guarantee, A03 closed, a mutant suite run in CI.
