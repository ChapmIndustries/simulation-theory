# CONTRACT SampledChallenge v0.1

Draft for review, 2026-12-28. Ruleset 2, periodic LatticeEM v0.1.
Applies to the new `--sampled-challenge` experiment. Existing RR01 and
JC01 sessions retain their previous semantics. This contract adds a local
finality rule for a sequencer and a fraud proof any observer can check.

## 1. Authority and clocks

A node starts from an independently chosen, validated EM genesis. Its
private FullCheckpoint holds the complete integer state, flat ledger
block and position-bound sampled tree and header. The flat and sampled
chains use different roots and parent hashes. They represent the same
state only after independent reconstruction. Local objects belong to
the node. Peers send bytes only. A lightweight observer may verify a
proof from two pinned headers. It cannot certify finality by itself.

Use an ordered event stream, one proposal slot per tick, W a positive
integer. Clock t counts closed slots, independently of simulation height.
A valid sample in slot t appends a pending entry with deadline t+W,
without changing the canonical header, flat state or balances. Its
parent is the last pending entry, or the final tip if the queue is empty.
A proof can arrive before any of the next W closes, including the Wth.
Process posts before the close, including in empty slots. One proposal
per tick gives strictly increasing deadlines and at most W entries.

* `begin` consumes a slot, checks the complete proposed header against the
  local head, then draws a fresh 32-byte verifier nonce. Only the harness
  supplies deterministic draws. `answer` consumes that outstanding request
  even on failure. A malformed response, a sampled disagreement, or an
  unanswered request at close adds nothing. A pending reply is provisional.
* `post` takes bytes from any source. Route by height relative to the full
  tip, then check against the stored adjacent headers. A valid proof at
  position i removes exactly entries i through the tip and cancels any
  outstanding child request. Keep earlier deadlines and the full prefix.
  Duplicate, stale, wrong-branch or malformed evidence removes zero.
* `close` advances the local clock and expires at most the oldest entry.
  Recompute the unique successor from the private flat checkpoint via
  em_ledger.Chain.advance, including predecessor validation, full integer
  step, encoding bounds, both species totals and all Gauss residuals.
  Rebuild the sampled commitment from these locally computed cells,
  comparing every owner to the private parent for incremental hashing.
  Compare the whole successor header with the pending entry. On exact
  match install the independently computed checkpoint. A mismatch or
  invalid replay discards the whole remaining suffix. An identical local
  parent can memoize its deterministic successor across trials. No peer
  receipt, timeout or assertion of availability authorizes a promotion.

If a producer withholds its state, full watchers may be unable to identify
a bad owner. The local gate can still reconstruct the unique state from
genesis. A node without that capability must stop at its last fully
verified checkpoint. A resource failure cannot be interpreted as a match.
The full gate costs linear work per matured transition even with h=0.

## 2. Wire format and locality

Fixed sizes below exclude the optional replica_runner envelope (big-endian
u32 payload length, one payload, no trailing data). Internal numbers are
little endian. In row-major order i=y*side+x, all five owner fields
(ex, ey, bz, pos, neg) are signed int64. Only the first three may be
negative. The law uses mathematical integers with signed storage bounds.

* A sampled header is 84 bytes, `<4sIIQ32s32s`, carrying magic, law, side,
  height, parent header hash and root. A height must be below 2^63.
  At sides 16..256 (powers of two) keep JC01 exactly. Sides 512 and
  1024 use JC02. Reject a different magic for the local side. Keep
  JC's BLAKE2b-256 domains and tree layout. The header hash binds the
  new magic. Sampling uses `jc-em-pick` with 16 u16 words for JC01 and
  `lc-em-pick32` with eight u32 words for JC02. Hash child hash, u32 k,
  nonce and u64 counter starting at zero. Mask with N-1, skip repeats,
  stop at k and sort. The power-of-two population fits the word. The
  sample limit is min(64,N/16), k positive. Legacy CLI limits stay fixed.
