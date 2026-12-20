# Brief BP (ChatGPT): White paper v1.0.14, newcomer clarity patch

Goal: raise the White paper score from 7.5 to 9. Grok (number check) scored
v1.0.13 a 9: every number matches the run notes. Gemini's fresh newcomer read
scored it 7.5 (clarity 7, would keep reading 7, honesty 9.5): it "feels half-way
between a crisp science explainer and an internal AI-team audit log". Fix the
presentation without changing any result.

Inputs (at commit COMMIT, raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/...):
- docs/WHITEPAPER.md (v1.0.13, 2153 lines)
- handoff/briefs/REVIEW_NewcomerTest_WP_v1.0.13_Gemini_2026-12-20.txt (15
  stumbles in reading order, each with a quote and a concrete rewrite)

Deliverable: ONE unified diff (git format, a/docs/WHITEPAPER.md b/docs/WHITEPAPER.md)
against v1.0.13 that `git apply --check` accepts, pasted as `FILE: wp_v1.0.14.patch`
in one fenced block with the SHA-256 of the patched file (UTF-8, LF, one trailing
newline). Requirements:
1. Apply all 15 of Gemini's rewrites (or a plainer, equally accurate version).
   Where Gemini's rewrite changes a fact (check each against the text and the
   run notes it cites), keep the fact and fix only the wording; list those cases.
2. Main text (sections 1 to 11) must not use internal version tags or codenames
   (QRG6, v7, chain 5, contract v0.6, BM, PR numbers) except in one clearly
   marked "Project history" box or the appendices. Replace each with a plain
   description; move the glossary entries for QRG6 and "hardware admission
   profile" to the appendix where they are used.
3. Section 6.2's dense table: replace the sparse-test cell with a two-sentence
   plain explanation (Gemini item 11) and move the full numbers to Appendix B.
4. Sections 10 and 11: rewrite as a plain "What is still open" list of at most
   eight items, each one sentence a newcomer can follow (Gemini item 15).
5. Add a 150-word "The idea in one minute" box at the very top, before "How to
   read this", and replace "Markdown file in the repository" language there
   (Gemini item 1).
6. Header: v1.0.14, 2026-12-20; add an Appendix D entry listing the changes.
7. Add one sentence to the dirty-set / incremental-root passage noting that a
   registered test of contract-reported changed cells
   (runs/2026-12-20_dirty_set_REGISTRATION.md) is pending; do not state a result.
Also give a table: Gemini item -> line range changed.

Acceptance: `git apply --check` passes at COMMIT; every number in the patched
file already appears in v1.0.13 or a cited run note; Claude will grep the main
text for the banned codenames.

Do not: change any number or claim; delete failed results; save to Drive.
