# schwinger-n4-v2: registration, FROZEN (second device) | 2026-12-24

**Status: FROZEN 2026-12-24.** The registration is `PREREG_V2` in `src/simtheory/quantum/schwinger_v1.py`
(frozen hash `e45a386b57857a19437794deab5428db894f5c2c273769b59ee014b7d6dcfbc2`). Grok read the protocol and said FREEZE with no edits
(`docs/reviews/REVIEW_SchwingerV2_Freeze_Grok_2026-12-24.md`); Gemini read the wording and said FREEZE WITH EDITS
(three wording edits, applied before the status-only freeze commit; Drive 04_Research_Notes,
REVIEW_SchwingerV2_Registration_Gemini_2026-12-24). The runner now accepts `--registration v2` for one hardware job. Text drafted by Grok (brief NA, 2026-12-23; review in
`docs/reviews/REVIEW_SchwingerFAIL_v2Draft_Grok_2026-12-23.md`), put into code by Claude.

## Prior result, cited
schwinger-n4-v1 ran once on ibm_kingston on 2026-12-23 (job `dcluafu3bgfs73dsjv50`): **registered FAIL, 16 of 17**.
The only miss was test A (density) at tick 4: deviation 0.0401 against a limit of 0.0371. Every field test (B)
and every distance test (C) passed. Note: `runs/2026-12-23_schwinger_v1_ibm_kingston.md`. Grok recomputed all
17 tests from the archived counts with its own code and got the same table. That id is **closed in code**
(`CLOSED` in `schwinger_v1.py`; the runner refuses it) and is never rerun.

## What is the same as v1 (nothing is loosened)
Model (4 sites, Pythagorean angle 40/41, 9/41, hop 2, mass 1, field 2), ticks 2 to 7, 16,384 shots, charge-0
postselection with at most half discarded, the three finite-sample tests and their constants (margin 1/20,
ceiling 1/10, ratio 1/2, ln_a 4.606, ln_b 8.733, alpha 1/100), compilation (optimization level 3, transpiler
seed 11), runtime options (no twirling, no dynamical decoupling, no mitigation), the 18-circuit manifest and
the retry rule. `tests/test_schwinger_v2.py` checks that every one of these fields equals v1's.

## What changes
| field | v1 | v2 |
|---|---|---|
| id | schwinger-n4-v1 | schwinger-n4-v2 |
| device rule | fewest pending jobs among eligible Heron r2+ devices | the same, **excluding ibm_kingston** (already tested in v1; v2 tests a second, distinct device) |
| prior | (none) | the v1 FAIL, cited |
| reading | (none) | what PASS and FAIL would and would not show (below) |

Why this device rule and not Grok's "lowest reported two-qubit error": the error field differs between device
families (CZ, ECR), so the rule would need a parsing choice made after seeing the calibration; the
fewest-pending-jobs rule is the one v1 and the phase-witness v2 already used and audited, and the exclusion
is stated before any v2 data exists. The checker rejects a hardware record whose list of eligible devices
contains an excluded device.

## What PASS and FAIL would and would not show
PASS: the kept (charge-0) Z-basis distribution agrees with the exact contract within the registered margins
at every tick, on one more device and calibration. It does not undo the v1 FAIL: the headline would be "one of
two devices". It does not identify the unitary (both signs reversed, or the phase layer first, give the same
Z-basis distributions) and says nothing about overall fidelity before postselection (including discarded runs).

FAIL: a second device misses at least one of the 17 tests. That would say 4-site, 7-tick circuits at these
margins are beyond the two unmitigated Heron devices tested so far at this circuit depth and shot count. It would not show the model or the circuit is wrong.
Either result is published.

## Why not rerun until it passes
One id, one hardware job. Re-running until a pass appears selects on the outcome and breaks the 1/100
false-pass bound. A new attempt needs a new id; this draft is that id, and it cites the failure.

## Next
One hardware job from Chris's PC, only with his typed go-ahead in the work-run thread (about 80 s of QPU;
roughly 370 of 600 s left this month): `python experiments/schwinger_run.py --backend ibm --registration v2
--out runs/quantum/<date>_schwinger_v2_ibm.jsonl`, then `--check` on the result. Published whatever it shows.
