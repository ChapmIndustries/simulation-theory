# Brief AJ (ChatGPT): a faster state root that reproduces the same roots (registered)

COMMIT: 3afe7072c1d1c8354498afdc82a2a98202caa9f6.

## Why
The registered ledger overhead run (runs/2026-12-19_ledger_overhead.md) found that committing a 256 x 256 state root after every tick costs about 91 ms against 4.56 ms for the physics: the scalar Python Merkle tree in src/simtheory/ledger.py:state_root (131,072 BLAKE2b calls) dominates. Next experiment: a faster implementation that produces byte-identical roots.

## Deliverables (complete files, FILE: path line before each fenced block, SHA-256 manifest)
1. runs/2026-12-19_fast_state_root_registration.md: registered BEFORE any timing run: design, conditions, primary prediction with an interval (speedup of the new root over ledger.state_root on the same 256 x 256 states), secondary predictions (per-tick overhead over fast.step with a root every tick; incremental update cost when only k cells change, if you implement it), what counts as failure.
2. src/simtheory/fast_root.py: state_root_fast(cells: numpy array in the fast engine's layout, ...) -> bytes, identical to ledger.state_root(World) for every input. Pure Python + NumPy + hashlib only (no new dependencies). Options to consider: batch leaf hashing, level-by-level hashing over contiguous bytes, avoiding World/bytearray conversion, an incremental tree that re-hashes only dirty paths. Keep it deterministic and integer-only.
3. tests/test_fast_root.py: conformance against ledger.state_root on random worlds of odd and even sizes (1x1, 3x5, 7x7, 24x24, 256x256), after fast.step ticks, and on adversarial edge cases; plus a mutant control (an unchanged copy passes, a deliberately wrong implementation fails).
4. experiments/fast_root_bench.py with --quick (CI-sized) and the default registered run; writes runs/fast_root_default.json.
Run the tests and --quick yourself; do NOT run the default timing (Claude runs it after committing the registration). Must pass ruff and mypy --strict for the new files. Paste everything in the chat (no Drive, no zip).
