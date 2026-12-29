# ReactiveMD v0.5 DRAFT | A local water force field

QC, 2026-12-29. Proposed rule 0x434D0005, implemented by
src/simtheory/contracts/reactive_water5.py. Opt-in research contract.
No activation, migration or change to earlier roots. The mechanical
parent is CONTRACT_ReactiveMD_v0.2.md at base
5c8f0ea85220430b4f74cada02fbdcf71232685d. This proposal does not
select a substep policy for other drafts.

## Purpose

An isolated OH and an OH arm in water have different equilibrium lengths
and curvatures. A second H close to O changes the energy of the entire
three-atom group. This draft replaces the local quadratic part of that
group's energy while retaining the parent pair tables, core, bond order,
HH screening, cutoffs and census. The change is active only while both
OH arms interact. An additional neighbour on that oxygen suppresses the
change. There is no permanent molecule label and no test of a bond flag
in the energy.

## Inherited state and notation

The canonical input is a frozen State(box, species, x, p, tick). Copy
v0.2 validation, order, minimum image, drift bounds and audit semantics.
Species H=0 and O=1. Use unbounded intermediate integers. Wrapped positions
are in 1/Q Å, Q=2^32. The even box length L obeys 7Q ≤ L < 2^63. The
incoming half-step momenta are signed 64-bit integers, tick is unsigned
64-bit and masses M=(1032,16383) in 1/1024 amu. Energies are integers
in 1/U eV, U=2^59. Auxiliary scale S=2^96. N(a,b) means round a/b to
nearest, ties to even, including for negative a. All other divisions
marked floor round toward minus infinity. isqrt is the nonnegative
integer square root. Decimal is used only by the unchanged v0.2 knot
compiler. No floating-point coordinates, force constants or energy
tolerances enter the ledger.

For oriented edge i<j take d=X_i-X_j in [-L/2,L/2) on each axis. Retain
the parent candidates through |d|≤2Q+1. Each oxygen builds a star of
outward vectors a to its neighbours, using -d if it is i and d otherwise.
Include OO in both oxygen stars. Use the raw parent radial switch W for
each neighbour, before any valence multiplier, including on OO. A zero
switch has no effect. Carry the candidate into both stencil samples even
when its unperturbed switch is zero.

## The isolated OH expansion

Let V(r) be the unswitched v0.2 OH repulsion minus attraction with unit
bond order. Compile its value v, slope l and curvature k at r*=0.95785 Å
from the very same Hermite knots. Use integer S-scaled values throughout.
For (j,t)=divmod(95785·200,100000) and m=100000, subtract the attractive
value and slope from the repulsive value and slope at knots j,j+1,
obtaining (y,dy),(z,dz). Slopes are per knot interval. Set

    p = 2(y-z)+dy+dz
    q = 3(z-y)-2dy-dz
    v = N(y m³+dy t m²+q t² m+p t³, m³)
    l = N(200(dy m²+2q t m+3p t²), m²)
    k = N(40000(2q m+6p t), m)

This differentiates the interpolating cubic before evaluation floors.
It supplies constants for the energy only. All actual impulses come
from integer energy samples. For reproduction the three integers are

    -365836762090026428073502774631
    -47475589129237453039135810229
     4183844844943502133842993783200

## Local coordinates and forces encoded as energy

Take D=N(100872 S,10000), R=floor((95785 Q)²/100000²),
C=-floor(25038 S/100000) and T=isqrt(S²-C²). For each unordered pair
of H arms a,b of that O, define x from a and y from b by the same rule

    d = isqrt((a·a) 2^128) - N(95785 S,100000)
    x = N(36 d S², 36 S²+625 d²)
    c = floor(4 R (a·b) S / ((a·a+R)(b·b+R)))
    z = N((C-c) S, T)

In physical units x approximates the extension d_r divided by
1+(d_r/0.24 Å)². It agrees through second order at zero and stays
within 0.12 Å up to rounding. The radial factors in c have magnitude
at most one and zero first derivative at sqrt(R). Thus z approximates
the change in angle in radians to first order and stays finite at
overlap. The sign follows d cos(theta)/d theta = -sin(theta).

For each entry below take K=N(n·10^7·S,1602176634). The input n is
in thousandths of an attojoule with lengths in Å and angles in radians.

| Entry | n | Role |
|---|---:|---|
| Krr | 8460 | curvature of either OH |
| K12 | -103 | stretch coupling |
| Ktt | 703 | bend stiffness |
| Krt | 258 | coupling from either stretch to bend |

For pair i,j let W_i,W_j be the raw arm switches. Start P=S. For each
other neighbour k of O in increasing original atom ID, update
P=floor(P(S-W_k)/S). Skip zero W_k. Do not replace the product with
a count, include the two selected arms in P, or double OO weights.
Use the following full integer numerator and separate nearest-even
roundings. A2 is the parent's integer angle energy for these vectors,
including W_i W_j and its original 0.96966 Å cosine regularizer.

    g = 2(-D-2v)S² - 2l(x+y)S + (Krr-k)(x²+y²)
        + 2 K12 x y + Ktt z² + 2 Krt (x+y) z
    delta_ij = N(g W_i W_j P U, 2 S^6) - N(A2 P, S)
    F5 = F2 + sum over O and its unordered H pairs of delta_ij

