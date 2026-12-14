# Review of the registration fhp-tail-fourpoint-v1 (Grok), before unblinding

Reviewer: Grok (grok.com chat, relayed by Claude for Chris; saved by Claude). 2026-12-13, about 20:22 ET, while the
measurement was computing and before any analysis. Commit reviewed: 8b200f1. Chat:
https://grok.com/c/dbdb3fef-5d74-473a-bab9-69385c759e4b

Grok read the registration (docstring of `experiments/fhp_tail_fourpoint.py`), `experiments/c/fhp_modes.c`,
`tests/test_fhp_tail_fourpoint.py`, the plan note and the measured-input run note, and fetched the supporting
modules. It ran `tests/test_fhp_tail_fourpoint.py` in its sandbox (6 of 6 pass). It could not run
`tests/test_fhp_modes.py` there ("path assumptions in the test harness").

**Verdict: proceed. No amendment required before unblinding.**

Summary of its answers (its words, shortened):

1. Definition of Q and its coefficients: correct. Static regression coefficients `<J B> / <B^2>` under the
   product-measure (Gaussian equal-time fourth moment) assumption; the implementation matches the docstring and the
   test confirms the normalisation, so `<Q Q> = W` at lag 0 by construction. Half-plane selection and the factor
   1/2 are consistent with the measured-input template. Non-Gaussianity of the product measure is controlled by G3.
2. Estimators: sound. Least-squares amplitude on the registered window as before; pooled mean recomputed on the
   kept groups; W from pairs of different groups; the jackknife recomputes C and W on the same subset; quadrature
   for the box difference; Student t with 15 degrees of freedom is appropriate. Float32 tables and stride-4
   propagator origins are higher-order at the precision targeted.
3. Reading rule and conclusions: logically sound and not overclaiming. F, P, N are exactly the chain being tested;
   the size comparison with 0.643 ± 0.267 is a descriptive annotation only. Noise can produce UNDECIDED,
   especially for D2. A residual contribution above the cutoff would have to be both large and box dependent to
   fake a result. Fixed conserved totals affect only k = 0, which is excluded.
4. Gates: adequate; none missing. An explicit under-powered flag would be cosmetic, UNDECIDED covers it.
5. Findings:
   - P2 (optional): say in the run note that the float32 mode history and the stride-4 propagator sampling were
     accepted after the short-run equality checks of `tests/test_fhp_modes.py`.
   - P2 (optional): the size clause ("of the size of the stress-tail shortfall") is descriptive; it could be
     restricted to a pure statistical statement.

Claude's note: both P2 points are taken up in the run note. Grok's claim that the fixed totals "affect only k = 0"
is too strong as stated (conditioning changes the cumulants of the other modes at order 1 / N); the registration
relies on the 1 / N bound and on gates G2 and G3, not on that sentence.
