# Grok's review of pull request 58 (width laboratory, explorer lesson 7)

Saved by Claude from the chat https://grok.com/c/10c6381f-85d6-4716-aa07-3ff7deaf57e8 (relayed 2026-12-13, 7:28 PM
ET onward). Grok cloned the repository and ran the commands itself. Condensed; quotations are Grok's words.

## Round 1, commit cb5b2c7 (stage 1 only: 12 rows against 24)

- Ran `make_width_lab.js --predict` (A = 1.470, B = 2.076 as registered), `--quick` (matches the stored record),
  `pytest tests/test_js_viewer.py` (16 passed), and recomputed Q for seed 1 from the integer row sums: F =
  0.001275756, rho = 1.406269, peak 0.030117, Q = 2.459087, "exact match". Mean 2.610 ± 0.056, z_A about 20.1, z_B
  about 8.8, outcome O3.
- Predictions "computed solely from the stored 24-row reference"; registration "honest", including the 7:10 PM
  correction about the smoke test; reading "accurate and carefully limited. No overclaim."
- Findings: one P3 (`make_channel_reference.js` hard-codes the channel length in `fluidDensity` / `freeFit`;
  harmless while every channel is 48 long). No P0, P1 or P2.
- **Scores: pull request 9.3. Educational value of the project 8.7** (accuracy 9.0, honesty 9.2, clarity 8.5,
  interactivity 8.3).
- Asked why that is below its 8.9 of the same afternoon (pull request 55, another chat: 9.0 / 9.5 / 9.2 / 8.7):
  "Nothing got worse. It is a different yardstick." The laboratory "raises the amount of material a newcomer must
  absorb in one place, and the new material is mostly pre-computed rather than live."
- Concrete defects named. Clarity: the reveal is "a wall of text" (fold the reading and the disclaimer behind
  toggles); the lines are explained only in the prose, not on the figure. Interactivity: no way to clear the
  answers; width is not under the reader's control.
- For 9.5, in its order: a live width control that shows Q; 16 and 20 rows registered beforehand; the mean free
  path measured; a cleaner error for B.

All six items were done in the same pull request (commit 25288d2); see `runs/2026-12-13_width_lab.md`.

## Round 2, commit a1c45c4 (both stages, reworked page)

- Re-ran `--predict2` (C = 2.134 and 1.871 as registered) and the tests (17 passed); confirmed the measured means
  2.072 and 1.860, C's z of -1.8 and -0.6, A and B failing at both widths, the collision share of about 10.5%, and
  B's fully correlated error still at 8.2 standard errors.
- Findings: two P3. The live Q appears only after the long average has begun and wanders, so "the educational
  payoff is delayed relative to the pre-computed laboratory"; a reader who opens every panel "still meets a long
  block of text. Acceptable; not a defect in the short reveal path." No P0 or P1.
- **Scores, "same yardstick as the first answer in this chat": pull request 9.6. Educational value of the project
  9.1** (accuracy 9.2, honesty 9.3, clarity 9.0, interactivity 8.9, "held below 9.2 only by the slow settling of
  live Q").
- Still missing for 9.5: a kinetic prediction of the four Q values (and the wide registered ones) from the measured
  mean free path, written down before any further run; faster live feedback (the reader's live Q drawn as a point
  on the Q-against-width picture, or the pre-computed profile shown while the live average builds); a one-click
  comparison of the live Q with the laboratory's four points.

Done afterwards in the same pull request: the reader's live Q is drawn on the stage 2 picture and compared in the
caption with the pre-computed runs of that width (once the matching question has been answered). Not done: the
kinetic prediction, which is research, not page work.
