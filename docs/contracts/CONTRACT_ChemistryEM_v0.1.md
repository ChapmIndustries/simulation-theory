# ChemistryEM v0.1 | Mobile chemistry ions on a Yee mesh

IC · 2026-12-31 · Research box **CHEMISTRY_EM** · `0x454D0006`

This contract specifies the HE [proposal](PROPOSAL_ChemistryEM_v0.1.md)
at `0f5706e`. It defines one accepted block per tick. The inner MD
rules needed for independent replay are included below.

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

The ordered species tuple uses H=0, O=1. Its index is the stable atom
ID. Positions and momenta are tuples of signed 64-bit triples in that
order. Each position component lies in [0,nA), with nA < 2⁶³. Tuple
lengths including labels must match. Empty ensembles are permitted.
Grid shape, ID order, species and labels persist through a step. Use exact integers
(exclude bool), wide scratch space and floor division. To round x/d
for d>0, set (a,b)=divmod(x,d). Increment a iff 2b>d or 2b=d and a
is odd. This applies to negative x as well.

Use the square five-grid EMState codec, ruleset 2 without plasma
momenta. The five grids (Ex,Ey,B,pos,neg) each have n rows of n signed
64-bit integers. In the Python input each grid and row must be a plain
list. Use [j][i] addressing with i increasing right and j increasing up,
both modulo n. The MD and EM ticks are identical in [0,2⁶³). Require
nonnegative pos and neg entries. Reject a wrong label, binding,
Gauss residual, dimension, plane, clock or overflow. The EM snapshot is
copied into tuples. All products and accumulated support impulses use
unbounded integers. Energy and the nonnegative band are exact fractions,
band ≤1/10 eV. In Python use fractions.Fraction for band and reference
and a tuple of two integers for support. Genesis requires no incoming
reference and zero support. Set its reference equal to its staggered total.
A reloaded later boundary must supply the original reference
and support for replay. Authenticate them against the parent history. Local
well-formedness alone cannot certify the history of an imported snapshot.

## Transition

Here and below x,y subscripts also name the corresponding link arrays.
The oriented operators at a vertex and its upper-right plaquette are

    div F  = Fx − Fx_left + Fy − Fy_down
    curl E = Ey_right − Ey − Ex_up + Ex

Primes denote the successor. Kicks and fields on the right-hand side
are evaluated from the old boundary unless primed. Start every scatter
or current grid at zero, adding overlapping contributions.

1. **Deposit.** For x, divide floor(x/256) into cell i and remainder u
   modulo D. Use weights D−u, u at i and i+1. Do the same for y with j,v.
   Skip q=0, otherwise scatter 2 wₓ wᵧ to each of the four vertices on
   the appropriate sign grid. Indices wrap. Both grids must exactly equal
   the atom reconstruction, including equal opposite occupancies. Verify
   each sign sum equals R times its carrier count and
   div E=pos−neg at every node. No neutralizing background is permitted.
2. **Gather and kick.** The +x link belongs to its left endpoint and the
   +y link to its lower endpoint. Sample Ex along the bottom and top of the
   cell with weights D−v,v. Sample Ey on the left and right with D−u,u.
   With C=2Ug/A=7·2²⁸, the x impulse is nearest-even of
   q C [(D−v) Ex(j,i)+v Ex(j+1,i)] / (R D). The y impulse is nearest-even
   of q C [(D−u) Ey(j,i)+u Ey(j,i+1)] / (R D). The z impulse is zero.
   This is the edge interpolation dual to a within-cell
   charge displacement with fixed transverse coordinate. The old field
   drives the kick. Add the existing `frame.forces().kick` without changing
   its many-body evaluation. Set p⁺=p⁻+Iₘ+Iₑ. Set successor p⁻ to p⁺
   (must fit signed 64 bits) and add nearest-even p⁺/M componentwise
   to the position modulo nA. Reject a displacement with squared norm
   above Q² before wrapping, even across a seam.
