# CONTRACT DataAvailability v0.3

OD03, 2026-12-28. Optional publication and recovery layer for
[MC01](CONTRACT_DataAvailability_v0.1.md). The implementation is
[availability_square](../../src/simtheory/contracts/availability_square.py)
and [square_proofs](../../src/simtheory/square_proofs.py). The version
identifies a wire format. No legacy code, ledger bytes or clocks change.

## What a verifier may conclude

A custodian with a trusted local parent can verify a claimed square,
reconstruct a complete MC slab from known erasures and authenticate it
against the square, MC and child owner commitments. A light observer can
check a few positions or prove one bad extension under a **fixed** offer.
Only the unchanged local window may admit and promote a child. A valid
codeword for a false transition is still a false transition.

1. Obtain the proposal before drawing any challenges. Decode against the
   local head. Keep the entire offer fixed. Reject a mismatch with the MC
   offer for this slot. Supply a private fresh 32-byte nonce, independent
   of the MC and LC draws. Retain the original request. A fresh query
   after failure must not revive a spent slot.
2. In the optional OD check require a complete light response. For
   recovery give pin() a bounded collection in known coordinate order,
   one immutable share or None per coordinate. Only the full pin returns
   a watcher snapshot. A draw, a peer's bitmap or an absence of fraud
   proofs never counts as a pin.
3. To use recovered data with MC, begin the unchanged MC window with the
   embedded offer, answer the window's own MC and LC challenges and give
   it the pinned slab (snapshot without its 32-byte prefix). Respect its
   one-attempt slots, original deadline, complete local custody through
   the window, disputes and rollback. Discard unfinished work on expiry.
   OD does not implement a second queue or a new dispute type in LC.
   A failed OD check cannot serve as evidence for promotion. On custody
   loss the original halt rule stands.
4. Only full audited replay at maturity can promote. The original token,
   Gauss, bounds and successor checks all stand. These operations process
   serialized data off the physics path. They introduce no cell reads,
   forces, randomness or numeric state into a transition. The original
   two neighbour stages, conservation checks and ruleset stay intact.

Assume a fixed, binding offer, honest local clock and storage, collision
resistance of ledger.H and unpredictable independent sample words. The
probability analysis below assumes a common, correctly encoded square
and fixed erasures before sampling. A selective server can supply only
requested positions. A withholding server can also prevent evidence
construction. No propagation, retrievability over time, fraud deadline,
network security, settlement, availability certificate or consensus
result follows. These functions do not contact remote services.

## Exact source and product code

Use ledger side s in {16,32,64,128,256,512,1024}, k=s/8, d=2k and
n=d² encoded shares. All numeric wire fields are unsigned little endian
unless inherited. The source is the exact MC slab S of 40s² bytes,
without the LC prefix. It holds the five signed i64 planes in MC order.
Split into k² chunks of 2,560 bytes. Position (r,c) in the upper left
takes chunk rk+c. Read each chunk as 1,280 independent u16 values,
preserving all bit patterns. A share is 1,280 u24 values in the same
order, **3,840 bytes even in the systematic quadrant**. The upper-left
quadrant requires every value < 65,536. Everywhere else allow 0..65,536.
Do not silently reduce malformed values or truncate the last field value.

In each lane use the prime field modulo 65,537. On each of the k source
rows interpolate the unique degree < k polynomial at 0,...,k-1 and append
its evaluations at k,...,d-1. Extend each of the d columns the same way.
The operators act on different indices and commute. For a source matrix
A the result is G A Gᵀ for the d by k evaluation matrix G, so the bottom
rows are codewords too. Every square here is flattened in row-major
order, position rd+c. Row and column views use that same numbering.

