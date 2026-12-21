# FHP-I shear viscosity at d = 1/4 | Literature note v0.1

21 December 2026. Brief DC. Project records checked at 7c14ad0.

**Finding.** At wavelength about 222, an external teaching simulation gives 0.689 ± 0.008 (standard error, digitized) and the project gives 0.7001 ± 0.0031 (95% interval). Both exceed the Boltzmann value. Earlier journal plots near quarter filling fall below it. I found no independent published estimate of the fraction of the 64-tick shear correction recovered by a pair truncation. The **95.2%** figure below is a retrospective project comparison.

## What can be compared

Use kinematic shear viscosity in squared link lengths per tick. Six moving channels, no rest particle, two equally likely head-on exits and the symmetric triple exchange give FHP-I [D,B]. Occupancy d = 1/4 means 6d = 1.5 particles per node. The molecular-chaos reference is

    nu_B = 1/[12 d (1-d)^3] - 1/8 = 431/648 = 0.6651234568.

A reproducible pseudorandom choice, an alternating local bit and a fixed turn need separate checks. Equal marginal frequencies alone do not establish identical collision histories. I found no verified quarter-filling measurement for a permanently fixed turn.

Rivet's explicit 0.70 ± 0.02 belongs to **one particle per node**, d = 1/6 [R]. At the target density the old results are graphical. Around the minimum I read roughly 0.55–0.60, about 10–17% below nu_B. This is a visual range across crowded symbols, not a confidence interval. Rivet also plots earlier shear data. Counting those stars as another independent experiment would overstate the evidence. The old discrepancy remains unresolved. Short integration, wavelength and tie schedules are testable differences. None by itself is an established explanation.

The closest external comparison [Q] has a difference of about 0.0114 from the project's m = 2 wave, about 1.5 external standard errors. The two simulations use comparable wavelengths. Neither directly measures an infinite-wavelength limit. The project's often quoted 0.704 (+5.85%) rounds an exploratory five-point fit of nu(k) = 0.7042 - 4.76 k² [G]. Its bootstrap interval is conditional on that fit.

## Which part of the excess do pairs predict?

Use the last included lag K. The project sums c(0) through c(K) and subtracts 1/8, with c(0) = 1/4. Rivet's upper index is t* - 1 [R]. For the same cutoff the Boltzmann sum is nu_B - (64/81)(175/256)^(K+1) [C]. It is 0.663895 at 16 and indistinguishable from nu_B to nine decimals at 64.

At 16 the measured 0.6844 exceeds nu_B by 0.01928 (+2.90%). Pairs give 0.683997. At 64 the measured 0.6995 exceeds nu_B by 0.03438 (+5.17%). Pairs give 0.697861, an excess of 0.03274 (+4.92%). Hence

    (0.697861 - nu_B)/(0.6995 - nu_B) = 0.9523
    measurement minus prediction = +0.001639
    nominal 95% interval for that difference = [-0.000461, +0.003739].

This holds the calculation fixed and uses the rounded measurement interval [G]. The residual is compatible with zero. The data were known during design, and the calculation and measurement used different boxes [C,G]. The ratio estimates neither the probability of a recollision nor the fraction of long-wave viscosity explained.

A collision can put shear information into a pair that separates and later returns it to single channels. The simple ring construction propagates the partners independently between endpoints [B,K]. An interacting pair closure can scatter them again at contact while discarding degrees above two [C]. That distinction matters for repeated encounters. Identity with a particular published repeated-ring resummation is UNVERIFIED. Tagged-particle velocity correlations [T] measure a different transport process.

At long times, pairs of slow modes give a positive stress tail c(t) ~ A/t in leading two-dimensional mode coupling. Summation adds approximately A ln(K2/K1) before finite-box effects [F,B,Z,V]. This gives the sign of late growth, leaving the early offset undetermined. The project's A ≈ 0.00105 includes staggered momentum [S]. Extending it backward over lags 17–64 would add only 0.00143 versus the observed 0.0151. That extrapolation illustrates scale, not onset. Even the later finite-box prediction missed quantitatively [X]. Adding a tail to a pair calculation without subtracting shared modes risks double counting.

