# First quantum-hardware run: pre-registered Hadamard walk on IBM Fez (Claude, 2026-12-12, 14:31 ET)

**Verdict: PASS.** All five circuits (t = 3 to 7) pass the frozen pre-registration `hwalk-steps-grow-L-v2`
(hash `e51d4ab6...7a`). The run rule needs t = 3 and at least three of t = 4 to 7; all five passed.

Reproduce the check with no quantum software and no account:
`PYTHONPATH=src python -c "from simtheory.quantum import record as R; print(R.verify(R.load('runs/quantum/2026-12-12_ibm_fez.jsonl')))"`
(prints `[]`). Add `calibration=gzip.open('runs/quantum/2026-12-12_ibm_fez.calibration.json.gz').read()` to also
check the calibration file against its recorded hash.

## What was run

- Command: `python experiments/walk_hardware_run.py --backend ibm`, unchanged, at repository commit `3163ed5`
  (clean tree). Python 3.13.5, qiskit 2.6.3, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1, Windows 11.
- Device: **ibm_fez** (156 qubits, Heron r2), picked by the pre-registered rule (least busy eligible Heron r2+
  device at submission: Fez 0 pending, Marrakesh 0, Kingston 3). Calibration stamped 2026-12-12 14:12 ET.
- One job, `dceq1vvamn1s73arur40`: 5 walk circuits plus 10 readout-calibration circuits, 8192 shots each, no error
  mitigation, raw counts only. Created 19:31:11 UTC, finished 19:31:51 UTC. It was the first and only submission
  of the walk job, so the "first completed job is the result" policy holds with nothing discarded.
- Plan: IBM Quantum Open (free). QPU time charged: 34 s for this job.

## Results

S = TV(hw, quantum) - TV(hw, classical)/2. A circuit passes if the 99.5% bootstrap upper bound of S is below 0.
TV is total variation distance from the exact distribution (0 = identical, 1 = disjoint).

| t | qubits | 2q gates | depth | TV to quantum | TV to classical | S | upper 99.5% | verdict |
|---|---|---|---|---|---|---|---|---|
| 3 | 24, 23, 22 | 19 | 68 | 0.029 | 0.230 | -0.086 | -0.070 | PASS |
| 4 | 23, 22, 24, 16 | 45 | 160 | 0.061 | 0.363 | -0.121 | -0.102 | PASS |
| 5 | 23, 22, 24, 16 | 71 | 259 | 0.091 | 0.389 | -0.104 | -0.089 | PASS |
| 6 | 23, 22, 24, 16 | 97 | 358 | 0.089 | 0.370 | -0.096 | -0.077 | PASS |
| 7 | 24, 23, 22, 16 | 123 | 458 | 0.113 | 0.425 | -0.099 | -0.078 | PASS |

Readout calibration on the same qubits: all-0 prepared and read correctly in 98.9 to 99.0% of shots, all-1 in
95.1 to 96.6% (one qubit accounts for most of the all-1 loss, about 2.6%).

### Against the dry run

The snapshot dry run (`runs/quantum/2026-12-12_fake_fez.jsonl`, Aer with an older Fez noise model, different
qubits) predicted upper bounds of -0.079, -0.096, -0.062, -0.066, -0.041. The hardware gave -0.070, -0.102, -0.089,
-0.077, -0.078: the same size at t = 3 and 4, and somewhat better than the model at t = 5 to 7. The distance to the
quantum answer still grows with depth (0.03 at 19 gates to 0.11 at 123 gates), as noise predicts.

## What this does and does not show

- It shows **distribution fidelity (level Q1)**: on 3 to 4 qubits and up to 123 two-qubit gates, a real device's
  output is much closer to the exact quantum-walk distribution than to the classical random walk, by a margin fixed
  before the run, and anyone can re-derive the verdict from the published counts.
- It does not show coherence beyond what the distribution needs (Q2 needs phase-sensitive tests), quantum
  advantage (these circuits are trivially simulable), or anything about physics beyond the walk contract.
- It is one job in one calibration session on one device. A repeat in a second session or on a second device
  would show the pass is not a lucky calibration; PREREG v2 does not require it.
  **Update 2026-12-13:** a registered replication on IBM Kingston passed 5 of 5
  (`runs/2026-12-13_walk_replication_ibm_kingston.md`).

## Disclosures

- Before the walk job, one connectivity check was run on ibm_fez: a 2-qubit Bell circuit, 100 shots, job
  `dceq1q597ukc738suen0` (counts 00: 57, 11: 39, 01: 3, 10: 1; 2 s charged). It is not part of the registered
  experiment and no walk circuit was run before the recorded job.
- A local `--quick` dry run on the fake_fez snapshot was done first to check the install; it used no QPU time.
- Open-plan usage for the 28-day window: 0 s before, 36 s after (2 s check + 34 s walk job), 564 of 600 s left.
- The API key was read from a local file into the process environment only. It is not in this repository, the
  records, the calibration file or any log.
- The Schwinger experiment was not run; its pre-registration is not frozen.
