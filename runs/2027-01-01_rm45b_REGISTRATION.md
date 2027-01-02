# RM-45b | Return through the original cuts

NE, 2027-01-01. Base 80168999593e0d7bd382f6ab97765fea651fa8fe.
Freeze by local SHA-256 before preparation, tests or trajectories. No external
timestamp. Known evidence includes RM-40/42/45 tables and rejection details.
No pilots, fitted thresholds, recentering, restarts from rejected states or
replacement cases. Limit 10,800 CPU seconds summed over workers and checks.

## Fixed experiment

Use n = 768, 1152, 1536, 6n periodic preparation sweeps, original wrap cuts
at n-1 on both axes, w=128, unchanged quadratic loss and support, original
source and bias, 7 angstrom spacing, SUBCYCLE32, nearest 0.350 meV excess
launch per box, HH, detector radius 24. Start each at zero. Score all 4,001
boundaries through tick 4,000. Keep RM-45 unchanged as the negative control.

Test the production planar gather in place of the experiment's collinear
restriction. Interpolate transverse links at each ion, then round signed
impulses. Use the old positions for both gathers, a provisional pass, the
componentwise nearest-even mean and a fresh committed pass. Carry both y
momenta, kinetic work and support reaction. No impulse projection. The sparse
accelerator may run only while the original cell footprint is exact. Verify
both passes including y drift, and fail closed on any violation. Compare
against full scalar deposits, currents, gathers and receipts on a small mesh.
No new law. Do not change historical entry points, files or decisions.

## Decisions

For each size predict all of the following, jointly required for dynamics PASS.

* No rejection, original 0..720 trace digest from RM-42, curl/R < 1e-7,
  RM-40 capture through 720, first outer turn T exactly 293 and signed
  outward perturbation fluence at T strictly above 0.350 meV.
* From the first inward bounce to 4,000 stay strictly inside the saddle.
  At least one outer turn in [2n,2n+720] and positive final loss. Score the
  last plateau tick as in RM-45. Report all turns, crossing, end depth, loss,
  peak open and closed drift, peak transverse impulses and momenta, and hashes.
* Peak absolute closed drift |delta(K+V+Hfield)+D| strictly below 0.0875
  meV, evaluated exactly at every boundary. Keep the 0.1 eV guard, Gauss,
  continuity, sign totals, momentum with support, work and detector checks.
  Use the same rounding and no subtraction of detector flux from drift.
* Recheck the archived RM-40, RM-42 and RM-45 trace pins, including centered
  and periodic successes. For the three historic failures require identical
  accepted prefixes and identify the first offending stage, tick, column,
  Ey and rounded value. Replay legacy cases with unchanged settings. Compare
  exact trace bytes via SHA-256 and summary files via byte comparisons.
  Reuse identical preparations and prefixes. Report any coverage gap under
  the cap. A mismatch fails preservation. Incomplete evidence stays open.

## What a return means

The cited RM-45 registration has NO upper bound on reflected energy.
Its 0.350 meV bound is a lower bound on outgoing fluence, 0.0875 meV
bounds drift, and its late paired inequalities concern separation. Leave
the requested historical energy comparison undefined. Do not infer it
from retention, contrast, or dissipation.

Register two separate NE checks. First, for each actual pair report the
largest net inward excursion max(Phi(u)-Phi(v)) for 2n-516 <= u <= v
<= 4000. Predict less than 0.350 meV, the nominal launch excess. This
uses the original signed detector and can include near fields or hide an
inward wave under simultaneous emission. It is not isolated reflection.

Second, isolate the echo for a specified normally incident probe of the same
two unequal sponge profiles. Use the exact 1D transverse Yee reduction,
initial E=0 and B(i)=2^28 max(0,256-(i-h)^2)^2, h=n/2. Compare with a
vacuum line extended by 4,002 cells on each side at identical resolution,
pulse and rounding. No source after launch. For each n report the maximum
over 0..4000 of the difference-field staggered energy on i=h-24..h+24
in meV per transverse cell, and its fraction of the initial pulse energy.
Use the positive square completion of the global staggered form, distributing
electric squares equally to incident plaquettes. Predict peak below 5% of
the pulse energy. This probe tests normal incidence only. Neither new test
supplies a retroactive RM-45 bound. Report each decision independently.
