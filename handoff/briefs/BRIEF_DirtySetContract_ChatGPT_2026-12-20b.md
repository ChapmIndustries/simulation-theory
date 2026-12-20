# Brief BM (ChatGPT): contract-reported changed cells ("dirty sets") | 2026-12-20b

Roadmap v1.6 row 2026-12-27 ("changed cells"): on all 16 ticks of each dense and sparse run from the
December 19 incremental-root benchmark, the physics contract itself must list exactly the cells it changed
(the dirty set), every incremental state root must match the reference root, a deliberately omitted change
must be detected, and median sparse time INCLUDING the reporting must be lower than scanning for changes.

Inputs at COMMIT (raw.githubusercontent.com): experiments/incremental_root_bench.py and
runs/2026-12-19_incremental_root.md (+ its REGISTRATION and json), experiments/fast_root_bench.py,
src/simtheory/fast.py, src/simtheory/ledger.py, docs/SPEC_CORE_LEDGER.md, docs/ROADMAP.md (row above).

Deliverables (complete files, `FILE: path` line before each fenced block, SHA-256 each, say if with trailing LF):
1. runs/2026-12-20_dirty_set_REGISTRATION.md: question, exact inputs (reuse the December 19 dense and sparse
   worlds, seeds and tick counts), the four pass rules above as numbers (state the timing comparison, its
   repeat count and the interval rule), the omitted-change control, what a pass and a fail would and would not
   show. Under 60 lines.
2. experiments/dirty_set_bench.py: a mode of the step that returns (new_state, dirty_cells) where dirty cells
   come from the collide/stream computation itself (cells whose occupation byte changed), NOT from comparing
   old and new arrays; feed them to the existing incremental root; compare with scan-based dirty detection and
   the reference root every tick; a control that drops one changed cell from the reported set and must be
   caught by the root comparison; `--smoke` (tiny, seconds) and `--registered` modes; atomic JSON output to
   runs/2026-12-20_dirty_set_<mode>.json. No change to ledger rules or golden vectors.
3. tests/test_dirty_set.py: the reported set equals the scanned set on random worlds (dense and sparse, with
   and without obstacles), the omitted-change control is caught, and a mutant that reports an empty set is
   killed. Under 20 s.
Acceptance (Claude runs here): ruff, the tests, `--smoke`; registration pushed BEFORE `--registered` runs.
Do not run `--registered` yourself; do not edit other files; do not save to Drive.
