# Run: FHP-I flow past a disc, with an exact momentum ledger

Script: `experiments/obstacle_flow.py` (`--quick` in CI; full run 49 s on one core). Engine: `simtheory.fast`
(bit-exact with the reference ledger, `tests/test_fast.py`). Image: `runs/2026-12-12_obstacle_flow.png`.

## Setup

- Periodic axial box 768 x 384 (294,912 cells, plotted as a Cartesian rectangle 768 x 333), disc of radius 24 cells
  centred at a quarter of the box length.
- Initial state: each fluid channel i occupied with probability 0.2 (1 + 0.4 c_i.x), a uniform flow of 0.2 cells/tick
  along x (Mach about 0.28). This is a demo initial condition drawn from a seeded NumPy generator, **not** the ledger's
  seeded-airdrop genesis, which has no flow. Collisions use the ledger's tie bits.
- 3,000 ticks. Snapshots average the channel occupations over the 400 ticks before ticks 1000, 2000 and 3000, in
  16 x 16 blocks.

## Result

| quantity | value |
|---|---|
| particles | 350,943 (unchanged at every tick) |
| momentum ledger: fluid momentum + impulse given to the disc = initial momentum | exact in integers at every one of 3,000 ticks |
| mean x-velocity per particle, start -> end | 0.1983 -> 0.1734 |
| total x-impulse given to the disc | 8,717 lattice units |
| mean drag on the disc, last quarter | 2.07 per tick |

The picture shows what a fluid should: a stagnation zone in front of the disc, faster flow round its sides, and a slow
wake behind it that lengthens with time. Streamlines bend round the disc and close behind it.

## Reading

1. **The integer ledger accounts for every unit of momentum.** The drag on the obstacle is not estimated from the
   flow: it is the exact integer sum of the bounce-back impulses, and the fluid's loss matches it to the last unit at
   every tick. This is the "matter as tokens, conservation as an invariant" idea doing real physics.
2. **It is a fluid.** Seen through 16 x 16 x 400-tick averages, a gas of single-bit particles on a hexagonal lattice
   gives the familiar picture of flow past a cylinder.
3. **Reynolds number about 5** (Re = g U D / nu with the contract's Galilean factor g = (1/2)(1 - 2d)/(1 - d) = 0.375,
   U = 0.2, D = 48, nu about 0.69 at d = 0.2; docs/contracts/CONTRACT_LatticeGas_v0.1.md section 5): a laminar wake, no
   vortex street. Shedding starts near Re = 47 for a cylinder in an unbounded flow, so at this flow speed it needs a disc
   about 9 times wider and a box about 80 times larger in area (tens of millions of cells), a GPU job (roadmap Phase 2,
   Chris's RTX 5070). Density near the Reynolds-optimal 0.19 is already used; the flow speed cannot rise much without
   compressibility (Mach 0.28 now).

## What this does not show

- No inflow or outflow: the periodic box makes this an impulsively started flow that slowly decays (the fluid lost
  13% of its momentum to the disc). The disc also sees its own wake after one box length of travel (about 3,800 ticks
  at this speed, beyond the run).
- No quantitative drag comparison: periodic images and blockage (disc diameter is 1/7 of the box height) make
  textbook drag coefficients inapplicable. A channel with an inflow contract would allow one.
- FHP-I is not Galilean invariant (g = 0.375 here, not 1) and has the 2D long-time tails measured in
  runs/2026-12-12_fhp_viscosity_sources.md.
