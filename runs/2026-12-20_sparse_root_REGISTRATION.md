# Sparse-index state root | FROZEN | 2026-12-20 8:15 PM ET | base 85bec32

v1 was the draft (`runs/2026-12-20_sparse_root_REGISTRATION_DRAFT.md`).
Grok (brief CA, chat 8184307a) said FREEZE WITH THESE EDITS: the three
sentence rewrites below, applied word for word. No timing had been run.
Code under test: experiments/sparse_root_bench.py and
src/simtheory/incremental_root.py as at the commit that adds this file.
Require the existing root, dirty-set and docs checks, sparse properties
and mutation controls first. From the repository root on one idle host,
one process, run PYTHONPATH=src python experiments/sparse_root_bench.py --registered
once. --smoke (24 square, two ticks, two repeats) is unscored.

## Frozen predictions

Let A be sparse-index step plus root and B frozen v1 scan step plus root.
Sum nanoseconds over 16 ticks per path per replay. Predict sparse median
of the 12 paired B/A ratios in [1.01, 1.15] inclusive and dense slowdown
at most 5%. Shared hashing dominates, so the potential gain is small.
Full pass requires both faster (median A < median B and rank-10 of A-B < 0)
and in_range (median B/A in [1.01, 1.15]), plus gate 5.

## Protocol

Replay dirty_set_bench dense then sparse. Reset NumPy default_rng(19)
per world. Draw integers(64, size=(256, 256), dtype=np.uint8), no walls.
For sparse only zero cells where rng.random(cells.shape) >= 0.01.
Draw integers(2, size=cells.shape, dtype=np.uint8) each periodic tick.
Freeze inputs and fast.step outputs. Require both full changed-count
traces from runs/incremental_root_default.json (1032198 and 60642 total).

Warm once on tick zero with disposable trees. For each of 12 paired
replays build one independent tree per path and reuse across all ticks.
A is timed first when (zero-based tick + zero-based replay) % 2 == 0; B first otherwise.
Use perf_counter_ns per call. Include step_dirty, mask to int64 indices,
validation and update_indices for A, ordinary stream and v1 update with
stale check and scan for B. Include cache maintenance and wrapping.
A trusts completeness and continuity. Its step and index extraction
still touch the grid. Exclude setup, draws, oracles, controls, checks
of results and logging. Retain all pairs and environment even on losses.

## All gates required

1. Both states equal fast.step and mask and indices match the exact
   row-major byte diff on 384/384 pairs.
2. Both roots equal ledger.state_root byte for byte on 768/768 updates.
   Also require all initial and warm checks.
3. On tick zero per world require correct intact and wrong omitted roots
   on fresh A trees after removing the first reported index (2/2 each).
4. Sparse median A < median B and the 10th-smallest (one-based) of the 12
   sorted (A - B) totals < 0 ns (interval_ns[1] < 0).
   Also require the predicted sparse median ratio range for a full pass.
5. Dense median A <= 1.05 times median B and rank 10 of 20A-21B <= 0.

Report sorted ranks 3 and 10 (one-based) for paired differences and
dense margin contrasts. These nominal 96.14% median intervals assume
independent continuous repeats. Host noise may correlate them.
Abort on first input or correctness error. Incomplete runs cannot pass.
Publish failures. No trimming or retries. Limit conclusions to these
trajectories and host. Keep scanning if any gate fails.
