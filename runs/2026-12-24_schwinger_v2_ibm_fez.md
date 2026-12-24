# schwinger-n4-v2 on IBM hardware | REGISTERED VERDICT: FAIL (16 of 17) | 2026-12-24

Registration `schwinger-n4-v2` (frozen 2026-12-24 in status-only commit b4a3ba4, PR 104; BLAKE2b
e45a386b57857a19437794deab5428db894f5c2c273769b59ee014b7d6dcfbc2, verified on the PC before submission).
It is v1's model, circuits, shots, tests and margins on any eligible device except ibm_kingston. Nothing was
loosened after v1 failed. Run once from Chris's PC ("Mothership") at main 2de6ed7 (PR 104 merged), after Chris
typed "Merge 104 and yes" at 8:45 AM ET. Free Open plan.

## Launch record
- Job dcmi4me3bgfs73dtg670 on **ibm_fez**. The registered rule chose it from an eligible list of one
  ([ibm_fez, 0 pending]; ibm_kingston excluded). 18 circuits, 16,384 shots each, one attempt, no resubmission.
- qiskit 2.6.3, qiskit-ibm-runtime 0.52.1. The runner did not print QPU seconds (v1 used 80 s).
- The runner wrote every record to `<out>.partial` and then stopped: on Windows `os.fsync` on a read-only
  handle raises EBADF, so the rename to `.jsonl` never ran. The job and its counts were already saved. Nothing was
  re-run. The `.partial` is the complete record file; it is committed here as the `.jsonl` (CRLF converted to LF).
  The fsync now goes through a writable handle (PR 105, b971069).
- PC hashes: .jsonl.partial 27d5b33d...bfce2 (103,808 bytes), .calibration.json.gz 9ef2587e...1ac2a,
  .jsonl.state.json 859b034f...eb9fb. The LF .jsonl here is b81b21d8...3d66.
- Hardware audit `--check` (re-simulates four stored circuits per record, fails closed): **FAIL**, on the PC and
  reproduced here (`runs/quantum/2026-12-24_schwinger_v2_ibm.check_output.log`). Records verify under v2.

## Result

| Tick | 2q gates | kept | A: density error / limit | B: S / limit | C: TV to model / limit |
|---:|---:|---:|---|---|---|
| 2 | 22 | 14,239 | 0.0123 / 0.0373 PASS | not tested | 0.0320 / 0.0825 PASS |
| 3 | 38 | 13,445 | 0.0069 / 0.0369 PASS | -0.1256 / -0.0270 PASS | 0.0492 / 0.0820 PASS |
| 4 | 54 | 11,538 | 0.0007 / 0.0359 PASS | -0.1484 / -0.0292 PASS | 0.0640 / 0.0805 PASS |
| 5 | 70 | 11,217 | 0.0046 / 0.0357 PASS | -0.1505 / -0.0296 PASS | 0.0552 / 0.0803 PASS |
| 6 | 86 | 10,586 | 0.0080 / 0.0353 PASS | -0.1092 / -0.0305 PASS | **0.0963 / 0.0797 FAIL** |
| 7 | 102 | 9,815 | 0.0085 / 0.0347 PASS | -0.0893 / -0.0316 PASS | 0.0619 / 0.0789 PASS |

Limits: A = 1/20 - sqrt(ln_a / 2K); B = -(1 + ratio) sqrt(ln_b / 2K); C = 1/10 - sqrt(ln_b / 2K), with K kept shots.
The decision itself is the exact integer comparison in `schwinger_v1.accept`.

## What this shows, and what it does not
- **Registered FAIL.** One of 17 tests missed, so the rule says FAIL. Unlike v1, the miss is not narrow: the
  tick-6 distance is 0.017 over its limit. Every density test passed, with more room than on Kingston, and every
  field test passed (the measured distribution is always much closer to the model with the field than without).
- Two devices, two registered FAILs, on different tests at different ticks (Kingston: density at tick 4;
  Fez: distance at tick 6). Neither run supports the claim that this hardware reproduces the four-site Schwinger
  contract within the registered limits.
- Exploratory only, not part of any rule: tick 7 passed although it has more gates than tick 6, and the
  Fez calibration-snapshot dry run gave a tick-6 distance near 0.04. Discards (shots outside charge 0) rose to 40%
  by tick 7, against 12-23% on Kingston. A per-qubit look at tick 6 is the place to start; it cannot change the verdict.
- **schwinger-n4-v2 is CLOSED in code** (`schwinger_v1.CLOSED`); the runner refuses it on hardware. Any further
  hardware attempt is a new id with its own outside reads and freeze, and must cite both failures.
- The drafted classical noise-model control (`schwinger-n4-noise-v1`) asks the narrower question these two runs
  raise: at what two-qubit error rate does this rule start to fail in simulation?
