# Review of the registration fhp-tail-measured-v1 (before unblinding)

Reviewer: ChatGPT (model label GPT-6.2; chat https://chatgpt.com/c/6b1efe81-937c-83ea-b987-9e68818f82ba),
2026-12-13 about 15:22 ET, commit ed2aa98. Source-level review; it did not run the tests. Saved by Claude
(condensed, findings and scores verbatim where quoted). Asked before stage 2 was run and before the `inputs`
report existed.

**Decision: "Amend before unblinding." No P0.** "This is a scientifically worthwhile experiment. Replacing the
Boltzmann propagators with independently measured propagators is precisely the kind of controlled investigation
the previous quantitative failure warranted. However, the experiment as registered cannot uniquely attribute a
remaining discrepancy to failed Gaussian factorisation."

| Finding | Priority | Required change | Adopted in Amendment 1 as |
|---|---|---|---|
| MEAS-01 | P1 | Narrow O2's causal inference: the cutoff, completeness of the quadratic projection, higher-order contributions, dynamical vertex corrections and a contamination proportional to the template all remain. Suggested wording: "The discrepancy persists after replacing the Boltzmann two-point propagators with measured propagators. The retained quadratic, Gaussian mode-coupling approximation remains quantitatively inadequate at these lags and box sizes." | A1 (wording taken over), A6 (cutoff gate V4) |
| MEAS-02 | P1 | O1 confuses compatibility with agreement (R = 0.65 ± 0.40 would be SEEN). Require the whole 95% interval inside [0.70, 1.30] for a resolution; otherwise report compatibility. A joint test that does not reject is not evidence of equivalence. | A2 (O1a / O1b) |
| MEAS-03 | P1 | C2 and C3 treat the measured template as exact; V3 bounds amplitude noise, not shape noise; the joint statistic is asymptotic with eight groups. Propagate the jackknife through the diagnostics; test R = 1 directly with the residual instead of relying only on a ratio. The shared L = 64 covariance is correct: keep it. | A3 (C2t, C3t, direct null test) |
| MEAS-04 | P1 | V2 is too weak: pooling hides finite-size effects and a noisy estimate passes because its interval contains 1. Report every box, shell and component; register a tolerance; an inconclusive measurement must not count as verification. | A4 |
| MEAS-05 | P1 | The runs fix particle number, momentum and staggered momenta, so the equilibrium is not strictly a product measure. Expected small; show it. | A5 (order 1/N bound, V1 as the measured check) |
| MEAS-06 | P2 | More synthetic tests (complex correlated propagators, cancelling boxes, vanishing template); publish group summaries and hashes; verify the stress-kernel file against the audited run. | A7 (K0, hashes, two tests) |

**Is the static-vertex identity correct?** "Yes, with the constrained-ensemble qualification." For independent
Bernoulli occupations the connected third cumulant is d(1 - d)(1 - 2d), the Fourier phases cancel, and the overlap
is independent of the wave vector; at d = 1/4, g / rho = 2/9 and v = -1/6.

**Other candidate omissions it checked:** density-density pairs (vanish by symmetry), density-momentum pairs
(vanish by velocity inversion), ordinary-staggered pairs and pairs from different staggered sectors (forbidden by
translation symmetry in the retained sectors), the equal-k restriction (correct for Gaussian contractions). Left
open: the cutoff at 0.7 and connected four-point correlations. Suggested next experiment: measure
Delta_4(t) = <Q(t) Q(0)> - <Q(t) Q(0)>_Wick for the retained quadratic stress projection Q, which tests the
factorisation itself.

**Science score by outcome** (its scale; 8.8 before), assuming the amendments are adopted: O1 quantitative
resolution 9.2; O2 persistent clean mismatch 9.1; inconclusive 8.8; a later direct isolation of the failed
factorisation 9.4. "I do not require a positive prediction to award a score above 9. A well-controlled
quantitative falsification followed by successful isolation of the failed approximation is equally valuable
scientific work." Registration as submitted: 8.5.

**Quantum dimension, asked in the same chat** (walk replicated 5 of 5 on ibm_kingston, PR 42): **9.3**. "The
replication is meaningful: another physical device, unchanged registered criterion, raw counts without mitigation,
and success on every circuit despite increased noise." Below Grok's 9.5 "because both processors belong to the
same hardware family, the circuits remain small and classically simulable, and the experiment does not directly
witness coherence or entanglement. I would award 9.5 for a successful preregistered coherence-sensitive extension."
