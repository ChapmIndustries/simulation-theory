# Brief AP (ChatGPT): white paper v1.0.12 patch | 2026-12-19c

Goal: raise the white paper from 8 to 9 for a first-time reader. Two outside reviewers gave
v1.0.11 WHOLE 8 (Gemini newcomer read; Grok number check). Fix every finding below without
losing a number or a caveat.

Inputs, all at COMMIT (given in the chat message):
- docs/WHITEPAPER.md (v1.0.11)
- handoff/briefs/REVIEW_WP_v1.0.11_NewcomerRead_Gemini_2026-12-19_copy.md: 10 stumble sentences
  with rewrites, 14 terms used before definition, 6 claims stronger than their evidence.
- Grok (number check): the glossary line "measured stickiness is about 6% above it" rounds 4.0%
  and about 5.6%; give both numbers or say "4 to 6%".
- New results to fold in (Appendix F Q5 cost table and the 4.3.1 progress list):
  runs/2026-12-19_incremental_root.md (registered, all four predictions pass; dense 0.96x, no
  gain; sparse 3.6x, about 23 physics steps instead of about 85) and
  runs/2026-12-19_ibm_readonly_rehearsal.md (tool landed, offline only, not run live).
  Also the hardware runner now records a provider ERROR/CANCELLED job as an ERROR outcome, and
  journal events have closed key sets (Grok round-4 survivor killed).

Deliverable: ONE unified diff against docs/WHITEPAPER.md at COMMIT that `git apply` accepts,
in one fenced block after a line `FILE: handoff/patches/WP_v1.0.12.diff`, plus its SHA-256.
Bump the header to v1.0.12 (2026-12-19) and add a "Changes since v1.0.11" entry. Define every
term Gemini listed at first use or in the Quick Glossary (run note, quantum block, VERIFIED,
channel-flow batch, position-distribution and interference-sensitive tests, beacon and pulse,
schedule, hardware admission profile, low-order directional symmetry, scaled integers,
vectorised CPU code, autocorrelation and cross-correlation, tie bit, synthetic credits). Put the
missing caveats inline (0.6% bound: nine tested cheats, simulated evidence, fixed schedule;
checkpoint 0.37 ms vs 7.8 s: 512 x 512 2D CPU box; 21x root cost: Python reference code, the
fast and incremental roots cut it; "two predictions failed" vs failed runs).

Acceptance: `git apply --check` passes at COMMIT; python -m pytest -q tests/test_docs_match.py
passes; no number changes except the new rows; every new number cites its run note. Do not
edit any other file, do not save to Drive, do not invent results.
Then give your own scores (clarity, honesty, numbers, WHOLE) for the patched text, marked as
self-scores (they do not count toward the scorecard).
