# REVIEW IG | Gemini | RM-35, RM-36, RM-37 physics/chemistry

Saved by Claude from https://gemini.google.com/app/b2391065d5e71a04 on 2027-01-01 (summary; Gemini cannot write Drive). Gemini tags numbers [verified] or [recalled]; the kinetics and JANAF values below are [recalled].

| Run | Physical soundness | Method | Interpretation | WHOLE |
|---|---|---|---|---|
| RM-35 (N+O2 <-> NO+O, 4500 K) | 6.5 | 8.0 | 7.5 | 7.3 |
| RM-36 (226-atom mixed box) | 5.0 | 8.5 | 8.0 | 6.8 |
| RM-37 (2D Yee EM ions) | 7.5 | 9.0 | 8.5 | 8.2 |

## Findings
- RM-35 P0: 4500 K with dissociation closed is a law-consistency test, not real high-T air (O2 mostly dissociated). P1: factor-2 gate loose; 0-NO vs 8-NO starts still ~13% apart. P1: fixed doublet/quartet labels skip intersystem crossing. P2: density ~1.5e22 cm^-3.
- RM-36 P0: ODE baseline has only CO+OH as CO2 source; exposure bound rules CO+OH out as cause. P1: most likely an over-permissive CO+O(+M), CO+O2 or multi-body route in the mixed ruleset; check spin-crossing penalty for CO+O and CO+O2 barrier. P1: H2O deficit consistent with radicals diverted. P2: NO bands include 0, no discriminating power.
- RM-37 P0: no stable capture demonstrated. P1: 2D gives ln r Coulomb; field staggering causes grid heating unless smoothed (Esirkepov). P2 (strength): exact conservation, 0.00051% plasma periods.

## Reference data (recalled)
- CO+O2 -> CO2+O: k(2000 K) ~1.5-2.5e-17 cm^3/s, Ea ~47.7 kcal/mol.
- CO+O(+M) -> CO2: spin-forbidden, Ea ~2.4-4 kcal/mol, k0(2000 K) ~1-3e-34 cm^6/s.
- CO+OH -> CO2+H: k(2000 K) ~3.5-5e-13 cm^3/s; dominates at 1-50 atm. CO+O(+M) can compete only at extreme density if spin suppression is missing.
- JANAF Kp(N2+O2<->2NO): 3000 K ~0.0135, 3500 K ~0.041, 4500 K ~0.17. With Kp 0.17 the 32N+9O closed cell gives NO ~2.70, matching model 2.706.
- Sources named: J. Phys. Chem. A 129 (2025) 7440 (CO2+O <-> CO+O2); NIST-JANAF; Baulch et al. JPCRD 34, 757 (2005); Tsang & Hampson JPCRD 15, 1087 (1986).

## Recommendations
- Bracketed + weighted-ensemble sampling at 3000-3500 K with exact weights is a fair (stronger) equilibrium test; track weight conservation and effective sample size.
- RM-37 next step: radiative capture of an ion pair; check -dE_mech/dt equals Poynting flux out of a box; compare with lattice (2D) Larmor scaling; vary dx, dt to separate real radiation from grid drag.
