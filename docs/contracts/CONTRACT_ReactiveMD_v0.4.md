# ReactiveMD v0.4 | Eight substeps per accepted block

QA, 2026-12-29. Proposed ruleset `0x434D0004`.
[`SYNCHRONIZED`](../../src/simtheory/contracts/reactive_md/blocks.py) ·
[Tests](../../tests/test_reactive_md_synchronized.py) ·
[RM-4 registration](../../runs/2026-12-29_reactive_md_rm4_REGISTRATION.md)

## What changes at admission

A successful transition advances exactly one original time interval dt.
Every wallet uses n=8 and h=dt/8. A block with fewer substeps, a partial
boundary or a different policy has no standing under this root. The new
domain separates this rule from single-step [v0.2](CONTRACT_ReactiveMD_v0.2.md)
and variable-n research [v0.3](CONTRACT_ReactiveMD_v0.3.md). It changes
the meaning of an accepted boundary, binds an immutable energy policy
and verifies each increment. Adoption by a registry is a separate action.

RM-3 showed a hot collision that exceeded the old span limit even at
dt/4, with all three hot cases inside it at dt/8. That motivates eight
for this experiment. A close pair can straddle two wallets. Picking the
larger local demand independently for each pair could put the same atom
on two clocks, including in its angle and coordination terms. Propagating
a maximum over an arbitrarily long connected component would require
more than one halo. We have no order-independent local reconciliation
rule for those clocks. The constant integer function n=8 needs no reads,
no handshake and no global reduction. It costs eight maps even in vacuum.
No universal collision speed or accuracy guarantee follows.

## State and root

Adopt the v0.2 exact potential F, edge order, integer tables, element IDs,
masses M=(1032,16383), box L, periodic positions X, validated tuples,
Q=2^32 per Å and U=2^59 per eV. Use v0.3 Subcycle with n=8 and the
frame momentum slots holding signed i64 R, in units of 1/(2n) original
momentum units. The u64 frame tick t counts substeps. Require t divisible
by 8 on entry and publication. Height is t/8. Intermediates are unbounded
integers. Overflow of a stored coordinate, R or tick rejects the proposal.

State.start lifts a nonempty v0.2 tick-zero input with incoming half-step
momentum P by forming v=2P+J(X), R=8v−J(X). State.genesis also accepts a
validated, already staggered n=8 tick-zero Subcycle. This permits supplied
initial conditions such as RM-3's offline permutations of v. There is no
permutation or random draw during a transition.

Set B=lcm(1032,16383), C=16n²B, DEN=C U. The reference A0 is the exact
genesis cross numerator defined below. The genesis policy selects a rational
band β in eV, 0 ≤ β ≤ 1/10. Accept only built-in int or Fraction at the
factory and store a reduced Fraction with positive denominator. In RM-4
use β=1/10 for hot H and 1/100000 for water. A chain fixes these values
once. A verifier must start at the trusted parent root and compare the
candidate with the recomputed child root. Constructing a boundary object
alone provides no proof of a valid history.

Use BLAKE2b-256 personalized by ASCII `st-chem-v04`. Hash the following
bytes in order and return lowercase hex.

1. Unsigned u64 little-endian ruleset, then unsigned u64 little-endian n.
2. The raw 32-byte v0.2 frame root with t and R in their stored slots.
3. A0, numerator(β), denominator(β), each encoded as one sign byte (1
   negative, 0 otherwise), u64 little-endian byte length and the minimal
   unsigned little-endian magnitude. Zero has sign 0 and length 0.

The reference, tolerance, clock and atom order all affect acceptance.
Fast versus reference execution and reporting statistics have no root tag.

## One local substep

All cells read the same pre-kick snapshot. For each oriented edge i<j
with minimum-image vector d=X_i−X_j, vary only that independent edge
by ±1 lattice unit on each axis. Use the full affected v0.2 integer
terms, including screening, coordination, switches and angles, at both
signs. The discrete edge impulse is F(d−e_axis)−F(d+e_axis). Add this
to i and subtract it from j to obtain J. No final scaling or force
rounding is needed. This exact two-point work identity concerns the
edge stencil. A finite drift can still change the measured energy.

