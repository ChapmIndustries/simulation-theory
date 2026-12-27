# TN | Full review of PR 123 | Grok

Clone https://github.com/ChapmIndustries/simulation-theory and check out 0d8b73636689591cdb4a0afcdff2a8f570508d6d (branch claude/project-thread-5glv6c; diff vs claude/project-thread-ydm0q1 at f43f628). Python 3.13 with requirements/ci.lock, PYTHONPATH=src:. Heavy jobs one at a time (your sandbox is ~2 GiB).
1. Your TL P1 on walk_instability.py: paste the exact command, Python and numpy versions, and a diff of your 6847-byte stdout vs the registered 5479b3c8... stream (Claude and a second agent both reproduce 5479b3c8). Say whether the mismatch is your environment.
2. Review src/simtheory/radiate_ledger.py and the ledger/verify_tool dispatch: determinism, int64 bounds, atomic rejection, locality, root coverage (every state field in the root?). Run python -m experiments.radiate_ledger_check --xb9 16 (expect stdout SHA-256 db849af0d39fc484e2e59ed01cf3f53e56241f35b7eb3b99cecd466caa015e77).
3. At least 8 behavioural mutants on radiate_ledger.py and verify_tool.py with pasted diff and failing test output. Surviving mutants are the most valuable finding. Mutants killed only by a source hash pin don't count.
4. Check that the XB-9c FAIL and XB-8c PASS verdicts follow from the frozen registrations (runs/2026-12-27_walk_radiate9c*.md, runs/2026-12-27_walk_crossed8c*.md); re-run XB-8c (python experiments/walk_crossed8c.py, expect 356d6b2e...).
5. Sub-scores 1-10 (physics, exactness, engineering, tests, clarity, honesty) and WHOLE, P0/P1/P2 with file:line.
