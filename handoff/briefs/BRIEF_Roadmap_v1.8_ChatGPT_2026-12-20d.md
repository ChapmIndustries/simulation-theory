# Brief BV (ChatGPT): Roadmap v1.8, newcomer clarity rewrite

Goal: raise the Roadmap score from 7.5 to 9. Grok scored v1.7 accuracy 10 and
WHOLE 9 (scoring appendix word-for-word identical to v1.6, every number and link
checked). Gemini's FRESH newcomer read scored v1.7 WHOLE 7.5 (clarity 7, keep
reading 7, convincing 8, honesty 9): strong first two pages, but the four-week
tables and appendix slide back into internal shorthand.

Inputs (at commit COMMIT, raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/...):
- docs/ROADMAP.md (v1.7), docs/ROADMAP_EVIDENCE.md
- handoff/briefs/REVIEW_NewcomerTest_Roadmap_v1.7_Gemini_2026-12-20.txt (12
  stumbles, a yes/partly/no checkability verdict per dated row, undefined terms)
- runs/2026-12-20_q2_followup_REGISTRATION_DRAFT.md (new: the Q2 follow-up plan,
  still a DRAFT; its design pilot result is in runs/2026-12-20_q2_followup_pilot.md)

Deliverable: the COMPLETE new docs/ROADMAP.md as `FILE: docs/ROADMAP.md` in one
fenced block, plus SHA-256 (UTF-8, LF, one trailing newline). Requirements:
1. Apply all 12 rewrites (or plainer equally accurate ones); keep every fact.
2. Gemini's five verdict items: a short "Words you will meet" box BEFORE the
   tables defining Q2, Q4, sparse world, dirty set, IBM Kingston and Fez (and any
   other term on Gemini's list); split the 2027-01-12, 01-14 and 01-17 rows into
   one-line pass/fail bullets; one sentence on the 2D -> 3D step and why copied
   answers are a cheating risk; gloss or replace hashing, commit, CI, row-major,
   0.5625; one line in "Four weeks" saying Claude, ChatGPT, Grok and Gemini are
   AI assistants working for Chris, who approves merges and spending.
3. Every dated row a newcomer marked "partly" or "no" gets a rewrite that names
   the file a reader can open and the exact pass condition.
4. Update the past rows honestly: the dirty-set row (registered 2026-12-20,
   correctness PASS, speed FAIL: we keep scanning) and add a row for the Q2
   follow-up: design pilot done 2026-12-20, registration frozen only after two
   reviewer reads, main run only if the pilot projects the target precision
   within one hour (read the pilot note for the verdict; do not invent one).
5. The "Appendix: exact scoring rules" must stay WORD-FOR-WORD identical to v1.7
   (Grok will diff it). Header v1.8, 2026-12-20; changes list at the end.

Acceptance: Claude diffs the appendix against v1.7 (must be identical), checks
each number against the linked run notes, and checks every relative link resolves.

Do not: change any scoring rule or past result; invent dates for work not in the
plan; save to Drive.
