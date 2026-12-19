# Brief AM (ChatGPT): incremental exact state root, registered before it is run

COMMIT: fb27203a4c87ee8b006de06be41454ae146766b3 (branch claude/project-thread-ehxgan). Raw files at https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/fb27203a4c87ee8b006de06be41454ae146766b3/<path>.

Context: your fast full-rebuild root (src/simtheory/fast_root.py) passed both registered predictions: 1.79x faster than ledger.state_root (interval 1.15-1.85) and still 68.8 physics-step equivalents per tick at 256x256 (runs/2026-12-19_fast_state_root.md, runs/fast_root_default.json). The remaining cost is that every tick rehashes all 65,536 leaves. Next lever: keep the tree between ticks and rehash only the leaves whose cell byte changed, plus their ancestors.

Deliver COMPLETE files, each preceded by "FILE: path" in its own fenced block, then SHA-256 per file:
1. runs/2026-12-19_incremental_root_registration.md: written BEFORE any timing you do. Measure first (without timing) the fraction of cells that change per tick in the benchmark's state (uniform six-bit cells, default_rng(19), 256 square) and say so; then register numeric intervals for (a) median speed of incremental update vs fast full rebuild and (b) extra physics-step equivalents per tick, with the same pairing, warm-up, alternation and invalidation rules as the fast-root registration. Include a second condition with a sparse state (density you choose, stated) where few cells change.
2. src/simtheory/incremental_root.py: a class holding all tree levels (odd tails promoted exactly as ledger.state_root does), update(old_cells, new_cells) -> root, byte-identical to ledger.state_root after every update. No incremental claim without the identity check.
3. tests/test_incremental_root.py: identity against ledger.state_root over many ticks of fast.step for shapes (1,1), (5,3), (7,7), (24,24), (256,256), odd widths, all-change and no-change ticks, and mutant tests (skip an ancestor, wrong odd-tail rule) that must fail, each with an unchanged-copy control.
4. experiments/incremental_root_bench.py: --quick and default modes; writes runs/incremental_root_{mode}.json with all raw pairs; refuses to report if any root mismatches.

Acceptance: tests pass, ruff and mypy --strict clean. Claude will push the registration first and only then run the default benchmark. Do not change ledger.py or fast_root.py.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it.
