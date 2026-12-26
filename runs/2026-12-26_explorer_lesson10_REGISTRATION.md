# ZE-1 | Where does the kick go?

Local pre-run registration for Explorer lesson 10, 2026-12-26.
Source cc755983685a16f9915fa4a287f4bc52e915da79, brief 3f079e7.
Record SHA-256 over these UTF-8 bytes with final LF before executing the
model, generator, tests or mutants. The v0.4 worked example is known.
This checks a teaching implementation, with no new physical inference.

## Inputs and predictions

All grids are periodic, x fastest and y positive north. Use the plasma
ruleset, common zero links, zero temporal gauge, no mixing and zero
unspecified data. Put one unit packet of each charge at the stated site.
Use M=2^32, G=2^64, D=4G/M. Each free tag has fuel 16KG and mass 4K.
Every grain starts with 2^100 fuel. Bodies begin centered and at rest.
Swap E and W only for the selected sign at the old tag cell. Start with
+ selected unless specified. Flip sign on nonzero Q=4K(w_E−w_W).
In frozen cases use ClosedBlock v0.3 with an E/W swap of the plus
species at the fixed site on every tick, no other coin. No mobile
bodies in that control. Compare at equal ticks starting at zero.

1. free, frozen, plasma, frozenPlasma. Run 6 steps on 9 by 5 with
   K=64, both packets east from (2,2) and tag at (4,2). First pair in
   vacuum. For the last pair start with one ion and one electron at
   each cell and uniform Ey=4. The first contact is the step 2 to 3.
   The walker pair has doubled Px 256, then 0 at tick 3, then −256 at
   tick 4 if free and 0 if frozen. The free tag takes +256 at tick 3,
   reaches cell 5 with remainder −256 (position 4½), then reaches cell
   6 with Px=512 after meeting the other packet. It has zero fuel and
   coasts to cell 8. Frozen stays at 4 with support Px=256 on tick 3
   in vacuum. At tick 3 Ex=64 at (3,2) and (4,2) in vacuum. Field
   energy gained there is 2·64²·4G. At tick 1 of both plasma cases
   plasma Py=−2·45·4=−360. Grains or support take +360, tag Py=0.
2. worked. Reproduce v0.4 §6, 7 by 7, K=16, both east on the tag at
   (3,3). Expect cells 4,5,6 after 1,2,3 steps, tag Px 64,128,128,
   fuel in G of 192,0,0, B(4,3)=−1 at tick 3. A fourth step must
   reject inexact E/4 without changing the input.
3. west. Three steps in 7 by 5 vacuum with K=16, both west at (0,2),
   same tag site, minus selected. First tag Px=−64, cell 0, rx=−64
   at the negative tie. The minus packet exits east, the plus crosses
   to 6. The tag coasts across the seam to cell 6 at tick 2.
4. dense. Three steps on 5 by 5 with K=16, both at (0,0), plus north
   and minus south, tag there, N=M throughout initially, neg=M,
   uniform Ey=4. No tag impulse. Expect plasma Py=−2·25·4M after one
   step, both species on the y seam or its neighbour and a non-real
   phase. Check actual donor-limited current by the Python contract.

## Account conventions

For old charge ρ and summed conventional current J including electrons,
b=B−curl E/4, E'=E+(b−b_down,b_left−b)−J, e=E+E'. Write R_i for
self plus forward neighbour. Grain credit is D e·(M J + N p'), impulse
(Ex(R_x ρ+2Nx)+4b R_x Jy, Ey(R_y ρ+2Ny)−4b R_y Jx).
Use the first local ID only. A body takes P'=P+q, spends
(G/m)q·(P+P'), moves by floor((r+P'+m)/(2m)) and keeps its centered
remainder. Reject overspeed or negative fuel. In v0.3 book the same
impulse plus Q to support and split work into both walk currents and
the carrier residual. Never fill a row by subtracting the others.

In units of 8G the field is DM Σ(E²+4B²−B curl E), plasma is
D Σ N p(p−E), and all v0.4 body energies sum (G/m)|P|²+fuel.
There is no separate v0.4 walker Hamiltonian. In v0.3 include D times
cumulative walker work and plasma residual instead of bodies. Chart
energy relative to genesis. Doubled momenta are 4 Σ B(R_x Ey,−R_y Ex),
2K Σ w_d d, the sum of body momenta (or support), and 2 Σ N p.
Compare each component separately at every tick.

## Gates, all required

- Seven histories, 33 transitions, 40 frames including genesis. Run
  JS from its own genesis. Exact equality to Python on every frame
  for EM, both walks, links, body or support state, origin, totals,
  chart rows and canonical joint root. Also check the predictions
  above, Gauss, norms, zero energy change and both momentum totals.
  Regeneration with --check must match bytes without writing.
- Clean Node tests pass. At least ten distinct single edits to real
  JS must load and then fail a named behavioral test. Syntax or load
  errors, skips, timeouts and stale-embedding checks do not count.
- Offline isolated HTML in Playwright. Gate before advancing, handle
  right and wrong predictions, compare frozen and free at equal time,
  inspect bars and totals through both environments, reset, keyboard,
  pause on exit, stable navigation, no external requests or page errors,
  fit at 360 px. Keep quiz v0.2 unchanged, append three questions, check
  scoring, explanations, lock and restart for all 132 choices.
  Require read-only embed --check and add CI coverage.
- Record failures, repairs and limits without changing the plan.
