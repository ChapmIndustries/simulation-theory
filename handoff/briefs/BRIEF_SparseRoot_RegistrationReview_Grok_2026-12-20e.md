# Brief CA (Grok): registration review of the sparse-index state root, plus attack tests

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-rovmqw (PR 91). Use the commit named in the chat message.

Files: `src/simtheory/incremental_root.py` (new `update_indices`), `experiments/_root_v1.py` (frozen v1 baseline), `experiments/sparse_root_bench.py`, `tests/test_sparse_root.py`, `runs/2026-12-20_sparse_root_REGISTRATION_DRAFT.md`. Context: `runs/2026-12-20_dirty_set.md` (dirty-set registered run: correctness PASS, speed FAIL) and your own PR 87 punch list.

Do all of this, running code yourself (clone, `pip install -e .`, `PYTHONPATH=src python -m pytest -q tests/test_sparse_root.py tests/test_incremental_root*.py tests/test_dirty_set.py`, and `python experiments/sparse_root_bench.py --smoke`). Do NOT run `--registered`.

1. Correctness review of `update_indices` and `_parents` line by line (odd-length levels, the promoted tail, 1x1 and 1xN grids, empty change list, interrupted update). P0/P1/P2 with file:line.
2. At least 6 new mutation tests in `tests/test_sparse_root_grok.py`. For EACH: name the mutant, show it applied to a copy loaded exactly as `load_copy` does, show the test fails on the mutant AND passes on an unchanged copy loaded the same way. A mutant that equals the original (no-op) does not count.
3. Registration: list every sentence where two honest implementers could run a different benchmark or reach a different verdict; propose exact rewrites. Is the [1.01, 1.15] prediction range and the 5% dense ceiling sensible given the dirty-set result? Is the benchmark fair (same work inside both timers, warm trees, alternating order)?
4. Verdict: FREEZE AS IS / FREEZE WITH THESE EDITS / DO NOT FREEZE. Scores 1-10: code correctness, test strength, registration clarity, WHOLE Engineering quality, WHOLE Local rendering.

Deliverable in this chat: every new file as `FILE: path` then one fenced block, with SHA-256 of each file (UTF-8, LF, one trailing newline). You cannot write to Drive or GitHub; Claude saves your reply.
