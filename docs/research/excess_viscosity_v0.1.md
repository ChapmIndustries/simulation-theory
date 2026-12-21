# FHP-I excess viscosity v0.1

CC, 2026-12-20. Inputs at 8b68b25. All viscosities use cells squared per tick.

## What needs explaining

WHITEPAPER §4.1 and Appendix A give a long-wave value near 0.704.
At d = 1/4 per channel the Boltzmann value is 64/81 - 1/8 = 0.66512346.
The gap is about 0.03888. The two 2026-12-12 run notes matter here.

- fhp_anisotropy found a directional difference of 0.0403 against 0.0375
  predicted, yet both classes retained positive excesses of 0.0258 to
  0.0306 over their own finite-k baselines. Use zero-wavevector stress.
- fhp_green_kubo found running sums 0.6844 ± 0.0014 at 16 and
  0.6995 ± 0.0021 at 64 (L = 256, 95%). The slope prediction failed.
  The 32..128 fit included transient memory. Flat within errors to 512
  leaves room for weak late growth. The subsequent box-difference failure
  in Appendix A also stands.

These numbers were known during design. A finite-time equilibrium sum
and a wavelength-dependent shear decay are different observables.

## Literature checked

1. Frisch et al., [Lattice Gas Hydrodynamics in Two and Three Dimensions](https://new.math.uiuc.edu/im2008/dakkak/papers/files/fhp1987.pdf),
   §8.2 and Eq. (8.31). Incoming correlations from earlier encounters
   can invalidate molecular chaos even with factorized equilibrium.
   The FHP-I baseline is 1/[12d(1-d)^3] - 1/8.
2. Boghosian and Taylor, [Correlations and renormalization in lattice gases](https://arxiv.org/pdf/comp-gas/9403003),
   §§5.6.2-3, 6.4 and opening of §7. Restricting correlation order to
   two allows interactions between propagating partners. Their simple
   ring approximation drops intermediate interactions. They give FHP-I
   vertices and discuss logarithmic divergence in the ring sum. The
   nearby 5% example concerns 1D3P diffusion, a different coefficient.
3. Brito and Ernst, [Phys. Rev. A 46, 875](https://doi.org/10.1103/PhysRevA.46.875)
   (abstract). Ring collisions connect early departures from exponential
   relaxation to later tails in tagged-particle velocity correlations.
   This supplies motivation only. Collective shear needs its own vertices.
4. Kadanoff, McNamara and Zanetti, [Phys. Rev. A 40, 4527](https://doi.org/10.1103/PhysRevA.40.4527)
   (abstract). Their pipe-flow logarithmic effect required three extra
   conserved quantities for agreement. The abstract does not establish
   a matching model, density or early-time amplitude.

Unverified in these sources and searches for related work by d'Humières,
Lallemand, Ernst and Dorfman is any published signed numerical correction
for six-channel FHP-I at d = 1/4 through tick 64 or at the project's
wavelengths. This search cannot establish absence. The positive numbers
below are our calculation. Equivalence to any published resummation is
unverified.

## A computable pair approximation

Use the fair collision table and periodic 128 by 128 lattice. Each tie
choice permutes equal-mass states. Streaming permutes bits. Thus the
iid Bernoulli product law is stationary. Perturb this law infinitesimally
by total shear. Track the perturbation in orthonormal products of distinct
z_i = (n_i-d)/sqrt(d(1-d)). Truncate after degree two at every tick.
Equal-time independence in the unperturbed law does not prevent a pair
from carrying information about the earlier stress.

For the six singles and 15 unordered local pairs form the 21-vector B.
Sum over the 64 states s with probability d^mass (1-d)^(6-mass).
V = E[B(post) B(pre)^T] averages both tie choices. This propagates
coefficients forward by orthogonal projection. Write A for its 6 by 6
single block. Start with singles w_i = cx_i cy_i, all pairs zero.

- At distinct sites the two collisions factor. Zero mean removes any
  constant leg, so the retained pair matrix at separation r becomes
  A P(r) A^T. At contact replace this rule with V acting jointly on
  singles and the upper triangle of P(0). Mirror the outgoing pairs.
  A contact pair can return to stress or propagate again.
- Stream ordered (i,j) by adding e_j - e_i to r = site_j - site_i
  in axial coordinates. Both orientations store the same coefficient.
  Read it once at contact. Global singles are unchanged by streaming.
- Read c2(t) = w^T single(t)/3 since chi = 3d(1-d). Hexagonal symmetry
  gives the same prediction for the second shear. Keeping singles alone
  gives A w = (175/256) w and b(t) = (175/256)^t / 4.

A split pair must separate, turn and meet before it can close. The first
possible correction is at tick 3. Explicit enumeration in the tests
gives +0.000232004531426 for that pair term. Higher degrees are omitted
even at short times. This is a model of correlation paths, without
particle labels or a claim to identify individual recollisions.

| Last lag K | Sum of c2-b, 3..K | Sum of c2, 0..K minus 1/8 |
|---:|---:|---:|
| 8 | +0.00613970 | 0.64550720 |
| 16 | +0.02010215 | 0.68399742 |
| 32 | +0.03032214 | 0.69544280 |
| 64 | +0.03273763 | 0.69786108 |

Removing only the local pair-to-pair block gives +0.02994614 at 64.
Thus intermediate contact scattering changes the prediction by +0.00279,
smaller than the final tolerance. Confirmation alone cannot resolve it.
The full correction is 4.92% of Boltzmann, about 84% of the nominal
long-wave gap as a scale comparison. The remaining 0.00614 cannot be
assigned to a tail by subtraction.

There is zero sampling uncertainty in this finite recursion. Its truncation
error is unknown. CC tests practical errors of ±0.002 at 16 and ±0.003
at 64 with simultaneous intervals. These are design choices near 10% of
each predicted excess. No parameter was fitted to the old kernels.
