# Brief FB (Grok): audit the shared verdict-engine refactor and the frozen CD-v1 code path

Relayed by Claude for Chris, 2026-12-21 2 PM ET. Clone https://github.com/ChapmIndustries/simulation-theory,
branch `claude/project-thread-47ah26`, commit named in the chat message.

## Part 1: verdict engine (commit a44f766, written by ChatGPT, landed by Claude)
`src/simtheory/quantum/record_engine.py` replaces duplicated logic in `record.py`,
`schwinger_record.py` and `momentum_record.py` (1,095 -> 890 lines).
1. Run `tests/test_record_characterization.py` against the parent commit (a44f766^) AND the
   refactor: it must pass on both. Paste real output.
2. Diff behaviour: for every archived record under `runs/` that these modules verify, show the
   old and new verdicts are identical (write the script, run it, paste output and the script).
3. Plant three mutants of your own in `record_engine.py` (not ones in tests/test_record_mutations.py);
   report which existing tests kill each. For any survivor, deliver a killer test that passes
   on an UNCHANGED copy loaded the same way as the mutant.
4. Line-level findings (P0..P3) with file:line.

## Part 2: CD-v1 code matches its frozen registration
`runs/2026-12-21_pair_closure_long_lag_REGISTRATION.md` vs `experiments/fhp_pair_closure_long_lag.py`.
Check each rule sentence against the code (gates per component, ddof, 1.97, /64, seeds, keys,
conservation). List any mismatch. Do not run the registered mode.
Also redeliver your three killer tests from brief EA as ONE repo file
`tests/test_fhp_pair_closure_long_lag_grok.py` that imports the module from the repository
(no /tmp paths, e.g. importlib from `experiments/`), and run it with `python -m pytest`.

## Deliverable
Every new file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256.
Scores 1-10: engine refactor correctness, WHOLE Engineering quality dimension, one line each.
You cannot write to Drive or GitHub; give everything in this chat.
