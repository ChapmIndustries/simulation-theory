# RAW HB: Grok CF-v1 review (2026-12-22, chat https://grok.com/c/3fa68399-b89e-416d-91ed-e1e297a41484)

Saved by Claude. Page text extraction lost code indentation, so the two code files are not reproduced
here; Grok's SHA-256s: experiments/my_independent_recompute.py 483d41a586cf1fb3066c8b3dc8434e197299c2f393398cd4b1cc9c10359ece4f,
tests/test_fhp_density_grok.py fdd2242bd7d71e790a48bfb5860678f07592270ae1fe2e63a62f94c5cdebe72d.
Grok's tests targeted pre-refactor internals (FunctionType rebinding); Claude re-expressed the same four
checks against simtheory.fhp_closure in tests/test_fhp_density_grok.py and added a forked-worker test.

Part 1 (Grok's own projected dynamics at d=1/8, own Bernoulli basis, collision average and translation-canonical
multi-site keys; reuses only the collision table, E and CVEC): max |diff| vs model(0.125).pair / .prediction,
t=0..64: L=4 4.2e-17/2.1e-16, L=6 1.4e-17/1.3e-16, L=8 2.8e-17/7.6e-17, L=16 1.0e-17/4.2e-17.
Eigenvalue 3067/4096 exact; nu_B 0.870140913508260; CHI scale 12/7; c(0)=1/4.

Part 2 CF-v1: FREEZE, no AMEND items. git grep -anF 'CF-v1/' hits only experiments/fhp_density.py, the
draft, the briefs and RAW_GB (unused at base 020771b).
Part 3 GB code: correct density binding, no quarter-density leak in CF path; fhp_four.py intentionally 1/4.
Part 4: four tests, 4 passed in 0.54s on the unchanged copy.
Scores: CF-v1 registration 9; GB code 9.5; WHOLE scientific value 8.7.
