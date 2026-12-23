# schwinger-n4-v1 on IBM hardware | REGISTERED VERDICT: FAIL (16 of 17) | 2026-12-23

Registration `schwinger-n4-v1` (frozen 2026-12-13 in commit 531df19, PR 49; BLAKE2b
12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb, verified before submission).
Run once from Chris's PC ("Mothership") at PR 49's head 7dd032a (the runner script schwinger_run.py
lives on that branch), after Chris typed "yes" in the work-run thread at 10:12 AM ET. Free Open plan.

## Launch record
- Job dcluafu3bgfs73dsjv50 on **ibm_kingston** (the registered rule picks the least busy eligible device:
  ibm_fez had 11 pending jobs, ibm_kingston 0). 18 circuits, 16,384 shots each, one attempt, no resubmission.
- Created 15:14:07Z, running 15:14:09Z, finished 15:15:38Z (10:14-10:15 AM ET). QPU time 80 s.
- qiskit 2.6.3, qiskit-ibm-runtime 0.52.1, qiskit-qasm3-import 0.6.0.
- Records: `runs/quantum/2026-12-23_schwinger_v1_ibm.jsonl` (+ `.jsonl.state.json`, `.calibration.json.gz`,
  `.run_output.log`, `.check_output.log`). Windows wrote CRLF line ends in the .jsonl and logs; converted to LF
  for the repo (as for the 2026-12-13 runs). Original hashes from the PC: jsonl 940b70dd...4f25, state
  fe3205e9...a10e, calibration 6fb04fe5...1a42, zip 8e439a64...f0ea; the LF jsonl is 581008a4...650e.
- Hardware audit `--check` (re-simulates 4 stored circuits per record, fails closed): **FAIL** on the PC, and
  reproduced here on the LF records at 7dd032a (same table, same verdict). Without qiskit-qasm3-import the audit
  says INVALID, as designed.

## Result

| Tick | 2q gates | kept | A: density error / limit | B: S / limit | C: TV to model / limit |
|---:|---:|---:|---|---|---|
| 2 | 22 | 14,390 | 0.0059 / 0.0373 PASS | not tested | 0.0197 / 0.0826 PASS |
| 3 | 38 | 14,319 | 0.0306 / 0.0373 PASS | -0.1029 / -0.0262 PASS | 0.0520 / 0.0825 PASS |
| 4 | 54 | 13,881 | **0.0401 / 0.0371 FAIL** | -0.1006 / -0.0266 PASS | 0.0720 / 0.0823 PASS |
| 5 | 70 | 13,454 | 0.0291 / 0.0369 PASS | -0.1250 / -0.0270 PASS | 0.0596 / 0.0820 PASS |
| 6 | 86 | 12,986 | 0.0028 / 0.0367 PASS | -0.1572 / -0.0275 PASS | 0.0531 / 0.0817 PASS |
| 7 | 102 | 12,690 | 0.0223 / 0.0365 PASS | -0.1109 / -0.0278 PASS | 0.0469 / 0.0815 PASS |

All 17 tests must pass; 16 did. At tick 4 the charge-0 particle density was 0.237 against the exact 0.197
(raw 0.268); the error 0.0401 exceeds the confidence-adjusted margin 0.0371 (1/20 minus a Hoeffding term).
Discarded (charge-violating) shots rose from 12% to 23%, under the 50% cap.

## What it means
- **Registered verdict FAIL.** The id `schwinger-n4-v1` is closed: never rerun, never edited. Any retry is a new
  registration with a new id, citing this failure, and must not loosen a margin.
- What passed, honestly stated: the field test B (the device is distinguishably closer to the model with the
  electric field than to the field-free one) passed at all five ticks, and the whole-distribution test C passed at
  all six, with TV at most 0.072 of 0.082. The miss is one density test, by 0.003. This does not show that the
  hardware "tracks the field" in any stronger sense than those registered tests.
- Snapshot dry runs (fake_fez, fake_torino) had passed 17/17 with thin margins and warned a real device may fail.
  Kingston was also the device that failed the momentum witness on 2026-12-13 (Fez passed it).
- One run, one device, one calibration, unmitigated.
