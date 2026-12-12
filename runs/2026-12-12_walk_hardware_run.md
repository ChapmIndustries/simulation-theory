# Quantum blocks and the first hardware run, dry-run on IBM snapshots (Claude, 2026-12-12, 05:04 ET run)

Reproduce: `python experiments/walk_hardware_run.py --backend fake_fez` (and `fake_torino`), needs `.[hardware-plan]`.
Re-check any record file with no quantum software: `PYTHONPATH=src python -c "from simtheory.quantum import record as R; print(R.verify(R.load('runs/quantum/2026-12-12_fake_fez.jsonl')))"`.

## What was built

1. **`src/simtheory/quantum/record.py`: the quantum block.** One record per circuit: contract, frozen
   pre-registration and its hash, ticks, start, encoding, shots, backend (name, kind, job id, BLAKE2b of the
   calibration data and its timestamp), logical and transpiled circuit hashes (OpenQASM 3), two-qubit gate count,
   depth, physical qubits, raw counts, readout-calibration counts (all 0 and all 1 on the same physical qubits),
   the statistical result, the parent record's hash, and its own BLAKE2b-256 over canonical JSON.
2. **Exactly reproducible verdicts.** Verification is statistical (Roadmap Phase 5), but the verdict is not left to
   floating point: every distance is an exact fraction (targets come from the integer walk contract), and the
   bootstrap draws from a counter-based SplitMix64 stream, so any machine recomputes the same bytes. `verify()`
   needs neither qiskit nor numpy and catches a changed count, a re-hashed record (the chain breaks), a changed
   pre-registration and a verdict that does not follow from the counts (tests/test_quantum_record.py, 10 tests).
3. **`experiments/walk_hardware_run.py`: one command for the hardware run.** `--backend ibm_<name>` with
   `QISKIT_IBM_TOKEN` in the environment (never written to disk) runs the same code path through SamplerV2; budget
   7 circuits x 8192 shots, well inside the 10-minute Open Plan.
4. **`grow` option for the steps encoding** (`walk_circuit_steps(..., grow=True)`): before tick k, y <= k - 1, so
   no carry can pass bit bit_length(k) - 1 and the increment only needs those bits. Same unitary on reachable
   states (statevector-checked against the exact contract for 5 cases), and far fewer gates.

## The dry run changed the pre-registration (before any hardware time)

PREREG v1 (from runs/2026-12-12_walk_hardware_plan.md): steps encoding, symmetric start, t = 4..7, pass if the
bootstrap 95% upper bound of S = TV(hw, quantum) - TV(hw, classical)/2 is below 0. Run through the full record
pipeline on Aer with the snapshot noise models, **v1 fails on both Heron snapshots** (Fez: t = 4, 5 fail, upper
bounds +0.008, +0.001; Torino: all four fail). The earlier plan's "about twice as close to quantum" was borderline,
not a pass. That is exactly what a dry run is for.

Design study (bootstrap 200, 8192 shots; S upper bound, negative = pass):

| backend | design | 2q gates t=3..7 | worst upper bound | run |
|---|---|---|---|---|
| fake_fez | v1: sym, steps, t=4-7 | 105-183 | +0.008 | FAIL |
| fake_fez | sym, steps-grow, t=4-7 | 45-123 | -0.041 | PASS |
| fake_fez | L, steps, t=3-7 | 26-183 | -0.002 | PASS (barely) |
| fake_fez | **v2: L, steps-grow, t=3-7** | 19-123 | -0.050 | PASS |
| fake_torino | v1 | 120-210 | +0.079 | FAIL |
| fake_torino | sym, steps-grow | 48-138 | -0.019 | PASS |
| fake_torino | L, steps | 26-210 | +0.050 | FAIL |
| fake_torino | **v2** | 19-138 | -0.028 | PASS |

**PREREG v2 (frozen, hash `8b42fb04860bf3a6695c3ffaa4cc79a040f71f4dca48c2d8c5603dc6f4d594ba`):** steps-grow
encoding, coin |L> start, t = 3, 4, 5, 6, 7, 8192 shots, same S and ratio 1/2, 1000 bootstrap resamples, seed
20261212 + t; the run passes if t = 3 passes and at least 3 of t = 4..7 pass; device IBM Heron r2 or newer.
Why |L>: from the symmetric start the quantum and classical position histograms are identical up to t = 3 (TV 0),
while from |L> they already differ by 1/4 at t = 3 and by 15/32 at t = 7, so every circuit carries signal.

Committed dry-run records (`runs/quantum/2026-12-12_fake_fez.jsonl`, `..._fake_torino.jsonl`, kind
`fake-snapshot`, never to be read as hardware):

| backend | t | 2q gates | depth | TV(hw, q) | TV(hw, c) | S | upper 95% | |
|---|---|---|---|---|---|---|---|---|
| fake_fez | 3 | 19 | 65 | 0.026 | 0.245 | -0.096 | -0.085 | pass |
| fake_fez | 4 | 45 | 157 | 0.062 | 0.352 | -0.115 | -0.103 | pass |
| fake_fez | 5 | 71 | 252 | 0.096 | 0.349 | -0.079 | -0.067 | pass |
| fake_fez | 6 | 97 | 350 | 0.092 | 0.349 | -0.083 | -0.071 | pass |
| fake_fez | 7 | 123 | 451 | 0.136 | 0.398 | -0.063 | -0.050 | pass |
| fake_torino | 3 | 19 | 65 | 0.039 | 0.246 | -0.084 | -0.073 | pass |
| fake_torino | 4 | 48 | 164 | 0.099 | 0.350 | -0.076 | -0.065 | pass |
| fake_torino | 5 | 78 | 277 | 0.140 | 0.366 | -0.043 | -0.030 | pass |
| fake_torino | 6 | 108 | 390 | 0.138 | 0.353 | -0.039 | -0.028 | pass |
| fake_torino | 7 | 138 | 500 | 0.154 | 0.400 | -0.046 | -0.033 | pass |

**The test discriminates.** The same v2 run on three older Eagle snapshots fails: fake_sherbrooke passes t = 3 and
6 only, fake_brisbane t = 3 only, fake_kyiv t = 3 and 4. So a pass is not automatic; it says the device kept the
interference pattern through about 120 two-qubit gates.

## Honest limits

- Snapshots are old calibrations with a Markovian noise model (no drift, crosstalk or leakage). A live Heron can do
  better or worse; the pre-registration is fixed either way, and a fail will be published as a fail.
- The hardware run is classically trivial (7 qubits at most); it tests the device and our record/verification
  pipeline, not quantum advantage. Prior work runs larger walks (Roadmap Phase 5 notes).
- Readout calibration is recorded but not used in the test (raw counts only); about 1-2.5% of shots flip on the
  snapshots.
- Still blocked on Chris's hands: an IBM Quantum account (free Open Plan).
