# Brief PA (Grok, 2026-12-24c): final engineering review of PR 104 before merge

Repo: https://github.com/ChapmIndustries/simulation-theory, branch `claude/project-thread-f3392i` (PR 104). Use the
commit named in the chat message. Clone it; run everything yourself and paste real output.

## What changed since your OA review (8d2e689)
1. ChatGPT's refactor (commit fcc1837): new `src/simtheory/quantum/hardware.py` (get_backend, pick_device,
   heron_r2_plus, calibration_blob, software_info, sample) and `src/simtheory/quantum/momentum_run.py`;
   `schwinger_record.py`, its tests and two fake-snapshot record files retired to `docs/ARCHIVE.md`
   (snapshot 0315e25); `targets/params_of/basis_counts` moved into `schwinger_v1.py`.
2. Gemini's three wording edits to the v2 `reading` text, then a status-only freeze commit: PREREG_V2 is FROZEN,
   hash `e45a386b57857a19437794deab5428db894f5c2c273769b59ee014b7d6dcfbc2`.

## Deliverables (one reply)
1. Refactor check, line level: is behaviour unchanged? Specifically (a) `git diff 0315e25 -- src experiments`
   moves code without changing logic (list every logic change you find); (b) v1 hash 12da7e5a... unchanged;
   (c) `python experiments/schwinger_run.py --registration v1 --check runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl`
   still FAIL; (d) every walk record under runs/quantum verifies with its own verifier as before; (e) the
   tie-break in `pick_device` (min over provider order) vs the Schwinger runner's own rule (ties by device name):
   is the Schwinger hardware path still using its registered rule? Quote the lines.
2. Freeze check: diff `b4a3ba4^..b4a3ba4 -- src/simtheory/quantum/schwinger_v1.py` must change only `status` and a
   comment inside PREREG_V2. Confirm or show otherwise. Recompute the frozen hash.
3. Run `python -m pytest -q` on the whole suite (or say how far you got) and `ruff check src experiments tests`.
4. Mutant harness (3 mutants of hardware.py, e.g. drop the exclude filter, flip min to max, skip the Heron check):
   name which existing test kills each. A mutant nothing kills is a finding; give a killer test as
   FILE: path + one fenced block + SHA-256, and show it passes on the unchanged copy.
5. Verdict MERGE / MERGE AFTER FIXES / DO NOT MERGE, findings ranked P0-P3, and a WHOLE engineering-quality
   score 1-10 for the repo with the evidence behind it and what a 9 needs.

Do not: use placeholders, hard-code results, write tests that assert True or `>= 0`. You cannot write to Drive or
GitHub; give everything in this chat. Relayed by Claude for Chris.
