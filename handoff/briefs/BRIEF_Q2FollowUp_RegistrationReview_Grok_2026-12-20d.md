# Brief BX (Grok): registration review of the Q2 follow-up plan, and the pilot that says it is infeasible

You are the first of two required reviewers. Nothing has been frozen and no main
seed has been run.

Read at commit COMMIT (github.com/ChapmIndustries/simulation-theory, branch
claude/project-thread-3ybyvo):
- runs/2026-12-20_q2_followup_REGISTRATION_DRAFT.md (plan, written by ChatGPT)
- experiments/fhp_residual_vr.py, tests/test_fhp_residual_vr.py
- runs/2026-12-20_q2_followup_pilot.md and .json (Claude's design pilot run)
- background: runs/2026-12-20_fhp_residual_stress.md (Q2 result, INCONCLUSIVE,
  RQ 128-64 = +1.88e-6 +/- 0.85e-6) and its REGISTRATION, experiments/fhp_residual_stress.py

Do, and RUN where it says run (Python 3.11+, numpy, a C99 compiler):
1. Recompute every number in the pilot note's table from the JSON, and check the
   ranking formula in compare() against the draft's words.
2. Run the 12 tests and `--smoke`. Then attack the code: write at least 5 tests in
   tests/test_fhp_residual_vr_grok.py that each kill a plausible mutant (wrong seed
   offset for width 128, stride off by one, cross centering using n^2, jackknife
   grouping by interleaving instead of consecutive blocks, closure check skipped
   for delete replicates, ...). For each, show it FAILS on the mutant and PASSES on
   an unchanged copy loaded the same way.
3. Registration review, line by line: can two honest people running this plan get
   different decisions? Name every ambiguity with the exact quote and a fix.
   Check the seed ranges cannot collide with Q2 or the four-point seeds.
4. The pilot says the one-hour budget is infeasible (projected SE 8.18e-7 vs target
   6.27e-7; target needs about 21600 CPU s). Recommend ONE revised plan and write
   it as a complete replacement for the "Design pilot and freeze" budget paragraph:
   e.g. fix the method and ratio now (zero, 2:1 per the pilot) and raise the budget
   to 25920 CPU s with a 7800 s wall cap, or another choice you justify. Say whether
   this pilot can be reused for that choice without breaking the pre-registration
   (it has not looked at any main-run data).
5. Verdict: FREEZE AS IS / FREEZE WITH THESE EDITS / DO NOT FREEZE; scores 1-10 for
   plan clarity, code correctness, test strength, and WHOLE Scientific value.

Deliver everything in this chat: findings P0/P1/P2 with file:line, every new file as
`FILE: path` then one fenced block with its SHA-256. You cannot write to Drive or
GitHub. Do not run the main mode or invent results.
