# RM-46 | CH4 abstraction on unmodified VALENCE_CHEMISTRY

ME · 2027-01-01 · 55ac74463812ed1ca48ac66097da7169f2c778d2 plus LB records from b6c2c1d.
Freeze these bytes with SHA-256 before any RM-46 calculation. This is a prospective
test of an explanation of known RM-41 observations. The brief disclosed the rates.
The LB report, including exploratory collinear peaks, was read before registration.
The new search is independent of its trajectory and scan code. There is no blind
prediction of new kinetics.

## Prediction and decision

At T = 1500 K predict the RM-41 multiplicative rate errors, k27 / kBaulch, for
X = OH, H, O(³P), each within a factor two from the classical barrier error alone.
Use P = exp[−(B27 − Bref)/(RT)], R = 8.31446261815324/4184 kcal mol⁻¹ K⁻¹,
1 eV per particle = 96485.33212331002/4184 kcal/mol. No intercept, prefactor,
tunnelling, spin weight, threshold tuning, alternate zero or fitted correction.
Use separated equilibrium reactants and these published forward benchmarks
(kcal/mol, no ZPE correction), fixed to the same choices as LB.

* OH 6.30, Gruber & Czakó, 10.1039/D0CP02560G, Table 1, HA TS.
* H 14.82, de Carvalho et al., 10.1007/s00894-026-06930-1, CCSD(T).
* O 14.081282, Czakó & Bowman, 10.1073/pnas.1202307109, Fig. 3, 4925 cm⁻¹.

Read the LB rates and check against the 12 waves. Each detected channel passes
iff 0.5 ≤ P / (k27 / kBaulch) ≤ 2 using the reported central ratio. No credit
for timeouts. For zero hits, U95 = (scale / kBaulch) [1 − 0.05^(1/n)].
If P/2 > U95, fail. Otherwise report compatible but untested, never a point
pass. A point match to zero is undefined. Overall FAIL if any channel fails,
PASS only with three passes, INCONCLUSIVE otherwise. Wilson 95% intervals,
worst-case unresolved assignments, predicted counts and zero probabilities are
diagnostics only. The apparent Arrhenius slopes do not enter this test.

## Prospective path definition

Use only law 27 (0x434D001A) through valence.evaluate with mixed.neighbours,
27 Å periodic box, seed 0, temperature tag 2000 (no N). Coordinates and energy
are integers on the contract grids. Floating geometry proposals and reports stay
outside state. No dynamics, ledger transitions or new law. Time cap 10800 CPU s.

* Direct C–H*–X collinear abstraction, other three CH arms tetrahedral with a
  common length, incoming OH at 0.96966 Å and the law's water angle. Let r = CH*
  and s = H*X. Relax isolated methane, then scan the inner CH well at fixed s,
  r in [1.04,1.24] Å, spectator CH at the methane optimum. Use s spacing ≤0.005 Å
  from 1.90 to 1.56 (OH), 1.24 (H), 1.40 (O). Refine the largest interior maximum
  in s with nested minimization in r. These windows use the known LB entry region.
* Independently search two-dimensional (r,s) grids at 0.02 and 0.01 Å by
  four-neighbour minimum-maximum energy connectivity. Cover r = 1.04 to 2.00,
  s = 0.70 (H) or 0.90 (O, OH) to 1.90. Relax the common spectator CH length
  for the methane fragment at each grid r in [1.05,1.09] Å. Link the optimized
  entry to the fine grid at its last s and find the minimax continuation to
  detached methyl plus HX (H2O for OH). Extend to 3 Å separation in the breaking
  or forming distance at both ends and verify independent fragment energies and
  product identity. Include all connecting segments. Densify the joined path
  to ≤0.001 Å per step in r,s, re-evaluating the law even between mesh points.
* B27 is the maximum on this complete joined path minus the reactant energy.
  Report both independent full-grid maxima and any competing higher exit peak.
  Use the actual highest sampled geometry as a constrained TS proxy. Check
  angular sensitivity, spectator relaxation near the peak, and the energy split
  into fragment distortion, association and nonadditivity as diagnostics only.
  Compare distances and angles against published saddles. Do not claim a global
  saddle or unconstrained path. If a path cannot be connected or checked, mark
  that channel unresolved and do not promote the prediction to PASS.