3. **Transport.** Join the old and new floored coordinates by the two
   shortest rectilinear paths xy and yx on the torus. For each axis with
   a=floor(x/256), b=floor(x′/256), N=nD, use signed displacement
   d=(b−a+N/2) mod N−N/2. Intersect the half-open interval between
   a and a+d with [kD,(k+1)D) for each touched k. Use signed lengths
   sign(d) times the intersection lengths and reduce k modulo n.
   A stationary leg contributes zero. Thus on each path split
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
   both fit signed 64 bits, including E before subtracting J. Advance
   both clocks by one, rejecting overflow. Regenerate pos,neg from
   moved atoms. Check Δρ+div J=0 with ρ=pos−neg,
   sign totals and successor Gauss separately. Divergence of the B curl
   vanishes identically. No field projection or charge repair is needed.
5. **Accept atomically** only after revalidating the entire successor,
   recomputing both kicks there and passing the energy and momentum tests.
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

At every boundary require |H−H_genesis|≤band. Report the instantaneous
total g(E·E+4B·B)/S + Σ|p⁻|²/(4MU) + V as well. It mixes full and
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
Its fields (electric, chemical, delivered, rounding) are (Wₑ,Wₘ,W,L).
The mismatch is Wₑ−W.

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

## Inner MD rule

The following restates the relevant parts of ReactiveMD v0.2, with
its own notation local to this section. Here L=nA, S=2^96 (distinct
from the field denominator), W is a radial switch, B is bond order
and F is integer potential. Return F, impulses Iₘ and the lexicographically
sorted tuple of bonded ID pairs. All three use positions at this
boundary. The electric force enters only after this calculation.

Use oriented edges i<j with d=X_i−X_j reduced to [−L/2,L/2) in each
coordinate. Keep a candidate through |d|≤2Q+1 to cover both stencil
samples. Let s=d·d, S=2^96, r=floor(sqrt(s 2^128)) in S units per Å.
Every fixed-point multiplication below floors back to scale S unless
an explicit larger numerator is given. Negative shifts floor too.
Convert final term energies to U units by nearest-even. No slope table
enters the force independently.

| Pair | Dₑ | rₑ | ωₑ (cm⁻¹) | on to off (Å) | units |
|---|---:|---:|---:|---|---:|
| HH | 4.7446 | 0.74144 | 4401.21 | 1.10 to 1.70 | 1 |
| OH | 4.621 | 0.96966 | 3737.76 | 1.30 to 1.80 | 1 |
| OO | 5.213 | 1.20752 | 1580.19 | 1.60 to 2.00 | 2 |

For each kind compile immutable knots
at k/200 Å from zero through off, using a fresh Decimal context of 70
digits, ties even. Set h=1.00794, o=15.9994. In table order take
μ=h/2, (h·o)/(h+o), o/2. With operations left associative use
a=2π·2.99792458e10·ωₑ·1e−10 sqrt(μ·1.66053906660e−27/(2Dₑ·1.602176634e−19)).
The π literal is 3.14159265358979323846264338327950288. At the knot
put g=exp(−a(k/200−rₑ)), v=(Dₑ g)g, A=2Dₑ g and store nearest S-scaled
(v,−av/100,A,−aA/200). Decimal is a compiler for constants only.
The step never takes a binary floating-point input.

The switch W(l,h) uses l,h in integer hundredths of Å. Return S
when 100r≤lS and zero when 100r≥hS. In between take
t=floor((100r−lS)/(h−l)) and W=S−floor(t³(10S²−15tS+6t²)/S⁴).
Use the pair's on and off for l and h. If W=0 set both radial
energies to zero and skip interpolation.

For each of v,A use k,t=divmod(200r,S) and endpoint values and slopes
(y,dy),(z,dz). Let p=2(y−z)+dy+dz and q=3(z−y)−2dy−dz. Evaluate
y+t(dy+t(q+tp)) inside out, flooring each multiplication by t at scale S.
This is cubic Hermite in radius, with derivatives per knot interval.
Multiply both Hermite values by the pair's W to obtain V_R,V_A.

### Shared oxygen and coordination

For HH form P starting at S. In increasing common oxygen ID order
multiply P by (S−floor(W_iO W_jO/S)). Use onset S−W(100,135).
Multiply V_R, V_A and the HH coordination weight W each by
S−floor(onset·(S−P)/S). Two hydrogens on an oxygen no longer count
as extra neighbours of each other near the bent minimum. Very close
HH encounters recover the core. Pure H retains its old functional law.
This attenuation also affects forces on the oxygen through the stencil.

