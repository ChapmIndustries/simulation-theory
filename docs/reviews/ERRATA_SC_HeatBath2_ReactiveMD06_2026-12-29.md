# SC | Contract errata and interoperability notes

Against ffaf685384243d64abda939d0622c4246b387886, 2026-12-29.
These are proposed clarifications. No production rules, domains or existing
registrations change. The two reference files remain at their pre-comparison
hashes. Line numbers below refer to the pinned base.

## E1. Where to enforce accumulated defect (UF P1)

HeatBath v0.1 lines 65–67 and v0.2 lines 46–49 distinguish a scientific
tolerance from exact conservation. Specify the owner explicitly. Suggested text
for both contracts follows.

> A valid transition must satisfy the exact work and joint identities and the
> gas law's one-step error bound. A scientific run must additionally specify
> an integration-accuracy measure, anchor, observation interval and threshold
> before it begins. Score this measure separately. A threshold breach fails
> the run's accuracy gate. Retain the measurements and the admissible ledger.

Use B = 131064, L_E = 4BU = 302213008159583584124928. Let d be the integer
bare drift, K the sum of adjacent kicks, and ΔF = F_after − F_before. Then

    2 |ΔD| ≤ B (2 |4 ΔF + Σ d·K| + Σ |K|₁).

Summing the right sides bounds twice the departure from an opening D. It
does not impose a fixed eV budget. Exact G+H+D can hold under large D, and
a final D of zero can hide a large intermediate excursion. The sum of
absolute increments measures something different again.

The cited heat_bath.py line 145 is a joint identity. Its one-step check
is at 140–142. In heat_bath2.py see 158–169, including the separate check
on the updated D. The RM-5 registration at lines 80–81 and RM-7 at line 74
assign E to the experiment. Both start at zero. The reducers in
experiments/rm5.py (111,166) and experiments/rm7.py (128,177) already take
the running maximum and require

    100 max_{0≤t≤end} |D_t| ≤ 96 L_E.

The last passing integer is 290124487833200240759930. Test it and the
next integer. A partial run can pass the prefix screen only. Preserve the
original anchor and the maximum to date on restart, or replay the prefix.
A ledger by itself cannot recover an earlier maximum. With a trusted
nonzero opening, a future run measuring new error should explicitly
register max |D_t−D_open| and bind D_open to the trusted opening root.

Do not hard-code 0.96 eV into the general bath. Neither law serializes a
science threshold, origin or horizon. An absolute cap would even reject
valid trusted opening balances after an error-free step. Such a change
would alter historical admissibility under the same law name. If desired,
version a separate policy with authenticated anchor and rational budget,
check every prefix before publishing, and specify restart semantics.

## E2. Empty gas and empty subcycles

ReactiveMD v0.2 specifies tuples without a minimum N. v0.4 requires
nonempty State.start but also permits direct staggered genesis. The
repository accepts an empty v0.2 frame and a HeatBath successor at tick 1.
The v0.4 lifting path rejects it as an invalid rotation. Direct v0.4
genesis from an empty n=8 Subcycle allows a v0.6 successor at height 1.
The frozen reference requires N≥1 throughout. This is a real out-of-sample
admission difference, not a root mismatch between accepted stream rows.

For compatibility state explicitly which entry points permit vacuum.
Use 0≤N<2^64 for v0.2 decoding and the existing direct staggered path,
1≤N<2^64 for the lifting factory, and nonempty fixtures for this suite.
If uniform rejection is wanted, version the change. An empty active
subset in an all-coasting nonempty system always remains legal.

## E3. HeatBath root and counter grammar

In v0.2 lines 164–169 replace “Each signed entry” with “Each of the six
postings including hits”. A nonnegative hit count has sign byte zero,
u64 little-endian magnitude length and minimal little-endian magnitude.
Zero occupies nine zero bytes. The count itself is unbounded. Atom IDs
in the hit prefix are zero-based original tuple indices. The initial gas
digest is 32 raw bytes. Hex is a display form. The two worked seam roots
and a restart with nonzero signed balances exercise this convention.

