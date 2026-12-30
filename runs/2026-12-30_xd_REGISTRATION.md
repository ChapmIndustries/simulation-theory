# XD | Independent RM-15 replay from the stated method

Frozen on 2026-12-30 for base 0cdfbb2adf578732ce10f5bca0122b088dcb7d5a.
Inputs are the RM-15 registration and note, ReactiveMD v0.9 contract and public
law interfaces. Only the header and file metadata of the primary TSV have been
inspected. Source SHA-256 e6193df49e87b7eb8470d4e89fd6869777464849a24b75e71db7d8e9b5951f4f.
No implementation or tests of RM-15, no original random-number code.

## Keys and decisions

Take the Cartesian product law in (6,8,9), case in range(5), T in
(1000,1500,2000), index in range(10), in that nesting order. This primary
set of 450 keys is fixed independently of outcomes. Missing/duplicate keys
are errors. In addition, as a challenge set take the lexicographically first
(law,case,T,index) in the whole file with valid & (1 << id) for each id
in 1..7. Report primary and extra keys separately. Deduplicate the union.
Challenge outcomes may be used for coverage only, never for inference or
choice of conventions. No row-wise fitting, censoring or replacement.

Test exact replay, not a rate prediction. Report differences in every source
field, by key and in aggregate. Parse emitted decimal numbers as binary64,
compare exactly, no tolerance. Record both status and valid as terminal fate,
and also split by applicable channel bit. Require exact initial digests and
fates for an exact replication. An unavailable digest is untestable and
precludes a pass. Record independent SHA-256 over a specified integer launch
serialization, and compare b and E separately. Do not infer initial equality
from b,E alone. Expect an underdetermined launch and at least one fate
disagreement. Do not attribute downstream differences to a particular force
or product test without holding the initial state fixed.

## Clean choices where the text is incomplete

Use random.Random seeded by the integer big-endian SHA-256 of UTF-8
"XD1/case/T/index" with unpadded decimal substitutions. No law in seed.
In order draw b, azimuth, gamma variate, then internal coordinates, then
velocities. Beam along +x for the left fragment relative to the right.
Use the law potential in volume rejection on intact fragments, mass from
integer units, barycentric launch, ties-to-even, final atom takes residual.
Use public J on each frame, including the endpoints, with exact 8-subcycle
integer drift. No reuse. Report common as a separate execution diagnostic.

Track labelled product bonds, including all equivalent assignments. Birth and
retention use inclusive exact rational cutoffs. Clocks are elapsed fine
intervals, start at strictly >2.2 Å between products, reset at <=2 Å or loss
of a required bond. HOO needs the same OH plus OO. No absent-edge requirement
within a product. First broad contact is <=2 Å between original fragments.
Last allowed start is contact+30175 inclusive. Allow active clocks to finish.
Stop for separated success, original connected fragments escaping outward
past the COM launch radius, deadline without a live unconfirmed clock, or
301750 steps without contact. A confirmed residence alone does not stop an
exchange search. Test key boundary choices on controlled examples and give
errata, distinguishing demonstrated effects from unresolved alternatives.
No changes to any ledger or rate gate.
