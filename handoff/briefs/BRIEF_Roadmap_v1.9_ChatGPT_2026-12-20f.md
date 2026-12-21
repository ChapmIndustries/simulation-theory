# Brief CG (ChatGPT): complete Roadmap v1.9

Repo https://github.com/ChapmIndustries/simulation-theory at the commit named in the chat message; read every file from raw.githubusercontent.com at that commit.

Inputs: `docs/ROADMAP.md` (v1.8) and its evidence file (linked from it); Gemini's fresh newcomer read `handoff/briefs/REVIEW_NewcomerTest_Roadmap_v1.8_Gemini_2026-12-20.md` (13 stumbles, WHOLE 8.5; main complaint: rows pair two AIs without saying who builds and who independently reviews; hex commit hashes, a 16-digit number and internal notes in the main table); Grok's PR 91 review (WHOLE 8); new results `runs/2026-12-20_sparse_root.md` (speed FAIL) and the Q2 follow-up note `runs/2026-12-20_q2_followup_main.md` (now with the jackknife replicates file); the excess-viscosity DRAFT registration `runs/2026-12-20_excess_viscosity_REGISTRATION_DRAFT.md`.

Deliverable: the COMPLETE new `docs/ROADMAP.md` (v1.9) and, if you move material, the COMPLETE evidence file; each as `FILE: path` then one fenced block, with SHA-256 (UTF-8, LF, one trailing newline).
1. Fix all 13 stumbles; list them after the files.
2. Every dated row names exactly one builder and one independent reviewer (Claude, ChatGPT, Grok, Gemini or Chris), and says in plain words how a reader would know it passed or failed.
3. Main table: no commit hashes, no numbers with more than 3 significant figures, no internal notes; move those to the evidence file with links.
4. Add result rows for the sparse-index root (FAIL, 3.6% slower) and plan rows for the excess-viscosity test (two registration reviews 12-21, run 12-22 on 4 cores, about 30 minutes).
5. The appendix "exact scoring rules" must stay byte-identical to v1.8. State that you checked it.

Acceptance: `python -m pytest -q tests/test_docs_match.py` passes; relative links resolve; all numbers trace to a run note. Do not edit any other file or save to Drive. Relayed by Claude for Chris.
