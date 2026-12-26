# AC-1 | RationalPhaseWalk ledger and sampled verification | 2026-12-26

Freeze these UTF-8 LF bytes and record SHA-256 before any trajectory, test,
mutation or audit. Source fb12df0a005284cd353db5a992cd7148b448b2d1.
Brief b2d3432091a336c635bd5caf11f795d4aa252cc3. Use the unmodified
v0.1 contract, SHA-256 d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723.
Use exact integer checks throughout. These tests concern implementation,
storage and detection under the specified sampling model.

## History and deterministic predictions

XB-3 base full, s=1, Q=2^30, p=17, mode=0, n=1/64. Publish genesis
and 1000 consecutive transitions, ending at t=1000. No restart. For
every t require the verbatim st-rphase-v01 root, exact contract checks
including signed work and support, 1+62t bits of L (62001 at tip),
B=2^(17+t) L² and two equal clocks in the root. First bin -3217, no
first current, positive second x current. The token for genesis is
five LE u32s (0x52500001,s,Q,p,mode). Genesis parent is H with person
st-rp-genesis on those 20 bytes. Reuse the 148-byte st-block header
with all gas accounting and producer zero. Chain text is eight fields,
LF, 141+digits(t) bytes per line, 144035 bytes including block zero.
Measure the separate size of the exact 32-integer root preimage,
5 bytes per integer plus ceil(bit_length(abs(value))/8) each. No
decimal conversion of large state. Keep the packet below 3000000 bytes,
using generator and hashes for oversized witnesses.

Require complete replay from trusted genesis, exact tip equality, CLI
ok 1000, and rejection of a rehashed wrong successor, altered anchors,
unbound links, invalid checkpoint or claim, malformed/noncanonical
input, wrong ruleset and nonzero reserved fields. Check existing core,
EM and coupled vectors, including the 510 Python verification cases.
Require at least 15 distinct compiled edits of real source killed by
named tests that first pass clean. Require byte-identical packet and
deterministic stdout on regeneration. Report timings separately.

## Audit object and prediction

The canonical orbit fixes all 16 sites. No single-site change is
representable there. Test a separate, committed publication of the
16 expanded child cells at each height. A cell contains the four
complex arrival numerators in ENWS order, at that height's common
scale. Index by x+4y. Hash each indexed record with height, then
commit the 16 ordered digests to the child hash. Commit the ordered
list of row commitments to tip and length. Keep this commitment out
of consensus. Fix genesis, length, tip and publication commitment
independently before revealing the beacon. Check the whole header
path and manifest. For each selected height authenticate the supplied
parent checkpoint, validate one exact transition against its child
root, authenticate the digest vector and compare the k selected cell
digests to local predictions. A missing requested witness fails.

Select m distinct heights from 1..T and k distinct sites from 0..15
at each, with domain-separated SHA-256 draws and rejection of the
incomplete high interval before reduction, shrinking the pool by
swapping the last item into the selected slot. The challenge binds
the fixed publication and 32-byte beacon. Under independent uniform
draws, a single bad row with d wrong cell records is detected with

    P = (m/T) [1 - C(16-d,k)/C(16,k)].

An incorrect canonical successor with no other invalid transitions
is detected with P=m/T by root recomputation alone. With a trusted
honest publication, a stale opening is a binding failure when
opened. The statistical test instead lets a producer commit a false
publication consistently before sampling. No claim about adaptive
choice after seeing the beacon, withholding, or validity of
unsampled transitions.

## Trials and gates

Use the first T=8 transitions of this same history for the repeated
trials. This permits real revalidation on every selected height.
For each arm and i=0..4095, replace only the final output as below,
recommit, then take beacon SHA256 of ASCII AC-1/<arm>/<i>, i in
canonical decimal. This public sequence tests reproducibility.
Production sampling would require fresh unpredictable randomness.

* cell: m=8, k=4. Negate all four complex pairs at site i mod 16
  in the final expanded row only. The norm is nonzero. All weights
  and both native roots stay fixed. P=1/4, expectation 1024.
* joint: same spatial edit, m=2, k=4. P=1/16, expectation 256.
* orbit: negate all four origin pairs in the final canonical state.
  This also negates the whole expanded slice, preserving weights,
  reflection and accounts. Rebuild the child root, block, tip and
  publication. m=2, k=4. P=1/4, expectation 1024.

Check the actual sampled indices against a separate implementation.
Every trial must agree exactly with the predicted hit indicator,
including cause and position. No other error counts as detection.
For each arm with X~Binomial(4096,P), accept observed c iff both
Pr[X<=c] and Pr[X>=c] are at least 1/6000, using inclusive exact
integer tails. This bounds the model's family false rejection by
3*2/6000=0.001 without assuming independence across arms. No retries
for a miss. Also require a clean audit at every height of the full
1000 with k=4, no honest false positives, and deterministic rejection
of a single bad cell with complete coverage on the short prefix.

## Work and decision

Measure full replay of the 1000 transitions and a fresh sampled
audit m=16,k=4 on that chain, including header/manifest checks and
requested parent authentication. Use SHA256 of ASCII AC-1/benchmark
as beacon. Report preparation, witness bytes and selected heights.
Separate replay cost from reconstructing absent witnesses and
from the cost of checking every expanded record. Use integer elapsed
nanoseconds. Timings are descriptive, with no speed threshold.
The full-length audit's one-cell probability at m=16,k=4 is 1/250,
and its one-invalid-transition probability is 2/125. Do not apply
the short-prefix hit rates to it. All stated gates are required
for PASS. Preserve any failures and disclose implementation fixes.