For any basis X of k distinct points, the coefficient of point x at a
missing target t is the product of (t-y)/(x-y) over y in X except x.
All denominators are invertible. The implementation packs lanes into
base 2^40 digits. Each dot product is at most 128·65536² = 2^39.
No neighbouring digit participates. Fold each digit as low16 - mid16
+ high8 + 65537 since 2^16 equals -1 in the field. The result is in
[2,131200]. Conditionally subtract 2P then P using carry tests at bit
18. The extra bias and subtractions stay inside a digit. Ordinary
Python integers suffice. All cached coefficients depend only on point
sets and the cache has a fixed bound.

## Commitments and paths

H(tag, bytes) is ledger.H, BLAKE2b-256 with ASCII personalization tag.
The 156-byte offer is OD03 || MC01_offer[120] || root[32]. The MC bytes
include the validated JC child, parent link and repetition root. Let
a=0 denote row i and a=1 column i. For j=0..d-1 use (i,j) for rows
and (j,i) for columns. Compute

    ctx = H(od-context, MC01_offer || u8(a) || u32(i))
    leaf[j] = H(od-cell, ctx || u32(j) || share)
    axis[a*d+i] = Merkle(od-inner, leaf[0:d])
    root = Merkle(od-outer, axis[0:2*d])
    key = H(od-offer, entire_offer)

Merkle folds adjacent equal-height pairs using H(tag,left || right).
Use all row roots in order then all column roots, without padding or
re-hashing leaves. A path contains 32-byte siblings from bottom to top.
At each step the sibling goes first iff the running index is odd, then
halve the index rounding down. Inner paths start at j and have h=log₂d
siblings. Outer paths start at a·d+i and have h+1 siblings. Never take
a root, direction bit, depth or size from the party presenting evidence.
Enforce exact immutable byte lengths, versions, contexts, indices and
field domains. Bound transport reads before allocating bytes. Local
Offer objects represent already decoded offers. Keep the commitment
from outside the proof.

## Sampling

Request = ODQ3 || key || u32(q) || nonce32, 72 bytes. Require a plain
integer 1 ≤ q ≤ min(64,n). From counter 0 through 1023, parse
H(od-pick, request || u64(counter)) as eight consecutive u32s, mask
each by n-1 and keep the first q distinct indices. Sort ascending.
A budget exhaustion rejects, with no replacement draw. The power-of-two
mask and rejection of duplicates give uniform subsets under uniform
words conditional on completing the draw. The cap cannot favour a
particular subset by symmetry. The probabilities below condition on
completion and exclude transport and parsing failures.

For every requested position return one share followed by its row
inner and outer paths and then its column inner and outer paths. No
indices or duplicates on the wire. The exact reply length is
q·(3840 + 64(2h+1)). The verifier uses its own saved request. Require a
canonical word and both paths for every position. The fixture returns
empty bytes if a requested position is absent or its two views differ.
Authentication alone does not imply that the rest of an axis is coded
correctly or that the square matches the child.

## Reconstruction, distance and detection

restore() validates every supplied word, then scans rows and columns
in order. Complete any incomplete axis with ≥ k survivors using the
first k known values, retaining **all** supplied values. Repeat until
full or a pass fills nothing. Stalled means no axis is decodable. It
does not establish global nonuniqueness. Extract only u16 source lanes,
re-encode, and compare every share including redundant survivors.
recover() returns these unauthenticated bytes for codec use only.
pin() also rebuilds both axis families and checks the exact OD offer,
then calls MC pin on the recovered slab. This last step rebuilds the
two-copy commitment, decodes the snapshot under the child and checks a
fresh JC owner tree. Invalid data, stalls and resource failure cannot
authorize acceptance. This is an erasure decoder, without error repair.
Untrusted extras can force rejection.

