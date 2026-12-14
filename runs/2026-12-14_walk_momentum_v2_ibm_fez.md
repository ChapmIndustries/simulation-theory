# Phase-sensitive witness, second registration, on IBM Fez: registered verdict PASS (one of two devices)

Date: 2026-12-14 (UTC). Registration `hwalk-momentum-L-v2`, hash
`c56d432034c3698bfcd063763ea537116b71f000e3d3c5590d57000706d6dd32`, frozen in commit 7d41af2 (00:26 UTC) before the
job. Registration note and dry runs: `runs/2026-12-14_walk_momentum_v2_registration.md`.

**Read this result together with the first one.** The first registration of the same test, `hwalk-momentum-L-v1`,
ran once on IBM Kingston on 2026-12-13 and its registered verdict is FAIL
(`runs/2026-12-13_walk_momentum_ibm_kingston.md`). This run is a second attempt, registered as one, on another
device with the same limits. The honest summary of the two is: **one of two devices passed.**

## The run

- One job, `dcfjinlorb1c738va6h0`, on **ibm_fez** (156 qubits, Heron r2), chosen by the registered rule: the
  least busy eligible device other than ibm_kingston at submission (pending jobs: Fez 0, Marrakesh 0; the rule
  takes the first of equals).
- Command: `python experiments/walk_momentum_run.py --backend ibm --out runs/quantum/2026-12-14_walk_momentum_v2_ibm.jsonl`
  at commit 2c61794 (clean tree), from Chris's PC, with his go-ahead. Started 00:33:19 UTC, finished 00:34:59 UTC
  (whole command, queue and checks included). Open plan.
- 20 circuits of 8192 shots: 5 walk circuits, 10 readout circuits, 5 phase-check circuits. Raw counts, no
  mitigation.
- It ran once. The first completed job is the result.
- Physical qubits: 24, 23, 22 at t = 2 and 3; 24, 23, 22, 16 at t = 4, 5 and 6. Readout on those qubits: the
  all-zeros circuit reads correctly in 97.7% to 98.1% of shots, all-ones in 94.5% to 96.6%.
- Files: `runs/quantum/2026-12-14_walk_momentum_v2_ibm.jsonl` (five chained records, final record hash
  `db033856...61bf12`; SHA-256 `22369a16...348307` with Unix line ends, `27b2aaa6...e97fc6` as written on the PC with
  Windows line ends) and `runs/quantum/2026-12-14_walk_momentum_v2_ibm.calibration.json.gz` (SHA-256
  `735eece3...5fb9e5`, byte-identical to the PC copy). Results retrieved 00:34:25 UTC.

## Result

| tick | two-qubit gates | contrast (lower bound) | above 1/2 | distance to prediction (upper bound) | limit | closeness | in verdict |
|---|---|---|---|---|---|---|---|
| 2 | 14 | 0.865 (0.826) | PASS | 0.043 (0.061) | 0.125 | PASS | yes |
| 3 | 21 | 0.922 (0.863) | PASS | 0.040 (0.057) | 0.125 | PASS | yes |
| 4 | 53 | 0.722 (0.643) | PASS | 0.069 (0.086) | 0.107 | PASS | yes |
| 5 | 79 | 0.641 (0.577) | PASS | 0.089 (0.108) | 0.104 | **fail** | no |
| 6 | 105 | 0.658 (0.611) | PASS | 0.121 (0.139) | 0.164 | PASS | no |

**Registered verdict: PASS.** Both tests pass at t = 2, 3 and 4, the verdict ticks. Tick 5 fails closeness (largest
resampled distance 0.108, limit 0.104); ticks 5 and 6 were registered as measured and published but outside the
verdict, in both registrations, before any hardware data existed. Tick 5 also failed closeness on Kingston.

Compared with Kingston on the verdict ticks, the distance to the prediction is 0.043, 0.040, 0.069 here against
0.123, 0.104, 0.078 there. The largest margin of safety is at t = 2 (upper bound 0.061 of 0.125 allowed), the
smallest at t = 4 (0.086 of 0.107).

## Phase check (registered diagnostic, not part of the verdict)

Plane wave of momentum 1 through the same Fourier transform, on each walk circuit's physical qubits. The ideal
outcome is certain.

| tick | register qubits | two-qubit gates | ideal outcome | shots with each momentum bit wrong | coin wrong |
|---|---|---|---|---|---|
| 2 | 2 | 2 | 7758 of 8192 (94.7%) | 191, 323 | 12 |
| 3 | 2 | 2 | 7710 of 8192 (94.1%) | 192, 374 | 12 |
| 4 | 3 | 12 | 7351 of 8192 (89.7%) | 484, 222, 452 | 8 |
| 5 | 3 | 12 | 7315 of 8192 (89.3%) | 519, 235, 495 | 10 |
| 6 | 3 | 12 | 7302 of 8192 (89.1%) | 506, 239, 508 | 11 |

Reading, with no threshold registered: the transform gives the right momentum in 89% to 95% of shots. That is 3 to
5 points below what the Fez snapshot noise model gave in the dry run (98.1%, 97.4%, 93.3%, 93.4%, 93.2%). No
single bit stands out by an order of magnitude; the most-wrong bit is wrong in 4% to 6% of shots. The check does
not contain the walk and says nothing about errors made there. There was no phase check on Kingston, so it cannot
be compared across the two devices.

## What this shows and what it does not

- On IBM Fez, at this calibration, the measured (momentum, coin) distribution at t = 2, 3, 4 is within the
  registered distance of the contract's exact prediction, and carries more than half of the predicted
  interference between positions. A device that erased the phases between positions would give contrast 0.
- It is one device and one calibration. The same registered test failed on Kingston the day before. The claim is
  "one of two devices", and the Kingston failure stands.
- It is 3 to 4 qubits and up to 53 two-qubit gates on the verdict ticks. It is not a claim of quantum advantage.
- The phase check is a diagnostic of the measuring transform. It did not enter the verdict and would not have
  changed it either way.

## Check it yourself (no account needed)

```
python - <<'PY'
import gzip
from simtheory.quantum import momentum_record as MR, record as R
recs = R.load("runs/quantum/2026-12-14_walk_momentum_v2_ibm.jsonl")
cal = gzip.open("runs/quantum/2026-12-14_walk_momentum_v2_ibm.calibration.json.gz").read()
print(MR.verify(recs, MR.PREREG_V2, calibration=cal), MR.run_verdict(recs))
PY
```

It prints `[] True`: every number in the tables follows from the stored raw counts under the frozen registration.
The checker cannot prove that a device produced the counts; the job id above can be looked up in the IBM account.
