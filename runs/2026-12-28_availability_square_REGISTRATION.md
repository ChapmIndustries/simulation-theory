# OD | DataAvailability v0.3 | fixed before measurement

2026-12-28. Base 35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a. Hash the
UTF-8 LF bytes including final LF before running any predictions. The
runner must check this digest before creating fixtures. Local process,
standard-library integer code. No changes to MC01, clocks or replay.

## Fixed populations and sampling predictions

Use the same ledger sides s as MC and NC. For s = 64, 256, 1024 in order,
take replica_core.start("em", s), JC genesis and its first successor
(one advance), slab = snapshot(successor world)[32:]. Same child and
slab in both arms. M = s²/64 logical chunks, k = s/8, d = 2k, n = d².
Use 1,280 parallel RS lanes over F_65537 per axis, points 0..d-1.
The 2,560-byte inputs are u16 lanes, coded shares are 3,840 bytes.

For each q = 1, 4, 8, 16, 32, 64 sample uniformly without replacement.
For OD hide H × H with H = {0} union {k,...,d-1}. For MC hide physical
0 and M. These are the respective minimum unrecoverable erasures of
a valid codeword, using shares alone. Predict exactly, for every cell,

    OD p = 1 - C(n-(k+1)²,q) / C(n,q)
    MC p = q/M

Zero numerator for impossible choices. Thus (n,hidden,M) =
(256,81,64), (4096,1089,1024), (65536,16641,16384).
Predict OD p > MC p except at (64,64), where MC p = 1 and OD p < 1.
These are fixed-set alarms, without any claim about selective servers.

Use the real OD and MC query and index code. For arm OD or MC and
j = 0..4095 take SHA-256 of ASCII OD3/{arm}/{s}/{q}/{j} with decimal
integers and no newline as nonce. Count draws intersecting hidden
positions, both MC replicas mapping to logical 0. Check distinct sorted
in-range q for every draw. For j < 8 also require both a valid clean
wire exchange and agreement of actual light rejection with intersection.
Record counts, probability and a trace digest per cell. No resampling.
For each count x and T = 4096 require exactly

    max(0, 3*abs(x-T*p)-16)² <= 144*T*p*(1-p).

This is the Bernstein allowance 4 sqrt(V) + 16/3 for V = T p(1-p),
with union bound 72 exp(-8) over 36 counts under independent Bernoulli
trials within a cell. Score with rationals. Also require exact predicted
ordering and x = T for p = 1. The model treats hash words as uniform.

## Encoding and evidence gates

Process CPU nanoseconds, one Python process, no best-of retries. Starting
with immutable slab and child, take three paired publications per size,
MC then OD, OD then MC, MC then OD. MC times mc.Publication(child,slab)
plus encoding its offer. OD times the additional square encoder, both
Merkle families, outer tree and offer serialization given that MC offer.
Exclude fixture generation, disposal, sampling, faults and decoding.
No pre-timing warmup. Report every time and both medians. Require equal
offers across repetitions. MC timing descriptive. Gate OD medians below
the stated ceilings. Coefficient caching within the process is allowed.

Flip bit 0 of the last share's first lane at (d-1,d-1), recommit both
families, prove that last row and last column separately. Wire is a
9-byte header, k shares, one parity digest and log2(d)+1 outer siblings.
Predict 9 + 3840*k + 32*(2+log2(d)) bytes. Time seven verifications
per orientation in alternating row then column order, on the same wire,
including parse, authentication, re-encoding and parity comparison.
No proof construction or pre-check in timed region. Require every
verification true, the same proof false under honest offer and valid
axes false as evidence. Require exact size and each median under cap.

| s | k | d | proof bytes | verify CPU ceiling, ms | OD encode CPU ceiling, s |
|---:|---:|---:|---:|---:|---:|
| 64 | 8 | 16 | 30,921 | 10 | 0.5 |
| 256 | 32 | 64 | 123,145 | 50 | 4 |
| 1024 | 128 | 256 | 491,849 | 250 | 60 |

These are engineering budgets for a local prototype, allowing quadratic
work per axis and cubic work per square, not throughput promises. Also
require reconstruction to stall on H × H and return the identical pinned
snapshot after restoring only (d-1,d-1) at every s. A weaker result on
any gate fails OD. Report all failures. Include at least twelve killed
behavioural mutants and tests of legacy custody/replay. No aggregate
averaging across sizes, arms or orientations for a pass.
