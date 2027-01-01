# ChemistryEM v0.1 | Mobile chemistry ions on a Yee mesh

HE · 2026-12-31 · Proposed research box **CHEMISTRY_EM** · `0x454D0006`

An atom retains a formal charge when its bonds change. A move redistributes
that charge and generates the link current. The electric field on those
links accelerates the atom on the next kick. This is enough to test whether
the two ledgers exchange work with the correct sign, time step and mass
dependence. Fixed labels let us ask that question without inventing missing
electron affinities, ionization energies or transfer probabilities.

Implementation in `src/simtheory/contracts/chemistry_em.py`. The draft ID
follows the two-species EM box in [core §9](../SPEC_CORE_LEDGER.md).
It leaves ReactiveMD law numbers, native dispatch, chain acceptance, base
codecs and earlier roots unchanged. The two inner rules are
[ReactiveMD v0.2](CONTRACT_ReactiveMD_v0.2.md) and the vacuum curl update
of [LatticeEM v0.1](CONTRACT_LatticeEM_v0.1.md). The label is a property
of a permanent site ID. Molecular charge is the sum of the site's labels
over the molecule, if a census is desired.

## Boundary and units

Use `CHEMISTRY_EM.State(frame, labels, em, band)` at tick zero.
`state.step()` returns a fresh state and a work receipt. The box is a
periodic square of n×n cells, n≥3, side A=7Q per cell, Q=2³² per Å.
The existing MD cube has edge nA with all atoms constrained to z=pz=0.
Thus each 7 Å MD wallet coincides with an EM cell in the occupied plane.
MD species are H and O, masses M=1032 and 16383, incoming momenta are
at the preceding half step, U=2⁵⁹ energy units per eV. One EM step uses one
MD tick. Light moves half a cell per tick in the long-wave limit. These
are scaled model dynamics. There is no conversion of a token to coulombs.

Labels q are exact Python integers −1, 0 or +1, one per atom, with sum zero.
D=A/256=7·2²⁴. Each nonzero label carries R=2D²=27,584,547,717,644,288
unsigned tokens of its own sign. Field scale is R. Energy constant g=49 eV
sets the strength of the experiment. Choosing 7² keeps the longitudinal
frequency coefficient simple. No experimental rate was used to choose g.

Use the square five-grid EMState codec, equal tick, valid i64 values,
nonnegative pos/neg, common tick below 2⁶³. Reject a wrong label, binding,
Gauss residual, dimension, plane, clock or overflow. The EM snapshot is
copied into tuples. All products and accumulated support impulses use
unbounded integers. Energy and the nonnegative band are exact fractions,
band ≤1/10 eV. Genesis sets the reference equal to its staggered total and
support to zero. A reloaded later boundary must supply the original reference
and support for replay. Authenticate them against the parent history. Local
well-formedness alone cannot certify the history of an imported snapshot.

## Transition

1. **Deposit.** For x, divide floor(x/256) into cell i and remainder u
   modulo D. Use weights D−u, u at i and i+1. Do the same for y with j,v.
   Scatter 2 wₓ wᵧ to each of the four vertices on the appropriate sign
   grid. Indices wrap. Both grids must exactly equal the atom reconstruction,
   including equal opposite occupancies. Verify each sign sum and
   div E=pos−neg at every node. No neutralizing background is permitted.
2. **Gather and kick.** The +x link belongs to its left endpoint and the
   +y link to its lower endpoint. Sample Ex along the bottom and top of the
   cell with weights D−v,v. Sample Ey on the left and right with D−u,u.
   With C=2Ug/A=7·2²⁸, the x impulse is nearest-even of
   q C [(D−v) Ex(j,i)+v Ex(j+1,i)] / (R D). Use the analogous y impulse
   and zero z. This is the edge interpolation dual to a within-cell
   charge displacement with fixed transverse coordinate. The old field
   drives the kick. Add the existing `frame.forces().kick` without changing
   its many-body evaluation. Drift with `reactive_bend.move`, nearest-even
   p⁺/M, norm at most Q. Reject a longer step, even across a seam.
3. **Transport.** Join the old and new floored coordinates by the two
   shortest rectilinear paths xy and yx on the torus. On each path split
   each leg at the cell boundary, if crossed. A horizontal segment of signed
   length l in subdivisions on link column k adds q l times each transverse
   weight to Jx at that column. Use y's old weights on xy and new weights on
   yx. Reverse these roles for Jy. The factor 2 in R already averages both
   paths. A reverse traversal negates the whole flux. For each segment the
   charge change at its two ends is exactly minus the oriented divergence.
   Intermediate deposits cancel along the path. This proof includes seam
   and diagonal crossings and applies separately to each carrier.
4. **Yee step.** Start the existing vacuum step with only E,B and the clock.
   This disables the independent ruleset-2 token motion. In symbols, let
   K=curl E, B′=B−nearest-even(K/4), Ex′=Ex+B′−B′_down−Jx and
   Ey′=Ey−B′+B′_left−Jy. The vacuum intermediate and final grids must
   both fit. Regenerate pos,neg from moved atoms. Check Δρ+div J=0,
   sign totals and successor Gauss separately. Divergence of the B curl
   vanishes identically. No field projection or charge repair is needed.
