# Phase-sensitive witness on IBM Kingston: registered verdict FAIL (contrast passes at every tick, closeness fails at t = 2)

Date: 2026-12-13. Registration `hwalk-momentum-L-v1`, hash
`c9c512f5fbb1538740472488f5e9b0557a720852bfe54c9cee1441de3747103a`, frozen in commit 5626a11 (19:42 UTC) and merged
to main as 86006e9 (22:14 UTC) before the job. Plan and dry runs: `runs/2026-12-13_walk_momentum_plan.md`.

## The run

- One job, `dcfhibtorb1c738v7kug`, on **ibm_kingston** (156 qubits, Heron r2), chosen by the registered rule as
  the least busy eligible device at submission (pending jobs: Fez 1, Kingston 0, Marrakesh 0). Open plan.
- Command: `python experiments/walk_momentum_run.py --backend ibm --out runs/quantum/2026-12-13_walk_momentum_ibm.jsonl`
  at commit 403036d (clean tree), from Chris's PC, with his typed yes. Started 22:16:03 UTC, results 22:16:55 UTC.
- 15 circuits of 8192 shots: 5 walk circuits and 10 readout circuits. Raw counts, no mitigation.
- It ran once. It was not resubmitted. The first completed job is the result.

## Result

| tick | two-qubit gates | physical qubits | contrast (lower bound) | above 1/2 | distance to prediction (upper bound) | limit | closeness | in verdict |
|---|---|---|---|---|---|---|---|---|
| 2 | 14 | 69, 68, 67 | 0.807 (0.773) | PASS | 0.123 (0.139) | 0.125 | **fail** | yes |
| 3 | 21 | 69, 68, 67 | 1.079 (1.021) | PASS | 0.104 (0.123) | 0.125 | PASS | yes |
| 4 | 53 | 57, 67, 68, 66 | 0.836 (0.763) | PASS | 0.078 (0.097) | 0.107 | PASS | yes |
| 5 | 79 | 136, 123, 122, 124 | 0.632 (0.576) | PASS | 0.103 (0.122) | 0.104 | fail | no |
| 6 | 105 | 142, 143, 144, 136 | 0.713 (0.676) | PASS | 0.100 (0.117) | 0.164 | PASS | no |

**Registered verdict: FAIL.** The rule needs both tests at t = 2, 3 and 4. Tick 2 fails closeness: the largest
resampled distance to the prediction is 0.139, the limit is 0.125. The measured distance itself, 0.123, is already
at the limit.

What the run does show, each a statement about one test and not about the registered verdict:

- **Coherence between positions is there at every tick.** The contrast lower bound is above 1/2 at all five ticks
  (and so above 0). A device that erased the phases between positions would give contrast 0. This is the question
  the position-basis runs could not answer, and the answer is yes on this device, up to 105 two-qubit gates.
- **Closeness to the prediction was not established at the registered confidence at t = 2**, the shortest
  circuit. The measured distance, 0.123, is just under the limit 0.125; the registered test asks for the largest
  of 1000 resampled distances to be under the limit, and that is 0.139. So the run fails to certify closeness. It
  is not evidence that the true distance is above the limit.

## Why this is a failure and not a near pass

The closeness test was added before freezing for exactly this case: a state can have high contrast and still not
be the predicted state. At t = 3 the contrast is 1.08, above the ideal value 1. Uniform noise can only lower the
contrast, so a value above 1 means the counts are distorted in a structured way, not merely blurred. The rule was
frozen, the device was chosen by the rule, the job ran once. The result is FAIL and is recorded as FAIL.

The snapshot dry runs did not predict it: they gave a distance of 0.022 to 0.032 at t = 2 (Fez and Torino noise
models), a quarter of what the device gave. Noise models built from calibration data carry depolarising and
relaxation errors; they do not carry whatever produced this.

## Exploratory, after the fact (not part of any registered claim)

- Readout is not the cause at t = 2 and 3: on qubits 69, 68, 67 the all-zeros circuit reads correctly 99.2% of the
  time and all-ones 97.7%. (At t = 5 it is: 83.7% and 78.9% on qubits 136, 123, 122, 124; one qubit there reads 1
  in 16% of all-zeros shots. That alone can explain the t = 5 closeness failure.)
- At t = 2 the excess is antisymmetric in momentum: (k = 1, L) 0.167 and (k = 3, R) 0.169 against 0.125 predicted,
  (k = 1, R) 0.081 and (k = 3, L) 0.105 against 0.125. A stray phase does that; lost coherence does not.
- A one-parameter check: adding a single phase of -0.35 rad on the second register qubit before the Fourier
  transform lowers the distance at t = 2 from 0.123 to 0.073. The same idea gives 0.104 to 0.083 at t = 3 (other
  qubit, -0.1 rad) and little at t = 4. So a coherent phase error of a few tenths of a radian on one qubit
  explains part of it, not all. This is a fit after seeing the data, on one run.
- The same device replicated the position-basis walk earlier the same day (5 of 5, thinner margins than Fez). A
  phase error of this kind is invisible in the position basis, which is the point of this test.

## Records and how to re-check them

- `runs/quantum/2026-12-13_walk_momentum_ibm.jsonl` (5 chained records; record hashes ba1bd3dc..., 3f009e9a...,
  6b5d7163..., 8730738d..., 23a18836...) and `runs/quantum/2026-12-13_walk_momentum_ibm.calibration.json.gz`
  (SHA-256 6a75e4a7...cd2b; BLAKE2b b8cadbf4...4ed4 inside every record; calibration time 2026-12-13 16:09:52 -05:00).
- The file written on the PC had Windows line endings (SHA-256 6538c0ad...bd94, 38,829 bytes). The committed file
  is the same text with Unix line endings (SHA-256 7094f856...42da). Record hashes are over canonical JSON and do
  not depend on line endings.
- `momentum_record.verify(records, calibration=...)` returns no problems; `run_verdict` returns False. Both are
  in the test suite (`tests/test_momentum_record.py`). The verdict was also recomputed from the raw counts typed
  in by hand before the files arrived: identical at every tick.
- Anyone with access to the IBM job can fetch it by its id.

## What follows

- The quantum score does not rise on this run. The registration `hwalk-momentum-L-v1` has now been used: it is
  not rerun and not edited.
- A second attempt would be a new registration with a new id, registered as a replication on a device other than
  Kingston, with this failure cited. It should not loosen the limit. Whether to spend processor time on it is
  Chris's call.
- A useful, cheap addition for any next run: a registered Ramsey-style phase check on the chosen qubits in the
  same job, so a stray phase is measured and not inferred.
- For the documents: "phase-sensitive test run once on IBM Kingston: coherence between positions seen at all five
  ticks; the registered two-test rule failed at t = 2 on distance to the prediction".
