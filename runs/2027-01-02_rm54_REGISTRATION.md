# RM-54 | Valence screening and transfer

QC, 2027-01-02c. Prospective local commitment before writing law 32 or
running any predicted result. No independent timestamp. PR 151 archive
b1fdb715167c079d123e619f4551e255512cec5d (the short b1fdb71 in the brief,
not the unresolvable b1fdb718) plus git am of PC from 33ca732.
Patch SHA-256 ac1383211bc93726b598740e58f4ed2148d57318ddf7dd5dd93d6bdce5a4fba1.
Prior RM-44, RM-48, RM-51 and PF outcomes are known. This is development
and regression, with no new claim of blindness. Use only VALENCE_SCREEN
32, 0x434D001F. No edit to laws 27–31. At most 14,400 CPU seconds total.

## Order and design

1. Reconstruct PF on 31. Its condensed review has no coordinate file,
   optimizer or complete mutant diffs. Also inspect the separate terms
   and limiting cases of 28 and 29. Test partial contacts, both sides
   of the temperature-dependent preparation and the wrapper on 31.
   Report exactly what mutants were executed and any provenance gap.
2. Develop a continuous local correction on the law-28 kernel. Refit
   the isolated quartet to the trans and cis basin data used in RM-51,
   replacing the law-31 pair swap. Distinguish available valence from
   mere proximity. Keep derivatives of screening. CO entry may reuse
   the law-31 entry term. Ammonia contains no CO. RM-51's accounting
   indicates competition for H like carbon, independent of the quartet.
   Test transferring the C-H-H shared-H coefficient to N-H-H, with no
   optimization against any RM-51 height. Do not tune to RM-44.
   Development can use the two known PF failure cuts, acid energies,
   isolated HOCO geometries, dissociation, gradients and controls.
   Document such exposure. Hash the final model before full scoring,
   then no retuning. Retain failures and distinguish any software rerun.
3. Evaluate all four gates below on that one model. PASS requires all
   four including completeness, unrounded decisions and inclusive limits.
   Also replay partial contacts, conservation, site preparation, ledger,
   isolated HOCO and native-free regression tests. No use of dynamics
   to infer rates. All evaluations via mixed.neighbours on a 20 Å cube,
   Q32 positions, Q59 potential, exact integer kicks, seed 7 and 2000 K
   label unless specifically probing preparation. External optimization
   alone uses real coordinates. Check net kick exactly. Use 96.48533212331
   kJ/mol/eV and 4.184 kJ/kcal for energy conversions except RM-44 as below.

## A. Relaxed spectator cuts

Use isolated relaxed trans-HOCO (atom order C, terminal O, hydroxyl O,
hydroxyl H) plus independently relaxed H2 or H as the zero. Start with
the planar RM-51 trans geometry. Put H2 end-on along the exterior
bisector opposite the two C-O unit vectors, and H beyond the hydroxyl
H on the O-H axis. Sample separations of the near H from C at 1.10
through 2.10 Å and of H from hydroxyl H at 0.80 through 1.70 Å, every
0.025 Å, plus a detached point at 3 Å. Include PF's 1.45 and 1.20 Å.
Report rigid and relaxed results. At each distance fix the attack axis
and the two defining sites (rigid-body gauge and one distance), relax
every other coordinate independently from the rigid start by RM-51
L-BFGS-B. Also release all coordinates from each rigid start and the
deepest constrained encounter. Use max absolute central derivative
<= 0.002 eV/Å on free coordinates at 2^-14 Å. Keep all attempted
results and flag nonstationary endpoints. Include any lower sampled
encounter as a conservative veto even if not converged.

Require no encounter > 0.100 eV below its zero on either relaxed cut.
Count extra links too. Include configurations keeping the original
HOCO links (and H-H for H2), also ambiguous distorted cases unless
there is a clear chemical conversion. Tabulate product channels such
as H2 + CO2 after O-H cleavage separately, never silently omit them
or count a true transfer as a spectator well. If there is no converged
encounter anywhere on a cut, mark incomplete. Sampling cannot certify
global absence. Check the old failure and report deviations from PF.

## B. Acid bond energies

Relax syn and anti starts constructed from both HOCO orientations with
H or staggered methyl on the exterior bisector. Use C-H 1.10 Å and C-C
1.51 Å. Also perturb out of plane. Relax CH3 separately from trigonal
and pyramidal starts. Use the lowest stationary correct tree for each
acid and methyl, and the relaxed trans radical from A. Use the same
unconstrained solver and residual as A. Positive BDE = V(trans-HOCO)
+ V(R) - V(RCOOH). Require each absolute relative error <= 10%.
Use gas-phase formation enthalpies at 298.15 K in kJ/mol, H 217.998,
CH3 146.482, trans-HOCO -184.10, syn formic acid -378.30, syn acetic
acid -432.59. Targets are 412.198 and 394.972 divided by 96.48533212331
in eV. B. Ruscic and D. H. Bross, ATcT thermochemical network v1.202
(2024), https://doi.org/10.17038/CSE/2440256 and
https://atct.anl.gov/Thermochemical%20Data/version%201.202/ .
These are thermochemical proxies, with no ZPE or thermal conversion
of the simulated static depths. Failure to retain an identity fails B.

## C. RM-51 barrier panel

Reuse runs/2027-01-02_rm51_REGISTRATION.md (481e3e2c…) including all
11 electronic references, DOI locators, site IDs, common water saddle,
separate zeros, residual, dual-step index, direct curvature and both
downhill link checks. Rerun experiments/rm51.py's paths and primary
48 trials with 32 replacing only the evaluated model. Also run the
interior and recovery follow-ups and both HOCO well checks. The
primary gate is complete verified saddles and equal-row MAE <= 3
kcal/mol on each of the two eight-row sets (requested EO EH NO NH
WO WH MO CO and out-of-fit EO EH NO NH MO OO MH EN). Report maxima
and the prior 6 kcal/mol check separately. Give fresh-six and all-11
diagnostics. Do not count a constrained maximum, missing row, or a
recovery trial as a primary saddle. For incomplete sets give known
absolute error sum divided by full count as a lower bound. Show path
scores independently and report the effect on NH explicitly.
Unchanged replay source SHA-256
5b9fd5917c020c958b66491ee4c8dd094bac125b3122afd1b7e66a5060721964.

## D. RM-44 atomization

Reuse runs/2027-01-01_rm44_REGISTRATION.md (d6a0f8bc…) and the exact
experiments/rm44.py definitions, references, SI conversion, five starts,
descent, census, all cut costs, residual and winner. Require all eight
retained and unweighted MAPE <= 5%. Report worst and separate N2 and CO
controls without a vote. Unchanged replay source SHA-256
c00de43c2ad8a62ca4686013e588668c65910cee9b9827eac9595ea02f276816.
