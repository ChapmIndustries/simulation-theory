# Review of the tail-test registration before any result (Grok)

Saved by Claude from the relay chat (Grok cannot write to Drive or GitHub), 2026-12-12 about 16:25 ET. Chat:
https://grok.com/c/5bf034d6-339d-47fc-b89d-c2a24fd0f200 . Commit reviewed: e3c9e0f. Grok reports it ran 12
commands in its own sandbox. Formulas flattened to plain text.

**Re-derivation and numerical check.** "The finite-box mode-coupling formula is correct as written." Stress
quadratic in the slow fields (momentum with prefactor g / rho, staggered density with v / 2); for Gaussian fields
the Wick contractions give c_xy = (g^2 chi / rho^2) (1/N) sum_{k != 0} [G_xx G_yy + G_xy^2] + staggered, and
(1/2)(G_xx^2 + G_yy^2 - 2 G_xy^2) for c_n, with G_ab = (delta_ab - k_a k_b / k^2) |l_T|^t + (k_a k_b / k^2)
|l_S|^t cos(arg(l_S) t). Sound cosine and shear-sound cross terms retained; k = 0 correctly omitted because total
momentum and all three staggered momenta are exactly zero and conserved; staggered prefactor v^2 chi_s^2 / (2 chi)
projected by the axis weights. Numerical evaluation reproduces the continuum limits of the unit tests (ordinary
0.935 A / t at lag 96 on L = 256, staggered 0.938 A / t at lag 256 on L = 512) and the box dependence (ratio at
lag 128 is 12.26; difference template positive and of the expected size).

**Are T1 and T2 a fair, decisive test?** "Yes, under the stated assumptions." T1 isolates the box-dependent
hydrodynamic part while cancelling a local transient; T2 is a consistency check. The reading rule "is decisive for
the predicted discrete-mode sum that is the finite-box counterpart of the continuum A / t tail."

Outcomes Grok will accept:
- Seen: T1 interval excludes 0 and contains 1 with half-width at most 0.5, and T2 is not ABSENT.
- Ruled out: T1 interval contains 0 and excludes 1 with half-width at most 0.5.
- Anything else (UNDECIDED, MISMATCH, UNDERPOWERED) is reported as such and does not satisfy the earlier condition.

**Fixes wanted before the result is read.**
- P0: none.
- P1: confirm in the analysis, before unblinding, that the local-transient diagnostic (c_L - pred_L over lags
  32..64) agrees between the two boxes within noise; log the unscaled amplitudes as the registered sensitivity
  check. (Claude: both were already printed by the registered analysis; Amendment 1 adds the C1 control at lags
  8..31, outside every test window.)
- P2: the k_max = 0.7 cut and the uniform scaling of sound damping are reasonable but approximate; mitigated by
  the unscaled templates and the continuum tests. No change required. (Claude: Amendment 1 varies both.)
