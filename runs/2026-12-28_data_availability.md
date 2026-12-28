# MC | Fixed-fraction detection and local data availability

[Registration](2026-12-28_data_availability_REGISTRATION.md) SHA-256
`965b9bf045703e12daa284d5d4224565b662fb6a1daf08e2b0f3e7068a4d9b3c`.

**Registered FAIL.** At side 1024 producer publication took 711.511 ms
median CPU against a 650 ms upper bound. The other eight timing gates,
all byte checks, all 21 detection rows and the behavioural gates passed.
Requiring verified data before provisional admission closed the local
withholding gap. It cost a full slab download and a fresh commitment
check, 5.499 seconds of verifier CPU at side 1024 before maturity replay.

Command 038 exited 1 after recording all three sides. This is the
registered failure signal. Independent command 044 matched the raw
accounting and reported the same failed row. Its successful exit
indicates agreement with the recorded verdict. There was no replacement
run. At side 1024 the five publication observations in order were
916.966, 711.511, 643.839, 660.255 and 767.859 ms. Four exceeded
650 ms. The median exceeded that ceiling by 61.511 ms (9.46%).
The timings combine packing, copying and hashing. They do not isolate
which operation caused the overrun. A follow-up should time those
components separately under a new registration.

## A. Fixed-fraction owner detection

Every sample used k=16 distinct outputs on a fixed recommitted child.
The same five-grid drift recipe was advanced once with the ledger audit
at each side. For each fraction the producer toggled the low Bz bit at
N/d distinct sites along the registered odd stride 66027. Bz changes
leave the species and Gauss audit intact. The sampler was run after
commitment. The producer opened the selected owners and old cones.
The verifier compared authenticated claims with local neighbour replay.
Only an actual False from spot.verify counted as detection. Every
outcome agreed with an independent intersection check. Both wide sides
sampled above 65,535 in all three rows.

For a population P with m fixed bad items and r distinct uniform picks,
there are C(P-m,r) completely clean subsets among C(P,r). The exact
hit forecast is their complement p. Each row below has 2,048 trials.
The gates are inclusive counts from the first binomial CDF crossings
at 1/840 and 839/840. The runner used integer arithmetic on the common
denominator. Across both tables, 42 tails bound model family error by
0.05. No independence between rows is required. The within-row binomial
model assumes independent post-commit draws. Public reproducible
nonces test a fixed implementation, with no adaptive producer.

| Side | Bad fraction | m | Forecast p | Hits | Observed | Count gate | Result |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 64 | 1/256 | 16 | 0.0608101 | 127 | 0.0620117 | [93, 159] | PASS |
| 64 | 1/64 | 64 | 0.2230971 | 455 | 0.2221680 | [400, 515] | PASS |
| 64 | 1/16 | 256 | 0.6446225 | 1331 | 0.6499023 | [1254, 1386] | PASS |
| 128 | 1/256 | 64 | 0.0607289 | 126 | 0.0615234 | [93, 158] | PASS |
| 128 | 1/64 | 256 | 0.2228252 | 476 | 0.2324219 | [400, 514] | PASS |
| 128 | 1/16 | 1024 | 0.6440998 | 1316 | 0.6425781 | [1253, 1385] | PASS |
| 256 | 1/256 | 256 | 0.0607086 | 128 | 0.0625000 | [93, 158] | PASS |
| 256 | 1/64 | 1024 | 0.2227574 | 449 | 0.2192383 | [400, 514] | PASS |
| 256 | 1/16 | 4096 | 0.6439693 | 1315 | 0.6420898 | [1253, 1384] | PASS |
| 512 | 1/256 | 1024 | 0.0607036 | 118 | 0.0576172 | [93, 158] | PASS |
| 512 | 1/64 | 4096 | 0.2227405 | 444 | 0.2167969 | [400, 514] | PASS |
| 512 | 1/16 | 16384 | 0.6439367 | 1308 | 0.6386719 | [1253, 1384] | PASS |
| 1024 | 1/256 | 4096 | 0.0607023 | 135 | 0.0659180 | [93, 158] | PASS |
| 1024 | 1/64 | 16384 | 0.2227362 | 455 | 0.2221680 | [400, 514] | PASS |
| 1024 | 1/16 | 65536 | 0.6439286 | 1324 | 0.6464844 | [1253, 1384] | PASS |

