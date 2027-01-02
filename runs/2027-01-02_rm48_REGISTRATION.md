# RM-48 | Local CO chemistry | OB, 2027-01-02a

Base 61d08a3 and both NA/NB patches from 3870a0b. Freeze this protocol
before running even the historical probes. The NF review is condensed and
gives no coordinates, grid or solver. First reconstruct its known results
under 27/28. Those measurements inform the design. Then freeze one candidate
by SHA-256 before evaluating it. Use only law 31, 0x434D001E, built on
ABSTRACTION (29). No parameter selection on the candidate outcomes.
Use a single CPU, 14,400 CPU s total ceiling. An incomplete gate cannot pass.

## Static protocol

Use mixed.neighbours, 20 Å cube, seed 7, 2000 K, integer positions and
evaluations. Report electronic potential differences. Use 96.48533212331
kJ/mol per eV and 4.184 kJ/kcal. Report depths positive below fragments.
For trans-HOCO start with the trans geometry of hoco_path.PATH_PARAMS,
also check the rounded Li geometry. Relax by RM-44 Search.descend, require
max finite-difference residual <= 0.002 eV/Å, a trans arrangement and two
CO links plus OH. Use the first start for the decision. Subtract separate,
relaxed CO and OH minima. Report the H + CO2 comparison, pair vs inherited
correction, forces, and an HCOOH diagnostic outside this energy gate.
Measure HCOOH contamination by the net chain + motif contribution with a
fully bonded extra C-H. Require it to vanish at that geometry.

For X = C, N, H approach C of CO collinearly. For each X-C separation
3.000 to 1.000 Å in steps of 0.005 Å minimize the CO length on [1.00,1.50]
Å by deterministic scalar search. Take the lowest point in the inner
X-C interval [1.00,1.50] Å. Measure the highest energy on approach from
3 Å through that point, including the zero asymptote. For H also relax the
inner minimum with Search.descend and require the H-C-O tree and the same
residual ceiling. Compare against relaxed separated CO, never a frozen cut.
Cross-check a rigid CO scan at 1.128323 Å and finer or bent probes as
diagnostics. A radial cut tests the reported entrance obstruction. It does
not establish a global saddle, angular accuracy, a rate or a lifetime.

## Decisions (conjunction)

1. Trans depth within 5 kcal/mol of 29.59, Li et al., JCP 136, 041103
   (2012), Fig. 1, https://doi.org/10.1063/1.3680256 . The inherited
   HOCO path was fitted to this datum. This is recovery of calibration.
2. H entrance and relaxed HCO depth each within 0.2 eV of 1138 and 6737
   cm^-1 times 0.0001239841984332 eV cm, respectively. Stoecklin et al.,
   MNRAS 475 (2018), Table 1 PES row, https://doi.org/10.1093/mnras/stx3348 .
   Use the electronic saddle and dissociation energy, excluding ZPE.
3. C and N entrance barriers each <= 0.2 eV.
4. Replay RM-44 for all eight panel molecules with unchanged five starts,
   label matching, finite differences, cut rule, selection and references.
   All eight retained, unrounded MAPE < 10% and worst absolute percentage
   error < 25%. Include both diatomic controls. This is regression on
   the original held-out panel, whose earlier scores are already known.
5. Rerun the RM-47 methane path search on both 29 and 31. For each of OH,
   H and O the absolute error of the interpolated path peak against the
   original reference must not increase at the published 9 decimal places
   in kcal/mol. Compare trace hashes. No rate gate.
6. Native-free behavior checks including derivative, ledger and separation
   checks. Four independent law-28 mutants must each break a physical
   assertion without any file digest check. M1 changes sigma 3940 to 3600,
   M3 drops s[f] on competing demand, M5 excludes CC instead of CO from
   OH competition, M7 changes start's N-1 to N. Confirm the clean control.
