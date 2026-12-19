# Brief AI (ChatGPT): white paper v1.0.11 newcomer fixes

COMMIT: 3afe7072c1d1c8354498afdc82a2a98202caa9f6. File: docs/WHITEPAPER.md (v1.0.10).

Gemini's fresh newcomer read of v1.0.9 sections 1-4 + Appendix F (scores: clarity 7, honesty 9.5, keep reading 7.5, trust numbers 8.5, whole 8) is copied in full in handoff/briefs/REVIEW_WP_v1.0.9_NewcomerRead_Gemini_2026-12-18_copy.md on the same branch (one commit later; the prompt gives its sha). Grok scored the same text accuracy 9, clarity 8.5, honesty 9.5, whole 9.

## Task
Produce the edits that answer Gemini's section 5 ("What a 9 needs") and its 10 lost sentences and 16 early terms, WITHOUT losing any fact, number, caveat or citation:
1. A short glossary box (at most 15 entries, one plain sentence each) placed before section 4.1, covering at least: viscosity, stress memory, staggered momentum, hash/BLAKE2b, Merkle tree, hardware admission profile, CI, HPP/FHP, QRG6, QPU, floating point, bit for bit, Schwinger model.
2. Rewrites of the 10 quoted sentences (Gemini's suggestions are a starting point; fix any inaccuracy in them, e.g. check "two failed" against the run notes).
3. Deduplicate repeated caveats in sections 1-4: list each caveat you merge and where it now lives.
4. Appendix F Q2 plain-language rewrite of the four-point / stress-projection sentence; Q3 one sentence on why a VERIFIED hardware label is worth having now.
5. Add a "Changes in v1.0.11" paragraph and bump the header line.

## Deliverable
A unified diff against docs/WHITEPAPER.md at COMMIT (git diff format, applies with git apply), pasted in the chat in one fenced block with a FILE: handoff/patches/WP_v1.0.11.patch line, plus its SHA-256. Then a table: every changed sentence, old -> new, and the run note or file:line that supports any number it contains. Do not touch sections 5 onward except cross-references. Paste everything in the chat (no Drive, no zip).
