# REVIEW KF | Grok | JA-JE collection (54eac60 vs f75eda9) | 2027-01-01
Saved by Claude from https://grok.com/c/46c23f2b-7d39-4b31-bdbf-641f0dcecba5 (condensed: diffs abbreviated to the changed line; summary lines verbatim).

Baseline (Python 3.11.2): targeted set tests/test_rm38b.py test_rm38_arms.py test_rm38_draw.py test_mixed_reference.py test_mixed_results.py test_screened_oxidation.py test_chemistry_em.py test_chemistry_em_differential.py test_rm39_capture.py test_hoco_escape.py test_carbon_observer.py -> `141 passed, 57 skipped in 10.67s`, stderr empty.

## Scores (Correctness / Exactness / Engineering / Tests / Clarity / WHOLE)
- Law 25 / RM-36c: 6.5 / 9.0 / 8.5 / 8.0 / 8.0 / **7.6** (isolated screens pass; mixed box 9/12; keep experimental)
- RM-38b: 6.0 / 8.5 / 8.0 / 7.5 / 8.0 / **7.2** (FAIL as predicted; 3500 K excess from fitted case-6 ratio; no law-22 defect)
- SUBCYCLE32 / RM-39b: 9.2 / 9.5 / 9.0 / 9.0 / 8.7 / **9.1** (exact, well bounded)
- Law 26 / RM-27g: 6.5 / 8.5 / 8.0 / 8.0 / 7.8 / **7.4** (k/MESMER 0.22-0.28; keep experimental)

## Findings
- P1 activated_oxidation.py:100-118: isolated threefold screen does not transfer to mixed box (CO2 14->8, allowed 0-7).
- P1 experiments/thermal_no.py case-6 path: fitted ratio gives documented 3500 K excess; 2500 K under-prediction remains.
- P1 hoco_escape.py:33-50: radial term speeds escape but k/MESMER << 1/3, slope 52.3%.
- P2 activated_oxidation.py:24 WIDTHS calibration-sensitive.
- P2 experiments/rm39_capture.py:34 BAND soft cap; one-line changes survive (prior JF note).
- P2 chemistry_em.py:202-226 micro-drift limit loosened by 1 survives.
- No P0.

## Mutants (13; summary line of targeted set)
1. activated_oxidation WIDTHS[2] 1109->1110: 2 failed, 139 passed
2. activated_oxidation PEAKS k 9030->9031: 5 failed, 136 passed
3. activated_oxidation `r <= 2*b.Q` -> `r <= 2*b.Q + 1`: 141 passed — **SURVIVOR**
4. activated_oxidation ha 0->1: 4 failed, 137 passed
5. chemistry_em SUBSTEPS 32->31: 2 failed, 139 passed
6. chemistry_em SUBCYCLE32 kinetic path disabled: 6 failed, 135 passed
7. chemistry_em microdrift limit `b.Q // SUBSTEPS` -> `b.Q // (SUBSTEPS+1)`: 141 passed — **SURVIVOR**
8. chemistry_em we / (P_SCALE**2 * 2): 7 failed, 134 passed
9. rm39_capture BAND F(1,10)->F(1,11): 141 passed — **SURVIVOR** (at base 54eac60, before KC's half-band tests)
10. chemistry_em P_SCALE = 2*SUBSTEPS+1: 2 failed, 139 passed
11. hoco_escape _LIFT +1: 7 failed, 134 passed
12. hoco_escape _RELEASE 15->16: 10 failed, 131 passed
13. hoco_escape energy +1: 12 failed, 129 passed
