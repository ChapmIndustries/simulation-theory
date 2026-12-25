# Replay of the schwinger-n4-noise-v1 control in a fresh container (2026-12-24, 8 PM ET)

Grok's review RC asked for a pinned re-run that matches the stored counts. Claude ran the frozen commit again in a new cloud container with the pinned stack (Python 3.13.18, qiskit 2.6.3, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1):

    git worktree add ../rerun e14f770 && cd ../rerun
    PYTHONPATH=src python experiments/schwinger_noise_run.py --out /tmp/rerun_out

Result: all 42 records (7 models x 6 circuits) are identical to `runs/quantum/schwinger-n4-noise-v1/` in raw counts, every result field, the transpiled-circuit hash and the readout counts. The printed table is the same (four snapshots and depolarizing 0.002, 0.004 pass 17/17; 0.008 fails 10/17). Only timestamps differ. This is a reproduction of a local simulation, not a hardware result.
