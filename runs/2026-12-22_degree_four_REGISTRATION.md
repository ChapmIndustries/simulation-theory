# CG-v1 | Degree-four shear closure, fresh seeds, density 1/8, K = 16 | REGISTRATION (FROZEN 2026-12-22)

FROZEN 2026-12-22 at 8:06 PM ET by Claude (header first said "about 8:30 PM"; corrected when the result was added), code and text together in this commit (base fd5eb3a);
production runs once after it. RESULT: CONFIRM, runs/2026-12-22_degree_four_RESULT.md (launch record there). Reviews of v2: Gemini FREEZE WITH EDITS (two applied in fd5eb3a; its gloss
on 3d(1-d) not adopted), Grok FREEZE with no edits (independent recomputation of the degree-four excess
on L = 6, d = 1/8, lag 16 matched quad_prediction to 2.6e-16; runner checked against the written rule;
registration 9). Nothing in the text below changed at freeze except this header and the file name.
Seed-domain check, git grep -n 'CG-v1/' at freeze outside handoff/: experiments/fhp_degree_four.py
(DOMAIN), tests/test_fhp_degree_four.py and this file.

History. v1 (ChatGPT, brief IA, base b8f85b6) proposed a two-endpoint test whose density was chosen by
which of CE-v1 / CF-v1 refuted, with the K = 64 targets left pending. Both CE-v1 and CF-v1 then
CONFIRMED, so v1's own selection rule would not launch, and an unrestricted K = 64 degree-four number
is not available (ChatGPT's storage bound for its method: at least 137 GiB). v2 (Claude) keeps only the
endpoint that exists and that a fresh ensemble can actually decide: density 1/8, K = 16.

## What is already known (say it plainly)

- ChatGPT computed the degree-four target below from the collision rule alone, at base b8f85b6, which
  contained no CE-v1 or CF-v1 data; its reply finished about 8:46 AM ET on 2026-12-22, before the CF-v1
  result was pushed (8:54 AM ET, commit 12d7d66). Claude reproduced it here to 1e-14
  (tests/test_fhp_closure_quad.py::test_full_box, IA_FULL=1, 9 min 47 s with the d = 1/4 case).
- The CF-v1 ensemble (seeds CF-v1/0000..4095, same length) already agrees with it post hoc: measured
  0.063109637 vs 0.063091327, residual +0.0000183 (about 0.35 standard errors), where degree three
  left +0.000464 (8.8 standard errors). So this is NOT a blind first test. It is a pre-specified
  replication on fresh seeds that can refute degree four, and it helps guard against the CF-v1 agreement
  being a chance fluctuation or a seed-domain artefact, within the 4,096-seed power envelope at K = 16.

## Question

In stationary periodic 64 x 64 FHP-I at channel density d = 1/8, does the total-degree-four closure
predict the integrated xy/normal shear excess to K = 16 ticks, and does it beat degree three?

## Theory (cells squared per tick)

E_K = sum over t = 3..K of [c(t) - (1 - 3d(1-d)^3)^t / 4]. Target
`simtheory.fhp_closure.quad_prediction(64, 16, 0.125)`, no spatial cutoff, no fit:

| Quantity | Value |
|---|---:|
| Degree four (TARGET) | 0.063091327066754 |
| Degree three (for comparison only) | 0.062646073829441 |
| Gap degree four minus degree three | +0.000445253237313 |
| Absolute margin | 0.000220 (strictly below half the gap) |

## Sample

Seed bytes ASCII `CG-v1/d0125/` + four decimal digits. Production IDs 0000..4095 in order, once each,
4,000,000 updates each; smoke IDs 9000 and 9001 at 100,000 updates, never part of the decision.
`git grep -n "CG-v1/"` at the freeze commit must show only this file, the runner, its test, the brief(s)
and the run log; tests/test_fhp_degree_four.py checks that all 4,098 run keys are distinct and disjoint
from CE-v1/ and CF-v1/. Measurement exactly as CF-v1: `fhp_closure.measure(seed, T, 64, 0.125, 64)`
(six iid Bernoulli fields in channel order, random conserved sector, the bit kernel's fair ties, all
T+1-t products per lag, normalised by 3d(1-d) inside the helper; both shear curves averaged equally per seed).

## Decision (single endpoint; runner experiments/fhp_degree_four.py)

Gates: exit 0, exact ordered IDs and tick counts, finite float64 curves of length 65, exact mass and both
axial momenta conserved per seed, each component mean within 0.001 of the baseline at lags 0, 1, 2.
Any gate failure: INCONCLUSIVE.

Per seed error e = E_16 - TARGET; m = mean, h = 2.25 x SD(ddof 1) / 64 (2.25 kept from CE/CF; for one
endpoint it is conservative both ways).
- CONFIRM if |m| + h <= 0.000220.
- REFUTE if |m| - h > 0.000220.
- INCONCLUSIVE otherwise.

If the true value matched the degree-three prediction (expected m about -0.000445), this design REFUTES
with near certainty given the CF-v1 seed SD. If degree four is true,
using the CF-v1 seed SD at K = 16 (0.003383, so h about 0.000119), CONFIRM needs |m| <= 0.000101, about
1.9 standard errors: power about 94%. No retries, extensions or replacement seeds. A CONFIRM supports
finite-window accuracy of degree four at this density and lag only; it says nothing about K = 64 or exactness.

## Execution

Linux, four cores, ST_FHP_NATIVE=1, single-thread BLAS, PYTHONPATH=src. Smoke first (must print SMOKE),
then `CG_V1_FROZEN=1 python experiments/fhp_degree_four.py --registered` once (about 20 min; CF-v1 took
20 min wall, 4,774 CPU s), cap 27,760 CPU s. Archive the full stdout (gz, with SHA-256) in project files
data/ and a summary note in runs/, published whatever the outcome.
