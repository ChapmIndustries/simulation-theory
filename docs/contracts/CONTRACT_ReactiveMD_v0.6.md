# ReactiveMD v0.6 | One free flight or eight local kicks

RB · proposed block domain 0x434D0006 · 2026-12-29
[`ADAPTIVE`](../../src/simtheory/contracts/reactive_md/blocks.py) ·
[Optional accelerator](../../src/simtheory/_rm8.cpp) ·
[Tests](../../tests/test_reactive_md_adaptive.py) ·
[RM-8](../../runs/2026-12-29_reactive_md_rm8.md)

## Scope and state

An isolated atom can coast for the whole block. Every possible interaction
inside the certified displacement margin stays on the fine clock. A
cluster here means the endpoints of a candidate edge or a singleton.
Clusters can overlap. All endpoints of every candidate have the same
clock by construction. A connected component need never be enumerated.

Use the exact [v0.4](CONTRACT_ReactiveMD_v0.4.md) State including its
genesis, band, reference, frame encoding, tick, units and root. One
accepted block still advances one original interval, i.e. eight ticks.
The state root deliberately remains comparable with prior runs. The
new posting is a Receipt with its own domain and the prior state root.
A state root alone does not identify the scheduling law. A deployment
must require the v0.6 posting for this domain. No registry change here.

Use Q=2^32 per Å, U=2^59 per eV, n=8, masses 1032 and 16383, and the
unchanged integer v0.2 potential F and impulses J. The h=dt/8 staggered
momentum R remains in units of 1/16 of the original momentum. The frame
has periodic integer X, i64 R and u64 tick divisible by eight at both
boundaries. Use unbounded intermediates or prove sufficient width.
Reject storage overflow, altered species order, box or clock, nonexact
policy, or changed total R on any axis. No randomness during a block.

## Count rule and neighborhood

Take a simultaneous entry snapshot. Put s=Q/8. For edge ij let h be
170, 180 or 200 for HH, OH or OO, respectively. Distances and drift
norms are Euclidean in integer coordinates. Reduce each positional
difference to the half-open minimum image [−L/2,L/2). Make ij a candidate
exactly when

    10000 |X_i − X_j|² <= (h Q + 100 (1 + 2s))².

The one-unit margin protects both signs of the finite difference. Write
D_i = nearest_even(R_i/(128 M_i)) componentwise. Atom i gets count 8
if incident to any candidate or if 64 |D_i|² > s². Otherwise it gets 1.
The displacement test is strict. The distance test includes equality.
An atom's speed flag does not promote its neighbors. Index counts in
immutable global atom order. Freeze these counts for the whole block.

Use floor(L/(2Q+1+2s)) bins on each axis with floor(X count/L),
periodic. Even at L=7Q there are at least three bins. Only one layer of
26 adjacent bins and the home bin need examining. Bin widths are at
least the search radius and less than 3Q. This lookup fits within the
7Q wallet halo. A remote change outside this radius cannot enter either
input to an atom's count. Even a chain of touching candidates cannot
relay the flag. A remote failure may invalidate a whole proposal.

## Map, certificate and failure

A count-one atom takes a single drift (X+8D) mod L, R unchanged.
Round before multiplying by eight. Its position at phase k, only if
needed for checking, is (X+kD) mod L. Its contribution to the energy
numerator is the same at all nine phases. It contributes zero to work,
potential, impulses and the rounding bound.