* The 40-byte request is `<4sI32s` with LCQ1, k, nonce. The response is
  the canonical JC multiproof for the union of old diamonds followed by
  the one for exactly the k committed outputs. A pending acknowledgment
  uses byte P followed by the sampled header hash. A full watcher may
  receive the sampled header and the existing bounded compressed XOR
  delta of replica_runner.snapshot against its own parent image. Decode
  the exact fixed-size image and check its 32-byte (law,width,height,tick)
  u64 header, owner domain and root. A malformed image is unavailable
  evidence. An honest watcher compares every necessary owner with its
  own full replay, returning a dispute for the first differing index.
* A dispute starts with 88 bytes `<4sQ32sI5q` containing LC01, disputed
  height, disputed header hash, index and five recomputed values.
  Append the old 13-owner multiproof and the new one-owner multiproof.
  Each opens sorted owner bytes then missing siblings, 32 bytes apiece,
  level by level in ascending active index order. The low bit determines
  left or right. Active sibling pairs need no extra digest. Bind leaf
  position and both tick-wrapped roots. Reject an out-of-range index,
  extra or short bytes, wrong link, wrong rule or inconsistent digest.
  The maximum is 88 + 14(40 + 20×32) = 9,608 bytes. The fixed geometry
  determines the exact length. A dispute never trusts the sender's path
  lengths, claimed expected output, or choice of stored headers.

After authentication, replay one output from its periodic radius-two
Manhattan diamond. The existing EMCone computes five donors and three
magnetic values from immediate neighbours, then gathers adjacent results.
It reads 13 old owners and produces one output. Accept iff the supplied
recomputation equals all five locally computed fields and the authenticated
new tuple differs from the local result. The comparison concerns this
edge only, even on an invalid parent. Invalid inputs or an unrepresentable
local result fail closed. Global overflow and total checks belong to
full replay. A block can fail full validation without admitting a usable
single-cell dispute, for example if its committed inputs are withheld.

The physics is O(cone) with two neighbour stages. For c opened owners
and tree depth d, authentication is O(cd) worst case, O(c) here with
d bounded by 20, or linear in the encoded witness including siblings.
Unbounded trees would require a logarithmic path factor. Routing uses
the height offset. Deleting r pending entries costs O(r) separately.
None of these local checks rebuilds a grid.

## 3. Worked examples and guarantees

1. At side 16 flip Bz at owner 0 after one clean step and recommit. An
   output sample missing 0 can agree even when an input cone includes
   0. The old value is authentic. A proof opens the old wrapped diamond
   and the changed output. Substituting the correct committed value makes
   the proof fail because there is no mismatch.
2. W=3. Admit clean A in slot 0, bad B in slot 1, and B's child C in
   slot 2. A proof against B before close 3 drops B and C, leaves A's
   original deadline at 3 and permits A to finalize only by replay.
   A duplicate then removes zero. W=1 accepts posts before the first close.
3. With k=2, one bad owner among eight abstract items is missed with
   probability 3/4. Two independent watchers each delivering with
   probability 1/2 per tick over three ticks leave 3/256 unchallenged.
   At maturity, mandatory replay still rejects every invalid successor.

For m fixed errors, one post-commit sample, available data and independent
delivery probability p per watcher per tick, unchallenged survival is
C(N-m,k)/C(N,k) × (1-p)^(Wh). A guaranteed timely honest replica reduces
it to zero. Retry selection, shared outages, data withholding, censorship,
adaptive faults and nonuniform draws can invalidate that model. This is a
single-node finality policy with a local clock and honest implementation.
It supplies neither consensus, proof of work performed by a particular
producer, public data availability, nor a succinct general computation
proof. The full check remains responsible for canonical correctness.

Implementation and examples are in `src/simtheory/sampled_challenge.py`,
`src/simtheory/em_spot.py` and `tests/test_sampled_challenge.py`.
