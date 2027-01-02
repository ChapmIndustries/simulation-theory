# CONTRACT_LatticeEM3D v0.1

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
