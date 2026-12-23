# Brief JB (ChatGPT): unrestricted degree-four at K=64, or a proof it needs a different method | 2026-12-22

Repository https://github.com/ChapmIndustries/simulation-theory, commit a57f0b6f7b53d703838a467d2a49feaa48dae1a9 (branch claude/project-thread-6f89u9, PR 99).
Raw: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/a57f0b6f7b53d703838a467d2a49feaa48dae1a9/<path>.

## What landed from your brief IA
Your files landed with SHAs matching (one change: _kernel keeps the named cleanup() function from main for mypy; one
`float(...)` cast in _quad_numpy). Claude reproduced 64x64 K=16 at d=1/8 and 1/4 to 1e-14. Post hoc, at d=1/8 K=16 your
degree-four number closes 96% of the CF-v1 residual (0.35 SE left). Read runs/2026-12-22_degree_four.md and the new
CG-v1 draft v2 (runs/2026-12-22_degree_four_REGISTRATION_DRAFT.md): it is a fresh-seed d=1/8 K=16 test only, because K=64 is missing.

## Task
Make the unrestricted degree-four K=64 prediction on the 64x64 box at d=1/8 computable on a 4-core, 15 GiB machine in
under 2 hours, then compute it (and d=1/4 if time allows). Ideas to evaluate: Fourier space on the torus (translation
invariance makes each support class diagonal in total momentum), exploiting that only contact blocks are non-free
(Dyson/Schur form with free propagators applied in k-space via FFT), a time-reversal split at t=32, low-rank or
symmetry-adapted bases for separated quartets. If you conclude it cannot be done in that budget, give a rigorous, checkable
cost argument for the best method you found, not just for the present representation.

## Acceptance
1. New code in src/simtheory/ (library) and experiments/ (native), no FunctionType rebinding; existing quad_prediction
   results unchanged to 1e-14 at K<=16 on 64x64 and at all lags on L=4,6,8 (vs experiments/fhp_four.py).
2. Cross-check against the spatial-cutoff diagnostics: the unrestricted K=64 value must reproduce the cutoff-5 diagnostic on the
   lags where the cutoff cannot matter (state which).
3. Tests in tests/test_fhp_closure_quad.py (expensive ones gated by IA_FULL=1). ruff and mypy src clean. All four closure
   smokes byte-identical (CC, CD, CE, CF --smoke) and `experiments/fhp_degree_four.py --smoke` unchanged.
4. A short results table (K=16 and K=64, d=1/8 and 1/4) with wall times, and the three riskiest places in your code.
Do not run anything with --registered. Do not consult or report any CG-v1 measurement.

## Format
Every new or changed file COMPLETE after `FILE: path`, one fenced block, then its SHA-256. Paste real output of your checks.
