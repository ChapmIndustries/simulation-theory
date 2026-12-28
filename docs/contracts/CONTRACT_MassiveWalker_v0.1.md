# CONTRACT_MassiveWalker_v0.1 | XB-13

NA, 28 December 2026. [Plan](../../runs/2026-12-28_massive_walker_REGISTRATION.md)
· [Rule](../../src/simtheory/contracts/massive_walker.py)
· [Report](../../runs/2026-12-28_massive_walker.md)

## What moves, and what pays

This is a confined single-packet quantum walk on two bonds meeting at a
pivot. Four amplitudes interfere in pairs. The expectation of position
goes around a circle. The current is the transfer of its Born weights,
including the interference terms. An internal register at the pivot
determines the hopping angle. The register absorbs the actual signed
local electric work, including the field created in that very step.
When the register empties, hopping stops. The pivot never leaves the
packet's three-site support. The external guide can take impulse, at
zero displacement and zero work.

[XB-12](CONTRACT_WalkReaction.md) rules out paying with a fixed-guide
integral of the unchanged Grover walk. On its cold first move the
field gains sum J²/2 while that integral stays constant. A closed
two-step example also defeats an arbitrary energy function of just
the returning normalized state and sampled links. Here a return of
those observables leaves an independent internal energy unspecified.
It changes already at the first crossing. Altering it at fixed spinor
alters the next rotation whenever it changes the bin. The work can
have either sign. Charging an unobserved, unlimited bank would lack
this feedback and the solvency condition.

The extra degree of freedom is a constitutive choice. The stored energy
is not derived from an eigenphase, and there is no separate award for
spinor norm or centre-of-mass speed. Only the conditional amplitude
update is unitary. The coupled dynamics is nonlinear. This tests the
existence of a bound, energy-limited source. It does not derive a
relativistic mass, a free-particle force law or quantized photons.

## State and one transition

Use East x, North y, arrays [y,x]. Prepared states only, no wire format.
Run one fixed law from genesis. Let g=1/256. In this section fields,
charge and current are divided by g, and energy and doubled momentum
by g². Unbounded integer D is the squared amplitude denominator.
Coordinates (a,b,c,d) encode (a,b,(1+i)c,(1+i)d)/sqrt(D) at pivot X,
east, pivot Y, north. The pivot channels are orthogonal. Initially
(a,b,c,d)=(2,0,1,-1), D=8. The leaf probabilities are p=(b²,2d²)/D,
the pivot's is 1-p_x-p_y. Initial k=1, S=0 in live mode, E=B=0.
Subtract the initial probability distribution as an immobile background.
Use a positive charge, immobile guide n=11 or 14, and these local passes.

1. Compute h=floor(256k+1/2). Reduce the pair (256n,h) by its gcd
   and double both entries, obtaining u,v. Replace each ordered
   amplitude pair (l,r) by (ul−vr,vl+ur), and D by D'=mD where
   m=u²+v². This gives m divisible by 4 even at h=0.
   The normalized matrix is an orthogonal two-port scatterer.
   Each leaf reads its own amplitudes, its pivot partner and the
   pivot register. The pivot can compute both updated weights
   from the old state. Each pair keeps probability 1/2.
2. Deposit J=p'−p on the two oriented pivot links, zero elsewhere.
   On a leaf bond the transfer is the difference of the two leaf
   squared amplitudes, with the factor 2 on the north sector.
   For example the east increment is
   [v²(a²−b²)+2uvab]/(mD). Thus it depends on amplitude signs.
   The net charge at the two leaves is p−p(0), and at the pivot
   it is minus their sum. This gives rho'−rho=−div J exactly.
3. With T_i a forward read, C E=(T_x−I)E_y−(T_y−I)E_x,
   C* B=(B−T_y^-1 B,T_x^-1 B−B), update the staggered fields

       B' = B − C E/4
       E' = E + C* B' − J

   B is the excess magnetic field at the preceding half time.
   Each pass uses one neighbourhood. The backward divergence
   annihilates C*, so div E=rho persists. A full tick is a sequence
   of passes as in XB-12. The zero exterior can be materialized as
   a 489-square box. At t<=240 the support extent is <=1+t in the
   max norm. Only the nonzero patch and a zero guard need storage.
   The implementation grows its patch before each frontier step
   and checks two blank rings. Periodic array shifts encounter only
   zero at the boundary. Neutral and clamped fields stay zero.