For the count-eight subset, at each phase rebuild the current interaction
stencil in that subset, preserving global order. Use the v0.4 rule for
coordination, angular arms, ordered shielding products and both signs
of each edge variation. For each axis the kick on the lower endpoint is
F(d−e)−F(d+e) and the other receives its negative. The formula is

    R' = R + 2J
    D = nearest_even(R'/(128M))
    X' = (X+D) mod L.

Require |D|² <= Q². Accumulate signed unwrapped fine displacements
relative to the start. At any snapshot where all are within s, every
initial noncandidate is still strictly beyond hQ/100+1, by the triangle
inequality on the torus. This also holds for any two coasting atoms at
every snapshot. An edge beyond that radius contributes zero for the
unperturbed graph and either stencil sign. Therefore at a certified
snapshot one can filter the initial candidates by the **current**
stencil radius. Never reuse weights, impulses or a frozen bond graph.

At an uncertified snapshot, use the full current local neighborhoods.
If a fine atom and a coasting atom are then at or inside their species
stencil radius, reject even for zero impulse. Otherwise all fine-fine
interactions are still evaluated. Apply this check also at phase eight.
A fast implementation may drop the cache and recompute the same block
on the same schedule. No resolution retry, contact interpolation, core
softening or partial publication is allowed. An all-eight block has no
extra geometric rejection. A mixed block can reject a v0.4-admissible
path. This conservative failure is observable and carries no child.

The Python implementation uses v0.4's sorted home-halo forces on the
active subset. The native implementation builds incident lists from
local candidate edges. On changing one edge, its own effective weight
and any HH weight screened by that OH can change. Recompute pair terms
incident on their endpoints and the OH angles involving the changed
arm. Other terms cancel. Each screening O touches both H vertices.
Coordination needs one further star. The stencil needs at most three
links of length 2Q+1, below 7Q, or three candidate links of length
2Q+1+2s, also below 7Q. Locality is per scheduling or force phase.
Successive phases can transmit information. Conservation, validation,
hashing and instrumentation reduce diagnostics globally.

## Energy and reversibility

Write B=lcm(1032,16383), C=1024 B, DEN=C U. For phases 0 through 8
compute the actual cross numerator including the kick at the endpoint

    A = C F + Σ (B/M) R · (R+2J).

Require A=A0 at genesis. At all nine phases require
|A−A0| denominator(β) <= DEN numerator(β), using the immutable parent
reference A0 and rational band 0 <= β <= 1/10 eV. For each adjacent pair
use shared momentum r, actual drift D, K=J_before+J_after and require

    ΔA = C ΔF + 2 Σ (B/M) r · K
    H  = 2 |4 ΔF + Σ D · K| + Σ |K|_1
    8 |ΔA| <= C H.

The first line follows by expanding the two cross products. Substituting
r=128 M (D+ε), |ε|<=1/2 componentwise gives the bound. These are exact
integer audits of an energy that can fluctuate. The band limits that
fluctuation. The rules do not assert constant mechanical energy.

Proof of equivalence on acceptance proceeds by induction. At k=0 the
omitted edges and their stencils vanish. Whenever the phases agree,
all nonzero impulses equal v0.4's and every omitted atom has constant
R. Its next v0.4 drift is D again. Thus the fine and virtual free
positions, momenta, and all audit terms agree at k+1 under the separation
check. This proves exact equivalence including the all-eight case.
Conversely the physical child uniquely determines its predecessor by
subtracting each fine drift using outgoing R, evaluating J at the
recovered positions and subtracting 2J, eight times. Recompute the
schedule at that parent. Choosing a new schedule at the child is not an
inverse. The diagnostic undo checks parent binding and forward replay.

## Posting

A Receipt holds the child State, lowercase parent state root, counts,
nine A values and eight H values in time order. Require exact tuples of
plain integers and one byte per atom equal to 1 or 8. Reject malformed
or partial postings. The posting root is BLAKE2b-256 personalized by
ASCII st-chem-v06 over the following concatenation.

1. Domain 0x434D0006 as little-endian u64.
2. Parent and child v0.4 state roots, 32 raw bytes each.
3. Little-endian u64 count length, then the count bytes.
4. All A then all H using the v0.4 sign byte, u64 little-endian length
   and minimal little-endian magnitude, with zero encoded positive and
   length zero.

Given a trusted parent, verify the exact shape and parent, rederive
the counts and replay the Python map. Compare the entire receipt.
Use audit_block for posting. apply_block returns only the physical
state. forced_fine is an off-ledger timing control. Its output on a
mixed start fails verification. There is no caller-supplied force cache.

## Worked checks

* A lone H in L=16Q starts at (16Q−1,0,0) with original momentum
  M(12,−20,4). It takes one drift with D=(2,−2,0) and finishes at
  (15,16Q−16,0). All nine energies are 140M/U eV.
* Two stationary O atoms exactly 2Q+1+2s apart get (8,8). One unit
  farther gives (1,1). An OO tangent approach at relative speed Q/2
  per fine step with perpendicular offset 2Q+1 can just touch a coasting
  atom at phase four and leave by phase eight. Reject it. At offset
  2Q+2 the motion is admitted.
* The mixed two-H case at separation nearest_even(65Q/100) with a
  distant stationary O has counts (8,8,1). A 10^−9 eV band rejects
  the interior excursion despite a final energy inside the band.
