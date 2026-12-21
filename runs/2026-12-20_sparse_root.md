# Sparse-index state root: registered result | 2026-12-20

Registration: runs/2026-12-20_sparse_root_REGISTRATION.md, frozen 8:15 PM ET with Grok's three
sentence rewrites (brief CA: FREEZE WITH THESE EDITS; code correctness 9, test strength 8,
registration clarity 8) and pushed in commit b26e20f BEFORE the registered run. Code:
experiments/sparse_root_bench.py and `IncrementalRoot.update_indices` in
src/simtheory/incremental_root.py (ChatGPT, brief BW; SHA-256s verified on landing). Grok's
mutation tests are in tests/test_sparse_root_grok.py (7 mutants; one of Grok's was an
equivalent mutant whose kill depended on uninitialised memory and was replaced, see the file).

Run: `PYTHONPATH=src python experiments/sparse_root_bench.py --registered`, once, no retries,
27 s. Cloud container, 4 cores, idle (load 0.41 before start), Python 3.13.18, NumPy 2.4.6.
Raw pairs in runs/2026-12-20_sparse_root_registered.json. The v1 baseline was then experiments/_root_v1.py, a byte-identical copy of the root at 4df834e; after the run it was removed and the bench now reads that commit from git (docs/ARCHIVE.md). Inputs reproduced the registered
change counts (dense 1,032,198, sparse 60,642).

| Gate | Result | Score |
| --- | --- | --- |
| 1. States equal fast.step; mask and indices equal the byte diff | 384/384 pairs | PASS |
| 2. Both roots equal ledger.state_root | 768/768, plus initial and warm checks | PASS |
| 3. Omitted-index control on fresh trees | 2/2 wrong roots, 2/2 intact roots correct | PASS |
| 4. Sparse: median A < median B and 10th-smallest A-B < 0 | medians 166.8 vs 160.4 ms per 16 ticks; interval [+4.5, +6.9] ms; 11 of 12 pairs slower | FAIL |
| 4b. Predicted sparse median B/A in [1.01, 1.15] | 0.964 | FAIL |
| 5. Dense slowdown at most 5% | medians 697.6 vs 686.4 ms (B/A 0.985); 20A-21B ranks 3 and 10: [-569, -214] ms | PASS |

**Registered outcome: correctness PASS, speed FAIL.** The sparse-index root gives exactly the
same roots (and a single omitted index changes the root), but step plus root was about 3.6%
slower than the frozen v1 scan path in the sparse world, not 1-15% faster as predicted.

## What it means

- Third registered attempt to speed up the incremental root after the dirty-set (0.7% slower)
  result. Both said the same thing: once the root tree is warm, shared BLAKE2b hashing
  dominates step plus root, and bookkeeping changes move the total by a few percent either way.
- Exploratory, NOT registered (scratch timing of the parts in isolation, same seed, 7 repeats):
  step with dirty mask plus index extraction 6.5 ms vs plain stream 5.3 ms per 16 ticks;
  update_indices 123 ms vs v1 update 129 ms per 16 ticks. In isolation the root part was about
  5% faster, which the interleaved registered timing does not show. The cause of the
  difference (cache interaction between the interleaved paths, tree reuse) is not pinned down;
  do not read the isolated numbers as a result.
- Next step if this line continues: the hashing itself (batching leaf and node hashes in C),
  not the index bookkeeping. The registered conclusions are limited to these trajectories and
  this host.
