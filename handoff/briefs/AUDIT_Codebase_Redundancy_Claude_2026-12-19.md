---
title: "Codebase audit: redundancy and obsolete logic"
subtitle: "simulation-theory, main at 244e749 (PR 81) · Claude (Opus 5.5) · 2026-12-19"
---

## The short answer

Nobody had done a whole-repository audit before this one. The result is mixed but fixable.

**The core is in good shape.** There is one reference ledger (`src/simtheory/ledger.py`) that every other part imports, one hash function, and one lattice-gas rule. Lint (ruff) and static type checks (mypy) pass with zero findings, CI demands 90% test coverage, and a dead-code scan found **no unused function anywhere in the package**: everything is exercised by a test or an experiment. The C, Go and JavaScript ledgers are deliberate independent re-implementations that cross-check the Python one, not accidental duplicates.

**The clutter is around the core, not in it.** Three things have piled up because agents add new versions next to old ones instead of replacing them:

1. **Rejected designs still live as code.** Four earlier quantum-chain designs and their helpers are still in the package, tested on every CI run, although the project has moved on to chain 5 plus the QRG6 registration layer.
2. **Records and working files live in the code tree.** 171 raw agent hand-off files sit in `handoff/`, including exact copies of live source files.
3. **Copy-paste between files.** The same helper is pasted into up to ten files, and ten experiment scripts import shared physics constants from another experiment script instead of from the package.

Removing or archiving these would take roughly **9,000 lines** out of the active tree (about a fifth of all code) without changing any result.

## Size of the codebase

| Area | Files | Lines | What it is |
|---|---|---|---|
| `src/simtheory` (package) | 39 modules | 12,367 | Ledger, contracts, Proof of Simulation, quantum blocks |
| `tests` | 87 | 16,836 | pytest suite |
| `experiments` | 73 | 18,672 | One script per published run |
| `impl` (C, Go) | 8 | 4,952 | Independent ledger and verifier implementations |
| `viewer` (JS + explorer page) | 9 | 2,022 | Browser explorer and its JS ledger |
| `handoff` | 171 | | Raw agent outputs and briefs |
| `runs`, `docs` | 122 + 82 | | Run reports, white paper, roadmap, reviews |

## Finding 1. Superseded quantum-block designs (highest value to clean)

The quantum block went through a chain of designs, each one written because a review broke the previous one:

`qblock` (v0.1) → `select2` + `chain2` (commit-then-reveal, biased) → `select3` + `chain3` (forced successor, backdatable) → `chain4` (witness receipts) → **`chain5` (beacon schedule, current)** → `registration` (v1) → **`registration6` + `registration6_hw` + `beacon` (current)**.

Only the bold modules are on the current path. `chain5` imports nothing from chains 2 to 4. Still in the package and still tested on every CI run:

| Superseded code | Lines |
|---|---|
| `qblock_chain2.py`, `qblock_chain3.py`, `qblock_chain4.py` | 1,409 |
| `qblock_select2.py`, `qblock_select3.py` | 151 |
| `qblock_registration.py` (replaced by `registration6`) | 284 |
| `qblock_audit.py` (experimental QB-06 auditor) | 111 |
| **Package total** | **1,955** |
| Their tests (14 files) and experiments (12 scripts) | ~5,500 |

The same layering shows in the docs: `docs/contracts` holds QuantumBlock v0.1, v0.5 and v0.6 side by side, and `docs/` holds QRG6 hardware v0.1 and v0.2.

These designs matter as evidence (each failure is a published result), but they do not need to be live code for that. A git tag keeps them exactly reproducible.

**Recommendation:** tag the current main (for example `archive/quantum-chains-2-4`), then move these modules, their tests, experiments and golden files into an `archive/` folder outside the package and outside CI, and point the run reports at the tag. Keep `qblock.py` (chain 5 builds on it) and the Go v0.1 verifier that checks it.

## Finding 2. Records and copies mixed into the code tree

- `handoff/` holds **171 files** of raw ChatGPT, Grok and Gemini outputs, briefs and round-by-round `.txt` code drafts. These are records of the relay, not code.
- Some are **exact copies of live code.** `handoff/raw/AD/qblock_registration6_hw.py` is byte-for-byte the same as `src/simtheory/quantum/qblock_registration6_hw.py`, and `handoff/raw/AD/qblock_hardware_run.py` and `test_qrg6_hw_provenance.py` duplicate their live versions. An agent that searches the repository for a function finds two copies and can edit the wrong one.
- `docs/reviews` holds 64 review transcripts; `docs/HISTORY.md` is a frozen 1.0.5 roadmap. These are fine as records, but they make `docs/` hard to scan.

**Recommendation:** move `handoff/` to the shared Drive (or a long-lived `archive` branch) and keep a one-page index; delete the code copies outright. Move `docs/reviews` and `HISTORY.md` under `docs/archive/`.

## Finding 3. Experiments used as a library

