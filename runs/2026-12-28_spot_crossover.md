# KC | Where sampled EM verification crosses 10×

**Registered FAIL.** The forecast required all 16 ratios within a factor
of two. Eleven met that test. All four ratios at side 64 and k=4 at side
128 were smaller than half their forecast. The other gates passed. At
k=16 the first tested side meeting 10× was **64**, as predicted. The
measured gains were 9.18×, 81.54×, 133.86× and 271.85× in ascending side
order. These figures compare sampled verification with full replay. They
include the difference in work and in what the two decisions establish.

[Registration](2026-12-28_spot_crossover_REGISTRATION.md) SHA-256
`ea327543396e89471cd2d87c43f3c1cca8fa3d435a7db5aa916f77244daa7c3a`.
Base `f8d30727eb78858c7890cf6c59139f738e202e5b`.
The pin was recorded before simulation, tests, detection repeats and
profiling. This result leaves JC's earlier cost FAIL intact.

## What changed

JC01 already sent one canonical multiproof for the union of the old
radius-two diamonds and one for exactly the k new outputs. That design
already had sublinear verification at fixed k. KC keeps its bytes and all
domain tags. It reads the owner slab in one bounded read and folds sorted
active indices left to right. A pair of adjacent active siblings contributes
one parent without reading a sibling. An orphan consumes exactly one
32-byte digest on the side determined by its low bit. The resulting parent
indices stay strictly increasing. This gives the same layer order as JC's
set-and-sort path plan while removing repeated dictionary construction and
sorting in recovery. Old and new roots are authenticated independently.
No assumption of equality across different ticks enters authentication.

The replica still chooses the nonce after checking the complete commitment.
The verifier checks the header link, rule, side, tick, challenge shape,
exact lengths and both roots before comparing all five integer fields.
The original EMCone evaluates the union once in two neighbour-only stages.
It uses at most 13k old owners, 5k donors, 3k magnetic updates and k outputs.
The sampler still uses 16-bit words. Side 256 is its maximum square, with
no reduction bias on any allowed power-of-two grid. The live cap is 64
except on side 16, where it remains 16. The original JC sweep stays 1..16.
The full RR01 transcript has a one-byte side field. Large full controls use
the actual Replica.decide and delta codec directly over framed loopback.
There is no large-side RR01 serialization or change to its existing schema.

## Paired results

One producer and two fresh child interpreters per side used IPv4 loopback
on Linux x86-64, CPython 3.12.16. Both children built their own genesis.
The sampled child retained tips and diagnostic openings, with no full grid
after setup. The full child retained the ordinary replica state. Each
height used one audited successor with nine verifications in shuffled
order. Every arm advanced once, with matching receipts at all 128 heights.
Both published height-32 root pairs matched. The two sampled implementations
drew independent fresh nonces. Pairing is by height. The separate same-proof
check below removes challenge variation for correctness only.

Each ratio is the median of 32 within-height elapsed ratios. KC/full is
the primary measure. Forecast limits are half and twice the point estimate,
inclusive. KC/JC measures the incremental verifier change on the same host.
Wins compare KC with full and JC at matched heights, respectively.

