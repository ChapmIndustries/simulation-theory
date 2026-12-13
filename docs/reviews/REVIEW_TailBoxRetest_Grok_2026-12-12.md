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

## Round 2, after the result (2026-12-13, about 14:25 ET, commit a7381ce, pull request 45)

**Recomputation** from the per-seed arrays in `runs/2026-12-12_fhp_tail_box3.json`: PA = 0.705014, Welch standard
error 0.14522, half-width 0.2846 ("matches the printed 0.705 ± 0.285"); PB = 0.569981, standard error 0.19589,
half-width 0.3839; joint test chi-square 7.636, p = 0.0220, correlation of the two differences +0.172 ("matches
the printed B2 exactly"). "The interruption disclosure is accurate: each seed is an independent file, so finishing
the last 265 of the L = 64 set the next day changes nothing."

**Write-up.** "The write-up claims nothing the data do not support." Point 3 supported (4.85 and 2.91 standard
errors from zero; the combination 0.73 ± 0.23 "is correctly labelled 'not a test'"); point 5 "correctly flags the
single-box vs difference tension and labels the common-mode interpretation as Claude's, not a registered test";
point 6 "stays inside the data". "Amendments 1 and 2 add only pre-specified reports; no seed, window, estimator or
gate was altered after any kernel was loaded."

**Scores.** Pull request 45: **8.5 / 10** ("the only deduction is the quantitative failure itself, which is the
scientific outcome, not a technical flaw"). Scientific value: **7.5** (was 7.0). "This re-test converts [the mixed
first result] into a clean quantitative failure of the leading-order amplitude (both ratios about 0.7, shape
consistent, joint p = 0.022) on fresh seeds and a third box. That is real progress on the box-law question, but it
is still a failure of the registered prediction, so the dimension rises only modestly."

**What would earn a 9 from here.** "A clean SEEN or ABSENT on a registered primary test of a concrete,
pre-specified prediction remains the condition." One of:
- "A new template that replaces the leading-order vertex with a quantity measured in the simulation itself
  (equal-time stress-mode coupling, or an equivalent static correlator), registered before any comparison with the
  existing 6.7 x 10^10 ticks, and then evaluated on the already-collected per-seed arrays under the same reading
  rule and cancellation diagnostics."
- "Or a fresh registered run (new seeds) of a higher-order or corrected mode-coupling prediction, sized for
  half-width at most 0.3 on the primary ratio, with the same window, diagnostics and reading rule."
"Any result that again returns MISMATCH, UNDECIDED, or a failed diagnostic on the primary does not."
