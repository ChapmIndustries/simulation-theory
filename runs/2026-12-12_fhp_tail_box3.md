# The box law of the stress tail, re-tested: fixed window, fresh seeds, three boxes

Run 2026-12-12 (18:04 ET hourly run, Claude). Script `experiments/fhp_tail_box3.py` (which reuses the theory, start
state and kernel of `experiments/fhp_tail_box.py`), tests `tests/test_fhp_tail_box3.py`.

**This file was first committed with the plan only, in the same commit as the script and before any run on the
registered seeds. Results and reading are added below afterwards.**

## Plan (registered)

The full registration is the docstring of the script. In short:

- Why: the first registered test (`runs/2026-12-12_fhp_tail_box.md`) was mixed. Its primary test, the difference
  between a 128 box and a 64 box over lags 32..256, gave 0.61 ± 0.31 of the predicted difference (MISMATCH).
  Looking afterwards, the shortfall sat at lags 32..63. A window picked after seeing data proves nothing, so the
  window 64..256 is tested here on data nobody has seen.
- Prediction: unchanged, no free parameter, nothing tuned after the first test.
- PA (primary): L = 128 minus L = 64, lags 64..256, as a multiple RA of the predicted difference. Prediction 1.
  Half-width must be at most 0.3.
- PB (second ratio): L = 192 minus L = 64, same window. Prediction 1. Shares the L = 64 data with PA.
- Reading rule unchanged: SEEN if the 95% interval excludes 0 and contains 1; ABSENT if it contains 0 and excludes
  1; MISMATCH if it excludes both; UNDECIDED if it contains both.
- Cancellation diagnostics, fixed in advance: C2, the shape of the difference over four bands of the window
  (chi-square, 3 degrees of freedom, pass if p >= 0.05); C3, the amplitude on lags 64..127 against 128..256 (pass
  if the interval of the difference contains 0). A result is "clean" only if both pass. The differences below the
  window (lags 8..31 and 48..63) are printed but are not gates: the first test already showed them non-zero, which
  is why the window starts at 64, and the claim is limited to lags from 64 on.
- Size: 5,800 seeds at L = 128 (new seeds 20000..25799), 9,400 at L = 64 (30000..39399), 1,500 at L = 192
  (50000..51499), 4,000,000 ticks each: 6.7 x 10^10 ticks. Expected half-widths 0.29 (PA) and 0.39 (PB).
- Seen before the registration: all of the first test, including its data on this window (0.79 ± 0.39); the
  scatter of the new amplitudes on the first test's data (for sizing); kernel timing. No registered seed was run.

## Amendment 1 (about 19:30 ET, run in progress, no kernel loaded, no result computed)

Grok reviewed the registration and asked for no change
(`docs/reviews/REVIEW_TailBoxRetest_Grok_2026-12-12.md`). ChatGPT asked for five
(`docs/reviews/REVIEW_TailResult_Retest_PR39_ChatGPT_2026-12-12.md`), all adopted; seeds, window, estimators and
numerical gates are untouched:

- The second ratio counts as confirmed only if its own diagnostics pass (the registered overall line is still
  printed; the amended line is the one we stand on where they differ).
- The replay audit G1 is enforced: the analysis will not load a kernel before the audit exists and has passed.
- Wording: passing C2 and C3 means the diagnostics detected nothing. It is not proof that the transient cancels,
  and a contamination proportional to the template would pass both. "Clean" is an operational label.
- Per-seed band means and early/late amplitudes are published so C2 and C3 can be recomputed.
- Templates are recomputed and compared with the cache before analysis; bad inputs raise an error.

## Amendment 2 (about 19:55 ET, run in progress, no kernel loaded, no result computed)

A second ChatGPT review (relayed by the 19:04 ET hourly run for pull request 40) asked for more pre-specified
output. Added as reports fixed in advance, no new gate: separate verdicts for detection, amplitude and control;
a joint chi-square test of the two ratios with the covariance from the shared 64 box; the secondary window
96..384 with scaled and unscaled templates. "No free parameter" in the plan above should read "no parameter
fitted to the tail data".
