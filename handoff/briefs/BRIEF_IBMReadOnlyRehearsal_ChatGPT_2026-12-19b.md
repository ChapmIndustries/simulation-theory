# Brief AL (ChatGPT): offline-testable IBM read-only retrieval rehearsal tool

COMMIT: fb27203a4c87ee8b006de06be41454ae146766b3 (branch claude/project-thread-ehxgan). Read at https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/fb27203a4c87ee8b006de06be41454ae146766b3/<path>.

Goal: the next step toward a 9 on the Quantum dimension is a READ-ONLY rehearsal: two independent identities fetch the same existing, completed IBM Sampler V2 job, keep the exact response bytes, rebuild the histogram, and compare. No job is ever submitted. Chris will later run it on his PC with his own key; you write the tool and its offline tests now.

Read first: handoff/briefs/RESEARCH_IBMReadOnlyRetrieval_v0.1_Gemini_2026-12-19.md (endpoints, headers, refusal cases; items marked UNCONFIRMED), src/simtheory/quantum/qblock_registration6_hw.py (how raw provider bytes, derive_counts and Reject codes already work), experiments/qblock_hardware_run.py (runner conventions, save()).

Deliver COMPLETE files, each preceded by a line "FILE: path" and in its own fenced block, then a list of SHA-256 for each file:
1. docs/CONTRACT_IBMReadOnlyRehearsal_v0.1.md: inputs (job id, expected backend, expected shots, register name and width, declared time window), the exact GETs and headers (no secrets), what is hashed (raw body bytes AND a canonical sorted-key compact re-serialisation), the PASS rule, and at least 7 refusal codes (private/single-read, status not DONE, A/B canonical mismatch, A/B histogram mismatch, shots/register/num_bits mismatch, backend/window/CRN mismatch, malformed or non-canonical samples). State plainly what this does NOT prove (no IBM signature exists; same-account identities only).
2. src/simtheory/quantum/ibm_readonly.py: pure functions with no network: parse a raw results body, rebuild counts with an independent byte/hex unpacker (no qiskit import), canonical hash, compare two retrievals, return a typed verdict or raise a Reject with a code. mypy --strict clean.
3. experiments/ibm_readonly_rehearsal.py: CLI. --offline FIXTURE_DIR replays saved bodies; --live needs env vars IBM_TOKEN_A, IBM_TOKEN_B, IBM_CRN and only ever issues GET requests (assert the method). Writes raw bodies and a verdict JSON to an output dir. Never prints tokens.
4. tests/test_ibm_readonly.py: an honest fixture pair that PASSES, plus one test per refusal code, each starting from the honest fixture, and an unchanged-copy control. Fixtures: build them in the test from a seeded RNG in both plausible wire formats (hex-string samples, and packed-bytes BitArray-style), since the exact wire format is UNCONFIRMED.

Acceptance: python -m pytest tests/test_ibm_readonly.py passes; ruff check and mypy --strict on the module pass; grep shows no "POST", "submit" or "run(" in the live path. Do not touch any other file. Do not invent IBM fields as confirmed: anything unconfirmed stays a configurable key with a comment.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it.
