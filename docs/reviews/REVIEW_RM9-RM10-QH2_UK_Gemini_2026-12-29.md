# REVIEW UK | Gemini | RM-9, RM-10, QuantumH2 v0.1 | 2026-12-29

Saved by Claude (condensed) from https://gemini.google.com/app/172d43c3e859eed6 . Input doc INPUT_GeminiUK_2026-12-29.

## Scores (rigor/reproducibility, physical realism -> overall)
- RM-9: 9, 3 -> 5
- RM-10: 9, 4 -> 5
- QuantumH2 v0.1: 9, 6 -> 7
- WHOLE: 9, 4 -> 5 ("held back solely by physical realism of the classical reactive potential")

## Key points
- RM-9 box (0.277 g/cm3, 1500 K) is ~2-3 GPa, far above combustion regimes; R and P not meeting in 52 ps is not by itself unphysical (full equilibration likely ns).
- BUT the same 77 H2 pairs frozen for 49.8 ps at 1500 K is unphysical: real H2+OH barrier ~0.15-0.20 eV (Boltzmann factor 0.2-0.3 at kT 0.129 eV) -> points at a too-high H2+OH abstraction barrier in the force law, and/or cooling-phase trap.
- RM-10: Burgess 2016 (10.6028/jres.121.005) verified to exist; Halpern & Glendening 10.1063/1.1756858 cited; ATcT 1.222 values unverified this turn but sensible. HO2/H2O2 curvature up to 15-16% soft; torsion barriers 21-36% low.
- Real barriers: H+O2 -> HO2 barrierless; H+O2 -> O+OH endothermic ~0.72 eV; HO2+H radical-radical ~0-0.1 eV.
- QuantumH2 v0.1: STO-3G minimum re 0.734865 A, E -1.137306 Eh agrees with literature (~0.735 A, -1.1373 Eh); De 5.555 eV overbinds by ~17% vs 4.747 eV (minimal basis, expected).
- Two-qubit hardware test is a hardware smoke test, not a chemistry test (exact 1-qubit problem needs no 2-qubit gates). Proposed PASS: mitigated <H> within 1.6 mEh of FCI/STO-3G at 0.735 A and one stretched point; SEM <= 0.5 mEh within 20 QPU s; no |<P>| > 1+3 sigma; raw bitstrings, calibration and mitigation logged with hashes. Heron error rates unverified.

## Findings
- P0 spurious secondary O-O minima at ~1.79 A outside the 1.60 A census (RM-10). (Claude: TA's v0.8 removes these on the tested scans.)
- P0 frozen 77 H2 pairs / non-convergence (RM-9). (Claude: TB measured the constrained H2+OH transfer at ~1.07 eV vs ~0.24 eV published.)
- P1 soft HO2/H2O2 curvature and torsions; no verified transition-state barriers.
- P2 STO-3G overbinding should not be used to refit ReactiveMD H-H; single paired seed.

## Next experiment (Gemini)
Registered barrier scans for H2+OH -> H2O+H, H+O2 -> O+OH, HO2+H, plus relaxed O-O scans, BEFORE another long box run: match barrier heights, not just well depths.
