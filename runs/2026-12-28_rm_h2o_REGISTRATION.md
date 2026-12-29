# PC · RM-H2O · prospective design, 2026-12-28

Base 3ebfda1ffbbb368444404d12f92e9cf671355626. Research runs only.
First hash this file before any new tests, forecasts, timings or dynamics.
Then compute and hash a single forecast JSON with the exact genesis root,
energy, chain diagnostics, numerical bands and unique predicted winner
before starting the reaction trajectory. No calibration on MD data.
Both hashes go in the handoff. These are local commitments.

## K · equivalence and performance

Require 64 mixed H/O trajectories, seeds 4000 through 4063, each with
64 transitions and the full reference root and Evaluation checked at
times 0 through 64. Require water and changes of bonded edges. Require
the worked water check, exact reversal, at least ten separate behavioral
mutants caught by clean-passing tests, and no mismatches. Benchmark
both step functions on identical molecular inputs at 32, 128 and 512
atoms with nonzero motion. Warm up, compare roots outside timing, report
CPU model and median of three equal-size batches per size using process
CPU seconds. Predict faster at 128 and 512. Report the speed test
separately from K and the science verdict.

## One fixed run

Use 256 H and 128 O, initially 128 H2 and 64 O2 in a 24 Å torus.
Seed 281228 for shuffled dimers on a 6³ grid at 4 Å spacing, axis
orientations and initial independent near-normal integer momentum
draws (sum of 12 uniforms per component, scaled by sqrt of mass).
Use the nearest lattice well distances from the tables. Remove centre
of mass, set one common momentum scale to target total cross energy
120 eV within 10^-6 eV and correct integer residuals to zero momentum.
Use actual exact E0 as the fixed shell. No subsequent heating, rejection
of hot events, adaptive stepping, trajectory selection or thermostat.
Run 16384 ticks, through both endpoints. Census every tick. Report at
least every 1024 ticks. A short window around the first water appearance
is for viewing only. No stopping on formation. Budget 9000 CPU s overall.

Count connected components of the contract bond graph. In order:
isolated H, isolated O, H2, O2, OH, H2O (one O bonded to both H with
exactly two edges), H atoms in other components, O atoms in other
components. Tabulate residual species as well. Count each atom once.
Winner is the most numerous of H2O, OH, H by component count alone.
A tie at either prediction or endpoint fails the winner gate.

## Equilibrium prediction independent of the run

I expect free H to lead at this high specific energy. Freeze the actual
winner by argmax of the mixed RM-2 shell means. Use the complete v0.2
potential with all switches, bond-order effects, shared oxygen and bend.
Use the classical zero-momentum surface weight (E0−V)^[3(N−1)/2−1]
when V<E0, zero elsewhere. Use the RM-2 half uniform, half random
other-atom cube proposal, halfwidth 2Q inclusive, with full reverse
multiplicity correction including cube corners. Six independent chains
with seeds 78100..78105, even seeds on separated grid sites, odd on
initial molecules. Run 230400 proposals each, discard 76800, record
every 384 thereafter (400 samples). Equal weight each chain. Report
acceptance, between-chain SE, start split and half split. Do not tune
on mixing. Classical continuous momenta, finite chain length and the
leapfrog cross energy are approximations. This does not stipulate that
the final state is itself an equilibrium draw.

## RM-H2O gates, all required

- P. At the samples the incrementally maintained potential must agree
  exactly with fresh model evaluations. For all eight counts the absolute
  difference between pooled paired and separated means must not exceed
  half the respective tolerance below.
- W. The predicted unique winner must win at tick 16384.
- C. Compare means over ticks 8193..16384 inclusive to all eight
  predicted means with inclusive absolute tolerances (10, 7, 6, 5, 7,
  4, 6, 6) counts. Also print the point endpoint against these bands
  descriptively. These are practical tolerances, not confidence limits.
  They allow larger fluctuations in abundant singles and disallow
  explaining large reactant excesses by a good radical count.
- I. At every time require the initial ordered species, zero total
  momentum, zero net impulse, both census atom balances and each exact
  one-step error bound. Require 64-step undo of the final segment to
  the stored root. Check initial components and target tolerance.
- E. Over every tick including 0 and 16384 require span at most
  384 × 0.005 = 1.92 eV and maximum absolute departure from E0
  at most 384 × 0.0025 = 0.96 eV. Require absolute difference of
  first and last 4096 post-step mean energies at most 0.384 eV.
  This allows a small fraction of the initial kinetic budget per atom
  and distinguishes persistent drift from ripple.

Report each gate as PASS or FAIL. Any missing required check or aborted
trajectory fails its gate and overall. A numerical miss stays visible.
K and speed are engineering tests outside the RM-H2O conjunction.
No real-combustion or equilibrium proof follows from a pass.
