# XB-4 | Will a standing wave follow the dispersion of the walk?

AA · 2026-12-26 · Prospective local registration · RationalPhaseWalk v0.2
Base fb12df0a005284cd353db5a992cd7148b448b2d1. Freeze and hash these
LF bytes before trajectories or tests. Verify that hash on launch.
All parameters below are fixed. No data fit, frequency search, seeds,
burn-in, window changes, omitted modes or substitute shots.

## Box and preparation

Take W=H=32 with periodic axes. Use r=x-y mod W, so k=2πm/W measures
phase per step in r. The Cartesian wavevector is (k,-k), of length
√2 k. This longitudinal direction gives an exact invariant subspace
of the 2D law. Its free group speed at the carrier vanishes along r.
Test m=0,1,2,3 in that order, each full, feedback-off, phase-off in
that order, 136 ticks each. No y average or spatial mean field enters
a hop. Translation by (1,1) permits storing one site per r.

Inject i^r (1,-i,1,-i) in E,N,W,S order. Mobile charge per initial
unit of weight is 9/256, n=9/64 per site. Use identity gauge frames,
zero magnetic field and zero initial link angles. Put ε=2^-14 and

    w_r = nearest_even(2^30 cos(k(r+1/2)))
    Ex(r) = ε w_r / 2^30 = e_r,   Ey(r) = -e_(r-1)
    beta(r) = div E(0) - n = 2(e_r-e_(r-1)) - n.

This is a fixed background perturbation, with no subsequent external
drive. It predicts a static component. Do not assume that the field
itself changes sign. A wave is a spatially resolved oscillation
about that offset. At m=0 the background is uniform.