Let w be the resulting W times the units in the table, z_i=Σ_j w_ij.
For edge ij use x_i=z_i−w_ij−species_i S, and exchange i,j for x_j.
For x≤0 set b=S. Otherwise take y=floor(2x²/S) below S/4 and
y=x−S/8 at or above it. Use the exact integer square root

    b = isqrt(floor(S³ / (S + floor(22859298 y / 2^24)))).

B=floor(b_i b_j/S). Each pair contributes
nearest-even((V_R−floor(V_A B/S)) U/S) to F. A bond for the census
requires B>S/2 and 10000s < (on_hundredths Q)². Test edges with
positive original W even if their shared-oxygen attenuation is zero.

### Angle energy

For each O and unordered pair of its H neighbours let a,b point from
O to H, and R=floor((96966 Q)²/100000²). Compute

    C = floor(4 R (a·b) S / ((a·a+R)(b·b+R)))
    e = C + floor(25038 S / 100000)
    F_angle = nearest-even(437 W₁ W₂ e² U / (200 S⁴)).

Add each F_angle once. C/S is a bounded rational cosine surrogate.
Each vector is scaled by 2 sqrt(R)/(r_lattice²+R). Its resulting length
equals one and has zero radial derivative at r_lattice=sqrt(R). This
reproduces the cosine and its first derivatives there, stays finite at
overlap, and softens away from equilibrium. The two OH switches release
the angular restraint during dissociation.

### Chemical impulse

F is the sum of the integer terms above. For each edge and Cartesian
axis α, vary that independent edge alone by one position integer and
hold the others fixed. Re-evaluate every affected energy, including B,
the shared-O mask, angles and switches. Set

    j_eα = F(d_e−e_α) − F(d_e+e_α)
    Iₘ_i += j_e,    Iₘ_j -= j_e.

This is the centered finite difference in **oriented bond coordinates**
followed by the incidence map.

Start with zero impulses and restore each edge after the two samples.
Edges with 10000s > (off_hundredths Q+100)² need no samples. A zero
component of an HH or OO edge has zero corresponding impulse by
symmetry. For OH use both samples even if that component is zero.

### Local evaluation

Use floor(L/(7Q)) wallet cells per axis with index floor(X·count/L).
A pair term reads its two endpoint stars. Any O screening an incident
HH edge is itself adjacent to that endpoint. The resulting diameter is
at most three links of length 2Q+1, below 7Q. An angle spans two links.
Thus an altered edge and all terms that depend on it fit in the owning
atom's cell and 26 touching cells. Sorted global atom order survives
local reindexing. Each cell takes only its own atom outputs. Diagnostics
assign a pair to the lower ID and an angle to its O. Small tori with
at most three cells per axis already fit in a single neighbourhood.
Within each halo smaller bins find candidate pairs. Drifts route one
hop. Reductions for energy, momentum, census and root are audits only.
The transparent reference may scan the whole halo per changed edge.
An optimized kernel must reproduce the same integer differences.

## Commitments

Use BLAKE2b with digest length 32 bytes throughout. Concatenate without
padding or separators. All u64 and i64 words below are little-endian,
signed words in two's complement.

* Bend root, personalization `st-chem-bend`. Feed u64 words 0x434D0002,
  nA, tick and atom count. Then one species byte per atom, all positions,
  then all incoming momenta, each sequence in ID order with triples of
  i64 words x,y,z.
* EM root, personalization `st-em-root`. Feed u64 words 2,n,n,tick
  then Ex, Ey, B, pos, neg, each in row-major i64 order (i fastest).

Outer root, personalization `st-chem-em-v01`. Feed outer u64 little-endian
ID, raw bend root, raw five-grid EM root, q+1 bytes in atom order, then
support x,y, reference numerator and denominator, band numerator and
denominator. Each of the last six values is one sign byte (1 for negative),
u64 little-endian magnitude byte count and minimal little-endian magnitude
(zero uses no magnitude bytes). Fractions are reduced, denominator positive.
The MD root binds atom count. Derived force tables, work and energy need no
additional root fields. The same initial fields with different labels or a
different band can have different admissible futures. Render the outer
digest as 64 lowercase hexadecimal characters.

## Worked example

