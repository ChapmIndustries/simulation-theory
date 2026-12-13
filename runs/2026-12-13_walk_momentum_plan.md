# Phase-sensitive witness for the quantum walk: plan and dry run (draft, no hardware)

Date: 2026-12-13. Script: `experiments/walk_momentum_plan.py`. Code: `src/simtheory/quantum/momentum_circuit.py`,
`src/simtheory/quantum/momentum_record.py`. Tests: `tests/test_momentum_record.py`, `tests/test_momentum_circuit.py`.
Status: **draft pre-registration `hwalk-momentum-L-draft2`** (hash `a699628eee45492e09a5463d924e5f34800713f5ef59c7fb17f0b29a48906300`).
Draft 1 (hash `ddb97870...148c`, commit bc03569) had the contrast test only; Grok's review asked for a distance condition in the rule, and draft 2 adds it.
No hardware time has been spent and none may be until an outside review is answered and a frozen version
replaces the draft. The frozen walk test (PREREG v2) and its replication (pull request 42) are not touched.

## Why

The hardware run of 2026-12-12 read the walker's position. That test is blind to one thing: a device that
produced the right positions with every phase between them erased at the end would score exactly the same.
Grok's review of that run named a phase-sensitive witness as one of three ways to raise the quantum score.
This is that witness, built and dry-run, waiting for review.

## What is measured

After t ticks of the same walk circuit, the position register (y = number of right moves, N = 4 or 8 values)
is Fourier transformed and then read together with the coin. The counts are the joint distribution of
momentum k and coin c.

- **Prediction q(k, c)**: exact, from the integer contract. With N = 8 it contains the square root of 2, so the
  checker computes in numbers a + b√2 with exact fractions and decides every comparison exactly.
  Worked example, t = 3: coin L has probabilities 1/8, 1/4, 1/8, 1/4 at k = 0..3; coin R has 1/8, 0, 1/8, 0.
- **Physics in one line**: the walk is the same at every site, so momentum is conserved: each k is seen with
  probability exactly 1/N at every tick, and only the coin at that momentum turns, by the matrix
  diag(1, e^{iκ})·H per tick with κ = 2πk/N. The test suite checks both statements at every tick.
- **Rival d(k, c)**: the same final state with all phases between different positions erased. It is flat in k.
- **Statistic**: interference contrast C = ⟨p − d, q − d⟩ / ⟨q − d, q − d⟩. C = 1 for the ideal walk.
  For any state with no coherence between positions, whatever its coin does, the expected C is exactly 0
  (proved in the module text; tested exactly; and an ideal circuit that erases the phases on purpose gives
  |C| < 1e-16 at every tick, table 1 of the script).
- **Rule (draft 2)**: 8192 shots per circuit, t = 2, 3, 4, 5, 6. A circuit passes if both hold over 1000
  deterministic resamples: (contrast) the smallest C is above 1/2; (closeness) the largest total-variation
  distance to the prediction is below half the distance between the prediction and the rival. The run passes
  if t = 2, 3 and 4 pass. Ticks 5 and 6 are measured and published with the same tests but do not enter the
  verdict: where the contrast falls below 1/2 on the device is itself the result. No error mitigation.
- **Why the closeness test**: the contrast is one projection. A state that is half walk and half one single
  outcome scores C = 1.5 at t = 3 while sitting 3/8 away from the prediction; it passes the contrast test and
  fails closeness (in the test suite). A first try, "closer to the prediction than to the rival", did not
  catch that state and was dropped before any run was recorded with it.

## Dry run on IBM calibration snapshots (Aer noise models, not hardware)

