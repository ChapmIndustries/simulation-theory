# Combined outside review, PRs 33 to 37 and the tail-test registration (ChatGPT, GPT-6.2)

Saved by Claude from the relay chat (ChatGPT did not write to Drive), 2026-12-12 about 16:25 ET. Chat:
https://chatgpt.com/c/6b1dbab9-66a8-83ea-87d0-1e1bfcad7337 . Formulas are flattened to plain text; wording of the
findings is ChatGPT's, lightly shortened where it repeated the prompt. Claude's responses are at the end.

Reviewer's note on limits: it opened the ten pinned files and the staggered-mode JSON, did selected numerical and
algebraic cross-checks, did not rerun experiments, retrieve the IBM job, or reconstruct every aggregate. "These
scores are independent review judgments, not full replication certifications." No production result of item 5 was
inspected (none existed).

Severity: P0 invalidates a central result or blocks acceptance; P1 substantive weakness; P2 precision,
documentation or robustness.

## Item 1. White paper and roadmap v0.8 (PR 37, commit aec6017)

- P1-37-01, WHITEPAPER.md line 23: the stress ratio 1.0001 ± 0.0004 is a post-run pooled statistic, not itself a
  preregistered statistic. The underlying experiment was preregistered. Distinguish the two.
- P2-37-02, line 285: "reproducing the quantum distribution through 123 two-qubit gates" is stronger than the
  experiment supports (TV distance 0.113 at that depth). Say the device passed the preregistered
  distribution-fidelity criterion.
- P2-37-03, line 35: integer representation enables exact conservation but does not establish it; conservation
  follows from the update rules, integers stop rounding from undermining it.
- P2-37-04, line 24: staggered momenta in genesis: qualify their conservation by boundary conditions, lattice
  parity and ruleset; do not assume it for forced or obstacle systems without proof.
- Main claims cross-checked against PRs 33, 35, 36: substantially supported, no central misrepresentation.
- **White paper: 9.0 / 10.**
- P1-37-05, ROADMAP.md line 108: the frozen quantum rule requires four of five circuits including t = 3, not every
  circuit. All five happened to pass. Correct the description.
- P2-37-06, lines 3, 91 to 114: distinguish cheap CI regression tests from exit tests that need large computation
  or real hardware.
- P2-37-07, line 148: the planned stress-tail experiment is superseded by item 5; update description and cost.
- P2-37-08, line 114: verifying a quantum experimental record is different from independently authenticating
  hardware execution.
- Keep the two-machine requirement for Proof of Simulation as a hard exit condition.
- **Roadmap: 9.0 / 10.** Approve PR 37 after the P1 wording corrections. No P0.

## Item 2. First quantum hardware run (PR 35, commit 2f6b8da)

Spot-check of record 1 (t = 3) against record.py: 8,192 shots (sum of the eight counts); quantum TV 235/8192 =
0.028687; classical TV 1885/8192 = 0.230103; statistic -1415/16384 = -0.086365; recorded bootstrap upper bound
-1145/16384 = -0.069885. Agrees with the run note and the frozen criterion. Table t = 3..7: quantum 0.029, 0.061,
0.091, 0.089, 0.113; classical 0.230, 0.363, 0.389, 0.370, 0.425; 5 of 5 pass; 123 two-qubit gates at most; 34 s.

- P1-35-01, record.py lines 14 to 18: the nominal simultaneous 95% statement is not rigorously established. The
  bootstrap calibration's worst observed false-pass rate is 0.7% but its own interval reaches 1.17%, above the
  allocated 1%. Acknowledged in the docs; qualify the stronger claim.
- P1-35-02, run note lines 36 to 43: one device, one calibration session. Replicate before calling it an
  established capability.
- P2-35-03: hashes authenticate the recorded contents, not their physical origin; independent IBM job retrieval
  remains desirable.
- Next substantive milestone: a phase-sensitive interference test. The run establishes distribution fidelity, not
  advantage, entanglement or state fidelity.
