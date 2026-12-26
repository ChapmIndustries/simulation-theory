# ZC-1 | Local coupled replay and sampled verification

2026-12-26. Freeze before running the new experiments or tests. Base
cc755983685a16f9915fa4a287f4bc52e915da79. The published YC-1 receipts,
sizes and inputs are known. This predicts a new geometric workload and
detection experiment. No new law. Use only YC identity layers and T=0,
both v0.2 (packet, charged, sheet) and v0.3 (random). Require exact
integers, periodic boundaries, one shared link grid, no word wrapping.

## R. Causal radius and equality

Group seven EM values, positive Ax and Ay, all four complex integer
channels for each sign and any fixed background at their owner. Use
shortest toroidal Manhattan distance. At one tick, A' = A - E/4 mod 4
is on-site. A received channel reads the source one hop away and A'
at the positive edge owner, with negative orientation on a reverse hop.
On edge a=0,1 the stream current equals

    scale * (norm2(here[a]) - norm2(forward[a+2]))

on the OLD slice because a unit phase preserves squared length. Scale
is K/2^mixes for the single walk regardless of phase charge, and signed
+K/2^m_plus, -K/2^m_minus for two walks. The identity schedule does not
change mixes. B' uses the old forward neighbours. Ampere uses B' here,
west and south, old E and the two currents (electron grants have the
opposite sign to conventional current). A donor reads its old cross
for the kicked links and min ion densities and spends its old stock in
E,N,W,S order. A receiver reads neighbouring grants. Thus two successive
nearest-neighbour stages suffice. Check ranges after the combined sum.

Each layer lies within dilation by 2. Induction gives radius at most 2d
for d ticks, with no dependence on accounts. For d>=1 the last hop
bounds the walk by 1+2(d-1), the new link by 2(d-1). Paths of channel
populations alone move one hop per tick. Do not assume that a d-hop
ball supplies all phases through feedback. The common renderer will
use the conservative 2d ball for all words. No minimality claim for d>1.
The five v0.3 accounts and whole-state hashes require global reductions.

Test sharp one-tick witnesses on 7 by 7. With pos=neg=[4,4,n,4,5-n,0,0]
on row zero, px=MASS*[-1,1,0,1,0,0,0] there, other fields zero and
a unit east channel at (4,4) for each walk, K=4, compare n=4 and 1.
The east neighbour of the origin spends 4 or 1 east before sending 0
or 3 west. Predict (neg',Ex')=(4,0) or (7,-3) despite identical radius
one. Also flip a nearest incoming channel sign with unchanged norm.
Require a changed arrival. Exercise both laws, periodic seams, guarded
checkpoint reads, cancellation, empty and duplicate queries and rejection
of invalid commitments. Require old E divisible by four where stepped.

## B. Work and crossover

Validate the actual YC-1 chains and their genesis data against the pinned
receipt. Full reference replay must match every committed root (1000,
6, 1000, 200 successors respectively). Compare local answers exactly
against the target snapshot, binding both endpoints through the header
range. Test tip suffix depths 1 through min(8,height), and one complete
genesis-to-tip singleton per chain. For the suffix sweep request the
four corners of the 2 by 2 square crossing both seams (x in {-1,0},
y in {-1,0}), independently and as one shared query. Full-depth singleton
at (4,6) wrapped. Count cold distinct (time,owner) per invocation:
one checkpoint read or one computed successor, including zeros. Record
donor and B intermediates separately, without counting the same owner
again. Report full-snapshot binding separately. Exclude offline reference,
authentication and accounting from this physics work metric. No time gate.

