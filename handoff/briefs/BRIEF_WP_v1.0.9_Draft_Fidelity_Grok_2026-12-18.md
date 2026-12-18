# Brief: fidelity review of white paper sections 1-4 draft v1.0.9 — Grok, 2026-12-18

Repo: https://github.com/ChapmIndustries/simulation-theory at commit 8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2 (branch claude/project-thread-tgsjoa). Clone it.

Draft under review: `docs/drafts/WP_Sections1-4_v1.0.9_draft.md` (written by ChatGPT after fact-checking Gemini's
rewrite; ChatGPT's audit is in `handoff/raw/V_WP_FactCheck_ChatGPT_2026-12-18.md`). Current published text:
`docs/WHITEPAPER.md` (v1.0.8). It should replace sections 1-4 of the white paper if it is accurate.

## Task
1. Check EVERY factual claim in the draft (numbers, test counts, pass/fail statements, what is built vs proposed,
   hardware results, dates) against the repo: `docs/WHITEPAPER.md`, `docs/ROADMAP.md` (now v1.4.4),
   `docs/ROADMAP_EVIDENCE.md`, `runs/*.md`, and the code. Give a table: draft line number, claim, verdict
   (correct / wrong / overstated / unsupported), the repo file and line that settles it, corrected wording.
   Where the repo has moved on since v1.0.8 (Go checker now 30/30 rejects with 150 checks, QRG6 merged but
   synthetic-only, paired steering v7), say whether the draft should say so.
2. List anything important from v1.0.8 sections 1-4 that the draft dropped.
3. Run at least one claim yourself (e.g. `pytest -q -k lattice` or a named experiment script) and paste real output.
4. Scores 1-10 with one line each: accuracy, newcomer clarity, honesty, and the WHITE PAPER as a whole if the draft
   replaced sections 1-4.
5. Then deliver the corrected draft as ONE complete file after a `FILE: docs/drafts/WP_Sections1-4_v1.0.9_draft.md`
   line, applying your corrections only (no new claims).

Paste everything in this chat. Do not invent outputs you did not see; mark NOT RUN where so.