| Side | k | Forecast | KC/full | Gain | Band | KC/JC | Wins/full | Wins/JC |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 1 | 0.0140 | 0.0138608 | 72.15× | PASS | 0.8239 | 32 | 23 |
| 32 | 4 | 0.0430 | 0.0335828 | 29.78× | PASS | 0.8462 | 32 | 28 |
| 32 | 16 | 0.1450 | 0.1089527 | 9.18× | PASS | 0.9298 | 32 | 24 |
| 32 | 64 | 0.4400 | 0.3623188 | 2.76× | PASS | 0.8669 | 24 | 22 |
| 64 | 1 | 0.0039 | 0.0017572 | 569.08× | FAIL | 0.8154 | 32 | 21 |
| 64 | 4 | 0.0120 | 0.0038565 | 259.30× | FAIL | 0.8365 | 32 | 26 |
| 64 | 16 | 0.0410 | 0.0122641 | 81.54× | FAIL | 0.8590 | 32 | 27 |
| 64 | 64 | 0.1400 | 0.0392589 | 25.47× | FAIL | 0.8591 | 32 | 29 |
| 128 | 1 | 0.0011 | 0.0005892 | 1697.26× | PASS | 0.8239 | 32 | 24 |
| 128 | 4 | 0.0033 | 0.0014265 | 701.01× | FAIL | 0.7713 | 32 | 25 |
| 128 | 16 | 0.0115 | 0.0074706 | 133.86× | PASS | 0.8742 | 32 | 20 |
| 128 | 64 | 0.0400 | 0.0386282 | 25.89× | PASS | 0.8706 | 32 | 22 |
| 256 | 1 | 0.0003 | 0.0003997 | 2502.12× | PASS | 0.7658 | 32 | 27 |
| 256 | 4 | 0.0009 | 0.0010616 | 941.93× | PASS | 0.7764 | 32 | 28 |
| 256 | 16 | 0.0032 | 0.0036785 | 271.85× | PASS | 0.7812 | 32 | 27 |
| 256 | 64 | 0.0110 | 0.0133292 | 75.02× | PASS | 0.8462 | 32 | 30 |

All 16 paired median ratios were below one. The optimized arm beat JC
at k=16 by 7.0%, 14.1%, 12.6% and 21.9% on the registered metric, meeting
the three-side requirement on four sides. At 32² and k=64, eight individual
heights still cost at least as much as full. No samples were dropped.

### Clocks and sensitivity

Verifier medians below are milliseconds. The final two columns divide
sums of KC and full times, separately for each clock. Decision windows
exclude sockets, producer work, genesis and diagnostics. Sampled time
includes header validation, entropy, selection, challenge framing, proof
handling, replay, decision and reply framing. Full time covers the complete
decision, including restoration and comparison of the compressed delta.

| Side | k | Full-wall | JC-wall | KC-wall | Full-CPU | JC-CPU | KC-CPU | Σwall-ratio | ΣCPU-ratio |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 1 | 22.303 | 0.377 | 0.309 | 11.268 | 0.376 | 0.308 | 0.0119890 | 0.0258117 |
| 32 | 4 | 22.303 | 0.891 | 0.763 | 11.268 | 0.888 | 0.762 | 0.0391883 | 0.0644584 |
| 32 | 16 | 22.303 | 2.495 | 2.300 | 11.268 | 2.495 | 2.302 | 0.0839926 | 0.1813621 |
| 32 | 64 | 22.303 | 11.362 | 10.552 | 11.268 | 6.921 | 6.460 | 0.3897956 | 0.5254570 |
| 64 | 1 | 117.017 | 0.243 | 0.218 | 53.826 | 0.244 | 0.217 | 0.0015258 | 0.0034172 |
| 64 | 4 | 117.017 | 0.585 | 0.464 | 53.826 | 0.585 | 0.463 | 0.0035712 | 0.0080130 |
| 64 | 16 | 117.017 | 1.671 | 1.441 | 53.826 | 1.672 | 1.441 | 0.0105719 | 0.0237654 |
| 64 | 64 | 117.017 | 8.737 | 4.593 | 53.826 | 5.141 | 4.537 | 0.0443644 | 0.0732021 |
| 128 | 1 | 437.646 | 0.316 | 0.254 | 195.677 | 0.315 | 0.253 | 0.0007693 | 0.0016848 |
| 128 | 4 | 437.646 | 0.812 | 0.592 | 195.677 | 0.812 | 0.591 | 0.0046516 | 0.0064343 |
| 128 | 16 | 437.646 | 2.138 | 3.316 | 195.677 | 2.013 | 3.318 | 0.0185985 | 0.0218523 |
| 128 | 64 | 437.646 | 14.685 | 17.335 | 195.677 | 8.440 | 10.842 | 0.0535873 | 0.0591654 |
| 256 | 1 | 847.687 | 0.444 | 0.346 | 760.870 | 0.444 | 0.345 | 0.0004461 | 0.0005451 |
| 256 | 4 | 847.687 | 1.172 | 0.913 | 760.870 | 1.173 | 0.914 | 0.0011180 | 0.0013668 |
| 256 | 16 | 847.687 | 4.056 | 3.141 | 760.870 | 4.059 | 3.143 | 0.0039394 | 0.0041874 |
| 256 | 64 | 847.687 | 13.410 | 11.537 | 760.870 | 13.397 | 11.380 | 0.0130548 | 0.0146542 |

