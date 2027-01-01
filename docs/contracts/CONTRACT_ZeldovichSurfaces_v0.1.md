# ZELDOVICH_SURFACES v0.1 · law 22

Ruleset `0x434D0015`, domain `st-chem-v21`, snapshot `ee0b5fa`. One
ordered atom and diatom carry a single electronic mark throughout an
isolated encounter. Positions determine the forces for that mark.
A bond list is diagnostic. No bond test, observed product, time direction,
collision energy or running temperature chooses a surface. This contract
does not model spin relaxation, surface hopping or multiple encounters.

The pair table, rounding, halo and block conventions below follow the
[law 21 specification](CONTRACT_ZeldovichSaddle_v0.1.md) where applicable.
All rules needed here are restated. The independent implementation may
use the standard library. It must derive its own tables, amplitudes,
electronic decisions, dynamics, policies and digests from the text.
Only the unmarked initial data need be supplied by a launch sampler.

## Interface

Use immutable records with structural equality. This Python binding gives
the comparison driver a common interface.

* `Launch(box, species, x, p, tick=0)` is the reference's unmarked input
  record corresponding to the production law-15 frame. It needs only the
  fields and frame bounds below. `prepare(launch, temperature, nonce)`
  returns a marked `Frame`. Module functions `probabilities`, `label`,
  `draw`, `height` and `barrier(r, s, height)` are specified below.
  Export integer scales `Q`, `F`, `U` and `DEN` at module level.
* `Frame(box, species, x, p, tick=0, *, nonce, temperature, sheet)`
  has `forces()`, `energy()` (Fraction), `momentum()` (integer triple),
  `step()`, `undo()`, `flip()` and `root()`. Use frozen dataclasses
  supporting field replacement for frames, boundaries and receipts.
* Export `ZELDOVICH_SURFACES` with `ID=22`, `RULESET`, `DOMAIN` (bytes),
  `N=8`, `DEN`, `FrameType=Frame`, `State=Boundary`, `Receipt=Receipt`,
  `forces(frame)` (same evaluation as the frame method), `potential`,
  `genesis`, `start`, `audit_block`, `apply_block`, `verify` and `undo`.
  Boundaries and receipts each have a `root()` method. Heights of
  boundaries and receipt counts are properties.

## Representation

* Coordinates use Q32 Å with unit `Q = 2^32`. Radial energies and slopes
  use `F = 2^40` per eV and per eV/Å respectively. The returned potential
  uses `U = 2^59` per eV. Each integer kick component J represents
  J/2^28 eV/Å. The fine staggered momentum p advances by 2J.
  In velocity terms p has scale `16 Q m_i` per Å per coarse step.
  A coarse step is eight fine ticks. For physical reporting its duration
  in fs is `sqrt((1.66053906660e-17 / 1.602176634e-19) / 2^14)`.
  No physical time conversion occurs in the integer update.
* Preserve atom order. Index is identity.
  The periodic cube side is an even integer in [7Q, 2^63), tick an integer
  in [0, 2^64). Species is an exact tuple of integers H=0, O=1, N=2 with
  dynamical masses `m=(1032,16383,14339)` in 1/1024 u.
  Marked frames admit only the four triples below.
  Both x and p are exact tuples of one exact 3-tuple of integers per atom.
  Coordinates lie in [0,box), momenta in [-2^63,2^63). Enforce these bounds
  on every resulting frame. Integers exclude bool and subclasses.
* Unless specified for knot construction, use unbounded signed integers.
  `//` floors even for negatives, remainder is nonnegative for positive
  divisor, `isqrt` floors. `R(a,b)` for b positive is nearest a/b, ties
  to even. With q,r = divmod(a,b), add one to q exactly when 2r>b or
  2r=b and q is odd. `M(a,b) = R(a*b,F)`. Preserve every rounding point.
  Powers use mathematical notation here. In formula blocks `**` means power.

## Local preparation and electronic mark

The ordered species are exactly NOO = (2,1,1), OON = (1,1,2),
ONN = (1,2,2) or NNO = (2,2,1). Site 0 is the projectile at launch,
sites 1 and 2 the target. The encounter address consists of that
ordered tuple, an integer temperature tag from the table and an integer
nonce in [0, 2^64). The caller supplies the nonce. Divide each table
entry by 10^12 as an exact rational to get o and no. Tag 0 denotes
unresolved fine structure.

