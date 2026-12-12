# Quantum blocks and the first hardware run, dry-run on IBM snapshots (Claude, 2026-12-12, 05:04 ET run)

Reproduce: `python experiments/walk_hardware_run.py --backend fake_fez` (and `fake_torino`), needs `.[hardware-plan]`.
Re-check any record file with no quantum software: `PYTHONPATH=src python -c "from simtheory.quantum import record as R; print(R.verify(R.load('runs/quantum/2026-12-12_fake_fez.jsonl')))"`.

## What was built

1. **`src/simtheory/quantum/record.py`: the quantum block.** One record per circuit: contract, frozen
   pre-registration and its hash, ticks, start, encoding, shots, backend (name, kind, job id, BLAKE2b of the full
   calibration file, its timestamp and retrieval time), the logical and transpiled circuits as OpenQASM 3 text with
   their hashes, two-qubit gate count, depth, physical qubits, raw counts, readout-calibration counts (all 0 and all
   1 on that circuit's own physical qubits), software versions and repository commit, the statistical result, the
   parent record's hash, and its own BLAKE2b-256 over canonical JSON. The full calibration file is stored beside
   the records (`*.calibration.json.gz`).
2. **Exactly reproducible verdicts.** Verification is statistical (Roadmap Phase 5), but the verdict is not left to
   floating point: every distance is an exact fraction (targets come from the integer walk contract), and the
   bootstrap draws from a counter-based SplitMix64 stream, so any machine recomputes the same bytes. `verify()`
   needs neither qiskit nor numpy and catches a changed count, a re-hashed record (the chain breaks), a changed
   pre-registration, record-level start/encoding/contract that differ from it, mixed backends or jobs within a run,
   malformed count tables, edited circuit text, readout calibration for the wrong qubits, a swapped calibration
   file, and a verdict that does not follow from the counts (tests/test_quantum_record.py, 19 tests).
3. **`experiments/walk_hardware_run.py`: one command for the hardware run.** `--backend ibm` with
   `QISKIT_IBM_TOKEN` in the environment (never written to disk) runs the same code path through SamplerV2; budget
   15 circuits (5 walk + 10 readout) x 8192 shots, about 1-2 QPU minutes, inside the 10-minute Open Plan.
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

**PREREG v2 (frozen, hash `e51d4ab64c614e32e30f8db9169f07ae8890800571368f5c67c37f9fe7ff6b7a`):** steps-grow
encoding, coin |L> start, t = 3, 4, 5, 6, 7, 8192 shots, same S and ratio 1/2, 1000 bootstrap resamples, seed
20261212 + t, one-sided bound at 99.5% (see coverage below); the run passes if t = 3 passes and at least 3 of
t = 4..7 pass; device IBM Heron r2 or newer; one job, failed jobs resubmitted unchanged, first completed job is the
result and is published whatever it shows; raw counts, no mitigation.
Why |L>: from the symmetric start the quantum and classical position histograms are identical up to t = 3 (TV 0),
while from |L> they already differ by 1/4 at t = 3 and by 15/32 at t = 7, so every circuit carries signal.

Committed dry-run records (`runs/quantum/2026-12-12_fake_fez.jsonl`, `..._fake_torino.jsonl`, kind
`fake-snapshot`, never to be read as hardware):

| backend | t | 2q gates | depth | TV(hw, q) | TV(hw, c) | S | upper 99.5% | |
|---|---|---|---|---|---|---|---|---|
| fake_fez | 3 | 19 | 65 | 0.026 | 0.245 | -0.096 | -0.079 | pass |
| fake_fez | 4 | 45 | 157 | 0.062 | 0.352 | -0.115 | -0.096 | pass |
| fake_fez | 5 | 71 | 252 | 0.096 | 0.349 | -0.079 | -0.062 | pass |
| fake_fez | 6 | 97 | 350 | 0.092 | 0.349 | -0.083 | -0.065 | pass |
| fake_fez | 7 | 123 | 451 | 0.136 | 0.398 | -0.063 | -0.041 | pass |
| fake_torino | 3 | 19 | 65 | 0.039 | 0.246 | -0.084 | -0.067 | pass |
| fake_torino | 4 | 48 | 164 | 0.099 | 0.350 | -0.076 | -0.059 | pass |
| fake_torino | 5 | 78 | 277 | 0.140 | 0.366 | -0.043 | -0.025 | pass |
| fake_torino | 6 | 108 | 390 | 0.138 | 0.353 | -0.039 | -0.022 | pass |
| fake_torino | 7 | 138 | 500 | 0.154 | 0.400 | -0.046 | -0.025 | pass |

**The test discriminates.** The same v2 design (checked at the earlier 95% bound, which is easier to pass) fails on three older Eagle snapshots: fake_sherbrooke passes t = 3 and
6 only, fake_brisbane t = 3 only, fake_kyiv t = 3 and 4. So a pass is not automatic; it says the device kept the
interference pattern through about 120 two-qubit gates.

## Outside review and what changed (ChatGPT, docs/reviews/REVIEW_QuantumBlocks_PR24_ChatGPT_2026-12-12.md)

ChatGPT scored quantum integration 8.0, "conditional approval", and found one P0 and four P1s. All are addressed:

- **P0, provenance:** records now carry the circuits themselves, the full calibration file (hashed), software
  versions, the repository commit, the job id and retrieval time. Internal consistency still cannot prove IBM ran
  the job; that rests on the job id (retrievable from IBM by anyone with access to the job) and on public anchors:
  the pre-registration hash above is committed in this public repository before any hardware time, and the final
  record hash of the hardware run will be committed the same way.
- **P1, verifier loopholes:** fixed (see the list above).
- **P1, readout layout:** each walk circuit now gets its own all-0/all-1 calibration on its own physical qubits.
- **P1, run-level significance:** per-circuit 1% budget, Bonferroni over 5 circuits, so the run-level claim holds
  at simultaneous 95%.
- **P1, bootstrap coverage:** measured, not assumed. `experiments/quantum_bootstrap_coverage.py` puts the true
  distribution exactly on the boundary S = 0 in four noise directions (toward classical, uniform, uniform on
  reachable values, readout-style bit flips) for every tick and counts wrong passes over 2,000 replications of
  8,192 shots. ChatGPT was right: the percentile bootstrap runs liberal. Worst false-pass rate by bound:

| bound | 95% | 99% | 99.5% (adopted) | 99.8% |
|---|---|---|---|---|
| worst false-pass rate over 20 boundary cases | 0.056 | 0.013 | 0.007 | 0.0045 |
| budget | 0.05 | 0.01 | 0.01 | 0.01 |

  At a nominal 99% bound up to 1.3% of boundary cases pass, over the 1% budget; at 99.5% the worst is 0.7%. The
  adopted bound is 99.5%. Both Heron dry runs still pass with margin (worst upper bound -0.022). This is
  empirical support, not a guarantee: 0.7% is 14 of 2,000 (Wilson 95% interval 0.42% to 1.17%), and four noise
  directions do not exhaust the composite null.
- **Second pass (ChatGPT, 8.8, "approved for hardware pilot"):** two P1s remained and are fixed: the runner now
  enforces the device rule itself (`--backend ibm` picks the least busy operational Heron r2+ device; a hand-picked
  device is refused), fails closed when the backend returns no calibration data, and reports INVALID with a
  non-zero exit if its own verification finds any problem; the coverage claim is worded as empirical (above).
- **P2s:** register-growth boundary tests added (t = 15, 16); Torino records recomputed in full in tests; retry and
  failed-job policy frozen in the pre-registration.

## Honest limits

- Snapshots are old calibrations with a Markovian noise model (no drift, crosstalk or leakage). A live Heron can do
  better or worse; the pre-registration is fixed either way, and a fail will be published as a fail.
- The hardware run is classically trivial (7 qubits at most); it tests the device and our record/verification
  pipeline, not quantum advantage. Prior work runs larger walks (Roadmap Phase 5 notes).
- Readout calibration is recorded but not used in the test (raw counts only); about 1-2.5% of shots flip on the
  snapshots.
- Still blocked on Chris's hands: an IBM Quantum account (free Open Plan).
