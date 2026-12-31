# EG | Gemini review of RM-28, law 19 / RM-27b, H+HO2 limit, RM-26b

Saved by Claude from https://gemini.google.com/app/f3245652bb241470 on 2026-12-31 (8 AM ET run). Condensed; numbers verbatim. Gemini marks each source "verified" (found in its lookup this turn) or "recalled". Claude has not independently checked these values.

| Item | Physical soundness | Method | Interpretation | WHOLE |
| --- | ---: | ---: | ---: | ---: |
| RM-28 Zeldovich law 16 | 8 | 9 | 8 | 8 |
| Law 19 / RM-27b CO+OH | 6 | 7 | 7 | 7 |
| H+HO2 classical-limit decision | 7 | 7 | 8 | 7 |
| RM-26b 3000 K hot-air box | 7 | 8 | 7 | 7 |

Findings
- RM-28 P1: a hard per-product NO zero-point cutoff over-penalises the endothermic O+N2 channel; keep raw classical rates as the primary benchmark. P2: detailed balance untested (now RM-30).
- Law 19 P1: steep 1000->1500 K slope plus excess HOCO trapping point to a mis-shaped HOCO well / isomerisation bottleneck. A lower TS2 alone would raise the rate MORE at low T, so TS2 height cannot explain the slope. Mechanism proposed: at 1000 K complexes enter (TS1 slightly negative), are trapped, and miss the 1.2 ps cutoff, so the low-T rate is undercounted. P2: report the forward/back branching of complexes unresolved at the cutoff.
- Other factors: no collisional stabilisation in two-body QCT; pressure/fall-off dependence of the Joshi-Wang reference; TS2 tightness (pre-exponential).
- H+HO2 P1: do a one-time stationary-point audit (O-O vs O-H abstraction, triplet/singlet crossing) before closing the 1.14 vs 3.9 ratio as a classical limit.
- RM-26b P0: the 0.33x deficit must be diagnosed before scaling (RM-26c). Likely dominant causes at 3000 K, x_N 0.02-0.05, compressed density: N-atom drain by three-body recombination and geminate NO+N back reaction, then heat-bath damping of the high-energy tail. Check [N](t) and the tail temperature.

HOCO stationary points relative to CO+OH, ZPE-corrected (kcal/mol)
| Feature | Value | Source | Status |
| --- | --- | --- | --- |
| trans-HOCO well | -25.34 | Yu et al. (FCC extrapolated) | verified |
| trans-HOCO well | -24.3 to -25.4 | Duncan & Miller (G3/CBS-QB3) | verified |
| trans-HOCO well | -23.9 | Zhu et al. (G2M) | verified |
| trans-HOCO well | -28.9 (upper limit) | Ruscic et al. (photoionisation) | verified |
| TS1 | +0.57 / +0.8 | Yu et al. / Zhu et al. | verified |
| cis TS2 -> H+CO2 | +1.03 / +2.3 / +1.1 | Yu / Zhu / Duncan & Miller | verified |
| cis-HOCO well | about -23 to -24 | Yu / Lakin / Nguyen | recalled |
| trans<->cis barrier | about -16 to -18 (8-9 above trans) | Yu et al. / Senosiain | recalled |
Classical (no-ZPE) TS2 is higher than these ZPE-corrected values.

RM-30 reference (recalled, NIST-JANAF 4th ed., dimensionless K, delta n = 0)
| Reaction | K(2500 K) | K(3000 K) |
| --- | --- | --- |
| N2 + O <-> NO + N | 1.0e-6 to 1.3e-6 | 1.5e-5 to 2.0e-5 |
| O2 + N <-> NO + O | 3.0e3 to 4.0e3 | 8.0e2 to 1.1e3 |
Proposed gates: primary kf/kr within x1.5-2 of the model's own classical K(T); secondary within x3 of JANAF. A >x2 miss against the model K suggests the law-16 entrance rule is not applied symmetrically to the reverse channel.
