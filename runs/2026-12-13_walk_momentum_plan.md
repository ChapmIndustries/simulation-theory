# Phase-sensitive witness for the quantum walk: plan and dry run (draft, no hardware)

Date: 2026-12-13. Script: `experiments/walk_momentum_plan.py`. Code: `src/simtheory/quantum/momentum_circuit.py`,
`src/simtheory/quantum/momentum_record.py`. Tests: `tests/test_momentum_record.py`, `tests/test_momentum_circuit.py`.
Status: **draft pre-registration `hwalk-momentum-L-draft1`** (hash `ddb97870826059444f7c81b2795cfd78d31022638880317ee792b1c89e1c148c`).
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
- **Rule (draft)**: 8192 shots per circuit, t = 2, 3, 4, 5, 6. A circuit passes if the smallest C among 1000
  deterministic resamples is above 1/2. The run passes if t = 2, 3 and 4 pass. Ticks 5 and 6 are measured
  and published with the same test but do not enter the verdict: where the contrast falls below 1/2 on the
  device is itself the result. No error mitigation.

## Dry run on IBM calibration snapshots (Aer noise models, not hardware)

| tick | two-qubit gates (Fez / Torino) | contrast, Fez (lower bound) | contrast, Torino (lower bound) | in verdict |
|---|---|---|---|---|
| 2 | 14 / 14 | 0.917 (0.880) | 0.885 (0.851) | yes |
| 3 | 21 / 21 | 0.896 (0.833) | 0.843 (0.786) | yes |
| 4 | 53 / 56 | 0.778 (0.665) | 0.693 (0.592) | yes |
| 5 | 79 / 86 | 0.735 (0.675) | 0.625 (0.564) | no |
| 6 | 105 / 116 | 0.663 (0.621) | 0.567 (0.518) | no |

Both snapshots pass the draft rule, and every tick shows coherence (lower bound above 0). Records:
`runs/quantum/2026-12-13_walk_momentum_fake_fez.jsonl`, `..._fake_torino.jsonl`; both re-verify with the
pure-Python checker in the test suite. The Fourier transform adds 2 to 8 two-qubit gates to the walk circuit.

Reading: about a third of the interference is gone after roughly 100 two-qubit gates on the Fez snapshot and
nearly half on the Torino snapshot. An earlier look at t = 7 (pilot, not recorded) gave 0.63 and 0.47.
These are noise-model numbers. The snapshots matched the real Fez device closely for the position test, but
that is one comparison, not a guarantee.

## False passes at the boundary

2,000 trials per row, 20 rows (5 ticks, two true states exactly at C = 1/2, two exactly at C = 0), NumPy
multinomial in place of the record's stream. Nominal rate for "smallest of 1000" is 1/1001 = 0.0010.

- At C = 1/2: 16 of 20,000 = 0.0008. Worst row 4 of 2,000.
- At C = 0: 22 of 20,000 = 0.0011. Worst row 5 of 2,000.

Consistent with the nominal rate; the worst single row (5 of 2,000, 0.25%) is within chance for 20 rows
(expected about 2 each), and is not evidence of a guarantee. The statistic is linear in the counts, which is
why the percentile bootstrap behaves here, unlike the total-variation statistic of the position test.

## Limits, stated plainly

- A contrast above 0 shows coherence between positions. It does not show entanglement or any quantum
  advantage: a 4-qubit circuit is trivially simulable.
- The contrast is one projection of the distribution. A state could have C near 1 and still differ from the
  prediction in directions orthogonal to q − d. The table therefore also prints the total-variation distance
  to the prediction; it is not part of the draft rule. A reviewer may want it added.
- The threshold 1/2 and the choice of verdict ticks were set after seeing these dry runs. That is allowed
  for a draft and is exactly why it must be frozen and committed before any hardware time.
- Registers above 3 qubits (t ≥ 8) need roots of unity beyond the eighth; the checker refuses them.

## Next

1. Outside review of this draft (Grok, and ChatGPT as contract owner).
2. Freeze: new id, drop the draft status, commit before any job; add the `ibm` path to the runner.
3. One hardware job, 15 circuits of 8192 shots (about half a minute of processor time), only with Chris's yes.
   It could share a session with the replication of pull request 42.
