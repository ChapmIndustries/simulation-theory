# RM-20 | YB | 30 December 2026 | Before new evaluations

Base 4fb88418eb35f95c3ad24e1b964102db3a013d3e. Local SHA-256 before
training, new tests and trajectories. No external timestamp. Prior RM-15,
RM-17 and RM-18 results and proposal known, including 73/1450 for
TRANSFER channel 6 at 1500 K. Same draws are a paired intervention.
No rate tuning, deletions, outcome-dependent sample sizes or rescoring.

## Decision at 1500 K

PASS iff both conditions hold.

1. On RM-17 case 4 starts 0 through 1449 inclusive, the full new
   channel 6 point rate divided by the in-range Baulch high-temperature
   expression 1.54e-8 exp(-8810/T) lies in [0.5,2] inclusive. Count all.
   Also report 95% Wilson bounds with z = 1.959963984540054 and whether
   wholly inside. Reference uncertainty separate. No alternate reference.
2. Channels 1–5 and 7 on the RM-17 TRANSFER seeds must be exactly
   unchanged, a stronger requirement than a statistical null. Cases 0–3
   have fewer than five atoms. Use that identity for shared integrations,
   including the complete RM-17 controls (12000/18000/6000/3300) where
   pre-existing totals can be reused by proof. Directly rerun paired
   prefixes at least 2800/5000/3000/1150 respectively, with a single
   evaluation allowed where the two kernels coincide. Check matching
   against archived TRANSFER rows and exercise both dispatch paths.
   Channel 7 here means the original residence flag only.

Use unchanged RM-15 starts, clocks, pair identities, escape and observers
per 2026-12-29_rm15_REGISTRATION.md and RM-17 seed expression in
experiments/reactive_md_rm15.py. bmax = R including 5.6 Å for case 4.
Report capture (first interfragment pair within 2 Å), intact escape,
product separation, retained product, outer 10% radius hits, and paired
discordances. Repeat case 4 on 9, 11, and 12 (RC only). Paths may be
shared only on proof of identical launch and no added kick along them.
Expect lower retained fraction per capture for full vs RC only, uncertain
vs 9. Factor-two test is on full alone. Record failure even if marginal.
Run a separate byte regression against RM-15, all original cells and
laws. Aim for full archive within the approximate four CPU-hour budget.

## Law amendment frozen before fitting

The schematic is insufficient for a PES or stationarity claim. Use
the proposal's compact scalar five-role residual on TRANSFER only,
law 11, ruleset 0x434D000B. All eight phases. Four quintic arm
windows (rise start, flat start, flat end, fall end in 0.01 Å) for
x,y,OO,spectator OH respectively (65,85,132,165), (75,100,201,245),
(96,115,152,185), (60,80,110,145). Product of cubed positive parts of
1-z² for q,R and the three cosines, halfwidths 0.68 Å, 0.60 Å and
0.55 each. Linear transfer, HOO and water cosines -0.250380004,
opposite transverse substituents. No blockers. RC lengths
(0.96966,1.800,1.331,0.96966), TS proxy (1.170,1.300,1.300,0.96966) Å.
Target relative values -0.2541 and -0.06288 eV above a -11.611 eV datum.
Subtract bare TRANSFER on those fixed rounded structures to determine
coefficients only. Q59 projections and final nearest-even tuple rounding.
Check targets separately from kinetics. No claim of a true saddle.
Check 2.45 Å plus perturbation halo for cross OH at launch.

## Descriptive stabilization experiment

New case 5, 1024 paired H|OO starts (case 2 indices 0..1023) per
density, same 2.9 Å impact disk, 1500 K. Add four independently moving
Ar atoms of mass 40907/1024 u in periodic cubes of side 32, 20 and
14 Å. Number density 4e24/L³ cm^-3. Seed the Ar stream separately by
adding 2000000000000000000 to the H|OO seed. Uniform placements outside
the pair supports including one coordinate halo. Maxwell velocities,
including relative translation of the reactive COM and bath, remove
total momentum, stagger with the actual kicks. No redraw during flight.
TRANSFER on HOO. All Ar pairs purely repulsive, 16 max(0,1-r²/R²)^4 eV
with R = 3, 3.5, 4 Å for H, O, Ar partners. Integer energy and paired
differences. This is a finite model for energy transfer with repeated
images, no attractive dispersion or fitted energy accommodation.

Observe 500 fs after first H–O contact within 2 Å, cap precontact at
3000 fs. End a miss on an outgoing original pair beyond the launch
sphere before capture or on any reactive separation over 5.5 Å.
Require the same O–O and one fixed H–O link by RM-15 hysteresis
through the last >=200 fs, at least one post-contact Ar–reactive
interaction, all Ar–reactive forces out of support at the endpoint,
and final synchronous internal HOO energy after COM subtraction
below -5.127 eV (10 meV inside the lowest separated channel).
Retain misses in the denominator. Report these gates, endpoint
energy drift, and the rate proxy pi bmax² times mean relative speed
times the joint fraction. This stricter proxy still has a finite horizon.

Predict an increasing stabilization probability and k_model/k_inf
with Ar density, descriptively only. Report k_model/k_Troe and both
falloff fractions using Li et al. (2004), DOI 10.1002/kin.20026,
section on the low-pressure limit and Table I, reaction 9. Molar cgs
k0 = 9.04e19 T^-1.5 exp(-248/T), kinf = 1.48e12 T^0.60, Fc = 0.5,
Pr = k0 nAr/(NA kinf). With g=log10(Fc), z=log10(Pr)-0.4-0.67g,
d=0.75-1.27g-0.14z, use F=10^(g d²/(d²+z²)) and
k_Troe=kinf Pr F/((1+Pr) NA) in cm³ molecule^-1 s^-1.
No claim of agreement with experimental pressure dependence.
