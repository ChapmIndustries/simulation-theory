# RM-45 | Does biased planar capture survive a return trip?

MC, 2027-01-01. Base b6c2c1d1e981c4331a8be31c08900f1e3fe8b06c.
Freeze these bytes by local SHA-256 before any preparation, trajectory or
test. No external time stamp. Prior information is RM-40 and RM-42,
including the published tick 293, 720-tick traces and small-mesh
transverse rejection. Budget 10,800 aggregate CPU seconds including
checks. No pilots, outcome-dependent windows or replacement trials.

## Geometry and cases

Repeat the SUBCYCLE32 slice of [RM-42](2027-01-01_rm42_REGISTRATION.md)
unchanged except for duration. This selects the three widths in cells
n = 768, 1152, 1536 with w = 128 and the periodic n = 768 with w = 0.
S = 32 throughout. Use live coarse biased HH, 7 angstrom spacing,
6n relaxation sweeps, the same saddle and nearest launch momentum for
0.350 meV excess, radius 24 and the same signed flux. No velocity scan.
Preserve both passes, integer rounding and all guards.

At c = 1/2 cell per tick a central axial out-and-back path of n cells
takes 2n ticks, also the single periodic transit time. With h = n/2,
the source centre is at plaquette h. The original cut n-1 is h-1 away
on the near side and its periodic copy is h+1 away on the far side.
The first nonzero sponge plaquettes are h-129 and h-127 away. A
nominal return from distance d takes 4d. Use H = 2n + 720 so even the
far cut and a burst emitted near the first inner turn at 184 or outer
turn at 293 fit easily. Include both t = 0 and t = H.

| n | Near sponge return | Nominal box return | H |
|---:|---:|---:|---:|
| 768 | 1020 | 1536 | 2256 |
| 1152 | 1788 | 2304 | 3024 |
| 1536 | 2556 | 3072 | 3792 |

These are geometric scales, not sharp fronts or a guarantee for slow
dispersive modes, diagonal paths or many reflections.

## Primary decision

* Each original absorber will reproduce T within 2% inclusive of 293
  (integer 288..298), pass RM-40 capture on the 720 prefix, and remain
  below its saddle radius from its first inner turn through H. Require
  at least one further outer turn in [2n,H], and positive loss D(H).
  T is the first outer turn, last tick of a plateau before decrease.
  The late test concerns persistence. A later field cannot change T.
* The periodic control will also stay captured through H, have T = 293,
  an outer turn in [1536,2256] and identically zero sink. I further
  predict a detectable periodic return in the paired comparison below.
* For every primary row require the exact 0..720 RM-42 trace hash,
  initial curl/R < 1e-7, positive fluence > 0.350 meV at T, and
  max |drift + D| < 0.0875 meV. Keep the 0.1 eV live band and exact
  charge, support momentum, kinetic, Yee, detector and flux identities.
  Report peak open drift separately. Record turns, sink, post-return
  maximum separation, end energy, trace hashes and last accepted tick.
* All four original rows must complete and pass for primary PASS.
  A guard rejection is a failed completion, not physical dissociation.
  Preserve the accepted prefix and identify the rejected step. Do not
  project out a transverse impulse. Keep partial evidence distinct from
  a test through H. Report the paired test separately.

## Prespecified symmetry check and paired return diagnostic

Independently run all three absorbers with the identical periodic
preparation and a one-plaquette translation of both cuts to index 0.
Use d = min(i-1,j-1,n-1-i,n-1-j) in field and loss calculations. The
physical indices 1..n-1 are now symmetric about h. The nearest layer
return scale is 2n-512. Keep n, w, H, detector, ion and field rules,
guards and thresholds fixed. Expect all three to meet the absorbing
gates above except for the exact hash of a differently bounded field.
Require equality of separation and momentum through 720 with the
corresponding original. Compare the translated accelerated solver with
scalar updates past a small-grid return. These runs cannot rescue the
primary verdict.

At n = 768 compare periodic with the centred absorber. Predict that
the largest absolute separation difference on [1536,2256] exceeds
0.000001 angstrom and is greater than ten times the maximum over
[0,1000]. Use integer coordinates or exact fractions for decisions.
Report peak size and tick, first unequal separation and the maximum
absolute pair-energy difference on the late interval. Boundary contrast
is not a reflection coefficient. Also report any late saddle crossing,
even if the pair subsequently returns. Use only summary tables in git.