4. At the pivot take W=J·(E+E')/2, k'=k+W. Reject a negative account
   before commit. S stays zero. Hence even a zero incident field can
   cost the walker energy. The old k sets this step, the new k sets
   the next one. The angular law is a chosen internal-energy coupling,
   with no reference to a clock, forecast, fit or total field.
5. Accumulate immobile constraint impulses as below. The reductions
   and checks are passive observers. An invalid proposal never updates
   its parent. The experiment admits at most 240 steps.

The direction measured from the density is Z=(1−4p_x,1−4p_y).
The common rotation advances its argument by 2 atan(h/(256n)).
Indeed the real pair starts along (1,0) and the north pair at
−pi/4. Their squared sines give p=(1−cos phi,1−sin phi)/4.
The centre of probability describes a circle of radius 1/4 about
(1/4,1/4). The scale D changes only the representation. In particular
a field site can evolve using its own local fractions without receiving
the new h. A uniform multiplication for storage does not transfer any
physical information across the grid.

## Exact receipts

The grid integers for E,B,J carry denominator D at their own height.
The energy numerators k, supply, field, work and outside in State
use 4D². In old units let q be a current numerator at the new scale.
At the pivot add 2 sum q_i(m E_i+E'_i) to the rescaled energy
numerator. Every old quadratic receipt first scales by m². The
staggered field energy is

    H = sum (|E|²/2 + 2B² − B C E/2).

The change in its magnetic and mixed part equals
−sum B' C(E+E')/2. The curl part of the electric change cancels
that term by adjointness, leaving H'−H=−W. Therefore H+k+S is
constant. The bound ||C||<=sqrt(8) gives
H >= (1−1/sqrt(2)) sum (|E|²/2+2B²).
In physical units 2H<=2g² for a solvent live run. The same bound
holds with k clamped at 1 and a solvent unit support. Both are
below 1/10000. We also check the threshold directly.

For each square of faces [-R,R)² assign one quarter of each of its
four E² terms to each face, plus its magnetic and mixed terms.
This splits a shared edge equally. Summation by parts leaves signed
outgoing (E+E')_tangent (B'_in+B'_out)/4 on each boundary link,
tangents +y,−x,−y,+x on east,north,west,south. Integrate from cold.
There are no exterior sources. Each outside account is the energy
beyond that cut. Check H=inside+outside at R=8 and 16 and the
annular difference every tick. A direct unsplit shadow over the
whole mesh checks both at multiples of 40. Interior storage and
exterior transport are distinct. The two outside counts overlap.

Use the [XB-12 impulse identity](CONTRACT_WalkReaction.md) with R_i=I+T_i.

    P_F = 4 sum B (R_x E_y, −R_y E_x)
    L   = (E_x R_x rho + 4B' R_x J_y, E_y R_y rho − 4B' R_y J_x)
    ΔP_F = −sum L
    P_M' = 2(p'−p),    ΔP_mount = sum L − ΔP_M.

P_M and P_F start at zero. The doubled packet impulse uses a chosen
mass scale g² and one-step centre displacement. It is a kinematic
receipt for the guide, not a second kinetic-energy term. Each fixed
cell collects its L. Only the pivot offsets the packet change.
The sparse implementation skips zero factors. It advances P_F by
the exact identity, checks the total every step and directly sums
the field formula every 40 steps. Impulse numerators use D².

## Controls and worked example

Powered starts S=1, applies W to S and keeps k=1. Neutral turns off
both charges and hence all electric work. Frozen keeps the mobile
charge and countercharge but an imposed cancelling distribution
and current hold the total source at zero. The latter is a null
experiment with nonzero mobile transfer. Neither null can supply
work. The independent unloaded ray is (2A,2B,A+B,B−A) for
A+iB=(n+i)^t. Compatibility is a separate supported sector using
the original XB-9 Radiator, accounts and state space. Switching on
support in the new bound walk alone cannot create a Grover lattice.

Write N=n²+1. The first transfer (x,y)=(1,−n)/(2N) produces
E'=−J, B'=0, H'=1/(8N), k'=1−1/(8N). At n=11 the cost is
1/976 of the initial energy. At n=14 it is 1/1576. The second
rotation is still unloaded. Its transfer is
(u,v)=(3n²−1,−n(n²−3))/(2N²). At the pivot E₂ equals
(−x/2−y/4−u,−y/2−x/4−v). The new shadow is
[4N²+3(n²−1)N−2n(n²−1)]/(16N³), strictly between 1/512
and 3/512 at both settings. The third live bin is 255, against
256 with support. This is an observable return to the walker.
