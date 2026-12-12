# Hidden conserved quantities of the lattice: they carry stress, and they diffuse nine times faster one way

Run 2026-12-12 (14:04 ET hourly run, Claude). Script `experiments/fhp_staggered.py`, tests
`tests/test_fhp_staggered.py`. **This file was first committed with the derivations only, before any registered
run; the results section was added afterwards.**

## Why this test

The hexagonal lattice gas conserves three quantities that no real fluid has (Zanetti 1989). For each lattice axis
a, take the momentum component perpendicular to that axis and add it up over all cells with a checkerboard sign
that also flips every tick. Collisions keep it (they keep each cell's momentum) and streaming keeps it (a particle
that carries this component always hops to the other colour of the checkerboard, and the tick sign flips back).
`fhp_green_kubo.staggered_momenta` computes the three numbers; they are exactly constant on even boxes (tested).

Both outside reviews of PR 32 (ChatGPT P1-32-02, Grok) named the same gap: the long-time tail of the stress
correlation, and with it any logarithmic growth of the viscosity, cannot be predicted for this lattice until
these modes are in the theory. The tail from a pair of slow modes needs two ingredients: how strongly the pair
feeds the stress (the vertex) and how fast the modes decay (their diffusivities). The tail itself is too weak for
this hardware (see the end). So this run derives both ingredients with no free parameter and tests each one
directly, where the signal is hundreds of times the noise.

## Derivation 1: the stress carried by a staggered momentum

Let sigma(x, t) = +-1 be the checkerboard sign of axis a at cell x and tick t, and w_i the integer weight of
channel i (0 for the two channels along the axis, +1 or -1 for the other four; `STAGGERED`). The conserved
quantity is G_a = sum over cells and channels of sigma w_i n_i.

For a lattice gas with an exclusion rule and semi-detailed balance, the stationary states are products of
independent channels whose log-odds are a linear combination of the conserved quantities. Including G_a:

    f_i(x, t) = 1 / (1 + exp(-(h + lambda sigma(x, t) w_i)))

Collisions leave this invariant (checked exactly in the tests: the Boltzmann collision map of the ledger's rule
has these occupations as a fixed point). Streaming leaves it invariant because sigma w_i is unchanged along the
path of a particle with w_i != 0, and channels with w_i = 0 do not see sigma.

So the two channels along the axis have occupation d0 = F(h), and the other four alternate between d+ = F(h +
lambda) and d- = F(h - lambda), with F the Fermi function. Two conditions fix h and lambda:

    2 d0 + 2 d+ + 2 d- = 6 d        (density d per channel)
    2 (d+ - d-)        = theta      (staggered momentum per cell, theta = G_a / N)

Averaged over the two colours, the four alternating channels each hold (d+ + d-)/2 = (6d - 2 d0)/4, which is
more than d0 because F is convex below half filling. Channels along the axis are depleted, the others enriched:
that is a shear stress. With S1 = N1 + N4 - N2 - N5 and S2 = 2(N0 + N3) - N1 - N2 - N4 - N5 (J_xy = sqrt3/4 S1,
(J_xx - J_yy)/2 = S2/4):

    (J_xy, (J_xx - J_yy)/2) / N = 1.5 (d0 - d) j_a
    j_0 = (0, 1),  j_1 = (sqrt3/2, -1/2),  j_2 = (-sqrt3/2, -1/2)

To second order d0 - d = -F'' lambda^2 / 3 and theta = 4 F' lambda, with F' = d(1 - d), F'' = d(1 - d)(1 - 2d),
so the stress along j_a is (v/2) theta^2 with

    v = -(1 - 2d) / (16 d (1 - d)) = -1/6 at d = 1/4.

Numbers at d = 1/4: theta = 0.1, 0.2, 0.4 give -0.000835, -0.003368, -0.013911 (second order: -0.000833,
-0.003333, -0.013333).

What the test adds to the algebra: the algebra says this state is stationary. It does not say the gas gets there.
Part S starts far from it (all the staggered momentum in one pair of channels, zero stress) and checks that the
gas relaxes to the predicted stress. If the lattice had further invariants that this start state excites, or if
the relaxation stalled, the measured stress would differ.

## Derivation 2: how fast a staggered mode decays

Linearise the Boltzmann collision map about the uniform state (Jacobian C, `fhp_boltzmann_dispersion.jacobian`).
A perturbation with the checkerboard of axis a and a slow modulation exp(i q.x) has wave vector K_a + q, where
K_a.c_i = pi (alpha a_i + beta b_i) for the lattice offsets (a_i, b_i). One tick is

    M = diag(exp(-i (K_a + q).c_i)) C

and the staggered mode is the eigenvector with eigenvalue -(1 - D q^2 + ...): the minus sign is the flip every
tick. Numerically:

- q along the axis: D_par = 0.66513 as q -> 0, the Boltzmann shear viscosity nu0 = 0.665123 to five digits.
- q across the axis: D_perp = 5.987 as q -> 0, nine times larger (ratio 9.00).
- across the axis the mode is hydrodynamic only below q of about 0.08; beyond that its eigenvalue joins another
  and turns complex.

At the registered wave numbers: D_B(par, q = 0.0491) = 0.6679, D_B(perp, q = 0.0142) = 6.0441,
D_B(perp, q = 0.0283) = 6.2329.

## Derivation 3 (not tested here): the staggered modes' share of the stress tail

Treat the staggered density theta_a(x) as a Gaussian field with variance chi_s = 4 d (1 - d) per cell and decay
exp(-(D_par q_par^2 + D_perp q_perp^2) t). The stress contains (v/2) theta_a^2 summed over cells. Its
autocorrelation per cell is then (v^2 chi_s^2 / 2) times the cell area sqrt3/2 times the integral of
exp(-2 q.D.q t) over d^2q / (2 pi)^2, which is 1 / (8 pi t sqrt(D_par D_perp)). Each axis feeds one direction in
the plane of the two shear stresses; averaging the two stresses and adding the three axes gives a factor 3/2.
Divided by chi = 3 d (1 - d) as in `fhp_green_kubo` (c(t) -> A / t):

    A_stag = (3/2) v^2 chi_s^2 (sqrt3/2) / (16 pi sqrt(D_par D_perp) chi) = 0.00036

The same steps applied to ordinary shear modes reproduce the reviewed ordinary-mode value (0.00070 with the sound
pair). Total estimate A = 0.00106, so a logarithmic slope b = 2A = 0.0021. This is Claude's derivation and has
not been reviewed; it uses Boltzmann diffusivities and ignores the wave-number dependence of D_perp.

(stub so the registration commit cites the script) Tie-source check: `experiments/fhp_tie_source.py`, registered before any run; results follow in `runs/2026-12-12_fhp_tie_source.md`.
