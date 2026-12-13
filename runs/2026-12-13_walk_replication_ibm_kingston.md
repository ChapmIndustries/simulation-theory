# Replication of the quantum-walk hardware test on a second device: IBM Kingston (Claude, 2026-12-13, 2:17 PM ET)

**Verdict: REPLICATED.** All five circuits (t = 3 to 7) pass the frozen pre-registration `hwalk-steps-grow-L-v2`
on a second IBM device, under the replication rule registered beforehand
(`runs/2026-12-13_walk_replication_registration.md`, commit `56141c9`, pushed 2026-12-12 9:10 PM ET; the note's
header says 9:15, the commit time is the record). The run rule needs t = 3 and at least three of t = 4 to 7.

Re-check with no quantum software and no account:
`PYTHONPATH=src python -c "from simtheory.quantum import record as R; print(R.verify_replication(R.load('runs/quantum/2026-12-13_ibm_kingston.jsonl')))"`
(prints `[]`).

## What was run

- Command: `python experiments/walk_hardware_run.py --backend ibm --replication`, at commit `56141c9` (clean tree,
  no code edited), from Chris's PC. Python 3.13.5, qiskit 2.6.3, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1.
- Device: **ibm_kingston** (156 qubits, Heron r2), picked by the registered rule with ibm_fez excluded. Pending
  jobs at submission: Kingston 0, Marrakesh 0 (a tie; the script takes the first in the service's list).
  Calibration stamped 2026-12-13 12:43 ET.
- One job, `dcfeu7dorb1c738v4o7g`: 5 walk circuits plus 10 readout circuits, 8,192 shots each, raw counts, no
  mitigation. Command started 19:16:30 UTC, results retrieved 19:17:26 UTC. It was the first and only submission;
  no job of any kind ran on the device beforehand and nothing was rerun.
- Chris approved the submission himself (decision card, 2:15 PM ET) because it spends his free-plan QPU time.

## Results, both devices side by side

S = TV(hw, quantum) - TV(hw, classical)/2; a circuit passes if the 99.5% bootstrap upper bound of S is below 0.
Fez columns are the first run (2026-12-12), Kingston the replication.

| t | 2q gates | TV to quantum (Fez / Kingston) | TV to classical (Fez / Kingston) | S (Fez / Kingston) | upper 99.5% (Fez / Kingston) | Kingston verdict |
|---|---|---|---|---|---|---|
| 3 | 19 | 0.029 / 0.071 | 0.230 / 0.226 | -0.086 / -0.042 | -0.070 / -0.025 | PASS |
| 4 | 45 | 0.061 / 0.079 | 0.363 / 0.368 | -0.121 / -0.105 | -0.102 / -0.089 | PASS |
| 5 | 71 | 0.091 / 0.149 | 0.389 / 0.355 | -0.104 / -0.028 | -0.089 / -0.011 | PASS |
| 6 | 97 | 0.089 / 0.106 | 0.370 / 0.353 | -0.096 / -0.070 | -0.077 / -0.052 | PASS |
| 7 | 123 | 0.113 / 0.130 | 0.425 / 0.413 | -0.099 / -0.077 | -0.078 / -0.055 | PASS |

Kingston details: physical qubits 69, 68, 67 (t = 3); 67, 68, 57, 66 (t = 4, 5); 143, 144, 142, 136 (t = 6);
142, 143, 144, 136 (t = 7). Depths 67, 160, 255, 354, 458. Readout: all-0 read correctly in 96.6 to 98.6% of
shots, all-1 in 92.3 to 97.5% (Fez: 98.9 to 99.0% and 95.1 to 96.6%).

## Reading it honestly

- **The pass is not specific to one chip or one calibration session.** Two devices, two days, one frozen rule,
  ten of ten circuits pass.
- **Kingston was noisier on every circuit**, and two margins are thin: t = 5 passes with a bound of -0.011 and
  t = 3 with -0.025, against -0.089 and -0.070 on Fez. A somewhat worse calibration would have failed t = 5; the
  run rule tolerates one such failure, t = 3 it does not. No claim about which device is better was registered,
  and one session each cannot support one.
- The t = 5 circuit is the outlier (0.149 from the quantum answer, worse than t = 6 and 7 with more gates). It
  shares its four qubits with t = 4, which did well, so the cause is not obvious from these counts. Unexplained.
- Still **distribution fidelity (level Q1)** on 3 to 4 qubits for trivially simulable circuits. No coherence
  witness, no advantage. Same processor family as the first run: a second chip, not a second technology.

## Disclosures

- The records came off Chris's PC as compressed text checked against SHA-256 (the PC has no GitHub sign-in):
  records file `b7e08f53...32a4`, 44,124 bytes, identical to the file written by the run. The calibration data
  (775,918 bytes of JSON, BLAKE2b `45b54452...` as recorded in every record) was re-gzipped here and came out
  byte-identical to the PC's file (`fb778922...9456`, 62,528 bytes). A copy of the commit stays on the PC
  (`4afb25a`, local branch `walk-replication-run-records`).
- After the registration and before the run, an automated review found that `verify_replication` accepted
  records with no device name or job id; the checker was tightened in commit `7a39891`. The registered
  `REPLICATION` dictionary and its hash (`1ebd2de2...`) are unchanged, and the run used the registered commit.
  The records pass the tightened checker.
- QPU time: the first run's job was charged 34 s; this job is the same size. The usage page was not read after
  this job, so the exact charge is not stated here.
- The API key was read from a local file into the process environment only. It is not in the repository, the
  records, the calibration file or any log.
