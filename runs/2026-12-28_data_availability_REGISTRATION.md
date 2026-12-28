# MC | Data availability and fixed-fraction detection | registration

2026-12-28. Base 142ec5ecf7f95e6d93726ffbcd29a4f570aa220b.
Freeze this LF-terminated file by SHA-256 before generating forecasts,
running any trial, testing these predictions or collecting timings.
The runner must check the pin. Print all count cutoffs before measuring.
There is no pilot, replacement draw, fitted gate or optional stopping.
A failed row stays failed. A missing row is incomplete. Preserve errors
and first observations. Host process failure may resume unmeasured work.

## A. Owner detection

Use replica_core.start("em", s) and its audited first advance. N=s²,
s in 64,128,256,512,1024. For each d in 256,64,16 separately, flip
the low Bz bit at exactly N/d owners i=(97+65537*j+490*j) mod N,
j from zero to N/d-1. The combined stride 66027 is odd. Recommit the
entire fork once before challenges. Verify its token and Gauss audit.
For each of T=2048 samples per row, k=16 exactly, use the real JC01/02
sampler, producer openings and authenticated local verification. Count
a detection iff the verifier returns False. An exception is a failure.
Require agreement with selected-output intersection on every draw and
at least one sampled output above 65535 per wide row (512,1024).
For reference report k/N for one bad owner, without scoring that arm.

## B. Withholding

Use the clean child at s=256,512,1024. Strip the deterministic 32-byte
LC snapshot prefix. Split the five grid planes as one contiguous byte
string into M=N/64 chunks, each B=2560 bytes. Commit to a rate-1/2
repetition code, two complete copies in order, separate physical leaf
indices, one binary Merkle tree. Before draws erase both physical
slots of exactly M/d logical chunks (13+37*j) mod M starting at j=0,
for d=64 and 8 separately. A reader asks for q=8 distinct logical
positions and can use either copy. Score 2048 real light checks per
row with that fixed unavailable set. Empty service on erasure is a
missed response and must be detected. Require exact agreement with
intersection, valid openings on every disjoint draw and failed full
custody in every withholding condition. Also recover with all primary
slots erased on each side. Public deterministic test nonces are no
security assumption. No adaptive withholding, selective delivery or
retries in the probability model.

## Joint statistical gates

Trial j=0..2047 has nonce SHA256 of ASCII MC1/kind/s/d/j with decimal
integers and kind owner or hide. Sample only after fixing the child
and errors. For A let (P,m,r)=(N,N/d,16), for B use (M,M/d,8).
Every point forecast is exactly p=1-C(P-m,r)/C(P,r). Assume uniform
sampling without replacement within a trial and independent draws
across trials in the model. Binomial count Y~Bin(2048,p).
Require Q(1/840) <= hits <= Q(839/840), where Q(a) is the first
integer y for which Pr(Y<=y)>=a. Use exact integer CDF comparisons.
Both endpoints included. The 21 rows have combined false rejection
probability at most 42/840=0.05 by the union bound under this model.
Deterministic streams test implementation and calibration under the
model. Never use an intersection as a substitute for verification.

## C. Incremental overhead

One process, process_time_ns, no other MC tests or runs scheduled
during cost measurement. No timed warmup or discarded runs. At each
s=256,512,1024 use the same audited clean first step recipe as above,
no erasures. Reuse the input state, header and parent/child JC trees.
Five fresh publications and five independent full custody checks, each
with five new light queries. Report the median of five for the first
two operations and the median of 25 for light verification. All CPU
predictions below are in milliseconds. Each median must lie in
[forecast/2.5,forecast*2.5]. This is a portability band, not a CI.

| s | publish | light | pin |
|---:|---:|---:|---:|
| 256 | 16 | 0.140 | 165 |
| 512 | 65 | 0.155 | 740 |
| 1024 | 260 | 0.170 | 3300 |

Publication includes snapshot packing, repetition and commitment.
Light includes DA header/link processing, query construction, sampling
and opening checks. Pin includes the custody request, full re-encoding,
decoding the snapshot, owner validation and fresh JC tree comparison.
Exclude transport and service. Record bulk and light service separately.
Use SHA256 as above with kind light or base, d=1, j=0..24 in order.
Report paired descriptive light CPU relative to a clean k=16 JC check
including header decode, sample and verification, excluding service.
Report wire deltas relative to the same header + LC request + proof.
No gate on relative timings. No network, disk, full LC maturity replay,
dispute generation, physics advance or genesis in incremental costs.

Exact byte gates for every cost observation, application messages only.
S=40N. Depth h=log2(2M). Header 120 B replacing 84 B. Extra forward
light bytes 36+8*(1+B+32h), plus S for a full custodian. Extra reverse
light bytes 72, plus 36 for bulk. Stored coded payload 2S, auxiliary
tree digest bytes 32*(4M-1), pinned watcher snapshot S+32. Require
pin equal to original snapshot, every opening accepted, correct link.
Report item sizes without packet framing, allocator or object costs.

## D. Behaviour

Require all new tests and the targeted physics/ledger and LC regression
selection to pass, omitting old plan access. At least ten independent
single behavioural edits must compile and fail a previously passing
test by assertion, with diff and failure stream retained. Include a
sample miss with an unrecoverable valid block, a clean exact deadline,
a recovered erasure, a fraudulent pinned state rejected by replay and
a watcher using the pinned bytes for timely suffix rollback. No sample
or availability receipt may itself advance canonical state. Overall
PASS requires A through D, including every numeric and semantic check.
