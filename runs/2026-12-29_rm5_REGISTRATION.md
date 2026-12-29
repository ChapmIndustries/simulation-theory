# RM-5 | Can a local heat bath leave most of the fuel in water?

QB, 2026-12-29. Design sealed locally before the equilibrium calculation,
new dynamics or tests. Base 5c8f0ea85220430b4f74cada02fbdcf71232685d.
No changes to PC, PB, earlier registrations or the v0.2 integer law.
This is a prospective research check with two seals, without an external
timestamp. The second seal is the exact LF-terminated forecast JSON,
including the numerical targets, hashed after quadrature and before any
new MD. Both digests must be checked by the driver. No fitting to RM-5.

## Fixed equilibrium calculation

Use PB's shell-aware disjoint Mayer model at 1800 K (kB = 8.617333262e-5
eV/K), 256 H and 128 O in 24^3 Å³. Use chem_mayer.integrals for HH.
Use the same 10000 radial midpoints per Å and v0.2 switched potential
for OH and OO, through the outer radii. For each type mark I_b/V
inside its strict bond window, but use J/V for partition weights with
J = I_b − volume(core) − 2 B2(shell). Extend finite labelled matching
to disjoint HHO triples, weight K/V². K integrates two relative vectors
with both OH radii inside 1.30 Å, the full isolated v0.2 Boltzmann
factor (including angle, screening and order) and the strict PC water
indicator. Use Gauss–Legendre orders 48×48×64 then 80×80×128 for
r, s, cosine. Use identical-atom multiplicities exactly once. The
fine result is the sole prediction. Singles by atom balance. Other H
and other O have zero central values by truncation. Q passes if the
maximum absolute change over the eight counts is ≤0.25 atom or molecule
and both predictions are finite, nonnegative within 1e-6 and balanced
within 1e-6. No quadrature retuning if it misses. Print both grids.

This calculation is a canonical approximation. PB's fixed-energy
hydrogen insertion exponent and timestep study are not a mixed-gas
equilibrium solver. Use the marked-pair method and explicit water
integral, not a fitted enhancement. Neglect intercluster interactions,
non-water trimers, higher clusters and disconnected subtractions in the
marked water term. The classical model has no spin, electronic pathways,
quantum heat capacities or zero point. Dense periodic gas, short
relaxation, discrete integrator and approximate bath can all matter.
There is no inference about 1 bar, a real flame or all sink temperatures.

## Fixed dynamics

Use the original mixture_shell.genesis() including hot seed 281228,
128 H2 + 64 O2 and ~120 eV cross energy. Same box, v0.2 step and
duration as PC. No change through tick 4096. Two conditional replicates,
primary key 291229 and sensitivity key 291230. Same hot prefix by
design. Run each to 16384 without selecting by outcome. Key 291229 alone
provides the explorer file. Never feed a global observable into the law.

After each bare step from t ≥ 4096 and fresh destination kick J, independently
address atom i with SHAKE256 of ASCII QB01 followed by three unsigned
little-endian 64-bit words (key,t,i). Take 37 little-endian uint16s.
Hit when the first is divisible by 128. Per axis use the next contiguous
12 words, sum minus 393210 = z. With kB as above exactly and T=1800,
a = floor(2^32 sqrt(2 M U kB T / (2^32−1))). Use q = round_even(za/2^32),
then p_new = round_even((2q−J)/2). Non-hits keep the bare p. This
local collision bath can also give heat back. It approximates a
Maxwell refresh and breaks gas-only momentum and exact reversibility.

Gas energy uses the original cross convention. Book signed nominal
heat from fixed-position cross kinetic change and signed integration
correction from the bare increment identity separately. Store opposite
momentum transfer. Do not zero the numerical correction or call it heat.
Check the bare increment against the v0.2 endpoint bound. Require exact
joint energy, exact joint momentum, ordered species and census balances
on every block, legal transitions and both unmodified initial inventories.
No clipping, restarts or retuning. Abort on invalid blocks. Budget
9000 CPU seconds for the task. If resource exhaustion prevents completion,
report incompleteness and do not score a shorter run as a pass.

## Scoring

Measure every tick 8193..16384 inclusive (8192 samples) for each key.
Include endpoint counts separately. Strict PC census throughout. Widths
are the pre-existing PC count tolerances, descriptive engineering tests,
without a confidence interpretation. All gates must pass for both keys
and Q must pass to call RM-5 a pass. Report each gate separately.

- I requires all identities, zero ledger discrepancies and the original
  genesis root ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b.
- E requires |cumulative signed integration correction| ≤0.96 eV at
  every tick (PC departure scale), independent of exact joint balance.
- T requires positive net nominal heat absorbed and mean synchronized
  temperature within [1620,1980] K. Use 2K/(3NkB) with all 3N components,
  K = Σ |2p+J|²/(16 M U), since COM momentum exchanges with the bath.
- C requires all eight late means within the fine forecast ±
  (10,7,6,5,7,4,6,6) for H, O, H2, O2, OH, H2O, other_H, other_O.
- W requires a strict majority of elemental inventory in water, both
  late mean >64 waters and endpoint >64. A PC win against free H and
  OH alone does not suffice. Compare the PC endpoint winner separately.

Also report late frames above 64, early versus late halves of that window,
first and peak water, persistence of identical water triples, and the
count of residual components. Print cumulative transfers and gas and
ledger roots. Sample overview every 1024 ticks, detail every 16 from
128 ticks before to 128 after first water (clamp at boundaries).
Use PC's rm-h2o/1 schema, gas roots and rounding. No water means empty
focus and detail. Retain both runs even when only one passes.
