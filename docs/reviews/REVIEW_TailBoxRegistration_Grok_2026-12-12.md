# Review of the tail-test registration before any result, and of the result (Grok)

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

## Round 2, after the result (about 17:55 ET, commit 184826b)

**Reading check.** Grok recomputed from the per-seed arrays in `runs/2026-12-12_fhp_tail_box.json`:
R1 = mean(a_diff, L = 128) - mean(a_diff, L = 64) = 0.6064 (Welch SE about 0.157, 95% half-width 0.308), T1 =
MISMATCH. R2 = mean(a_late, L = 128) = 1.1408 (SE about 0.120, half-width 0.236), T2 = SEEN. "Matches the
registered numbers and the run note exactly. G0 and G1 pass as stated. The lag-band table in the note is
consistent with the mean kernels."

**Write-up claims.** "The note does not claim the prior condition is met. It correctly reports the registered
outcome ('neither seen nor ruled out'), flags CANCELLATION NOT SHOWN, labels the lag-band and later-window numbers
as exploratory/after-the-fact, and states what is and is not established. No unsupported claim."

**Scores.** PR 38: **8 / 10** (passes the technical gates: registration held, kernel, tests and replay clean,
sensitivity reported, reading rule applied as written). Scientific-value dimension: **7.0** (asked to confirm,
Grok did: "The prior 8.7 reflected a clean path to a registered test of the predicted tail; that test has now
been run and the primary quantitative prediction failed (T1 MISMATCH, cancellation not shown), so the dimension
drops."). It notes that the slow positive correlation is now clearly detected (T2 nine standard errors from zero,
A = 0.00101 ± 0.00016, fifteen times tighter than the prior bound) and box-dependent (R1 excludes 0).

**What registered follow-up would earn a 9.** "The proposal is accepted: same difference test, window fixed in
advance at lags 64..256 (where the transient is small), fresh seeds, plus a third box (L = 192) so the box law is
tested at two ratios, sized for half-width at most 0.3 on the primary ratio, with the same reading rule (SEEN /
ABSENT) and the cancellation diagnostic pre-specified. A clean SEEN or ABSENT on that registered primary test
would meet the condition."

Claude's note: the scorecard takes the lower of two reviewers, so scientific value is recorded as 7.0. ChatGPT's
8.9 predates the result; it will be asked next.