Wall and CPU times diverged, especially for full replay on the first
three sides. Scheduling and host load were uncontrolled. The measurements
do not establish the cause. At 32², k=16, the elapsed totals ratio was
0.0840, while the registered paired median was 0.1090, on different sides
of the threshold. At 128² and k=16, KC won 20/32 paired comparisons even
though its standalone median was 3.316 ms against JC's 2.138 ms and its
elapsed total was 1.204× JC. A median of ratios can differ from a ratio
of medians. The first paired result stands. The speedup is host-specific.

## JC01 profile

Mean process CPU microseconds over 32 decisions per row. The reference
was the pinned original module with only its side and k allowances widened.
A separate instrumented copy replayed each JC proof after the last sampled
reply, using the actual challenge-window CPU and separate phase clocks.
Full preceded the final sampled reply on each side. There was no diagnostic
work inside the nine timed decisions at any height.

Parsing includes geometric planning, layer traversal, reads and unpacking.
Hashing includes leaf and pair comprehensions plus root verification.
Cone spans checkpoint setup through local comparison. Overhead includes
header checks, entropy, selection, challenge and decision framing. This
last bucket includes k-dependent selection, so it is a residual cost
that can grow with the sample. Diagnostic clocks add work and need
not sum to the independent timing medians.

| Side | k | Parse-µs | Hash-µs | Cone-µs | Overhead-µs |
|---:|---:|---:|---:|---:|---:|
| 32 | 1 | 146.68 | 118.87 | 94.93 | 65.84 |
| 32 | 4 | 273.15 | 305.70 | 243.89 | 70.01 |
| 32 | 16 | 608.90 | 905.13 | 893.37 | 85.50 |
| 32 | 64 | 1385.91 | 2288.60 | 2977.78 | 131.05 |
| 64 | 1 | 90.92 | 77.90 | 54.87 | 41.94 |
| 64 | 4 | 221.19 | 226.73 | 154.58 | 47.19 |
| 64 | 16 | 465.71 | 668.68 | 493.85 | 58.98 |
| 64 | 64 | 1198.72 | 2054.59 | 1823.20 | 72.12 |
| 128 | 1 | 160.17 | 136.52 | 87.72 | 64.67 |
| 128 | 4 | 367.48 | 443.13 | 243.88 | 84.80 |
| 128 | 16 | 1099.17 | 1543.79 | 1202.60 | 73.80 |
| 128 | 64 | 3411.01 | 5102.96 | 3742.40 | 97.22 |
| 256 | 1 | 203.37 | 163.22 | 99.83 | 66.74 |
| 256 | 4 | 425.07 | 501.55 | 287.86 | 72.76 |
| 256 | 16 | 1252.96 | 1766.26 | 980.43 | 89.55 |
| 256 | 64 | 3971.32 | 6220.48 | 3722.96 | 121.70 |

At side 256, raising k from 1 to 64 increased mean parse, hash,
cone and overhead times by approximately 19.5×, 38.1×, 37.3× and 1.8×.
At k=16, moving from side 32 to 256 increased them by 2.06×, 1.95×,
1.10× and 1.05× while area grew 64×. The intermediate rows show timing
variation. In particular, component times at 64² fell below those at 32².
Counts give a cleaner view of the dependence on depth.

### Structural cross-check, supplementary and untimed

