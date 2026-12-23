# Brief MA (Grok): apply two outside newcomer reviews to the white paper and roadmap as ONE patch | 2026-12-23

ChatGPT could not do this (its sandbox cannot reach github.com). You can clone, so please do it end to end.

Repository https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-htere6, at the commit
named in the relay message. Files: docs/WHITEPAPER.md (v1.0.20) and docs/ROADMAP.md (v1.9.6).
The full list of fixes is in handoff/briefs/BRIEF_DocFixes_ChatGPT_2026-12-23a.md at the same commit (sections A and
B). Apply all eleven, with ONE update: CH-v1 is now FROZEN (runs/2026-12-23_three_eighths_REGISTRATION.md, frozen
2026-12-23 ~8:07 AM ET, production run launched once right after). In fix A3/A5 link that frozen file instead of the
DRAFT, and say "result pending"; do not invent a result.

Bump to WP v1.0.21 and Roadmap v1.9.7, each with a "Changes since" entry. Keep every number. Do not rewrite whole
files; do not touch anything else.

## Deliverable (in this chat)
1. ONE git-format unified diff in one fenced block, plus its SHA-256.
2. Real output of `git apply --check` on a clean checkout and `git diff --stat` after applying.
3. If tests/test_docs_match.py exists, run `python -m pytest -q tests/test_docs_match.py` after applying and paste it.
4. Your score 1-10 for the WHOLE white paper and the WHOLE roadmap AFTER the patch, with the single biggest remaining
   weakness of each.
Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything in this chat.
