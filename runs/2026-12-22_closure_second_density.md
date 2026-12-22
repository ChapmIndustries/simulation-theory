# CF-v1 three-particle closure at density 1/8: registered result | 2026-12-22

**Verdict: CONFIRM.** At channel density 1/8, where the three-particle correction over the pair model
is about sixteen times larger than at density 1/4, the degree-three closure predicts the running shear
excess at K = 16 and K = 64 in a periodic 64 x 64 FHP-I box within the registered margins. No
parameter was fitted. A small residual beyond degree three is resolved at K = 16 (see below).

Registration: [runs/2026-12-22_closure_second_density_REGISTRATION.md](2026-12-22_closure_second_density_REGISTRATION.md),
frozen with its code at c4f6493 before the run. Reviews before freezing: Grok FREEZE (own
projected dynamics at density 1/8 matched the reference to 2e-16 on L = 4, 6, 8, 16; registration 9),
Gemini FREEZE WITH EDITS (all edits made). Code: experiments/fhp_density.py on the shared library.

Output: [runs/2026-12-22_closure_second_density_registered.json](2026-12-22_closure_second_density_registered.json)
(summary plus each seed's two excess errors). Full stdout 11,870,943 bytes, SHA-256
f07bd8e19c63fbbaa9f80098f3e0d493c2f2f05e5efa2fecdc92f14e8e7b57c4, in the project's shared folder as
data/cf_v1_second_density_stdout_2026-12-22.json.gz.

## Execution

Run once at c4f6493 right after CE-v1, same machine and settings (Python 3.13.18, NumPy 2.5.3,
GCC 13.3.0, four AVX-512 cores, ST_FHP_NATIVE=1). Smoke first: SMOKE, two records, byte-identical to
the pre-refactor smoke. Registered run: exit 0, wall 20 min 0 s, user+system 79 min 34 s (4,774 CPU s,
within the 27,760 CPU s cap).

## Result

| Quantity | K = 16 | K = 64 |
|---|---:|---:|
| Pair (degree two) prediction | 0.057090769 | 0.189254150 |
| Degree-three target | 0.062646074 | 0.205567181 |
| Measured mean E_K | 0.063109637 | 0.206041619 |
| Mean error m | +0.000464 | +0.000474 |
| Half-width h = 2.25 x SD / 64 (SD 0.003383, 0.011758) | 0.000119 | 0.000413 |
| abs(m) + h vs margin | 0.000582 <= 0.0025 | 0.000888 <= 0.0075 |

Gates: 4,096 records (CF-v1/0000..4095, 4,000,000 updates each), finite, conservation of mass and both
axial momenta in every seed, early-lag gate pass (largest deviation from (3067/4096)^t / 4 at
t = 0, 1, 2 is 0.000061 against 0.001). Both endpoints CONFIRM.

## What this does and does not show

The measured excess over the pair model is 0.00602 at K = 16 and 0.01679 at K = 64; degree three
predicted 0.00556 and 0.01631, so it accounts for 92% and 97% of the correction the pair model misses,
at a density where that correction is 40 to 50 half-widths away from the pair prediction. Together with
CE-v1 this is the first registered test at two densities of a closure hierarchy derived only from the
collision rule.

Post hoc, not registered: at K = 16 the residual m = +0.000464 is about 8.8 standard errors from zero,
so degree three is NOT exact at density 1/8; the remaining 8% sits well inside the registered margin
(which tested accuracy, not exactness). At K = 64 the residual +0.000474 ± 0.000413 also excludes zero, but only just (about 2.6 standard
errors; m - h = +0.000061 > 0), so it is weaker evidence against exactness. Neither changes the
registered CONFIRM, which tests accuracy within the margins.
The sign (measured above degree three) matches the direction a positive degree-four term would have;
whether degree four closes it is a new hypothesis for a separately registered test (brief IA computes
the 64 x 64 degree-four prediction first).
