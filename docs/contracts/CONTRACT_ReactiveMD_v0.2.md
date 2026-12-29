# ReactiveMD v0.2 | Bent water and integer edge forces

OA, 2026-12-28. Proposed research ruleset `0x434D0002`.
Implementation in `src/simtheory/contracts/reactive_bend.py`. This is a
separate law. ReactiveMD v0.1, its registry status, frozen experiments
and archived roots are unchanged. Units are Å, amu, eV and fs.

## State and transition

An ordered tuple of atoms has fixed species (H=0 or O=1), integer wrapped
positions X in [0,L)³, and integer incoming half-step momenta P⁻. One Å
is Q=2^32 lattice units. The box edge L is even, 7Q ≤ L < 2^63. Positions
and momenta fit signed 64 bits, and tick is an unsigned 64-bit integer.
Arithmetic uses unbounded integers. Require tuples, valid shapes, exact
Python ints, no narrowing. M=(1032,16383) in 1/1024 amu. With
Cₘ=1.66053906660e−17/1.602176634e−19 in eV per amu Å²/fs², dt²=Cₘ/2^14.
P=M Q v dt. One energy integer is 1/U eV, U=2^59.

1. At X compute integer impulses J below. Set P⁺=P⁻+J.
2. D=nearest-even(P⁺/M) componentwise. Require |D|≤Q for every atom.
   Return X'=(X+D) mod L, P'=P⁺, tick+1. Reject an invalid result.
3. Invert by subtracting D before recomputing and subtracting J.
   The inverse has a reverse transport phase followed by a force phase.

The root uses BLAKE2b-256, personalization `st-chem-bend`. Feed ruleset,
L, tick, N as unsigned little-endian 64-bit integers in that order, one
species byte per atom, then all X and all P as signed little-endian
64-bit triples in atom order. Species, atom count and total momentum
are exact, and an accepted trajectory reverses bit for bit. Angular
momentum is not an audited invariant. State and audit inputs are immutable.

## Integer potential F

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

These are the v0.1 input data. For each kind compile immutable knots
at k/200 Å from zero through off, using a fresh Decimal context of 70
digits, ties even. With μ the reduced mass of 1.00794 and/or 15.9994,
a=2π·2.99792458e10·ωₑ·1e−10 sqrt(μ·1.66053906660e−27/(2Dₑ·1.602176634e−19)).
The π literal is 3.14159265358979323846264338327950288. At the knot
put g=exp(−a(k/200−rₑ)), v=Dₑ g², A=2Dₑ g and store nearest S-scaled
(v,−av/100,A,−aA/200). Decimal is a compiler for constants only.
The step never takes a binary floating-point input.

For each of v,A use k,t=divmod(200r,S) and endpoint values and slopes
(y,dy),(z,dz). Let p=2(y−z)+dy+dz and q=3(z−y)−2dy−dz. Evaluate
y+t(dy+t(q+tp)) inside out, flooring each multiplication by t at scale S.
This is cubic Hermite in radius, with derivatives per knot interval.
The switch W(l,h) is S below l and zero above h in hundredths of Å.
In between use t=floor((100r−lS)/(h−l)) and
W=S−floor(t³(10S²−15tS+6t²)/S⁴). Multiply both Hermite values by
the pair's W to obtain V_R,V_A. Off and beyond, all three are zero.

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
y=x−S/8 above it. Use the exact integer square root

    b = isqrt(floor(S³ / (S + floor(22859298 y / 2^24)))).

B=floor(b_i b_j/S). Each pair contributes
nearest-even((V_R−floor(V_A B/S)) U/S) to F. A bond for the census
requires B>S/2 and 10000s < (on_hundredths Q)². Connected components
of exactly two H atoms count as dimers.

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

Calibration uses c₀≈cos(104.5°)=−0.25038. For a pure bend the inverse
mass is G=2[1/m_H+(1−c₀)/m_O]/rₑ². The estimate
Cₘ(2π·2.99792458e−5·1595)²/[G(1−c₀²)] sets the 4.37 eV coefficient
at design precision. The targets guided the model. Stretch frequencies
inherit the diatomic fit and kinetic coupling. No explicit stretch cross
term, polarization, quantum levels or validation of liquid water is implied.

## Exact discrete gradient, scope and error

F is the sum of the integer terms above. For each edge and Cartesian
axis α, vary that independent edge alone by one position integer and
hold the others fixed. Re-evaluate every affected energy, including B,
the shared-O mask, angles and switches. Set

    j_eα = F(d_e−e_α) − F(d_e+e_α)
    J_i += j_e,    J_j -= j_e.

This is the centered finite difference in **oriented bond coordinates**
followed by the incidence map. The physical force multiplier in impulse
units is 2^10 Q dt²/Cₘ=Q/16. The centered slope adds Q/(2U), so
Q²/(32U)=1. Thus the integer result is exact without a final force
rounding. It is the average of forward and backward edge slopes, with
an exact two-unit work identity on each stencil. The off-geometry
extension to independent edges is part of this law. Moving a Cartesian
atom would vary several edges at once, and centered differences of that
kind need not sum to zero. There is no arbitrary-path finite-step work
identity for this kick. Each final term rounding costs at most 1/(2U)
eV versus its internal value and changes a two-sample difference by at
most one integer per term. This rounding bound excludes interpolation
and model error.

Use the integer-time cross energy

    E_t = [F_t + Σ P⁻·P⁺/(4M)] / U.

For successive evaluations f,g and shared p=P⁺ write K=J_f+J_g,
D=nearest-even(p/M). Subtraction gives
4U ΔE=4(F_g−F_f)+Σ(p/M)·K. Therefore the rigorous endpoint bound is

    |ΔE| ≤ [2 |4(F_g−F_f)+Σ D·K| + Σ |K|₁] / (8U).

Here sums cover all atoms. The first part measures local trapezoid
error and the second bounds drift rounding by half a position unit per
component. Summing bounds covers any interval, including seams. This
is a computable a posteriori bound, potentially loose. For an a priori
acceptance guarantee, apply_block checks every endpoint including
genesis against a fixed rational reference ±band. A committed block
can have span at most twice the band (departure at most the band if
referenced to its start). Reject atomically on any violation. Raw test
trajectories run without clipping so a failed band stays visible. There
is no claim of uniformly small drift at arbitrary velocities.

## Locality and cost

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

## Worked check

In a 16 Å box put O at (8Q,8Q,8Q), then H offsets
(2549675538,±3292951572,0), positive y first. With zero momenta,
F=−5327650273006865502 and J=((2,0,0),(−1,−2,0),(−1,2,0)).
Both OH edges and no HH edge are bonds. The first drift is zero.
The regression also checks inverse steps, an all-edge stencil oracle
and cell boundaries. See `tests/test_reactive_bend.py` and the RM-2 run note.
