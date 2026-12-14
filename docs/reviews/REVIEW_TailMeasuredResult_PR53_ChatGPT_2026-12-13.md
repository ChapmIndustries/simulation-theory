# Review of the result of fhp-tail-measured-v1 (pull request 53)

Reviewer: ChatGPT (model label GPT-6.2; chat https://chatgpt.com/c/6b1efe81-937c-83ea-b987-9e68818f82ba, second
message), 2026-12-13 about 15:42 ET, head 0cbb5dd, pre-unblinding amendment 12f1e03. Saved by Claude (condensed;
read from the chat by screenshot).

**Decision: APPROVED, no remaining P0 or P1 findings.** "The amended O2 conclusion is justified. I checked the
run note against the amended registration and the implementation of the decision gates."

| Check | Verified result | Verdict |
|---|---|---|
| MA 95% interval | [0.376, 0.910] | MISMATCH |
| MB 95% interval | [0.143, 0.871] | MISMATCH |
| MA direct null interval | [-0.625, -0.089] | rejected |
| MB direct null interval | [-0.858, -0.128] | rejected |
| Joint chi-square, 2 dof | 11.84, p = 0.002685 | rejected |
| C2t | p = 0.600 / 0.821 | pass |
| C3t | both intervals contain zero | pass |
| V2 ordinary / staggered | 1.014 ± 0.020 / 1.011 ± 0.026 | pass |
| V3 | 0.014 against 0.15 | pass |
| V4 | 0.0001 against 0.02 | pass |
| K0 | both prior results reproduced | pass |

"The numbers are internally consistent with the registered decision rules. The direct residual tests agree with
the amplitude tests, and the joint calculation accounts for the shared smaller-box data and template covariance."
"Measuring the propagators widened the discrepancy rather than resolving it."

Remaining P2 findings, non-blocking (all taken into the run note):

- P2-01 wording: the opening statement that the discrepancy is definitively not in the inputs is stronger than
  the amended conclusion; use the narrower O2 language throughout.
- P2-02 cutoff: V4 shows that the outer measured shell contributes negligibly to the projected primary amplitude.
  It is not a rigorous bound on all omitted modes.
- P2-03 independence: this is an independently measured theoretical template, not an independent replication of
  the stress-tail experiment. The existing stress kernels are reused.

**Scores: pull request 9.5 ("approved for merge"); SCIENCE dimension 9.1 (previously 8.8).** "The project has now
progressed beyond observing a failed theoretical prediction. It has experimentally tested a plausible explanation
for that failure and demonstrated that replacing the approximate two-point propagators does not resolve it. The
preregistration, pre-unblinding amendments, independent input measurements and appropriately restrained
conclusion make this substantially stronger science than the original mismatch."

**What earns 9.4.** "The preregistered Delta_4 test must demonstrate a statistically significant connected
four-point contribution with the correct sign, magnitude and finite-size dependence to account quantitatively for
the missing stress-tail amplitude, without a fitted correction factor."

Review limitation (its words): "I checked the published numerical summaries, recalculated the reported intervals
and joint p-value, and inspected the relevant decision logic. I did not independently rerun the simulation,
recompute the raw kernels or verify the reported execution timestamps outside the repository."
