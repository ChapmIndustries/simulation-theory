# REVIEW UQ | Gemini | RM-15 fairness, H+HO2 branching, QuantumHeH v0.2 | 2026-12-30 (saved by Claude)

Chat: https://gemini.google.com/app/3fd6f5558652adf9 (condensed by Claude; Gemini's magnitudes marked unverified are its own).

## 1. Is 1500 K QCT vs Baulch/FFCM-1 fair?
No: a useful diagnostic gate, not apples-to-apples. Omitted: ZPE (and ZPE leakage), tunnelling, electronic degeneracy/spin
surfaces, third body M, and a fixed 200 fs product clock. Per channel (direction if corrected):
1 H2+OH (2.88): stays high or rises (tunnelling +1.1-1.5x; broad angular cone). 2 O+H2 (1.59): +-2-3x depending on spin factor.
3 H+O2->OH+O: one hit, unconstrained (~1.7e5 draws needed). 4 H+HO2->2OH (0.156): 200 fs deadline traps HOOH* and H2O+O; longer clock
+1.5-3x. 5 H+HO2->H2+O2 (1.07): +-2x spin weight. 6 OH+HO2 (2.09): missing submerged complex, 21 deadline cases. 7 H+O2->HO2*:
200 fs residence vs k_inf is NOT comparable to finite-pressure k(T); relabel as a capture/entrance-flux diagnostic.

## 2. Real H+HO2 branching
Baulch 2005 (doi:10.1063/1.1748524) extrapolated: 2OH:(H2+O2) 5.27:1; Tsang & Hampson 1986 (300-2500 K): 3.89:1; H2O+O minor (<5-10%,
unverified). RM-15 model: 0.77:1. Cause: not the entrance crest (rise 0.000 eV on all addition tracks); energy flow from the
O-H formation into O-O fission is poor (30/224 inner contacts give 2OH; trapped HOOH chains and H2O+O at the deadline), and the flat
abstraction cone (channel 5) competes.

## 3. QuantumHeH v0.2
Rigorous, and dead as a hardware candidate (0/512 pass; the Cauchy-Schwarz bound needs >= 59,945 shots > 20 s cap). STO-3G bias
16 mEh dwarfs the 1.6 mEh target anyway. Recommend pivoting the Heron QPU budget to the phase-sensitive lattice-gauge walk.

## 4. Scores
RM-15 7; QuantumHeH v0.2 9; **WHOLE 7.5**.
- P0 H+HO2: longer residence test (1-2 ps) to classify trapped deadline graphs; a local 4-site coupling term that channels O-H
  formation into O-O elongation (vanishing at isolated wells), not a lower HOOH dissociation energy.
- P0 keep HeH v0.2 on HOLD; archive as negative-result benchmark; spend QPU on the gauge walk.
- P1 in-range references for channels 4/5 (Tsang-Hampson / FFCM-1); document electronic degeneracy ratios (2, 4, 5).
- P1 channel 7: explicit collider M or relabel as capture diagnostic.
- P2 energy-stratified sampler for channel 3; narrower angular acceptance for channels 1 and 5.
