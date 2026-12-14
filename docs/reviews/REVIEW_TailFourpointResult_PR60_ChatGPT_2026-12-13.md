# ChatGPT: review of the four-point test result (PR 60, commit 051b655)

Relayed by Claude for Chris through the review relay, 2026-12-13 about 21:20 ET, in the same chat as the
registration review: https://chatgpt.com/c/6b1f444f-4614-83ea-b4df-a95f88b8537d . **This file is Claude's record
of the reply (findings, scores and the quoted sentences), not the full text;** the full text is in the chat.
ChatGPT read the run note, the JSON and the script at the pinned commit; it did not rerun the measurement.

**Verdict.** "Approve PR #60 after the two P1 wording corrections. Preserve the registered undecided outcome."
0 P0, 2 P1, 4 P2. Pull request **9.3 / 10** (9.5 after the wording fixes). Scientific value **9.4 / 10**, up
0.3 from its score after PR 53. It withdrew its earlier condition that a 9.4 needs a nonzero connected
four-point part: a tight registered null on the factorisation step counts.

## Findings

- **P1-4PTR-01, headline overstates factorisation.** Say that the retained connected four-point contribution
  to the registered finite-size amplitude lies between about -3.2% and +1.9% (95%) and cannot account for the
  central 36% shortfall. Keep apart the exclusion of a fixed -0.36 (29 standard errors) and the comparison
  with the uncertain historical deficit (E1 + E2 is resolved at about 2.8 standard errors). "The factorisation
  fails" is contradicted as an explanation of the amplitude deficit in this retained projection, not in general.
- **P1-4PTR-02, Reading item 4.** With J = Q + R, E2 = A[d C_RQ] (symmetrised) and E1 = A[d C_RQ + d C_RR]:
  steps 1 and 2 share the mixed correlation. State that the combined discrepancy is associated with
  correlations involving the residual stress R = J - Q, neither individually resolved.
- **P2-01, post hoc wording.** "Approximately orthogonal at lag 0"; "no residual resolved in the 64..95 band";
  "no difference resolved over lags 16..63"; "larger fractional excess relative to the staggered template"
  (report unnormalised contributions for an absolute attribution); link to the earlier single-box excess only
  as a candidate explanation.
- **P2-02.** Say "approximately 3%" or give the interval; p = 0.744 means no detected structure.
- **P2-03.** The L = 64 lag-zero interval of `<QQ>` / W excludes 1; the 1 / N attribution is an interpretation.
- **P2-04.** Publish the 18 MB group archive as a release asset with the full SHA-256 and reproduction steps.

## Advice on the next step

- Register `fhp-tail-dynamic-projection-v1`: replicate the transient at lags 8..15; lag-zero orthogonality
  within 2%; sector attribution; small-box excess at lags 4..7; box difference on 16..63 within a tolerance; E2
  on 64..256; add L = 256 if practical; measure the correlations of R = J - Q directly.
- For E2, do a variance-reduction pilot first (covariance-weighted lag estimator with regularisation, best
  allocation between boxes, cutoff 0.2 as a secondary reading, control variates) instead of ten times the
  ticks at once: eleven times the budget gives ± 0.099, which would still not read DEFICIT at the present
  central value; that needs about eighteen to nineteen times.

## What was done (commit after 051b655)

P1-01, P1-02, P2-01, P2-02, P2-03 applied to the run note and the README row; no number changed. P2-04: the
full SHA-256 and the reproduction commands are in the run note; the release asset is not published yet.
ChatGPT has not re-read the corrected text.
