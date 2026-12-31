# CG | Gemini review of RM-24/RM-24b and RM-25, carbon reference data

Saved by Claude from https://gemini.google.com/app/99cc2c201fe9f080 on 2026-12-31 (condensed).

| Suite | Physical soundness | Method | Interpretation | WHOLE |
|---|---|---|---|---|
| RM-24 / RM-24b | 7 | 8 | 7 | 7 |
| RM-25 (H + HO2) | 5 | 7 | 7 | 6 |

RM-24/24b findings
- P0 ZPE leakage not audited: 35.12% of O+N2 product NO below harmonic ZPE (4.76% for N+O2). Gemini: serious bias that pushes the raw classical rate UP (reactive flux counted that quantum mechanics would forbid). Report raw and ZPE-filtered rates side by side.
- P1 single-surface entrance restriction mimics an adiabatic bottleneck; no non-adiabatic couplings.
- P2 one temperature only; test RM-24b at 2000 and 3000 K with no constant changed, plus detailed balance.
- Verdict: RM-24b is a conditionally legitimate PASS (saddle from published NO2 surfaces, frozen before the rate was seen, no knob tuned), not hidden fitting. To become strong it needs the out-of-sample temperatures.

RM-25 findings
- P0 structural capture/stabilisation deficit (0.156x Baulch, 2OH:H2+O2 1.14 vs 1.94-7.78, cross-section 17.30 vs 25.97 A^2).
- P1 2 ps window may truncate long-lived intermediates. P2 static 1/4 singlet weight ignores spin mixing.
- Recommendation: accept H + HO2 as a documented classical-MD / single-surface limit. One bounded diagnostic first: small subsample at 10-20 ps with product internal-energy histograms; if the 1.14 holds, freeze as a known limitation.

Carbon reference data (Gemini marks all diatomic values RECALLED, not verified)
- CO D0 ~11.09 eV (De ~11.22), re ~1.128 A, we ~2170 cm-1; CH D0 ~3.46 eV, re ~1.120 A, we ~2858; CN D0 ~7.7-7.8 eV, re ~1.172 A, we ~2069.
- CO2 linear, r_CO ~1.162 A (recalled); dHf(298) -393.51 +/- 0.13 kJ/mol (verified, CCCBDB); OC-O BDE ~5.45 eV, atomization ~16.6 eV (recalled).
- CO + OH -> CO2 + H: strongly non-Arrhenius; no numbers verified (Baulch 2005; Joshi & Wang 2006 named).

Proposed PASS rule for a registered CO + OH QCT test
- 0.33 <= k_QCT/k_ref <= 3 at >= 3 temperatures (1000, 1500, 2000 K) and slope d ln k / d(1/T) within +/-25% of reference curvature.
- HOCO residents at t_max < 2% (or RRKM-corrected capture flux), MC 1 sigma < 15%.
- < 15% of reactive CO2 below harmonic ZPE; report raw and ZPE-filtered rates.

Claude note: RM-27 (CC) already ran with a single-temperature factor-3 rule and failed high (16.5x). Gemini's P0 (ZPE leak inflates classical rates) is consistent with RM-27 failing HIGH.