For each atom perform the v0.3 map, componentwise where appropriate.

    Rplus = R + 2J
    D = nearest_even(Rplus / (2 n² M))
    Xnext = (X + D) mod L
    Rnext = Rplus
    tnext = t + 1

Reject |D|²>Q². Advance all atoms together, route drifts and rebuild
the neighborhood before the next kick. Never reuse an initial graph for
the rest of the block. Inversion subtracts that drift using Rnext, then
recomputes J at the recovered positions and subtracts 2J. Reversing an
admitted trajectory is a diagnostic, with no extra publication path.

Use floor(L/(7Q)) wallet cells per axis and coordinate floor(X·count/L).
A torus with count ≤3 lies within one periodic halo. There the fast path
calls reactive_fast.forces directly. For larger boxes, fast_forces builds
one sorted list of global atom IDs from each occupied home cell and its
26 neighbors. It gives only those coordinates and elements to the sparse
stencil, takes only home kicks, assigns bonds and pairs to their lower ID
and angles to their central O. b.terms with owners counts the potential
once per term. Positions alone determine forces, so halo momenta are
unneeded. Smaller bins accelerate pair discovery inside this view.

A varied OH edge can change the screened HH edge of a common triangle.
Both H vertices touch the O. Changed coordination affects incident pairs,
whose other endpoints require their own stars. Any shielding O of an HH
edge already touches both endpoints. Including the one-unit stencil halo,
the maximum reach is three links of at most 2Q+1, below 7Q. Angles need
only two. Reindexing preserves the order of all products. One drift can
cross at most one wallet boundary per axis. Locality is per synchronized
substep. Eight successive maps can propagate information outside the
initial halo. Only admission checks, roots and diagnostics reduce globally.

## Audit and atomicity

At each of nine snapshots including the initial and final ones calculate

    A = C F + Σ (B/M) R·(R+2J)
    E = A / DEN  eV.

Use the actual kick at that snapshot, even at t+8 where the next drift
is outside the proposal. Require |A−A0| denominator(β) ≤ DEN numerator(β).
At t=0 require A=A0. This is an absolute policy through the chain. It
implies a span at most 2β. The separate RM-4 span and shift tests retain
the tighter registered cuts on whole trajectories.

For adjacent snapshots f,g let ΔF=F_g−F_f, K=J_f+J_g and r be their
shared half-step Rplus. Cross subtraction cancels the r·r terms. Require

    A_g − A_f = C ΔF + 2 Σ (B/M) r·K.

Since r/(2 n² M) differs from D by at most 1/2 per component, require

    H = 2 |4 ΔF + Σ D·K| + Σ |K|₁
    8 |A_g − A_f| ≤ C H.

Thus H/(8U) bounds the measured increment in eV. Check both relations
on each of eight transitions. The bound can be loose. Sharing a wrong
force in both observables could satisfy the algebra, which motivates
separate reference comparisons. Synchronized kinetic energy replaces
R·(R+2J) by |R+J|² and is used only as a genesis diagnostic.

Check box, n, exact single tick advance, ordered species and all three
components of total R after every substep. Rest masses remain constant.
All candidate frames and diagnostics are private temporaries. Any failure
raises without a returned prefix, state update, callback or retry at
another resolution. audit_block returns an immutable receipt with the new
state, nine A values and eight H values only after success. apply_block
returns its state. The caller publishes only the result of successful
replay. Chaining blocks does not reset A0.

## Worked checks

Put a single H at (16Q−1,0,0) in a 16Q box with original P=M(12,−20,4).
J is zero and R=M(192,−320,64). Ties to even give D=(2,−2,0) every time.
After one block t=8 and X=(15,16Q−16,0). E=140M/U eV at all nine times,
so β=0 accepts exactly. A two-H input at rest at 0 and nearest_even(65Q/100)
on x in the same box ends inside a 10⁻⁹ eV band but leaves it in the
interior. The entire block rejects. Both cases are executable tests.
