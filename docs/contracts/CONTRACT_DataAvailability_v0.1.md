# CONTRACT DataAvailability v0.1

MC01, 2026-12-28. Addendum to
[SampledChallenge v0.1](CONTRACT_SampledChallenge_v0.1.md).
Opt in with simtheory.data_availability.Window. Existing sessions keep
their semantics. This is one local sequencer with an honest custodian,
trusted clock and reliable local storage for the duration of the window.
A peer supplies bounded bytes. A local caller chooses genesis, W, k and
q. No externally supplied checkpoint, vote, provider callback, missing
set or asserted availability flag authorizes admission.

## Why retain a copy

A watcher needs the claimed state even for an incorrect transition.
Replaying the law from the parent only gives the expected state. The
custodian obtains and authenticates the entire claim before starting W
and serves it throughout W. A light observer may check just a sample.
A consistent sample alone cannot establish recoverability. Failure to
supply a complete valid image in the slot leaves the block unadmitted,
even if full local replay would have agreed with its header.

Use a two-copy repetition code. Encoding needs no field arithmetic or
padding. Decoding a known erasure needs only the surviving copy, and
the verifier can re-encode everything. This doubles payload storage,
tolerates the loss of either complete replica, and fails if even one
logical position loses both copies. It supplies no lower bound on the
fraction withheld to make a block unrecoverable beyond one pair. The
local pin is therefore mandatory. Real placement on separate machines,
rebroadcast, incentives, censorship resistance and consensus are out
of scope. A custodian with a full image cannot ensure another node can
reach it. Later producer silence has no effect once the data is local.

## Canonical bytes

All integers little endian. H(tag,data) is ledger.H, BLAKE2b-256 with
the indicated ASCII personalization. For ruleset 2 and a JC child at
side s in 16,32,64,128,256,512,1024, let N=s². The LC snapshot starts
with four u64 words (2,s,s,height). The state slab S is the remaining
40N bytes, five whole grids ex, ey, bz, pos, neg in that order. Each
grid holds signed i64 in increasing y, then x. Token counts must be
nonnegative. The grids are plane-major, unlike JC leaf packing.

1. Split S in order into M=N/64 chunks of B=2560 bytes. Encode S || S.
   For index j=0..2M-1 commit H(mc-leaf, child.hash() || u32(j) ||
   chunk[j]). Combine adjacent children left first with H(mc-node,
   left || right) to one root R. The depth is h=log2(2M). Every
   supported side gives exact chunks and a complete binary tree.
2. Offer = MC01 || child.encode() || R, 120 bytes. Check its version,
   length and complete LC link against the local head. The sampling key
   is H(mc-offer, offer). The LC state root remains unchanged. The
   extension is bound to block identity in the leaves and both queries.
   For a valid encoding the extension is determined by that state. Pin
   verification checks both directions of this relationship. The local
   offer is retained alongside its image until removal. No change to
   legacy block hashes or physics is needed.
3. After the offer is fixed, issue LCQ1 as in LC and independently issue
   MCQ1 || key || u32(q) || nonce32 (72 bytes). Draw fresh private bytes
   for each request. Deterministic draws are only for test transcripts.
   Require 1 <= q <= min(64,M) and a plain integer. For counters from
   zero parse H(mc-pick, request || u64(counter)) as eight u32, mask
   each by M-1 and take the first q distinct logical indices. Sort them.
4. Reply in this order. Each record is one byte r in {0,1}, B payload
   bytes, then h adjacent 32-byte siblings from leaf to root. Verify
   using j=i+rM, with i taken from the verifier's saved draw. At each
   level put the sibling first iff j is odd, then shift j right by one.
   Every path must reach R. The server uses copy zero if available and
   otherwise copy one. In the fixture both absent means an empty
   response. Check the exact length q(1+B+32h), including the final
   record, before parsing. Invalid or missing bytes fail the light check.
