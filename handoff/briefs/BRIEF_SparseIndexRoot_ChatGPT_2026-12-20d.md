# Brief BW (ChatGPT): sparse-index incremental state root (Engineering 8 -> 9, Local rendering)

Context: the registered dirty-set test (runs/2026-12-20_dirty_set.md) passed
every correctness gate but the reported-cells path was NOT faster than scanning
(sparse 152.3 vs 151.3 ms per 16 ticks). Grok's profile (handoff/briefs/
REVIEW_PR87_Grok_2026-12-20.md) says the time goes to IncrementalRoot._apply and
_parents working on FULL-LENGTH Boolean masks and to full-level copies, not to
finding the changed cells. Goal: make the cost of an update grow with the number
of changed cells, not with the grid, while staying byte-identical.

Inputs (at commit COMMIT, raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/...):
src/simtheory/incremental_root.py, src/simtheory/ledger.py (state_root),
experiments/dirty_set_bench.py, tests/test_dirty_set.py,
tests/test_incremental_root*.py, runs/2026-12-20_dirty_set_REGISTRATION.md,
runs/2026-12-19_incremental_root_registration.md (format to copy).

Deliverables, each as `FILE: path` then one fenced block, with SHA-256 of each file:
1. src/simtheory/incremental_root.py: same public API (IncrementalRoot(cells),
   .root, .update(old, new)); add `update_indices(new_cells, changed)` taking a
   sorted int64 array of changed flat cell indices. Internally: per level, carry
   sorted unique parent indices (np.unique(idx >> 1) style), update only those
   nodes in place; no full-length masks, no full-level copies. Keep the scan
   path (update) as a thin wrapper that finds indices then calls update_indices.
2. experiments/sparse_root_bench.py: copies dirty_set_bench's registered sparse
   and dense trajectories and timing protocol, but builds each tree ONCE per
   repeat (warm tree) and compares (a) current main IncrementalRoot (import the
   old class from a frozen copy you place in experiments/_root_v1.py) vs (b) new
   update_indices fed the contract's reported indices. Same 12x16 shape, paired
   rank-3/rank-10 interval rule as the dirty-set registration.
3. tests/test_sparse_root.py: property test, 200 random grids (sparse and dense,
   several shapes incl. odd sizes and 1xN) where new root == ledger.state_root
   after every tick; empty change list; out-of-range / unsorted / duplicate
   indices raise ValueError; a mutant that drops the last parent index on one
   level must FAIL the property test (show it fails on the mutant and passes on
   an unchanged copy loaded the same way).
4. runs/2026-12-20_sparse_root_REGISTRATION_DRAFT.md: predictions written before
   any timing run: sparse median speedup interval and dense "no worse than 5%",
   pass/fail rules in the dirty-set style. Do NOT run the timed --registered
   mode; give only a --smoke run and the test output.

Acceptance: ruff clean, mypy src clean, all existing tests still pass
(tests/test_incremental_root*.py, tests/test_dirty_set.py, test_docs_match),
new tests pass; Claude checks SHA-256s, pushes the registration BEFORE timing.

Do not: change ledger.state_root or the root format; use threads or C; save to Drive.