For each old or new opened set let a_l be the number of distinct indices
shifted right by l bits, through the top at L=log2(N), N=side². One proof
contributes a_0 owners, sum over l<L of (2a_(l+1)−a_l) siblings and
sum over l<=L of a_l hashes plus its wrapper. Raw proof size is 40 bytes
per owner and 32 per sibling. Both proofs together use O(k log N) hash
and parsing work with O(k) local physics at fixed depth in time. This
excludes the one-time local genesis and the producer's O(N) snapshot.

After the registered measurement, I regenerated all 1,024 recorded
challenges from their nonces on the same audited trajectory. Every JC and
KC proof matched byte for byte, both verifiers accepted the same evidence,
all 128 original and cached trees agreed, and every predicted byte count
matched the recorded frame size. No extra timing observations enter the
verdict. Below are means for the original JC draws, including two root
wrappers in the hash count and excluding header and sampler hashes.

| Side | k | Owners | Siblings | Hashes | Raw-proof-B |
|---:|---:|---:|---:|---:|---:|
| 32 | 1 | 14 | 39.156 | 67.156 | 1813 |
| 32 | 4 | 54.812 | 118.469 | 228.094 | 5983.5 |
| 32 | 16 | 207.125 | 294.531 | 708.781 | 17710 |
| 32 | 64 | 650.031 | 446.375 | 1746.438 | 40285.25 |
| 64 | 1 | 14 | 48.5 | 76.5 | 2112 |
| 64 | 4 | 55.688 | 161.844 | 273.219 | 7406.5 |
| 64 | 16 | 219.969 | 480.938 | 920.875 | 24188.75 |
| 64 | 64 | 825.469 | 1160.25 | 2811.188 | 70146.75 |
| 128 | 1 | 14 | 54.906 | 82.906 | 2317 |
| 128 | 4 | 56 | 197.156 | 309.156 | 8549 |
| 128 | 16 | 222.875 | 657.625 | 1103.375 | 29959 |
| 128 | 64 | 878.594 | 1965.25 | 3722.438 | 98031.75 |
| 256 | 1 | 14 | 64.344 | 92.344 | 2619 |
| 256 | 4 | 56 | 234.312 | 346.312 | 9738 |
| 256 | 16 | 223.75 | 820.625 | 1268.125 | 35210 |
| 256 | 64 | 890.031 | 2718.594 | 4498.656 | 122596.25 |

## Producer and transport

At k=16, increasing area 64-fold took the JC mean from 207.125 to
223.75 decoded owners and from 708.781 to 1,268.125 authentication hashes.
Those are increases of 8% and 79%, respectively. The count changes follow
from less overlap and deeper paths.

The local cache follows the earlier incremental-root idea. Its layout is
specific to EM's five signed int64 fields and position-bound JC01 hashes.
The older byte-grid root has different domains. A full validated packing
and exact byte comparison derive the dirty set without trusting an external
list. A new snapshot copies references and recomputes only changed leaves
and distinct ancestors. An unchanged grid still gets a new tick wrapper.
A disposable fork can reuse the clean tree at the same height. The producer
retains the old snapshot until it has served the challenge. It still runs
the complete audited state transition and performs a linear scan and
potentially linear copying. The optimization saves hashing work. Overall producer
cost remains linear in grid area.

All 128 incremental builds matched fresh owners, every level and root.
Order alternated with height. Times below are standalone wall medians
in ms and the median paired incremental/fresh ratio. Changed and rehashed
are medians. The last column counts all leaf and pair hashes relative to
the 32 full builds, excluding tick wrappers. Dense heights remain included.

| Side | Advance | Delta | Fresh | Cached | Ratio | Changed | Rehashed | Hash-share |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 | 25.136 | 0.619 | 7.933 | 5.391 | 0.6251 | 185.5 | 462 | 24.89% |
| 64 | 59.822 | 5.175 | 27.116 | 9.641 | 0.3990 | 185.5 | 496 | 11.25% |
| 128 | 363.240 | 8.565 | 111.435 | 28.740 | 0.3021 | 185.5 | 530 | 7.59% |
| 256 | 831.091 | 43.813 | 253.467 | 83.222 | 0.3321 | 185.5 | 564 | 6.61% |