The point forecast at 1/256 moves from 6.0810% to 6.0702% across the
size range. With one wrong owner it would fall from 16/4096 = 1/256
to 16/1048576 = 1/65536, a 256-fold loss. Side 32 to 256 would lose a
factor of 64. These one-error figures are analytical controls. Any
timing comparison at fixed k must state the fault model. Fixed k has
roughly stable detection at a fixed fraction but very weak sensitivity
to isolated faults.

## B. Missing logical chunks

Each clean first child was encoded into two positional copies of M
logical chunks. The producer withheld both copies of M/d fixed chunk
IDs before any draw. A verifier chose eight distinct logical positions.
Receiving no response counted as an alarm. For disjoint draws the
client required every path to open. All light decisions matched the
erasure intersection. The same finite-population forecast applies with
P=M, r=8 and m the number of missing pairs.

| Side | Missing fraction | m | Forecast p | Hits | Observed | Count gate | Result |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 256 | 1/64 | 16 | 0.1187580 | 224 | 0.1093750 | [200, 289] | PASS |
| 256 | 1/8 | 128 | 0.6577377 | 1337 | 0.6528320 | [1281, 1412] | PASS |
| 512 | 1/64 | 64 | 0.1184693 | 258 | 0.1259766 | [199, 288] | PASS |
| 512 | 1/8 | 512 | 0.6567269 | 1373 | 0.6704102 | [1279, 1410] | PASS |
| 1024 | 1/64 | 256 | 0.1183975 | 238 | 0.1162109 | [199, 288] | PASS |
| 1024 | 1/8 | 2048 | 0.6564750 | 1324 | 0.6464844 | [1279, 1409] | PASS |

At side 1024 the 1/64 attack escaped 1,810 of 2,048 light probes.
For one lost pair at that side the light alarm probability would be
8/16384 = 1/2048. In each of the six fixed conditions the bulk check
failed. One bulk failure was checked per fixed set, separately from
the 12,288 light decisions. With the entire first copy unavailable,
each of the three full recovered snapshots matched byte for byte.
This tests local recoverability under static erasures. A producer that
serves selected readers can evade a probe. The sequencer still needs
a verified retained image before admission.

## C. Incremental cost

All numbers are measured application costs on one Linux x86-64 host,
CPython 3.12.16. No other MC run or test was scheduled during command
038. Process CPU excludes time descheduled, though machine load and
cache effects can still matter. The runner performed five publications
and five fresh full pins per side, with five light queries for each.
The input was one clean first-step block per side. Every observation,
including the first, enters the medians. The runner reused setup and
ordinary JC commitments.

### Registered process CPU in ms

Each cell gives the forecast, observed median and result. The inclusive
registered range for a forecast F is [F/2.5, 2.5F]. Each of the nine
cells is scored separately. The band is a portability test.

| Side | Publish | Light verifier | Full pin |
|---:|---:|---:|---:|
| 256 | 16 / 33.8509 / PASS | 0.14 / 0.2369 / PASS | 165 / 306.2983 / PASS |
| 512 | 65 / 129.0229 / PASS | 0.155 / 0.2464 / PASS | 740 / 1198.8677 / PASS |
| 1024 | 260 / 711.5108 / FAIL | 0.17 / 0.2925 / PASS | 3300 / 5498.6399 / PASS |

Publication starts with packing the snapshot and ends with its coded
tree and offer. Light verification includes decoding, request creation,
selection and checking eight responses. Pinning includes bulk request
creation, re-encoding, state validation and rebuilding the full JC
commitment. Light and pin service clocks are separate. No transport,
dispute, physics advance or LC expiry cost is included.

### Descriptive medians

