# ZELDOVICH_SADDLE v0.1 · law 21

Ruleset `0x434D0014`, domain `st-chem-v20`. This is the integer law at
`0ab0d45339e46bd02bf667bee81b1cb6ed9f0f5c`. It superposes a reversible
N–O–O barrier on the saturated law-15 pair model. The surface depends only
on species and instantaneous geometry. No launch mask, electronic label,
temperature, trajectory history, angle term or random input enters the law.
A bond list is a diagnostic. It never gates an interaction.

## Representation

* Coordinates use Q32 Å with unit `Q = 2^32`. Radial energies and slopes
  use `F = 2^40` per eV and per eV/Å respectively. The returned potential
  uses `U = 2^59` per eV. Each integer kick component J represents
  J/2^28 eV/Å. The fine staggered momentum p advances by 2J.
  In velocity terms p has scale `16 Q m_i` per Å per coarse step.
  A coarse step is eight fine ticks. For physical reporting its duration
  in fs is `sqrt((1.66053906660e-17 / 1.602176634e-19) / 2^14)`.
  No physical time conversion occurs in the integer update.
* `Frame(box, species, x, p, tick=0)` preserves atom order. Index is identity.
  The periodic cube side is an even integer in [7Q, 2^63), tick an integer
  in [0, 2^64). Species is an exact tuple of integers H=0, O=1, N=2 with
  dynamical masses `m=(1032,16383,14339)` in 1/1024 u. Empty is legal.
  Both x and p are exact tuples of one exact 3-tuple of integers per atom.
  Coordinates lie in [0,box), momenta in [-2^63,2^63). Enforce these bounds
  on every resulting frame. Integers exclude bool and subclasses.
* Unless specified for knot construction, use unbounded signed integers.
  `//` floors even for negatives, remainder is nonnegative for positive
  divisor, `isqrt` floors. `R(a,b)` for b positive is nearest a/b, ties
  to even. With q,r = divmod(a,b), add one to q exactly when 2r>b or
  2r=b and q is odd. `M(a,b) = R(a*b,F)`. Preserve every rounding point.
  Powers use mathematical notation here. In formula blocks ** means power.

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
rule. Keep even the zero radial rows in the adjacency graph. The optional
`potential(species, edges)` entry takes a valid species tuple and an
already assembled map of such edges to d, with all vertices owners.
It returns V alone and does no position search or edge validation.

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

Use the unordered species pair, with the kind ordering below. D_e is in eV,
r_e in Å, nu in reciprocal cm and low/high in hundredths of an Å.

| Kind | Pair | D_e | r_e | nu | low | high |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | HH | 4.7446 | 0.74144 | 4401.21 | 110 | 170 |
| 1 | HO | 4.621 | 0.96966 | 3737.76 | 130 | 180 |
| 2 | OO | 5.213 | 1.20752 | 1580.19 | 160 | 200 |
| 3 | HN | 3.598039 | 1.03621 | 3282.27 | 135 | 185 |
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

## Saturation and impulses

For each edge e let G_e be the **set union** of all edges touching either
endpoint, including e once. Define B_e = sum of A_h squared for h in G_e
and S_e = isqrt(B_e). Its Q40 pair energy is P_e minus R(A_e²,S_e)
with a zero subtrahend for S_e=0. Mark a bond iff both 2 A_e > S_e
and 10000 D_e_sq < (low Q)², where D_e_sq is the unfloored squared
integer displacement D. A zero radius contributes energy and may bond
but supplies no radial impulse.

For every edge with a home endpoint compute a factor f. If A_e=0 set
f=0. Otherwise let z=R(A_e F,S_e). Use f=z if **all B_h equal B_e**
for h in G_e. Compare the squares before taking roots. Otherwise use

    f = 2*z - sum(R(F*A_e*A_h**2, S_h*B_h) for h in G_e)
    pair_slope = P'_e - R(A'_e*f,F)

The pair_slope formula applies to all branches. In the sum every S_h is
positive since A_e is nonzero and e belongs to G_h. Even a zero-amplitude
neighbor matters for the branch choice. For any slope g on an edge of
radius r>0 the projection rule is, independently per component,

    impulse = R(-g*d_component, r*4096)
    J_i += impulse
    J_j -= impulse

Initialize J to zero. Apply the rule separately for the pair and each
individual path contribution. Combining slopes before rounding changes J.

## N–O–O saddle

For each unordered O–O edge choose each end in turn as center. For each
N–O edge meeting that center count one path, without a bond test. Let r
be the N–O radius and s the O–O radius. The energy and both slopes are
zero unless 3Q/2 < r < 2Q and s < 2Q. Inside the support calculate

    HEIGHT = R(11*F,20)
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

Example with one path in a box of side 70Q. Put N at (box-7Q/4,0,0),
the central O at the origin and the other O at (5Q/4,0,0). The increment
over the base pair model is exactly `HEIGHT * 2^19`, both extra slopes
zero. Moving the second O to (7Q/4,0,0) makes the path energy M(HEIGHT,F/2)
and the O–O slope M(HEIGHT,-60*M(F/4,F/4)).

## Fine map

For a row of momentum q define the displacement by
`delta_k = R(q_k,128*m_i)`. Reject if dot(delta,delta) > Q² for any
atom. A forward step first sets q=p+2J(x), then x'=(x+delta(q)) mod box
componentwise, p'=q and tick'=tick+1. The inverse first computes
x_old=(x-delta(p)) mod box, decrements tick and evaluates the old kick at
x_old. Set p_old=p-2J(x_old). The time reflection `flip()` preserves
positions and tick and maps p to -p-2J(x). This negates the centered
momentum p+J. A mirror experiment sets the reflected clock separately.

## Energy, admission and replay

