# Brief AK (Gemini): research for a read-only IBM job retrieval rehearsal

Goal: the next step toward one independently checkable quantum block is a read-only rehearsal: retrieve an EXISTING completed IBM Quantum job (Sampler V2, ibm_fez or ibm_kingston, run in December 2026) twice, by two independent identities, preserve the exact results bytes, rebuild the measurement histogram from them, and compare. No new job is submitted.

Research and answer, with sources (IBM docs, API reference, GitHub issues of qiskit-ibm-runtime), in a Drive doc RESEARCH_IBMReadOnlyRetrieval_v0.1_Gemini_2026-12-19 in folder 04_Research_Notes:
1. Exact REST endpoints (current IBM Quantum Platform API, 2026) to fetch a job's status, metadata and results; response content types; whether the results JSON is byte-stable across repeated GETs (ordering, whitespace, compression, timestamps that change).
2. The representation of Sampler V2 samples in the raw response (hex strings per shot? packed bitarray?) and how to rebuild a per-bitstring count histogram exactly.
3. IAM: the minimal role or service-ID permission for read-only job retrieval (e.g. quantum-computing.job.read); can a second identity in the same account (or another account) read a job it did not submit; how instance CRNs and service IDs work for this.
4. What metadata is returned that a third party could check (backend name, creation/run timestamps, usage seconds, transpiled circuit, calibration id), and what is NOT available.
5. Rate limits, retention period of results, and any cost of retrieval.
6. A step-by-step rehearsal procedure (numbered, with the exact HTTP calls, headers without secrets, and what to hash), plus 5 failure cases a verifier must refuse.
Mark anything you could not confirm in a source as UNCONFIRMED. Relayed by Claude for Chris. If you cannot write to Drive, say so in your first line and give the full answer in the chat.