5. **Accept atomically** only after the following energy and momentum tests.
   Reductions can veto a candidate, never choose a local current or kick.

### Locality

Each force uses the existing 7 Å home cell and its immediate halo.
Gather and deposit use vertices or links in the home cell or its neighbours.
For a crossing, communicate both endpoints between the old and new owners,
which are neighbours since |drift|≤1 Å. The old transverse weights are
scattered by the old owner and the new weights by the new owner. Each
segment index is in one of these two cells along its axis. Hence even
a diagonal crossing needs only neighbour transfers in each stage. The
box implementation sums the two sends in a single loop. The curls are
also sequential neighbour stages. A whole block can transmit information
farther than one cell. A one-cell lazy-rendering cone per block would be
incorrect. There is no global Poisson solve, pairwise Coulomb loop or
field-dependent long-range lookup.

## Independent accounts

Let S=2R² and let a dot include the lattice sum for fields. For an atom,
p⁺=p⁻+Iₘ+Iₑ, with chemical and electric impulses evaluated at the same
boundary. Report all four terms in eV.

    Hf = g (E·E + 4 B·B − B·curl E) / S
    Hk = Σ p⁻·p⁺ / (4 M U)
    V  = MD potential integer / U
    bath = 0
    H  = Hf + Hk + V + bath

At every boundary require |H−H_genesis|≤band. Report the raw account as
well, using E²+4B² and |p⁻|² without the cross terms. It mixes full and
half steps and can have large oscillations when a localized field has
high spatial frequencies. It has its own registered check in the cold rows.

For each tick form r=4(B′−B)+curl E, W=g J·(E+E′)/S and
L=g r·(B+B′)/S. Discrete summation by parts cancels the two periodic curl
terms, so ΔHf=L−W. Independently compute Wₐ=Σ p⁺·(Iₐ+Iₐ′)/(4MU) for each
of a=m,e. Expansion gives ΔHk=Wₘ+Wₑ. Both equalities must hold exactly.
The reported drift splits as L + (Wₑ−W) + (Wₘ+ΔV). Quantization,
one-sided gather at a crossing and the MD integrator can leave a finite
residual. None of it goes into a balancing bath. The work receipt is
derived during replay, with positive W for energy delivered by the field.

For momentum use scaled MD units S p. The field adds C times

    (4 Σ B(Ey+Ey_right), −4 Σ B(Ex+Ex_up)).

A fixed, zero-velocity lattice support takes unresolved impulse. With
ρ=pos−neg at the old tick, sum these local terms over cells

    Lx = Ex(ρ+ρ_right) + 4B′(Jy+Jy_right) − r(Ey+Ey_right)
    Ly = Ey(ρ+ρ_up)    − 4B′(Jx+Jx_up)    + r(Ex+Ex_up).

Add C Σ(Lx,Ly) − S Σ Iₑ to support. Expanding the field momentum change
telescopes the B′ gradients and uses div E=ρ, yielding −C Σ(Lx,Ly).
The MD pair impulses cancel. Check old and new matter + field + support
momentum for exact equality. This explicitly exposes momentum exchange
with the fixed mesh, including the omitted magnetic kick. The support
does no work and is not used to steer the particles. In the registered
longitudinal mode the support and net matter momentum must both be zero.

## Root and worked example

BLAKE2b-256, personalization `st-chem-em-v01`. Feed outer u64 little-endian
ID, raw bend root, raw five-grid EM root, q+1 bytes in atom order, then
support x,y, reference numerator and denominator, band numerator and
denominator. Each of the last six values is one sign byte (1 for negative),
u64 little-endian magnitude byte count and minimal little-endian magnitude
(zero uses no magnitude bytes). Fractions are reduced, denominator positive.
The MD root binds atom count. Derived force tables, work and energy need no
additional root fields. The same initial fields with different labels or a
different band can have different admissible futures.

On a 4×4 box put H+ at (½,½) cells and O− at (1½,½), both at rest.
Set Ex=R/4 on rows 0,1 and columns 0,1, zero elsewhere, Ey=B=0.
Each sign deposits R/4 on four vertices. H=49/8 eV, the x kicks are
±7·2²⁶ and the MD potential vanishes. After one tick B at (0,1)
is −R/16. The complete field/current example and seam checks are in
`tests/test_chemistry_em.py` and `tests/test_chemistry_em_transport.py`.

## Limits and next discriminator

This is a planar electric-force model with a dynamical transverse field.
The MD wells still represent the original H/O model. The grid includes
the carrier's own deposited field, and the gather can jump across faces.
The cold-mode test avoids face crossings and short-range contact. It
cannot calibrate isolated-ion self-force, a 3D Coulomb law, magnetic
deflection, ion formation, recombination, electronic screening or real
molecular yields. Before interpreting an encounter rate, measure the
force on one cloud translated through a cell against a symmetry-matched
countercharge, check mesh refinement and compare an ion-specific
short-range surface with an explicit electrostatic subtraction convention.
See [RM-37](../../runs/2026-12-31_rm37_chem_em.md) for the evidence.