Let `V` be the integer potential after the left shift, `J` the kick at the current positions,
`m_i` the species mass integer of atom i, and `U = 2^59`. Momentum is the componentwise
sum of the stored `p_i`. The exact energy E in eV uses the staggered cross product:

    E = V/U + sum_i [dot(p_i, p_i + 2 J_i) / (1024 U m_i)]
    L = lcm(1032, 16383, 14339, 12288) = 962215268352
    DEN = 1024 U L = 567991641571363260041441128218624
    A = DEN E = 1024 L V + sum_i [(L // m_i) dot(p_i, p_i + 2 J_i)]

The fourth mass preserves the inherited
carbon denominator even though law 21 rejects species 3. Store A as an integer with this
fixed denominator even when E reduces. A nonintegral product DEN E is an arithmetic error.

Use exact law-21 types for frames, boundaries and receipts throughout these operations.
Reject foreign types and subclasses. Integer fields exclude booleans. Reject violations
with a value error, with no committed prefix.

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
  still apply. Preserve box, ordered species, reference and band. On success return
  `Receipt(state=child, parent=state.root(), energies=(A0,...,A8))` with child
  the boundary at the eighth step. `apply_block(state)` returns just this child.
* A receipt's derived `counts` is one 8 per child atom. Its root operation checks
  that the child is a law-21 boundary, parent is a string of 64 lowercase hex digits,
  and energies an exact tuple of nine exact integers. A well-shaped hash alone
  cannot certify the transition. `verify(state, receipt)` checks the receipt root
  operation succeeds, parent equals the supplied boundary root, and the full receipt
  equals a fresh audit from that boundary. Return the child on success.
* `undo(receipt)` checks the receipt root operation, takes eight inverse fine steps
  from the child, retains reference and band, then verifies the receipt against that
  reconstructed boundary before returning it. Tick underflow rejects.

## Commitment bytes

Let H be unkeyed BLAKE2b with digest size **32 bytes**, personalization the ASCII
bytes `st-chem-v20` (right zero-padded to 16 bytes), other parameters at defaults.
Root methods expose lowercase hex. Insert each nested digest as **32 raw bytes**.
Concatenate in order without separators or implicit lengths. Quoted tags are exact
ASCII without quotes or terminators.

* `u(n)` is unsigned 64-bit little-endian. `i(n)` is signed two's-complement
  64-bit little-endian. `Z(n)` is one byte (1 for negative, 0 otherwise), then
  `u(k)`, then the minimal unsigned little-endian magnitude of abs(n) in k bytes.
  Zero has k=0 and encodes to nine zero bytes.
* For n atoms, the frame digest hashes `u(0x434D0014) || u(21) || u(box) ||
  u(tick) || u(n)`, then all species as n single bytes, then **all** positions,
  then **all** stored momenta. For each array use atom order, then component
  order 0, 1, 2, each component encoded with i.
* The boundary digest is
  `H("state" || frame_digest || Z(reference) || Z(a) || Z(d))`.
* The receipt digest is
  `H("receipt" || parent_boundary_digest || child_boundary_digest || counts_bytes || Z(A0) || ... || Z(A8))`.
  The counts are n bytes of value 0x08. There is no separate length, bounds vector
  or additional ruleset prefix at this layer.

For example, a stationary lone H at the origin with box `7 Q`, tick zero and band
zero has A=0. Its first accepted block ends at tick 8, height 1 with unchanged x
and p, nine zero energies, counts `(8,)` and policy fields `Z(0) || Z(0) || Z(1)`.

## Erratum | IE, 31 December 2026

This clarifies the original law. Its bytes and arithmetic are unchanged.
The default argument of both `_barrier` and `_evaluate` is
`height=HEIGHT`, where `HEIGHT = R(11*F,20) = 604731395277`, the Q40
encoding of 0.55 eV. Law 21 always uses that default. At fixed species
and geometry its potential and kicks are independent of electronic
label and temperature. Law 22 can supply another amplitude to the
shared kernel.

For each nonzero Q40 slope g with edge displacement d and integer
radius r, add `R(-g*d[k], r*2^12)` to the low-index endpoint's Q28
kick component and the exact opposite to the other endpoint. Round
each contribution separately. Multiply owned Q40 energy by 2^19 to
obtain Q59. Centered momentum is p+J and the outgoing value is p+2J.

### HF cutoff mutation

Changing the O–O rejection from s ≥ 2Q to s ≥ 3Q leaves all legal
frame trajectories unchanged. The edge bound D ≤ (2Q+1)² leaves only
s = 2Q or 2Q+1 in the changed interval. Thus t = F or F+512,
x = 0 or −512 and y = M(x,x) = 0 since 512²/F = 2^−22.
Both tail and dw vanish, w = tail, and the whole triple is zero for
every height and r. Graph membership and the pair terms are unchanged.
The result therefore extends to ownership sums, kicks, steps and receipts.

The kernel's stated compact support also covers radii supplied directly
without graph filtering. With r = 7Q/4 and s = 2Q+1449 the mutant has
y = 1, tail = 0 and dw = −60. It returns (0,0,−33) at default height.
At s = 9Q/4 it even gives w = −19F/8. Both radii must return three
zeros. The native-free kernel regression distinguishes these cases.
Neither is a reachable O–O edge in the law-21 frame graph.

The proof has a sharp scope. [Law 23](CONTRACT_MixedChemistry_v0.1.md)
uses the same kernel with sheet-specific heights on the wider HOCO
graph (2.52 Å plus one Q32 unit). Place N at (box−7Q/4,0,0), one O
at the origin and another at (9Q/4,0,0) with box = 16Q. Here the O–O
edge **is** admitted. Both open sheets must yield identical evaluations
because the barrier vanishes. The extended taper splits them. Thus
the edit is observable through a valid mixed frame.
