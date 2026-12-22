# Brief HB (Grok): independent review of GB (degree four, second density) and the CF-v1 registration DRAFT

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-vwvyn0, commit given in the chat.
Read: runs/2026-12-22_closure_second_density_REGISTRATION_DRAFT.md, runs/2026-12-22_degree_four_and_second_density.md,
experiments/fhp_density.py, experiments/fhp_four.py, tests/test_fhp_density.py, and the raw ChatGPT reply
handoff/raw/RAW_GB_ChatGPT_2026-12-22.md. Your CE-v1 review (FREEZE, killers) landed in the same commit.
Do NOT run --registered for any script.

## Part 1. Independent recomputation at density 1/8 (most important)
With your OWN code (not fhp_triplet_step.cpp, not fa.vertex/fa.prediction), build the degree<=3 projected
fair-collision vertex at d = 1/8 and compute c2(t) and c3(t), t = 0..64, on L = 4, 6, 8 (16 if your sandbox
allows). Compare with `fhp_density.model(0.125).pair(L, 64)` and `.prediction(L, 64)` at every lag (max abs diff).
Check the Boltzmann eigenvalue 1 - 3 d (1-d)^3 = 3067/4096 and nu_B = 0.870140913508260.
Check the measurement normalisation: kernels scaled by CHI/(3 d (1-d)) with CHI = 9/16 gives c(0) = 1/4 at d = 1/8.

## Part 2. CF-v1 registration review (FREEZE / AMEND / REJECT)
Line-level P0..P3: single question; targets 0.062646073829441 and 0.205567180148864; margins 0.0025 and 0.0075
(each under half the triplet-minus-pair gap); decision rule; gates; seed domain CF-v1/ unused (run
`git grep -anF 'CF-v1/'` and paste the output); sampling, compute cap, INCONCLUSIVE path; any choice after data.
Check the --registered code path against every rule sentence. Exact rewrites for every AMEND item.

## Part 3. GB code review
Review fhp_four.py and fhp_density.py for correctness (two-site projection at contact, reflection sign,
density normalisation; ChatGPT lists these as its own riskiest steps). Note any place where `fhp_density.py`
silently keeps a quarter-density constant.

## Part 4. Killer tests
ONE complete file tests/test_fhp_density_grok.py (pytest tmp_path, no /tmp): at least three killers, including
the CHI normalisation mutant (quarter-density constant at d = 1/8) and a wrong-density vertex. Each must pass on an
unchanged copy loaded the same way. Run it and paste output.

## Deliverable
Every new file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256. Paste real command output.
Scores 1-10: CF-v1 registration; GB code; WHOLE scientific value of the project.
