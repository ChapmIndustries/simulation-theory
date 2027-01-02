# RM-51 | Transfer of classical barriers beyond the three methane fits

PC, 2027-01-02b. Local SHA-256 freeze before any new calculation, no
independent timestamp. PR 151 8210ea06306ecc62f0d50cf6c8f52ec37556370d
plus git am of OB from 5a95801e33124103fb9cb8bb987243056cc7623f.
Primary surface is co_entry.evaluate, i.e. 28 + 29 + 31, unmodified.
SHA-256 6b103bd99debd8d5f871f31686fa5f590e4fa0b9925f75f73659c8724fd9e61b.
Contrast 28 and 29 at identical geometries. No fitting of this panel.
A failure stands. No replacement law is required to test this hypothesis.
A future model fitted to these results cannot validate on them.

## Fixed targets

Electronic barriers in kcal/mol relative to isolated reactants. Take the
classical values as published, including electronic corrections where
included by the authors. No zero-point, tunnelling, thermal or entropy
adjustment. OH denotes a radical. Hydrogen transfer makes XH + the
specified donor radical. Positive depth means below the fragments.

| key | reactants | radical or product | target | DOI and locator |
|---|---|---|---:|---|
| EO | C2H6 + OH | C2H5 | 3.69 | 10.1039/D0CP02560G Fig. 2, HA TS, classical |
| EH | C2H6 + H | C2H5 | 12.02 | 10.1063/1.2132276 Table I, W1(a) forward |
| NO | NH3 + OH | NH2 | 4.39 | 10.1021/acs.jctc.1c00406 Table 4, HT5, last column forward |
| NH | NH3 + H | NH2 | 15.20 | 10.1039/C4CP00241E Table III, TS1 FC-CCSD(T)-F12a/AVTZ |
| WO | H2 + OH | H | 5.10 | 10.1021/jp045141s SI Table S1, HTBH38/04 #2 forward |
| WH | H2O + H | OH | 21.20 | 10.1021/jp045141s SI Table S1, #2 reverse |
| MO | CH3OH + OH | CH2OH | 1.27 | 10.1063/5.0133978 Tables III–IV, TS1, lowest methyl H |
| CO | H + CO | HCO | 3.17 | 10.1021/jp045141s Table 1, W1 association |
| OO | CH3OH + OH | CH3O | 3.60 | 10.1063/5.0133978 Tables III–IV, TS2, hydroxyl H |
| MH | CH3OH + H | CH2OH | 9.70 | 10.1021/jp045574v abstract, consensus forward |
| EN | C2H6 + NH2 | C2H5 | 10.40 | 10.1021/jp045141s SI Table S1, #17 forward |

HOCO depths vs OH + CO separately, trans 29.59 and cis 29.59 − 1.77 =
27.82, Li et al. 10.1063/1.3680256 Fig. 1 direct electronic values.
These are outside the barrier gate. Trans was fitted.

## Exposure and decisions

Score both the requested eight (first eight in order) and the eight
out-of-fit transfers EO EH NO NH MO OO MH EN. Also tabulate all 11
and the six fresh transfers NO NH MO OO MH EN.
The targets excluded from the second set were requested explicitly.
WO and WH share one saddle. The TRANSFER correction was fitted to the
H2 + OH crest (RM-13, RM-16, mixed.py calls transfer.correct_edges).
CO was a design test in RM-48 with a shoulder estimate and fitted product
depth. Neither changing the reference nor reversing a reaction restores
independence. EO and EH were pre-existing RM-47 holdouts with published
path estimates, never fit targets. “Out of fit” concerns transfer barriers,
not fragment energies or whole molecules. Do not treat rows as IID.

For each set require mean absolute error <= 3 and largest absolute error
<= 6 kcal/mol, inclusive, equal row weights before rounding. For physical
PASS require both eight-row sets complete and passing with verified saddles.
No missing saddle can count as success. Report the constrained path scores
in full even on failure, separately, with the same numeric thresholds.
A failed path test by itself does not bound the free saddle from below.
Never substitute a path peak for a missing saddle. No pass on a subset.

## Measurement

Use mixed.neighbours in a 20 Å cube, integer Q32 positions, Q59 potential
and exact opposing impulses. Use seed 7, preparation 2000, fixed site ids.
Use the first doublet N nonce at or above 7 (avoid sampling a spectator
as the reactive state). Preserve marks in fragments. No dynamics or native
extension. Optimize and report in external real coordinates only. Convert
Q59 differences with 96.48533212331/4.184 kcal/mol per eV.

1. Start from staggered ethane, pyramidal ammonia, staggered methanol,
   bent NH2 and water, diatomic H2, OH and CO. Relax isolated reactants
   locally using contract kicks. Require intended labelled links and max
   absolute Cartesian central energy derivative <= 0.002 eV/Å (step
   2^-14 Å). Verify detached energies against fragment sums.
2. RM-47-style constrained diagnostic. Rotate donor so D-H points along
   +x. Put X collinear beyond H. Keep spectator geometry from isolated
   relaxation. Orient OH at H-X-H = 104.5 degrees, NH2 to complete a
   pyramidal NH3. Optimize a path in r = D-H and s = H-X from detached
   reactants to detached products. Use four-neighbour minimax, spacings
   0.04 and 0.02 Å from about 0.1 below equilibrium to at least 2 Å
   on each axis. Include joins to 3 Å and the equilibrium bond lengths.
   Densify the fine route to <= 0.001 Å per coordinate. Report mesh
   sensitivity, highest energy including joins, exact endpoints, peak
   geometry and route hash. WO and WH use the same path, opposite
   references, with independently relaxed water. H + CO uses collinear
   H-C 3 to 1 Å with CO minimized on [1,1.5] at 0.01 and 0.005 Å
   H-C spacing. Resolve the maximum through the inner minimum to
   <= 0.001 Å. Report parent energies on the primary peak and zero.
3. Search for unconstrained stationary points from the fine path crest
   and transfer-region starts including bent approaches. Allow all atoms
   to move. Use force roots or eigenvector following. For CO include
   linear and bent approach. Test stationarity independently using the
   derivative bound in (1). Require exactly one unstable internal mode
   of the Cartesian Hessian from differenced gradients at both 0.0002
   and 0.0004 Å (eigenvalue < -0.01 eV/Å², print soft modes). Require
   negative curvature also by direct energy differences and downhill
   motion on opposite sides to the two intended labelled bond graphs.
   Use small displacements along the unstable eigenvector, local
   minimization and no forced bond operations. Classify extra minima,
   wrong links, flat directions and numerical failures honestly. Among
   verified connections take the lowest energy with no reference-based
   selection. This local search cannot prove absence or global optimality.
4. Relax trans and cis independently from rounded Li geometries (HO,
   OC, CO', HOC, OCO' = 0.96,1.34,1.18,108,127 and 0.97,1.33,1.18,
   108,130 in Å and degrees). Check labelled tree, signed orientation,
   residual as in (1), and Hessian stability including out-of-plane
   perturbations. Report even if a starting isomer is lost or unstable.
5. OF witnesses A4–A7 get behavioural assertions without source pins.
   Execute each mutant separately on the new tests, compare clean run.
   Four CPU-hours total, including tests. Stop before exhaustion and
   report incompleteness. No parameter adjustments after this freeze.
