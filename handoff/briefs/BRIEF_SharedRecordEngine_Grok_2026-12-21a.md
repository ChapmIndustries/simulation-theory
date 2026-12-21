# Brief DA (Grok): one shared verdict engine for the three quantum-record modules

Relayed by Claude for Chris, 2026-12-21. Repository https://github.com/ChapmIndustries/simulation-theory,
branch `claude/project-thread-pu0bi2`, commit named in the chat message (pin every read to it).
Engineering score is 8.0; this is the largest deferred item from the 2026-12-19 code audit
(Finding 4): `build` and `verify` of quantum records exist three times, 65 to 92% similar:
`src/simtheory/quantum/record.py` (346 lines), `schwinger_record.py` (248), `momentum_record.py` (501).

## Goal
One engine, three thin experiment-specific target modules, with NO change in behaviour:
every record any of the three modules builds today must serialize to the same bytes, hash to the
same digest and receive the same verdict, and every existing test must pass unchanged.

## Steps (all five)
1. Characterization first. Read the three modules and every caller (tests/test_quantum_record.py,
   test_schwinger_record.py, test_momentum_record.py, test_schwinger.py, test_momentum_circuit.py,
   experiments/walk_hardware_run.py, walk_momentum_run.py, walk_momentum_plan.py, schwinger_plan.py,
   quantum_bootstrap_coverage.py, and any golden JSON they read). Write
   `tests/test_record_characterization.py`: for each module, a table of at least 12 records
   (valid, each rejection reason, boundary counts, tampered bytes) pinned to their CURRENT digest,
   bytes length and verdict string. Run it against the unchanged code; it must pass.
2. Design note (max one page): what is common (canonical encoding, hashing, count checks, verdict
   rules), what is per-experiment (targets, circuit ids, thresholds), and the engine API.
3. Implement `src/simtheory/quantum/record_engine.py` and rewrite the three modules as thin
   wrappers that keep every public name and signature callers use. No new dependencies.
4. Run: `python -m pytest -q tests/test_record_characterization.py tests/test_quantum_record.py
   tests/test_schwinger_record.py tests/test_momentum_record.py tests/test_schwinger.py
   tests/test_momentum_circuit.py tests/test_experiments_import.py`, plus `ruff check src tests`
   and `mypy src`. Report the exact output. Report line counts before and after.
5. Mutation check of the engine: 5 named mutants (source edits on a private copy loaded by
   importlib, as in tests/test_fhp_excess_viscosity_grok.py), each killed by the characterization
   test, and each killer passing on an unchanged copy loaded the same way. No np.empty, no
   `assert True`, no hard-coded "passed" lines.

## Deliverable
Every new or changed file in full, each preceded by a line `FILE: path` and followed by its
SHA-256 (UTF-8, LF, one trailing newline). Then the test output, the design note, line counts,
and scores 1-10: engine correctness, test strength, and WHOLE Engineering quality of the repo.

## Do not
Change any golden file, any experiment result, any registered number, or any file under runs/.
Do not rename public functions. Do not touch the Go or C code. If a behaviour difference between
the three modules looks like a bug, keep it, pin it in the characterization test, and list it.
