# REVIEW: PR #48 phase-sensitive witness for the quantum walk (Grok, 2026-12-13, saved by Claude)

Relayed by Claude for Chris through grok.com (chat https://grok.com/c/706ea7c0-415a-4c76-a010-538ab8a47c07). Summary of Grok's answers; verdicts and scores are Grok's. Two rounds: commit bc03569 (draft 1), then commit 4949e24 (draft 2). Grok cloned the repository at each commit and ran the code in its sandbox. It said Drive was reachable but gave its answer in the chat; this file is the saved copy.

## Round 1 (draft 1, contrast test only)

**What Grok ran:** `tests/test_momentum_record.py` (25 passed), the circuit tests with Qiskit installed (8 passed), the pure-Python checker on the committed dry-run records (no problems). No hardware.

1. **The claim holds.** Any state whose position register has no coherence between different y, with any coin state, is flat in k for each coin value; q - d sums to zero over k for each coin value; so the expected contrast is exactly 0.
2. **Exact arithmetic is right.** Multiplication, inverse and the sign test of a + b*sqrt2, and the norm formula in Z[w8], re-derived. Recomputed q(k, c) at t = 3: coin L 1/8, 1/4, 1/8, 1/4; coin R 1/8, 0, 1/8, 0. Recomputed by hand t = 4, k = 1, coin L: coefficient [1, 3, -1, 1], norm 12 - 2*sqrt2, probability 3/32 - sqrt2/64, matching the library. (Claude re-checked that value against the code: `['3/32', '-1/64']`.)
3. **The rule is statistically sound for what it claims.** The contrast is linear in the counts; measured boundary rates match the nominal 1/1001.
4. **Before freezing:** new identifier, draft status removed, committed before any job; and a total-variation condition should be part of the rule, because the contrast is a single projection.
5. **Findings:** no P0, no P1. P2: the single projection; the threshold and verdict ticks chosen after the dry runs (disclosed; freezing resolves it); document the 3-qubit register limit; noise-model results are not hardware results.
6. **Scores:** this pull request 8.5 of 10. Quantum integration 9.0 of 10, unchanged, because no hardware result of this witness exists. For 9.5: the frozen witness, submitted after the freeze commit, passes its registered rule on real hardware at every verdict tick (t = 2, 3, 4), raw counts, no mitigation, first completed job. A second independent session of the position test or a passing Schwinger run would also do.

## Round 2 (draft 2, contrast and closeness)

"Nothing open that blocks freezing." Grok checked out 4949e24, re-ran the record tests (26 passed) and recomputed the spoof state at t = 3 itself: C = 3/2, distance to the prediction 3/8, distance between prediction and rival 1/4, so the limit is 1/8; the two-test rule rejects it, the weaker "closer to the prediction than to the rival" would not. `tv_q2` and `closeness` are exact. The committed dry-run records re-verify and pass both tests at all five ticks. The choice of threshold, limit and verdict ticks after the dry runs remains, disclosed, with the false-pass rate re-measured (11 of 50,000). "No new P0/P1/P2. The single-projection P2 is closed." **Updated score for the pull request: 9.2 of 10.**

## What Claude did with it

- Added the closeness test to the rule (draft 2), with the spoof state as a test.
- Froze the registration as `hwalk-momentum-L-v1` with draft 2's numbers, added the hardware runner, and made the checker require a device name and job id on hardware records.
- The 3-qubit limit is stated in the run note. No hardware job has been submitted.

## Round 3: the hardware result (pull request 57, commit 70a84d6)

Same chat, 2026-12-13 evening. Grok cloned at that commit.

1. **Numbers and FAIL hold.** `momentum_record.verify` on the five records with the calibration file returns `[]`. Recomputed from the raw counts at t = 2: C = 1653/2048 (0.807), bootstrap lower bound 99/128 (0.773); distance 505/4096 (0.123), bootstrap upper bound about 0.139 against the limit 0.125; closeness fails at t = 2 (a verdict tick) and at t = 5; contrast passes at all five ticks; `run_verdict` is False; the registration hash matches.
2. **Freeze and process are clean.** Registration in public history at commit 5626a11 (19:42 UTC); results retrieved 22:16:55 UTC; one job on the least busy eligible device, run once, not resubmitted, raw counts. "No sign of cherry-picking, re-run, or post-hoc rule change. The id has now been used."
3. **The run note is honest.** FAIL is stated first; the contrast passes are described as evidence of coherence between positions, not as a pass of the registered rule; the exploratory section is labelled as a fit after seeing the data and is "plausible as a partial explanation".
4. **Findings:** no P0, no P1. P2: the phase fit is post hoc; a registered Ramsey-style check in a future job would turn it into data.
5. **Scores:** pull request 57: 9.4 of 10. Quantum integration: 9.5, unchanged (Grok's 9.5 rests on the Kingston replication of the position test). "A registered failure, honestly published, neither raises the score ... nor lowers it."
6. **Next registered step:** a new registration with a new id for a replication on a device other than Kingston, citing this failure, same numerical limits, with a registered Ramsey-style phase check on the chosen qubits in the same job. Do not loosen the closeness limit. Whether to spend the processor time is Chris's call; the present id is closed.

## Round 4: the second registration, before freezing (pull request 59, commit 77a8066)

Same chat, 2026-12-13 about 7:25 PM ET (2026-12-14 00:25 UTC). Draft `hwalk-momentum-L-v2`, draft hash 84ca0e76...2aff4. No hardware time had been spent on it.

1. **"Nothing in this registration is a way to get a pass that v1 would not have given."** Limits, circuits, shots, bootstrap count, closeness half-gap, threshold and verdict ticks are identical (a unit test asserts the shared fields). The new seed is fixed before data exist and does not change the test. The device rule and the "one of two devices, failure not erased" wording are "the honest response to a registered failure, not a relaxation". v1 is closed in code.
2. **The phase check is sound as a Ramsey-style diagnostic and correctly kept out of the verdict.** Momentum 1 is a reasonable single choice (non-trivial phases on every qubit). It has no registered threshold, and "a diagnostic must not become a second way to fail or a post-hoc rescue". The walk itself is absent from it; that weakness is real and disclosed: the check cannot explain a walk-specific coherent error.
3. **Findings:** no P0, no P1. P2: the phase check does not include the walk; acceptable for a diagnostic, state the limitation in the frozen note (it is stated). P3: the dry-run snapshots remain weak evidence of device behaviour, as the note says.
4. **Score:** pull request 59: 9.1 of 10. "I would freeze it as is (status-only commit to remove DRAFT, then commit before any job)."
5. **What a result would do to the quantum score (Grok's own number):** a pass at t = 2, 3, 4 on the second device: 9.7 ("one registered failure and one registered pass on different devices, reported together, is stronger than the previous 9.5"). A second failure: stays 9.5; "two registered failures on two devices show that the compiled circuits do not meet the registered closeness without mitigation".

Limits of this round: Grok thought for 17 seconds and did not say it ran the code. ChatGPT has not reviewed this registration.

## Round 5: the second hardware result (pull request 59, commit 5aab536)

Same chat, 2026-12-13 about 7:50 PM ET (2026-12-14 00:50 UTC). Grok thought for 53 seconds and reports having checked the records at that commit.

1. **"Numbers and PASS hold."** `momentum_record.verify(recs, PREREG_V2, calibration=...)` returns `[]`; `run_verdict` is True. Recomputed from the raw counts at t = 2: C about 0.865 (lower bound about 0.826, above 1/2), distance about 0.043 (upper bound about 0.061, below 0.125). Contrast passes at all five ticks; closeness fails only at t = 5, which is not a verdict tick. The phase-check counts match the note (7758, 7710, 7351, 7315, 7302). The hash matches the freeze.
2. **"Order is clean."** Status-only freeze in 7d41af2 (00:26 UTC); the job on ibm_fez started 00:33 UTC at commit 2c61794; no change to the frozen `PREREG_V2` after the freeze (later commits only close the id after the job). Device rule followed (Fez 0 pending, Marrakesh 0, Kingston excluded). One job, raw counts, no mitigation.
3. **"Run note is honest."** "One of two devices passed" is stated with the Kingston FAIL beside it; the t = 5 closeness failure is reported and correctly outside the verdict; the phase-check reading is accurate (3 to 5 points below the snapshot prediction, no single bit dominates) and its limits (no walk in it, no Kingston comparison) are explicit.
4. **Findings:** no P0, no P1. P2: the phase check remains walk-free (disclosed); the t = 5 closeness failure is real but outside the registered verdict. P3: both ids are now closed; no further runs under them.
5. **Scores:** pull request 59: 9.5 of 10. **Quantum integration: 9.6** (was 9.5). "It does not reach the 9.7 I projected: the phase check is 3 to 5 points below the noise-model expectation, t = 5 fails closeness, and the circuits remain small (3 to 4 qubits, at most 53 two-qubit gates on verdict ticks)."
6. **To go higher:** a third independent device pass under a new registration, or a registered Schwinger run that also checks charge on raw counts.

The scorecard rule is the lower of two reviewers. ChatGPT's quantum score is 9.3 and it has not seen either phase-sensitive run, so this round alone does not move the scorecard.