Exchange medians run from framing the ready commitment or full proposal
through receiving the reply. They include waits and, for samples, proof
service. They exclude advance, tree build and full proposal preparation.
Serve includes challenge checking, resampling and framed proof construction.
Forward bytes are means with application framing. Replies including challenges
used 74 bytes sampled and 45 full. No setup or telemetry traffic is counted.

| Side | Arm | Exchange-ms | Serve-ms | Forward-B |
|---:|---:|---:|---:|---:|
| 32 | full | 25.652 | — | 1293.2 |
| 32 | 1 | 0.976 | 0.133 | 1906.0 |
| 32 | 4 | 1.433 | 0.261 | 6180.8 |
| 32 | 16 | 3.348 | 0.536 | 17843.0 |
| 32 | 64 | 19.985 | 1.228 | 39791.5 |
| 64 | full | 125.865 | — | 1970.7 |
| 64 | 1 | 0.539 | 0.115 | 2186.0 |
| 64 | 4 | 0.892 | 0.228 | 7468.0 |
| 64 | 16 | 2.609 | 0.608 | 24642.2 |
| 64 | 64 | 14.765 | 1.334 | 70269.8 |
| 128 | full | 445.636 | — | 4147.5 |
| 128 | 1 | 0.572 | 0.122 | 2449.0 |
| 128 | 4 | 1.315 | 0.245 | 8731.0 |
| 128 | 16 | 13.641 | 0.671 | 30325.2 |
| 128 | 64 | 25.981 | 2.707 | 98039.0 |
| 256 | full | 847.912 | — | 12785.2 |
| 256 | 1 | 0.660 | 0.175 | 2687.0 |
| 256 | 4 | 1.518 | 0.406 | 9680.0 |
| 256 | 16 | 4.509 | 1.133 | 35769.0 |
| 256 | 64 | 15.861 | 3.542 | 122265.2 |

On 256² at k=16 the median verifier cost was 3.14 ms, versus
847.69 ms full. The producer's median advance alone was 831.09 ms and
its incremental tree cost 83.22 ms. The forward payload grew to 35,769
bytes against roughly 12,785 for full. A verifier speedup does not imply
that same gain in end-to-end throughput. No remote-network claim follows.

## Detection replay and regression

Both disclosed trial keys reproduced all 6,000 precommitted corrupt
forks, 1,000 clean continuations, exact reply checks, flat roots, sampled
roots and transcript digests. The pointwise 99% bands were independently
recomputed by summing exact binomial terms. Each row is a repeat of
500 original proposals. This adds no independent observations.

| Side | m | k | Hits | Published | Band | Result |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 1 | 1 | 1 | 1 | 0–3 | PASS |
| 32 | 1 | 8 | 3 | 3 | 0–10 | PASS |
| 32 | 1 | 16 | 5 | 5 | 2–16 | PASS |
| 32 | 64 | 1 | 34 | 34 | 18–46 | PASS |
| 32 | 64 | 8 | 207 | 207 | 174–231 | PASS |
| 32 | 64 | 16 | 326 | 326 | 296–351 | PASS |
| 64 | 1 | 1 | 0 | 0 | 0–2 | PASS |
| 64 | 1 | 8 | 1 | 1 | 0–4 | PASS |
| 64 | 1 | 16 | 2 | 2 | 0–6 | PASS |
| 64 | 256 | 1 | 26 | 26 | 18–46 | PASS |
| 64 | 256 | 8 | 222 | 222 | 174–230 | PASS |
| 64 | 256 | 16 | 310 | 310 | 294–350 | PASS |

- Side 32 transcript SHA-256 `6a93ecd7f1597c774c784b7b019688f6cc9938b6b01a1b1b803f89cf28bb808f`
- Side 64 transcript SHA-256 `23b8ae3d13355cc18712b0dc75f2d5ae56eb6670abfdb99d86f9191f613c1186`

