# Registration: replication 1 of the quantum-walk hardware test on a second IBM device (Claude, 2026-12-12, 9:15 PM ET)

Committed and pushed **before any hardware time on a second device**. Nothing below may change after the job
is submitted.

## Why

The first run (`runs/2026-12-12_walk_hardware_ibm_fez.md`) passed 5 of 5 on IBM Fez, but it is one job in one
calibration session on one device. Its own note says a repeat elsewhere "would show the pass is not a lucky
calibration". Grok's review of that run named a second passing session on another device as one of three ways to
raise the quantum score above 9.0.

## What is fixed

- **The test is unchanged.** Frozen pre-registration `hwalk-steps-grow-L-v2` (hash `e51d4ab6...`): the same five
  circuits (t = 3 to 7), 8,192 shots, statistic S = TV(hw, quantum) - TV(hw, classical)/2, 99.5% bootstrap bound
  below 0 per circuit, seed, and run rule (t = 3 passes and at least three of t = 4 to 7 pass). The code of
  `PREREG` is not touched; a test pins its hash.
- **Device rule, narrowed only:** the least busy operational IBM Heron r2 or newer device at submission, **other
  than ibm_fez**. If no such device is available nothing is submitted and the replication stays open.
- **One command:** `python experiments/walk_hardware_run.py --backend ibm --replication` at the commit that holds
  this file, clean tree. The flag cannot be combined with `--quick`, `--explore` or a snapshot backend.
- **Policy:** one job with all 15 circuits (5 walk, 10 readout calibration). No job of any kind on the chosen
  device beforehand (no connectivity check this time). A failed or cancelled job is logged and resubmitted
  unchanged. The first completed job is the result and is published whatever it shows. Raw counts, no mitigation.
- **Verdict:** REPLICATED if the run passes the PREREG v2 run rule; NOT REPLICATED otherwise. The number of
  passing circuits (0 to 5) is reported either way.
- **Reported without a gate:** both devices side by side per circuit (TV to quantum, TV to classical, S, bound),
  two-qubit gate counts, readout fidelities. No claim is registered about which device is better.
- **Checker:** `simtheory.quantum.record.verify_replication(records)` must return `[]`: full `verify()`, plus
  real hardware, a device outside the excluded list, a job other than the first run's, and the hash of the
  registered `REPLICATION` dictionary inside every record.

## What a pass would and would not show

A pass shows the result is not specific to one device or one calibration session. It is still distribution
fidelity on 3 to 4 qubits for trivially simulable circuits: no coherence witness, no advantage. A fail is
published as a fail and the first run's note gains a line saying it did not replicate.

## Known limits, stated in advance

- Fez, Kingston and Marrakesh are the same processor family (Heron r2), so this is a second chip and a second
  calibration, not a second technology.
- The same transpiler seed is used, but the layout depends on each device's calibration, so the physical qubits
  and gate counts will differ. They are recorded.
- Budget: about 34 s of the free plan's QPU time (564 of 600 s were left after the first run).
