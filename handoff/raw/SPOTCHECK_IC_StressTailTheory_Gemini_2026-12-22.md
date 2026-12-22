# Spot-check: RESEARCH_StressTailTheory_Gemini_2026-12-22 (brief IC), by Claude, 2026-12-22

Source: Drive doc 1RpvNCHbJcD88DYhYXzNnnS6w66pSbk95tpwTzxb0B-g (04_Research_Notes), saved by Gemini.

Verdict: background only; do not use its numbers.

1. By its own labels every tail equation and every lattice-gas citation is NOT VERIFIED. Only the
   Lowe & Frenkel (1995) VACF statement is marked verified.
2. Its amplitude A = (k_B T / rho) / (8 pi nu) at d = 1/4 (0.0150 / 0.0141) omits the lattice-gas
   convective factor g(d). Gemini flags this itself (item 2 of its uncertainty list). Our own tail
   templates (PR 38, PR 53) already use the exact static vertices g/rho and v, and PR 53 showed by a
   unit test and measurement (1.014 ± 0.020) that these vertices are exact. With g(1/4) = 1/3 the
   amplitude falls by about 1/9, to about 0.0016.
3. So its claim that the tail explains 0.010 to 0.021 of the 0.039 viscosity excess is not supported. The
   registered closure tests CC-v1 to CF-v1 already account for about 97% of the finite-lag excess
   through short-time kinetic (pair, triplet) correlations, not the long-time tail.
4. Gamma = nu: correct for the longitudinal momentum diffusivity (2 - 2/D) nu + zeta with D = 2 and zeta = 0,
   but sound amplitude damping is usually written as half of that. The convention must be fixed before
   any number is used.
Useful pointer kept: Brito & Ernst (1991) and van der Hoef & Frenkel (1990, 1992) as the primary sources
for a lattice-gas tail amplitude. A follow-up needs page-level quotes.