A nonzero difference in one lane has at least k+1 nonzero positions
along any affected axis, since a polynomial of degree < k has at most
k-1 distinct zeros. One affected row forces at least k+1 affected
columns with ≥ k+1 differences each. Any nonempty peeling residual
similarly has ≥ k+1 erasures on each affected row and column. Thus
fewer than (k+1)² erasures always peel. Equality forces a rectangle.
Changing one source value at (0,0) from 0 to 1 changes exactly H × H
for H={0,k,...,d-1}, by the support of its Lagrange basis. Both sources
respect the alphabet. Hiding that rectangle leaves two indistinguishable
sets of **visible shares**. This is a coding distance statement, without
using hashes as decoding oracles or assuming both slabs satisfy physics.
Restoring any one rectangle position initiates peeling.

For a fixed unavailable set of size b the conditional alarm probability
for q distinct uniform draws is 1-C(n-b,q)/C(n,q) by counting disjoint
subsets. Take impossible binomials as zero. At minimum loss b=(k+1)²
the fraction exceeds 1/4, so miss probability is at most (3/4)^q.
MC samples from M=k² logical positions, with either copy sufficient.
One missing pair gives q/M. The same q has different wire costs and
different physical erasure budgets. One missing OD share is repairable
and has detection probability q/n, much smaller than the rectangle
alarm. Do not generalize the minimum-loss comparison to arbitrary faults.

## Portable evidence

An axis witness is ODA3 || u8(a) || u32(i) || first k shares in
increasing j || right-half digest || outer path. The right digest is
the root of the last k committed leaves, with their original positions.
Require exactly 9+3840k+32(h+2) bytes. Authenticate the left half and
supplied right digest as the two children of the axis root, then check
its entire outer path. An unauthenticated accusation always fails.
An authenticated invalid first-half field or source value proves bad
format. Otherwise compute the unique k parity shares, hash at j=k..d-1
and **accept fraud only on digest disagreement**. An authenticated
wrong second half, including any malformed word there, differs from
the uniquely required one subject to hash binding. A proper axis cannot
be convicted under these assumptions. Construction requires the first
half, its committed sibling and the outer path. No missing response by
itself constitutes such evidence.

A producer could commit two individually valid but incompatible sets of
axes. For a crossing use ODX3 || u32(r) || u32(c), then two records,
row first, each share || inner path || outer path. Require exactly
12+2(3840+32(2h+1)) bytes, valid coordinates, both openings under the
same offer at that intersection and **different** share bytes. This
also handles inconsistent views that pass every single-axis test.
Neither type detects a fully valid encoding of an unrelated state.
Use the full pin and replay.

For fixed share width the axis proof is O(√n) bytes and the crossing
proof O(log n) plus two shares. Verifying an axis hashes O(k) leaves
and nodes plus O(log d) outer nodes and uses O(k²) field work per
lane with this interpolator. Encoding and worst-case erasure arithmetic
are O(k³) per lane. Each incomplete line fills at most once. Payload
space is O(n), 6 times raw slab bytes for OD alone, versus 2 times for
MC alone. Both in memory cost 8 times the slab before hashes, copies
and interpreter overhead. No performance scaling beyond supported
sizes is measured.

## Worked example and references

At s=16, k=2 and d=4. Source row [1,0] in one lane extends to
[1,0,65536,65535]. Hiding rows and columns {0,2,3} at their nine
intersections leaves one survivor per affected line. Returning (3,3)
allows full recovery. For q=2 the alarm chance is 1-21/120 = 33/40,
versus 1/2 for MC. The axis proof is 7,817 bytes. At this same size
the four survivors (0,0),(1,1),(2,3),(3,2) leave every line short,
yet the bilinear evaluation matrix has determinant ±7. A global linear
solver could recover this example. The specified decoder stalls.

The product-code and sampling motivation comes from Al-Bassam,
Sonnino and Buterin, [Fraud and Data Availability Proofs, v5](https://arxiv.org/abs/1809.09044v5),
and [Celestia's explanation of data availability](https://docs.celestia.org/learn/celestia-101/data-availability/).
The field, chunk packing, hash domains, witness formats and local
custody policy above are specific to OD. No wire compatibility is implied.