- Ten FHP physics scripts (`fhp_green_kubo`, `fhp_tail_box`, `fhp_staggered`, the viscosity scripts and others) import shared constants and helpers (`CVEC`, `SQ3`, `D`, `rng_for`, `s_field`, `run`) from another experiment, `experiments/fhp_sound_prereg.py`. Six Proof-of-Simulation scripts import from `experiments/pos_econ.py`; `ledger_overhead.py` imports from `tiebit_prf.py`. Changing one experiment can silently break ten others.
- Five experiment scripts share their name with a package module (`pos_econ`, `pos_adaptive`, `pos_predict`, `pos_serve`, `pos_settle` exist in both `experiments/` and `src/simtheory/`), which invites import mix-ups.
- 21 experiment scripts are referenced by no test and no CI step, only by run reports. They will stop working without anyone noticing.
- Iterated versions sit side by side: `qblock_steering`, `_v2`, `_v3`, `qblock_steer_v5`, `_v6`, `_v7`; `qblock_backdate_v3`, `_v4`; `qblock_abort_retry`, `_v3`.

**Recommendation:** move the shared FHP helpers into the package (for example `simtheory/fhp_observables.py`) and the shared PoS helpers into `simtheory/pos_econ.py` or a small helper module; rename the experiment scripts that clash (`run_pos_econ.py`); add one cheap CI test that imports every experiment script so broken ones show up; archive superseded `_vN` scripts with Finding 1.

## Finding 4. Copy-paste duplication

| What | Copies | Where |
|---|---|---|
| `make_record` / `record_for` (build a quantum-block record) | **10** | 3 golden writers, 3 test files, 4 steering scripts |
| `_pad_job`, `_unpad_job`, `Reject`, `CommitRec` | 3 to 4 | chains 2 to 5 (chain 2 and 3 are 62% identical line for line) |
| `build` and `verify` of quantum records | 3 (65 to 92% similar) | `record.py`, `schwinger_record.py`, `momentum_record.py` |
| BLAKE2b in Go | 3 | `impl/go/main.go`, `qblock/main.go`, `qblock5/main.go` (qblock5 says it copied main.go's) |
| FHP collide-and-stream in C | 2 | `experiments/c/fhp_modes.c` says its dynamics are "copied unchanged" from `fhp_kernel_bits.c` |
| `wilson`, `ci`, `spawn`, `totals`, `world`, `python_rows`, `_param_sets` | 2 to 3 each | experiments and tests |

There is **no `tests/conftest.py`**, which is the usual place for shared test fixtures; that is why test helpers get pasted.

**Recommendation:** add `tests/conftest.py` with one record factory and the shared worlds; give the three record modules one shared verdict engine with per-experiment targets; put BLAKE2b in one Go package the three Go programs import (independence matters between languages, not between Go programs written by the same agent); `#include` the bit kernel into `fhp_modes.c` the way `fhp_kernel_ledger.c` already includes `stledger.c`. Most of the chain duplication disappears with Finding 1.

## Finding 5. Smaller items

- **Three light-cone renderers** (`lightcone` pure Python, `fastcone` NumPy with checkpoints, `spacetime` memoised). Each has a stated purpose and they are tested equal bit for bit, so this is acceptable, but it is the place to look if the package needs slimming later.
- **Complexity hotspots.** 54 functions exceed ruff's complexity threshold and 119 take too many arguments; the largest is `check_attempts` in `qblock_registration6_hw.py`. Not urgent; worth a pass when those files are next touched.
- **Stale pull requests.** PR 49 (Schwinger v0.2) has been open since 2026-12-13. PRs 80 to 83 are stacked; 83 contains 80 to 82, so 80 to 82 can be closed when 83 merges.
- **Process cause.** `AGENTS.md` says not to rewrite another agent's merged work without a proposal, and the hand-off relay commits raw outputs. Together these push every agent to add a new file rather than replace an old one. A rule such as "a new version replaces the old module in the same PR; history lives in git tags and `docs/archive/`" would stop the pile from regrowing.

## Checks run

- ruff (project rules): **all checks passed**. mypy: clean in CI.
- vulture dead-code scan over `src`, `tests`, `experiments`, `impl`, `viewer`: **no unused function or class in the package**.
- AST comparison of every top-level function across all Python files: 64 identical function bodies found in more than one file (listed above by group).
- Full pytest suite with coverage, Python 3.13: **1,803 passed, 1 skipped, 0 failed**, 94% line coverage of the package, 19.5 minutes on this machine. The second-slowest test in the whole suite (94 seconds) belongs to the superseded chain 3.

## Proposed cleanup, in order

1. **Archive the superseded quantum chains** (Finding 1, plus the `_vN` experiments). About 7,500 lines out of the active tree, a faster CI, no result changed.
2. **Move `handoff/` out of the repository** and delete the duplicate code copies (Finding 2).
3. **Promote shared helpers into the package and add `tests/conftest.py`** (Findings 3 and 4).
4. Later, when those files are next touched: one shared record verdict engine, one Go BLAKE2b package, the C include, and the complexity hotspots.

Each step is a separate pull request that changes no published number; every removed file stays reachable through a git tag.