On a 4×4 box put H+ at (½,½) cells and O− at (1½,½), both at rest.
Set Ex=R/4 on rows 0,1 and columns 0,1, zero elsewhere, Ey=B=0.
Each sign deposits R/4 on four vertices. H=49/8 eV, the x kicks are
±7·2²⁶ and the MD potential vanishes. After one tick B at i=0,j=1
is −R/16. The complete field/current example and seam checks are in
`tests/test_chemistry_em.py` and `tests/test_chemistry_em_transport.py`.

## Optional SUBCYCLE32 matter update

JC, 2027-01-01. Use `State(frame, labels, em, band, ruleset=SUBCYCLE32)`
in the ChemistryEM module. The keyword defaults to `RULESET` as before.
Only the two exact integer IDs 0x454D0006 (original) and 0x454D0007
(SUBCYCLE32 research box) are valid. The ID persists in each successor.
Use the selected ID in the first u64 of the outer root with the same
personalization, field order, integer codecs and inner roots. All rules
above apply to the default ID. The following changes apply only to
SUBCYCLE32. No chain activation is implied.

### Synchronous boundary

Now the MD momentum triple stores P at the position time, in units
1/64 of the old momentum unit. Supply synchronous initial conditions.
Multiplying an old half-step value by 64 would change units without
aligning its time. Use K = sum P·P/(4096·4 M U) in **both** accounts.
Keep the two field energies, potential, band and reference procedure
above. Use frame.forces() for the original impulse Iₘ, potential and
census. The bare MD step and energy methods expect a different clock
and cannot advance or score this state. The exposed electric vector
is still the ordinary rounded gather at this boundary.

### One tick

Define a local matter pass at constant integer vector e per site.
Start at the original X,P. Repeat 32 times in lockstep.

1. Half kick to T = P + Iₘ(X) + e. Neither impulse needs division
   because the momentum scale is 64.
2. Drift by the nearest-even componentwise T/(2048 M), wrapping each
   coordinate. Reject a squared drift above (Q/32)² before wrapping.
3. Rebuild the local forces and half kick to P' = T + Iₘ(X') + e.
   Use X', P' as the next microstep inputs.

Products, provisional impulse sums and work use unbounded integers
or exact rationals. Check both pass endpoints as ordinary i64 MD
frames, each at the old tick plus one. The drift bound implies a
total path length at most 1 Å. Each force stage exchanges only
neighbour halos. Each atom carries its frozen vector with it. Route
an endpoint back to its original owner to form the ordinary endpoint
current, even when multiple microsteps have crossed a face.

Run exactly one predictor with e equal to the ordinary old gather.
Use its endpoint for the sign deposit and endpoint current and apply
the original Yee update to the **old** fields. Gather this provisional
field at the **old** positions. Average the old and provisional
rounded integer gathers, rounding the sum divided by two to nearest
even. This is the constant e for the second pass. Discard predictor
work and state. Start again at the original boundary and use only the
second endpoint to form the final current, grids and accounts from
the original boundary. No extra committed ticks, circulation sweeps,
force lookups outside a halo or data-dependent convergence loop.
The speed bound and field arithmetic checks apply during prediction.
The band and support tests apply to the final candidate.

### Receipts and momentum

For each half kick with incoming P and outgoing T, add
(P+T)·Iₘ/(4096·4 M U) and (P+T)·e/(4096·4 M U) respectively to
chemical and electric work. For the second kick use T,P' and Iₘ(X').
Summing the two dot products gives exactly the kinetic difference.
Use the original delivered and rounding terms on the committed fields.
Expose the entire residual in the same drift decomposition above.

The 64 electric half kicks sum to 64 e in new units. All chemical
impulses cancel in pairs at each stage. Use e for the support impulse
in the original exchange formula, and keep support in its original
units. Compare the conserved integer quantity S sum P plus 64 times
(field momentum + support). For the 4×4 worked pair above, the
first predictor starts at rest with the same ±7·2²⁶ gather. The
initial field energy is 49/8 eV. The first accepted step has zero
chemical work and positive electric work equal to its synchronous
K. The fixed-e pass reverses under momentum reversal. The explicit
electric predictor makes no such promise for the coupled step.

The [RM-39b experiment](../../runs/2027-01-01_rm39b.md) also tests
a half-spacing, half-tick **pair-only** mesh using a four-cloud
assignment. Its source, gather and time conversion are fixed in the
[registration](../../runs/2027-01-01_rm39b_REGISTRATION.md).
That sensitivity experiment has no general-purpose state codec.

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
