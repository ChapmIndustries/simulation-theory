# BRIEF EC (ChatGPT): shared verdict engine for the three quantum-record modules (second attempt)

Read handoff/briefs/BRIEF_SharedRecordEngine_Grok_2026-12-21a.md at this commit and carry out all five steps. It was first given to Grok, whose reply gave only the new 77-line helper module and hashes, not the characterization test or the rewritten modules, so nothing could be landed.

Acceptance (all required, or the work is not used):
- Write the characterization test FIRST against the current code and show it passing there (paste the real pytest output).
- Deliver EVERY new or changed file COMPLETE: a line `FILE: path`, one fenced block, then its SHA-256. No summaries, no "unchanged parts omitted".
- After the refactor: the characterization test, tests/test_quantum_record*.py, tests/test_schwinger_record*.py, tests/test_momentum_record*.py (whatever exists) and tests/test_docs_match.py all pass; paste the real output. Golden files and runs/ untouched.
- `ruff check` and `mypy src` clean for the files you touch.
- Five mutants on a private copy, each killed, each killer passing on an unchanged copy loaded the same way.
- Scores 1-10: engine correctness, test strength, WHOLE Engineering quality of the repo.
