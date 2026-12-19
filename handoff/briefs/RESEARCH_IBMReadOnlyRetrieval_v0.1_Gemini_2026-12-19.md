# RESEARCH_IBMReadOnlyRetrieval_v0.1_Gemini_2026-12-19

Written by Gemini (brief AK, chat https://gemini.google.com/app/744e9edd4ac9809e). Gemini's Drive write failed (Service Unavailable), so this was saved by Claude, condensed but faithful; items Gemini marked UNCONFIRMED stay marked. Claude spot-check: IBM's Qiskit Runtime REST API has a "jobs" tag with these read endpoints (quantum.cloud.ibm.com/docs/api/qiskit-runtime-rest/tags/jobs); the IAM action names were not checked.

## 1. Endpoints (base https://quantum.cloud.ibm.com/api/v1, or eu-de.quantum.cloud.ibm.com for EU instances)
| Purpose | Call | IAM action |
|---|---|---|
| Job details (status, backend, usage, params) | GET /v1/jobs/{id} | quantum-computing.job.read |
| Results (Sampler V2 payload) | GET /v1/jobs/{id}/results | quantum-computing.job.read |
| Metrics (created/running/finished timestamps, usage) | GET /v1/jobs/{id}/metrics | quantum-computing.job.read |
| Logs | GET /v1/jobs/{id}/logs | quantum-computing.job.read |
| Backend properties (calibration snapshot) | GET /v1/backends/{id}/properties | quantum-computing.device.read |

Content type application/json. Byte stability across repeated GETs: UNCONFIRMED (no IBM guarantee on key order, whitespace, compression or injected fields). So: send Accept-Encoding: identity; hash the raw body bytes before parsing; separately hash a canonical re-serialisation (sorted keys, compact separators) to tell formatting drift from data drift.
Private jobs (private: true): inputs deleted on completion, results readable ONCE then deleted. The rehearsal needs a non-private job.

## 2. Sampler V2 samples
In qiskit-ibm-runtime each pub result has a DataBin with one BitArray per classical register (packed uint8 bytes, last axis = bytes, next = shots). Exact wire JSON of /results: UNCONFIRMED (serialised by RuntimeEncoder). Rebuild counts with RuntimeDecoder then data.<reg>.get_counts(), or independently: unpack each shot's bytes to a zero-padded num_bits string and tally; check total = shots and register names/num_bits match the circuit.

## 3. IAM
Reader role (or a custom role with quantum-computing.job.read) on the instance CRN reads jobs it did not submit, for a second user or service ID in the SAME account. Cross-account read without adding the identity to the owning account: UNCONFIRMED. Each call carries Authorization: Bearer <IAM token, <=1 h, from POST https://iam.cloud.ibm.com/identity/token> and Service-CRN: <instance CRN>.

## 4. What a third party can check
Job id, status, backend name, private flag, usage (seconds and resource units), created/running/finished timestamps, backend properties at run start, submitted circuits (unless private). NOT available: a server-signed receipt or hardware attestation over the measurement bytes (UNCONFIRMED that none exists; not documented); ExecutionSpans not returned client-side since qiskit-ibm-runtime 0.50.0.

## 5. Limits, retention, cost
Submission limit 5 requests/min per user; read limits UNCONFIRMED. Job data retained 3 years while the account stays active. Reading costs nothing (billing is QPU lock time).

## 6. Rehearsal procedure (identities A and B)
1. Each identity gets its own bearer token; never log keys or tokens.
2. GET /v1/jobs/{id}, /metrics, /results, and /v1/backends/{backend}/properties with Accept: application/json, Accept-Encoding: identity; save each body raw as *_{A|B}.raw.json and record SHA-256 of the raw bytes.
3. Compare raw-results hashes A vs B; if different, compare canonical-JSON hashes.
4. Rebuild histograms from both, assert total = shots, compare sorted-histogram hashes.

Refuse when: (1) the job is private / single-read; (2) status is not DONE; (3) A and B differ in canonical results or histogram; (4) shot total, register set or num_bits mismatch; (5) backend is not the expected QPU, timestamps fall outside the declared window, or the Service-CRN is not the authorised instance.
