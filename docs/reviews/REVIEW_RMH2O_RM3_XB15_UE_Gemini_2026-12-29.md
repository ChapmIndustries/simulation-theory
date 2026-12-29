# REVIEW UE: RM-H2O, RM-3, XB-15 physics (Gemini, saved by Claude)

Chat: https://gemini.google.com/app/7d639861ac2a2b84 (input Doc INPUT_GeminiUE_2026-12-29).
Saved by Claude 2026-12-29 4 AM ET; condensed, numbers verbatim. Gemini marked CEA values unverified.

1. RM-H2O box: V = 13,824 A^3, n = 0.02778 atoms/A^3, rho ~ 0.277 g/cm^3; g = 1149.
   kT0 ~ 1.847 eV (T0 ~ 21,400 K); endpoint kT ~ 1.13 eV (T ~ 13,100 K; 12,000-14,000 K), P ~ 3-5 GPa (ideal-gas estimate).
   Real equilibrium at ~13,000 K is also atom-dominated (and partly ionized). The H dominance is correct adiabatic-box
   physics, not a model defect. The census-band FAIL (O2 24.243 vs <=21.026, O, OH low) looks like incomplete O2 relaxation in 1.3 ps.
2. Heat loss: ledgered stochastic wall bath (local, exact dK to bath ledger) or Andersen per-atom collisions (local, canonical);
   CSVR (Bussi et al., doi:10.1063/1.2408420) is canonical but global. Avoid Berendsen (flying ice cube).
   Target 1,000-2,000 K, ideally 1,200-1,500 K, for water majority at this density (crossover under v0.2 unverified).
3. dt/8: right as a correctness proof, wrong as a global production law (8x cost, no guarantee for r < 0.03 A).
   ReaxFF/REBO use 0.1-0.25 fs; hot collisions use ZBL splices and/or adaptive steps. Do not soften the core.
   Recommend a deterministic local adaptive substep trigger.
4. XB-15 accounting correct (net loss = H + T, zero support work; free-wave release P = -P_field). Limits: no relativistic
   kinematics, radiation reaction untested at |X| ~ 1e-4, no far-zone limit.
5. Scores: RM-H2O 7, RM-3 9, XB-15 9, WHOLE 8.
   P0 exact local ledgered bath at 1,200-1,500 K. P1 longer molecular-vs-dissociated start comparison. P2 adaptive substep rule.
