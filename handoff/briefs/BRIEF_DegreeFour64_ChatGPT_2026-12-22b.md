# Brief IA (ChatGPT): degree-four closure prediction on the full 64 x 64 box, densities 1/4 and 1/8

Repo https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-42lf55, commit given in the chat.
Context: the closure hierarchy now lives in src/simtheory/fhp_closure.py (your HA refactor; landed with one fix:
the kernel binary build is now fork-safe on Python 3.13). CE-v1 (density 1/4) and CF-v1 (density 1/8) were FROZEN
at commit c4f6493 and are running once now; their verdicts are NOT known to you and must not influence this work.
Your GB package computed degree four only on 4 x 4, 6 x 6 and 8 x 8 boxes (experiments/fhp_four.py, density 1/4).
The open question: what does degree four predict on the registered 64 x 64 box, at K = 16 and K = 64, at both
densities? If either registration refutes degree three, the only scientific follow-up is a registered degree-four test,
and that needs these numbers computed BEFORE anyone looks at the CE-v1/CF-v1 data.

## Task
1. Extend the shared library (src/simtheory/fhp_closure.py) with a degree-four projected prediction
   `quad_prediction(L, lag, d)` for d in (1/8, 1/4, 3/8), reusing the existing vertex/streaming design. Exact
   streaming, no fitting. If the dense method cannot reach L = 64 in under 2 hours on 4 cores, implement the sparse
   translation-reduced method (contact-block only) in C or C++ under experiments/ the way fhp_triplet_step.cpp does,
   with a portable fallback for tests.
2. Show agreement with experiments/fhp_four.py on L = 4, 6, 8 at d = 1/4 to <= 1e-14 at every lag, and with an
   independent brute-force direct method on L = 4 (fc.direct) to its statistical precision.
3. Report E_16 and E_64 (sum of c(t) minus Boltzmann from t = 3 through K) for pair, degree three, degree four at
   L = 64, d = 1/8 and 1/4 (3/8 if time allows), with wall time.
4. Draft a registration CG-v1 (runs/2026-12-22_degree_four_REGISTRATION_DRAFT.md) for a degree-four test on FRESH
   seeds (domain CG-v1/, show `git grep -anF 'CG-v1/'` is empty), same joint decision rule and gates as CE-v1,
   margins under half the degree-four-minus-degree-three gap, with a power estimate. Mark it DRAFT.
5. Tests: tests/test_fhp_closure_quad.py (fast; expensive L = 64 behind an env flag).

## Acceptance
ruff, mypy src, and the closure test files pass; existing CC/CD/CE/CF smoke JSON byte-identical (run both before/after);
`--theory` numbers for CE/CF unchanged bit for bit. Do not run anything with --registered.

## Deliverable
Every new or changed file COMPLETE after a line `FILE: path`, one fenced block, then its SHA-256 (UTF-8, LF, one
trailing newline). Paste real command output. Three riskiest places. Do not ask to use Google Drive.
