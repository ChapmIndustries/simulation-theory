# HO2OH_SADDLE | RM-20 amendment, 30 December 2026

RM-20 extends TRANSFER with an opt-in local five-atom term. The name refers
to the intended mechanism. Two constrained energies agree by construction,
but the proposed TS geometry has a substantial force and a straight cut
goes above the entrance asymptote. **The surrogate has no demonstrated
submerged saddle.** RM-18 still uses PEROXIDE. RM-15 and RM-13 retain
their registered scores.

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

## RM-20 implementation and deviations from the proposal

The proposal gives two energy targets but no numerical structures,
gradients or angular cuts. Without those data an energy-and-gradient
fit to the triplet surface is underdetermined. The following is a
predeclared two-point intervention to measure kinetic sensitivity.
Independent validation on the surface, including the stationary-point
checks below, remains open. The known RM-17 trajectories supply matched
starts rather than a blind holdout.

ZA leaves law 11 with COUPLED. In the frozen RM-20 registration only,
read the original full and well-only IDs 11 and 12 as 12 and 13.
Use law 12, ruleset 0x434D000C, receipt domain `st-chem-v12`. Its base
is TRANSFER (9). The RM-17 changes on law 10 are absent. Law 13 is a
QCT-only ablation omitting the TS basis. The two anchor geometries use
the ledger's isolated bond lengths for the incoming OH and HOO, a trial
1.80 Å H bond beyond the bare OH cutoff, and an intermediate transfer
geometry with a contracting OO bond. Both take a linear transfer axis
and cosines −0.250380004 at Od and Oa, with Ob and Hs on opposite
transverse sides. These are model choices, independent of the drawing.

| Anchor | x, y, OO, spectator OH (Å) | Bare energy above incoming (eV) | Residual (units of 2⁻⁵⁹ eV) | Corrected (eV) |
|---|---|---:|---:|---:|
| RC | 0.96966, 1.800, 1.331, 0.96966 | 0 | −146478677160299907 | −0.25410 |
| TS proxy | 1.170, 1.300, 1.300, 0.96966 | −0.22317027 | +92401049373543087 | −0.06288 |

Subtract the TRANSFER energy on each quantized geometry from the rounded
target at the −11.611 eV datum. The two q centres differ by 0.70034 Å,
so the off-diagonal weights vanish. Both amplitudes are fixed without
trajectory data. The two rounded targets differ by 0.19122 eV. The
separated product minimum remains −14.630 eV, hence −3.019 eV relative
and +0.0416 eV above the tabulated surface result at shown precision.

Each of the four radial factors is a rising quintic times a falling
quintic. The rows below give their two transition intervals. The widths
permit moderate internal stretching while excluding core overlaps.
The support is a surrogate choice in the absence of a numerical PES cut.

| Arm | Rise (Å) | Fall (Å) |
|---|---:|---:|
| Ht→Od | 0.65–0.85 | 1.32–1.65 |
| Ht→Oa | 0.75–1.00 | 2.01–2.45 |
| Od→Ob | 0.96–1.15 | 1.52–1.85 |
| Oa→Hs | 0.60–0.80 | 1.10–1.45 |

Use B above for q and R, centred at the anchor values with respective
halfwidths 0.68 and 0.60 Å. Apply B to all three cosines with halfwidth
0.55. Sum all distinct ordered role assignments, without occupancy
blockers or torsional selection. This leaves open multiple contributions
in crowded clusters. The cross section cannot establish long-range capture.

Lengths start as isqrt of squared position differences shifted left
128 bits, giving 96 fractional bits. The quintics use the existing
taper at that precision. Project lengths and windows to 59 fractional
bits. Normalize directions at 59 bits with a 0.25 Å denominator floor.
Round scalar products and quotients to nearest, ties to even. Multiply
the four windows in table order and then the three angular bumps in
the geometry order. For each anchor multiply this common weight by the
product of its q and R bumps. Sum both amplitude times weight products
before the single energy rounding per tuple. Re-evaluate each tuple
at ±1 along each component of the four independent edges. A directed
edge contributes the minus-sample energy less the plus-sample energy
to its destination kick and the opposite to its source.

The largest Ht reach is max(1.65 + 1.85, 2.45 + 1.45) = 3.90 Å,
plus at most two position units. Cells at least 4 Å wide cover every
tuple in the Ht cell and its 26 neighbours. Require box width ≥12 Å,
rebuild at every phase and disable free flight. This gives unique
images and removes displacement padding. Use `HO2OH_SADDLE.graph(frame)`
for independent energy checks. The old 2 Å graph can miss H bonds.
At launch the case-4 fragment COM separation is 5.6 Å. Bounds on
the offsets of Oa, Hs, Ht and either HOO oxygen are 0.078, 1.224,
2.04 and 0.87 Å respectively from the inner-arm and mass limits.
Even allowing for rounding, all cross OH pairs clear 2.45 Å plus
the one-unit halo. Cases 0–3 cannot supply the five roles.

### Diagnostic cut after registration

Run `PYTHONPATH=src:.:tests python3 -c 'from test_ho2oh import scan; scan()'`.
Interpolate the three changing lengths linearly in tenths from RC to
the TS proxy, rounding to 10⁻⁵ Å, without angular or radial relaxation.
The largest sampled energy on the cut relative to the incoming datum is
+0.08130 eV on TRANSFER, +0.02959 eV with the RC basis alone and
+0.12825 eV on law 12 at fraction 0.7. At the TS proxy, the largest
absolute kick is 707547653, about 2.636 eV/Å after multiplying by
2³²/(2·2⁵⁹). A positive rise on this cut does not determine the minimum
barrier over all paths. No amplitudes or widths were revised after this
diagnostic. A kinetic pass alone would leave the mechanism unresolved.

## Original fitting and falsification plan for a full surface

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
