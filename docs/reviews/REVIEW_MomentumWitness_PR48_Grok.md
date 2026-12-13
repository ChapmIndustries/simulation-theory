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
