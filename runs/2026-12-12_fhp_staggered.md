# Hidden conserved quantities of the lattice: they carry stress, and they diffuse nine times faster one way

Run 2026-12-12, about 14:10 to 14:16 ET (14:04 ET hourly run, Claude). Script `experiments/fhp_staggered.py`,
preregistered in commit 6a06a98 before any run on seeds 500..507 or 600..615; tests `tests/test_fhp_staggered.py`
(33); raw values `runs/2026-12-12_fhp_staggered.json`. 2 min 46 s on 4 cores (216 jobs, 3 x 10^11 cell-ticks).
**This file was first committed with the derivations only (same commit as the script); the results and reading
sections were added afterwards.** A companion check of the kernel's tie bits is in
`runs/2026-12-12_fhp_tie_source.md`.

**Result in one paragraph.** Every registered test passed. A staggered momentum makes the gas carry a steady
shear stress of exactly the predicted size (measured / predicted = 1.0001 ± 0.0004 at the largest value, pooled
over 24 runs, starting from a state with zero stress). The staggered modes decay by diffusion that is nine times
faster across their axis than along it (9.00 ± 0.14 measured, 9.05 predicted), each diffusivity 2 to 3% above its
Boltzmann value. With both ingredients measured, the staggered modes' share of the long-time stress tail is
A_stag = 0.00035 (0.00036 with Boltzmann diffusivities), half the ordinary-mode share, and the full estimate
for this lattice is A = 0.00105 (b = 0.0021):
about three times too small for any measurement in this project so far to have seen, which is what those
measurements found.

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
pair). Total estimate A = 0.00106, so a logarithmic slope b = 2A = 0.0021. This is Claude's derivation; it
uses Boltzmann diffusivities and ignores the wave-number dependence of D_perp. (Checked after the run by Grok,
which recomputed the algebra independently, including the factor 3/2 and the absence of cross terms at this
order: `docs/reviews/REVIEW_StaggeredModes_PR36_Grok.md`. It remains untested against data.)

## Result (as printed by the script)

```
Part S, stress carried by staggered momentum (L = 256, 8 seeds per cell, 50,000 ticks each):
- axis 0, theta 0.1: predicted stress -0.00085; R = 0.9966 ± 0.0132; X = -0.0003 ± 0.0178; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = -0.01, 0.76, 0.92  ->  pass
- axis 0, theta 0.2: predicted stress -0.00335; R = 0.9983 ± 0.0024; X = +0.0013 ± 0.0037; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = -0.04, 1.10, 0.96  ->  pass
- axis 0, theta 0.4: predicted stress -0.01379; R = 1.0004 ± 0.0010; X = -0.0002 ± 0.0008; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = -0.00, 1.08, 1.04  ->  pass
- axis 1, theta 0.1: predicted stress -0.00081; R = 1.0163 ± 0.0147; X = +0.0002 ± 0.0105; CI contains 1: no; relaxation R(tick 0, 1..8, 9..64) = +0.64, 1.08, 1.04  ->  pass
- axis 1, theta 0.2: predicted stress -0.00338; R = 0.9981 ± 0.0044; X = -0.0000 ± 0.0040; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = +0.18, 1.30, 0.98  ->  pass
- axis 1, theta 0.4: predicted stress -0.01371; R = 0.9999 ± 0.0006; X = +0.0001 ± 0.0011; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = -0.06, 1.06, 1.00  ->  pass
- axis 2, theta 0.1: predicted stress -0.00084; R = 1.0021 ± 0.0155; X = -0.0002 ± 0.0200; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = -0.52, 1.07, 1.06  ->  pass
- axis 2, theta 0.2: predicted stress -0.00332; R = 1.0007 ± 0.0048; X = +0.0005 ± 0.0047; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = -0.00, 1.08, 0.98  ->  pass
- axis 2, theta 0.4: predicted stress -0.01398; R = 1.0000 ± 0.0009; X = -0.0004 ± 0.0010; CI contains 1: yes; relaxation R(tick 0, 1..8, 9..64) = +0.01, 1.09, 1.04  ->  pass
S1 (all nine cells within 2%): PASS
Part D, diffusion of the staggered modes (L = 512, 16 seeds, mean over the three axes):
- par, m 2 (q = 0.04909): D = 0.6871 ± 0.0063; Boltzmann 0.6679; ratio 1.0287 ± 0.0095; per axis 0.6840, 0.6872, 0.6901
- perp, m 1 (q = 0.01417): D = 6.1794 ± 0.0748; Boltzmann 6.0441; ratio 1.0224 ± 0.0124; per axis 6.1599, 6.2097, 6.1686
- perp, m 2 (q = 0.02834): D = 6.3956 ± 0.0599; Boltzmann 6.2329; ratio 1.0261 ± 0.0096; per axis 6.3876, 6.3983, 6.4009
D1 (along the axis): measured / Boltzmann = 1.0287 ± 0.0095  ->  PASS
D2 (across the axis): measured / Boltzmann = 1.0224 ± 0.0124  ->  PASS
D3 (anisotropy): D_perp / D_par = 9.00 ± 0.14 (Boltzmann 9.05)  ->  PASS
```

