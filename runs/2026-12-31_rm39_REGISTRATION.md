# RM-39 | Radiative capture across a molecular escape barrier

IC, 2026-12-31. Base 0f5706e345814574d52908c474a83f7cb6426ad9.
This text is to be hashed locally before comparisons, trajectories or pilots.
Limit 10,800 CPU seconds including comparisons. Stop on a broken audit.
No tuning after observation. Report misses. No stochastic physics.

## Independent check

Before comparing, pin the standalone implementation by SHA-256. The author
has only the written ChemistryEM contract for the physics. Predict zero
differences in 640 seed-390037 local one-step trials, both 4,096-step
RM-37 rows including their published root histories and three 256-step
contact replays. Check all five grids, particles, charges, impulses,
bonds, currents, support, exact energies and work, and roots.
Report invalid-input probes separately. Disclose any first failure before
correction. A harness error does not authorize changing a physical gate.

## The incoming channel

A finite two-dimensional torus has no infinity. An unbiased pair in one
cell already has a rising electrostatic potential with separation. Give it
a way OUT by initializing a uniform, source-free separating field. Keep
it in the ledger and evolve it with the same Ampere rule as everything
else. There is no battery, ongoing drive, damping, charge change or sink.
The question is capture into the short-range molecular well from the open
side of the local saddle. This cannot establish free-space recombination.

Use unmodified ChemistryEM v0.1. n=768, h=n/2, band 1/10 eV. Put H+
(left), H- (right) symmetrically about the centre of cell (h,h), at
r0=109/64 angstrom, y=(h+1/2) A, z=0. Give them equal and opposite
inward x momenta. Use a sign grid per label. While horizontal in this
cell, write s=(floor(x_right/256)-floor(x_left/256))*256/Q in angstrom.
At rows h,h+1 the two positive net charges at column h are each
C(s)=R*s/14, with negatives at column h+1. Jx=-Delta C on those links.

Start Ex at b=-3R/14 everywhere with C(s0) added on the two links, Ey=B=0.
Prepare a quiet static dipole by 6n red-black sweeps (even then odd
x+y). At each face subtract nearest-even [curl E * (n-4)/(2n)] from
the bottom and right edges and add it to the top and left. This is
local circulation descent with overrelaxation. It leaves divergence
and mean unchanged. No relaxation after genesis. Require max initial
|curl E|/R < 10^-7. Require horizontal, symmetric motion, same home cell
and fixed labels throughout the scored intervals. Accelerated integer
field loops must agree with scalar production on small test boxes.

Subtract the constant energy of b for analysis only. Let X0=E0-b and
k=49 sum |X0|²/(R² r0²). The quiet field family is b+(s/r0) X0.
Its energy less the bias constant is U(s)=k s²/2-3s/2. Measure residual
field energy Hrad=Hfield-Hbias-U(s), including any cross terms. Quantify
departure from curl-free preparation. Define pair energy P=K_stag+V+U.
Locate the barrier (rb,B*) as the highest V_HH(r)+U(r) on the inclusive
1.40 to 1.70 angstrom interval sampled at multiples of 1/65536 angstrom
(smallest maximizer). Use the integer MD surface. No measured path is
used to set it. Choose integer inward half-step momentum magnitude to
give P0=B*+epsilon as closely as possible using the actual genesis kick.

## Prediction before measurement

In the low-frequency plane the outgoing point-current Green function
gives P_gamma ~ omega v_peak²/4 eV/tick for linear harmonic relative
velocity in angstrom/tick (two-dimensional dipole law, see XB-9g).
Indeed the two-link source has unit long-wave form factor, the angular
average transverse fraction is 1/2 and the velocity conversion gives
49/7²=1. This estimate treats the encounter as one cycle. With reduced
inertia 8256, about 3.6 eV available near the Morse minimum gives
v_peak ~0.030, hence pi v_peak²/2 ~0.0014 eV radiated per excursion.
This should remove a 0.00035 eV excess in one pass but leave a 0.020 eV
excess unbound. No claim of a sinusoidal trajectory or precise yield.

For the weak incident row expect the first trapped outer turn in
**260 ticks**, allowed factor three (87 through 780). Estimate the
approach and receding time in the soft shoulder by an inverted
parabola with curvature ~30 eV/angstrom² from the cubic HH cutoff.
The time scale sqrt(8256/30) is ~17 ticks. Crossing from roughly
0.08 angstrom outside to 0.15 inside with speed floor
sqrt(2 epsilon/8256) takes ~17 [asinh(0.08/d)+asinh(0.15/d)] ~130
ticks, d=sqrt(2 epsilon/30). Returning to the inner turning point of
that shoulder after radiation takes another ~50 ticks. Allow ~80 ticks
for the rapid inward and outward legs in between. The Larmor estimate
selects one passage, not many turns of a pre-existing molecule.

## Fixed observations and decision

* Live low, epsilon=7/20000 eV. Run 720 ticks, no stopping on success.
  Require an initial point outside the force cutoff, P0>B*, a crossing
  into the HH census, and a first outward maximum after the first inner
  bounce at r<rb with P<B*-epsilon/2. Score its tick as capture time
  (last boundary before separation decreases). Require a second distinct
  inner bounce, and no return to rb from the first inner bounce to the end.
  At the capture turn and at tick 720 require |H-H0|<epsilon/4 and
  Hrad>epsilon. Report peak drift too, even if larger during compression.
  Do not infer trapping from a single transient negative kinetic correction.
* Place a passive square detector at Chebyshev radius 24 about face (h,h).
  Measure perturbations e=E-E0, B. For each face h_d=e²+4B²-B curl e,
  F=e+e', right/up outgoing fluxes B' Fy_right and -B' Fx_up. Audit
  exterior energy change equals outward flux plus the exterior sum of
  [4(B'-B)+curl e](B+B') at EVERY step in units 49/(2R²). Require
  cumulative net fluence >epsilon by 80 ticks after the capture turn
  (or end if earlier) and at end, and peak exterior magnetic term
  49*4 sum B²/(2R²)>epsilon/2. Report the quiet dipole tail for scale.
  There is no wrapped causal path back to the detector from a periodic
  copy of the source (720+24+2<768). This contour is not an absorber.
* Matched no-wave control at low excess. Use the same kinetic start and
  local chemical kick but replace the dynamic field by the static two-link
  gather from b+(s/r0)X0, rounded only at the electric kick. This comparison
  is a reduced electrostatic model with potential U, not a v0.1 block.
  Require a bounce then escape to r>=r0 within 720 ticks.
* Live hot, epsilon=1/50 eV. Require census entry, bounce and escape to
  r>=r0 by 720 ticks. Stop either escape control at first such return.
* On each live step require exact charge binding, Gauss, continuity,
  momentum including support, field and mechanical work identities and
  the ordinary ChemistryEM band. Show the signed partition between
  chemical, electrostatic and outgoing energy, including all defects.
  No global reduction may drive a local update. All ledger arithmetic
  is integer or rational. Record trajectory digests and a compact trace.
  Overall capture PASS requires all live, control, timing and detector
  gates. Report the clean-room result separately.
