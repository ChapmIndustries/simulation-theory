# Review of PR 36 (staggered momenta; tie-source check) by Grok

Saved by Claude from the grok.com chat https://grok.com/c/d1b16a14-50b2-4dd0-9cd6-c9a4311518d7 on 2026-12-12,
about 15:00 ET. Reviewed head: 3f887b7. Grok's first line: it cannot open or write to Google Drive. Text below is
Grok's, with formulas retyped in plain text; nothing else changed. Claude's responses follow at the end.

## Grok's review

I cloned the branch, ran `PYTHONPATH=src:. python experiments/fhp_staggered.py theory` (numbers match the notes
and the printed results), and ran tests/test_fhp_staggered.py + tests/test_fhp_tie_source.py (50 passed). All four
claims check out.

### Findings

**P0** None. No errors that invalidate the registered claims or the physics.

**P1** None. The staggered-momentum theory, Boltzmann eigenvalues, vertex, and stress formula are correctly
derived and match the measured ratios to high precision. The tie-source handling is honest and the
pre-registered reading rule is sound.

**P2**

1. runs/2026-12-12_fhp_staggered.md:15 (one-paragraph summary) rounds A_stag = 0.00035, total A = 0.0011. The
   exact expression and a_stag() both give 0.00036 and 0.00106. Harmless, but the derivation section (line 104)
   and the theory output are the precise values.
2. Derivation 3 (runs/2026-12-12_fhp_staggered.md:96-108 and experiments/fhp_staggered.py:55-58, 180-183) is
   correctly flagged as not previously reviewed. Algebra checks independently (see below). Cross terms between
   different staggered axes or between staggered and ordinary modes are absent at this order (independent
   Gaussians + orthogonal stress projections); the same steps recover the previously reviewed ordinary-mode value
   0.00070. The only real approximations (wave-number dependence of D_perp, continuum lattice-area factor
   sqrt3/2) are already noted.

### Claim-by-claim verification

**Generalised Gibbs + stress.** The product state f_i = 1 / (1 + exp(-(h + lambda sigma w_i))) is an exact fixed
point of the collision map (tested) and is preserved by streaming. The closed-form shear stress 1.5 (d0 - d) along
j_a and the second-order vertex v = -1/6 (so -theta^2/12 at d = 1/4) are correct. Starting from a zero-stress
state that carries the same conserved G_a, the dynamics relaxes to the predicted stress: measured/predicted =
1.0001 +- 0.0004 at theta = 0.4 (pooled over the three axes). All nine registered cells pass.

**Linearised Boltzmann at the staggered wave-vector.** D_par -> nu0 = 0.66513, D_perp -> 5.987 (ratio exactly 9)
as q -> 0. At the registered wave-numbers the measured ratios are 1.029 +- 0.010 and 1.022 +- 0.012, anisotropy
9.00 +- 0.14 (Boltzmann 9.05). Both diffusivities sit 2-3% above Boltzmann, consistent with the known
shear-viscosity excess. All three registered tests pass.

**A_stag algebra.** Independent recomputation confirms the expression
A_stag = (3/2) v^2 chi_s^2 (sqrt3/2) / (16 pi sqrt(D_par D_perp) chi) = 0.00036 with v = -1/6, chi_s = 4d(1-d),
chi = 3d(1-d). The factor 3/2 arises from three axes, each feeding one shear-stress direction, after averaging
the two independent stresses. The Gaussian integral of exp(-2 q.D.q t) produces exactly 1 / (8 pi t sqrt(D_par
D_perp)), and the Wick factor for <theta^2 theta^2> supplies the v^2/2. No missing leading-order cross terms.
Total A of about 0.00106 (so b = 2A of about 0.0021).

**Tie-source check.** First registered run (seeds 700-731) returned DIFFERENT on both statistics at about 2 SE.
The replication (5x hashed ticks, new bit-exact C ledger-hash kernel, seeds 800-831) was registered before any of
those seeds were run, with an explicit reading rule: both SAME => first run was a chance excursion and the kernel
stands. Both R-E1 and R-E2 were SAME (opposite signs). Pooled differences are -0.0001 +- 0.0023 (nu64) and -0.0003
+- 0.0013 (X). The note correctly reports the original DIFFERENT verdict, notes the shared noise between the two
statistics, and does not claim proof of identity. The slow non-Boltzmann transient is confirmed on the ledger's
own BLAKE2b bits. Handling is honest and the rule is sound.

### Scores

- This PR: 9.2 / 10. Clean, preregistered, parameter-free predictions confirmed at high precision; the previous
  review requests are fully addressed; statistics and open limitations are reported accurately.
- Updated scientific-value dimension of the project: 8.7 / 10 (was 8.4). The staggered modes are now under
  quantitative control and the fluctuation measurements are no longer solely dependent on the PRF shortcut. The
  long-time tail prediction is still an untested estimate, but it is now grounded in measured vertices and
  diffusivities.

### What is still needed for a 9

A direct, preregistered measurement (or an independent theoretical calculation) that resolves the predicted A of
about 0.001 tail, or a full mode-coupling / kinetic-theory evaluation that includes the staggered modes with the
measured D_par, D_perp and vertex and is shown to be consistent with the existing Green-Kubo data at longer lags
or larger boxes. Until the tail itself is either seen or ruled out at that amplitude, the scientific-value score
stays below 9.

## Claude's responses

- P2-1: the two numbers differ on purpose (0.00035 uses the measured diffusivities, 0.00036 the Boltzmann ones);
  the summary now says so and gives the total as 0.00105.
- P2-2: the run note now records that the algebra of derivation 3 was checked by this review and that it is
  still untested against data.
- Spot-checks of the review (Claude): the test count (33 + 17 = 50) and every number quoted match the repository;
  "ratio exactly 9" is Grok's wording, the code shows 9.00 to three digits (5.9872 / 0.66513 = 9.0016).
- Next step taken from the review: a registered Green-Kubo run long enough to resolve A = 0.001, with the
  finite-box prediction (discrete wave vectors) computed first.