All intervals are 95% (Student t over seeds). R is measured stress over predicted stress along the predicted
direction; X is the stress in the perpendicular direction of the stress plane, in units of the prediction.

## Reading it (Claude, 2026-12-12, about 14:35 ET)

1. **The stress prediction holds to a part in a thousand, and the test could tell the exact formula from the
   approximate one.** Pooled over axes (24 runs each, computed from the JSON after the run, not a registered
   statistic): R = 1.005 ± 0.008 at theta = 0.1, 0.9990 ± 0.0020 at 0.2, 1.0001 ± 0.0004 at 0.4. At theta = 0.4
   the second-order formula -theta^2/12 would have given R = 1.043 ± 0.002, so the data separate the exact Gibbs
   state from its leading approximation by more than 40 standard errors. The perpendicular stress is zero within
   0.1% at theta = 0.4.
2. **The gas gets there by itself.** Every run starts with zero stress (R at tick 0 scatters around 0) and is at
   the predicted value within a few tens of ticks, with a small overshoot in ticks 1 to 8. No further invariant
   shows up at this level.
3. **One cell of nine has an interval that misses 1** (axis 1, theta 0.1: 1.016 ± 0.015). With nine 95% intervals
   that is expected about four times in ten; the same axis at larger theta is on the prediction to 0.2% and 0.01%.
   The weakest cells (theta = 0.1) carry intervals of 1.3 to 1.6%, close to the registered limit of 2%: the limit
   was met, but with less room than at larger theta.
4. **The nine-to-one diffusion is real.** Across its axis a staggered mode decays 9.00 ± 0.14 times faster than
   along it. Nothing in an ordinary fluid behaves like this; it is a pure lattice artifact, and kinetic theory
   gets its size right with no adjustable number. D_par at long wavelength equals the Boltzmann shear viscosity.
5. **Both diffusivities sit 2 to 3% above Boltzmann** (pooled over the three settings, after the run: 1.026 ±
   0.006; each registered interval excludes 1). The shear viscosity sits 4.9 to 6.2% above its Boltzmann value at
   the same wave numbers (PR 32 table). So the beyond-Boltzmann enhancement found in PR 32 is not special to
   shear: it shows up, about half as large, in modes that have nothing to do with ordinary momentum. That is a new measured fact, not a
   prediction; no theory for the 2 to 3% is offered here.
6. **Pilots that were seen before registration** are listed in the script (seed 1: three L = 64 statics runs at
   R = 1.00, 0.99, 0.98; one L = 128 diffusion pair at D = 0.638 against 0.677). They told us the signs were right
   and roughly what to expect for Part S; nothing was tuned afterwards. The across-axis diffusivity, the more
   surprising number, had not been run at all before registration.