Use a sum/difference Hadamard on each of EN and WS, a single hop
and the positive-link phase with its conjugate on reverse hops. Kick
theta' = theta - g E, g=355/904, retaining the unrounded value.
For each edge take a=nearest_even(3^17 theta'/2). Write it in twelve
balanced ternary digits d_j, a=sum d_j 3^(17-j), j=6..17.
Reject overflow. A nonzero digit contributes (3^j+i d_j)/(3^j-i d_j),
a zero digit contributes 1. Keep D=product(3^(2j)+1) even at zero.
All amplitudes have divisor L sqrt(2^t), L=D^t. Expect L at t=136
to have 59494 bits. Field scale denominator is 2^(44+t) L².
Use the curl pair of LatticeEM with exact Faraday coefficient 1/4.
Subtract physical signed charge crossings J from the curl-updated E.

Feedback-off retains the measured walk and its phase response but
subtracts no J. Include a compensating source (n-rho,-J) so total
Gauss and both continuities still hold. Phase-off suppresses the
kick from genesis, with ordinary feedback. Both should give constant
E. Only phase-off should have zero probe current for the whole run.

## Derivation in advance of measurement

Work in the smooth, infinitesimal-pulse tangent, taking resolution
to infinity first. For EN divide out i^r [-(1+i)/√2]^t and the
respective initial components (1,-i). Write the remaining pair as
1+M±d. The coin with the carrier changes the deviations to M±i d.
WS=(-1)^t(i N,-i E) pointwise because E and S move together along
+r and N and W along -r. This also pairs their transport phases.
The x and y currents are opposite with a one-r shift. Hence curl E
stays zero. On a +r edge put delta=-theta_x. The two arrivals take
phases -delta' from the left and +delta' from the right.

Let C=cos k, S=sin k, c=cos(k/2), h=sin(k/2). Use exp(ikr) for
nodes and exp(ik(r+1/2)) for positive x edges. Write the Fourier
components of (Re M,Im M,Re d,Im d) as (iX,iY,u,v). Adding and
subtracting the two translated deviations and expanding their squared
moduli gives

    delta' = delta + g e
    X' = C X + S v                  Y' = C Y - S u + h delta'
    u' = S X - C v                  v' = S Y + C u - c delta'
    J' = n(h X - c v)               e' = e - J'.

Initially all perturbations except e are zero. Gauss gives
n X=2h(e-e0). For a varying mode z=exp(-iω), use n X=2h e,
n c v=(z-C)e, n c z u=(1-C z)e and delta'=g z e/(z-1).
Eliminating Y leaves

    (z-C)^2 + (1/z-C)^2 + A = 0,    A = g n c²
    cos ω± = (C ± sqrt(2-C²-A))/2.

The plus sign gives the slow pole. At zero k this reduces to
4 sin²(ω/2) cos ω=g n/2 as in XB-3. At zero coupling the slow
sideband is Ω=acos(C/√2)-π/4. Its group velocity dΩ/dk is
S/sqrt(2-C²), in r per tick. Thus Ω~k²/2 and the free contribution
to squared frequency starts at k⁴/4. The feedback also disperses.
Writing R=sqrt(2-C²-A), the coupled slow derivative is
S[1-(C+gn/4)/R]/(2 sin ω+). A fitted constant thermal velocity
would miss both the carrier curvature and the initial dip.

Use both poles and the static particular solution. Multiplication
by z² gives the following normalized field recurrence with unit
initial amplitude. The constant right side comes from the -e0 in
Gauss, equivalently from eliminating X with the pinned background.

    f0=f1=1,   f2=1-A,   f3=1-A(1+2C)
    f(t+2) = 2C[f(t+1)+f(t-1)] - (2C²+A) f(t) - f(t-2) + 2(1-C)²
    J(t)/e0 = f(t-1)-f(t),    DC = 2(1-C)²/[2(1-C)²+A].

The recurrence uses C rounded to the nearest multiple of 2^-50
and otherwise exact rationals. Pulse and cosine rounding are fixed
before launch. Brackets below concern the ideal slow pole.

| m | free group speed | ω+ rad/tick | period lower | period upper |
|---|---:|---:|---:|---:|
| 0 | 0 | 0.167539 | 37.502 | 37.503 |
| 1 | 0.191481 | 0.166221 | 37.800 | 37.801 |
| 2 | 0.357407 | 0.174861 | 35.932 | 35.933 |
| 3 | 0.485653 | 0.216955 | 28.960 | 28.961 |

## Gates fixed for all histories

1. Require exact total norm, mobile continuity, sourced Gauss, signed
   crossings, curl updates and the work balance on each step. Check
   L, clocks, both field orientations, zero magnetic field and valid
   bins. A missing or rejected step, bad registration, bad integrity
   check or missing control invalidates the run. Record an ordered
   SHA-256 over one raw state root at t=0..136 per row, time fastest.
2. At every r and t=1..136, compare Ex/ε and Jx/ε separately with
   w_r/2^30 times f(t) and f(t-1)-f(t) respectively. For each series
   require positive reference power and total squared error at most
   1/400 of reference power. Floor each value times 2^48 and use
   (abs(difference of floors)+1)² above and max(0,abs(reference
   floor)-1)² below. This tests the full spatial pattern as well as
   the temporal trace, including DC and fast beats.
3. Independently measure the period. At t=0..136 let P(t) be the
   dot product of w with the vector of observed normalized field
   floors. Suppress DC and reduce coin beats by taking

       Y(t)=sum_{j=0..16} binom(16,j) [P(t+j-7)-P(t+j-9)],  t=9..127.

   This symmetric binomial filter multiplies a sinusoid's centered
   difference by 2^16 cos^16(ω/2). It uses neither predicted pole.
   For all positive to nonpositive crossings interpolate at
   t+Y(t)/(Y(t)-Y(t+1)). Require at least three and the mean
   successive interval (last minus first divided by count minus one)
   within 0.4% of BOTH bracket endpoints, inclusively. Decide with
   exact ratios. Require P1 > P0 > P2 > P3 for these measured periods.
4. Each full row must pass both spatial comparisons and timing.
   Each control must fail restoration, keep E exactly constant, have
   zero timing crossings and differ in measured current from full
   in at least one floor. Require nonzero feedback-off probe current
   at least once and identically zero phase-off current.
5. Separately check the original k=0 encoding, with no ternary
   approximation. For all 27 XB-3 configurations compare the actual
   4 by 4 grid with v0.1 through tick 8, extending the base s=3 full
   comparison through tick 136. Require byte-identical v0.1 encoding
   of comparable fields, amplitudes, impulse and accumulated work,
   and equality of the projected roots. The unchanged XB-3 runner
   must reproduce LF stdout SHA-256
   946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce.
6. Exercise genuine curl separately. In a full periodic 4 by 4 box
   with s=3, start with only Ex(0,0)=2^-14 and beta=div E(0)-n.
   Require first magnetic values -2^-16 at (0,0), +2^-16 at (0,3)
   and zero elsewhere. Compare identity frames to site phases
   ((3+4i)/5) or 1 in a checkerboard for eight steps. Require exact
   gauge-related amplitudes, equal fields and crossings, and a
   nonidentity plaquette transport at the first step. No wave-speed
   claim for this separate check.

Predict PASS. All gates are required. Keep failures, diagnose them and
report raw stdout hashes. Run from the repository root with PYTHONPATH=src
and Python 3.11+ using experiments/walk_plasma4.py, the unchanged
experiments/walk_plasma3.py and experiments/walk_plasma4_mutants.py.
At least 15 distinct compiled source mutations must each fail a named
assertion that passes on the original. No hardware. This is a finite
test of a particular coherent walk, not evidence of thermal equilibrium.
