(Saved by Claude from Drive doc 1hCelHeqWB65vtg48Ext6z8VSctpN-N21qFU4T8ejBJI, "RESEARCH_IBMJobProvenance_v0.1_Gemini_2026-12-18", 04_Research_Notes. Summary of its findings; read the Drive doc for sources.)

- IBM Quantum (Qiskit Runtime) has no public job lookup, no signed result receipts, no published result hashes. Reading a job needs a bearer token plus Service-CRN; IAM action quantum-computing.job.read.
- Job metadata available to the owner: job_id, backend, program_id, session_id, tags, runtime image, calibration_id, properties() snapshot, metrics() (created/running/finished timestamps, quantum_seconds), params, logs, error_message. With private: true, inputs are deleted and results deleted after one read.
- Client-side JSON export (RuntimeEncoder) is not signed and can be edited. Instance usage and analytics endpoints and jobs(created_after=...) listing exist.
- A small circuit can be simulated classically, so no proof of quantumness is possible for one small run; the realistic aim is raising the cost of lying.
- OpenTimestamps: Bitcoin-anchored, roughly 1-2 h to confirm. Rekor v1's timestamp is not externally verifiable and v1 had a write incident on 2026-12-11 (storage limit); Rekor v2 uses a signed RFC 3161 timestamp from a TSA.
- Ranked additions: (1) read-only IAM auditor for the time window; (2) journal calibration_id, properties() and metrics(), require private: false; (3) dual anchor OTS + Rekor v2 with RFC 3161; (4) witnessed execution (e.g. CI runner holding a single-run key); (5) noise-fingerprint sanity gate (flag, not proof).
- Gemini's strength score for proving real-hardware execution today: 4/10 (only procedural honesty within one audited account can be shown).
