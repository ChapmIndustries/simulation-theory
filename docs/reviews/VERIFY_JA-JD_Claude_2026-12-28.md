# Claude re-runs of the JA-JD handoffs | 2026-12-28 12 AM ET

Container: Linux, Python 3.12, requirements/ci.lock venv, PYTHONHASHSEED=0, one BLAS thread. All 28 delivered files matched their SHA-256 lines.

| Item | Command | Result |
|---|---|---|
| JA XB-9e | `taskset -c 3 python -u -m experiments.walk_radiate9e --sequential` | stdout SHA-256 `2c1a7bcd...956c4`, identical to the handoff; `XB-9e FAIL misses=18`; stderr empty. (First attempt without taskset stopped at the runner's own one-CPU guard, as designed.) |
| JB second clean-room ledger | `python -u -m experiments.radiate_ledger_cleanroom2 --jobs 1` | All 43 lines after the header identical to the handoff's `--jobs 7` stdout (only the `jobs N` field in line 1 differs); `PASS JB`. |
| JC sampled verifier | `replica_runner --spot-trials --size 32/64 --trial-key <published>` | transcript SHA-256 `6a93ecd7...` (32) and `23b8ae3d...` (64), identical; all 12 detection rows inside their bands. Timing (the registered cost FAIL) not re-measured. |
| JD XB-10 | `python -m experiments.walk_slab` | stdout (45 lines) byte-identical to the handoff; `physics and controls PASS`. |
| Tests | 6 new test files | 64 passed; ruff clean; mypy clean after two annotations in `local_radiation.py`. |
