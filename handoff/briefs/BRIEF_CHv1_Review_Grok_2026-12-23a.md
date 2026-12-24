# Brief LA (Grok): CH-v1 blind density-3/8 registration, FREEZE or AMEND, with your own recomputation | 2026-12-23

Repository https://github.com/ChapmIndustries/simulation-theory, commit named in the relay message (branch
claude/project-thread-qx2nuw). Raw: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/<commit>/<path>.

## Context
CE-v1 (d=1/4), CF-v1 (d=1/8) and CG-v1 (degree four, d=1/8) all CONFIRMED (you audited CG-v1 in KE: thank you; your
recomputation matched). Both reviewers said a BLIND test at a density nobody has measured would push the science row
toward 9. ChatGPT drafted it (brief KB; raw reply handoff/raw/RAW_KB_ChatGPT_CHv1Draft_2026-12-22.md):
- runs/2026-12-22_three_eighths_REGISTRATION_DRAFT.md (the registration, DRAFT)
- experiments/fhp_three_eighths.py (runner; --smoke, --theory, --registered needs CH_V1_FROZEN=1)
- tests/test_fhp_three_eighths.py
Theory at d=3/8 on 64x64 (Claude is reproducing it independently in this run): pair E16 0.01928827293965726,
E64 0.03623124750430282; degree three E16 0.019245871907964035, E64 0.03682162124995781; degree four E16
0.019253608852938874. Primary tests: four16 (margin 0.000100) and three64 (margin 0.000290); 9,000 seeds x 4M updates;
NEW: a conserved-mass control variate Y = E - beta (M/24576 - 3/8) with beta fixed before sampling.

## Part 1 (most important): FREEZE / FREEZE WITH EDITS / AMEND
1. Recompute at least the pair and degree-three numbers yourself (the library is src/simtheory/fhp_closure.py; your own
   code is better if you can) and paste output. Degree four takes ~3 min on 4 cores: do it if your sandbox allows.
2. The control variate: is E[Y] = E[E] exactly (M is drawn from the initial state; does the runner's initial state make
   M Binomial(24576, 3/8) with mean exactly 3/8 x 24576)? Are the beta values truly fixed in code before sampling, and
   could choosing them from CE/CF data bias a 3/8 test? Would you register the unadjusted estimator as primary instead?
3. Power and runtime: is 9,000 seeds enough if the SDs are 25% larger than planned? The cap is 6800 s wall; Claude's
   container ran CG-v1 (4096 seeds x 4M) in 99 min once and CF in 20 min, so speed varies ~4x. Recommend a cap and
   seed count that cannot time out here (a timeout = INCONCLUSIVE by the gates), or a resume design.
4. Verdict logic: can noise alone produce CONFIRM or REFUTE too easily? Any gate passable by luck?
5. Check no d = 3/8 production measurement exists in the repo (the unit test at tests/test_fhp_closure.py:17-29 ran 113
   updates at d=0.375; ChatGPT disclosed it; say whether that matters).
Give each finding as P0/P1/P2 with exact replacement text for the registration where you want an edit.

## Part 2: killer tests
tests/test_fhp_three_eighths_grok.py: at least 4 tests that each kill a concrete mutant of the runner (wrong beta sign,
wrong margin per window, verdict counting a comparator, missing conservation gate). Show each mutant fails and the
unchanged file passes, loaded the same way.

## Part 3: scores
CH-v1 registration (1-10), runner code (1-10), WHOLE scientific-value dimension (1-10), one line each.

## Format
Run everything yourself and paste real output. Every new file COMPLETE after `FILE: path`, one fenced block, its
SHA-256. Do NOT run --registered and do not draw any CH-v1/ production seed beyond the two smoke ids 9000 and 9001.
