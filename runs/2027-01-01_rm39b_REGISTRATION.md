# RM-39b | Does a radiating encounter remain trapped after refining the matter step?

JC, 2027-01-01. Base 0a7734f6d54ee410efebf9ba95252d33e87d07e8.
Freeze by local SHA-256 before any pilot, preparation, test or comparison.
No stochastic input. No refits. Hard cap 10,800 CPU s including tests.
A failed audit invalidates its run. Disclose coding failures and reruns.
Keep negative scientific results. One result per case, no trajectory selection.

## Dynamics and prediction

Inherit the [RM-39 registration](2026-12-31_rm39_REGISTRATION.md)
(SHA-256 d942e43d0934d80da439747b0cb56fdd5ed9981d488ccece97f9e785d973afc4)
except for the named matter update and additional comparisons below.
Do not change the signed charge, HH surface, field law, or work band.

SUBCYCLE32 stores synchronous integer momentum in 1/64 old units.
Use centered K = sum p²/(4096·4 M U) with these integers. Take 32
kick-drift-kick microsteps per original tick. Each half kick adds
the current chemical impulse plus a constant electric impulse in
these units. Drift each component by nearest-even p/(64·32·M).
One provisional pass with the old gather gives endpoint current
and provisional Yee fields. Average the old and provisional electric
gathers (both at old positions, average their rounded values then
round ties-even). Redo the motion from scratch with this fixed gather.
Commit one field update from the old fields and actual endpoint
current. No iteration to a stopping tolerance. Book both works from
each half impulse dotted into the sum of momenta before and after,
using the centered kinetic denominator. No defect correction.
Predict drift below the original boundary cap as the leading chemical
quadrature error scales approximately as 32^-2. Report peak absolute
drift and signed values at original ticks 294 and 720 as well.

In 2D the transverse pole has radial integral
integral k dk delta(c_l² k² - Omega²) = 1/(2 c_l²).
The time derivative supplies Omega, the angular mean transverse
projection is 1/2. With the outgoing factor pi, 2D measure
d²k/(2 pi)² and sinusoidal time mean 1/2, this gives
P_tick ~ g Omega j_peak²/(16 c_l²), c_l=1/2 cell/tick, g=49 eV
(see [XB-9g](2026-12-28_walk_radiate9g.md)). The coherent total
normalized current of the horizontal dipole is j = v_phys dt/dx.
For dx=7 Å and dt=1 this is Omega v_peak²/4 eV/tick.
One period emits pi v_peak²/2 eV, about 1.41 meV at 0.030 Å/tick.
This selects one encounter at 0.35 meV but escape at 20 meV.
The shoulder has time scale sqrt(8256/30) ~ 17 old ticks.
Use RM-39's prospective estimate of 130 approach, 80 fast and
50 return ticks. Larmor predicts energy per passage, not an absolute
time of flight. These are pulse and long-wave estimates.

Halving dx AND dt retains c_l and j for a fixed physical trajectory,
halves Omega and energy per tick, and doubles ticks per passage.
Hence the same one-pass capture in about 260 and 520 ticks,
respectively. Predict fine/coarse capture tick ratio 2 within 15%
[1.70,2.30]. As an independent check on that explanation require
the ratio of cumulative signed perturbation fluences at the two first
outer turns in [0.70,1.30]. The wider allowance covers pulse bandwidth,
finite flight time and the altered electrostatic stiffness. Missing
capture fails scaling. No measured times set either tolerance.

## Matched geometry

Coarse n=768, radius 24. Fine n=1536, radius 48. Preserve physical
box, duration, contour scale, R, g, masses, HH and launch separation
109/64 Å. Use 6n even/odd circulation sweeps and original curl cap.
On the fine grid the old cell centre is a vertex. Place it at (h,h)
with h=n/2, translating the periodic box as needed. Keep the cloud's
physical footprint by averaging four fine CIC subcharges displaced
by (±1/2,±1/2) fine cells from each ion. Each carries one quarter
of its sign. Equivalently use weights (1/4-d/2,1/2,1/4+d/2)
about h in x for offset d in fine cells, and (1,2,1)/4 in y.
Use the original floor to 256 MD units. Require |d|<1/2.
This keeps a 7 Å span between extreme deposit nodes and the same
dipole moment but does not guarantee identical static energy.
Simply narrowing the original cloud at fixed g would quadruple
the coefficient k and could remove the escape saddle.

