# XB-5 | Can transverse light travel through the walk plasma?

BA, 2026-12-26. Prospective local experiment on cf13eee70c63ff080d4a11c98630e65344330bac.
Freeze these LF bytes and record their SHA-256 before executing any new
trajectory, test or mutant. Check the digest before running. Analytic
pole calculations and the old XB-3/4 regressions are not XB-5 data.

## One fixed sector of the two-dimensional law

Use the ordinary v0.2 ternary product, no legacy encoder. Periodic W by W,
r=x+y mod W, with fields constant across each r. Positive x,y links carry
(e,-e), hence zero divergence. The wavevector (k,k) has length sqrt(2) k
and the phase coordinate of both link midpoints is r+1/2. Choose the phase
origin there. Use identity frames, i^(x-y)(1,-i,1,-i) in E,N,W,S order,
Bz and both link potentials initially zero, density n=s²/64 with s=2,3,
fixed charge -n. Exact reduction by translation (1,-1) includes a minus
sign on the spinor. One representative per r. All work sums count W copies.

Set p=44. With g=355/904 the unrounded angle changes by -g E.
Transport uses the v0.2 product with nearest-even bin 3^17 theta'/2,
12 balanced digits (radii 3^17 down to 3^6), D=product(1+radius²).
No other state rounding. Use both Hadamards, oriented crossings times
n/4, Faraday B'=B-curl(E)/4 and Ampere E'=E+curl* B'-J_applied-J_walk.
Feedback-off zeros only the walk term in Ampere, with compensating
charge/current as in v0.2. Phase-off disables the field kick only.

## Prediction before measurement

