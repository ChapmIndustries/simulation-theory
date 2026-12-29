# OD | Detecting a lost square and proving a bad axis

[Registration](2026-12-28_availability_square_REGISTRATION.md) SHA-256
`7a37599df15bd88e4a005b8849827fa5c700a1c1d3ec6d6e5179e0d917986df5`.

**PASS under the registered local model.** On side 1024, eight draws
found the minimum unrecoverable loss 3,674 times in 4,096 OD trials
(89.70%) and 3 times in 4,096 MC trials (0.0732%). The predicted rates
were 90.4013% and 0.04883%. The cost matters. The optional square added
35.765 s of median publication CPU on top of MC and required 240 MiB
of coded payload for a 40 MiB slab. Keep the full local pin and replay.
A sample cannot certify remote access or a correct transition.

[Contract](../docs/contracts/CONTRACT_DataAvailability_v0.3.md) ·
[Runner](../experiments/availability_square.py) ·
[Prior MC run](2026-12-28_data_availability.md) ·
[NC timing](2026-12-28_publication.md). No previous result is rescored.

## Equal sample counts

Each entry uses the same first EM child and immutable slab in both
arms. Here s is the ledger side, k=s/8 is the input side in chunks and
d=2k the encoded side in shares. In the OD arm hide H × H where H is
0 together with k through d-1. In the MC arm hide both copies of logical
chunk 0. Losing these 81, 1,089 or 16,641 OD shares, respectively,
or the single MC pair, is a minimum unrecoverable pattern for the
respective code. The test considers each code on its own. A custodian
who already has the full slab could regenerate either one.

Predictions use the exact without-replacement formulas from the contract.
Hits are observed counts out of 4,096 per arm. Bytes are one request
plus the clean reply, excluding offers, framing, full pin and replay.
A missing share can produce a shorter response. All comparisons hold
q fixed. Neither traffic nor the volume withheld is held fixed.

| s | q | OD predicted % | OD hits | MC predicted % | MC hits | OD bytes | MC bytes |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 1 | 31.640625000 | 1327 | 1.562500000 | 57 | 4488 | 2857 |
| 64 | 4 | 78.401307401 | 3213 | 6.250000000 | 259 | 17736 | 11212 |
| 64 | 8 | 95.472537482 | 3925 | 12.500000000 | 499 | 35400 | 22352 |
| 64 | 16 | 99.819042179 | 4086 | 25.000000000 | 1025 | 70728 | 44632 |
| 64 | 32 | 99.999809647 | 4096 | 50.000000000 | 2056 | 141384 | 89192 |
| 64 | 64 | 99.999999999974 | 4096 | 100.000000000 | 4096 | 282696 | 178312 |
| 256 | 1 | 26.586914063 | 1068 | 0.097656250 | 3 | 4744 | 2985 |
| 256 | 4 | 70.968908005 | 2897 | 0.390625000 | 10 | 18760 | 11724 |
| 256 | 8 | 91.583895504 | 3754 | 0.781250000 | 39 | 37448 | 23376 |
| 256 | 16 | 99.295705920 | 4068 | 1.562500000 | 61 | 74824 | 46680 |
| 256 | 32 | 99.995151701 | 4096 | 3.125000000 | 114 | 149576 | 93288 |
| 256 | 64 | 99.999999786 | 4096 | 6.250000000 | 252 | 299080 | 186504 |
| 1024 | 1 | 25.392150879 | 1066 | 0.006103516 | 0 | 5000 | 3113 |
| 1024 | 4 | 69.016922986 | 2847 | 0.024414063 | 0 | 19784 | 12236 |
| 1024 | 8 | 90.401287089 | 3674 | 0.048828125 | 3 | 39496 | 24400 |
| 1024 | 16 | 99.078953361 | 4055 | 0.097656250 | 1 | 78920 | 48728 |
| 1024 | 32 | 99.991528008 | 4095 | 0.195312500 | 9 | 157768 | 97384 |
| 1024 | 64 | 99.999999286 | 4096 | 0.390625000 | 10 | 315464 | 194696 |

The sole reversal is s=64, q=64. MC exhausts its logical positions.
OD still misses with probability C(175,64)/C(256,64) ≈ 2.64 × 10⁻¹³.
Both observed 4,096 hits. For a descriptive equal-budget comparison,
24,400 bytes at side 1024 buys eight MC draws or four OD draws. Five
OD draws would need 24,712 bytes. Four OD draws predict 69.017% for
the same fixed rectangle. This comparison was outside the gates.

All 36 counts passed the registered exact Bernstein inequalities.
The 147,456 challenges use the actual request and index generators.
For the first eight in each cell, 288 paired clean and erased wire
checks agreed with intersection. The remaining challenges measured
index intersections only. Separate q values use separate nonce streams,
so observed counts need not increase monotonically. A second calculation
from the serialized offers reproduced all 36 draw digests and counts
using modular indexing and a product of rational miss factors. Each
digest covers, in trial order, the concatenation of nonce32, q sorted
u32 little-endian indices and one u8 hit. The handoff retains the
complete JSON lines and independent check. No inference about adaptive
selective replies, real packet loss or multiple observers is warranted.

## Process CPU and proof size

