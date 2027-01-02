# REVIEW PF | Grok | 2027-01-02b (saved by Claude)

Source: https://grok.com/c/d688ee50-843d-4a25-8cff-df07ced93e29 ("Thought for 21m 52s").
Reviewed 5a95801 vs 971c3b0 (3D EM OC/RM-49, RM-45c OE, OA port) plus OB patch (law 31) on 8210ea0.
The chat page showed the reply only up to mutant E4; later mutant diffs were not visible. Condensed by Claude; scores and findings as given.

| Area | Correctness | Tests | Docs-to-code | WHOLE |
|---|---|---|---|---|
| 3D EM (OC, RM-49) | 9.5 | 8.0 | 9.5 | 8.5 |
| RM-45c resistive boundary (OE) | 8.5 | 5.5 | 9.0 | 7.5 |
| OA port (law 30 + mixed_no_core) | 9.0 | 7.0 | 9.0 | 7.5 |
| Law 31 CO_ENTRY (OB, RM-48) | 5.5 | 6.0 | 7.5 | 5.0 |

Every registered result it re-ran reproduced exactly; it could not break div E - q or the 2D reduction. 24 mutants: 14 killed, 10 survived.

## P0
None.

## P1
1. co_entry.py:144-153,177 (law 31): any outside contact switches off the HOCO fit and releases ~1.9 eV (isolated HOCO carries +5.0 eV pair substitution and -3.1 eV inherited correction; `blocked` counts contacts from any visitor). H2 end-on to C falls 0.72 eV at 1.45 A on a rigid cut (parents repel); relaxed H2...HOCO adduct 3.38 eV below reactants with H-H intact. H toward hydroxyl H gains 1.78 eV at 1.20 A. Do not use law 31 for mixed-box dynamics. Fix: screen only on bonds that change the quartet's valence, or refit HOCO on the law-28 kernel.
2. co_entry.py:159,177, tests/test_co_entry.py:113: carboxylic acids overbound. H-COOH 3.75 eV (law 29) -> 7.57 eV; CH3-COOH 3.56 -> 7.34 eV; real ~4.3 / 4.1 eV. HCOOH -> H2 + CO2 5.03 -> 3.15 eV vs near-thermoneutral. Rigid H approach barrierless, drops 3.6 eV by 1.5 A. The existing test pins this behaviour.
3. mixed_no_core.py:115, tests/test_mixed_no.py:127-139: impact-parameter distribution untested; uniform-in-b draw (N5) passes all 42 tests. Add a gate on mean (b/R)^2 ~ 0.5.

## P2 (selected)
- lattice_em_3d.py:182: max |div B| from per-face rounding grows ~25 -> 160-200 between ticks 100 and 5000; at amplitude 2^10 energy drift 0.17% in 5000 ticks (> 0.1% gate). (PB v0.2 0x454D0009 addresses this.)
- lattice_em_3d.py:91, em_cone.py:322: only negative neg counts tested (E7, E12 survive). lattice_em_3d.py:231 lower wide-path guard drop (E8) survives.
- RM-45c: wave_report / dynamics_45c untested; 5%->50% diagonal gate loosening (R4) survives; wall support sign unchecked (R2); reflectance midpoint factor (R3) survives. Extrapolated reflection 9.3% at 60 deg, 21.7% at 70, 47.3% at 80.
- mixed_no_core.py:267 events rejects law-30 marks (mask & 7); nitrogen_competition.py:102 temperature drop (N3) survives; N-O taper truncation (N2) caught only by native test.
- Law 31: partial-contact geometries only gradient-checked (C3, C10 survive); overlapping quartets double-apply substitution; wrapper temperature drop (C5) survives; H+CO barrier 0.274 vs 0.141 eV, HCO no angular dependence 110-180 deg; no contract file for law 31.

Survivors named: E7, E8, E12, R2, R3, R4, N2, N3, N5, C3, C5, C10 (E/R/N at 5a95801, C on 8210ea0 + OB).
