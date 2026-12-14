# Grok: review of the four-point test result (PR 60, commit 051b655)

Relayed by Claude for Chris through the review relay, 2026-12-13 about 21:20 ET, in the same chat as the
registration review: https://grok.com/c/dbdb3fef-5d74-473a-bab9-69385c759e4b . Grok cannot write to Drive or
GitHub; Claude saved the reply. The reply is given as received, lightly reformatted; its last line was cut off
on the page.

**Ran** from the cloned branch `claude/project-thread-m96bhy` (repo root):
`PYTHONPATH=src python3 -m pytest -q tests/test_fhp_modes.py tests/test_fhp_tail_fourpoint.py`: 13 passed in
77 s (gcc and numpy present).

**(1) Claims against the registered rule.** The one-paragraph result, Reading items 1 to 6, Limits and Next stay
within the registered (and Amendment 1) rules. Registered overall is exactly "no conclusion on the box
difference". Amended overall is exactly "undecided: no exclusive localisation". Numbers match the JSON and the
printed analysis lines to the reported precision: E3 = -0.007 ± 0.026 (ZERO), E2 = -0.177 ± 0.328 (UNDECIDED),
E1 = -0.173 ± 0.424 (UNDECIDED), E1 + E2 = -0.350 ± 0.269, R_JJ = 0.643 ± 0.268, single-box S3 - 1 =
+0.002 ± 0.012 and +0.003 ± 0.013 (ZERO). All gates pass. No number or conclusion is stronger than the
registered reading rule permits.

**(2) Exclusion of a shortfall-sized connected four-point part; E1 + E2.** Justified. E3 = -0.007 ± 0.026
excludes a connected residual of size -0.36 by about 13.7 standard errors (the note's "more than twenty" is a
mild overstatement; see P1). E1 + E2 = -0.350 ± 0.269 is correctly identified as the earlier JJ result restated:
the identity R_JJ - 1 = E1 + E2 + E3 holds exactly on the new template, E3 is consistent with zero, and the
error is essentially that of the long-run kernels.

**(3) Post hoc subsection.** Properly labelled, confined to lags 4 to 50 (outside the registered window), notes
that the excess is box-independent on 16..63 and therefore cancels in the difference, and explicitly withholds
any mechanistic claim. The suggested follow-up is correctly marked as needing its own registration.

**(5) Scores.** This pull request: **9 / 10**. "Clean registration, Amendment 1 adopted before unblinding,
analysis and note match the rule, tests green, honest reporting of the noise under-estimate." Scientific value
of the project: **still 9 / 10**. "The result cleanly rules out the four-point factorisation of the retained
slow modes as the source of the shortfall (a genuine tightening of the earlier 'quadratic Gaussian
approximation is inadequate'). It does not yet localise the remaining deficit between steps 1 and 2. A 9.5
needs either (a) a decisive registered resolution of E2 vs E1 at the ~0.1 level or (b) a controlled
demonstration that a time-dependent staggered coupling accounts for a box-dependent piece past lag 64."

**Findings.** P0: none. P1: in Reading item 1, "excluded by more than twenty standard errors" should be "more
than thirteen" (0.36 / 0.026 = 13.7). P2: the factor-of-three under-estimate of the stress-projection noise is
already noted honestly in the run note (line cut off on the page).

## Claude's check of the P1

Not adopted as written. The ± 0.026 is a 95% half-width (t with 15 degrees of freedom, 2.131), so one standard
error is 0.0122 and a fixed -0.36 is about 29 standard errors away (ChatGPT's result review gives the same 29).
Grok divided by the half-width. The run note now states the half-width, the standard error and the count
explicitly, so the reader cannot make the same slip.
