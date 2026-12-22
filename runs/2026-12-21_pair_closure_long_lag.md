# CD-v1 late shear memory: registered result | 2026-12-21

**Verdict: CONFIRM.** The degree-two (pair-correlation) closure of the FHP-I collision vertex
predicts the drop in equilibrium shear memory between lags 65..96 and 161..256 in a periodic
64 x 64 box at density 1/4 within the registered margin. No parameter was fitted.

Registration: [runs/2026-12-21_pair_closure_long_lag_REGISTRATION.md](2026-12-21_pair_closure_long_lag_REGISTRATION.md),
frozen and pushed at 4b8f56f (commit time 2:05:31 PM ET; the header's "2:30 PM" is a typo)
before the run. Reviews before freezing: Grok FREEZE, Gemini FREEZE WITH EDITS (three wording
edits, all made). Code and tests: experiments/fhp_pair_closure_long_lag.py,
tests/test_fhp_pair_closure_long_lag.py.

Output: [runs/2026-12-21_pair_closure_long_lag_registered.json](2026-12-21_pair_closure_long_lag_registered.json)
holds every summary field of stdout plus the 4,096 per-seed contrasts. The full stdout
(both 257-entry curves for every seed, 49,940,506 bytes, SHA-256
557e1728b46fb37465c9ea2be27d53ae1173843bd686770b1855c789fa2cbcb5) is in the project's
shared folder as data/cd_v1_pair_closure_long_lag_stdout_2026-12-21.json.gz.

## Execution

Run once at 4b8f56f, Linux, Python 3, NumPy 2.5.3, GCC 13.3.0, four AVX-512 cores,
ST_FHP_NATIVE=1, BLAS threads 1. Smoke first: SMOKE with two records. Registered run:
exit 0, wall 23 min 33 s, user+system 86 min 31 s (5,191 CPU s, within the 27,760 CPU s cap).

## Result

| Quantity | Value |
|---|---|
| Seeds | 4,096 (CD-v1/0000..4095), 4,000,000 updates each, all records complete |
| Short-lag gate (t = 0,1,2 within 0.001 of (175/256)^t / 4, each component) | pass (largest deviation 0.000011) |
| Conservation (mass, both axial momenta, every seed) | pass |
| Predicted contrast D | +0.000502275507452 |
| Measured mean D | +0.000537432 |
| Mean error m | +0.0000352 |
| Half-width h = 1.97 x SD / 64 (SD 0.003051) | 0.0000939 |
| abs(m) + h | 0.000129 <= 0.000150, so CONFIRM |

## What this does and does not show

The pair closure that confirmed the excess over the first 64 ticks (CC-v1) also predicts how
much shear memory falls away between ticks 65 and 256, to within about 7% of that drop
(measured 0.000537 against 0.000502, uncertainty 0.000094). Published FHP-I viscosity
measurements at density 1/4 disagree with each other, so this checks our own simulator against
our own calculation in this one box. It does not resolve box scaling, the infinite-volume
limit, the long-wave value near 0.704, or the about-0.001 residual in the 64-tick excess
(not part of either registered rule). A refutation would have rejected the prediction; it did not occur.
