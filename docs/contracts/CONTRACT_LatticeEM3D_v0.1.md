# CONTRACT_LatticeEM3D v0.1 and v0.2

Sections through Worked vectors specify v0.1. The errata clarify that law.
The final section defines the opt-in v0.2 delta, ruleset `0x454D0009`.
Unspecified behavior is inherited. The original law remains the default.

Draft for review, OC, 2027-01-02a. Ruleset `0x454D0008`.
The reference is `src/simtheory/contracts/lattice_em_3d.py`. This extends
the drift law in `docs/contracts/CONTRACT_LatticeEM_v0.1.md` to a periodic
cubic lattice. It includes the six Maxwell components and both signs of
mobile charge. There is no plasma momentum, chemistry, or external schedule.

## State and encoding

Coordinates are x,y,z modulo W,H,D. W and H are at least 3 and D is at least
1. Each owner p stores two nonnegative counts pos and neg and six signed
fields. Component i of E is on p to p+e_i. Component i of B is flux through
the oriented jk face with lower corner p, where (i,j,k) cycles through
(x,y,z), (y,z,x), (z,x,y). At tick n the fields are E[n] and B[n-1/2].
A token has charge +1 or -1. Define q = pos - neg.

The preimage starts with five unsigned 64-bit little-endian words
(ruleset, W, H, D, tick), each below 2^63. Then come eight complete grids
in order Ex, Ey, Ez, Bx, By, Bz, pos, neg. Each has D planes of H rows of
W signed little-endian int64 words, x fastest. Total bytes = 40 + 64 WHD.
There is no padding. The root is BLAKE2b with digest size 32 and
personalization `st-em3d-root` on these bytes. Equal lifted fields use
different header and hash domains from 2D. Compare the component words.

The scalar representation uses ordinary Python integers and plain lists
indexed [z][y][x]. Reject extra fields, wrong ruleset, booleans, invalid
shapes, negative counts and out-of-domain words. Arithmetic including
negation of the minimum int64, intermediate currents and species totals is
over mathematical integers. Validate the old state, build a separate full
successor, and reject the entire block on any final word or tick overflow.
A partial sum may exceed int64 and cancel. Never wrap, clamp or drop a grant.
A failed advance leaves the original state and chain intact.

## Two local stages per tick

Write d+i f(p) = f(p+e_i) - f(p) and d-i f(p) = f(p) - f(p-e_i).
For either choice of difference, (curl F)_i = d_j F_k - d_k F_j.
All decisions use the old state. No random choices or seed.

1. Each owner forms B' = B - R(curl+ E / 4), rounding each **whole**
   face circulation once. For a circulation c let (a,r) = divmod(c,4)
   with 0 <= r < 4. Return a+1 if r > 2 or if r = 2 and a is odd.
   Otherwise return a. This is the only rounding.
2. In parallel with the faces, each donor scores its outgoing directions
   +x, +y, -x, -y, +z, -z in that order. The outward field is E_i(p)
   along +i and -E_i(p-e_i) along -i. For each sign s with old stock,
   send one token along the first maximum of s times the outward field if
   that maximum is at least 2. Send none otherwise. At most one token of
   each sign leaves. Incoming stock cannot be spent in this tick.
3. In the second local stage gather grants at each endpoint. Write J_i(p)
   for the sum of signed charges moving from p to p+e_i minus the sum
   moving back **on this link**. Parallel links on D=2 remain distinct.
   A self-loop at D=1 transfers no net stock but carries oriented current.
   Update each stock by arrivals minus departures and set
   E' = E + curl- B' - J exactly. Advance the tick by one.

The first stage reads the centre and axial neighbours only. So does the
second, using the first stage's faces and grants. The scalar implementation
scatters -J into fresh storage and then adds the magnetic contribution.
Addition commutes because intermediate sums are wide. Range checks, audits,
hashing and decoding are full-box operations outside the physical stencil.

## Exact identities and verification

Let div- E = sum_i d-i E_i. Each crossing decrements one node and
increments its neighbour, preserving **each** population (A1) and giving
q' - q = -div- J. Opposite mixed backward differences commute even on
degenerate tori. Therefore div- curl- B' = 0 for every rounded face array,
and div- E' - q' = div- E - q pointwise (A2). The whole residual grid is
invariant, even for nonzero initial errors. Physical initial data can impose
zero residual. A periodic zero-residual box necessarily has net charge zero.

This electric identity does not impose div+ B = 0. Independent face
rounding can create magnetic divergence. In a 3 cubed box with only
Ex(0)=2 and Ey(0)=-2, the origin curl is (-2,-2,4). Only Bz'(0)=-1
survives rounding and div+ B'(0)=1. This is a limitation of the law.

The adapter in `src/simtheory/em_ledger.py` uses the unchanged 148-byte
ledger header, zero gas accounting, zero producer, genesis height zero
and genesis parent H(st-em-genesis, initial root) in the existing ledger
notation. A successor keeps shape and law, increments height and links the
accepted parent header hash. Bind the predecessor to that header, check the
successor encoding and A1/A2, and replay the transition to verify the new
root and any supplied snapshot (A3). A field forgery can pass both A1 and
A2. Only full validation authorizes a block. The core entry point is
`ledger.validate(before, parent, block)` without a gas seed.