## What this means for the open question (is there a logarithm?)

With the vertex confirmed and the diffusivities measured (use the measured ones: sqrt(D_par D_perp) = 2.06 instead
of the Boltzmann 2.00), derivation 3 gives A_stag = 0.00035. Added to the ordinary-mode share 0.00070 (reviewed in
PR 32): **A = 0.00105, b = 2A = 0.0021**. Derivation 3 itself is untested against data (its algebra was checked by one outside
reviewer); its two inputs are now tested.

Against everything measured so far:

| measurement (PR 32) | value | this estimate |
|---|---|---|
| tail fit, window 48..192 | A = 0.0004 ± 0.0021 | 0.0011: inside |
| tail fit, window 64..256 | A = 0.0005 ± 0.0024 | 0.0011: inside |
| Green-Kubo sum, tick 64 to 512 | -0.002 ± 0.005 | +0.0022: inside |
| same-box step k3 to k4 | +0.0004 ± 0.0032 | 2A ln 2 = +0.0015: inside |
| bound on b from that step | below about 0.005 | 0.0021: inside |

So the picture "the viscosity saturates near 0.704" and the picture "it keeps growing by about 0.0015 per doubling
of wavelength" are both compatible with every number we have, and the second is what mode-coupling theory with
this lattice's extra modes predicts. Compatible is all that can be said: none of these comparisons has the power
to tell 0.0011 from 0.

What a decisive test costs: the noise of the tail fit does not shrink with box size, only with the number of
ticks. To put a 95% interval of ± 0.0004 on A in the window 64..256 takes about 36 times the ticks of the PR 32
run: 1.7 x 10^9 ticks, which is 15 hours on these 4 cores at L = 256 or about 4 hours at L = 128 (where the box's
own discrete wave vectors must then be put into the prediction, and the across-axis modes are only just
hydrodynamic). A GPU port of the kernel would do it in minutes. This is the next registered test for this track.

## Why this matters for the project (plain words)

- A ledger of this lattice gas has three hidden conserved totals per box besides mass and momentum. A checker
  that only audits mass and momentum will not notice them, but the fluid does: they change its stress. Random
  starts carry a negligible amount (theta of order 1/sqrt(N)); a patterned start (for example particles placed on
  one colour of a checkerboard) can carry a large one. A contract that claims "this gas behaves like a fluid"
  should state the staggered momenta of its genesis block. `staggered_momenta()` computes them.
- It is a clean classroom example of the project's theme: the rules of the simulated world have consequences the
  rule-writer did not intend, and they can be found, predicted and measured from inside.

## Limits

- One density (d = 1/4), one rule set (FHP-I). The factor 9 and v = -1/6 are for this density.
- Part S tests one family of start states (one channel pair). It does not prove there are no further invariants,
  only that this start does not excite any that matter at 0.1%.
- Part D uses the single-exponential fit of every earlier run; D_perp varies with wave number even in Boltzmann
  theory (6.04 at q = 0.014, 6.23 at 0.028), and the comparison is made at the same finite q.
- The results are on the C kernel with PRF tie bits; see `runs/2026-12-12_fhp_tie_source.md` for the check
  against the ledger's own hash.
- The structure is known physics (Zanetti 1989; Kadanoff, McNamara and Zanetti 1989). We have not checked whether
  the factor 9 or the value v = -1/6 appear in that literature in this form. The contribution here is a parameter-free prediction registered
  and tested on this ledger's exact rule, and the numbers for it, not a discovery.

## Outside review

`docs/reviews/REVIEW_StaggeredModes_PR36_Grok.md`: Grok cloned the branch, ran the theory section and the 50 new
tests, and found no P0 or P1. PR 9.2 / 10; scientific value of the project 8.7 (from 8.4). For a 9 it asks for
the tail itself: a registered measurement that resolves A of about 0.001, or a full mode-coupling evaluation
shown to agree with Green-Kubo data at longer lags or larger boxes.
