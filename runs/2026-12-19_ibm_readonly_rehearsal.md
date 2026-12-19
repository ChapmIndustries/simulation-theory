# IBM read-only retrieval rehearsal: tool landed, offline only | 2026-12-19

Written by ChatGPT from brief AL (handoff/briefs/BRIEF_IBMReadOnlyRehearsal_ChatGPT_2026-12-19b.md);
all four files matched ChatGPT's SHA-256s and landed unchanged:
docs/CONTRACT_IBMReadOnlyRehearsal_v0.1.md, src/simtheory/quantum/ibm_readonly.py,
experiments/ibm_readonly_rehearsal.py, tests/test_ibm_readonly.py (46 tests, both candidate wire
formats, every refusal code, mocked HTTPS with GET-only and token-leak checks, offline replay).

What it is for: two different IBM identities read the same finished, non-private job and the tool
checks that both get the same measurement bytes (same histogram and same canonical results). That
is the step that lets an outside party re-fetch our hardware evidence instead of trusting our copy.

Status: NOT RUN live. No job was created or read. The live run needs Chris's PC, two IBM identities
in his account (the second with the Reader role) and an existing non-private job. Open questions
the live run settles: the real results wire format (samples or array), whether IBM returns an
explicit private=false (the tool refuses an omitted flag), and the job status spelling.

Limits (from the contract): IBM does not sign these bytes, so this proves consistent retrieval,
not execution; two copies of one response also pass, so independent acquisition is an operational
requirement the files alone cannot show.
