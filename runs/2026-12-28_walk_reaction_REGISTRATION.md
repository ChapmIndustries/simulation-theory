# XB-12 | Can the walker pay for its own wave?

MD, 2026-12-28. Base 142ec5ecf7f95e6d93726ffbcd29a4f570aa220b.
Local SHA-256 freeze. Publish hash in chat before new predictions,
evolution, controls, witnesses, mutants or tests. Verify at runner entry.
Implementation can follow. Emit and hash a forecast record before data.
Do not change the plan after looking. Report errors and any code repairs.
Same-input restarts allowed. No external timestamp. Existing XB-7, 9,
9b, 9f, 9g and YA results are known. No new trajectory has been run.

## Decisions

The primary question is damping in the actual unmodified Grover transfer
law. Score N16 AND N32 below. A rejected unsupported launch is FAIL for
damping, not a time series of zeros. Register the obstruction O separately.
It cannot convert a FAIL to a PASS. A separate constructive test D20 AND
D15 uses a new mechanical rule in the dipole sector. It cannot rescue N.
Report each row, controls, obstruction, companion and primary separately.
A broken exact check, failed control or forecast validation invalidates
the affected test. No deletion of inconvenient windows, cases or bins.

## N. Native two-way test

q=16,32, flux 1/q, Landau frame A, 96 square torus, charge +4, compensating
fixed negative launch charge, cold excess fields, original rounded launch,
Grover move and nearest-even feedback as in XB-9. The full supported run
uses 124 steps and must reproduce the published ON energy transcript
SHA-256 in each case (9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90,
659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8,
respectively). Check first changed links 11,16 and actual return to
matter after the switch (nonzero change of charge density relative
to the same state propagated with bias alone within the next 4 ticks,
allow a parallel bias-only continuation from the last unswitched state).
No need to repeat the old one-way or gauge ensembles. Keep K/S only
for that fingerprint. Field-off control at each q sets mobile coupling
and countercharge to zero, holds the guide, no E,b. Require exactly
constant M and zero work for 124 steps.

