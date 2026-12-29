# NC-A | DataAvailability v0.2 producer costs | 2026-12-28

Base 852717b4d4b0bf05739ad3aeabf5baddc81f8b31. Freeze this file by
SHA-256 before running tests, fixtures or predictions. Independent new
experiment. MC remains a registered FAIL. Its old timing threshold has
no role in these decisions.

## Design

Use one process, process_time_ns, standard library, in ascending sides
256, 512, 1024. Use replica_core.start("em", s), commit genesis, advance
one audited step and compute the ordinary JC child. Use that fixed
world for both arms. Exclude setup, test oracles, network, pin, serving
and replay. No other experiment scheduled concurrently. No warmup,
trimming, restarts for slow observations or post hoc threshold edits.
Keep all nine paired repeats at every side. Print raw nanoseconds.
Report implementation, platform and child commitment. Stop on errors.
A timing miss must still emit the other sides and signal failure.

First profile both constructions in stages. Then time both end to end.
In each series alternate old-first on even zero-based repeats with
new-first on odd ones. Release a finished publication outside its timer
before timing the other. Elapsed times include temporary destruction.
The profile splits the old snapshot generator into the equivalent list
of row strings to put clocks around the joins. It is a diagnostic
reconstruction. Use the actual original public call for the speed test.

* Pack. Produce all little-endian signed i64 row strings in grid order.
  Include the original 32-byte snapshot prefix construction on the
  old path. No flattening joins in this phase.
* Copy. Old joins rows, prepends prefix, strips prefix and doubles
  the slab. New joins two repetitions of the row references once.
  Include temporary release. Count logical destination payload bytes
  written in these operations only. Exclude row packing, metadata,
  reference arrays, allocator effects and copies inside hashing.
* Hash. Same MC01 physical leaf and inner hashing, creation of offer and
  wire encoding, including small validation/object overhead. Account
  for every interval from start through wire without overlap.
* Whole publication. Old Publication(child, snapshot(world)[32:]) vs
  direct row publication from that same committed local world, including
  offer.encode() in both. No reused row buffers or memoized digests.

## Gates, all required

1. All profile components strictly positive, summing exactly to each
   measured profile interval. At each side median hash time exceeds
   median pack time in the old arm. Destination bytes fall from
   5L+32 to 2L for L=40s². Each side's median paired new/old copy
   CPU ratio is at most 3/4.
2. End-to-end median of the nine paired new/old CPU ratios is at
   most 19/20 at 1024 and at most 11/10 at both smaller sides.
   The median over all 27 paired ratios must be below one. Compare as
   exact fractions. The expected gain comes from fewer large temporary
   strings. Unchanged hashing puts a floor on achievable time.
3. Every constructed coded payload equals two real copies of the
   reference slab and all levels and offer bytes match a reference
   publication. Independently recover each side once via all backups,
   check an eight-chunk light proof and pin back to the exact snapshot.
   No change of hash domains, proof format or custody rule.

Report medians and ratios even on FAIL. All new tests plus the NC-B
behavioural selection must pass. Hardware-dependent timings measure
this run only. They cannot diagnose the old machine retrospectively.
