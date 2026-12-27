# EA | Does the integer walk amplify the XB-6 modes?

2026-12-27. Local prospective protocol on 9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0.
Freeze and hash this file before any new map, fit, test, mutant or trajectory.
The four decisions belong to the original [map registration](2026-12-27_xb6_linear_instability_map_REGISTRATION.md)
(SHA-256 87530295e8249f2e7f3edea84dfb3340e15266b440ef147763b48473a5c0a3fc).
Neither subsequent eigenvalue calculations nor estimator checks can reset them.

| ID | side N | (mx,my) | s | FULL gamma per tick |
|---|---:|---|---:|---:|
| U1 | 48 | (4,0) | 2 | 0.05391 |
| U2 | 32 | (2,0) | 2 | 0.04619 |
| U3 | 32 | (4,0) | 3 | 0.07133 |
| C1 | 32 | (4,2) | 2 | 0 |

Require all three U rates within 10% inclusive and C1 strictly below
0.005. Score unrounded. Measure FEEDBACK_OFF and PHASE_OFF separately
on every identical launch. Demand both cut rates below 0.005 for the
interpretation that both parts of the loop are necessary. Require identical
electric and magnetic histories and zero work in the two cuts, nonzero
crossings somewhere in FULL and FEEDBACK_OFF, none in PHASE_OFF,
and a FULL field departure. Report each gate even if others fail.

## Exact history and finite window

Use the v0.3 Yee law, identity frames, p=44, q=0, rest carrier, no drive.
For k=2 pi (mx,my)/N form the backward dual curl of the plaquette
round_even(2^30 cos(k dot r)), using the XB-6 decimal cosine. This is
one quarter the XB-6 plaquette scale, giving room for amplification
while putting the launch well above a ternary step. No eigenvector tuning.
Each history starts on the stated N-square torus. Periodic tiles or an
exact cyclic translation quotient may remove identical copies. Check
the lift against the full N-square production Light for at least four
steps and against ordinary production tiles through min(136,last).
The production horizon is 136. For longer rows continue the same
integer recurrence through at most 400 without altering tracked contract
files. Allow larger integer storage in the experiment only. Publish the
136-prefix result separately. No clipping, restarting or phase smoothing.
Require integer local Gauss (with the compensator in feedback-off), total
mobile charge and both pair norms lifted to the stated box at every slice.
Audit continuity, Yee, kick, flux, streaming and signed field energy/work.
Any failed audit invalidates the run.

Before each step inspect the proposed unrounded link angle
(v - gain e)/(904 B) on every link, gain 355 or 0 in phase-off.
Stop just before the first arrival with max absolute angle >= 0.0035
rad or after tick 400, whichever comes first. This operational saturation
is loss of headroom in the finite phase range, not evidence of nonlinear
leveling off. Fit ticks 0 through the last consecutive arrival strictly
below 0.002 rad, ending at the first crossing even if it would later recede.
Include tick 400 if eligible. Treat fewer than 33 samples as a failed fit.

## Blind amplitude fit

Measure the complex E Fourier coefficient using exp(-i k dot r) at link
tails. Apply the Hermitian projection on (1-exp(-i ky), exp(-i kx)-1)
and divide by its genesis value. Fit this complex amplitude as a sum of
exponentials. A standing wave crosses zero, and a growing component can
be weak beside an oscillating one. Taking logs of raw samples would mix
them. Use a shifted Hankel pencil with floor(length/2) rows, all adjacent
pairs, SVD threshold strictly above 1e-4 times the largest singular value,
at most ten retained components (the DB quintic in z+1/z). Fit complex
coefficients by least squares on all samples. Of the components with
L2 norm at least 2% of the record norm take the largest log modulus per
tick, including real poles. No target, wavevector, expected frequency
or sign restriction enters the fit. Require finite results, a supported
component and relative L2 reconstruction residual <= 0.02. Missing
growth or a failed fit cannot pass a U prediction. Apply the same fit to
the smooth XB-6 initial-value trace over the identical ticks as a diagnostic.
Also report the projected peak relative to launch and the fit through
min(136,window end). No alternate diagnostic changes the decision.

## Smooth map and checks

Use the XB-6 13-variable FULL tangent and float64 complex eigenspectrum,
gamma=ln(max |z|). Count gamma > 1e-9 on [-pi,pi) squared at uniform
64 and 256 points per side for s=1,2,3. Report raw counts and maxima.
A repeated neutral root can split under roundoff. Independently remove
the fixed neutral factors using the DB secular polynomial, distinguish
resolved instability from numerical splitting and tabulate stable
intervals along fixed kx cuts including both signs of ky. Supply a way
to recover all grid cuts. Check the long-wave limit analytically at
the origin and compare nonzero small k on and off axis. These are
diagnostics, not retroactive edits to the map or the four gates.
Use single-thread BLAS. Require focused pytest checks, >=12 actual
behavioral mutation kills and byte agreement with published XB-3 to
XB-7 and DB outputs. No hardware calls. Preserve null or contrary results.
