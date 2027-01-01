# REVIEW KG | Gemini | RM-36c, RM-38b, RM-39b, RM-27g + CH4/NH3 De | 2027-01-01
Saved by Claude from https://gemini.google.com/app/bf1f176f82622210 (condensed). Gemini marked every number from the pasted material [recalled]; it verified NO k(T) values or De values this session.

## Scores (physical soundness / method / interpretation / WHOLE)
- RM-36c law 25: 6.0 / 6.5 / 5.5 / **6.0**. P1 final CO2 8 > 0-7, early CO2/NO high. P2 seeded electronic marks need a spin thermalization/quenching audit.
- RM-38b: 7.5 / 7.0 / 8.0 / **7.5**. P1 confirm 0.177 vs 0.484/0.271 is finite-sample/non-Markovian lag. P2 keep the 3500 K fitted-ratio excess as a regression guard.
- RM-39b: 6.5 / 7.0 / 6.0 / **6.5**. P1 2D point charges omit radiation reaction and 3D dipole scaling; 293 vs 592 ticks is consistent tick scaling (586 vs 592, ~1%), not yet convergence. P2 grid-independent conservation check.
- RM-27g law 26: 6.0 / 6.5 / 6.0 / **6.2**. P0 k/MESMER 0.22-0.28. P1 slope 52.3% > 50%.

## Content
- Expected dominant routes at 2000 K, first ~100 ps: CO2 from CO+OH via HOCO*; CO+O2 negligible; CO+HO2 secondary unless HO2 builds; CO+O+M minor. NO from N+OH (near barrierless) plus N+O2. Most likely over-produced: CO2 via CO+OH or spin-open CO+O over-counting in a dense box.
- Classical vs quantum HOCO*: classical ZPE leakage usually makes dissociation FASTER, tunnelling raises quantum rates; a 3.6-4.6x slower classical rate points to barrier / phase-space / energy-distribution mismatch, not classicality alone. Refs: Ma & Ma PCCP 24, 15321 (2022) doi:10.1039/d1cp04269f; doi:10.1021/jp311928w; Blitz et al. 2025 doi:10.1021/acs.jpca.5c01814. (DOIs not checked by Claude.)
- RM-39b next test: three-level refinement dx, dx/2, dx/4 at fixed CFL for capture time and fluence; boundary/box-size scaling; substep sweep 16/32/64. (KC/RM-40 already did the three-level refinement: 293/592/1193 ticks.)
- CH2/CH3/CH4/NH2/NH3/HCN/H2CO De: no reference values verified; points to cccbdb.nist.gov. HCN and H2CO are the real out-of-sample tests.
