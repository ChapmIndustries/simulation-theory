# Dirty sets | 2026-12-20 | base 505f8be

Can the FHP-I step mark exactly the cells that change and reduce sparse
step-plus-root time? Push this registration before running once on an idle
host from the repository root in one process with
PYTHONPATH=src python experiments/dirty_set_bench.py --registered
Tests and --smoke (24 square, two ticks, two repeats) check plumbing only.

## Inputs and protocol

Replay experiments/incremental_root_bench.py default, dense then sparse.
Reset NumPy default_rng(19) separately for each world. Draw
integers(64, size=(256, 256), dtype=np.uint8), no obstacles. For sparse
only, zero entries where rng.random(cells.shape) >= 0.01. Each of 16
periodic ticks uses fresh integers(2, size=cells.shape, dtype=np.uint8)
from that generator. Require both count traces in runs/incremental_root_default.json
(dense total 1032198, sparse 60642). Freeze inputs and fast.step outputs.

Warm both paths once on tick zero with disposable trees per world.
Run 12 paired replays per world with fresh independent trees per replay.
Report first when zero-based tick plus replay index is even, scan first otherwise.
Time each call with perf_counter_ns. Both use the same collision table and
periodic shifts. Report folds arrivals into channel toggles, derives the
state and mask and applies it. Scan assembles the state and calls ordinary
IncrementalRoot.update. Include stale checks, snapshots, mask generation,
cache updates and wrapping. Exclude setup, draws, oracle work, controls,
verification and logging. Keep every pair, no trimming or retries.

## All four gates required

1. Both states equal fast.step and the reported Boolean mask equals the
   byte diff at every tick (384/384 pairs, zero missing or extra cells).
2. Both incremental roots equal ledger.state_root byte for byte (768/768).
   Require all initial and warm checks too.
3. On tick zero of each world clear the first true row-major mask entry
   on a fresh tree with the correct next state. Require 2/2 wrong roots
   and 2/2 correct roots with intact masks on separate fresh trees.
4. Sum each path's 16 times per sparse replay. Require median report
   total < median scan total AND the upper endpoint of the paired interval
   < 0 ns. Sort the 12 report-minus-scan totals and take ranks 3 and 10
   (one-based, nominal 96.14% median interval for independent continuous
   repeats). Shared host noise may correlate repeats. Dense is descriptive.

Abort on first correctness or input error. Incomplete runs cannot pass.
Keep timing losses. A pass supports these trajectories and host only.
Snapshots and mask processing still scale with area. No general speed,
consensus or asymptotic claim follows. On failure keep scanning and
publish the first error or timing loss. Timing failure alone says
nothing about correctness or whether other implementations can win.
