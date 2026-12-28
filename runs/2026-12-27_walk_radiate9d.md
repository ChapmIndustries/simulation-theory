# XB-9d | Finite pulse after a turning current is clamped

**FAIL to qualify. The registered attempt is INVALID.** A spectral
prediction failed before the receiver measurements. Later, the
mean-current control violated the exact two-cell physical guard. The
registration forbids replacing an invalid run. There was one attempt,
no change of grid, no relaxed tolerance and no second trial. Neither
the promising transport numbers nor the post-stop null can earn a PASS.
[XB-9c](2026-12-27_walk_radiate9c.md) retains its own FAIL.

## Why this test was worth making

The [IB diagnosis](2026-12-27_XB9C_DIAGNOSIS.md) locates XB-9c's
unexpected work in the spatial projection of a still-active source.
Clamping all charge after two turns removes that current everywhere.
The static longitudinal and harmonic fields remain. The observer
subtracts both at release before measuring what escapes. The main
forecasts concern source spectrum, finite-time energy capture and
flight time at two new radii. They are independent of the identity
that a source-free annulus has zero projected work.

The source is the integer one-way XB-9c walker for 39 transitions.
A floating point observer advances each prescribed charge separately
on a 544 square, then follows the unforced field through tick 256.
The exact clock, charge continuity, work, ledger and guard on the
128 source box passed. The receiver uses only neighbour differences.
Fourier projections and the mode sum never change the contract or
feed back into evolution.

## A forecast already missed before the stop

| Quantity per unit q squared | Turning | Constant time average |
|---|---:|---:|
| Source-only predicted H_T | 0.154864071657 | 0.057544804845 |
| Energy within 1/39 cycle per tick of 1/P | 0.129031100092 | 0.039130373378 |
| Fraction in that band | 83.319% | 68.000% |

The signal floor and majority forecast held. The mean-current control
retained **30.3263115%** of the turning source's band energy against a
maximum of 10%. This quantity comes from the 39 applied currents,
before any free-flight guard contact. The two drives have identical
integrated current and final charge. The release comparisons of charge,
longitudinal and harmonic fields passed. The control failed to suppress
band energy by the predicted factor of ten.

The control still drives a spatial circulation. Its finite rectangular
envelope has modal amplitude proportional to
sin(39 omega / 2) / sin(omega / 2), up to phase. A zero near the centre
frequency does not suppress the entire band. The band is wide for a
two-turn pulse. This is a possible explanation of the failed expectation.
The ratio is between two different drives. Quadratic energies include
interference, so it is not a measured fraction of the turning signal
that one may simply subtract.

## Completed receivers, partial evidence only

These are **diagnostics from the aborted attempt**. The time interval
is 40..256. Each side had positive integrated signed flux. The ratios
below use the independent current-only H_* with no rescaled detections.

| q | H_* | I52 | I68 | max field in bias units |
|---:|---:|---:|---:|---:|
| 1/128 | 9.4521528111e-6 | 9.4520642401e-6 | 9.4513545544e-6 | 0.000406822 |
| 3/128 | 8.5069375300e-5 | 8.5068578161e-5 | 8.5062190989e-5 | 0.001220465 |
| 4/128 | 1.5123444498e-4 | 1.5123302784e-4 | 1.5122167287e-4 | 0.001627287 |

All three imply I52/H_* about 0.99999063, I68/H_* about 0.99991555,
and the difference about 0.00007508 of H_*. Normalized I52 and I68
round to 0.154862620510 and 0.154850993019 for all three loads.
They share an orbit. Even in a valid trial this homogeneity would
mainly check the linear implementation. All completed turning runs
stayed below 0.01. The worst scaled numerical residual printed for
those loads was 4.458e-16, against 1e-9.