When P=S the old angle cancels exactly. At the isolated bent geometry
the HH contribution is fully screened, both OH orders are one and all
switches are on. Ignoring table and lattice quantization, expansion
through second order gives

    -D_e + Krr (dr1²+dr2²)/2 + K12 dr1 dr2
         + Ktt dtheta²/2 + Krt (dr1+dr2) dtheta

Here constants are in physical units. The -2v term corrects the well
depth at the shifted radius. The slope term cancels the inherited
radial gradient there. Curvature subtraction prevents a double spring.
A negative K12 lowers the symmetric stretch stiffness and raises the
antisymmetric one. The difference in frequency also depends on the mass
matrix and stretch-bend mixing. The quadratic form is positive definite
since Krr-K12>0, Krr+K12>0 and (Krr+K12)Ktt>2 Krt² in physical units.

The parent's quintic switches have zero slope and second derivative at
both ends before quantization. Both terms in delta vanish as either OH
arm leaves. Integer rounding can still give individual one-unit jumps.
A third fully switched neighbour suppresses the added energy for that
pair. With three fully switched H arms, all pair corrections vanish.
For fractional switches each weight is bounded by its counterpart
without floors. The sum of the latter normalized weights is at most
one, since each is the probability of a different exact set of two
active H edges in independent Bernoulli trials. This limits rewards for
extra coordination. It does not describe ionic or hypervalent oxygen.
No H-centred occupancy gate is introduced, so one H can influence
several O stars in a crowded environment.

## Exact stencil, locality and transition

The parent impulse is retained. For each oxygen star total A, outward
arm a_i and axis e, form j=A(a_i-e)-A(a_i+e) with the other independent
arms held fixed. Recompute all weights and angle terms, including those
where that arm acts only as a blocker. Add j to neighbour i and -j to
the oxygen along e. Sum both stars for OO. The outward sign convention
gives exactly the incidence image of F5(d-e)-F5(d+e) because finite
differences distribute over the already rounded integer summands.
In parent units Q²/(32U)=1. No final force rounding, clipping, derivative
table or Cartesian projection occurs. The exact work identity applies
to the two-endpoint edge stencil. A multi-atom drift has a separate
error bound below.

As in v0.2, use floor(L/(7Q)) cells per axis, mapped by floor(X count/L).
Candidate discovery uses smaller bins and periodic adjacent bins. The
parent terms have diameter at most 3(2Q+1)<7Q. Each additional star
has diameter at most 2(2Q+1)<7Q, including blockers. Every receiving
atom can therefore recompute all its incident contributions inside its
own cell and the 26 touching cells. The reference enumerates stars once
and adds only to their endpoints. This is an equivalent sum of local
outputs. Energy counts a star once at O. No global audit feeds a kick.
At high density this reference is costly. For degree d a naive star
energy costs O(d³), and all its differences cost O(d⁴).

For any two atoms there cannot be an O with two H neighbours, for
any separation or stencil offset. Thus the sum and all its differences
are identically zero in H2, OH and O2. The parent integer potential,
impulses, census and mechanical trajectory are inherited everywhere
in each isolated diatomic, including switch endpoints and overlaps.
The same reasoning holds in pure hydrogen. Versioned roots differ.

Use P+=P-+J and drift each component by N(P+,M), rejecting a vector
longer than Q. Wrap, increment tick, revalidate. Unstep undoes the drift,
then subtracts that position's v0.5 kick and decrements tick. Hash the
little-endian unsigned 64-bit rule followed by the 32-byte v0.2 root of
the same fields with BLAKE2b-256, personalization st-chem-water5.
Momentum and species are exact. For E=[F5+sum(P-·P+/(4M))]/U use the
inherited exact rational audit. For adjacent evaluations with shared
momentum p, drifts Dp=N(p,M) and kick sums K, the bound remains

    |delta E| ≤ (2 |4 delta F5 + sum Dp·K| + sum |K|_1) / (8 U).

This follows by subtracting the two cross energies and bounding
componentwise rounding by one half. apply_block checks the reference
band at every endpoint including genesis, refuses the wrong state class
and returns no partial block on failure. Energy need not be invariant
to the last integer. Angular momentum and long-time stability are open.

## Worked example

In a 16 Å box with O at (8Q,8Q,8Q), H offsets
(2518621751,±3252845051,0), positive y first, all momenta zero and tick
zero, F5=-5814874900635093409. The kicks in O,H,H order are
((2,0,0),(-1,0,0),(-1,0,0)). Both OH arms alone are bonds. After one
step positions are unchanged and momenta equal those kicks. The initial
root is ac23fb068d9fc5ccedb4c635b9bd7004cc16cdeb160238b32bfb53f6fdca9298.
See tests/test_reactive_water5.py and runs/2026-12-29_reactive_md_rm6.md
for the checks, data provenance and limits on interpretation.
