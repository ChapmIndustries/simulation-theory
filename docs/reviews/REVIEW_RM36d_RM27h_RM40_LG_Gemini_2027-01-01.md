# REVIEW LG (Gemini): RM-36d, RM-27h, RM-40 + literature values

Saved by Claude from https://gemini.google.com/app/db275a230f6b508e (condensed). Gemini reports it could not open any source (search snippets only), so EVERY literature number below is [recalled], none verified.

## Scores (physical soundness / method / interpretation / WHOLE)
- RM-36d: 6.5 / 7.0 / 5.0 / **6.0**. P1 attribution is not mechanism (shows a reference omission, not that box kinetics match thermal rates); P1 transient occupancy + small N (1 vs 4.747 N+O2) too thin to rule out law bias; P2 "no law defect" should read "no single-channel attribution bug isolated in the 4-draw replay".
- RM-27h: 7.0 / 7.5 / 5.5 / **6.6**. P1 ZPE-removed RRKM is a different ensemble; passing x3 does not rescue the MESMER FAIL. P2 state the exact observable of the WKB-off check.
- RM-40: 7.5 / 8.0 / 6.5 / **7.3**. P1 classical 2D capture is good numerics but not a stand-in for 3D quantum atomic stability; P2 clean-room parity = code integrity, not physics.

## k(2000 K), cm3 molecule-1 s-1 [recalled]
CO+OH 1.5-3.5e-12 (QCT ratio 0.876 plausible); N+O2 5e-14-1.1e-13 (1.823 borderline, P1 calibration flag); N+OH 3-6e-11 (1.162 plausible); CO+O2 1e-21-1e-19; CO+HO2 1e-15-1e-14.

## Atomization De (eV) [recalled] vs law 27
CH2(t) 8.22 (+0.7%), CH3 13.43 (-0.6%), CH4 18.23 (fit), NH2 8.04 (+2.6%), NH3 12.92 (fit), HCN 13.52 (-18.0%, P1), H2CO 16.41 (+11.8%).
Note: LE (RM-43, registered) found acetylene -30.9% and HCN/H2CO within the 10% MAPE panel using its own reference table; the HCN discrepancy between LE's reference and Gemini's recalled value must be resolved against CCCBDB/ATcT directly.

## "Known classical limit" for HOCO*
Gemini: No, not as stated; call it "ZPE-stripped RRKM comparison". Ratio crossing 1 (2.81 -> 1.16 -> 0.77) signals energy-dependent state-count mismatch.
