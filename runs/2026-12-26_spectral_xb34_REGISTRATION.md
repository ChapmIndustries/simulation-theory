# BC | Can we separate the two rhythms and reverse the pulse?

Local registration, 2026-12-26. Base cf13eee70c63ff080d4a11c98630e65344330bac.
I have seen the original registrations, results and review SV. This is a
prospective diagnostic on known histories. Freeze and hash these UTF-8 LF
bytes before any new trajectory, test or fit. Verify the digest before
launch. Keep every miss. Neither original decision rule changes.

## Histories and observables

Replay all positive histories with the production laws, in the row order
of [XB-3](2026-12-26_walk_plasma3_REGISTRATION.md) and then
[XB-4](2026-12-26_walk_plasma4_REGISTRATION.md). Within each row include
genesis and every integer tick through the last. Require the old registration
digests and the following SHA-256 values over concatenated positive state
roots, one raw 32-byte root per slice, time fastest.

- XB-3, 27 × 1025, 33fa3da40e69aa841abe1448cbbf2699ba3688d71762e9f28afc389831f0610d
- XB-4, 12 × 137, 94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506

For XB-3 use base, fine and half settings (Q,p) = (2^30,17), (2^31,17),
(2^30,18), each s=1,2,3 with n=s²/64. For XB-4 use m=0,1,2,3 on the
32 by 32 diagonal quotient, n=9/64. For each, take full, feedback-off,
phase-off in that order. Fit only the 9+4 full positive fields. Require
each disconnected field to be constant. Do not assign frequencies to it.

Use exact unreduced integer pairs. For XB-3 the series is (2^p U, B).
For XB-4 it is (2^44 sum_r w_r e_x(r), B sum_r w_r²) with positive-run
pulse weights w_r from XB-4 and electric numerators e. Thus both start
at one. Use the same spatial weights for either sign. No readout floors,
burn-in, smoothing, crossing selection or trimmed window.

## P1. Two frequencies from one record

Prediction, in radians per tick, with g=355/904, C=1 for XB-3 and
C=cos(2πm/32) for XB-4, A=gn(1+C)/2,

    ωs,f = acos((C ± sqrt(2-C²-A))/2),   P = 2π/ωs.

The plus sign gives the slow oscillation. The fast frequency depends
on density and wavelength. The slow brackets from the frozen plans
are open for this stricter check. The fast column is for orientation,
rounded here only. Score against the formula.

| Case | Slow period in ticks | Fast rad/tick |
|---|---:|---:|
| XB-3 s=1, all settings | (113.335, 113.336) | 1.569259985 |
| XB-3 s=2, all settings | (56.514, 56.515) | 1.564622245 |
| XB-3 s=3, all settings | (37.502, 37.503) | 1.556793988 |
| XB-4 m=0 | (37.502, 37.503) | 1.556793988 |
| XB-4 m=1 | (37.800, 37.801) | 1.576228146 |
| XB-4 m=2 | (35.932, 35.933) | 1.631705153 |
| XB-4 m=3 | (28.960, 28.961) | 1.716398126 |

Only the offline readout uses binary64. Divide the integer pairs once,
never convert the huge operands separately. Initialize from differences
d of the data to cancel any constant. Put x_i=d_(i-1)+d_(i+1).
Least-squares fit d_(i-2)+2d_i+d_(i+2) = a x_i + b d_i at every
available center. The roots of z²-a z-b are 2 cos ω. Sort the two
frequencies in (0,π). Neither targets nor brackets enter the estimator.

Fit the original data by unweighted least squares to

    D + S cos(ωs (t+1/2)) + F cos(ωf (t+1/2)).

All five parameters are free. The phase origin follows from preparation.
Extend the frozen XB-4 tangent recurrence back two steps using f0=f1=1,
f2=1-A, f3=1-A(1+2C). It gives f(-1)=f(-2)=1, so reflection about
-1/2 preserves the recurrence and initial values. This includes XB-3 at
C=1. Allow a fitted constant even there. Initialize amplitudes linearly,
then use Gauss-Newton on the full residual, halving steps to keep ordered
interior frequencies and nonincreasing squared error. Stop for frequency
steps at most 1e-12 rad/tick or no further numerical improvement. Cap at
24 iterations and 16 halvings per iteration. Reject rank loss, invalid
roots, nonfinite output or nonconvergence. No frequency substitution,
restarts or bracket clipping.