| Tag | 10^12 o | 10^12 no |
| ---: | ---: | ---: |
| 0 | 9000000000000 | 4000000000000 |
| 2000 | 8526377907704 | 3830514693449 |
| 2500 | 8616258095683 | 3863221875907 |
| 3000 | 8677483978624 | 3885350692244 |

`probabilities(species, temperature)` returns a dictionary of sheet to
Fraction in the following insertion order. The final bin absorbs the
exact remainder. Preserve the order even when the last key is 0.

| Species | First | Second | Third |
| --- | --- | --- | --- |
| NOO | 2 → 2/12 | 4 → 4/12 | 6 → 6/12 |
| OON | 2 → 2/(o no) | 4 → 4/(o no) | 0 → 1 − 6/(o no) |
| ONN | 3 → 3/o | 0 → 1 − 3/o | |
| NNO | 3 → 3/(4 no) | 0 → 1 − 3/(4 no) | |

`label(species, temperature, word)` requires an integer in [0, 2^128).
Set n to the least common multiple of the **reduced** denominators.
Return None for word ≥ 2^128 − (2^128 mod n). Otherwise use word mod n
as a zero-based index into consecutive bins of integer widths n times
their probabilities, inclusive left and exclusive right. A residue
outside all bins is an arithmetic error.

`draw(species, temperature, nonce)` tries counters 0 through 2^64 − 1.
For each counter, hash the three species bytes followed by a two-byte tag,
nonce in eight and counter in eight, all unsigned little-endian.
Use unkeyed BLAKE2b, personalization ASCII `st-rm34-sheet`, digest
length **16 bytes**, other parameters at defaults. Interpret the digest
as an unsigned little-endian word. Return the first label other than
None, including 0. Exhaustion raises ArithmeticError. Validate types
and bounds before using cached results.

`prepare` requires the exact unmarked input type at tick zero. Both
targets must have minimum-image squared distance from site 0 at most
(7Q)^2. Retain the supplied staggered momentum unchanged. Attach
the address and its drawn sheet. No further launch geometry or momentum
test applies. Every marked frame validates that its integer sheet equals
the draw for its address, even on direct construction. The 7Q launch
test applies only at preparation. Each site carries the original mark
and identity after separation, reaction, clock reflection and inversion.
To compare sheets at fixed geometry, prepare a new address with another
valid draw. Mutating the label alone is invalid.

**Bin example.** NOO uses n=6 for every tag. Residues 0, 1–2 and 3–5
give sheets 2, 4 and 6 respectively. The final four words are rejected.
For OON at tag 0, n=18 and those widths become 1, 2 and 15 with final
sheet 0.

## Local graph and ownership

Let n = box // (7Q). Cell coordinates are `floor(n*x/box)` componentwise.
For each occupied home cell use only that cell and its 26 periodic neighbors,
deduplicated. When n <= 3 the halo spans the cube and one evaluation with
everyone home is equivalent. Otherwise sort halo atoms by global index.
The owner set consists of that cell's home atoms in the local indexing.

For i < j use the minimum image d pointing from j to i, componentwise
`(x_i - x_j + box//2) % box - box//2`. Include the edge exactly when
`D = dot(d,d) <= (2Q+1)^2`, including coincident sites. Set r = isqrt(D).
A spatial search may use box // (2Q+1) bins per axis with the same 27-bin
rule. Keep even the zero radial rows in the adjacency graph. The law's
`potential(species, edges, *, sheet=None)` requires an allowed ordered
triple and an explicit integer sheet among its keys at tag 0. Use
the supplied map (i,j) to d as assembled, with all vertices owners.
It returns V alone and does no position search or edge validation.
A sheet probe needs no nonce. For both this probe and frame forces,
retain original site identities even when a local halo omits site 0.

Compute every radial row and neighborhood sum in the halo. Charge a pair
energy and its bond flag only to the home of i, the smaller index. Charge a
path energy only to its central O's home. For **kicks** retain every
contribution incident on a home atom, irrespective of the energy owner.
Discard other atoms' partial kicks before merging. Sum owned energies and
sort all bond pairs lexicographically in global indices. A kick may depend
on many edges, each reachable from its atom along a path of at most three
edges. The distance bound 3(2Q+1) is strictly inside 7Q.
The barrier needs only two edges. These are neighbor reads even at seams.