For a set Q and j ticks before output, size S_j equals the number of
sites at distance <=2j from Q. Require measured counts equal sum S_j
for j=0..d, checked by a separate distance enumeration. Full cost
N*(d+1) with N=W*H. Predict strictly less for a shared query and for a
singleton at every measured depth. Single checkpoint footprints saturate
at d=7 (15x15) and d=3 (7x5). With four independent queries compare
4*sum S_j(singleton) with one full replay. On 15x15 the singleton sizes
begin 1,13,41,85,141. Predict local wins through d=4 (1124 vs 1125),
full wins from d=5. On 7x5 sizes start 1,13,31,35. Predict local wins
at d=1 and full wins from d=2. This crossover measures lost reuse.

## A. Post-commit sample and error model

Require k distinct uniform output sites per transition. Use rejection
sampling from domain-separated SHA-256 words binding the committed tip,
child header and 32-byte beacon. Sample without replacement. A real
beacon must be independent and unpredictable until commitment. Fixed
seeds here are for replication only. Check every honest transition of
all four publications, k=15 on 225 sites, k=7 on 35. Expect no rejects.
Bind contiguous headers and strict snapshots to both flat roots. Always
check static data, clocks, law, E divisibility for parents and species
totals. On v0.3 check common origin and the two separate signed crossing
work sums M*sum((E+E') dot J_s) over all links. With both snapshots'
totals enforced these determine the remaining plasma and support entries
conditional on the claimed fields and channels. These scans are global.
Compare every local word at each chosen output, merging overlapping
input cones. Never give detection credit for merely reading the halo.

Test a single altered last child with correct parent. The worker commits
its recomputed root and header hash before challenge. Use 1024 draws
per row below, i=0..1023. Beacon SHA-256 of ASCII ZC-1/{row}/{i}
using decimal i without padding. Independently choose the tamper site
by the big-endian SHA-256 of ASCII ZC-1/site/{row}/{i} modulo N,
x fastest. Use the published final pair for each case. Tiny address
bias cannot affect coverage for fixed d. Use positive edits of one
unless specified. These are hypothetical alternate commitments, never
edits to the publications.

| Row | Case and edit | Detection |
|---|---|---|
| cell | sheet Bz +4, curl mod 4 unchanged | d=1 |
| link | sheet one Ax +1 mod 4 | certain, curl |
| face | sheet same Ax and Bz +1 here, -1 south | d=2 |
| seam | sheet Ax +1 mod 4 along one complete column | d=15 |
| plus | random rotate one nonzero east + channel by i | d=1 |
| minus | random rotate one nonzero west - channel by i | d=1 |
| w_plus, w_minus, plasma, support_x, support_y | random, separate row per account, other words fixed | certain, totals |
| transfer | random w_plus +1 and w_minus -1 | certain, signed work |
| residual | random w_minus +1 and plasma -1 | certain, signed work |

A single link cannot pass strict curl and a lone account cannot pass
totals. The compensated cases test deeper gates. For a globally admissible
child with d differing outputs and fixed honest inputs, probability
p=1-C(N-d,k)/C(N,k) (choose zero if k exceeds the upper argument).
There are C(N,k) equiprobable subsets and C(N-d,k) avoiding the errors.
For d=1 this is k/N. No extension to adaptive edits or a corrupt prefix.
Require the actual cause for every deterministic rejection and for
every sampled row require exact agreement trial by trial with the
intersection of changed owners and challenges, including all misses.

Use an exact two-sided equal-tail binomial gate, family error <=1%,
Bonferroni over 13 rows. For X~Binomial(1024,p) require P(X<=hits)
and P(X>=hits) each >=1/2600, using integer mass numerators and no
normal approximation. For p=1 require 1024/1024. Assume independent
uniform challenges for this calibration. Report hits, rational p and
inclusive acceptable integer counts. No tuning seeds, rows or bounds.

## Completion

Require both default runners to guard these registration bytes before
work, fail on gate failure and repeat with identical LF stdout SHA-256.
Require green targeted pytest, at least eight killed real single-source
edits with passing baseline and targeted test failures, no credit for
collection, compilation or timeout. Report any failed gate. Independent
Claude rerun is separate from these local checks.
