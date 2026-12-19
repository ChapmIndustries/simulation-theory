# Incremental state root | 2026-12-19

Base fb27203a4c87ee8b006de06be41454ae146766b3. Written before any
timing. Commit before default. Run tests first, then on one idle host
in one process run PYTHONPATH=src python experiments/incremental_root_bench.py
from the repository root. --quick (24 square, two pairs per condition)
checks plumbing only. Only default scores predictions.

## Untimed observations and inputs

For each condition independently reset NumPy default_rng(19), draw
integers(64, size=(256, 256), dtype=np.uint8), no obstacles. Dense
uses this directly. Sparse retains each draw with probability 0.01,
zeroing cells where rng.random(cells.shape) >= 0.01 (652 initially
nonzero, including no forced particles). For each of 16 consecutive
periodic fast.step ticks draw integers(2, size=cells.shape, dtype=np.uint8)
from that generator for ties. Count differing bytes before vs after.
NumPy 2.3.5, no timers or root calls. Counts out of 65536 per tick:

Dense (1032198/1048576 = 98.4381% overall)
64515 64565 64451 64506 64477 64494 64501 64499
64553 64551 64541 64526 64513 64531 64491 64484

Sparse (60642/1048576 = 5.7833% overall)
2612 3873 3879 3878 3884 3860 3870 3844
3869 3867 3848 3870 3874 3866 3873 3875

## Frozen predictions

Condition | Median paired full/update | Median paired combined/step - 1
--- | --- | ---
Dense | [0.60, 1.05] | [35, 175]
Sparse | [3.0, 8.0] | [5, 35]

The dense tree still hashes nearly every node and pays for indexing.
Sparse updates share upper ancestors but touch more than 6% of the tree.
The previous full build cost about 69 steps. Bounds are inclusive
predictive ranges. Score each separately. A miss fails that prediction.
Speed <= 1 means no acceleration even if inside the interval.

## Protocol

Run dense then sparse. Use perf_counter_ns. Warm each operation once
on tick zero with disposable trees for warm-ups. Maintain two independent
persistent trees, one per update path. Time step alone vs combined
(the same step plus update), then state_root_fast vs update alone on
the step output. Step and full first on even zero-based ticks, reverse
both pairs on odd ticks. Include stale-state validation, diff, all cache
maintenance and final wrapping in update. Exclude initialization, tie
generation, change counts, World construction and ledger checks.
Use identical starting bytes and ties within each tick. Advance once.
Check initial trees, warm-ups and all three post-step roots byte for
byte against ledger.state_root. Retain every pair in nanoseconds and
environment even on prediction misses. Any mismatch, surviving mutant
or incomplete run invalidates performance claims. Abort on mismatch
before publishing a report. No trimming or retries for scores.