Use `python -m simtheory.verify_tool --verify --em GENESIS_FILE ROOT_HEX`
with the usual genesis-first eight-column chain on standard input. Supply
the tick-zero preimage and its independently trusted lowercase root. The
ruleset selects the layout before allocation. Pin a tip or length separately
to detect truncation. The legacy 2D tile and rollback utilities are outside
this interface.

## Local replay and reduction

`EMCone3D(state_or_checkpoint).render(region, tick)` in
`src/simtheory/em_cone.py` returns all eight words for each wrapped xyz
query at an absolute tick. A Checkpoint3D reader can supply only the owners
requested. At layer t take the union of wrapped Manhattan balls of radius
2(target_tick - t) around the target owners. Induct on the two local stages
to get exact equality with an accepted box trajectory. This sufficient
envelope can overfetch. Overlap can reuse cached cells of a fixed snapshot.
No local projection certifies a distant overflow, totals or the global root.

Radius one per tick fails. On a 5 x 5 x 7 box put one positive token at
(0,0,1) with Ez there equal to 2. Set Ez(0,0,0) to -2 or -3. All else is
zero. The tie sends +z in the first case, while the second sends -z. The
target (0,0,2) sees different arrivals despite equal old data throughout
its nearest-neighbour cube. This bound on possible influence differs from
the long-wave propagation speed of 1/2 cell per tick.

Lift a ruleset 2 state by repeating Ex,Ey,Bz,pos,neg on every plane with
Ez=Bx=By=0. Then all z differences vanish, the two transverse magnetic
increments vanish and neither z direction reaches threshold. Jz and Ez'
are zero. The old four-way tie priority and xy curls are unchanged.
Induction gives bit equality for every accepted tick at any depth, including
one. Mere z invariance with additional nonzero polarization is insufficient.

## Energy and light diagnostics

Use S[n] = sum(E[n] dot E[n+1] + 4 |B[n+1/2]|^2), with unbounded integer
products and sums. The instantaneous sum |E|^2 + 4 |B|^2 is a different
observable. On the torus curl- is the adjoint of curl+. Subtract consecutive
S and insert Ampere at both ends. With B and B' adjacent to E[n], this gives

    S[n] - S[n-1] = sum (B+B') dot (curl+ E[n] + 4(B'-B))
                      - sum E[n] dot (J[n-1]+J[n]).

The first term measures face rounding. The second accounts for drift work.
There is no token kinetic energy or exact energy or momentum conservation
claim. RM-49 bounds the uncorrected vacuum S on a specified trajectory.

Without rounding or current, eliminate B to get the second time difference
of E equal to -curl- curl+ E / 4. For a transverse mode, the eigenvalue
of curl- curl+ is 4 sum_i sin^2(k_i/2). Thus

    sin^2(omega/2) = (sin^2(kx/2) + sin^2(ky/2) + sin^2(kz/2)) / 4.

The right side is at most 3/4. The small-wave-number limit is 1/2.
This predicts finite-k phase speed omega/|k|, with direction dependence.
In the radiation zone, spreading over spheres or circles suggests electric
amplitudes proportional to 1/r or 1/sqrt(r) in three or two dimensions.

The optional `step_vacuum_arrays` consumes exactly six int64 arrays in
field order, with no tokens or clock. If all magnitudes are at most
M=2^59, each circulation is bounded by 4M, each new B by 2M and each
new E by 9M. Otherwise use object integers and checked conversions.
The scalar rule remains authoritative. Experiments and gates are in
`runs/2027-01-02_rm49_REGISTRATION.md` and `runs/2027-01-02_rm49.md`.

## Worked vectors

* With only Ex(0)=8 on a 3 x 4 x 5 torus, curl+ E(0)=(0,-8,8),
  B'(0)=(0,2,-2) and E'(0)=(0,2,2). Cycle axes for the other polarizations.
* With Ez=2 everywhere and a positive at the origin and negative at
  (0,0,1) on a depth-three box, the tokens swap along the origin link.
  Jz(0)=2 and Ez'(0)=0.
* For W,H,D,tick = 4,3,2,17 fill the 192 grid words in order with
  -2^63, then -95 through 94 inclusive, then 2^63-1. The 1,576-byte root
  preimage gives hex digest
  `5d4afa86c31eadeae60a79061528377fb793333f2a8c64dc843517bee572069e`.

See `tests/test_lattice_em_3d.py`, `tests/test_em_3d_ledger.py`,
`tests/test_em_cone_3d.py` and `tests/test_em_3d_arrays.py`.

## Errata and conventions for v0.1

* R4(c) means nearest integer to c/4 with ties to even. The numerator is
  an integer. Use divmod(c,4) as above, with no second division. For
  c = -10,-6,-2,2,6,10 the outputs are -2,-2,0,0,2,2. Round the signed
  sum around a face once in v0.1. The 3D drift threshold is inclusive
  for either sign, evaluated separately against all six old links.