5. A custodian also requests MCB1 || key (36 bytes). The reply is one
   ordered slab of exactly 40N bytes, selecting a surviving copy per
   logical position. No proof paths or indices are sent in bulk.
   Recreate both halves and check R, reconstruct the LC prefix, decode
   under the pinned child, validate every field and recompute a fresh
   spot.Tree root. Require equality with child.root. This catches
   inconsistent replicas committed by a producer even when a light
   path opens, as well as a valid codeword for an unrelated slab.
   Retain immutable header and snapshot bytes. Reject malformed lengths,
   mutable wire objects, invalid domain values and any disagreement.
   Resource failure must stop processing. Never infer success from it.

The implementation models application payloads, without stream framing.
A transport must bound reads by these lengths before allocation. In
particular the larger bulk messages exceed the legacy RR01 frame cap.
No RR01 network compatibility or remote delivery is claimed.

## State machine and worked cases

begin consumes a slot before decode or any draw. answer consumes the
active request once. A successful light check and full pin are required
before handing the LC proof to the private LC queue. A failed LC proof
removes the tentative pin. Only successful admission creates a pending
entry with deadline t+W. Pending still means provisional. The invariant
at each completed operation is exactly one immutable image per pending
tip and no other image. fetch(tip) returns (offer bytes, LC snapshot)
while pending. A watcher with a trusted full parent can use
FullCheckpoint.dispute on the child header and that image. The watcher
must verify the parent chain independently. A light check alone cannot
prove an invalid transition.

Process posts before closes. A validated LC dispute removes the affected
suffix, its images and an outstanding child request. Invalid evidence
does nothing. close cancels unfinished answers and checks local custody
before delegating to LC. Lost custody halts the node. At expiry LC's
mandatory full audited replay alone may promote a matching child. Remove
its image on promotion or clear the suffix and pins on replay rejection.
No timeout, sample, recovery or local pin bypasses the token totals,
Gauss residuals, bounds and complete successor comparison. The law still
uses the two original neighbour stages. Encoding, authentication and
the conservation audit are whole-state bookkeeping, never extra physics
reads across the lattice. No float enters a ledger transition.

* At s=16, M=4, q=2, removing both copies of one position is detected
  by a uniform light draw with probability 1/2. Even a disjoint draw
  and correct LC proof cannot advance this valid proposal. Removing all
  four primaries instead leaves a complete image. With W=3 and a valid
  state, the first two closes wait and the third promotes by replay.
* Admit clean A, wrong B and B's child C on successive slots with W=3.
  A watcher reads A and B from custody, authenticates A and disputes B.
  Before close three the proof removes B and C. Only A can mature. A
  proof against a bad first entry may arrive even before the last close
  while a child request is outstanding. That reply is then unusable.

## What the probabilities mean

For a fixed set of m wrong owners among N and k uniform distinct output
draws, detection is 1-C(N-m,k)/C(N,k). For w logical chunks missing
both copies among M and q uniform distinct requests, the light alarm
probability is 1-C(M-w,q)/C(M,q). Choose zero for impossible binomial
coefficients. These follow by counting disjoint subsets. For one missing
pair this is q/M. Either copy suffices. A complete local read detects
any unrecoverable erasure under the stated static model. A selective
server could answer only probes or only one client. Neither probability
bounds that behaviour. Verification assumes the usual binding of the
ledger hashes and unpredictable post-commit challenges.

Light work is O(q(B+h)) bytes and hashing, with one response path per
sample. Publication and pinning are linear in N, plus full replay at
maturity. Pending payload retention is at most W(40N+32) bytes plus
metadata. No global propagation or throughput benefit follows.

Related work checked at [arXiv:1809.09044v5](https://arxiv.org/abs/1809.09044),
Al-Bassam, Sonnino and Buterin, *Fraud and Data Availability Proofs*.
That work motivates making data accessible to fraud-proof providers.
MC tests the more limited local custody rule and repeated chunks here.
