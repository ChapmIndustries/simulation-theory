# RM-27h • KB • 1 January 2027 • isolated HOCO* on law 26

Prospective local freeze on 54eac608dc459ea2cb0159e0a891976639159e23.
No external timestamp. No new adduct drawn or followed. The separate
diagnostic registration SHA-256 is
a15e2ce7df26f2cfd9e598dbcc3597e3225a9c47bd566d4b4d45eafd8e472a31.
The reference and the previous cohort are known. This is a new-seed
replication at three calibration energies, not blind validation.

## Decision and prediction

Use unchanged HOCO_ESCAPE (26, 0x434D0019, st-chem-v25). With only
WKB removed the RM-27g rates are still 0.222/0.239/0.278 of reference.
Classical rotations by themselves do not resolve this. The matched
continuum calculation without zero-point energies yields 2.560/1.128/
0.792 for that cohort. It accounts for more than half the log deficit
in every bin, overshooting at the first two. Even at fixed 0 K heights
the direction is the same, though the lowest ratio rises to 4.184.
Law 26 local harmonic RRKM is much faster than trajectories. The soft
local modes, finite-amplitude section bottleneck, selection by angular
momentum and non-exponential exposure confound inference of a specific
incorrect barrier. No independently established residual rate defect
requiring one change to the PES at the requested resolution. Choose
the classical branch and no law 29. Predict PASS with greatest risk
of a high-side miss at grain 315. This is not a claim of accurate
branching or a universal limit on classical reaction dynamics.

## External classical comparator, fixed before launch

Use runs/2027-01-01_rm27h_mesmer.tsv SHA-256
d1d9a816a79031dd21412362d359d1b2e3c366f55f90edfaf016073b1f85b66a.
Only rows marked bare vote. These are derived RRKM calculations using
a separate continuum build of MESMER 1690b7c2744d17c9cacd3994717ef1f1e8fa6c3f,
Blitz et al. DOI 10.1021/acs.jpca.5c01814.s002, with the two He settings
and controls of RM-27f. No tunnelling, classical external and hindered
rotors, integral dE/nu per harmonic mode, no half quanta in the counts.
Remove estimated differential ground energies from 0 K stationary
heights. Z/cm^-1 for well, R5 TS, R6 TS, OH+CO are 4559.900,
3464.1165, 2763.875, 2953.78679. These use the projected real modes
plus quantum hindered ground levels where present, and nominal free
fragment frequencies. Use classical barriers 107.10+(Zwell-Z5)C,
110.04+(Zwell-Z6)C in kJ/mol, C=0.00012398419843320026×96.48533212331002.
Hold OH+CO excess fixed by adding (Zwell-Zfrag)/35 = 1606.11321/35
grains. Interpolate both printed forward rates linearly at this index
between bins g+45 and g+46 using nominal midpoints. Require positive
values and <=1% bath discrepancy. Use the primary bath, sum in s^-1
times 10^-12. Expected targets about 0.016797, 0.265989, 1.239039
ps^-1. Derive exact voting fractions from the TSV. No switching
references. Report fixed-origin continuum and full ME separately.

## Fresh measurement

Inherit the isolated sample and observer of RM-27g (registration
165ae8973ea720b750bffafe5a23a8e2b4fd4da66e49014514829a486c19b719)
and RM-27f (96bfa0526238b02ab9c8edcc7289f3a4ba7bf51d6d978227dd3a873f8a4bb203).
Use g = 315, 370, 425. Choose 960 starts per grain to reduce the
relative standard error by about sqrt(3) from RM-27g. Use Python
Random seed 27820270101 × 10^7 + 1000g + i, i = 0..959.
Order by i then g. Same core, shell acceptance, both wells, zero COM,
angular distribution, masses and step as RM-27g. Same OH+CO alignment
in the ledger, no change to launch energies. No thermal ensemble.

Stop at confirmed separated OH+CO, retained H+CO2 (150 fs) or
floor(16000 fs/dt) = 1609350 fine ticks. Charge every observed HOCO
tick, including re-entries and censored occupancy. No extending,
discarding, resampling, or adapting to interim results. k = number
confirmed / summed occupied ps. Estimate trajectory SE as in RM-27f,
report angular bands, counts, Wilson intervals, completion bounds and
timeouts. Only the three total-rate tests vote. PASS iff each k/k_bare
is in [1/3,3] inclusive. Any miss on valid data means FAIL. Branch
completion against the classical fraction ±0.05 is descriptive only.
The old quantum comparison stays failed regardless of this decision.

Require unique start roots and fresh addresses, zero exact momentum,
shell error <= 0.0001 eV, endpoint potential agreement and absolute
rational endpoint error bounded by (max native Q40 drift + 12)/2^40
<= 0.1 eV. Check first and last and first of each observed status per
grain with reference arithmetic. Compare at least 16 Python steps
per grain to native. Missing or invalid data, failed parity or
resource stop means INCONCLUSIVE. Allow disclosed implementation
corrections with identical deterministic restarts only. Cap 14400
aggregate CPU seconds including diagnosis, monitor production at
11500 CPU seconds and leave headroom for audit. Archive raw TSV under
2 MB, hashes, gate and diagnostics. No refit after launch.