The mean control reached H_T=5.6196098481714e-5 at q=4/128, as
predicted. The run stopped during its coast. The code reports first
passages, fitted slopes and the conjunction after all receivers.
These lines were never reached. The histories were in memory only.
There is no measured delay to report, and the all-receiver weak gate
was incomplete, so the fitted power-law test is ineligible. Do not
infer a full transport verdict from the rounded totals.

## Why the guard failed

The registration's 8+256+2 bound works for the turning history.
I applied it to the time average as well, overlooking that the average
already includes the 39th crossing on the very first tick. The control
can start at extent 47. A conservative support calculation needs
47+255+2 < L/2. Here L/2 is 272. The guard tests exact zeros of
the physical field, before any Helmholtz subtraction.

**Post-stop diagnostic.** The first offending tick can be derived
without another history. On the west front at transition 39, all paths
to x=-46 on the preceding slice must have gone west 38 times from
x=-8. Let w_y be the squared norm of the unnormalized outgoing west
Grover port on that initial column and D=1099510193681 times 4^39.
There is one incoming port on the front, so all four outgoing weights
there are equal. Only transition 39 contributes to these extreme
unit-current samples.

    j_x(-47,y) = -w_y/D
    j_y(-46,y) = (w_y-w_(y+1))/D

With w_0=62292301 and w_1=75268724, the leading curl is zero in
exact arithmetic. Applying the receiver's binary64 divisions by D,
39 and 32 and its ordered differences leaves b_2(-47,0)=2^-157.
The outermost stencil coefficient on every further west step is 1/4.
In particular b_226(-271,0)=2^-605, about 7.531e-183. This lies on
the two-cell guard. The first magnetic support is within [-47,45]
in each coordinate, and E can reach one further cell on the positive
side. The stencil rules out earlier contact. Other sites can tie.

This timing and value are reconstructed from the launch, not printed
by the exception. The new two-site test checks the arithmetic.
The positive guard detection does not establish contamination of
either contour by a periodic image. It does invalidate the attempt.
Even an enlarged domain would leave the separate question of spectral
contrast to be tested afresh.

## Remaining control and fault coverage

After the stop the untouched gradient null was executed once in
isolation with its frozen parameters, using only the drive dimensions.
This **diagnostic** gives max absolute net charge 0.03125,
H_L=0.0001220703125, H_T=0 at release and end, peak free field
7.4234e-19 and zero maximum cumulative flux at either cut. This is
consistent with a nonempty static charge distribution without
transverse transport.

All 21 single-fault cases were detected. Twelve use a three-step
miniature drive with an explicit expected audit. They cover the source,
spectral phase and normalization, field updates, split, contour,
staggering and energy. Nine use synthetic histories to test early and
late arrival, sign, retention, gap, scaling and three null failures.
Clean counterparts passed. A crash does not count. These tests
exercise the implementation separately from the scientific result.

## Provenance

IB on base 0d8b73636689591cdb4a0afcdff2a8f570508d6d. The
[registration](2026-12-27_walk_radiate9d_REGISTRATION.md) was frozen
at 21:21:53 UTC on 27 December 2026 in local commit
0e07eb2a16418af5aefbc162a0bf919dc2344b22. This is local evidence
of ordering, without an external timestamp. The attempt launched
at 21:23:42 UTC, before the miniature tests and mutants.

    registration SHA-256 9ddb68b33f9b327741eaa9ddb2f43937157cec993d5a2d56c891928b549dbed5
    runner SHA-256 299ecf899c34e1241bdca52d22c8421f5e901ae2f6860011d78f00010d918037
    ledger SHA-256 92626572702825e558f9971a028339fc55b9a7045491e8d3a43d595d248feff6

The handoff includes the complete command streams, including exit 1
and the traceback. The main command on Linux was
`python -m experiments.walk_radiate9d --sequential` with affinity
restricted to CPU 0, PYTHONPATH=src, Python 3.12.16 and NumPy 2.3.5.
The as-run source is retained, including its stopping condition.
The attempt supports no claim of mechanical energy loss, feedback,
steady radiation or uniquely cyclotron-generated power.
