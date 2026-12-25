# WE-AB-1 local rehearsal on the Fez calibration snapshot

**Local PASS, 3 of 3 · DRAFT · 25 December 2026.** The two-path experiment
switched detectors. Opening just one path at zero flux gave a nearly equal
split. All five circuits ran in one local Aer batch with 8,192 shots each.
No IBM job, cloud dry run, account query or hardware result. QPU usage was
zero. A future job is estimated at 16.336 QPU seconds under the assumptions
in the [draft](2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md).

## What the simulator returned

D+ is bit 0. TV is the absolute difference between its observed frequency
and its exact probability. U is the 995th of 1,000 sorted bootstrap distances.
Each row requires B = max(TV,U) + 0.02 strictly below 0.10.

| Case | Exact weights (+,−)/D | D+ | D− | D+ frequency | TV | U | B | Result |
|---|---|---:|---:|---:|---:|---:|---:|---|
| X_0 | (4,0)/4 | 8087 | 105 | 0.987183 | 0.012817 | 0.016113 | 0.036113 | PASS |
| X_pi | (0,4)/4 | 114 | 8078 | 0.013916 | 0.013916 | 0.017334 | 0.037334 | PASS |
| single_0 | (4,4)/8 | 4055 | 4137 | 0.494995 | 0.005005 | 0.017822 | 0.037822 | PASS |

The signed contrast was **7973/8192 = 0.973267**. The one-arm control had
the largest guarded distance, 3873/102400. The readout checks returned
8094 zeros and 98 ones for all0, and 87 zeros and 8105 ones for all1.
They are shared diagnostics, counted once each. No correction was applied.
All gates acted on wire 0. Native depths including measurement were
8, 9, 11, 1 and 2. All two-qubit gate counts were zero.

The circuit compresses two occupied paths into a single qubit. Its Z gate
implements the prescribed π phase. This checks a detector fringe in a
simulated noise model. It cannot establish how a current device would
perform, demonstrate a spatial magnetic field or certify the origin of
counts. An operator can replace observations and recompute their scores
and hashes. The file audit checks internal consistency.

## First execution and provenance

Source archive at `6b8edc21069a8dce43251e01bc271424b273ec96`, the request's
pin containing brief WE. The brief's header refers to earlier base
`58210bb`. The archive had no .git directory, so software.repo_commit in
the local evidence is empty. No pre-existing repository file changed.
The full first noisy batch is preserved in
[the three linked records](quantum/2026-12-25_walk_gauge_fake_fez.jsonl).

The text draft SHA-256 was announced in the task conversation before
sampling. This is local ordering evidence, without an independent timestamp.
The first full CLI run started at 17:17:26 UTC on the execution host and
finished at 17:17:55 UTC. Python 3.12.16, NumPy 2.3.5, Qiskit 2.6.3,
Aer 0.18.4, IBM Runtime 0.52.1 and qiskit-qasm3-import 0.6.0 were installed.
The local calibration stamp was 2025-02-26 15:16:25−05:00. Simulation
seed 2026, compilation seed 11, bootstrap seeds 20261226 through 20261228.

| Item | Digest |
|---|---|
| Draft text SHA-256 before sampling | `9836e055e5d413c5982941536eb92ce6b4cc3a6b50f0af0120e9dba43518b239` |
| Delivered draft text SHA-256 | `0cfdd954cd9f0d265bb8025b942bfdbee24e80c9ce2c19cf37d3e83c8169d978` |
| Machine draft BLAKE2b-256 | `e2f30aa255762b823dd59c0ccf2a3534cc45f5f862d48e34a4769e30a98e175e` |
| Manifest BLAKE2b-256 | `c89dc49b31f562bb7e6e7105673305462c04650969e5d685ddedd53b8c2a72e4` |
| Final record BLAKE2b-256 | `ba8f321091299d2dcb6781ad4b602d686ba62164fcc0b3b68936fd5bf0efd749` |
| JSONL SHA-256 | `3aea4169d77d5703f6d23fb4af4960c025388609f975f3114a06a4dc51cc1e07` |
| First CLI SHA-256 | `3b5ff734c62f5fe290856dd8edb3877490ea19212ea16ab510853fe71bb6d385` |
| Core module SHA-256 | `e37bb4eaf2f997d8628cafca6a7f6d61772521de244186620978863446f0b25c` |

After sampling, the prose clarified that the tick-7 link is nonzero only
in the π case. The CLI gained an explicit comparison of the saved bytes'
decoded content with the in-memory batch before reporting, and tighter
argument typing. The core module, machine draft, circuits, shots, seeds,
decision and first records stayed unchanged. No data-dependent retuning.

## Replay

The first calibration sidecar decompressed byte for byte to the existing
[Fez snapshot](quantum/2026-12-12_fake_fez.calibration.json.gz). Reuse that
file for this text-only handoff. A fresh rehearsal writes its own companion
sidecar and refuses to overwrite either output.

    export PYTHONPATH=src OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
    python -O experiments/walk_gauge_hardware.py --check runs/quantum/2026-12-25_walk_gauge_fake_fez.jsonl --calibration runs/quantum/2026-12-12_fake_fez.calibration.json.gz
    python experiments/walk_gauge_hardware.py --backend fake_fez --out scratch/we-new.jsonl
    python experiments/walk_gauge_hardware.py --check scratch/we-new.jsonl
    python -m pytest -q -rs tests/test_gauge_walk_hw.py

A fresh process with assertions disabled reproduced the entire first report
from the records. Re-executing the final CLI with the same environment and
seeds reproduced the JSONL, stdout and decompressed calibration byte for
byte. Repeated seeded executions check reproducibility and add no independent
evidence. Another checkout can have a different source label and chain tip.

## Verification scope

The new suite tests all four phase exponents and both preparations against
the original nine-tick schedule. It checks complex amplitudes up to global
phase, probes Y at odd quarter-turns, and independently recomputes all
24,576,000 bootstrap draws by vectorized integer arithmetic. It deletes
native gates, substitutes constant preparation, swaps compiled circuit
texts, rewrites hashes and tests false device labels. Each case is forced
to fail in turn. Valid misses give FAIL and forged passes give INVALID.

With the hardware-plan packages installed, all 43 new tests passed.
With only the CI lock, 28 passed and 15 snapshot tests skipped because
Aer was absent. The following focused regression run passed 150 tests.
Two historical archive checks requiring Git history were deselected.

    python -m pytest -q -rs tests/test_quantum_walk_gauge.py tests/test_quantum_walk.py tests/test_lattice_em.py tests/test_walk_circuit.py tests/test_hardware.py tests/test_record_engine_grok_killers.py tests/test_record_mutations.py tests/test_record_characterization.py tests/test_docs_match.py -k 'not test_archived_files_are_retired_and_kept_in_the_snapshot'

The repo's hash-locked Ruff and mypy passed for src/tests/experiments lint
and all 58 src files respectively. In the simulator environment mypy 2.5.0
with NumPy 2.3.5 also passed on all three new Python files. Its whole-src
run flagged the unchanged indexing expression in fhp_closure.py at line
135. The CI versions (mypy 2.4.1, NumPy 2.4.6) passed without changing that
file. The focused checks cover the suites listed above.