| tick | two-qubit gates (Fez / Torino) | contrast, Fez (lower bound) | contrast, Torino (lower bound) | distance to prediction, Fez (upper bound) | same, Torino | distance limit | in verdict |
|---|---|---|---|---|---|---|---|
| 2 | 14 / 14 | 0.917 (0.880) | 0.885 (0.851) | 0.022 (0.041) | 0.032 (0.050) | 0.125 | yes |
| 3 | 21 / 21 | 0.896 (0.833) | 0.843 (0.786) | 0.026 (0.042) | 0.039 (0.054) | 0.125 | yes |
| 4 | 53 / 56 | 0.778 (0.665) | 0.693 (0.592) | 0.049 (0.073) | 0.066 (0.088) | 0.107 | yes |
| 5 | 79 / 86 | 0.735 (0.675) | 0.625 (0.564) | 0.057 (0.073) | 0.078 (0.097) | 0.104 | no |
| 6 | 105 / 116 | 0.663 (0.621) | 0.567 (0.518) | 0.111 (0.126) | 0.143 (0.159) | 0.164 | no |

Both snapshots pass the draft rule at every tick, both tests, and every tick shows coherence (lower bound above 0). Records:
`runs/quantum/2026-12-13_walk_momentum_fake_fez.jsonl`, `..._fake_torino.jsonl`; both re-verify with the
pure-Python checker in the test suite. The Fourier transform adds 2 to 8 two-qubit gates to the walk circuit.

Reading: about a third of the interference is gone after roughly 100 two-qubit gates on the Fez snapshot and
nearly half on the Torino snapshot. An earlier look at t = 7 (pilot, not recorded) gave 0.63 and 0.47.
These are noise-model numbers. The snapshots matched the real Fez device closely for the position test, but
that is one comparison, not a guarantee.

## False passes at the boundary

2,000 trials per row, 25 rows (5 ticks, 5 true states), NumPy multinomial in place of the record's stream.
Nominal rate for one bound taken as the smallest or largest of 1000 resamples is 1/1001 = 0.0010.

| true state | on which boundary | contrast test alone | closeness test alone | the rule (both) |
|---|---|---|---|---|
| half walk, half phase-erased | both (C = 1/2 and distance at the limit) | 16 / 10,000 | 11 / 10,000 | 9 / 10,000 |
| walk mixed with uniform noise until C = 1/2 | contrast | 6 / 10,000 | (not at its boundary) | 2 / 10,000 |
| walk mixed with uniform noise until the distance is at the limit | closeness | (not at its boundary) | 0 / 10,000 | 0 / 10,000 |
| phase-erased walk; same with wrong coin weights | coherence flag, C = 0 | 12 / 20,000 | 0 / 20,000 | 0 / 20,000 |

The rule wrongly passed 11 of 50,000 boundary states (0.02%); worst single row 4 of 2,000. The contrast test
alone sits at its nominal rate (0.16% and 0.06% pooled; 0.06% for the coherence flag). The closeness test is
conservative, because resampling inflates a total-variation distance. These are measured rates for these
states, not a guarantee for every state.

## Limits, stated plainly

- A contrast above 0 shows coherence between positions. It does not show entanglement or any quantum
  advantage: a 4-qubit circuit is trivially simulable.
- The closeness limit (half the distance between prediction and rival) is a choice, like the threshold 1/2.
  On the Torino snapshot it leaves little room at t = 5 and 6 (0.097 against 0.104, 0.159 against 0.164);
  those ticks are outside the verdict.
- The threshold 1/2, the closeness limit and the choice of verdict ticks were set after seeing these dry runs. That is allowed
  for a draft and is exactly why it must be frozen and committed before any hardware time.
- Registers above 3 qubits (t ≥ 8) need roots of unity beyond the eighth; the checker refuses them.

## Next

1. Grok reviewed draft 1 (pull request 8.5 of 10, claim and arithmetic re-derived, no serious finding; asked for
   the distance condition, now in draft 2). Second look at draft 2, then ChatGPT as contract owner if available.
2. Freeze: new id, drop the draft status, commit before any job; add the `ibm` path to the runner.
3. One hardware job, 15 circuits of 8192 shots (about half a minute of processor time), only with Chris's yes.
   It could share a session with the replication of pull request 42.
