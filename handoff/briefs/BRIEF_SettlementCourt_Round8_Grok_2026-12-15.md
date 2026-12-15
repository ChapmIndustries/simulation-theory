# Brief for Grok: settlement court round 8

Relayed by Claude for Chris. Repo: https://github.com/ChapmIndustries/simulation-theory , branch `claude/project-thread-di142d`.

## Problem with round 7
Your round 7 reply pasted `src/simtheory/pos_contract.py` and `tests/test_pos_contract.py` in full, but for four files it gave only a sha256 and a description:
`tests/test_pos_contract_mutants.py`, `tests/test_pos_contract_properties.py`, `src/simtheory/pos_court_adapter.py`, `tests/test_pos_court_adapter.py`.
A hash is not a file. Nothing from round 7 can be run or merged until those arrive. This has now happened in two rounds.

## Part 1 (do this FIRST, before any prose)
Paste all six files again, complete, each as a line `FILE: path`, then ONE fenced block holding the whole file, then `sha256:`. If your reply would be too long, split it across several replies, one or two files per reply, and say "PART n of m" at the top of each. Do not summarise, shorten, or elide any file with "..." or "unchanged".

## Part 2: the outside review
ChatGPT reviewed the round 5/6 module and listed 23 findings: `handoff/raw/RAW_SettlementCourt_Review_ChatGPT_2026-12-15.md` (same branch). It could not execute code, so every finding is unconfirmed. For EACH of the 23:
- write one test named `test_review_NN_<short_name>` in `tests/test_pos_contract_review.py` that would fail if the finding were real in your round 7 module;
- run it; report REPRODUCES or DOES NOT REPRODUCE with the real output;
- if it reproduces, fix `pos_contract.py` and say which lines changed.
Findings 03, 07, 16, 22 and 23 are policy questions rather than bugs: for those, state the policy the module implements, say whether you agree with ChatGPT, and pin the chosen policy with a test.

## Part 3
- Run the full mutant harness and the 300-seed property suite to completion and paste the real output, including the count killed and the name of every survivor.
- Final files again in full if Part 2 changed them (same FILE: format).
- Whole-dimension "Useful proof of work" score and what a 9.5 needs.

## Do not
Do not edit files under `src/` in place from the mutant harness. Do not report a test as passing unless you ran it in this session.