Write C=R s/14 as in RM-39. Coarse x links carry C at each of two
rows initially before relaxation. Fine x links h-1 and h each carry
(C/2,C,C/2) at rows h-1,h,h+1. Jx is minus their change, Jy=0.
The fine x gather averages the two columns with transverse weights
(1,2,1)/4. Check transverse symmetry to kick precision. Bias is
-3R/14 coarse and -3R/28 fine to retain -1.5 s eV cross energy.
Impulse coefficient per grid tick is unchanged since dt/dx is fixed.
Use 16 microsteps on a fine tick and twice its electric impulse in
each half kick so that the chemical step and momentum units agree.
Recompute k and barrier from each prepared mesh exactly as in RM-39,
including the 1/65536 Å grid and first maximizer. Require an interior
saddle. Launch at nearest centered kinetic energy to that saddle
plus the registered excess less initial U. Preserve both signs
and one-dimensional symmetry. Verify optimized loops on small boxes
against scalar field evolution and coarse production transitions.

## Score before looking

Run low live to 720 old ticks. Stop hot live and matched low static
at first return to r>=r0 or horizon. Do this at both resolutions
with all tick limits doubled on fine. Require all ten original checks
at each scale (preparation, start, entry, first turn, timing, retention,
transfer, detector, static escape, hot escape). In particular, require
first trapped outer after inner and census entry, r<rb and
P<B*-0.175 meV, time in 87..780 old ticks, a second inner and no
recrossing of rb since first inner. Preserve the 0.1 eV live band
and all per-step exact audits. P=K+V_HH+U(s). At first outer and
end require |H-H0|<0.0875 meV and Hrad>0.350 meV. Use signed
net RM-39 fluence above 0.350 meV by turn+80 old ticks and at end,
and peak exterior magnetic term above 0.175 meV. The two controls
must bounce and escape, with census entry in the hot row.

New direct Poynting test at both first outer and horizon in each low
live run. Require |P0-P(t)-Phi(t)| < 0.0875 meV with no allowance
added for storage or drift. Phi is the independent signed contour
sum for e=E-E0 and B, with RM-39's staggered face products, checked
against the exterior account each tick. The scale is one quarter of
the incident excess, as for drift. Also report bare loss of K+V and
the full E,B surface integral. For these, independently sum the
change of interior staggered field energy and exterior Faraday defect.
Require exact local balance
bare loss - full flux - interior change = exterior defect - total drift.
Bare loss alone need not equal full flux when the interior stores
energy. Neither balance is a fitted subtraction from the direct gate.
Overall RM-39b requires both ten-check panels, these flux checks,
and both scaling predictions. Report all misses separately.

Zero-bias diagnostic, coarse only. Remove just the initial uniform
mode, retain the low run's incoming momentum, cloud and all other
parameters. Run live and static through first return to r0 or tick
720. Predict both return after entering and bouncing. With U=k s²/2
there is no separating saddle. Call confinement radiation-specific
only if live avoids that return with a second inner turn and static
escapes. Do not substitute a later turn in the rising electrostatic
potential. Also run a more sensitive matched pair at 0.350 meV
initial kinetic energy above the r0 surface. Predict live retention
and static return here. This latter test concerns the launch surface,
not free-space binding. These diagnostics are outside the main score.

Separately predict zero differences on the full unchanged RM-39
clean-room panel (640 seeded, 2×4096 cold, 3×256 contact, published
root pins) and the new integrator comparison built in tests from
the same frozen primitives. Reference SHA-256
1605c6d394c1b2460f56fdc6756fa9ce582f18f55f7ef878580e67fe8e259d4c.
Record event tables, hashes of lossless per-tick records, CPU and
command streams. Do not infer a molecular rate or 3D hydrogen physics.