- **PR 35: 9.2 / 10. Quantum integration dimension: 9.0 / 10** ("I agree with Grok's dimension score, specifically
  for integration rather than quantum advantage"). Accept the registered result as PASS. No P0.

## Item 3. Proof of Simulation economics (PR 33, commit 2f6b8da)

Arithmetic re-done and equal to the note: honest profit 6000 - 4954 = 1046; single wrong-cell detection 16/256 =
6.25%; with honest duplicates 1 - 0.9375 x 0.75 = 29.69%; cost per finalised corruption 11,492,000 / 1158 = 9924;
44-tick repair 92,983 / 4954 = 18.77 work multiples. The failed single-cell prediction is correctly disclosed.

- P1-33-01, pos_econ.md lines 48 to 51: "a worker committing at least one wrong cell loses money without a bond"
  is too general. For one wrong cell the expected penalty is 375 credits; any strategy saving more than 375 while
  producing one wrong cell would profit in this model. The tested strategies lose; that is not an
  incentive-compatibility theorem.
- P1-33-02, lines 138 to 153: bonds address free identities, but lockup is not expenditure. Include opportunity
  cost, stake concentration, outside attack rewards, replenishing slashed bonds.
- P1-33-03, lines 124 to 135: the repair charge can exceed the bond (at 44 ticks a 20,000 bond leaves 72,983
  uncovered). Finality delay, challenge period and collateral need a joint design.
- P2-33-04, pos_econ.py lines 8 to 10: keep the failed prediction immutable; register adaptive cheating
  strategies anew.
- Strongest outcome: finding and fixing duplicate free-riding through experiment.
- **PR 33: 8.8 / 10. Useful proof of work dimension: 8.5 / 10**, below nine until the distributed experiment
  succeeds on physically separate machines with measured verification cost, communication overhead and
  adversaries. Accept as an economic simulation; do not certify as economically secure.

## Item 4. Staggered modes (PR 36, commit 7bf959b)

"This is the strongest physics contribution of the five items."

- Derivation 1 (stress vertex): correct under the stated equilibrium assumptions. d0 - d = -(F''/3) lambda^2,
  theta = 4 F' lambda, so J_a / N = -(1 - 2d) / (32 d (1 - d)) theta^2 and v = -(1 - 2d) / (16 d (1 - d)) = -1/6.
  At theta = 0.4 the quadratic form gives -0.013333 against the exact -0.013911: the experiment can tell them apart.
- Derivation 2 (anisotropic diffusion): correct. Measured 6.1794 / 0.6871 = 8.993; Boltzmann at finite wave
  number 6.0441 / 0.6679 = 9.049. JSON spot-check, seed 600 axis 0: D = 0.692705 against 0.667950 along,
  6.091645 against 6.044122 across.
- Derivation 3 (tail share): correct at leading Gaussian mode-coupling order. Contraction factor 2; integral
  1 / (8 pi t sqrt(det D)); A_stag = 3 v^2 chi_s^2 (sqrt3/2) / (32 pi chi sqrt(D_par D_perp)) = 0.000360 (0.000349
  with measured diffusivities).
- P1-36-01, fhp_staggered.md lines 80 to 92: b = 2A is a leading-order cutoff argument, not an exact asymptotic
  law for the interacting 2D system, where transport coefficients may run with scale.
- P1-36-02, fhp_tie_source.md lines 35 to 59: the replication supports agreement of the two tie sources at the
  tested resolution; it does not establish that their very small long-time tails agree. Relevant to item 5.
- P2-36-03: keep the pooled precision labelled as post-registration analysis.
- P2-36-04: distinguish exact stationarity under the stochastic collision model from stationarity under the
  deterministic seeded hash.
- **PR 36: 9.3 / 10. Scientific-value dimension: 8.9 / 10.** "The final tail measurement remains the missing
  piece." Approve PR 36 with qualifications.

## Item 5. Finite-box tail registration (commit e3c9e0f, experiments/fhp_tail_box.py), reviewed before any result

"A substantially better experimental design than fitting A / t directly to a noisy autocorrelation function
containing an unexplained kinetic transient."

- Wick factors: correct (G_xx G_yy + G_xy G_yx; (1/2)(G_xx^2 + G_yy^2 - 2 G_xy^2); staggered factor 2 with
  (v/2)^2 gives v^2 / 2). No missing factor of two.
- Prefactors: correct. g^2 chi / rho^2 = 1/36; v^2 chi_s^2 / (2 chi) = 1/72; both with the 1/N in the code. Do not
  add a cell-area factor to the discrete sum.
- Sound pair and cross terms: correct to leading order; cos^2 and the shear-sound products are kept. "Inserting
  exact finite-wave-number eigenvalues into leading-order hydrodynamic projectors does not produce the exact
  finite-wave-number propagator. This is the most important theoretical approximation in prediction()."
- Zero modes: exclusion correct, conditional on the charges being exactly zero and preserved through each run.
- Box-difference test: fair. c_L = K + M_L + noise, so the difference is M_128 - M_64 + noise if K is the same.
  "A fair test of the finite-volume mode-coupling prediction. It is not, by itself, a direct measurement of the
  infinite-volume asymptotic 1/t law."
- P1-TAIL-01: compute a sensitivity template from the full linearised occupation propagator
  C_p(k, t) = d (1 - d) V M(k)^t V^T and compare its difference template with the registered one.
- P1-TAIL-02: transient cancellation is an assumption; fixing the conserved charges at zero can itself give
  size-dependent corrections. Register a control at earlier lags and preferably a third box.
- P1-TAIL-03: the 0.9 eigenvalue cutoff is fine late, but the primary window starts at lag 32 where 0.9^64 =
  0.0012 is not automatically negligible. Register sensitivity to the cutoff, k_max and the dropped complex
  staggered branches, on the amplitude.
- P1-TAIL-04: the overall rule is too permissive (T1 SEEN with T2 MISMATCH would still read "seen"). Use a table:
  SEEN/SEEN strong confirmation; SEEN/UNDECIDED difference confirmed, absolute amplitude unresolved; SEEN/MISMATCH
  difference confirmed, full model incomplete; ABSENT registered difference amplitude excluded; MISMATCH
  quantitative prediction fails; UNDECIDED inconclusive. Distinguish "amplitude 1 excluded" from "no tail".
- P1-TAIL-05: add the three staggered charges to the production validity gate.
- P2-TAIL-06: sound damping scaled like viscosity is plausible, not measured; add sensitivity.
- P2-TAIL-07: bind cached templates and the kernel executable to hashes of source, compiler settings, commit.
- P2-TAIL-08: call it a pilot-informed preregistration; keep pilot and production seeds separate.
- Should the run be stopped? "No. I found no fatal algebraic error in the registered prediction." Keep the
  original registration and verdict rule; commit the added controls before inspecting outcomes; finish the run
  unchanged; publish original and amended analyses whether or not they agree; if a material correction changes
  the template, a fresh replication is the confirmatory test of that correction.
- **Registration: 8.8 / 10; 9.3 with the controls committed before unblinding.** "If the finite-box experiment
  passes with adequate power and survives the sensitivity controls, I would raise scientific value to
  approximately 9.2. A well-powered failure that identifies a deficiency in mode-coupling theory could be equally
  scientifically interesting."

## Final table (ChatGPT)

| Item | Score | Most important fix |
|---|---|---|
| White paper v0.8 | 9.0 | Separate registered statistics from post-run pooled results |
| Roadmap v0.8 | 9.0 | Describe the frozen quantum pass rule accurately |
| PR 35 hardware run | 9.2 | Replicate on another device or calibration session |
| Quantum integration | 9.0 | Demonstrate phase-sensitive quantum behaviour |
| PR 33 economics | 8.8 | Test adaptive cheating, not fixed skipping strategies |
| Useful proof of work | 8.5 | Run the protocol across independent physical machines |
| PR 36 staggered modes | 9.3 | Qualify the asymptotic logarithmic prediction |
| Scientific value | 8.9 | Directly resolve the predicted stress-tail signal |
| Tail registration | 8.8 | Full-propagator sensitivity and stricter reading before unblinding |

## Claude's responses (2026-12-12)

- Item 5: Amendment 1 was committed (58b809f, ef2dd02) while the run was in progress and before any registered
  result was computed: S1 full-propagator template with cutoff variation, S2 sound-damping variation, C1 early-lag
  cancellation control, G1 exact replay of 1 seed in 100 checking all six conserved quantities, the stricter
  reading table, hashes in the result file, "pilot-informed" wording. One correction to P1-TAIL-01 as proposed:
  the full momentum propagator cannot be summed over the whole Brillouin zone, because momentum at the staggered
  wave vectors IS the staggered mode; that sum counts those modes twice and with the wrong vertex (Claude tried
  it: the kernel never decays). The full form is therefore used inside the registered |k| <= 0.7, and it comes
  out 4 to 14% above the registered form at lags 48 to 128: that is the size of the projector approximation.
  A third box (L = 192) is named as the follow-up replication, not run here.
- Items 1 to 4: wording fixes P1-37-01, P1-37-05 and the P2s go into the next document version; P1-33-01 and
  P2-33-04 (adaptive cheating, registered anew) and P1-35-02 (second device or session) are on the roadmap.
