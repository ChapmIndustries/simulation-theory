# REVIEW UJ | Grok | SA-SD collection (base ada99f7) | 2026-12-29

Saved by Claude from https://grok.com/c/8a3509bd-d5aa-49ae-a0c8-f64a1e8d4e9a (condensed: scores, findings and the full mutant list with Grok's reported pytest lines; Grok's diffs abbreviated to the changed line).

Grok cloned at ada99f7, ran unit tests with PYTHONPATH=src:. ; native _rm9 build failed (no gmpxx.h in its sandbox), so native-dependent tests skipped. Did not run RM-9/RM-10 experiments (per brief). STO-3G check: h2_curve.energy(0.74144) = -1.1372697371779368 Eh.

## Scores (Delivery, Physics, Exactness, Engineering, Tests, Clarity -> WHOLE)
- A RM-9: 4 8 9 7 8 8 -> 6
- B ReactiveMD v0.7 / RM-10: 4 8 8 7 8 7 -> 6
- C clean-room: 9 9 9 8 9 8 -> 9
- D QuantumH2 v0.1: 9 9 7 8 9 8 -> 8
Grok scored A/B delivery low "because the registered long runs are marked FAIL". (Claude note: a registered FAIL reported honestly is not a delivery defect; see VERIFY note.)

## Findings
- P0 (Grok) RM-9 registered FAIL; P0 RM-10 registered FAIL. (Claude: these are recorded outcomes, not code defects.)
- P1 _rm9.cpp needs gmpxx.h; tests skip without native extension.
- P2 bath_forecast3.py TOL=1e-8 loose; one-line tightenings survive.
- P2 reactive_md_v07.py fitted constants (RADICAL, PEROXIDE c-term, TORSION) 1-unit perturbations survive.
- P2 h2_curve.py BOHR_A / EH_EV 1-ulp changes survive.

## Mutants (Grok's reported full-file pytest result)
1 rm9_score E 96->95: 2 failed, 29 passed
2 rm9_score C 8->7: 2 failed
3 rm9_score W er>65->66: 1 failed
4 rm9_score T 1350->1351: 2 failed
5 bath_forecast3 TOL 1e-8->1e-9: 11 passed SURVIVOR
6 bath_forecast3 fsum tol ->1e-6: 11 passed SURVIVOR
7 bath_forecast3 coeff v**2->v**3: 1 failed
8 v07 RULESET +1: 1 failed
9 v07 RADICAL[2] -1: 27 passed SURVIVOR
10 v07 RADICAL[3] -1: 1 failed
11 v07 TORSION -1: 27 passed SURVIVOR
12 heat_bath2_ref S 1<<96->97: 4 failed
13 clean-room RULESET 0x434D0006->7: 23 passed, 1 xfailed SURVIVOR
14 clean-room Q 1<<32->31: 16 passed SURVIVOR
15 h2_curve BOHR_A last digit: 24 passed, 1 skipped SURVIVOR
16 h2_curve BASIS coeff last digit: 2 failed
17 h2_curve boys "+ 0": SURVIVOR (equivalent mutant)
18 rm9_bath first impulse +1: test_rm9 skipped (no native) SURVIVOR
19 rm9_score C window 8->7: 2 failed
20 v07 PEROXIDE[2] -1: 27 passed SURVIVOR
21 v07 _morse 4621->4622: 2 failed
22 h2_curve EH_EV last digit: SURVIVOR
23 h2_curve boys 0.5->0.51: 15 failed
24 clean-room M 16383->16384: 8 failed
