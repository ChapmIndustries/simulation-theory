# Phase-sensitive witness, second registration (`hwalk-momentum-L-v2`): a new device and a phase check

Date: 2026-12-14 (UTC). Registration `hwalk-momentum-L-v2`, hash
`c56d432034c3698bfcd063763ea537116b71f000e3d3c5590d57000706d6dd32`, frozen in commit 7d41af2 (00:26 UTC), a commit
that changes the status line only. The draft (hash `84ca0e76...2aff4`, commit 77a8066) was reviewed by Grok before
the freeze: no P0 or P1, "I would freeze it as is" (`docs/reviews/REVIEW_MomentumWitness_PR48_Grok.md`, round 4).
**No hardware time has been spent on this registration.** The hardware result, pass or fail, will be a separate
note.

## Why a second registration

The first registration, `hwalk-momentum-L-v1`, was run once on IBM Kingston on 2026-12-13 (job
`dcfhibtorb1c738v7kug`). Its registered verdict is FAIL: the contrast test passed at all five ticks, the closeness
test failed at t = 2 (`runs/2026-12-13_walk_momentum_ibm_kingston.md`). That id is closed. The code refuses to run
it on hardware again, and the checker refuses that job under any other id.

This is a second attempt at the same claim after a failure. It is registered as that, and a pass would be
reported as "one of two devices passed", next to the failure and not in place of it.

## What is the same and what is new

Same as v1, word for word in the registration (a unit test compares the fields): the circuits (walk for t = 2 to 6
ticks, Fourier transform of the position register), 8192 shots, both tests per circuit (smallest contrast of 1000
resamples above 1/2; largest resampled distance to the prediction below half the distance between the prediction
and the phase-erased rival), the verdict on t = 2, 3 and 4. **No limit is loosened.**

New:

1. **Device.** The least busy operational IBM Heron r2 or newer device at submission, other than ibm_kingston. If
   none is available nothing is submitted.
2. **Bootstrap seed** 20261215 (v1 used 20261214), so the resampling stream is fixed before the data exist and is
   not the one already used.
3. **Phase check in the same job.** For each of the five walk circuits, one more circuit on the same physical
   qubits: the register is prepared in the plane wave of momentum 1 (a Hadamard and one known phase per qubit) and
   the same Fourier transform is applied. The ideal outcome is certain: momentum 1, coin L. For each register
   qubit this is a Ramsey sequence, so a stray phase on a qubit or a miscalibrated controlled phase gives wrong
   bits. Reported per circuit: shots with the ideal outcome, shots with each momentum bit wrong, shots with the
   coin wrong.
4. **One job of 20 circuits** (5 walk, 10 readout, 5 phase check), all at 8192 shots. The sampler refuses
   different shot counts in one job, which is why the check also uses 8192.

## What the phase check is and is not

- It is a registered diagnostic. It does not enter the verdict, and no threshold is registered for it. It is
  published whatever it shows.
- It was added because the Kingston failure at t = 2 was, after the fact, partly consistent with one stray phase
  of about -0.35 rad on a register qubit. A phase of that size on one qubit before the transform would turn about
  3% of the shots (sin squared of half the angle) into a wrong bit on that qubit, about 250 of 8192, against the
  50 to 200 wrong shots per bit that the snapshot noise models give. So the check can see an error of that size.
- It tests the measuring transform and the readout on the chosen qubits. The walk is not in it. A phase error
  made inside the walk part of the circuit would not show in it.
- It cannot rescue a failed verdict, and a bad phase check does not void a passed one.

## Dry runs on calibration snapshots (noise models, not devices)

`python experiments/walk_momentum_plan.py --registration v2 --backends fake_fez,fake_torino,fake_marrakesh`

Records: `runs/quantum/2026-12-14_walk_momentum_v2_fake_fez.jsonl`, `..._fake_torino.jsonl`, `..._fake_marrakesh.jsonl`
(made under the frozen registration; they re-verify in the test suite).

| snapshot | tick | two-qubit gates | contrast (lower bound) | distance (upper bound) | limit | both tests | phase check: ideal outcome |
|---|---|---|---|---|---|---|---|
| Fez | 2 | 14 | 0.917 (0.880) | 0.022 (0.041) | 0.125 | PASS | 98.1% |
| Fez | 3 | 21 | 0.896 (0.838) | 0.026 (0.042) | 0.125 | PASS | 97.4% |
| Fez | 4 | 53 | 0.778 (0.700) | 0.049 (0.067) | 0.107 | PASS | 93.3% |
| Fez | 5 | 79 | 0.735 (0.670) | 0.057 (0.072) | 0.104 | PASS | 93.4% |
| Fez | 6 | 105 | 0.663 (0.622) | 0.111 (0.129) | 0.164 | PASS | 93.2% |
| Torino | 2 | 14 | 0.885 (0.844) | 0.032 (0.050) | 0.125 | PASS | 96.0% |
| Torino | 3 | 21 | 0.843 (0.772) | 0.039 (0.057) | 0.125 | PASS | 95.5% |
| Torino | 4 | 56 | 0.693 (0.614) | 0.066 (0.085) | 0.107 | PASS | 90.2% |
| Torino | 5 | 86 | 0.625 (0.562) | 0.078 (0.096) | 0.104 | PASS | 90.5% |
| Torino | 6 | 116 | 0.567 (0.523) | 0.143 (0.162) | 0.164 | PASS | 87.0% |
| Marrakesh | 2 | 14 | 0.942 (0.904) | 0.019 (0.038) | 0.125 | PASS | 98.5% |
| Marrakesh | 3 | 21 | 0.892 (0.830) | 0.027 (0.042) | 0.125 | PASS | 98.5% |
| Marrakesh | 4 | 53 | 0.823 (0.740) | 0.043 (0.065) | 0.107 | PASS | 95.1% |
| Marrakesh | 5 | 79 | 0.786 (0.725) | 0.046 (0.065) | 0.104 | PASS | 95.2% |
| Marrakesh | 6 | 105 | 0.721 (0.683) | 0.091 (0.108) | 0.164 | PASS | 94.8% |

The phase-check circuit has 2 two-qubit gates on a 2-qubit register (t = 2, 3) and 12 on a 3-qubit register
(t = 4 to 6, where the three qubits sit in a line and the transform needs a swap).

**These dry runs are weak evidence.** The same kind of snapshot predicted a distance of 0.02 to 0.03 at t = 2 for
the first run, and Kingston gave 0.123. The snapshots carry depolarising and relaxation errors and no coherent
phase errors. A real device may fail again. Either result is published.

## What each outcome would mean

- **PASS**: on that device and calibration, the measured (momentum, coin) distribution at t = 2, 3, 4 is within
  the registered distance of the prediction and carries more than half of the predicted interference. Reported
  with the Kingston failure: one of two devices. Not a claim about every device, and not advantage.
- **FAIL**: two registered failures on two devices. The circuits as compiled do not meet the registered closeness
  on current hardware without mitigation. The contrast results are reported as they are.

## Run (after freezing, with Chris's yes, once)

```
pip install -e ".[hardware-plan]"
python experiments/walk_momentum_run.py --backend ibm --out runs/quantum/2026-12-14_walk_momentum_v2_ibm.jsonl
```

Needs `QISKIT_IBM_TOKEN` in the environment. About 20 circuits of 8192 shots, under a minute of processor time on
the free Open plan. The first completed job is the result.

## Outcome

The job ran once on IBM Fez on 2026-12-14 (00:33 UTC): registered verdict PASS. See
`runs/2026-12-14_walk_momentum_v2_ibm_fez.md`. This id is now used and closed as well.