| Side | JC k=16 ms | Added light / JC | Light service ms | Bulk service ms | Mean JC forward B |
|---:|---:|---:|---:|---:|---:|
| 256 | 3.4534 | 7.505% | 0.0713 | 1.7769 | 35627.36 |
| 512 | 3.3624 | 7.485% | 0.0886 | 13.1395 | 40209.44 |
| 1024 | 4.5661 | 6.591% | 0.1506 | 51.4598 | 44794.40 |

The ratio is the median of 25 matched light/JC CPU pairs. The clean
JC baseline includes header decode, challenge construction and sample
verification. Producer service is outside both clocks. The base uses
84 bytes plus proof forward and a 40-byte reverse request. Message
sizes omit framing, compression and per-packet headers.

### Exact extra bytes per block

| Side | Light fwd | Light rev | Bulk fwd | Bulk rev | Coded payload | Tree digests | Pinned snapshot | Gate |
|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 256 | 23340 | 72 | 2621440 | 36 | 5242880 | 131040 | 2621472 | PASS |
| 512 | 23852 | 72 | 10485760 | 36 | 20971520 | 524256 | 10485792 | PASS |
| 1024 | 24364 | 72 | 41943040 | 36 | 83886080 | 2097120 | 41943072 | PASS |

Sizes are differences relative to the LC request and proof. The
120-byte offer replaces the 84-byte header once. The light delta
includes the 36-byte difference plus eight 1+2560+32h records. The
bulk reply adds one full 40N slab. Coded storage counts both copies,
including the original. Tree digests exclude object overhead. The
snapshot adds its deterministic 32-byte prefix to the slab. Byte gates
cover 25 light exchanges per side and one bulk and storage observation
per publication shared by its five queries. All pinned bytes matched.

At side 1024 a single custodian needs 40 MiB of bulk payload in addition
to its light traffic. Keeping three concurrent snapshots costs 120 MiB
plus 96 prefix bytes and metadata. The full pin is linear and LC still
requires full replay at maturity. These measurements provide no basis
for claiming an end-to-end speed-up or public network availability.

## Implementation and evidence

The [contract addendum](../docs/contracts/CONTRACT_DataAvailability_v0.1.md)
adds an opt-in MC01 custodian around the existing LC verifier. Supply an
independently initialized FullCheckpoint. Use the returned LC request,
light request and bulk request with lc.serve, Publication.light and
Publication.bulk. Pass the three byte replies to Window.answer in that
order. A pending watcher calls fetch(tip), validates the offer against
its parent, and passes the enclosed child header and snapshot to
FullCheckpoint.dispute. Process Window.post before each Window.close.
Legacy LC accepts no MC wire and keeps its existing policy.

The custodian checks every requested path, authenticates the repeated
slab, rebuilds the owner commitment and retains the snapshot before LC
can enqueue. Valid bytes alone do not establish a legal step. A watcher
can use the retained state to dispute an available but wrong transition.
For a valid block with an unsampled missing pair, the LC opening agreed,
the light sample agreed and an independent replay even matched the
proposal. Admission still failed, and six closes left genesis canonical.
With all primaries missing and backups available, the exact image was
retrievable up to the third close. The first two closes waited. The
third produced the expected flat block and sampled tip. A wrong but
fully available block and its descendant were discarded at maturity
without a watcher. A separate watcher removed an invalid suffix from
pinned bytes before the deadline while a correct prefix matured.

### D. Behavioural gates

The final selection passed 185 tests, 26 new (commands 033 and 034).
One legacy plan test was deselected to leave frozen registrations
untouched. This selection covers MC, LC, EM spot checks, EM cones,
LatticeEM and core ledger tests. It is a targeted regression run.
The baseline and each mutation ran in a fresh interpreter. Every
scored mutation compiled and produced a pytest assertion failure
(exit 1) on its selected case. No mutation was installed on disk.