Predict all 13 slow periods strictly inside their respective brackets.
For all 13 require |fitted ωf - predicted ωf| <= 0.0001 rad/tick,
|F| >= 0.001 and |F| >= 5 times the fit residual RMS, with |S| >= 0.1.
The frequency allowance is under 1/60 of one Fourier bin even for the
long records. The amplitude conditions guard against reporting a
frequency for an absent line. Decide on unrounded values. Both branches
must pass on every full row for P1.

Descriptive checks only. Also release both phases (add both sine terms)
and report periods for comparison. Apply the original crossing operations
to ideal two-branch traces and to just their slow cosines to separate
beat contamination from finite interpolation. Neither can rescue P1.

## P2. Exact sign controls

E means electric field. Velocity v means physical probe flux J/n on
the corresponding oriented edge, including in feedback-off. At uniform
density this is the XB-3 arrival imbalance divided by total weight.
The XB-4 array named v stores a phase coordinate, not this velocity.
With identical positive denominators and n, compare raw signed current
and field numerators by integer addition, with no tolerance. Run both
signs from scratch, same initial spinor, no negating a measured trace.
Check both axes at every tick including zero, every representative,
all settings and modes including the disconnected controls.

XB-3 admits only U0=+1. Keep that constructor intact. Independently
evolve the exact nonlinear Bloch form used in tests/test_walk_plasma3.py
for u0=+1 and -1, H=2^p, (x,y,z,h)=(0,-H,0,0). Each step kick
h <- h-355u unless phase-off. With a=nearest_even(Qh/(904H)), take
b=4Q²-a², c=4Qa, R=b²-c², I=2bc, K=b²+c². Simultaneously set

    (x,y,z) <- (I y - R z, I z + R y, K x)
    (H,h,u) <- K (H,h,u)

then subtract s² z/128 from u unless feedback-off, requiring exact
division. E=u/H, v=z/(2H), with opposite y components. Match the
positive calculation to production each tick in B=2^t H units, including
phase and probe. Expect exact reversal for all rows since a is odd,
K and R are even functions of a, and y stays even under the reversal.

XB-4 uses two production setups with pulses (w_r,-w_(r-1)) and
(-w_r,w_(r-1)). Recompute the pinned background div E0-n for each.
Test two distinct claims, reporting them separately.

1. Pointwise P2 requires E and v to reverse on the **same edge** at
   every tick. A single nonzero sum fails it. Record first failures and
   counts, without stopping the comparison. Expect m=0 to pass. For
   m>0 the requested identity is stronger than the spatial symmetry.
   I suspect a failure already on hop 3 at x edge 0 from products of
   phase gradients. Expect phase-off to pass and feedback-off E to stay
   odd even if its probe fails.
2. Modal P2 requires exact oddness of the field and probe projected on
   the injected mode, summing with w_r for x, -w_(r-1) for y. Also
   require oddness under reflected pairing, matching x edge r to
   -1-r and y edge r to 1-r modulo 32. Predict PASS in all cases.
   Reflection swaps the carrier-normalized pair and reverses oriented
   links. Equivalently a translation by 16, 8 or 16 representatives for
   m=1,2,3 reverses w and preserves the carrier, implying the projection
   result independently. Neither projected nor reflected agreement
   counts as same-edge agreement.

## Reporting

Run PYTHONPATH=src python -m experiments.spectral_xb34 at repository
root. Use deterministic LF stdout in matrix order. Record its SHA-256.
Check a synthetic two-tone record, missing tones, registration drift
and controls. Report failures on their merits. Overall strict PASS
(exit 0) requires complete matching histories, constant controls,
P1 and both P2 checks. Any scientific miss means FAIL (exit 1).
An incomplete run, bad input or integrity failure cannot qualify.
This local freeze supplies ordering only, without a public timestamp.
