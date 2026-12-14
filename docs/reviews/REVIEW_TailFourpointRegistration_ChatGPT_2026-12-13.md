# Review of the registration fhp-tail-fourpoint-v1 (ChatGPT), before unblinding

Reviewer: ChatGPT (GPT-6.2, relayed by Claude for Chris; saved by Claude). 2026-12-13, about 20:23 ET, while the
measurement was computing and before any analysis. Commit reviewed: 8b200f1. Chat:
https://chatgpt.com/c/6b1f444f-4614-83ea-b4df-a95f88b8537d . Source-level review of the six pinned files; it did
not run the tests or see any output.

**Recommendation: amend before unblinding; continue the measurement.** 0 P0, 8 P1, 8 P2. Scores: physical
motivation 9.5, experimental design 9.3, projection and normalisation 9.0, estimators 9.1, validity controls 8.2,
registered interpretation 7.2, reproducibility 8.5; registration overall 8.6, "amendment required".

"I found no fundamental reason to abandon the experiment or restart the ongoing measurement. ... the registered
interpretation is stronger than the observables justify."

It confirmed: the bilinears and the one-representative-per-pair rule; the Gaussian variances `(N chi)^2 / 2` and
`(N chi_s)^2` behind the coefficients; that under leading-order mode coupling `<JQ>` and `<QQ>` both approach `W`
("approximations to be tested, not identities"); the pooled sums, pair counts, different-group Wick products, joint
jackknife, quadrature between boxes, 16 groups, the t multiplier and the 10% band ("keep the 10% band; do not
widen it after seeing the results").

## P1 findings (all adopted in Amendment 1)

| Id | Finding | Amendment |
|---|---|---|
| 4PT-01 | A low D3 is about the box difference. It does not show a negative connected four-point part in either box (counter-example: connected part +20 at L = 64 and +9.5 at L = 128 gives D3 = 0.65). | A1: F reworded to the finite-size amplitude |
| 4PT-02 | D2 compares `<JQ>` with `W`, so it mixes steps (2) and (3). Use the exact decomposition `R_JJ - 1 = E1 + E2 + E3`, `E3 = D3 - 1`, `E2 = D2 - D3`, `E1 = A[dC_JJ - dC_JQ]`; compute E2 inside each jackknife replicate. | A2 |
| 4PT-03 | Outcome N does not show that step (1) fails; that needs the stress kernels. Register E1 as a cross-run residual; otherwise say only "if the deficit persists it involves contributions outside the retained projection". | A3 |
| 4PT-04 | The static projection is approximate even for a product measure: the coefficients use the diagonal Gaussian covariance, and 1/N corrections summed over many modes need not be negligible. Call Q the Gaussian-static projection; report the equal-time covariance matrix and the orthogonality residual. | A4 |
| 4PT-05 | G4 gates each box's template; the primary quantity is the difference. Add a gate on the difference template (0.95 to 1.05, cosine at least 0.99). | A5 (G5) |
| 4PT-06 | An amplitude near 1 can hide a residual that changes sign across the window. Register the four bands for E2 and E3 with their covariance and a zero test; word a pass as "the template amplitude agrees within 10%". | A6 |
| 4PT-07 | "Of the size of the shortfall" was a compatibility check that an imprecise result passes. Three-way: compatible / quantitatively accounts for (equivalence test) / different magnitude. | A7 |
| 4PT-08 | The planted-loss test changes the static vertex and fails G3; it does not show P can be detected. Add synthetic cases with lag-zero gates passing: dynamic projection failure, four-point failure, mixed, null. | A8 (the "common box correction" case is not built) |

## P2 findings

| Id | Finding | Handling |
|---|---|---|
| P2-01 | Pooled-mean subtraction has a small lag-independent bias; report sensitivity. | size of the mean term and E3, E2 without subtraction are printed |
| P2-02 | Check the jackknife against regrouping (8 and 32 groups); do not pick the smallest interval. | printed; 16 stays primary |
| P2-03 | Report single boxes symmetrically; the flag looked at L = 128 only. | both boxes, both stresses; flag covers both |
| P2-04 | Staggered conserved amplitudes: a mixture of sectors could leave a persistent part. | every seed starts with all six conserved totals at the same values (tb.equilibrium_zero); stated |
| P2-05 | Report the antisymmetric part of `<JQ>` in time order; do not assert exact time-reversal symmetry at the same tick. | printed per box and on the difference |
| P2-06 | Stride-1 against stride-4 and float against double controls on unregistered seeds. | `controls` command; the float history is compared with direct double sums in tests/test_fhp_modes.py |
| P2-07 | Component-level lag-zero checks with errors; reject missing or inconsistent seed files. | printed; every raw file is validated on load |
| P2-08 | Bind the raw files to a manifest (commit, kernel hash, parameters). | SHA-256 of the raw files and of the kernel source, build flags and commit recorded in the result file; nothing claimed beyond what was recorded |

Also noted by the reviewer: conclusions must stay restricted to the retained modes; intervals of E2 and E3 are
marginal; none of the outcomes would be "a general failure of hydrodynamics or mode-coupling theory", only a
quantitative limit of the leading-order approximation at these densities, lags and box sizes.

Claude's note: spot-checked 4PT-01 (the arithmetic of the counter-example is right) and 4PT-02 (D2 - D3 is exactly
A[dC_JQ - dC_QQ] because the functional is linear). The tolerances of G5 are the reviewer's suggestion, adopted.

## Round 2: Amendment 1 (commit 35aa519), about 20:38 ET, still before unblinding

"Remaining findings: 0 P0, 0 P1." All eight P1 closed. "The direct residual decomposition and joint jackknife are
implemented correctly. The amended outcome wording is substantially more defensible." The five disclosed
deviations are accepted with qualifications:

- (a) the Hotelling band test is an approximate diagnostic, not an exactly calibrated two-sample test: report it so;
- (b) E1's interval below zero shows a negative contribution, not a deficit above 10%;
- (c) the missing common-correction synthetic case is non-blocking;
- (d) dropping the mean subtraction is an acceptable sensitivity check, not an estimate of the centring bias;
- (e) the analysis-time manifest identifies the analysed records, not execution-time provenance.

One qualification left: under outcome N, separate 10% equivalence of E2 and E3 allows a combined deviation of up
to 20%; keep reporting D2 and do not claim combined equivalence unless its own interval supports it.

Revised registration score 9.4 (was 8.6). Source-level approval; it did not run the tests or see raw data.
**"Proceed to unblind."**