## Radial table

Use unordered species pairs. Only kinds 2, 4 and 5 are needed. D_e is in eV,
r_e in Å, nu in reciprocal cm and low/high in hundredths of an Å.

| Kind | Pair | D_e | r_e | nu | low | high |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | OO | 5.213 | 1.20752 | 1580.19 | 160 | 200 |
| 4 | ON | 6.624661 | 1.15077 | 1904.204 | 150 | 200 |
| 5 | NN | 9.905180 | 1.097685 | 2358.57 | 145 | 200 |

Immutable knots sit outside the ledger. For this construction alone use
decimal arithmetic (Python Decimal semantics, precision 70, ROUND_HALF_EVEN,
Emin -999999, Emax 999999, clamp 0, capitals 1, empty flags and traps).
Parse decimal literals exactly, perform each operation in that context,
multiplication and division left to right. Use decimal masses
`(1.00794,15.9994,14.003074)` in species order, denoted by h_i.
For k = 0 through 2 high inclusive use decimal division in this block.

    mu = h_i*h_j / (h_i+h_j)
    pi = 3.14159265358979323846264338327950288
    a = 2*pi*2.99792458*nu * sqrt(mu*1.66053906660e-27 / (2*D_e*1.602176634e-19))
    g = exp(-a * (k/200 - r_e))
    t = max(0, (k-2*low)/(2*(high-low)))
    w = 1 - t**3 * (10 - 15*t + 6*t*t)
    dw = -30*t*t*(1-t)**2 / (2*(high-low))
    rep = D_e*g*g
    att = 2*D_e*g
    row = (w*rep, (dw-a*w/100)*rep, w*att, (dw-a*w/200)*att)

