# Gemini UY review: RM-23 nitrogen / Zeldovich NO (saved by Claude)

Chat: https://gemini.google.com/app/af57744cddf4dddb (material pasted in the prompt; no Drive doc).

Scores: physical soundness 5, method 8, interpretation 7, WHOLE 6.

- P0: no electronic degeneracy factor; missing ~0.3 eV entrance barrier on N + O2 (2A' surface).
- P1: O + N2 agreement (1.42x) is partly error cancellation: f_el = g_TS/Q_el(O) = 3/8.62 = 0.348 at 2500 K gives ~0.50x, consistent with the +2,117 K higher Ea/R (exp(-2117/2500) = 0.43).
- P2: ZPE and tunnelling only ~1.1-1.3x at 2000-3000 K.
- N + O2 factorisation: 2A' only gives f_el = 2/12 = 1/6; temperature slope of the RM-23 error (49.8 -> 25.8 from 2000 to 3000 K) gives an effective missing barrier 3,948 K (0.34 eV), 4.85x at 2500 K; 6 x 4.85 = 29.1 of the 33.9x, residual 1.16x.
- Predicted for an electronic-factors-only RM-24: O + N2 ~0.50x, N + O2 ~5.7x (still FAIL, isolates the barrier).
- Rates (recalled, pre-exponentials marked UNVERIFIED by Gemini): k1 ~ 1.8e14 exp(-38,400/T) cm3 mol-1 s-1; k2 ~ 9.0e9 T exp(-3,270/T). Reference: Baulch et al. 2005, J. Phys. Chem. Ref. Data 34, 757. Surfaces: Sayos et al. 2A'/4A', Varga/Truhlar (DOIs withheld as unverified).
- Recommends two-stage test: exact electronic factors first, then an entrance restriction from published surfaces, documented as a three-body term.

Claude's cross-check: BA's independently registered RM-24 got 0.49535 (O + N2) and 5.65056 (N + O2) at 2500 K, matching Gemini's blind predictions of ~0.50 and ~5.7. BA's RM-24b (published entrance saddles, no refit) gave 0.49535 and 1.97140: PASS.
