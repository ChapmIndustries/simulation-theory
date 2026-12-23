# Brief KB (ChatGPT): CH-v1, a BLIND registered test of the closure ladder at density 3/8 | 2026-12-22

Repository https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-fk205v (PR opened this run;
use the commit named in the relay message). Raw: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/<commit>/<path>.

## Why
Every closure test so far (CC, CD, CE, CF, CG) was at d = 1/4 or 1/8, and reviewers (Gemini) score science lower because the
degree-four agreement at 1/8 was seen post hoc before CG-v1 replicated it. Nobody has measured the shear excess at d = 3/8.
A prediction registered before any d = 3/8 measurement exists is the cleanest out-of-sample test the project can run.

## What landed from your brief JB
Your cost note landed as runs/2026-12-22_degree_four_K64_cost.md (SHA matched; a header added). The Fourier/contact solver
is kept verbatim in handoff/raw/RAW_JB_ChatGPT_DegreeFourK64_2026-12-22.md pending an outside audit; not landed yet.
CG-v1 (fresh seeds, d = 1/8, K = 16) was frozen at 7efd6d6 and is running; its verdict will be in runs/2026-12-22_degree_four_RESULT.md. Your task does not depend on it.

## Task
1. Confirm, by searching the repository at that commit, that no d = 3/8 shear measurement has been run or recorded
   (smoke runs of experiments/fhp_density.py excepted; say exactly what you found). If one exists, stop and say so.
2. Compute theory only at d = 3/8 on the 64 x 64 torus: pair (degree two), degree three and degree four E_16, and
   E_64 for pair and degree three (degree four at K = 64 is not available; your JB note). Use the library functions in
   src/simtheory/fhp_closure.py; report wall times and that the values reproduce to 1e-14 on a second call.
3. Write runs/2026-12-22_three_eighths_REGISTRATION_DRAFT.md (CH-v1) in the same structure as
   runs/2026-12-22_degree_four_REGISTRATION.md and runs/2026-12-22_closure_second_density_REGISTRATION.md:
   seed domain `CH-v1/d0375/` + four digits, sample size and update count justified by a power calculation that uses
   only d = 1/8 and 1/4 per-seed variances (scaled by an argument you state), single or double endpoint, margins strictly
   below half the gaps you want to resolve, gates, CONFIRM/REFUTE/INCONCLUSIVE rule, and a pre-stated reading for each
   outcome (e.g. degree four confirms; degree three confirms but degree four refutes; both refute).
4. Write experiments/fhp_three_eighths.py (runner, refuses --registered unless CH_V1_FROZEN=1, --smoke on IDs 9000/9001,
   --theory) and tests/test_fhp_three_eighths.py (seed keys distinct and disjoint from CE-v1/, CF-v1/, CG-v1/; rule unit
   tests on synthetic rows; theory constants match the library to 1e-14 at small L). Reuse fhp_closure.measure/excess.

## Acceptance (paste real output)
ruff check and mypy src clean; new tests pass; `python experiments/fhp_three_eighths.py --smoke` runs; nothing ever
run with --registered and no d = 3/8 measurement beyond the two smoke seeds. Every new file COMPLETE after a line
`FILE: path`, one fenced block, then its SHA-256 (UTF-8, LF, one final newline).

## Do not
Run any production d = 3/8 measurement, change existing registrations or library results, or ask to use Google Drive.
