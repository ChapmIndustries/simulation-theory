# UM | Gemini review of RM-11, RM-12 and QuantumH2 v0.2

Saved by Claude from https://gemini.google.com/app/2e1226142fa435c8 on 2026-12-29 (8 PM ET run). Condensed; full text in the chat.

Scores: RM-11 7.5, RM-12 9.0, QuantumH2 v0.2 8.5, WHOLE 8.3.

Barrier table (deliverable 1), with Gemini's own verification marks:
- H2+OH -> H2O+H: classical barrier 0.244 eV (CCSD(T)), 0.246 (jChS, Barone et al. 2021, DOI 10.1021/acs.jctc.1c00406), reaction energy about -0.70 eV. Baulch et al. 2005 (DOI 10.1063/1.1748524) k = 3.6e-16 T^1.52 exp(-1740/T).
- H+O2 -> O+OH: about 0.72 eV; reaction energy +0.706 eV from ATcT (saddle not independently retrieved).
- O+H2 -> OH+H: 0.54-0.58 eV (unverified); +0.067 eV from ATcT.
- HO2+H -> 2OH: no external barrier (singlet route via HOOH*); Ea +0.06 eV.
- HO2+H -> H2+O2: submerged (unverified).
- HO2+OH -> H2O+O2: submerged triplet saddle; high-T Ea 0.76 eV.
- H+O2(+M) -> HO2: barrierless; Walch et al. 1988 DOI 10.1063/1.454466 (taken from RM-11, unverified by Gemini).

Judgments:
- RM-11: isolated energies excellent, but v0.8 opened H+O2 addition with zero crest and the 1500 K redraws act as a fast third body, so HO2 is stabilised and piles up.
- RM-12: rules out spatial isolation (1,151 H2/OH encounters, 0 crossings); model barrier 1.069 eV with the wrong sign (+0.124 eV uphill vs -0.70 eV real).
- Single most important force change: an O-H-H transfer correction calibrated to the 0.24 eV saddle and -0.70 eV exothermicity. (VA's TRANSFER law in ReactiveMD v0.9 does this for the forward crest; RM-13 still FAIL.)
- QuantumH2 v0.2: offline PASS sound; HOLD hardware until live calibration on the chosen pair and a confirmed QPU cap under 20 s.

P0: fix H2+OH barrier and sign; no longer bath runs until a matched four-atom collision test passes.
P1: trace HO2 formation/loss against redraw timing across bath intervals (VB did this as RM-14); dedicated scans of H+O2 -> O+OH and O+H2 -> OH+H.
P2: live calibration before QuantumH2 hardware; keep strict census plus buffered bond lifetimes.
