# Brief: fact-check Gemini's rewrite of white paper sections 1 to 4 (ChatGPT, fresh chat), 2026-12-17 evening

Repo: https://github.com/ChapmIndustries/simulation-theory, branch `claude/project-thread-ccuh9v` (pin the commit
named in the chat message). (Resent: the earlier chat paused before answering.)

Inputs: `handoff/raw/RAW_WP_Sections1-4_Gemini_2026-12-17.md` (the rewrite) and the current white paper
`docs/WHITEPAPER.md` plus run notes under `runs/` and results under `experiments/golden/`.

Deliverable:
1. A table of every number, claim and file reference in the rewrite: claim, verdict (correct / wrong / unsupported
   by the repo), the file and line that settles it.
2. Corrected sections 1 to 4 as one complete Markdown file after `FILE: docs/drafts/WP_Sections1-4_v1.0.9_draft.md`,
   keeping Gemini's plain-language style for a newcomer, removing anything the repo does not support, and marking
   speculation as such. No new claims without a repo source.
3. Scores for the corrected text: accuracy, clarity for a newcomer, honesty, each 1 to 10.
Do not save to Google Drive; paste everything in the chat.
