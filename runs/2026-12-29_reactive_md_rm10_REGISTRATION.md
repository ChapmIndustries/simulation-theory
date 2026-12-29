# RM-10 | Oxygen chemistry with the water correction

SB · 2026-12-29 · base ffaf685384243d64abda939d0622c4246b387886
Local SHA-256 commitment before any scoring run, including genesis,
optimization, controls or tests. No external time witness. No fit to
trajectory output. A failure stays a failure. Only errors preventing
the implementation of this written procedure may be repaired, with
disclosure and retention of prior output.

## M · isolated calibration

Use gas-phase ground-state 0 K formation enthalpies from ATcT 1.222
(https://atct.anl.gov/Thermochemical%20Data/version%201.222/), then the
first kJ/mol ZPE entries in Burgess Table 11, DOI 10.6028/jres.121.005.
In order H, O, H2, O2, OH, H2O, HO2, H2O2 these are

    h = 216.034 246.844 0 0 37.275 -238.905 15.070 -129.423
    z = 0 0 26.07 9.42 22.14 55.46 36.70 68.35

Use products minus parent with h−z, divided by 96.4853321233, for
effective equilibrium depths in eV. Compare minimized ground basins
against separately relaxed fragments at infinite separation. Check all
six atomizations and H2, O2, OH to atoms, water to H+OH, HO2 to H+O2
and OH+O, peroxide to OH+OH and HO2+H. Require every absolute error
≤0.050 eV. These Hess cycles reuse data. Derived D0 adds no new gate.

Use equilibrium targets (Å and degrees), NIST WebBook X-state re for
H2 0.74144, OH 0.96966, O2 1.20752, NIST CCCBDB internal coordinates
for water 0.958 / 104.4776 and HOO 0.971 / 1.331 / 104.29. Use
Herberth et al. Table 5, DOI 10.1016/j.jms.2019.05.011, for HOOH
OH 0.962, OO 1.4518, both angles 100.0, absolute dihedral 113.7.
Each bond within 0.003 Å, each bend within 0.3°, torsion within 1°.

Search the integer energy on rounded Cartesian coordinates in a
periodic box with no image contact. Vary every chain bond, bend and
torsion independently. Two starts offset together by ±0.02 Å, ±2°,
±6° torsion magnitude, opposite hands. Coordinate descent with steps
0.02 Å and 2°, halved 15 times, at most 256 sweeps per scale. Require
convergence, exact intended bond graph, every gate at both minima,
agreement to 0.0001 Å, 0.01° and 0.000001 eV after reflection, and
positive definite internal Hessian (central differences with steps
0.001 Å and 0.1°). Score all six molecules. Predict M passes. This
is in-sample calibration, with no claim of a global search.

## B · matched interventions

Take mixture_shell.genesis(), seed 281228, box 24 Å, 256 H, 128 O
as 128 H2 and 64 O2. Require original root
ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b.
Make two paired experiments. Fresh uses its positions, discarding
the hot momenta. Ignited uses the common positions after 3072 closed
v0.6 blocks from law.State.start(original, 1/10), discarding those
momenta too. Report the starting census of each. No outcome-based
choice of checkpoint. The hot preparation does not score as 1500 K.

For each pair run v0.6 and v0.7 for 2048 original intervals each
(16384 fine ticks), clock reset to zero on entry. Same heat-bath
target 1500 K throughout. At entry and every 64 completed blocks except
the last, redraw each atom with HeatBath v0.2 _draw at period 1, delay
0, hot=cold=1500, using elapsed original intervals and permanent ID,
seed 291230 for Fresh, 291231 for Ignited. Pass zero kick for identical
centered draws p. Set staggered R=16p−J with this arm's current fine kick.
These are external simultaneous collisions. No temperature feedback.
Measure T=2Ksync/(3·384·kB), kB=8617333262/10^14 eV/K. Report mean
and range at the measurement points. This thermostat changes transport.

Carry the exact v0.6 schedule and all nine audit samples per block.
At a refresh, post heat to the bath equal to pre minus post cross
energy, recoil equal to gas momentum lost, and translate the reference
by minus that heat only. Require the original ±0.1 eV band inclusive
after adding cumulative heat throughout. Check cross-work identity,
rounding bound, species, tick, momentum including recoil, continuity,
and both census inventories. Require completion and mean sampled
temperature within 1350–1650 K in each arm for B. Report receipt and
census digests, cumulative heat and peak corrected energy excursion.
Use integer gate comparisons. No changed step, restart or discarded
sample on failure. At 1800 process CPU seconds in any one trajectory
or preparation stop at the next block and withhold a pass. Budget
9000 CPU s total including tests. Independent processes are permitted.

Use the same strict water_census.census on v0.2 bond flags in both
arms, over whole connected components. Sample every 16th completed
block before refresh, 128 observations per arm. Report quarter means,
endpoint and full means, including H2O2. Score arithmetic differences
of the last 64 sample means v0.7 minus v0.6 in molecules per box.
The predeclared directional test P uses Ignited. Predict H2O rises
by 4, acceptable +1 to +10 inclusive, and HO2 falls by 3, acceptable
−8 to −1 inclusive. The water well deepens and H capture by O2
becomes less favorable than in the older effective well. Changes
in competing channels or kinetic trapping could defeat both signs.
For Fresh predict little activation and no resolvable change in either
count (each difference within ±1 inclusive). Require both predictions
for P. RM-10 passes only if M, B and P all pass. Report each gate
regardless. One paired realization per preparation, no independence
assumption about successive samples, no rate or equilibrium inference.
