# IA | XB-9b helper extraction and offline WE-AB-2 regression tests

2026-12-27. Base 0d8b73636689591cdb4a0afcdff2a8f570508d6d.
Hash this new file before running the comparisons, tests or mutants.
All expected values are known from the brief, the frozen trials and
the HA low-memory registration. This checks software equivalence only.
No changes to ledger rules, science thresholds or hardware permissions.

## XB-9b

Use CPython 3.12, NumPy 2.3.5, PYTHONPATH=src:. and one BLAS and OpenMP
thread. Use separate, empty private xb9b_records directories on the base
and the candidate. Run the following scripts with python -B -u under
experiments/ on each checkout. Independent cases may run concurrently.

* walk_radiate9b_replay.py for 16 off, 16 on, 32 off and 32 on
* walk_radiate9b_capture.py once each for 16 and 32
* walk_radiate9b_metrics.py for 32 and 16, together or separately
* walk_radiate9b_replay.py report to reference.out after the four replays
* walk_radiate9b_controls.py to controls.out
* walk_radiate9b.py reference.out controls.out after the above

Require successful exits and empty stderr. Compare raw stdout byte for
byte, including the final LF. Require these three full SHA-256 values.

    reference 4888 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b
    controls  1040 53607ba933c2c0e6b268ac7538b30975f02515e12e0614c9cceb8b6f25ffd19d
    main      5375 cbdad9a872005dd3fd681fd36658358174079f785ba51e477660230bcc94f696

Compare the generated observation, detector and metric files and the
intermediate stdout across checkouts too. Use only the locally generated
cache within each checkout. Keep the separate XB-9 FAIL and XB-9b PASS.
Require unchanged registration digests, working experiment re-exports,
passing XB-9 and XB-9b tests, clean Ruff and mypy src on the candidate.

## WE-AB-2

Offline only. Require all 29 existing tests in tests/test_weab2_live.py
and three new independent checks to pass on unmodified quantum code.
Use Python 3.12 with qiskit 2.6.3, qiskit-aer 0.18.4,
qiskit-ibm-runtime 0.52.1 and numpy 2.3.5. In separate processes,
substitute one source change at import time only. Never write the
protected modules. Each single change must give pytest exit 1 with its
own assertion failing and the other two new tests passing.

* weab2_live.SCHEMA from "WE-AB-2/hardware/1" to "WE-AB-2/hardware/2"
* gauge_walk_hw2.SEED from 2026 to 2027
* gauge_walk_hw2.FORECAST first fake_fez count from 7728 to 7727

Keep diffs, failures and raw streams. A crash, skip or collection error
does not count as detection. Report discrepancies without revising gates.