CPython 3.12.16, x86_64. Timings below are milliseconds of process CPU,
rounded to three decimals. The registration uses integer nanoseconds.
Each pair started from the same prebuilt slab. The order was MC then
OD, OD then MC, MC then OD. MC includes repetition, its tree and offer.
OD measures **additional** RS encoding, both tree families, outer tree
and OD offer, given the MC offer. All three repetitions agreed on both
offers at each size. There was no untimed warm-up. These compare local
implementations on this host. They do not reproduce NC's from-state
timing boundary. Three pairs give little information on variability.

| s | MC observations | MC median | OD observations | OD median |
|---:|:---|---:|:---|---:|
| 64 | 1.589, 1.355, 1.245 | 1.355 | 33.707, 33.524, 32.123 | 33.524 |
| 256 | 23.539, 33.003, 23.079 | 23.539 | 889.054, 853.872, 948.787 | 889.054 |
| 1024 | 406.193, 607.706, 398.645 | 406.193 | 35301.894, 35765.132, 38402.769 | 35765.132 |

All OD medians fell below 500, 4,000 and 60,000 ms respectively. Slab
storage is 40s² bytes. Counting only coded payloads, MC stores twice
that and OD six times. Keeping both at side 1024 means 320 MiB, before
tree objects, temporary buffers, the snapshot or any pending queue.

One low bit of the last share changed under a fresh commitment. All
three faults were in-field. The proof opens the first half of the
last axis and a committed parity digest. Each verifier recomputed that
half's extension. Every bad-axis verification succeeded. Honest axes
and accusations replayed under the clean offer all failed as required.
No proof construction time is in this table.

| s | axis | bytes | seven verification observations | median |
|---:|:---|---:|:---|---:|
| 64 | row | 30921 | 1.514, 1.415, 1.520, 1.397, 1.426, 1.366, 1.402 | 1.415 |
| 64 | column | 30921 | 1.478, 1.355, 1.318, 2.395, 1.667, 1.341, 1.544 | 1.478 |
| 256 | row | 123145 | 11.320, 10.827, 10.487, 11.102, 11.120, 11.065, 11.469 | 11.102 |
| 256 | column | 123145 | 9.619, 8.887, 9.253, 9.729, 8.884, 8.839, 8.960 | 8.960 |
| 1024 | row | 491849 | 145.498, 139.505, 144.770, 136.293, 138.802, 148.213, 154.389 | 144.770 |
| 1024 | column | 491849 | 99.629, 101.931, 99.942, 98.348, 97.723, 100.925, 115.648 | 99.942 |

Both orientations met the exact size forecasts and the respective
10, 50 and 250 ms median ceilings. At side 1024 the 491,849 bytes are
491,520 for 128 shares, 32 for the right digest, 288 for the nine
outer siblings and nine for the header. This square-root byte growth
does not imply square-root CPU with this quadratic axis interpolator.

## Reconstruction and controls

Full rectangles stalled at every size. Returning the bottom-right
corner alone restored enough data for the decoder to reproduce the
entire 32-byte-prefixed snapshot byte-for-byte, including the original
MC and JC checks. Single descriptive pin times were 74.668, 1,448.871
and 40,749.834 ms, including erasure repair, re-encoding, tree checks
and MC pin. These times exclude the later transition replay.

| s | OD root, hex | Pinned snapshot SHA-256 |
|---:|:---|:---|
| 64 | `3b4d4ccbcd8f9a226179cf4cdeb933424346fef0f534881dcd2f03a44656ef5d` | `53742690349cf7f2f3e38c06c4673937d86816ee1fb432577d42f3e0b23395c9` |
| 256 | `d009c2cf9c979eaad44951f50149569098e56d995ef2103835a09090c5d7943a` | `fe8ef17c2f8dcc778f442865be18592c191b9fe4b79f3d16282168058f165b61` |
| 1024 | `8c4820790071941e29d8d5da35c2f4fdb40166b588e32827317d014a4951a5b1` | `6c11ea8c23747d4b6b5ad578adb3cd6cd8a6afacc0bbb0729eb78df5c58c83af` |

The new tests independently evaluate small bivariate words, check
carry bounds and canonical encodings, cover all 12,870 eight-erasure
masks at k=2 by permutation orbits, reconstruct the commitment and
draw stream, and exercise incompatible views. The replay case feeds
the recovered slab to the real MC window. A valid child matured, while
a deliberately unsampled wrong transition passed custody and failed
full replay. All 18 single-fault source mutants changed the observed
behaviour and were caught. A syntax error, crash or stale mutation site
would fail the test. This finite suite does not prove implementation
correctness.

## Reproduce

From base `35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a` with the handoff
paths installed, use Python 3.11 or newer and the existing pytest dev
dependency. The runner refuses a registration hash mismatch. To repeat
the protocol and the exact targeted test selection, run

    sha256sum runs/2026-12-28_availability_square_REGISTRATION.md
    PYTHONPATH=src python3 -m experiments.availability_square
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q tests/test_availability_square.py tests/test_square_mutants.py tests/test_data_availability.py -k 'not registration_and_integer_cutoffs'

One registered run, exit 0. Targeted tests gave 58 passes, including
18 mutant cases. One legacy test that opens its own frozen registration
was explicitly deselected. The new plan and altered-copy control ran.
The base was materialized through the GitHub connector and 21 required
input files were byte-checked against pinned Git blob IDs. This was a
targeted run. The full repository suite, Ruff and mypy were not run.
No IBM services, network trials or consensus mechanisms were involved.
