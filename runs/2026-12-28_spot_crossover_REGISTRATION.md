# KC | One-tick EM verification crossover | 2026-12-28

Freeze this file by SHA-256 and pin the digest in the driver before running
fixtures, tests, profiles or timings. Base f8d30727eb78858c7890cf6c59139f738e202e5b.
Preserve the JC verdict. This is a new prospective comparison.

## Forecast and decision

Predict the following optimized verifier / full verifier elapsed time ratios.
Use the median of 32 within-height ratios in each cell. Divide nanoseconds
before rounding. Primary point forecasts use a multiplicative tolerance of
two in either direction, inclusive. Score every cell and require all 16.

    side       k=1      k=4     k=16     k=64
      32     .0140    .0430    .1450    .4400
      64     .0039    .0120    .0410    .1400
     128     .0011    .0033    .0115    .0400
     256     .0003    .0009    .0032    .0110

Predict that **64** is the first tested side at which k=16 costs at most
one tenth of full replay and stays that cheap on every larger tested side.
Specifically require ratio > .1 at 32 and <= .1 at 64, 128 and 256.
This is a discrete crossing, with no interpolation. Require all 16 ratios
below one. Require optimized k=16 to beat the original verifier by paired
median ratio < 1 on at least three sides. Also require the protocol,
producer-equivalence and JC repeat checks below and at least eight killed
soundness mutants. PASS iff all gates hold. A protocol or execution error
invalidates the run. Keep first observations, no exclusions, no rescoring.

Basis: JC's published matched control puts k=16 around .069 at side 64.
Expect less interpreter work in authentication, roughly linear scaling
with k except for setup and overlaps, slow increases in path depth and
fourfold full work on doubling side. Allow for different hosts. No timing
data from this checkout were used to choose the numbers.

## Experiment

Run from the repository root with PYTHONPATH=src:. in a quiet project
session. Use python -m experiments.spot_crossover --baseline PATH where
PATH is the unmodified base src/simtheory/em_spot.py (SHA-256
35a754e9939d6ec3dfeaaadad82f5009ee029f97f224347f44b6e8a93a1b0d4c).
Allow that code to use the expanded side and k constants only. Use the
same unchanged integer rule 2 recipe, audited EM advance and full
Replica.decide as experiments.replica_runner. No changes to the RR01
transcript. One tick per block. Run sides in ascending order, 32 consecutive
clean transitions each from local genesis. Send real commitments, challenges,
proofs and replies over IPv4 loopback to separate verifier processes for
full and sampled work. Keep no full state on the sampled replica after
genesis. On each height compare full once and each of JC and KC at k=1,4,16,64
on that transition. Shuffle these nine arms per height with a dedicated
Random(20261228) stream. Keep the seed public for ordering only. Each
sampled arm independently validates its committed header, then draws a fresh
private 32-byte nonce. No producer-selected challenges. Each must accept,
return the right tip and advance once. Validate genesis, heights and final
receipts. Cross-check both historical side-32 and side-64 height-32 roots.

Measure perf_counter_ns and process_time_ns. Include full decision with
delta reconstruction, and for sampling include header, entropy, selection,
challenge framing, proof parsing, authentication, cone, comparison and
reply framing. Exclude waiting, proof production, diagnostics, genesis and
teardown from verifier compute. Report elapsed totals ratios, CPU and
paired wins as diagnostics. Record wire bytes and exchange times. Compare
incremental and fresh producer trees every height including owners, levels
and root. Alternate build order. Report costs separately, including scan,
change count and rehash work. Producer still computes the full ledger.

Profile JC on the same proofs outside decision windows. Attribute footprint,
path planning, reads and unpacking to parsing, leaf/node layer construction
and root checks to hashing, checkpoint setup through local comparison to cone,
and remaining verifier work (including challenge and header hashes) to
overhead. Use coarse phase timestamps, no per-digest clock calls. Report all
16 breakdowns. These diagnostic measurements have no speed gate.

## Controls

Use both public --trial-key invocations from runs/2026-12-27_em_spot.md,
500 heights on each side, six disposable forks then one clean continuation
per height. Require exact hit vectors [1,3,5,34,207,326] and
[0,1,2,26,222,310], every exact pointwise 99% band, all replies consistent
with actual intersections, both published transcript hashes and both sets
of final roots. These are repeats, never fresh evidence. Run targeted tests
and source mutations. Each counted kill requires a passing original test
and an assertion failure on a compiling edit. A crash alone does not count.

Scope is sampled consistency conditional on a valid parent and binding
commitments. No claim about global validity, remote network latency,
security against retries, or equal detection power at fixed k as N grows.
