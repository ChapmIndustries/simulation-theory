# DG | Gemini review of RM-27 (carbon law 18) and the RM-26 / seeded hot-air design

Saved by Claude from https://gemini.google.com/app/562d7e4a96ff48d5 on 2026-12-31 (condensed). Gemini marks most literature values "recalled"; treat as unverified.

## Scores
- RM-27: physical soundness 4, method 7, interpretation 8, WHOLE 6.
- RM-26 design: physical soundness 5, method 6, interpretation 7, WHOLE 6.

## Findings
- P0 RM-27: flat k(T), 31x high at 1000 K and 11x at 2000 K = capture-controlled (barrierless) signature. Map the law-18 minimum energy path along OC...OH and OCO...H and check TS1/TS2 relative to CO+OH.
- P1 RM-26: do not run a 40-molecule box to 30 NO (depletion). Use an ensemble so summed expected NO >= 30 while conversion per box stays < 10%; fit only the initial slope.
- P1 RM-27: re-check the Joshi-Wang formula; consensus k(1500 K) for CO+OH -> CO2+H is about 3-6e-13 cm3/s (our 0.492e-12 is in range).
- P2 RM-27: median HOCO episode 26.7 fs is too short (real energized HOCO lives hundreds of fs to ps): well too shallow, bend too soft, or direct abstraction.
- P2 H+HO2: one 20 ps diagnostic then declare a classical limit is sound.

## Barriers relative to CO+OH (recalled)
- TS1 (entrance, to trans-HOCO): classical about -0.5 to +0.2 kcal/mol; with ZPE +0.4 to +1.0. (Li et al., JCP 136, 041103, 2012; Yu, Muckerman, Sears, CPL 349, 547, 2001.)
- trans-HOCO well: classical -28 to -30 kcal/mol; with ZPE -23 to -25.
- TS2 (cis-HOCO -> H+CO2): classical +4.5 to +5.5 kcal/mol (0.20-0.24 eV); with ZPE +0.3 to +1.5. (Li, Chen, Zhao, Xie, Guo, JCP 137, 094304, 2012; Valero and Truhlar, JCP 125, 194305, 2006.)
- Tunnelling raises the real low-T rate, so it cannot explain a model that is too high.

## Carbon constants
CO re 1.1283 A and omega_e 2169.85 match Huber-Herzberg (verified per Gemini); CO De 11.245 vs 11.226 eV (+0.17%); CO2 r 1.160 A matches; atomization 16.878 eV is an electronic (De) value, 0.316 eV above D0 16.562 eV, correct for classical QCT; OC-O De 5.633 eV consistent. Conclusion: the RM-27 rate error is not from well depths.

## Seeded hot-air box
Realistic: x_O 1e-3 to 1e-2 at equilibrium, 0.01-0.03 in flame fronts or behind strong shocks; x_N 1e-9 to 1e-7 equilibrium, 1e-6 to 1e-4 in flames, 1e-3 to 1e-2 only behind very strong shocks (T > 5000 K). Seeding N tests N+O2 -> NO+O (k about 1.5e-11 exp(-3270/T)), not the rate-limiting O+N2. Gate: k_eff = (d[NO]/dt)_0 / ([N]0[O2]0) within x3 of Baulch 2005 at 2500 and 3000 K, ensemble count >= 30 with resolved 95% Poisson interval.
