# UC | Gemini physics/chemistry review of ReactiveMD v0.2, RM-2, XB-14 | saved by Claude 2026-12-29

Chat: https://gemini.google.com/app/9e5cfe2c6bf8083e (input Doc INPUT_GeminiUC_2026-12-28).
Condensed by Claude; numbers and scores as Gemini gave them. Gemini notes its
Drive read truncated at XB-14 "Which energy is stored?"; XB-15 not seen.

## Scores
Bit-exact discipline 9.5; water minimum and vibrations 8.5; energy conservation
under stress 4.0; real-chemistry fidelity (H2/O2) 5.5; radiation-recoil (XB-14)
7.5. **WHOLE 7.0.**

## (1) Water
Bend 1589.293 (-0.36%), sym 3711.439 (+1.49%), asym 3765.523 (+0.25%) cm^-1 vs
1595/3657/3756. Splitting 54 vs 99 cm^-1: v0.2 has no stretch-stretch cross term
(f_rr' ~ -0.10 mdyn/A in real water); comparing harmonic Hessian to anharmonic
fundamentals adds to the nu1 overshoot. Atomization pinned at 2 De(OH) = 9.242 eV
vs real De ~10.08 eV (0.84 eV short). Angle term: same (cos - cos0)^2 core as
Stillinger-Weber, rational regularisation is sound; unlike REBO/ReaxFF it sits
outside the bond order, so over-coordinated O (H3O+-like) is over-penalised.

## (2) Hot-H energy failure (RM-2 G3b)
Most likely cause: time-step resolution of one close core collision (atoms 6 and
13, 0.148 -> 0.083 A in tick 18530); substep replay shows clean O(dt^2)
(5.39, 0.91, 0.215, 0.053, 0.013 eV). Rounding (~1e-18 eV) and switch tables
ruled out. Cheapest decisive test: isolated pair bounce at dt/1..16 vs analytic
Morse. **Independently agrees with PB's RM-3 result (PASS at dt/8, FAIL at dt/4).**

## (3) Real equilibrium for 2:1 H2:O2 at ~1 bar (approximate, no live CEA run; unverified)
<2000 K ~all H2O; ~3000 K H2O 55-65%, OH and H2 10-15% each, few % H, O2, O;
3500-4500 K radicals overtake H2O, H most abundant near 3800-4000 K; >5000 K
mostly H and O. Model can do bent water, diatomic dissociation, qualitative
high-T breakup; cannot do HO2/H2O2, spin states, ZPE / quantum heat capacity;
dense-gas dimer counts need the shell term.

## (4) Recoil identity
"Recoil = minus radiated field momentum" is NOT exact on a periodic lattice:
add boundary stress flux, longitudinal near-field (wake) momentum and discrete
translation remainder terms. (XB-15 not read.)

## Findings
- P0: fix the G3b single-tick collision blowup (smaller dt or core-wall substepper). -> done as research by PB (RM-3, dt/8 substeps); not yet in the accepted-block law.
- P1: equilibrium predictor must include unbound attractive shell pairs (1.10-1.70 A). -> PB shell-aware predictions within 0.50%.
- P2: add stretch-stretch coupling; write the full momentum ledger for XB-14/15.

References Gemini says it checked: NIST-JANAF 4th ed. 1998; NASA/TP-2002-211556;
Senftle et al. 10.1146/annurev-matsci-071312-121610 (Claude: that DOI is the
2013 Annu. Rev. Mater. Res. reactive-potentials review; not opened here).