* Define div+ B(p) = sum_i (B_i(p+e_i) - B_i(p)). All differences
  wrap. Coordinates in examples are (x,y,z), the origin is (0,0,0),
  and unspecified input words are zero. Grid subscripts are [z][y][x].
  The scalar site accessors expect canonical indices. A box need not
  have equal side lengths. Only depth may be 1 or 2.
* A link is identified by lower owner and axis. Traversing backward uses
  the link based at the destination, even when that destination is also
  the forward neighbour. At D=1 the two z choices traverse one edge in
  opposite directions. Both species may use it. Ez=2 with both stocks
  present and other fields zero gives Jz=2, no stock change and Ez'=0.
* The Python class and exception names are implementation choices.
  Production validates the plain EMState3D record, no missing or extra
  attributes or subclass, with plain ints and plain lists throughout.
  Repeated list references denote equal values at distinct sites, never
  shared writes. A malformed input or unrepresentable successor rejects
  the transition. Equivalence concerns rejection and unchanged input,
  independent of exception class. Header words are bounded as specified
  above, including the successor tick. A digest is 32 raw bytes, shown
  as 64 lowercase hexadecimal digits. An independent v0.1 implementation
  with its own record layout is in `impl/lattice_em_3d_ref.py`.
* The optional accelerator takes six same-shape base NumPy ndarrays of
  native signed int64, shape (D,H,W). It returns fresh grids in the same
  order. The caller supplies the law and owns the clock. Empty stocks
  are implicit. A checkpoint reader supplies a stable plain eight-tuple
  in grid order. Region coordinates wrap and deduplicate. Target ticks
  are absolute, at least the checkpoint tick and below 2^63.
* The 148-byte block layout and chain text are external conventions,
  distinct from the state preimage. See ledger.Block.encode and
  verify_tool.format_block. The eight text fields are height, block
  hash, state root, mass, two momentum and two obstacle impulse words.
  The verifier derives law and link from the anchored history. Global
  audits, including validity of remote words, require the full box.

## v0.2 | Integer edge curl (PB, 2027-01-02b)

Select `RULESET_EDGE_CURL_3D = 0x454D0009` in EMState3D.vacuum or
step_vacuum_arrays. The preimage layout and personalization are unchanged.
The first word commits the new law. No extra state, time accumulator,
global projection or change to the block format is needed. Law switches
inside a chain are invalid. The verifier and cone select the law from
the authenticated genesis or the supplied fixed checkpoint, respectively.

At each tick an edge has a unique integer flux F_i(p) = R4(E_i(p)).
Neighbouring faces use exactly that same value with their respective
orientations. Recomputing this function locally is equivalent to sharing
its result. Only Faraday changes. The synchronous update is

    B' = B - curl+ F
    E' = E + curl- B' - J.

Do not round any face. Grants and J still use **unrounded old E**.
Full-precision addition, final range checks and locality are unchanged.
For |fields| <= M = 2^59 the integer edge flux magnitude is at most
M/4, so |curl+ F| <= M, |B'| <= 2M, and in vacuum |E'| <= 9M.
The same safe array bound and wide fallback apply. In the 3-cubed
counterexample above all F are zero. B stays zero and in vacuum E stays
fixed. Adding one token of each sign at the origin instead sends + along
x and - along y, giving Ex'=1 and Ey'=-1 there. The v0.1 lift theorem
does not extend to v0.2. Repeating the two-edge vacuum example on every
plane gives Bz'(0)=-1 in ruleset 2 versus zero here.

Forward shifts commute on a periodic product grid at every depth.
In div+ curl+ F each d+i d+j F_k cancels its reversed mixed difference.
This identity holds for any integer F, including quantized F. Hence
div+ B' = div+ B pointwise for every accepted transition. Zero initial
divergence gives zero at all later boundaries by induction. Nonzero
initial defects remain unchanged. The adapter checks equality of the
whole grid in v0.2. The old A1 and electric A2 proofs still apply
because Ampere and charge transport are exact. A constant B offset
can preserve both divergence grids, so A3 replay remains essential.
Neither the causal radius nor the communication pattern increases.

### Energy and dispersion

Define the integer edge error U = E - 4F, |U_i| <= 2. The previous
staggered energy identity applies with the exact substitution

    curl+ E + 4(B'-B) = curl+ U.

Thus the rounding contribution is sum (B+B') dot curl+ U, equivalently
sum curl- (B+B') dot U on the torus. The drift work term is unchanged.
An individual face defect can reach 8 (four oriented edges each carrying
2), compared with 2 under independent rounding. There is no sign bound,
exact energy law or guarantee for weak waves. In particular |E_i| <= 2
on all edges with B=0 and no charge can freeze even a nonzero curl.
In vacuum if U vanishes at every step, S is conserved exactly.

For the unrounded transverse approximation the same relation follows
from the same two curls, sin²(omega/2) = sum_i sin²(k_i/2)/4. At finite
amplitude the extra forcing in the second difference of E is
curl- curl+ U / 4. Frequency and energy tolerances are empirical for
the specified inputs. See `runs/2027-01-02_rm49b_REGISTRATION.md` and
`runs/2027-01-02_rm49b.md` for the gates and measurements.
