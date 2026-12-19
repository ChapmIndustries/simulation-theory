# Incremental exact state root: registered result | 2026-12-19

Registration: runs/2026-12-19_incremental_root_registration.md (ChatGPT, SHA-256
8fbcbc2e…03fb verified), pushed in commit 87e838b BEFORE the default run. Code
src/simtheory/incremental_root.py, tests tests/test_incremental_root.py (identity on 7 shapes over
32 ticks, every single-cell change, validation, two mutants each with an unchanged-copy control),
runner experiments/incremental_root_bench.py. All four files matched ChatGPT's SHA-256s.

Run: `PYTHONPATH=src python experiments/incremental_root_bench.py`, default mode, once, no retries.
Cloud container, 4 cores, idle (load 0.2), Python 3.13.18, NumPy 2.4.6. Raw pairs in
runs/incremental_root_default.json. Every root matched ledger.state_root byte for byte.

The untimed change counts reproduced the registration exactly (dense 1,032,198 and sparse
60,642 changed cells over 16 ticks), so the inputs are the registered ones.

| Condition | Prediction | Result | Score |
| --- | --- | --- | --- |
| Dense, full / update | [0.60, 1.05] | 0.959 (pairs 0.93 to 1.00) | PASS |
| Dense, extra step-equivalents | [35, 175] | 87.4 | PASS |
| Sparse, full / update | [3.0, 8.0] | 3.64 (pairs 3.40 to 5.81) | PASS |
| Sparse, extra step-equivalents | [5, 35] | 23.3 | PASS |

Medians: full fast rebuild about 39 ms in both conditions; incremental update 40.5 ms dense,
10.9 ms sparse; one physics step 0.46 ms.

## What it means

- On a dense gas (98.4% of cells change every tick) incremental hashing buys nothing: 0.96x,
  slightly slower than rebuilding. The registration said so in advance ("speed <= 1 means no
  acceleration even if inside the interval"). Keep the full fast rebuild for dense regions.
- On a sparse world (about 6% of cells change per tick) the update is 3.6x faster than a rebuild
  and the root costs about 23 physics steps instead of about 85. This is the case the project
  cares about for local rendering: most of a large lattice is vacuum, so committing state every
  tick is cheap where little happens.
- The update still scans every cell to find changes, so its cost floor is linear in the lattice.
  A contract that reports its own dirty set would remove that floor; not measured here.
- Not comparable with the 91 ms every-tick overhead of runs/2026-12-19_ledger_overhead.md (other
  code path and machine), as for the fast root note.
