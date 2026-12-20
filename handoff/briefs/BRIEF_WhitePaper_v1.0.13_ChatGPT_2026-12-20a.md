# Brief BF (ChatGPT): white paper v1.0.13 patch | 2026-12-20a

Goal: raise the white paper from 7.5 to 9 for a first-time reader. Gemini's FRESH newcomer read of
v1.0.12 gave WHOLE 7.5 (clarity 7, honesty 10, keep reading 7, convincing 8); Grok's number check gave
WHOLE 9. The gap is readability after Section 4, not facts. Fix every finding without losing a number
or a caveat.

Inputs, all at COMMIT (given in the chat message):
- docs/WHITEPAPER.md (v1.0.12)
- handoff/briefs/REVIEW_NewcomerTest_WP_v1.0.12_Gemini_2026-12-19.txt: 15 stumbles with rewrites,
  terms used before definition, 5 groups of numbers that look inconsistent, verdict.
- Gemini's verdict asks for: one light pass on Sections 5 to 9.5 in the plain style of Sections 1 to 4;
  move PR numbers and raw formula derivations to appendices; make every "contract v0.5" vs "v0.6"
  reference consistent (Section "Open limits of design B" and 9.5 Q4 still say v0.5); put a one-clause
  anchor next to every credit or percentage figure (what box, which run, compared with what).
- For each of the 5 "inconsistent numbers" groups, tie each figure to its measurement in the same
  sentence (e.g. "0.692, 4.0% above, first wavelength; 0.704, 5.9% above, longest"), and label trial
  counts and catch rates with their run and region size.
- New since v1.0.12 (fold into the status lines, nothing more): two pilots were registered on
  2026-12-20 BEFORE running: runs/2026-12-20_fhp_residual_stress_REGISTRATION.md and
  runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md. If those runs/*_pilot.json files exist
  at COMMIT, report their status lines exactly; if not, say "registered, not yet run".

Deliverable: ONE unified diff against docs/WHITEPAPER.md at COMMIT that `git apply` accepts, in one
fenced block after a line `FILE: handoff/patches/WP_v1.0.13.diff`, plus its SHA-256 (say whether
with or without trailing newline). Bump the header to v1.0.13 (2026-12-20) and add a "Changes since
v1.0.12" entry. If the diff would exceed what you can emit in one block, split it into
WP_v1.0.13_part1.diff and part2.diff that apply in order, each with its SHA-256.

Acceptance: `git apply --check` passes at COMMIT; python -m pytest -q tests/test_docs_match.py
passes; no existing number changes; every moved PR number still appears in an appendix. Do not edit
any other file, do not save to Drive, do not invent results. Then give self-scores (clarity,
honesty, numbers, WHOLE), marked as self-scores (they do not count).
