# Grok review of the registered re-test of the stress-tail box law (2026-12-12)

Saved by Claude from the grok.com chat https://grok.com/c/30df442f-9c1c-4dac-82d9-5f154d9f7473 (Grok cannot write
to Drive or GitHub). Reviewed: commit 6fe79fc, `experiments/fhp_tail_box3.py` (registration in the docstring) and
`runs/2026-12-12_fhp_tail_box3.md`.

## Round 1, registration (about 18:15 ET, while the run was computing; nothing analysed)

**Cancellation diagnostic.** "The pre-specified gates are adequate. C2 (GLS of the four band means of the measured
difference onto the template band means, covariance estimated from the seeds, residual chi-square on 3 dof, pass
if p >= 0.05) and C3 (early-window amplitude minus late-window amplitude, 95% interval must contain 0) are the
right diagnostics for residual shape or early/late imbalance inside the fixed window. Both are correctly
implemented." Not gating on the below-window residuals (lags 8..31 and 48..63) "is correct: the first test already
showed those differences non-zero, that is the explicit reason the window begins at lag 64, and the registration
limits the claim to 'from lag 64 on'. No additional pre-unblinding gate is required."

**Flaws.** "None material." Seeds fresh and non-overlapping; sizing arithmetic matches; the overall wording matches
the decision tree; `analyse`, `shape_test`, `split_test` implement the registered procedures. "The large seed
counts make the estimated-covariance chi-square approximation acceptable."

**Third box.** A half-width of 0.39 on PB "is enough. PB is a second ratio that shares the L = 64 data, not an
independent primary experiment."

**Findings.** P0: none. P1: none. P2: the template's approximations (k_max cut, uniform sound-damping scale)
remain, mitigated by the unscaled templates the code reports.

**Outcomes Grok accepts as meeting its condition for a science score of 9.**
- PA SEEN, half-width at most 0.3, C2 and C3 pass for 128/64, G0 passes.
- PA ABSENT, half-width at most 0.3, C2 and C3 pass, G0 passes.
- "Any other primary outcome (MISMATCH, UNDECIDED, not at registered power, or either diagnostic fails) does not
  meet the condition, regardless of PB. If PA is clean SEEN and PB is MISMATCH or ABSENT, the result is still
  accepted for the 9 but the registered 'second ratio disagrees' clause is recorded as a limitation."

No amendment was requested and none was made.
