# Fast state root | 2026-12-19 UTC

Base 3afe7072c1d1c8354498afdc82a2a98202caa9f6. Freeze before quick
timing and commit before default. Run PYTHONPATH=src python
experiments/fast_root_bench.py on one idle host, one process.
Quick (24 square, two pairs) checks plumbing only.

Rebuild every level using reusable byte encodings and copies of empty
personalized BLAKE2b contexts. Promote odd tails. No incremental cache
or sparse-update claim. Expect modest gains because hash count stays fixed.

Default uses 16 consecutive post-step states on a periodic 256 square,
NumPy default_rng(19), uniform six-bit cells, no obstacles, independent
binary tie arrays prepared outside timing. Warm each operation once.
Alternate order within reference/fast and step/combined pairs, reference
and step first on even zero-based ticks. Use perf_counter_ns. Exclude
World construction. Combined includes fast.step and one fast output root.
Retain all pairs. Check both roots against the same post-step state.

Primary prediction: median paired reference/fast time in [1.15, 1.85].
Secondary: median paired (combined/step - 1) in [12, 150] extra step
times. Bounds inclusive, predictive ranges only. Each miss fails that
prediction. Primary <= 1 means no acceleration. Any byte mismatch,
mutant escaping detection or incomplete run invalidates performance
claims. Report raw times and environment even for prediction misses.