The tangent is the smooth one, taking the phase resolution limit first.
The literal staircase has a dead zone. Both members of each pair arrive
from the same r and have constant combined weight 2. For pair (A,B)
write X=Re(A conj B), Z=(|A|²-|B|²)/2 in physical amplitude units.
Take the EN pair at r and the negatives of these variables for WS at
r+1. Let d=-theta_x. The extra one-site shift puts reverse crossings
on the same edge as forward ones. At first order the carrier, coin and
opposite link kicks give, with T+ f(r)=f(r-1), T- f(r)=f(r+1),

    d'=d+g e,   X±'=T±(-Z±+2d'),    Z±'=T± X±
    j'=n(X+ + X-)/4,   b'=b+(e(r+1)-e(r))/2
    e'=e+b'-b'(r-1)-j'-j_applied.

Here j' is determined before the phase changes the next interference.
For exp(ikr) z^t put C=cos k, u=z+1/z=2 cos omega, alpha=g n.
Eliminating the two pairs gives j'/(z d)=n C u/(u²-4+4C²).
With d=g e/(z-1) the homogeneous characteristic equation is

    P(u,C)=(u-1-C)(u²-4+4C²) + alpha C u = 0.

Select the largest u at the three tested k. At k=0 this gives the XB-3
slow root u=1+sqrt(1-alpha), omega_p=0.11117919 and 0.16753912
rad/tick for s=2 and 3. Vacuum has u=1+C, hence c=1/2 per Cartesian
cell in the long-wave limit. Jointly at small density and k,
omega² ~ omega_p² + |(k,k)|²/4. Use the cubic, not this check, to score.
The other branches matter. Near C=3/5 the uncoupled poles cross and
some grids admit complex roots. W=16 and 24 avoid that band at these
densities. No arbitrary-grid stability or all-branch gap is predicted.

## Standing waves

In order s=2,3, for (W,m)=(24,1),(16,1),(24,2), k=2 pi m/W, run
full, feedback-off and phase-off, 80 ticks each. No applied source.
Start e(r)=round_even(2^32 cos(kr))/2^44. The predictions in rad/tick are

| W,m | full s=2 | full s=3 | either switch |
|---|---:|---:|---:|
| 24,1 | 0.21752616 | 0.25315017 | 0.18485500 |
| 16,1 | 0.30158481 | 0.33070317 | 0.27678203 |
| 24,2 | 0.39003725 | 0.41687526 | 0.36810008 |

Project Ex onto the injected cosine on slices 0..80. Convolve in time
with the 13 binomial coefficients of order 12, valid windows only,
to reduce rapid coin beats. Minimize squared residual for free sine
and cosine coefficients with no offset, searching 0.05..0.80 rad/tick.
No predicted period enters the search. Each error must be <=0.5%,
and the relative RMS residual <=5%. Across all raw slices the relative
RMS outside the original spatial cosine must also be <=5%. Require
nonzero magnetic response in every case, some current except in phase-off,
exactly zero current throughout phase-off, both controls' E and B
identical throughout, and different full vs vacuum field histories.

## Cutoff, independently driven from rest at each density

Run full W=24 for 128 ticks per frequency in each density, initially
E=0. Let h(r)=binom(8,r+4)/256 for signed r=-4..4, zero elsewhere,
extended periodically. Apply transverse currents (a,-a) at steps t=1..128,
rounding their sum once to nearest even in units of 2^-44.

* Below, omega=pi/40. Set a=2^-12 h(r) sin(omega t).
* Above, omega=pi/9. Set a=2^-12 [h(r-4) cos(omega t) - h(r) sin(omega t)].
  These two sheets in quadrature favor travel toward increasing r on
  the long arc. No preloaded response, damping, absorbing edge or restart.

At fixed u=2 cos omega use the largest real C of P=0. Below, C>1,
kappa=acosh C, amplitude length ell=1/(sqrt(2) kappa) cells. Above,
C<1, k=acos C. The other two spatial poles are short-wave walk
responses. The sheet width and fixed spatial smoothing reduce them
without assuming that they vanish. Predictions from the polynomial are

| s | kappa per r | ell in cells | k above per r |
|---|---:|---:|---:|
| 2 | 0.11011957 | 6.42126359 | 0.46351846 |
| 3 | 0.20437013 | 3.45993211 | 0.42151814 |

Extract the forced harmonic on slices 1..128. At each spatial Fourier
index regress both real channels of Ex on cos and sin at the source
frequency plus free sine and cosine nuisance terms at **all three**
temporal roots of P for that ring index. At u=+/-2 use just 1 or
(-1)^t respectively. Include even cancellable roots. This removes
switch-on ringing on a lossless torus. Known free frequencies enter
this separation, so it is model-assisted. The driven spatial shape,
phase, scale and spatial roots are not inputs to that regression.
Invert the spatial transform on the two drive coefficients only.
Use complex amplitude A such that e=Re(A exp(-i omega t)). Smooth A
spatially with (1,4,6,4,1)/16. Use only centers where neither sheet
overlaps the interior of the source-free fit interval after smoothing.

* Below, fit A(r)=a0 cosh[kappa(r-12)] over r=6..18 with complex a0.
  This includes the periodic image. Search kappa=0.01..0.50. Require
  length within 2%, relative RMS residual <=2%, and |A(6)|>|A(12)|.
* Above, over r=10..18 fit A(r)=a+ exp(ik(r-14))+a- exp(-ik(r-14))
  with both complex amplitudes free. Search k=0.05..0.80. Require k
  within 2%, relative RMS residual <=2%, |a+|>4|a-| and positive
  summed Im(conj(A(r)) A(r+1)) across the eight interior steps.
  This distinguishes directed propagation from a standing pattern.

All relative RMS denominators use the observed power. Reject zero
signals, singular systems and missing rows. Use fixed-point integer
analysis with at least 60 fractional bits for trig and predicted roots,
and >=48 fractional bits for field readouts in units of 2^-12. Angles
in radians. For each scalar search evaluate a uniform grid spaced 0.005,
then ternary refine the best grid point's adjacent interval to width
<=1e-8, ties toward smaller parameter. Score against unrounded formula
predictions, not printed decimals. No fit chooses the gate or the window.

## Joint decision and reproduction

At every step enforce exact local continuity, Gauss, norm, link
circulation, Faraday, Ampere, flux and signed energy including applied
work. For H=Bz before the kick, twice the field energy is
sum(E²+4H(H-curl E/4)). Add cumulative sum((E+E') dot J) for each
connected source. The result must equal its initial value. This is
work accounting with a prescribed support. No Hamiltonian is inferred.

All 18 standing and four driven rows plus every exact and control check
are conjunctive. A miss stays a miss. No selected retries. Report
stdout SHA-256 and audit the two earlier stdout streams separately.
Require at least 16 actual behavioral mutation kills and passing tests.
From the repository root run with Python >=3.11, PYTHONPATH=src,

    python experiments/walk_light5.py
    python experiments/walk_light5_mutants.py
    python -m pytest -q tests/test_walk_light*.py
    python experiments/walk_plasma3.py
    python experiments/walk_plasma4.py
