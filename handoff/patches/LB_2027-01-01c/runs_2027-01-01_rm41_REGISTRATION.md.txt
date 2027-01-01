# RM-41 | LB | Methane abstraction on VALENCE_CHEMISTRY

Local prospective registration, 2027-01-01, for task LB at
9e7c857ac8bab99380da72699d18327afbd90c72 (PR 151 branch).
Law 27, 0x434D001A. No changes to the dynamics. Its existing equilibrium
benchmark, contract and implementation are known. No RM-41 launches,
barrier evaluations or pilots before hashing this file. No independent
timestamp. The hash will be checked before production.

## Prediction and decisions

Test the joint prediction that each channel passes both tests. Baulch et al.,
J. Phys. Chem. Ref. Data 34 (2005), Table 4.1, DOI 10.1063/1.1748524
for each entry. T in kelvin, k = A T^n exp(-C/T) in cm^3 molecule^-1 s^-1.

| j | CH4 partner | products | A | n | C (K) | range (K) | page |
|---|---|---|---|---|---|---|---|
| 0 | OH | CH3 + H2O | 2.27e-18 | 2.18 | 1350 | 250–2400 | 783 |
| 1 | H | CH3 + H2 | 1.02e-18 | 2.50 | 4825 | 350–2500 | 781 |
| 2 | O(3P) | CH3 + OH | 7.3e-19 | 2.50 | 3310 | 400–2500 | 778 |

Use 1000, 1500 and 2000 K (indices l=0,1,2). Require k(1500)/k_ref(1500)
in [1/3,3]. For both simulated and reference triplets fit ln k against
1/T by unweighted least squares with intercept. Ea = -R times slope.
Require |Ea/Ea_ref - 1| <= 0.5. Both bounds inclusive. A missing or
nonpositive rate fails any test requiring it. In particular a zero count
gives zero point rate and no fitted slope. No pseudocounts, uncertainty
rescue or substituted slopes. Report binomial intervals, exact one-sided
95% upper limits for zero counts and unresolved fractions separately.

## Independent classical QCT

* Use seed 41010127000000 + 1000000*j + 100000*l + i for zero-based
  within-cell i. Python Random with no shared draws between launches.
  No bath, quantum offsets, temperature rescaling, spin or symmetry factors.
  Keep the legal 2000 K nitrogen preparation label throughout. There is
  no N in these frames. Thermalize using the actual requested T.
* Generate methane in the connected inner basin. Draw four independent
  isotropic CH arms with r^2 dr, r < 1.40 Å, require all H–H > 1.40 Å
  (exclude overlapping TRANSFER wells) and the CH4 star. Weight by the
  full integer law-27 Boltzmann potential at T. Use rejection from independent
  radial envelopes based on repulsion minus the saturated CH attraction,
  piecewise lower bounds and a final joint Boltzmann correction. Abort on
  an envelope breach. Sample inner OH by the existing H/O radial rule
  (<1.30 Å). Draw Cartesian Maxwell velocities for each fragment removing
  only its COM velocity. Use the law masses.
* Uniform area disk, B = 4.5 Å for OH and 3.6 Å for either atom.
  Uniform azimuth, incoming energy from flux Gamma(2,kBT), opposing COM
  velocities. Launch on a 5.8 Å COM sphere in a 27 Å cube. Require
  disjoint neighbour graphs at launch. Round to the position and momentum
  lattices, remove total momentum residual, subtract the first half-kick.
  Use the existing law-27 integer native driver with Python cross-checks
  and the raw energy/work wire. Require exact total momentum and work
  identities. Report peak energy drift and count above 0.01 eV. No
  selective deletion. A genuine integration or parity failure stops the
  experiment for investigation.
* Inspect at multiples of 1024 fine ticks (~10.18 fs). Score separated
  products only for an exact CH3 star plus the target molecule, allowing
  equivalent H permutations. Require the same two components with the
  correct bonds at two consecutive inspections, no intercomponent
  neighbour at either, increasing COM separation and final separation
  >= 4.5 Å. Apply the same exit test to the reactants. Stop unresolved
  on impending periodic ambiguity (any Cartesian span >= 12 Å) or at
  the first inspection at or past 2*5.8/v + 500 fs, v in Å/fs. Unresolved
  rows stay in the denominator with zero credit. Report the sensitivity
  if all such rows had made product.
* k = pi B^2 sqrt(8 kBT/(pi mu AMU)) 1e-9 hits/N, using qct.KB,
  qct.AMU and reduced mass mu in u. Report impact-tail hits (outer
  0.5 Å), raw TSV hash, sample size, CPU and gates per channel.

## Resource limit and diagnostics

Run up to 12 balanced waves. One wave adds (128,320,128) per OH or O
and (256,768,256) for H in temperature order. Use only completed waves,
with contiguous i. To respect 4 CPU-hours across workers, start another
wave only if cumulative production CPU plus 1.25 times the most expensive
wave so far is below 12,800 s. Guard the cap within waves as well and
reserve the balance for checks, diagnostics and overhead. No decision
based on reaction counts, rates or slopes. No retries for nonreactions.

Independently diagnose all channels with static transfer paths on the
same integer potential relative to separated reagents. Compare against
published electronic saddle heights excluding ZPE, giving DOI and path
constraints. Diagnose the energy terms at the bottleneck. These
exploratory paths cannot alter any kinetic decision. A constrained
path maximum is not evidence of a global minimum barrier.