## Source audit

Each row identifies the material inspected. Approximate values are readings or calculations. NR means unavailable in the inspected material. Project links are relative to this file at 7c14ad0.

| Source and location | Model and tie handling | Quantity, method and comparison |
|---|---|---|
| **[D]** D. d'Humières and P. Lallemand, [Numerical Simulations of Hydrodynamics with Lattice Gas Automata in Two Dimensions](https://content.wolfram.com/sites/13/2018/02/01-4-5.pdf), Complex Systems 1, 599–632 (1987), §§2.1, 5, pp. 610, 615–617, Fig. 5a | Model I, 1/2 each. Lookup implementation flips an initially random bit on collision. Boolean implementation changes rules per iteration. Assignment to points NR. | Fourier shear decay, least squares, periodic 256 × 512, wavelengths 30–80, duration NR. Near d = 0.25 roughly 0.6, below theory. Errors about symbol size. Exact point and numeric bar UNVERIFIED. Sound estimates run higher. |
| **[R]** J.-P. Rivet, [Green-Kubo Formalism for Lattice Gas Hydrodynamics and Monte-Carlo Evaluation of Shear Viscosities](https://content.wolfram.com/sites/13/2018/02/01-4-17.pdf), Complex Systems 1, 839–851 (1987), Eq. 3.18 and Figs. 1–2 | FHP-I, stochastic formulation, tie stream NR | Stress sum, 64 × 64, three batches of 40 realizations, 15 steps, noisy beyond 10. Fig. 2 near 1.5/node roughly 0.56–0.60, below theory. Bars plotted, exact center and bar UNVERIFIED. Fig. 1 at 1/node gives 0.70 ± 0.02. |
| **[Q]** QuantSim, [Fluid Mechanics Study, Module 20, §20.2.1.1](https://quantsim.ai/fluid/m20/c20-2/), undated, [Fig. 20.2.1b](https://quantsim.ai/fluid/m20/c20-2/figs/lgas.svg) | FHP-I, random equal exits described. Teaching simulation. | Shear decay, eight seeds. At d = 0.25, wavelength 55.4, 8192 sites/row, 0.6681 ± 0.0135 (+0.45%). Wavelength about 222, 0.6887 ± 0.0075 (+3.54%). SVG bar midpoints and half-heights calibrated to linear axis, errors are SE. Remaining dimensions and durations NR. |
| **[F]** U. Frisch, D. d'Humières, B. Hasslacher, P. Lallemand, Y. Pomeau and J.-P. Rivet, [Lattice Gas Hydrodynamics in Two and Three Dimensions](https://content.wolfram.com/sites/13/2018/02/01-4-7.pdf#page=34), Complex Systems 1, 649–707 (1987), p. 684 | General lattice fluids including FHP-I, scaling argument | Stress tail proportional to t^(-D/2), logarithmic scale dependence in D = 2. No 64-tick amplitude inferred. |
| **[B]** B. M. Boghosian and W. Taylor, [Correlations and Renormalization in Lattice Gases](https://arxiv.org/pdf/comp-gas/9403003#page=33), arXiv comp-gas/9403003v1 (1994), §§4–7 | FHP-I, fair random bit and symmetric triples | Boltzmann formula above, logarithmic ring divergence. Explicit ring versus two-particle comparison in §7 concerns 1D3P diffusion. |
| **[K]** T. R. Kirkpatrick and M. H. Ernst, [Kinetic theory for lattice-gas cellular automata](https://journals.aps.org/pra/abstract/10.1103/PhysRevA.44.8051), Phys. Rev. A 44, 8051 (1991) | General lattice gases, tie NR | Abstract opened. Ring integral connects finite times to mode coupling. Two-step example concerns 3D velocity correlations. Full text UNVERIFIED. |
| **[T]** R. Brito and M. H. Ernst, [Ring kinetic theory for tagged-particle problems in lattice gases](https://journals.aps.org/pra/abstract/10.1103/PhysRevA.46.875), Phys. Rev. A 46, 875 (1992) | Tagged particle, tie NR | Abstract opened. Two-step 3D velocity correction and crossover to tails. No collective shear fraction in abstract. Full text UNVERIFIED. |
| **[Z]** L. P. Kadanoff, G. R. McNamara and G. Zanetti, [From automata to fluid flow: Comparisons of simulation and theory](https://journals.aps.org/pra/abstract/10.1103/PhysRevA.40.4527), Phys. Rev. A 40, 4527 (1989) | 2D pipe flow, FHP family per V. Variant and ties UNVERIFIED. | Abstract opened. Logarithmic growth observed, three extra conserved quantities needed for agreement. Full text, target density, dimensions, duration and error UNVERIFIED. |
| **[V]** D. H. Rothman and S. Zaleski, [Lattice-gas models of phase separation: interfaces, phase transitions, and multiphase flow](https://pdodds.w3.uvm.edu/files/papers/others/1994/rothman1994d.pdf#page=24), Rev. Mod. Phys. 66, 1417 (1994), Eq. 4.90 and §IX | FHP family, review | Three staggered invariants. Identifies the channel study Z and explains the amplitude issue. No independent measurement. |
| **[G]** ChapmIndustries, [Green-Kubo prediction and held-out test](../../runs/2026-12-12_fhp_green_kubo.md), 12 Dec 2026 | FHP-I, counter-based pseudorandom ties | 256², 32 runs × 1,500,000 ticks. 16 and 64 sums 0.6844 ± 0.0014 and 0.6995 ± 0.0021. 512², 32 seeds, m = 2 and 1 give 0.7001 ± 0.0031 and 0.7059 ± 0.0034 (95%). Fitted intercept 95% bootstrap 0.7033–0.7051. |
| **[H]** ChapmIndustries, [Green-Kubo experiment](../../experiments/fhp_green_kubo.py), kmag, shear_amplitude and fit_decay | Same as G | Wavelengths 512 sqrt(3)/(2m). Simulation caps from code for m = 2 and 1 are 4519 and 18076 ticks. Fit uses an amplitude cutoff subject to the cap. |
| **[C]** ChapmIndustries, [FHP-I excess viscosity v0.1](excess_viscosity_v0.1.md), 20 Dec 2026 | FHP-I, fair ties averaged exactly | Periodic 128², degree two, deterministic sums 0.68399742 and 0.69786108 at 16 and 64. No sampling error. |
| **[S]** ChapmIndustries, [Hidden conserved quantities](../../runs/2026-12-12_fhp_staggered.md), 12 Dec 2026 | Project FHP-I, pseudorandom ties | Estimated ordinary 0.00070 plus staggered 0.00035 gives A ≈ 0.00105. Uses measured diffusivities. |
| **[X]** ChapmIndustries, [Three-box retest](../../runs/2026-12-12_fhp_tail_box3.md), 12 Dec 2026 | Project FHP-I, pseudorandom ties | 128 minus 64 box contrast, lags 64–256, measured/predicted 0.705 ± 0.285 (95%). Registered mismatch. |

UNVERIFIED lead excluded from evidence: M. H. Ernst, Mode-coupling theory and tails in CA fluids (1991). The publisher page did not open.

## Implications for our next registered test

- Freeze the box, tie generator, inclusive lag convention and pair prediction before fresh seeds. Test the signed 64-tick residual with a prespecified equivalence margin and a paired interval for the 16–64 increment.
- Test the 65–256 increment separately across boxes. Predict the discrete mode sum including staggered modes and specify how to remove any overlap with pair propagation. Keep the failed three-box result visible.
- Replicate shear decay near wavelengths 55 and 222 with fixed direction, amplitude and fit window. Vary the tie schedule independently and compare against the directional finite-k Boltzmann prediction before fitting a long-wave intercept.
