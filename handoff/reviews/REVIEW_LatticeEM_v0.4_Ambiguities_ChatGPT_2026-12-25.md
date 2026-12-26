# WC · Readings of CONTRACT_LatticeEM v0.4

The two engines agreed on every committed state tested. The main point worth
clarifying is where the guide and circuit must stay immutable. The project
enforces this across audited blocks, while the reference also prevents
ordinary assignment to the header. The first group covers underspecified
interfaces. The second records places where the formulas or an earlier EM
contract resolve a possible misreading. The last item concerns test inputs.

## State and API choices

1. **Vacuum and arguments (§1).** I started the clock at zero and zeroed all
   planes except scale, which starts at one. A guide never initializes the
   dynamic field. The project agrees on values. Its factory names the
   dimensions width and height and takes the last two arguments by keyword.
   The reference accepts W and H and also permits positional guide and
   circuit. Use positional dimensions and named options with either factory.

2. **Meaning of immutable (§§1, 4).** I fixed the header on each state and
   checked guide and circuit across the transition. The project agrees on
   the transition rule. Its Python object allows reassignment. To reproduce,
   start with a project vacuum a of size 3 by 3. Compute b = a.step(),
   save its root, then set b.bz0 = 1. The new root differs and audit_block(a,b)
   raises a header mismatch. The same happens with b.circuit = 3. Ordinary
   assignment raises FrozenInstanceError in the reference. Both require
   trusted genesis. Replacing the entire history and its trust anchor is
   outside the block check. For clarity, require equality with the
   authenticated predecessor and make clear whether object-level protection
   is required.

3. **Header types and widths (§1).** The guide is called signed without
   a separate range in the state table. I inferred signed int64 from the
   q header field. I applied exact Python int to the header too, excluded
   bool, accepted only circuit values 0, 2 and 3, and used the full uint64
   range for ticks even though older EM headers are narrower. The project
   agrees. Both accept a terminal tick for hashing and reject advancing it.

4. **List identity and mutation (§1).** I treated the grid as a value. Exact
   lists of exact list rows are required. Equal rows can share a list
   on input since the bytes cannot express object identity. A proposal
   owns fresh rows, including the ions. The project agrees. A shared
   predecessor row survived a successor edit, and a tuple row was rejected.
   Clients must still protect the mutable plane contents.

5. **Rejection interface (§1).** The text specifies atomic rejection and
   leaves exception classes, messages and priority among simultaneous faults
   open. The reference uses ValueError for its validation checks. The project
   also uses TypeError and OverflowError. The tests require rejection and
   an unchanged input. They do not require identical exception classes.
   No assumption is made that every mathematically allowed dimension fits
   in host memory.

6. **Commitment interface (§1).** I returned the 32 raw bytes and used
   lowercase hex for display. The project agrees. The reference has a
   fixed module ruleset, while the project stores and validates a ruleset
   attribute. Both commit exactly 0x454D0004. Plane order is ex, ey, bz,
   pos, neg, px, py, scale. For the last three, length counts magnitude
   bytes only. A zero contributes five zero bytes. Both §6 fixtures match.

7. **Audit versus replay (§4).** I made the reference audit raise on
   violation and return None on success. It checks the signed equations,
   cleared work identity, stencils, balances, and a fresh replay root. The
   project returns EnergyAudit, verifies the global shadow identity there,
   and leaves root replay to the caller. The differential test checks roots
   explicitly, computes both reference shadows and all three defects, and
   compares those values with the project audit. All agree. The standalone
   reference defects function assumes an audited pair.

## Transition and diagnostic readings

8. **Coordinates and time (§§1–2).** I used i+1 for right and j+1 for up,
   as specified in v0.2. Left and down wrap to i-1 and j-1. A positive
   guide rotates positive x toward positive y. The project agrees in the
   asymmetric D1 run, the four-link witness and the signed examples.

9. **Ion and electron domains (§§1, 4).** I treated M as a ceiling on ions
   only. Electrons may exceed M within nonnegative signed int64. I allowed
   nonneutral states and arbitrary initial Gauss residuals and required the
   complete residual grid to persist. The project agrees, including D2 and
   the receiving-node overflow test. No repair to neutrality is applied.

10. **Half ties and magnetic sampling (§2).** I rounded the signed curl
    increment before subtraction. With B=1 and curl=2, the new B is 1.
    Rounding the whole difference would yield 0. The paired sample uses
    that rounded new B and old B at the tail, left and down. I added the
    guide once and applied no further rounding in the rotation. The project
    agrees for odd baselines, both signs, dynamic B and a cancelling guide.

11. **Closed link with a live partner (§§1–2).** I applied the unit-scale
    convention for zero momentum to the pair as a whole, meaning a zero
    pair has denominator one. A closed component may share a larger
    denominator with its active partner. The latter gets its electric kick
    alone. With x=1/7, Ex=3 and y closed the result is (-20,0,7) in
    numerator and scale form. The project agrees.

12. **Unequal weights and inversion (§2).** I used the lesser endpoint ion
    count on each link, then the lesser of those weights for both magnetic
    cross terms. At Nx=M, Ny=M/2, guide M/4 and zero fields the input
    (1,0,1) becomes (7,8,9). With electric fields restored and guide
    reversed, the initial momentum is recovered. The project agrees.
    No invertibility of the donor allocation or entire box is implied.

13. **When to apply limits (§§1–3).** I bounded the reduced triple by
    absolute bit length and bounded final field and count entries only
    after all contributions. Requests and intermediate products can be
    wider. With q=2^65535 and t=1/2, (5,0,q) becomes (3,4,q), while
    (1,0,q) needs (3,4,5q) and is rejected. The project agrees on both
    cases and on an Ampere subtotal above int64 cancelled by the return.

14. **Signs, timing and donor priority (§3).** I rounded using the new
    physical momentum and fixed link density. A negative request spends
    at the head. At each donor I allocated old electrons in +x,+y,-x,-y
    order and stored the grant in the original orientation. Arrivals
    cannot finance another move. The project agrees across a 0–16 budget
    sweep, signed half ties and the two capped D2 requests.

15. **Short circuits (§3).** I required equality of signed grants after
    allocation separately along each selected axis. Different periodic
    lines can carry different grants. A divergence-free loop with open
    axes fails. Irregular requests with zero grants pass. S cancels
    the grant term only, preserving the field and curl contribution.
    The project agrees. An open return rejects a step from an otherwise
    encodable state.

16. **Locality and whole-box checks (§§3–4).** I interpreted locality per
    stage and radius four for the composite tick. Global rejection can
    invalidate the proposal but never changes an accepted cell. With only
    one electron at (0,1), changing ex at (-2,2) from 0 to 8 changes the
    arrival at (0,0) from one to zero. The project agrees. This example
    demonstrates a dependency at distance four.

17. **Energy and external work (§4).** I excluded the guide from H and
    treated the electric, rounding, grant and external terms as specified.
    The no-work identity is local and magnetic. Raw H may change. Fractions
    are diagnostic only. The project agrees on every exact term, including
    when donors are limited. The half-unit grant-error bound applies to
    unlimited requests only.

## What must come from the registration

18. **Uniform predictions and run definitions (§§5–6).** I treated the
    ideal phases as predictions, with actual updates always using rounded
    grants. The contract alone does not give the 16 complete time series
    definitions. After freezing the engine I used the registration for
    initial conditions and durations, including C4's dynamic field, U7's
    amplitude, D1's consistent charge and D2's sparse donor. The project
    agrees at all 3,613 registered checkpoints. Frequency estimators are
    outside this state-root comparison.