## E4. Prefix semantics and ties

A step on parent t=delay produces child delay+1, so a prefix ending at
delay has no bath draws. Round only the temperature offset before adding
cold. For hot=2, cold=1, ramp=2, the midpoint is 1 K. Rounding the whole
interpolated temperature would give 2 K. Separate the API from the law.
Declare whether the trajectory yields genesis. The repository yields
(start, evaluation, numerator) followed by the children and checks the
whole tick range in advance. The reference iterator yields only children
and validates each successor as it is formed. The adapter compares the
initial ledger once and all successors on equal tick labels. A segment
request must fit within t+steps < 2^64 for full replay. A terminal parent
can be represented without admitting a successor. Rejection on replay
is an outcome independent of whether an API returns false or raises.

## E5. Correct the v0.6 bin-width sentence

At lines 50–54 put a = 2Q+1+2s = 9Q/4+1 and n = floor(L/a). Then

    a ≤ L/n ≤ 3Q + 2/3.

The stated strict upper bound of 3Q fails at L=9Q (exact equality) and
L=9Q+2 (excess 2/3). For n=3 the largest permitted even L below 4a is
9Q+2. For n≥4 the width is strictly below 5a/4. A bin can contain up to
3Q+1 integer sites on an axis. The one-layer lookup still works since the
width is at least a. Three candidate links have reach 3a < 7Q. No change
to the count formula or momentum map is needed.

## E6. Spell out the uncached contact test

At v0.6 lines 83–89 define “at or inside their species stencil radius”
by 10000 |d|² ≤ (h Q + 100)², with d the current minimum-image displacement.
Use h in {170,180,200}. Apply at every uncertified mixed snapshot including
phase eight. Do not add the scheduling skin, round a radius first, require
nonzero impulse, or reject every pair within the common 2Q+1 search envelope.
HH at transverse coordinates (7301444404,1) is inside despite exceeding
the floored radius. Axial OH at 7730941134 is outside. OO at 2Q+1 is
inside even with zero force. The tests exercise both phase four and eight.

## E7. Distinguish state, receipt and stream encodings

In v0.6 lines 140–156 use a tuple of plain integers 1 or 8 in memory,
one byte per entry on the wire. Require exactly 64 lowercase hexadecimal
characters in the parent field and hash the decoded bytes. Continue to use
the v0.4 domain for the physical boundary and the v0.6 domain for the
posting. A forced-fine mixed trajectory can have exactly the same child
and still carry an invalid posting. The diagnostic undo authenticates by
recomputing the schedule at the recovered parent. The RM-8 stream digest
adds count bytes before each posting digest, with no external length word.
Only the posting itself includes the length. Neither stream includes
genesis. The RM-7 trace convention includes genesis.

## E8. Inherited gas and table endpoints

Make the inherited v0.2 gas specification normative for both new contracts,
and v0.4 for staggered genesis and state encoding. In the bath use the
single bare step and its error bound. The separate v0.2 apply_block policy
has no implicit band here. Keep L_box distinct from the bath energy divisor.
At and beyond the off radius return zero before accessing knot k+1.
Use the unrounded squared stencil cutoff for candidate discovery, then
the fixed-point radius for the potential. The coordination branches agree
at x=S/4. Compute the shared-O product in increasing global oxygen ID order.

## UF A5 | Why the guard needs a fault test

The bound follows algebraically from correct nearest-even drifts. Doubling
it cannot be exposed by generating more valid trajectories. For the 0.65 Å
H pair, choose initial R so the first outgoing values are ±64M or ±96M on
x. With zero drift the two snapshots share F and J, so H = 4|J_0x|.
The legal half-unit tie has 8|ΔA| = C H. The sole injected error returns
zero instead of ±1 at three quarters. It preserves work and momentum but
gives 8|ΔA| = 3 C H/2. Equality must pass and this second case must fail.
The older zero-bound stub could not distinguish H from 2H. The added
test leaves the real energy estimator, bound and comparison in place.
