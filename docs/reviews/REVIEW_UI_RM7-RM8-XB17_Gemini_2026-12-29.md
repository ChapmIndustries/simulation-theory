# UI | Gemini review of RM-7, RM-8, XB-17 + reference data + STO-3G H2 | saved by Claude

Chat: https://gemini.google.com/app/ae185ffb2e1808c3 (collected 2026-12-29 12 PM ET run; condensed by Claude).

## Scores
RM-7 5, RM-8 8, XB-17 9, WHOLE 7.

## Key points
1. RM-7: a ~2-5 ps hold at 0.277 g/cm3, 1500 K is not expected to reach water majority even in real H2/O2 chemistry (radical chain + three-body recombination); kinetic trapping of H2 (77-80 of 128) is plausible. Separate kinetics from potential error with reactant- and product-side starts at matched density and longer holds (50-100 ps) or a hot pre-equilibration ladder. HO2 shares (9.7 / 20.0 molecules, 15-31% of O) are NOT physical vs forecast 8e-10: the potential over-stabilises H-O-O or blocks HO2 consumption.
2. Reference data (Gemini marks bond lengths etc. unverified): H2O2 HO-OH D0 203.976 +- 0.039 kJ/mol (ATcT); HO2 H-OO 48.02 kcal/mol, HO-O 64.16 kcal/mol (ATcT 1.122); HO2 atomization 694.85 +- 0.56 kJ/mol; H2 D0 4.478 eV, re 0.741 A; angle HOO 94.8 deg. O2/OH/H2O values not retrieved.
3. STO-3G H2: E ~ -1.137 Ha near 0.735 A. A 1-qubit tapered Hamiltonian (Bravyi et al. arXiv:1701.08213) is only a readout/single-qubit calibration; O'Malley et al. PRX 6, 031007 (arXiv:1512.06860) used 2 qubits. Recommend >= 2 qubits with an entangling gate for a meaningful hardware test.
4. RM-8: validator agreement and reversibility strong. Caveat: the 3.942x headline compares native v0.6 to Python v0.4; the native forced-8 control gives only 1.443x, and local substeps saved 12.81% of atom substeps.
5. XB-17: moving-third-stroke model sound; the 8 radii share one deterministic wave family, so it is an exact explanation, not 48 independent trials.

## Priorities
- P0 bidirectional NVT runs + longer holds (done by SA/RM-9); re-parameterise v0.7 against ATcT BDEs to remove the HO2 trap.
- P1 native-vs-native adaptive timing with CPU affinity; hardware H2 test with >= 2 qubits.
- P2 XB-17 independent launch conditions.
