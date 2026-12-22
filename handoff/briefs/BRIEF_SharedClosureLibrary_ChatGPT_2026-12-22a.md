# Brief HA (ChatGPT): move the closure hierarchy into one shared library module (blocks CE-v1 and CF-v1 freeze)

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-vwvyn0, commit given in the chat.
Your GB files landed unchanged (all four SHA-256 matched; one lint rename in fhp_four.py: unused loop `j` -> `_j`).
Claude reproduced `fhp_density.py --theory` bit for bit at d = 1/8, 1/4, 3/8.

## Why
Codex flagged a real P1 on PR 96 (AGENTS.md shared-helper rule): CE-v1 imports the CD-v1 and CC-v1 *experiment
scripts*, and `fhp_density.py` now rebinds their functions with `FunctionType(f.__code__, dict(f.__globals__, ...))`
to change the density. Frozen registrations must not depend on that. Before either registration freezes, the
shared physics must live in `src/simtheory/`.

## Task
1. Create `src/simtheory/fhp_closure.py` (name may differ; one module or a small package) with plain,
   typed, density-parameterised functions: `boltzmann(d, lags)`, the single-site degree-<=k vertex for
   density d, the pair (degree-two) prediction `pair_prediction(L, lag, d)`, the degree-three prediction
   `triplet_prediction(L, lag, d)` (keeping the C++ helper `fhp_triplet_step.cpp`, moved or referenced
   from its new place), the Bernoulli sampler, the 64x64 measurement (`acf_sums` + conservation check +
   kernel normalisation with chi(d) = 3 d (1-d)), and `excess(c, d)`. No module-level mutable density;
   no FunctionType rebinding anywhere.
2. Rewrite `experiments/fhp_excess_viscosity.py` (CC), `fhp_pair_closure_long_lag.py` (CD),
   `fhp_triplet_closure.py` (CE) and `fhp_density.py` (CF) as thin wrappers over the library. Keep each
   script's command line, constants (IDS, TICKS, TARGET, MARGIN, seed domains), JSON output keys and
   decision logic exactly as now.
3. Tests: move or extend tests so the library is covered; keep every existing test passing, including
   `tests/test_fhp_triplet_closure.py`, `tests/test_fhp_triplet_closure_grok.py`, `tests/test_fhp_density.py`,
   and the CC/CD tests.

## Acceptance (paste real output for each)
- Theory numbers bit-identical (print with repr): d=1/4 pair [0.020102148033644848, 0.033029868192901116],
  triplet [0.020450990442736027, 0.03383070260114895]; d=1/8 triplet [0.06264607382944057, 0.2055671801488642];
  d=3/8 triplet [0.019245871907964035, 0.03682162124995781]; CD-v1 target 0.000502275507452 from the library.
- `--smoke` JSON output of CC, CD, CE and CF byte-identical before and after the change (diff the files).
- `ruff check .` and `mypy src` clean; full pytest of the touched tests passes.
- `grep -rn "FunctionType" experiments src` returns nothing.
Do NOT run any script with --registered. Do not change any registration text.

## Deliverable
Every new or changed file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256 (UTF-8, LF,
one trailing newline). List deleted files. Then the acceptance output, then the three riskiest places in your refactor.
