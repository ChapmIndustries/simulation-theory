# UW | Gemini review of RM-20/21/22 and the Zeldovich plan (saved by Claude, condensed)

Chat: https://gemini.google.com/app/9b95301f4923b971 (Gemini Ultra; material pasted in chat).

| Run | Physical soundness | Method | Interpretation | WHOLE |
|---|---|---|---|---|
| RM-20 OH+HO2 saddle / Ar collider | 7 | 6 | 7 | 7 |
| RM-21 H+HO2 spin-weighted | 4 | 5 | 8 | 5 |
| RM-22 species-resolved bath | 7 | 7 | 8 | 7 |

- RM-20 P1: 0/1024 Ar stabilizations is underpowered (95% upper bound ~0.29%/encounter; real weak-collider single-collision stabilization is < 1e-3). Don't read it as evidence against stabilization. P2: check Troe Fcent is for Ar at 1500 K.
- RM-21 P0: double penalty. The 1/4 singlet factor is physically right, but the TRANSFER singlet entrance was already ~4-6x short on capture. Real singlet H+HO2 is barrierless radical-radical association (HOOH well ~-93 kcal/mol, hot HOOH* -> 2OH); triplet gives abstraction (barrier ~2 kcal/mol) and 2OH only over ~14-16 kcal/mol, so >= 98% of real 2OH comes from the singlet surface. ISC negligible. A classical spin label CAN work; next step is a larger long-range singlet capture term, keeping the 1/4:3/4 weights, tested against 2OH:abstraction ~3.9:1. Otherwise accept the ~6x gap openly. (Stationary points cited to a 2022 Frontiers in Physics MRCI+Q/CBS study; DOI not given: unverified.)
- RM-22 P1: HO2 11.0/11.1/12.1 differences are within single-snapshot shot noise; add seed standard errors.
- Zeldovich: O+N2 ~1.4e14 exp(-38300/T) cm3/mol/s (Baulch 2005 JPCRD 34, 757 close; digits unverified); N+O2 ~5.8e9 T exp(-3270/T) (from memory, unverified). N2 re 1.0977 A, De ~9.91 eV, we 2358.6; NO re 1.1508, De ~6.61 eV, we 1904.2 (Huber-Herzberg via NIST; decimals unverified). Pitfalls: barrier needs stratified sampling; electronic degeneracy g_TS/Q_el(O) ~3-8x (Q_el(O3P) ~7.6-8.0 at 2000-3000 K); ZPE leakage (~0.15 eV in N2); singlet N2O crossing.
- Claude note: RM-23's N + O2 excess (33.9x) is the size these degeneracy factors and the missing entrance restriction can produce; this is BA's registered test.