Use T=2U and D=spinor norm denominator. Define positive mechanical
M=256 sum |(T−T†)psi|²/(16D), with links at the last applied step
(bias at genesis). Thus M(theta)=256 sin²(theta) on a U eigenmode.
This is a new kinetic calibration in field-energy units, even under
sublattice reversal. It is not inferred by subtracting field energy.
Use XB-9g H, W=J dot (E+E')/2. Local mechanical switch cost is the
difference of the site summands at old psi between new and old links.
Fixed-link transport preserves the sum. A supported site receives
W minus switch cost. Check exact joint energy every tick, as well as
norm, continuity, Gauss, Faraday, Ampere and excess flux. Include
doubled momentum as in YA section 5 with incoming direction minus the
arrival slot, opposite coin and field impulses to the fixed constraint.
Unbounded integers, real cyclotomic coefficients, no rounded state.
A finite support may start at 2^24 per cell, with a proven uniform
bound or explicit checks. Its changes and the native K/S diagnostic
are alternative accounts, never both added. Support OFF admits only
zero work by the apparatus (local test, no bank borrowing). Reject a
failed proposal atomically. Compare the first unsupported proposal
to the supported launch. If denied, complete the entire supported run
and report its mechanical and field changes and frequency as diagnostics.

Native power prediction uses the 9g outgoing shell with the spatial
form factor of the two ideal launch levels, not the filtered W6 power.
Use the two normalized unrounded XB-7 modes at q with equal amplitudes,
zero outside the launch, apply G and take the charge-4 outgoing link
cross term at omega=2 pi / T_XB7, using the periods from radiate_metrics.
For exp(−i omega t), peak link current is 4 times conjugate(out1)
times out0 on the forward slot minus the reverse at the head.
Use the infinite-plane 9g shell integral at 128 and 256 midpoint panels
per quadrant after u=Dwave sin²(alpha). Require positive power with
relative change <=1e-8 and x-link check against the elliptic formula
within 1e-8 relative. Use the finer value P. Under the stationary
two-level approximation forecast mean loss P per tick over 0..124,
p1=1/2−124P/(M1−M0) using Harper angles, and zero frequency drift:
the frequency is the level spacing, population loss changes amplitude.
Report range validity. Score N only if support-off completes, predicted
population is physical, mean loss positive and within 25% of P, and
absolute difference of fitted frequencies on 0..62 and 62..124 <=
0.02/T_XB7. Fit c[t+1]=u c[t]+v by complex least squares to normalized
charge centres in each inclusive window, f=|arg u|/(2 pi). Require
rank two, |u|>0, both within 10% of the initial predicted frequency.
Require net positive outward 9g signed fluence through R=16 over all
124 steps in an accepted unsupported run. This gate checks emission,
not equality of far fluence and cold-start total field energy.

## O. Predicted obstruction under the frozen transfer rule

Predict a strictly positive first field increment and zero mechanical
increment for both native launches, hence rejection. Also construct at
each q on n=2q a width q, height 2 closed rectangle with corner (0,0)
in array coordinates. At alternate vertices put +1 toward the next,
−1 toward the previous vertex. The vertical legs have zero phase.
Require unchanged quantized links, exact normalized spinor recurrence
at tick 2, and H1=8/L, H2=8q/L² with L=2(q+2). Verify coefficient by
coefficient. O passes iff all of these statements hold at both q.
This tests impossibility for an autonomous energy of the normalized
walker and sampled links with fixed parameters, even nonlinear. It
does not rule out new dynamical variables or a different force law.

## D. Constructive recoil test, separate from the Grover question

A charged three-site dipole with a mobile centre of charge. Two links
east and north from the centre of a periodic 160 square, all fields
cold. t=0..128. z=(0,0), v=(1,0), m=64, g=1. Directions in x,y order.
B0=20,15 independently. R rotates +90 degrees. Use
    B=B0 (1+floor(256(1−|v|²))/512)
    b'=b−C E/4, E'=E+C* b'−J
    m(v'−v)=B R vbar+g Ebar, z'=z+vbar, J=g vbar
where bars are endpoint averages and only the two source links carry
current. Solve locally and exactly. K=m|v|²/2. No work reservoir.
The energy-dependent magnetic deflection is an explicit constitutive
choice for a measurable chirp, not a consequence of 9g. Check K+H,
field work, Gauss, flux, continuity and doubled momentum including
impulses on the immobile guide each tick. Control g=0 at each B0
must have K=32, cold fields and the pure Cayley rotation all 128 ticks.

Forecast with no data. Let s=K/32, initially 1. For each of 128 steps
use smooth B=B0(1+(1−s)/2), w=2 atan(B/128), F=sin(w)/(4 AGM(1,|1−Dwave|)),
Dwave=4 sin²(w/2). Orthogonal currents in quadrature have total peak
power 2 F s cos²(w/2) by 9g. Subtract that predicted power from K
once per tick. No field trajectory in this forecast. Predict mean loss
(K0−K128)/128 and drift of the mean angular step (last 32 minus first
32, radians/tick). Measure by signed angle between consecutive velocities.
Also report in cycles/tick. Require positive rate within 20% relative,
positive drift within 30% relative and positive net signed 9g outward
fluence through both R=8 and R=16 over all 128 ticks. Require a nonzero
difference from g=0 in v and a nonzero feedback change to current
relative to the free motion. No return from periodic copies can reach
either cut in this window. Failure of steady-state or point-source
assumptions counts as a miss. No inferred field-energy subtraction
for K. Charge-off is not a frozen radiating source.

## Reproducibility

All state transitions local by stages. Global observers and validation
do not steer a move. Use deterministic Python and NumPy, no hardware,
no tuning, record raw commands and SHA-256. At least ten distinct
behavioral faults must be killed by tests, not by source hashes.
