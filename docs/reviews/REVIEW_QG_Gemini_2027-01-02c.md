# REVIEW QG | Gemini | 2027-01-02c (condensed, saved by Claude)

Chat: https://gemini.google.com/app/f3a28695fe42b7b4 . Gemini again said it
could not open full pages, only search snippets; values marked [verified]
below are from snippets.

| Item | Physical soundness | Method | Interpretation | WHOLE |
|---|---|---|---|---|
| RM-49b 3D EM v0.2 | 9.5 | 9.5 | 9.0 | 9.3 |
| RM-50 ions on 3D field | 8.5 | 8.0 | 8.0 | 8.2 |
| RM-51 held-out barriers | 6.0 | 7.5 | 8.0 | 7.0 |
| RM-52 N/H/O rates | 5.5 | 7.5 | 7.5 | 6.7 |

Findings: RM-49b P1 check edge-rounding bias under charged driving; P2
oblique high-k dispersion and sin^2 dipole pattern. RM-50 P0 2D capture gate
is invalid in 3D (RM-53 now tests a 3D window); P1 explain 0.96 Larmor; P2
capture depends on impact parameter. RM-51 P0 NH3+H +26.5 kcal/mol; P2 split
MAE into barrier vs reaction-energy error. RM-52 P0 zero N+H2 / NH+H hits
point to an artificial barrier; P1 NH+OH gives no HNO+H.

References: N+H2 -> NH+H classical barrier ~33 +- 7 kcal/mol and reverse
4.4 kcal/mol [verified, Poveda PhD thesis DMBE PES, estudogeral.uc.pt];
reaction ~+26 kcal/mol [recalled]. N+N+M at 2000 K: M=N2 ~2-6e-33, Ar
~1-3e-33, N ~3-8e-32 cm6/s [recalled]. NH3+H classical barrier ~14.7-15.0
kcal/mol (BH76/DBH24) [recalled]: 15.2 is about right. ATcT formic acid
dHf(0 K) -371.08 kJ/mol [verified]; H-COOH ~95-96 and CH3-COOH ~90-93
kcal/mol BDE [recalled]. 3D radiative capture: arXiv 2204.10860 gives the
classical criterion |dE| > E and sigma = pi rho_m^2 [verified]; gate should
scan (E, rho) around rho_m.

Claude note: the 4.4 kcal/mol reverse N-H-H barrier vs Grok QF's measured
1.73 eV (~40 kcal/mol) on law 30 confirms the surface defect RM-55 targets.
