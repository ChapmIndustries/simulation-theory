# Brief BU (ChatGPT): White paper v1.0.15, newcomer clarity patch plus two diagrams

Goal: raise the White paper score from 7.5 to 9. Grok (number check) scored
v1.0.14 a 9 and found no changed facts. Gemini's FRESH newcomer read scored it
7.5 again (clarity 7, would keep reading 7, convincing 8, honesty 9.5): the
one-minute box and Section 1 now work, but the middle still drops unglossed
jargon, version/PR references and dense audit-economics and quantum patch notes.

Inputs (at commit COMMIT, raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/...):
- docs/WHITEPAPER.md (v1.0.14)
- handoff/briefs/REVIEW_NewcomerTest_WP_v1.0.14_Gemini_2026-12-20.txt (15
  stumbles in reading order with quotes and rewrites; undefined-term list; verdict)
- handoff/briefs/REVIEW_PR87_Grok_2026-12-20.md (one wording fix, item P1)

Deliverables, each as `FILE: path` then one fenced block, with SHA-256 of each
resulting file (UTF-8, LF, one trailing newline):
1. `wp_v1.0.15.patch`: ONE unified diff (a/docs/WHITEPAPER.md b/docs/WHITEPAPER.md)
   against v1.0.14 that `git apply --check` accepts. Requirements:
   a. Apply all 15 of Gemini's rewrites (or a plainer equally accurate version);
      check each against the text and cited run notes; where a rewrite would
      change a fact keep the fact, and list those cases.
   b. Gemini's five verdict items: move the "why quantum?" answer from Appendix F
      question 3 into Section 4.3; introduce worker / auditor / source in one line
      before the Section 6.2 table; gloss "±", "p = 0.003", Planck energy and
      "128-byte boundaries" at first main-text use; move every remaining PR
      number, runs/ path and contract version out of sections 1 to 11 into the
      appendices (a plain description in the main text).
   c. Define every term in Gemini's "used before defined" list at or before
      first use (one plain clause each), or remove it from the main text.
   d. Grok P1: the dirty-set sentence "comparing two 256 by 256 grids takes only
      about 5 microseconds" -> "takes only a few microseconds or less (it depends
      on the computer)". Same change nowhere else needed.
   e. Insert the two figures below with one-sentence captions: Box vs Cone in
      Section 3 (where local rendering is explained), the FHP two-step tick in
      Section 2 (where the lattice gas is explained), as `![caption](figures/NAME.svg)`.
   f. Header v1.0.15, 2026-12-20; Appendix D entry listing the changes.
2. `docs/figures/box_vs_cone.svg`: hand-written SVG (no scripts, no external
   fonts or images, under 8 kB, readable at 600 px wide): left panel "Box mode"
   computes the whole grid every tick; right panel "Cone mode" computes only the
   cells inside the observer's past light cone, shrinking one cell per tick going
   back in time. Label the observer, time arrow, and "cells computed".
3. `docs/figures/fhp_tick.svg`: same rules: one hexagonal cell with up to six
   particles; step 1 "collide" (head-on pair rotates by 60 degrees, mass and
   momentum unchanged), step 2 "stream" (each particle moves to the neighbouring
   cell in its direction). Use the white paper's own words for the two steps.
Also give a table: Gemini item -> line range changed.

Acceptance: `git apply --check` passes at COMMIT; every number in the patched
file already appears in v1.0.14 or a cited run note; Claude greps sections 1-11
for "PR ", "runs/", "v0.", "QRG"; both SVGs parse as XML and have no <script>.

Do not: change any number or claim; delete failed results; save to Drive; write
the whole white paper out (diff only).
