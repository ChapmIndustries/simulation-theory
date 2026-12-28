# VERIFY | Claude re-runs of MA-MD | 2026-12-28 12 PM ET run

All 33 delivered files (MA 7, MB 5, MC 8, MD 11, ME 2) matched their SHA-256 lines. Base 142ec5e; no delivered path was changed on the branch after that base, so the files were copied as delivered. Registrations hash as stated: MA f63bc864..., MB d08516d7..., MC 965b9bf0..., MD 62383398....
Environment: CPython venv from requirements/ci.lock, OPENBLAS/OMP/MKL threads 1, 4 cores.

| Item | Command | Result |
|---|---|---|
| MA XB-11b | `python3 -u -m experiments.stable_echo` | **PASS reproduced.** 212 stdout lines, exit 0, every line the same structure and every PASS/FAIL token identical to ChatGPT record 011; 101 lines differ only in trailing digits, worst relative difference 4.9e-13 on values above 1e-10 (BLAS rounding). Not byte-identical (ref 1f1c977b, ours b281a92c). |
| MB clean-room | `python -u -m experiments.walker_magnetized_plasma_cleanroom --workers 2` | **0 diffs reproduced.** All 10 scored terminal hashes (C0, C3, C5, O0, O1, S88, S84, S48, S44, P) equal reference = API = run-note table; 20 jobs complete, diffs=0. |
| MC detection | `python3 -u experiments/data_availability.py owner` | **Identical.** Every fixed-fraction owner row reproduced the same hit count (e.g. side 1024: 135, 455, 1324 of 2048) and bounds. Cost phase not re-run: the registered FAIL is a CPU timing gate and host timings differ. |
| MD XB-12 | `python3 experiments/walk_reaction.py all` | **Reproduced.** All six transcript digests (N16/N32 XB-9, N16/N32 joint, D20, D15) match the run note; primary FAIL, obstruction PASS, companion FAIL printed as registered. |
| Tests | pytest on the 8 new test files | 153 passed (10.9 s). tests/test_docs_match.py 8 passed (the ME integration citation was already on the branch). |
| Lint | ruff, mypy src | Two fixes: unused loop variable in tests/test_walker_magnetized_plasma_cleanroom.py:164, float cast in src/simtheory/stable_echo.py:75. |

## Grok TV survivors
Grok's four survivors on PR 127 are now killed by behavioural tests: rel() exact values (mutants rel*2, rel+1e-9: 1 failed), phasor drift on a settled tone (drift+0.1: 3 failed), and a spy test that one byte over MAX_FRAUD is refused before replay (MAX_FRAUD+1: 1 failed). Finding: phasor drift is also ~1e-14 for random rows of this length, so it checks projection arithmetic, not settling; noted in the test.

## Status
XB-11 stays FAIL; XB-11b PASS is a new registration. DataAvailability v0.1 is a registered FAIL on one of nine timing gates. XB-12 shows the unmodified walker cannot radiate from its own energy; next is XB-13 (brief NA).