Multiply each entry by F then round to an integer half-even. The entries
alternate value and derivative **per knot**. For integer distance r >= 0,
set k,t = divmod(200r,Q). Return four zeros at k >= 2 high. Otherwise
interpolate repulsion and attraction separately using value/slope pairs
(x,u) and (y,v) from knots k and k+1. In this block each // is a floor.

    c = 2*(x-y) + u + v
    d = 3*(y-x) - 2*u - v
    value = max(0, x + (u + (d + c*t//Q)*t//Q)*t//Q)
    slope = 200 * (u + (2*d + 3*c*t//Q)*t//Q)

The slope is independent of the clamp. Denote the results by P, P' for
repulsion and A, A' for attraction. Slopes now use units per Å.
The radial result order is (P, A, P', A').

## Saturation and impulses

For connected sheets 2, 3 and 4 use the entire edge set in this
section. For closed sheets 0 (spectator) and 6 (sextet) use **only**
the original target edge (1,2) if present. Each other edge on a
closed sheet contributes just repulsion P and its slope P', using
the same ownership and projection rules. Cross edges then have no
bond, never enter the target's normalization and never add a saddle.

In a triad every two edges meet. For each retained edge e the union of
the two endpoint stars therefore contains each retained edge exactly
once. Let S be isqrt of the sum of A_h squared over those edges. Every
retained edge in this halo has that same S. Use the equal-norm branch
of the saturated pair model on each retained edge.

    pair_energy = P_e - (R(A_e**2,S) if S else 0)
    f = R(A_e*F,S) if A_e else 0
    pair_slope = P'_e - R(A'_e*f,F)
    bond = 2*A_e > S and 10000*D < (low*Q)**2

D is the unfloored squared displacement for e. A zero radius contributes
energy and may bond but supplies no radial impulse. For any slope g on
an edge of radius r>0 apply the projection independently per component.

    impulse = R(-g*d_component, r*4096)
    J_i += impulse
    J_j -= impulse

Initialize J to zero. Apply the rule separately for the pair and each
individual path contribution. Combining slopes before rounding changes J.

## Anchored doublet and quartet

Sheet 3 is the connected triplet. It uses the saturated pairs alone
and `height(3) = 0`. For sheets 2 and 4 add the path terms below.
Compute `height(sheet)` on this connected domain only. The TS1 inputs
are 8.07 kcal/mol for sheet 2 and 15.01 for sheet 4, as adopted in
[RM-34](../../runs/2026-12-31_rm34.md) from Table 1 of
[San Vicente Veliz et al.](https://doi.org/10.1039/C9CP06085E).
Use the following exact rational calculation. Round only where shown.

1. Let `s0 = 2 R(120752 Q, 200000)`. For NOO use the above saturated
   pair energies alone to compute V0 in Q59 on just (1,2) with
   displacement (−s0,0,0). Compute V1 on the same map extended with
   (0,1) of displacement (−7Q/4,0,0), recomputing the norm.
2. Let T be the sheet's TS1 number times
   `4184 / (6.02214076e23 * 1.602176634e-19)`, treating both decimal
   literals as exact. HEIGHT is the nearest even-tie integer to
   `F * (T − (V1 − V0)/U)`. Hold this Q40 amplitude fixed on either
   entrance. The subtraction removes the pair energy increase at the
   linear reference geometry.

Use `barrier(r, s, height)` with the Q40 HEIGHT calculated above.
For each unordered O–O edge choose each end in turn as center. For each
N–O edge meeting that center count one path, without a bond test. Let r
be the N–O radius and s the O–O radius. The energy and both slopes are
zero unless 3Q/2 < r < 2Q and s < 2Q. Inside the support calculate

    u = (4*r - 7*Q) * 256
    a = F - M(u,u)
    b = M(a,a)
    v = M(HEIGHT,M(b,a))
    g = M(HEIGHT,-24*M(u,b))

When s <= 3Q/2 return (v,g,0). Otherwise use the small tail on either
side of the midpoint with exactly these products, including at ties.

    t = (2*s - 3*Q) * 256
    x = min(t,F-t)
    y = M(x,x)
    tail = M(M(y,x),10*F - 15*x + 6*y)
    w = F-tail if t <= F//2 else tail
    dw = -60*M(y,M(F-x,F-x))
    return (M(v,w), M(g,w), M(v,dw))

The triple means Q40 path energy, N–O slope and O–O slope. Project each
nonzero slope on its own edge in index orientation. At s=0 its slope
vanishes. Return `Evaluation(potential, kick, bonds)` with potential V
equal to the sum of owned Q40 energies multiplied by 2^19, kicks in atom
order, and the unchanged sorted pair flags. All arrays are tuples.

**One-path example.** Use NOO on sheet 2 or 4 in a box of side 70Q.
Put N at (box-7Q/4,0,0),
the central O at the origin and the other O at (5Q/4,0,0). The increment
over the base pair model is exactly `HEIGHT * 2^19`, both extra slopes
zero. Moving the second O to (7Q/4,0,0) makes the path energy M(HEIGHT,F/2)
and the O–O slope M(HEIGHT,-60*M(F/4,F/4)).

## Fine map

For a row of momentum q define the displacement by
`delta_k = R(q_k,128*m_i)`. Reject if dot(delta,delta) > Q² for any
atom. `step()` first sets q=p+2J(x), then x'=(x+delta(q)) mod box
componentwise, p'=q and tick'=tick+1. `undo()` first computes
x_old=(x-delta(p)) mod box, decrements tick and evaluates the old kick at
x_old. Set p_old=p-2J(x_old). The time reflection `flip()` preserves
positions and tick and maps p to -p-2J(x). This negates the centered
momentum p+J. A mirror experiment sets the reflected clock separately.

## Energy, admission and replay

Let `V` be the integer potential after the left shift, `J` the kick at the current positions,
`m_i` the species mass integer of atom i, and `U = 2^59`. Momentum is the componentwise
sum of the stored `p_i`. The exact energy E in eV uses the staggered cross product.

    E = V/U + sum_i [dot(p_i, p_i + 2 J_i) / (1024 U m_i)]
    L = lcm(1032, 16383, 14339, 12288) = 962215268352
    DEN = 1024 U L = 567991641571363260041441128218624
    A = DEN E = 1024 L V + sum_i [(L // m_i) dot(p_i, p_i + 2 J_i)]

The fourth mass preserves the inherited carbon denominator even though
law 22 admits only O and N. Store A as an integer with this
fixed denominator even when E reduces. A nonintegral product DEN E is an arithmetic error.

Use exact law-22 types for frames, boundaries and receipts throughout these operations.
Reject foreign types and subclasses. Integer fields exclude booleans. Reject violations
with ValueError and no committed prefix unless otherwise specified.

* `Boundary(frame, reference, band)` requires a fine tick divisible by 8, an arbitrary
  signed integer reference in units of 1/DEN eV and an exact Fraction band `a/d` in eV,
  reduced with d positive and `0 <= a/d <= 1/10`. Its height is `tick // 8`.
  Construction checks shape and policy. Admission checks the energy.
* `genesis(frame, band)` requires tick zero and an already fine-staggered frame. It
  sets reference to A of that frame. This entry point also accepts an exact integer
  band and converts it to a Fraction before storage. `start(frame, band)` takes a
  tick-zero coarse frame, replaces p by `16 p + 7 J`, validates the resulting fine
  frame and calls genesis. Neither entry accepts a floating-point band.
* `audit_block(state)` samples the parent frame and eight successive fine steps,
  all atoms on every step. At **each** of the nine frames require unchanged total
  momentum relative to the parent and `abs(A - reference) * d <= DEN * a`. At tick
  zero require A exactly equal to reference as well. All frame and drift checks
  still apply. Preserve box, ordered species, nonce, tag, sheet, reference
  and band. On success return
  `Receipt(state=child, parent=state.root(), energies=(A0,...,A8))` with child
  the boundary at the eighth step. `apply_block(state)` returns just this child.
* A receipt's derived `counts` is one 8 per child atom. Its root operation checks
  that the child is a law-22 boundary, parent is a string of 64 lowercase hex digits,
  and energies an exact tuple of nine exact integers. A well-shaped hash alone
  cannot certify the transition. `verify(state, receipt)` checks the receipt root
  operation succeeds, parent equals the supplied boundary root, and the full receipt
  equals a fresh audit from that boundary. Return the child on success.
* `undo(receipt)` checks the receipt root operation, takes eight inverse fine steps
  from the child, retains reference and band, then verifies the receipt against that
  reconstructed boundary before returning it. Tick underflow rejects.

## Commitment bytes

Let H be unkeyed BLAKE2b with digest size **32 bytes**, personalization the ASCII
bytes `st-chem-v21` (right zero-padded to 16 bytes), other parameters at defaults.
Root methods expose lowercase hex. Insert each nested digest as **32 raw bytes**.
Concatenate in order without separators or implicit lengths. Quoted tags are exact
ASCII without quotes or terminators.

* `u(n)` is unsigned 64-bit little-endian. `i(n)` is signed two's-complement
  64-bit little-endian. `Z(n)` is one byte (1 for negative, 0 otherwise), then
  `u(k)`, then the minimal unsigned little-endian magnitude of abs(n) in k bytes.
  Zero has k=0 and encodes to nine zero bytes.
* With n=3 the inner digest hashes `u(0x434D0015) || u(22) || u(box) ||
  u(tick) || u(n)`, then all species as n single bytes, then **all** positions,
  then **all** stored momenta. For each array use atom order, then component
  order 0, 1, 2, each component encoded with i. Use H with the law-22
  domain even for this inner digest.
* The frame digest is
  `H("encounter" || inner_digest || u(nonce) || tag_le16 || sheet_byte)`
  where tag_le16 is the unsigned two-byte little-endian temperature tag
  and sheet_byte is the single unsigned sheet byte.
* The boundary digest is
  `H("state" || frame_digest || Z(reference) || Z(a) || Z(d))`.
* The receipt digest is
  `H("receipt" || parent_boundary_digest || child_boundary_digest || counts_bytes || Z(A0) || ... || Z(A8))`.
  The counts are n bytes of value 0x08. There is no separate length, bounds vector
  or additional ruleset prefix at this layer.

**Free-flight example.** In a box of side 70Q, prepare ONN with x
coordinates 0, 3Q and 6Q, all other components and all momenta zero,
tag 0 and nonce 0. The geometry passes preparation and has no edges.
Either allowed sheet gives zero kicks, no bonds, V=A=0. At zero band
the first block ends at tick 8 and height 1 with unchanged positions,
momenta and mark, nine zero energies, counts (8,8,8) and policy fields
`Z(0) || Z(0) || Z(1)`. Exactly 7Q for the last site also passes
preparation. An extra Q32 position unit there fails.