| Edit | Scored command | Behaviour changed |
|---:|---:|---|
| 1 | 014 | Trust raw slab without verifying custody |
| 2 | 035 | Ignore surviving backup |
| 3 | 016 | Admit without light evidence |
| 4 | 017 | Permit a second answer |
| 5 | 018 | Accept requests for a different offer |
| 6 | 019 | Spend slot only after decoding |
| 7 | 020 | Ignore the light path root |
| 8 | 021 | Ignore LC state root on a valid codeword |
| 9 | 022 | Ignore the re-encoded root |
| 10 | 023 | Keep the image of a failed sample |
| 11 | 024 | Retain images after rejection at maturity |
| 12 | 025 | Remove only the last image on suffix rollback |
| 13 | 026 | Acknowledge an answer with no active request |
| 14 | 027 | Silently continue after loss of custody |
| 15 | 028 | Omit physical leaf position |
| 16 | 036 | Force every deadline to width one |

The original selection and MC-only tests passed in 009 and 013.
In 015, edit 2 caused an empty response. Reading its first byte by
index raised IndexError. That run does not count. The test now compares
a one-byte slice to the expected backup selector, so empty input fails
by assertion. After rerunning the baseline we reran both edits using
that test (2 and 16). The original diff and failure are included. No
measurement, protocol rule, prediction or gate changed.

### Reproduction

Base 142ec5ecf7f95e6d93726ffbcd29a4f570aa220b. The brief is at
df7f80e661592b1eb8e798a5d50daef9bdefaff4. Source was retrieved by
commit-pinned GitHub blob reads. Command 003 verified all 32 materialized
base files against Git object IDs. No clone or TLS exception was needed.
AGENTS, the Drive specs/changelog, LC contract, implementation, LC
measurements and the TU review were read. This is a relay handoff of
new files. No repository push, shared changelog edit, frozen plan
change or hardware activity. The paper cited in the contract was
checked on arXiv. All numeric results here come from this run.

Apply the eight complete files to the base. From repository root
with Python 3.11+, pytest and NumPy for legacy regression tests, run
the following in Bash. For a literal reproduction of the accounting
use the original stdout streams 004, 007 and 038 as the three JSONL
files. Cost reruns vary by machine and scheduling.

    export PYTHONPATH=src:. PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONHASHSEED=0
    sha256sum runs/2026-12-28_data_availability_REGISTRATION.md
    python3 -m experiments.data_availability owner > owner.jsonl
    python3 -m experiments.data_availability hide > hide.jsonl
    python3 -m experiments.data_availability cost > cost.jsonl
    python3 -m experiments.data_availability_audit owner.jsonl hide.jsonl cost.jsonl
    python3 -m pytest -q --color=no --tb=short -p no:cacheprovider tests/test_data_availability.py tests/test_sampled_challenge.py tests/test_em_spot.py tests/test_em_cone.py tests/test_lattice_em.py tests/test_ledger.py --deselect=tests/test_sampled_challenge.py::test_scoring_plan_and_pairing
    for n in {1..16}
    do
        python3 -m experiments.data_availability_mutants "$n"
    done

Run the audit even when the cost command signals a failed band. Check
each mutant for exit 1, diff and assertion. Each runner invocation
verifies the plan and emits all 21 forecast rows first. Each owner or
hide record contains the exact p, inclusive cutoffs, offer or JC header,
hit count and a SHA-256 transcript. In trial order append the 32-byte
nonce, sorted indices as u32 little endian, and a single hit byte.
Keys "s" and "d" mean side and reciprocal fraction. Cost vectors use
process CPU nanoseconds and message bytes. Size vectors are extra light
forward, extra light reverse, bulk forward, bulk reverse, coded storage,
tree digest storage and pinned snapshot. The accounting auditor rebuilds
the five genesis links without project imports, uses modular inverses
for fault membership, multiplies conditional miss probabilities, sums
90-digit binomial tails from opposite ends, replays all draws and checks
the recorded counts, transcript hashes, timing gates and size vectors.
This is an independent check of the recorded arithmetic and sampling.
The original proof checks and wall environment are not re-created by it.
