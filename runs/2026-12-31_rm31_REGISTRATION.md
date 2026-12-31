# RM-31 | FB | One reversible surface for both Zeldovich directions

Local prospective freeze, 2026-12-31. Base 5d05fd0e60a4b13bc29466ef2ddae3d65ec04fec.
RM-23, RM-24b, RM-28 and RM-30 (including the open controls) are known.
No law-21 simulation, static scan, rate, balance or reversal result before
hashing this file. No external timestamp. No retuning, trajectory selection,
pilot, early stop, replacement samples, rescaling to equilibrium or product cut.

## Prediction and decision

Predict PASS on all ten point tests and 64 exact returns. For reaction 6
(O + N2 -> NO + N) and 7 (N + O2 -> NO + O), require at each of 2000,
2500, 3000 K that kf / kref is in [1/3,3]. Use experiments/zeldovich.py
reference as in RM-28, in cm^3 molecule^-1 s^-1. The evaluations are
3e-10 exp(-38400/T) and 9.7e-15 T^1.01 exp(-3120/T), respectively.
At 2500 and 3000 K for each pair require (kf/kr)/Kmodel in [0.5,2].
Use RM-30 equilibrium() unchanged. All bounds inclusive. A zero, missing
or nonfinite rate fails its tests. No SE, slope, JANAF or other override.
The kinetic decision requires 10/10. Exact return is a separate required
mechanical test. Report misses without changing the model.

## Law fixed here

ZELDOVICH_SADDLE, law 21, 0x434D0014, st-chem-v20. Law 15 plus a
positive term for every ordered N-O-O path with distinct sites. With
r = NO and s = OO in angstroms, add 0.55 eV H(r) W(s) per path.

    u = 4r - 7
    H = (1-u^2)^3 for |u| < 1, zero elsewhere
    t = clamp(2s-3,0,1)
    W = 1 - 10t^3 + 15t^4 - 6t^5

Differentiate both factors, apply opposite radial impulses, include
both choices of central O. Use law-15 integer distances (floor sqrt
in Q32), Q40 products rounded nearest-even, and law-15 kick units.
No launch decision, history, velocities, temperature or direction
in the surface. Both isolated wells and case 6 remain unchanged.
One effective surface for the doublet and quartet. The height is
the rounded multiplicity-weighted TS1 energy scale from RM-24b
((8.07 + 2 x 15.01)/3 kcal/mol, about 0.55 eV). The bump uses the
existing NO switching interval and its midpoint. This is an ansatz,
not a calculated transition state or a fit of the full surface.

## Sampling and scoring

Use qct.sample_air and RM-23/30 observer unchanged. In signed channel
order 6, 7, -6, -7 (negative means independent reverse NO launch),
use zero-based group j=0,1,2,3 and launch index i=0..n-1.
Seed = 31020261231 * 10000000 + j * 1000000 + i.
Counts (180000, 30000, 30000, 150000), proposal K (10500,2500,3000,9000).
Double the old forward 6 count because of its low effective count at
2000 K. Use fixed 3 angstrom disk, flux, internal proposals and integer
preparation from those runs. No directions share starts. Use one
trajectory per draw at all applicable temperatures. Score only fate 1
(sole product by 300 fs, 200 fs persistence). Identity, unresolved,
guard and escape score zero. Include all starts in normalization.
Track integer momentum and endpoint cross-energy errors. No claim of
a full block audit for the kinetic campaign. Check native vs Python.

Use unchanged weights(Tp,T,gap,E+K) = (h,g). Rate = pi 3^2 1e-9
sqrt(8 kB T/(pi AMU mu)) sum(hg w hit)/sum(h), with qct.air_mu in
the direction sampled. Statistical factors in channel order are
3/QO, 6/12, 3/(4 QNO), 6/(QO QNO) using RM-24/30 partitions.
These are fixed electronic multiplicities, with no mask. Report
30-group delete-one jackknife SE (i mod 30), effective reactive count,
largest share, sum(hg)/sum(h), counts and CPU time. Propagate independent
kf, kr SEs in quadrature as in RM-30. Temperatures share paths.

## Reversibility

Use the first 16 random starts per group (64 total) without selection.
Integrate 512 blocks of 8 fine ticks with exact block audits and a
1/100 eV band, reverse the centered momentum, integrate another 512
blocks with the same forward map and reverse again. On staggered p the
flip at position x is -p-2J(x), since centered momentum is p+J.
Reflect clock t about tick 4096 at each flip (8192-t). Compare every
mirrored boundary and require exact initial integer fields including
clock, policy and state root on return. No undo or stored-state restore
as a substitute for integration. A rejected block fails the test.