For m fixed corrupt outputs the hit probability remains
1 − C(N−m,k)/C(N,k). One bad owner at k=16 is caught with probability
1.5625% at side 32 and 0.0244140625% at side 256. A faster fixed-k check
therefore gives less coverage against a single error as the grid grows.
An accepted transition only attests to opened outputs given a valid parent.
A missed error can propagate. This experiment does not establish full
conservation, global availability, protection against retries, consensus or
equivalence of the sampled root and the flat ledger digest.

The targeted suite passed 227 tests. Independent codec, cache, maximum
side, duplicate index, tamper, hash count and paired scoring controls are
included. All 16 separately compiled source edits caused assertion failures
in tests that passed unmodified. The first mutation harness stopped after
the first assertion because it recognized only one pytest text format.
The harness was corrected to accept the explicit AssertionError prefix.
No test, implementation, gate or timing observation changed for that fix.
Both attempts are preserved in the handoff.

| Edit | Failing-test | Result |
|---:|---:|---:|
| ignore parent | `test_reject_bad_parent_or_tick` | KILLED |
| skip tick | `test_reject_bad_parent_or_tick` | KILLED |
| ignore law | `test_reject_bad_parent_or_tick` | KILLED |
| ignore nonce | `test_sample_all_sixteen_bits_and_bind_inputs` | KILLED |
| ignore header in draw | `test_sample_all_sixteen_bits_and_bind_inputs` | KILLED |
| halve population | `test_sample_all_sixteen_bits_and_bind_inputs` | KILLED |
| omit leaf position | `test_independent_codec_and_adjacent_pairing` | KILLED |
| unordered children | `test_independent_codec_and_adjacent_pairing` | KILLED |
| skip old root | `test_each_authenticated_region_and_exact_end` | KILLED |
| skip new root | `test_each_authenticated_region_and_exact_end` | KILLED |
| ignore tail | `test_each_authenticated_region_and_exact_end` | KILLED |
| allow duplicates | `test_canonical_challenges_and_limits` | KILLED |
| skip comparison | `test_replay_checks_each_owner_field` | KILLED |
| miss owner zero | `test_exact_dirty_paths_and_old_version` | KILLED |
| stale parents | `test_exact_dirty_paths_and_old_version` | KILLED |
| stale unchanged tick | `test_exact_dirty_paths_and_old_version` | KILLED |

## Reproduction

Preserve the original source before applying the complete replacement
files. From a Git checkout use the command below, or extract the same
file from the base archive to ../jc_original.py. The driver verifies the
exact bytes before loading either reference copy. NumPy is required by
some legacy regression tests. No quantum service is involved.

    git show f8d30727eb78858c7890cf6c59139f738e202e5b:src/simtheory/em_spot.py > ../jc_original.py
    export PYTHONPATH=src:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1
    sha256sum runs/2026-12-28_spot_crossover_REGISTRATION.md ../jc_original.py
    python -m experiments.replica_runner --spot-trials --size 32 --trial-key 880c3585ae0db27ffa5df06b2971b92bbde4bc119d4466908e49e1390de860f9
    python -m experiments.replica_runner --spot-trials --size 64 --trial-key 7ec1c57d624c4992828b5a8c2dfa341f42aa86423f44f33d23f09a9ce57c8197
    python -m experiments.spot_crossover --baseline ../jc_original.py
    python -m pytest -q tests/test_{spot_crossover,replica_spot,em_spot,replica_runner,em_ledger,em_cone,ledger,lattice_em,incremental_root,fast_root}.py
    python -m experiments.spot_mutants

The timing driver prints JSON lines. A positive arm is KC, negative is JC,
zero is full. Network arrays hold elapsed ns, forward B, reverse B, serve ns
and nonce hex. Timings start with wall and CPU ns. JC appends profile CPU
ns for parsing, hashing, cone and overhead. Per-height producer times are
ns. Each final root pair is flat then sampled. The timing flag covers the
timing comparison only. The registration also requires the independent
protocol, producer, detection and mutation checks above. Fresh timing runs
use new nonces and can yield different ratios.
