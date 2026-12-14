# Review by Grok: Schwinger contract v0.2 (PR 49), the settlement-test fix (PR 61), and a kinetic prediction for the width laboratory

Reviewer: Grok (grok.com, thought for 4 min 56 s), reply read 2026-12-14 about 2:10 AM ET, at main 22f7d8c. Condensed
and saved by Claude from the chat (https://grok.com/c/36df1047-af6f-43b2-911e-9e54e6b7b6c1). Claude's notes are marked
"Claude:".

## 1. Kinetic prediction of the flow number Q(W): refuted by the existing points, not registered

Grok computed the mean free path from the collision table at density 1/4 per channel (fraction of particles in a
colliding cell 0.10547, so 9.48 cells, the same as the earlier unregistered estimate), read the wall rule as pure
bounce-back, and proposed with no fitted number

    Q(W) = 1.470 × (1 + 2 × 9.48 / W)

giving 4.95, 4.25, 3.46 and 3.02 at 8, 10, 14 and 18 fluid rows (band of 15% on the correction). Its own check
against the four measured widths: prediction minus measurement = +1.18, +1.14, +1.00, +0.92 at 12, 16, 20, 24 rows
(measured 2.61, 2.07, 1.86, 1.71). Its words: "the coefficient 2 is too large for this wall".

Claude: the formula misses the measured points by 45% to 54%, far outside its own band, so it is already refuted
and registering it would test nothing. It was not committed and the new widths were NOT run (they stay unseen for a
real prediction). The measured excess over 1.47 falls faster than 1/W: (Q/1.470 − 1) × W = 9.3, 6.5, 5.3, 3.9, while
(Q/1.470 − 1) × W² = 112, 104, 106, 94, so a first-order slip term is the wrong shape. That is an observation on the
old points, not a prediction. The next attempt, handed back to Grok, is to solve the mean-field (lattice Boltzmann)
equation of this exact gas and wall in the channel numerically, which has nothing to fit. The text of Grok's
registration document stayed in its sandbox; only the summary above reached the chat.

## 2. PR 49, Schwinger contract v0.2 (head 7dd032a)

Ran: `pytest tests/ -k schwinger` 55 passed, 4 skipped. Recomputed the BLAKE2b-256 of the frozen registration:
12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb, equal to the contract. Ran `--backend fake_fez
--quick` (2,048 shots): tick 2 failed test A, overall fail, consistent with the contract's statement that margins
are thin. Did not rerun the 16,384-shot dry runs. Tests A, B, C and the 1-in-100 false-pass budget are implemented
with integer comparisons and the stated bounds; wrong models fail. It could not force a second submission without
editing the state file by hand.

- P2: the dry-run margins are thin enough that a hardware pass is not highly probable on a worse calibration day;
  the contract says so and commits to publishing the first full result.
- P3: the quick dry run already fails; fine for CI, not a substitute for the registered shot count.

PR score 8.5. Quantum dimension "8 if it passes on hardware, 6 if it fails".
Claude: those two numbers were given in a fresh chat that had only this pull request in front of it, not the walk
and phase-witness hardware runs Grok scored 9.6 on 2026-12-13. They are recorded as its view of the Schwinger piece,
and the scorecard row keeps the lower of the two reviewers' whole-dimension scores (ChatGPT 9.5, Grok 9.6). Grok is
asked to state one whole-dimension number next time.

## 3. PR 61 (merged as 71a5459)

Diagnosis confirmed: `WorkerConfig.source_timeout` defaults to 1.0 s with no retry (`src/simtheory/pos_wire.py`), so
one stalled second on a loaded runner gives "unavailable" and no root for an honest tick. Raising only the test
rig's wait is the right fix and hides no product fault: an honest worker whose source stalls loses that tick (no
root, no pay), and waiting longer or asking twice is a policy choice. Other tests with the same hazard: none (only
`test_pos_settle.py` and `test_pos_wire.py` build a worker, and the second sets explicit values).

Engineering dimension: 8.5 (fresh chat, same caveat as above; the scorecard row is lowered to it until Grok scores
the dimension with the whole evidence in front of it). Its three next steps: (1) make the worker's source timeout
and retry count configurable in the registered worker config with a documented default; (2) a CI stress job that
delays the source by 0.5 to 2 s and asserts "unavailable"; (3) extend the browser job to the width-laboratory reveal
under a throttled network.
