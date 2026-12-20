# Brief BG (ChatGPT): roadmap v1.6 | 2026-12-20a

Goal: raise the roadmap from 7 to 9. Two outside reads of v1.5: Gemini FRESH newcomer WHOLE 7
(clarity 6, honesty 9, keep reading 6, convincing 7); Grok WHOLE 8 (no P0; P1 "510 validation cases
still open" phrasing is loose: the 510-case file exists and Python/C/Go pass, only the browser/JS
verify path is open; P2 lesson count, already fixed at COMMIT to "Nine lessons").

Inputs, all at COMMIT:
- docs/ROADMAP.md (v1.5) and docs/ROADMAP_EVIDENCE.md
- handoff/briefs/REVIEW_NewcomerTest_Roadmap_v1.5_Gemini_2026-12-19.txt: 12 stumbles with rewrites,
  a checkability verdict per dated-plan row (rows 2026-12-23, 2027-01-10 and 2027-01-12 are not
  checkable as written; Gemini proposes rewrites), terms used before definition, verdict.
- The two pilots due 2026-12-22 (Q2) and 2026-12-23 (Q4) were registered on 2026-12-20:
  runs/2026-12-20_fhp_residual_stress_REGISTRATION.md, runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md.
  State each row's pass rule in one plain sentence from those files. If runs/*_pilot.json exist at
  COMMIT, record their status; otherwise "registered, not yet run".

Deliverable: COMPLETE new docs/ROADMAP.md (v1.6, 2026-12-20, with "Changes since v1.5") and, only if
it changes, COMPLETE docs/ROADMAP_EVIDENCE.md. Each in one fenced block after a `FILE: path` line,
with SHA-256. Requirements: every dated-plan row has a pass/fail rule a newcomer can check from the
page itself (inline thresholds, not "see spec"); define every term Gemini listed at first use or in a
short glossary (state root, moving observer, measurement supplier, paired simulations, Reader role,
exit 0, durable register, authenticated pulses, preregistered bounds, Schwinger model, 16 outcome
counts, and the rest); anchor "extra cost in physics steps" with a comparison; keep the one-minute
summary under 200 words; keep every number and link that v1.5 has (move, do not drop).

Acceptance: python -m pytest -q tests/test_docs_match.py passes with your files in place; every
relative link resolves at COMMIT; no number changes. Do not edit other files, do not save to Drive,
do not invent results. Then give self-scores, marked as self-scores.
