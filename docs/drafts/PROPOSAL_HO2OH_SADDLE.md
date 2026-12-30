# HO2OH_SADDLE | Proposal only, 30 December 2026

This would extend TRANSFER by one opt-in local five-atom energy. It has
no implementation, assigned law number, fitted parameters or trial here.
RM-18 still uses PEROXIDE. RM-15 and RM-13 retain their registered scores.

## Energy datum and target

Use the lowest triplet OH + HO2 surface in Liu, Song, Xie, Li and Guo,
JACS 142 (2020) 3331–3335, [Fig. 1, p.3332](https://doi.org/10.1021/jacs.9b12467).
Take separated OH + HO2 at their own minima as zero. From that figure,
using 4184 J/mol per kcal/mol and 96485.33212 J/mol per eV to shown precision,

| State | kcal/mol | eV per encounter |
|---|---:|---:|
| Separated radicals | 0 | 0 |
| Hydrogen-bonded reactant complex RC | −5.86 | −0.2541 |
| Transition state TS | −1.45 | −0.06288 |
| Separated H2O + O2 on that surface | −70.58 | −3.0606 |

**The rise from RC to TS is 4.41 kcal/mol (0.19124 eV).** The maximum
relative to separated incoming radicals including the entrance is still
zero. Clipping a path at that maximum loses the internal rise. Adding
+0.191 eV above the incoming asymptote would introduce an entrance barrier
absent from the reference. Fit the *total* energies at RC and TS, keeping
the isolated model endpoint (−3.019 eV in RM-13) unchanged. Record the
residual product offset, since the surface and ledger energy conventions
need not coincide. Do not add thermal activation energies to this surface.

## Geometry and proposed energy

Let Ht be the transferred H of Ht–Od–Ob and Hs the spectator in Oa–Hs.
Oa accepts Ht, Od releases it, and Od–Ob becomes O2. In the entrance
complex Ht lies between Od and Oa, with Od–Ht short and Ht···Oa longer.
At the inner saddle the first stretches as the second contracts. Keep
the spectator bond and OO pair present. Allow bending and out-of-plane
motion. Fig. 1 is schematic. No quantitative distances or angles were
inferred from its drawing.

For each assignment of distinct local atoms with those elements, take the
four independent oriented edges from Ht to Od and Oa, Od to Ob, Oa to Hs.
Define x and y as the first two lengths, q = x − y and R = x + y.
Use the cosines of Od–Ht–Oa, Ht–Od–Ob and Ht–Oa–Hs and the last two edge
lengths as additional coordinates. Use soft denominator floors far inside
the repulsive core. A near-linear transfer and appropriate HOO and water
angles should be favoured smoothly. Never predicate a force on a molecule
label, collision history, bath setting, global count or future product.

A possible residual for a tuple has the form

    B(z) = max(0, 1 − z²)³
    Vextra = W * sum_j c_j product_l B((z_l − m_jl) / w_jl)

Here z includes q, R, and the angular cosines. W is the product of smooth
compact windows on x, y, the OO bond, and the spectator OH bond. Window
edges use the existing quintic switch, with a flat interior around fitted
geometries. Require zero value and derivatives at separated reactants,
separated products and outside support. Permit signed coefficients near
both RC and TS. For a limited orientation, include a dot product of plane
normals as a further symmetric coordinate. If needed, gate competing local
neighbours by smooth occupancy and include all gate derivatives. Avoid hard
nearest-partner choices. Sum once per ordered chemical role assignment
and test permutations, including equivalent H and O permutations.

The existing short OH weight can vanish before the H bond forms. Derive
a dedicated finite capture support from the reference cut. Enlarge the
cell-list search and the free-flight certificate together. A cell assigned
to Ht must reach all participating atoms and gate neighbours in that cell
or its 26 neighbours. Bound its required radius by the largest supported
two-edge sum plus any gate reach, finite-difference halo and displacement
margin. Require enough box width for unique images and at least three cells
per axis. Reject inadmissible geometry or disable the free-flight shortcut
and audit all eight phases. Check the same support in the QCT launch shell.
A compact surrogate cannot establish true long-range dipole capture.

For a future integer implementation use fixed-point isqrt, rational gates
with declared precisions, and a single ties-to-even energy rounding per
tuple. Perturb one oriented edge coordinate by ±1 holding the others fixed,
recompute the whole term, and assign the difference as equal and opposite
endpoint kicks, including angle and blocker contributions. Expand candidate
lists by the perturbation halo. Use a new receipt domain. Preserve exact
momentum, check the work bound, heat-corrected band and reverse replay.

## Fitting and falsification plan

1. Obtain tabulated RC and TS geometries, gradients and constrained cuts
   from the same triplet surface (see Liu et al., PCCP 2019,
   [10.1039/C9CP01553A](https://doi.org/10.1039/C9CP01553A)) or document
   an independent converged calculation. Freeze the PES convention and
   training/holdout split. Scan q and R with constrained relaxation over
   angles, OO and spectator OH, including a bent approach and the product
   exit. Separate orientation families for validation.
2. Subtract TRANSFER evaluated on identical geometries. Fit signed residual
   amplitudes, widths and centres by regularized least squares on energies
   and gradients, constraining RC and TS energies and stationarity. Refine
   after quantization. Verify a minimum at RC and exactly one negative
   internal curvature at TS leading to the two correct valleys. Look for
   unintended wells and alternative paths. Reject any fit that breaks
   isolated structures, other channel asymptotes or local audit invariants.
3. Hold out stretched spectator OH cuts. Fig. 2–3 of the JACS paper link
   low-energy capture to the spectator mode. Check energy-dependent
   cross sections, launch-radius convergence and preparation sensitivity.
   A classical spin-blind ledger lacks a quantum state population model.
4. Register a separate held-out QCT comparison of TRANSFER, a well-only
   control and the full proposal at matched draws. Target **RM-15 case 4,
   channel 6** (OH + HO2 → H2O + O2). Report capture, return, durable
   separation and the original k/model-reference ratio with uncertainty.
   Expect lower commitment after capture relative to a well-only control.
   Increased capture can offset this, so the net direction versus bare
   TRANSFER is unresolved. The primary 1500 K ratio was 2.086 (24/440).
   Do not fit to that score. Cases 0–3 lack the requisite five atoms, so
   require identical trajectories there, particularly channels 4 and 5.
   Keep a successful fit and a successful kinetic test as separate claims.
