# FG | Gemini review of RM-27c / RM-26c / RM-30, HOCO* lifetimes, N+O2 surfaces, JANAF K

Saved by Claude from https://gemini.google.com/app/2285628beb220606 on 2026-12-31 (12 PM ET run). Condensed; scores verbatim. Gemini marks literature numbers [verified] or [recalled]; nearly all below are [recalled] and are NOT used as gates until checked against primary tables.

| Campaign | physical soundness | method | interpretation | WHOLE |
| --- | ---: | ---: | ---: | ---: |
| Law 20 / RM-27c (CO+OH HOCO_PATH) | 7 | 6 | 8 | 7 |
| RM-26c hot-air box | 8 | 9 | 9 | 9 |
| RM-30 detailed balance on law 16 | 5 | 9 | 9 | 8 |

Findings
- P0 RM-30: (kf/kr)/K_model 14.67 / 11.39 is a microscopic-reversibility failure caused by forward-only launch classification; law 21 must make the restriction a time-reversible property of the state. (Addressed by FB law 21 ZELDOVICH_SADDLE, ratio 1.12 at both temperatures; collected this run.)
- P1 RM-27c: right-censoring (54.6% of HOCO still trapped at 1.2 ps at 1000 K) biases rate and slope; resolve before judging slope. (Addressed by FA RM-27d: 352/352 resolved, slope passes, 1000 K median lifetime gate fails.)
- P1 RM-26c: 2500 K count 29 vs 43.51 is ~2.2 sigma low; watchlist, passes x2 gate.
- P2: RM-26b paired replay (2 -> 11 -> 20 of 28) shows thermostat interference, not depletion. RM-27c slope SE ~650 K, miss only ~2 sigma.

HOCO* [recalled]: classical median lifetime >1 ps at 1000 K is plausible (RRKM ~0.5-3 ps at 1000 K); low-pressure branching ~80-90% back to CO+OH at 1000 K, more at higher T; QCT without tunnelling should under-predict H+CO2.

N+O2 [recalled]: N(4S)+O2(3Sigma) -> 2A', 4A', 6A' (weights 2/12, 4/12, 6/12); 2A' barrier ~6.5-7.5 kcal/mol, 4A' ~13-15 kcal/mol. Recommends a carried electronic-state label drawn per encounter and held both ways over a single raised barrier. (FB instead built a position-only reversible surface; compare in the next brief.)

JANAF [recalled, Gemini could not fetch tables]: log10 Kf NO -1.250/-0.922, N -6.620/-4.940, O -1.945/-1.057 at 2500/3000 K -> K(N2+O=NO+N) 1.19e-6 / 1.57e-5; K(O2+N=NO+O) 2.66e3 / 9.14e2. Internally consistent (K1*K2 = Kf(NO)^2). Claude has not checked these against the repo JANAF values yet.

Claude spot-check (12 PM run): against the repo's NIST-JANAF values in runs/2026-12-31_rm30.md, Gemini's recalled K(N2+O) is 1.19e-6 vs 1.194e-6 (2500 K) and 1.57e-5 vs 1.500e-5 (3000 K); K(O2+N) 2.66e3 vs 2945 and 914 vs 995. Recalled values are within ~10%; the repo values stand.
