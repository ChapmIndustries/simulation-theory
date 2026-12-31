# EA | CO + OH | RM-27c | 31 December 2026

Local SHA-256 freeze on 3a3a03ff401ea96b0a589a39f0175fd1cf5bcf87.
No external timestamp. The separately registered law-19 diagnosis and
coefficient algebra precede this freeze. No law-20 evaluations or new
launches yet. I predict two bent minima and a composite FAIL. Restoring
two minima need not fix the finite-time single-surface branching fraction.

## Static intervention

HOCO_PATH, 20, 0x434D0013, st-chem-v19. Keep HOCO_SADDLE's complete
base, halo, masses, clock, link and update rules. For each ordered
O–C–O–H chain add W times (V minus the isolated law-19 energy of
these four atoms). Count energy at C. All other interactions stay.
Use the same Q32 floor lengths, Q40 cosines and nearest-even Q40
products and quotients as law 19. No floating point in the ledger.
Differentiate with the product and chain rules. Use opposing edge
kicks and balance the scaled old motif kicks at C. The code specifies
rounding order. No rates, lifetimes or trajectories in this construction.

Use u,v,w from C to O, C to attached O and attached O to H, lengths
r,s,h and direction cosines c=u·v, d=v·w, g=u·w (normalized).
W is a product of cubic smoothsteps, 3t²−2t³ clamped at either end.
Rise then fall on r (.80,.95,1.42,1.65), s (.85,1,1.65,2.04),
h (.55,.70,1.10,1.32) in Å. Also rise on C…H (1.28,1.61),
O…O (1.58,1.98), terminal O…H (1.33,1.65) to protect repulsive
cores and exclude double assignment. Span <5.01 Å. Define
p=(1−c²)(1−d²), z=(g−cd)/sqrt(p), regularizing the denominator
below p=.04 with its tangent .1+2.5p and clipping z to [−1,1]
(use the interior derivative at endpoints). Interpolate both the
five rest coordinates r,s,h,c,d and their positive stiffnesses
linearly from trans to cis with (1+z)/2. Shift the rest positions
of r,c,d towards TS1 by smoothstep(s,1.38,2.04), then those of
r,s,c,d towards TS2 by smoothstep(h,.99,1.32). For each deviation
y form A=ky²/2. Only for positive s and h deviations replace A by
A/(1+A/D) with D respectively 1.25 and 1.50 eV. Add all five
terms, the torsional polynomial in z and the reactant zero to get V.
These windows, interpolation and stretch softening are modeling
assumptions, approximately on the scale of the well depths. The
correction vanishes in open neighborhoods of both old saddles.

Authoritative constants ×10^8, energies in eV and distances in Å.
Two rows of rest positions then diagonal stiffnesses, polynomial
coefficients in ascending powers, TS1 and TS2 coordinates, zero.

    117630346 133927676 96068227 -60313029 30614576 8323027563 3809264977 5094114694 1370803613 461122454
    118149153 132640570 97020803 -64658574 31068248 7870252435 3029567736 4653855421 1604522593 574674757
    -87985768 4450946 -38141681 -613222 1650788
    112942951 212971580 96742378 -55016935 5170371
    116518619 120788115 133120463 -92021102 42386662
    -1586602142

Use Nguyen et al. doi:10.1021/jz300443a SI geometries and Li et al.
doi:10.1063/1.3680256 Fig. 1 and Tables I–II (electronic heights
and harmonic "This work" rows). Diagonal stiffnesses minimize log
frequency residuals of the in-plane Wilson GF modes at each well.
Quartic matches energies at z=−1,0,+1 (−29.59,−20.29,−27.82 kcal/mol)
and endpoint slopes from torsional frequencies and inverse inertias.
Check well depths, mode errors, TS heights and actual connections.
Report flaws. Do not refit. Statics are separate from the kinetic gate.

## Prospective test

Adopt runs/2026-12-30_rm27_REGISTRATION.md (SHA-256
376e464943349cf7c9cafddf575245ddbfcefb057eaa29e124212de69a650637)
for the entire launch, raw flux including electronic factor once,
Joshi–Wang reference with +139/T, geometric hysteresis, 150 fs retention,
1.2 ps post-contact horizon, guard and observation rules. Replace law,
seeds, populations and decision only. Python Random seed
27220261231*10**7 + 1000*T + i, i from 0 to N−1, (T,N) equal to
(1000,24000), (1500,16000), (2000,12000). Full 4.1 Å disk. No pilot,
replacements, rate tuning or changes to N. Numerical failure invalidates
the run. Exact momentum and endpoint energy checks, 0.1 eV guard.
Allow identical deterministic restarts. Report raw hash, counts,
Wilson 95% intervals and unresolved-as-success sensitivity. No ZPE filter.

PASS requires ALL of the following on point estimates. Undefined fails.

* At all three T, raw k / k_ref in [1/3,3].
* For S = (ln k2000 − ln k1000)/(1/2000 − 1/1000), |S/S_ref−1| ≤ 0.50.
* At all three T the Kaplan–Meier first-spell median conditional on
  ever HOCO is in [100,1000] fs inclusive. Censor a still-running
  first spell at termination. Report this component separately.

This last band is a broad diagnostic choice. Its lower end exceeds a
single nominal HOCO torsional period, its upper end probes substantial
trapping before termination. The O(1 ps) crossed-beam averages in
Caracciolo et al., doi:10.1021/acs.jpclett.7b03439, are neither thermal
medians nor first geometric episodes. Do not claim a measured band.
