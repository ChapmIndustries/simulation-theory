# UH | Grok review of the RA-RD collection (base ffaf685) | saved by Claude

Chat: https://grok.com/c/ab5b4671-4656-4294-8a15-a225ca92a6cd (collected 2026-12-29 12 PM ET run; condensed by Claude, scores and findings verbatim in substance).

Grok cloned and ran under PYTHONPATH=src; native _rm8.cpp not built (no Python.h), Python path used.

Baselines: test_heat_bath2 57 passed; test_bath_forecast2 11; test_water_census 21; test_rm7 6; test_reactive_md_v06 30; test_xb17_first_impulse 12; test_reactive_subcycle 21; test_reactive_fast 18.

## Scores
- A HeatBath v0.2 + RM-7: Delivery 9, Physics 8, Exactness 9, Engineering 8, Tests 9, Clarity 8. WHOLE 8.5. RM-7 registered FAIL correctly recorded.
- B ReactiveMD v0.6 + RM-8: 8/8/9/8/8/8. WHOLE 8.2.
- C XB-17: 9/8/9/8/8/9. WHOLE 8.5.
- D UD survivor tests: 9/8/8/8/9/9. WHOLE 8.7.

## Findings (no P0)
- P1 src/simtheory/_rm8.cpp: native accelerator not exercised in Grok's sandbox; Python fallback + None-return path mitigate; full native cross-check missing there.
- P2 reactive_fast.py bin size (2*Q+1 -> 2*Q+2) and bath_forecast2.py pair-weight cut (i < cut -> i <= cut) survive their full test files.
- P2 RM-7: FAIL correctly reported, H2 residual and HO2/H2O2 paths explain the forecast overshoot; no accounting bug.

## Mutants (21; summary lines from full files)
A1 heat_bath2 _axis +1: 22 failed. A2 target t-1: 23 failed. A3 _refresh +1: 29 failed. A4 acceptance +1: 1 failed. A5 water_census `and o == 1`: 2 failed. A6 gate period+1: 28 failed. A7 _parameters 200->100: 22 failed. A8 bath_forecast2 `i <= cut`: SURVIVOR (11 passed). A9 _step work +1: 30 failed.
B1 v06 _plan `<=`->`<`: 1 failed. B2 free-flight `>`->`>=`: 2 failed. B3 counts N-1: 20 failed. B4 SKIN Q//16: 7 failed.
C1 pulse +1: 2 failed. C2 grid -6->-7: 5 failed. C3 J1 243: 8 failed. C4 STOP 12: 2 failed.
D1 subcycle drift `>=`: 1 failed. D2 reactive_fast _edges `<`: 2 failed. D3 reactive_fast bin `2*Q+2`: SURVIVOR (18 passed). D4 HALO +50: 3 failed. D5 bound8 +1: 1 failed.
