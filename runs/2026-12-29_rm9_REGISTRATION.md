# RM-9 | Can prolonged cooling erase the difference between two starts?

SA · 2026-12-29 · base ffaf685384243d64abda939d0622c4246b387886.
Hash this document locally before either forecast calculation or either
trajectory. Publish the hash with the handoff. No trusted timestamp is
claimed. No outcome selection, change of seeds, kinetic fit or early stop
for a favourable result. The forecast and MD are independent branches
after this seal. Bind both outputs to this plan.

## Static prediction

At each of 1500 and 1200 K use the full pinned RM-7 bath_forecast2 model
and its original coarse and fine grids, common shifts, kB, and 24³ Å³
volume. The base already includes labelled HO2 and H2O2. Recompute all
temperature-dependent weights, retaining strict paths H-O-H, H-O-O,
H-O-O-H with multiplicities 1,2,2, plus H,O,H2,O2,OH. Use 256 H and
128 O. Report fine counts, shares of components and fractions of each
element, plus residual atoms. Q requires positive finite marked volumes
and pair edges, finite counts ≥−1e−8 on both grids, elemental totals
within 1e−8 atom, maximum grid change ≤0.25 count and independent
oxygen-tag reconstruction within 1e−8 count on both grids. Report
disagreements as failures without fitting. Predict essentially complete
water in both static boxes (>127 waters). Only 1500 K is a dynamical
hold. These static estimates place no bound on the time to reach it.

## Matched initial value problem

Use the 24 Å periodic cube and ReactiveMD 0x434D0002 full tick,
dt = sqrt((1.66053906660e−17/1.602176634e−19)/16384) fs.
Use the native RM-8 force kernel with the v0.2 tick and HeatBath v0.2,
not RM-8's eight-phase evolution. R is mixture_shell.genesis(), seed
281228, 128 H2 and 64 O2. For P keep its ordered species and integer
incoming momentum per ID. In O ID order take the first 128 sites of
the same shuffle of product(range(2,24,4),repeat=3) using Random(281228).
Put O at the site, then the next two H IDs in ascending order at
(2549675538, ±3292951572, 0) lattice-unit offsets, positive second
coordinate first, in a random signed coordinate frame per molecule.
Continue the site RNG, shuffle [0,1,2] for axes and use two successive
choices from (-1,1) to sign the first and second axes. Require 128
isolated waters. These starts match half-step thermal inputs, density
and driving. Binding energies and hence initial total energies differ.

Use the identical heat_bath2.Law() and counter addresses on both sides.
The closed prefix ends at tick 4096, then cool from 7500 K to 1500 K
over 24576 ticks and hold from parent 28672. Period 256, seed 291207.
The hot prefix could destroy the initial product excess. Report both
sides after ignition and at hold entry, and distinguish convergence
during ignition from late changes. Check R against RM-7 A gas roots at
0, 4096, 57344 and ledger root at 57344. This is a deliberate extension
of one known history. It is not a new independent replicate.

## Length, records and validation

Fixed target 655360 ticks each (160 blocks of 4096, 11.43 times the full
RM-7 duration, about 52.12 ps). RM-8's observed 894.4 CPU seconds for
16384×8 mixture substeps suggests about 8944 CPU seconds for this many
single force evaluations across the two boxes, before differences in
chemistry, collision cost and removal of eight-phase overhead. Reserve
about 1200 CPU seconds for setup, analysis and tests within 3 CPU-hours.
If necessary truncate both at the first common block boundary with
combined trajectory CPU ≥9400 s or either side ≥5100 s. For independent
workers use the earliest boundary satisfying this rule and discard any
unmatched tail. Synchronize regularly to limit excess. An interrupted
worker may continue only from its exact last saved state with prior
CPU included. No replacement histories. No pass if resource-truncated.
Fail closed on an invalid transition. Use the final matched block for
the endpoint, and the last 65536 consecutive children, endpoint included,
for means, split into four consecutive groups of 16384. A shortened
run without that full hold window has no late score.

Audit each transition as in RM-7. Use integer or exact-rational state,
local reads, zero opening accounts, immutable elements, zero kick sum,
bounded drift, bare work identity and rigorous bound, separate thermal
heat H, numerical correction D and recoil. Require gas energy + H + D
equal to its own opening numerator and gas momentum + recoil zero at
every tick. Count complete components from strict integer bonds and
check both inventories. At every block boundary check Fraction energy
and replay the last transition using the original Python law. Record
peak |D|, peak and sum of absolute increments, hits, exact endpoints,
and a SHA-256 trace of raw checkpoint ledger roots including genesis.
Use rm-h2o/1 per side, all 4096-tick overviews including both ends,
first strict water with lowest O ID for focus, ±128 ticks by 16 clipped
to the run. Validate each export with water_census.validate_movie.

## Joint decision

I requires full duration and all identities and replay checks. Require
E, peak |D| ≤0.96 eV per arm as in RM-7, and T, positive net heat to
the bath and synchronized mean temperature 1350–1650 K in each final
window using K = Σ|2p+J|²/(16 M U), T = 2K/(3NkB). Require both

* C. Absolute R–P water gap ≤8 molecules at the endpoint AND ≤8
  between late means, down from 128 at genesis. Eight is twice the
  RM-7 per-arm water tolerance, 6.25% of the oxygen inventory.
* W. R ends strictly above 65 (at least 66) AND averages above 64
  in the final window. Also report the ordinary endpoint majority
  ≥65 and the fractions of ticks with at least 65 waters.

Overall PASS requires Q, I, E, T, C and W. Report all gate outcomes
and full late composition even on failure. The band tests absolute
agreement on water, not monotonicity or equality of all species. The
two starts share noise. Ticks are serially dependent. A small gap may
reflect common dissociation rather than equilibrium. These are finite
tests of the specified model, not estimates of a real reaction rate.
