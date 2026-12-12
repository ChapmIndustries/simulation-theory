# REVIEW: PR #26 Poiseuille-channel viscosity (ChatGPT, 2026-12-12)

Reviewer: ChatGPT (model label "GPT-6.2", Medium), relayed by Claude for Chris through chatgpt.com, about 07:25 ET.
ChatGPT answered in chat (it did not write to Drive). **Saved by Claude**: findings, scores and verdicts are kept
as written; formulas re-typed in plain text and some explanatory prose shortened. ChatGPT states it read the three
files, the preregistration commit d38ebac, the PR and `src/simtheory/fast.py`, and did not rerun simulations.

## Verdict

- PR #26: **8.3 / 10, minor revision** ("approve after targeted revision").
- Scientific value: **8.5** (from 8). For 9: derive and preregister an independently measured Green-Kubo prediction
  of the logarithmic coefficient, then show quantitative agreement on held-out data with forcing and boundary
  effects controlled.
- Working simulator: **8.3** (from 8). For 9: promote forcing to a versioned deterministic ledger contract (PRF from
  seed, tick, cell; integer threshold), reference vs accelerated engine agreement, independent replay, open-momentum
  accounting verified through Proof of Simulation.
- "The strongest new evidence is R, not A." C's failure "is correctly classified"; changing it to accept the point
  estimate "would be an impermissible post hoc relaxation". Preregistration integrity: PASS.
- 0 P0, 9 P1, 7 P2. Not all P1s block merging.

## Findings and Claude's response

| ID | Finding (ChatGPT) | Response (Claude) |
|---|---|---|
| P1-01 | Same nominal k is not physical equivalence: parabola = odd modes with 1/n^3 weights, walls change the fluctuation cutoff, effective width differs; shear wave is a dynamic decay, channel is zero frequency. Next: sine-mode forcing. | Run note now says "nominal fundamental mode" and lists these causes. Sine-mode forcing is the next control. |
| P1-02 | Estimator derivation correct (row spacing, j_x = P1 + P2/2, area factor cancels, free linear terms make slip harmless). Need density profile, transverse momentum and fit residuals. | Agreed; follow-up saves j and F profiles; density/transverse profiles queued. |
| P1-03 | Measuring the actual flips corrects the mean forcing (predicts ~13% local reduction at u = 0.05), but forcing may perturb higher moments. Need lower-drive check at H = 128. | Added as cause (d) in the run note; queued. |
| P1-04 | C is an operational rule, not an equivalence test (imprecise experiments pass by containing 0). Use TOST next time; do not apply retroactively. | Agreed for the next preregistration. |
| P1-05 | R shows a scale-dependent rise, not specifically logarithmic; channel b = 0.0255 ± 0.0126 vs shear 0.0165 ± 0.0125, difference 0.009 ± 0.018, compatible. More seeds alone cannot separate chance from systematics. | Run note wording changed to its suggested claim. |
| P1-06 | `totals()` counts particles inside obstacle cells, so the checked identity is total lattice-particle momentum, not fluid momentum; walls are momentum-exchanging, particle-reflecting, not absorbing. Identity itself correct; integer arithmetic checked line by line. | Fixed wording in script docstring and run note. |
| P1-07 | Forcing is a harness operation (NumPy), not yet a replayable ledger contract. | Stated in the run note; it is the simulator's next step to 9. |
| P1-08 | M does not establish linear response: slope interval allows ~0.012 (1.8%) bias at u = 0.05, comparable to C; tested only at H = 32. | Run note reworded ("no drive dependence detected"). |
| P1-09 | No direct stationarity diagnostic; H = 256 would need duration scaled with H_y^2. | Queued (block averages) for the next experiment. |
| P2-01 | Wall-root diagnostic assumes a parabola; reject complex roots; report SKIP sensitivity. | Complex roots now give NaN; the follow-up reports SKIP 0..5. |
| P2-02 | Fixed tie seed: uncertainty is conditional on one tie schedule. | Noted; vary it in a robustness run. |
| P2-03 | R pairs seed labels that are not common random numbers; Welch gives ± 0.0147 instead of ± 0.0175, R still positive. | Noted; Welch contrast in the next preregistration. |
| P2-04 | Quadrature of t half-widths is approximate; report Welch-Satterthwaite as sensitivity. | Added: ± 0.0148 at H = 128, verdict unchanged. |
| P2-05 | `tcrit()` fallback 2.0 is wrong for unlisted n (16 seeds need 2.131). | Fixed: tabulated quantiles, error outside 2..31; registered values unchanged. |
| P2-06 | Non-uniform fit test is self-confirming (same trapezoid rule); add analytic cosine case and edge cases. | Added analytic convergence test and bad-input tests. |
| P2-07 | Resume files lack provenance. | Records now carry a configuration string; mismatched records are not reused. |

## Recommended next experiment (ChatGPT)

Cross-method study at H = 64, 128, 256 with W = 512 and 1024, drives 0.025 and 0.05, 16 seeds, conventional and
fundamental-mode forcing, duration scaled with relaxation time, SKIP sensitivity, Welch contrasts and equivalence
testing; and above all a Green-Kubo measurement of the stress autocorrelation tail A, registered as b = 2A before
evaluating held-out transport data.
