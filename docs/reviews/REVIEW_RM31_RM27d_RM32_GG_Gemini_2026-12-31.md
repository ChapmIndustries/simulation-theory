# GG | Gemini review of RM-31, RM-27d and RM-32

Saved by Claude from https://gemini.google.com/app/d800cdd7a939c402 (2026-12-31, collected in the 4 PM ET run). Material was pasted into the chat (Gemini cannot read the repo). Gemini marked numbers [verified] or [recalled]; Claude has not independently checked the DOIs.

| Run | physical soundness | method | interpretation | WHOLE |
|---|---|---|---|---|
| RM-31 (law 21) | 7 | 9 | 8 | 8 |
| RM-27d (law 20) | 8 | 9 | 8 | 8 |
| RM-32 (law 16 box) | 6 | 8 | 9 | 7 |

Key points:
- RM-31: no P0; balance defect 14.67 -> 1.121 fixed. P1 forward N+O2 Ea 47% too steep. Gemini's diagnosis: the single 0.55 eV barrier matches the 4A' surface (Sayos et al. 2002, J. Chem. Phys. 117, 670, doi 10.1063/1.1483853: 2A' 0.299 eV, 4A' 0.557 eV; Bose and Candler 1997, doi 10.1063/1.475132). Effective Ea from the Baulch values used here: 0.48 eV target vs 0.71 eV law 21. Suggested fix: barrier toward 0.30-0.35 eV, or carry two surfaces. (GB's law 22 doublet/quartet surfaces took the two-surface route and cut the slope error to 14.6%.)
- RM-27d: no P0. P1: the 1000 fs median-lifetime gate at 1000 K was too tight; picosecond HOCO* lifetimes at 1000 K are normal [recalled]; suggests a 2-3 ps gate at 1000 K. Joshi-Wang k(T) = 1.57e5 T^2.18 exp(-9030/T) cm3 mol-1 s-1 [verified per Gemini].
- RM-32: P0 temperature runaway invalidates equilibrium comparison; keep as heating control. Equilibrium NO mole fraction in 1 atm air ~2.2-2.4% at 2500 K and ~4.2-4.4% at 3000 K [recalled]. Real relaxation is ms (2500 K) to tens-hundreds of microseconds (3000 K), far longer than the ps boxes. A temperature-held box with a local bath on law 21 is the right next test (GA/RM-33 did this).
