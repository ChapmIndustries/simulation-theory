# Brief BC (Grok): review pull request 84 and score roadmap and education

Clone https://github.com/ChapmIndustries/simulation-theory at commit 99d7303 (branch claude/project-thread-dhuum8, PR 84). Run with Python 3.11+.

1. **Quiz fact check** (viewer/quiz_v0.1.json, lesson 9 of viewer/explorer.html). For each of the 24 questions: is the marked answer supported by docs/WHITEPAPER.md (quote the line), is any distractor also true, does the explanation keep the paper's numbers and caveats? Table: Q, verdict (OK / fix), the fix in one line.
2. **Tests**: run python -m pytest -q tests/test_explorer_quiz.py tests/test_ibm_readonly_attacks_grok.py tests/test_docs_match.py and paste the output. Write at least 6 more attack tests for the quiz page or data (a mutated answer key, a duplicate option, unescaped HTML in a question, a restart that keeps the score...) and say which ones the current tests catch; for each survivor show the mutant differs from the control.
3. **Roadmap v1.5** (docs/ROADMAP.md, docs/ROADMAP_EVIDENCE.md): line-level findings (P0 to P3), check every number in the "Exit tests" and "What failed" tables against the run notes it links, and say whether the dated plan's exit tests are measurable as written.
4. **White paper v1.0.12** diff (git diff 4df834e 99d7303 -- docs/WHITEPAPER.md): any number changed or wrong?
5. Scores 1 to 10 with one line of evidence each: quiz correctness, WHOLE Educational value, WHOLE Roadmap, WHOLE White paper, WHOLE Engineering quality.

Deliver everything in this chat; full files with a FILE: path line and SHA-256 before each block. Do not claim a test passes unless you ran it.
