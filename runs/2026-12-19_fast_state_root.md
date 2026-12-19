# Fast state root: registered result (2026-12-19)

Registration: `runs/2026-12-19_fast_state_root_registration.md`, written by ChatGPT and pushed in commit e40512d BEFORE the default run.
Code: `src/simtheory/fast_root.py` (ChatGPT), tests `tests/test_fast_root.py`, benchmark `experiments/fast_root_bench.py`.
Run by Claude in the cloud container (4 cores, Python 3.13.18, one process), default mode, about 2.6 s wall time.
Raw data: `runs/fast_root_default.json` (all 16 pairs, nanoseconds); quick plumbing check `runs/fast_root_quick.json`.

## What was tested

`state_root_fast` rebuilds the same Merkle tree as `ledger.state_root` (same leaves, same node rule, odd tail promoted) but reuses byte encodings and copies pre-personalised BLAKE2b contexts. The hash count is unchanged; only Python overhead is removed. Every one of the 16 roots was checked byte for byte against the reference on the same post-step state, and the tests check 1x1 to 256x256 grids, transposes, strided views and refusals.

## Result against the registered predictions

| Prediction | Registered interval | Measured (median of 16 pairs) | Verdict |
|---|---|---|---|
| Primary: reference time / fast time | 1.15 to 1.85 | 1.79 (pairs ranged 1.74 to 1.85) | PASS, near the top of the interval |
| Secondary: extra step-equivalents of the root, (combined / step) - 1 | 12 to 150 | 68.8 | PASS |

Medians at 256 x 256: reference root 67.1 ms, fast root 38.0 ms, one fast physics step 0.54 ms. No root mismatch.

## What it means

The exact ledger commitment now costs about 38 ms per tick at 256 x 256 instead of about 67 ms, with identical bytes. It is still about 69 physics steps' worth of work per tick, because a full rebuild hashes all 65,536 leaves every tick. The next lever is not more Python tuning but an incremental tree that rehashes only changed cells (not claimed or measured here), or a compiled hash loop.

## Caveats

Python 3.13 in a shared cloud container, not an idle dedicated host as the registration asked; the pair-to-pair spread (1.74 to 1.85) is small. One run of 16 pairs. The earlier ledger-overhead measurement (`runs/2026-12-19_ledger_overhead.md`) timed the reference root inside a different loop, so its 91 ms and today's 67 ms are not directly comparable.
