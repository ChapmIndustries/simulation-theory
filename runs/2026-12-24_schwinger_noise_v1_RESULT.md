# Classical noise control for the four-site Schwinger test: result

**schwinger-n4-noise-v1, run once 24 December 2026** (about 2:15 PM ET) from clean commit `e14f770` after the
status-only freeze (hash `88aa82eb...daaea`). Registration: [note](2026-12-24_schwinger_noise_REGISTRATION_DRAFT.md).
Local Aer density-matrix simulation only; no quantum hardware was used. Records, calibrations or channel
descriptions and state files: `runs/quantum/schwinger-n4-noise-v1/`; console output: `run_output.log` there.

## Primary answer (registered)

**First tested failing CZ error: r = 0.008.** r = 0.002 and r = 0.004 pass all 17 tests; r = 0.008 passes 10 of 17.

| model | CZ error (mean over gates used) | tests passed | verdict |
|---|---|---|---|
| fake_fez snapshot | 0.002419 | 17/17 | PASS |
| fake_torino snapshot | 0.002973 | 17/17 | PASS |
| fake_marrakesh snapshot | 0.001142 | 17/17 | PASS |
| fake_kingston snapshot | 0.001231 | 17/17 | PASS |
| depolarizing r = 0.002 | 0.002 | 17/17 | PASS |
| depolarizing r = 0.004 | 0.004 | 17/17 | PASS |
| depolarizing r = 0.008 | 0.008 | 10/17 | FAIL |

At r = 0.008 the density test fails at ticks 4, 5 and 7 and the distance test at ticks 4 to 7; every field test
passes. Discards rise from 12% (tick 2) to 39% (tick 7); at r = 0.004 they run 7% to 24%.

## What this does and does not show

- The snapshots are descriptive (registered): all four calibration models pass, including the Kingston and Fez
  snapshots. The two hardware runs did not (Kingston v1 missed one test at tick 4, Fez v2 one at tick 6). So the
  saved calibration models under-predict what the devices did on those days. This run cannot say why (drift since
  the snapshot, coherent or crosstalk errors the models omit, or readout).
- With only two-qubit depolarizing noise, the rule tolerates r = 0.004 and fails at 0.008. One seeded run per
  setting does not locate a threshold and gives no pass probability.
- **Exploratory, not registered:** the hardware runs' discarded fractions (12-23%) and single misses sit between
  the r = 0.004 and r = 0.008 rows, consistent with an effective two-qubit error of roughly 0.005 on those days,
  about twice the snapshot means. Treat this as a hypothesis for a registered test, not a measurement.
- Neither row is a hardware result, and neither explains either hardware miss by itself.

## Consequence for the quantum track

A passing hardware run of this 4-site, 6-tick test needs an effective CZ error clearly below about 0.005 on the
day, or fewer ticks. The next registered step should measure the error on the chosen qubits in the same job
(as the momentum v2 phase check did) so the verdict can be read against it.
