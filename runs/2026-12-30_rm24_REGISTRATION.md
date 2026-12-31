# RM-24 | BA | Electronic statistics and product vibration

Local freeze on 2026-12-30 against 2d8db97c21977fe142944b277604b79fa93eea67.
Hash this file before running any RM-24 paths or scores. RM-23 results are
known. The independent legacy RM-15 replay can run in parallel.

Predict FAIL. O + N2 will be inside the band and N + O2 above it.
Expect some retained NO below harmonic ZPE, particularly for O + N2.
No fitting, path exclusions, energy injections or clock changes.

Reproduce the entire registered RM-23 sample with law 15. Use its pinned
registration aec9259a206a9cf6d8be761be16fbadbae5c01650d4c0ed5ba546c089de65b81,
unchanged Python launches and native integration, ordered raw digest
e13c5ba3673c02df56c206ef9408642d8d35668af0ce39c3d25840b80cd917dd,
90,000 case 6 and 30,000 case 7 paths. Require identical four RM-23
tables. Reuse the raw paths for scoring, replay every success to recover
its endpoint and check against its original row. Keep all nonhits in the
denominator. Retain RM-23 h, g, flux, 30 delete groups index mod 30,
proposal temperatures and targets 2000, 2500 and 3000 K.

Primary single-sheet convention for the unlabelled classical surface
* 6, O(3P) + N2(X) -> NO + N. Model one lower triplet 3A''.
  Use 3/Q where Q = 5 + 3 exp(-227.8/T) + exp(-326.6/T).
  For a reproducible rational, evaluate Q with Decimal precision 60,
  round Q to 12 decimal places nearest even, then divide exactly.
  N2 ground electronic weight 1. Koner et al. 10.1039/D0CP02509G eq 9.
* 7, N(4S) + O2(X) -> NO + O. Model one lower doublet 2A'.
  Use 2/(4*3) = 1/6. San Vicente Veliz et al. 10.1039/C9CP06085E
  after eq 6. No extra target factor. The launch covers both O atoms.
* Also report the equal-dynamics two-sheet proxy 6/Q and (2+4)/12,
  including 3A' and 4A' respectively. This cannot change the decision.

Apply the fractions to the thermal success numerator, never to its
normalizer. Lift binary64 h*g values to exact rationals before weighting.
Flux and thermal sampling remain off-ledger. Compute k, jackknife sampling
SE, reference, ratio and reactive ESS. Baulch et al. 10.1063/1.1748524
pp. 814 and 1132, cm^3 molecule^-1 s^-1, T in K. Case 6 uses
3.0e-10 exp(-38400/T), case 7 uses 9.7e-15 T^1.01 exp(-3120/T).
PASS iff the factors were specified in advance and BOTH primary
2500 K point ratios are in [1/3,3] inclusive. No slope or ZPE gate.

For the sustained pair at the last tick, compute centered R = p + J.
Use reduced-mass radial relative kinetic energy (project onto the
internuclear axis, excluding COM and rotation) plus isolated switched
pair potential relative to the published law-15 well bottom -De.
Compare strictly below hc omega_e / 2 using exact SI h,c,e and NO
1904.204 cm^-1 or N2 2358.57 cm^-1 from NIST WebBook ground states.
Use integer radii as in the potential. No deletion or floor correction.
Report raw sub-threshold / hits and thermal sub-threshold weighted hits /
weighted hits by case and T, NA if empty. Both forward successes are NO.
N2 products are inapplicable. Never treat unreacted N2 as a product.

On failure freeze RM-24b separately before trying an entrance restriction.
The old kinetic and legacy regression runs are controls, never new fits.
