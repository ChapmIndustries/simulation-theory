# CONTRACT_LatticeEM v0.1 (DRAFT, Claude, 2026-12-25)

Status: draft for outside review. Reference code `src/simtheory/contracts/lattice_em.py`, tests
`tests/test_lattice_em.py`, first measurements `runs/2026-12-25_lattice_em_first.md`.
Ruleset id 2. This is the project's second physical law on the same ledger and audit layer as the
lattice gas (Contract 1): integer state, local reads, a state root per block, exact audits.

## 1. What a cell holds

Periodic W x H square lattice (W, H >= 3). Node (i, j) is a keyless account holding:

| field | meaning | location |
|---|---|---|
| `pos`, `neg` | counts of positive and negative charge tokens (each >= 0) | node (i, j) |
| `ex` | electric field on the link (i, j) -> (i+1, j) | stored at node (i, j) |
| `ey` | electric field on the link (i, j) -> (i, j+1) | stored at node (i, j) |
| `bz` | magnetic field through the plaquette with lower-left corner (i, j) | stored at node (i, j) |

All stored values are signed 64-bit integers (header words ruleset, W, H, tick are nonnegative and
below 2^63; token counts are nonnegative). Every difference, negation, rounding and update is
evaluated over mathematical integers; the whole successor is computed from one validated
predecessor, and the block is rejected atomically if any final value or the new tick is outside
that range. Wrapping, clipping or suppressing a move would change the law (TA review, findings 1-5).
Net charge q = pos - neg.

## 2. One block (tick)

1. **Faraday (rounded).** `bz -= R(curlE / 4)` with
   `curlE(i,j) = ey(i+1,j) - ey(i,j) - ex(i,j+1) + ex(i,j)` and R = round half to even.
2. **Charge decisions** from the E present now. For each node, outward fields in the order
   (+x, +y, -x, -y) are `ex(i,j), ey(i,j), -ex(i-1,j), -ey(i,j-1)`. If `pos > 0`, one positive token
   leaves along the direction with the largest outward field, if that field is >= 2. If `neg > 0`,
   one negative token leaves along the direction with the largest inward field (most negative
   outward field), if its magnitude is >= 2. Ties: first in the order above.
3. **Current.** Each crossing adds +1 (positive token moving with the link's direction) or -1
   (negative token), with the sign flipped for travel against the link's direction.
4. **Ampere (exact).** `ex += (bz(i,j) - bz(i,j-1)) - jx`, `ey += -(bz(i,j) - bz(i-1,j)) - jy`.
5. **Tokens arrive** at the neighbouring node.

Locality: every quantity a node needs for one tick is owned by the node or its 8 neighbours, but
the influence of one changed value can travel up to **2 cells per tick** (step 1 then step 4), so
light-cone (lazy) rendering of this contract must use radius 2 per tick, not 1. Light itself
travels at 1/2 cell per tick.

## 3. Exact audits (checked by any verifier, every block)

* **A1 tokens:** total `pos` and total `neg` unchanged; no count negative.
* **A2 Gauss:** `G(i,j) = divE(i,j) - q(i,j)` unchanged at every node, with
  `divE = ex(i,j) - ex(i-1,j) + ey(i,j) - ey(i,j-1)`. A run that starts from zero fields and neutral
  nodes has G = 0 forever. Proof: the divergence of the discrete curl of `bz` is identically zero,
  so step 4 changes divE by -divJ, and step 5 changes q by -divJ.
* **A3 replay:** the BLAKE2b-256 state root (`person = "st-em-root"`, fields in the order ruleset,
  W, H, tick, then ex, ey, bz, pos, neg row-major as little-endian int64) is reproduced by an
  independent re-execution from a trusted predecessor (two different states can share a successor,
  so a root alone does not prove its history). Reproduced from this text alone by an independent
  implementation: 20 random starts x 100 ticks, 2,000 of 2,000 roots identical
  (`impl/lattice_em_ref2.py`, `tests/test_lattice_em_differential.py`).
* **A4 heat accounting:** the work done by currents in a tick, `sum over links (E_before + E_after) * J`,
  is an exact integer derived from two consecutive committed states (J is recovered from step 4), so
  it is not stored in the state; `tick_heat` computes it.

Rounding sits only in the Faraday step, so it cannot break A2. This is a design choice, not luck.

## 4. Approximate laws (measured, not audited)

* **A5 energy (measured tolerance).** Let s_n = `4 |bz(n+1/2)|^2 + E(n) . E(n+1)` (the shadow
  energy) and J_n the current of the tick that turns E(n) into E(n+1). Without rounding,
  s_{n+1} - s_n = -E(n+1) . (J_n + J_{n+1}) exactly (expand both updates), so
  `s_n + heat(before tick n) + E(n) . J_n` is constant (`work_adjusted_energy`, heat summed with `tick_heat`). With rounding it
  drifts like the vacuum shadow energy: within 0.3% over 300 ticks in a test where currents
  carried over 5% of the energy, and exactly constant in a capacitor test where nothing is rounded.
* **Energy (vacuum).** Without rounding the leapfrog conserves the shadow energy exactly. With round-half-to-even it drifts slowly: a dispersing
  pulse of peak 5,000 gained about 3.4% over 100,000 ticks; at peak 5,000,000 the change was
  below 0.002%. Round-half-up would drift much faster (Contract history, `experiments/integer_yee_rounding.py`).
  Charge moves do work on the field; that work is booked as heat (A4) but not stored as
  kinetic energy of the tokens (see 5).
* **Light.** Vacuum waves follow the Yee dispersion relation
  `sin^2(w/2) = (sin^2(kx/2) + sin^2(ky/2)) / 4`; continuum speed 1/2 cell per tick; diagonal waves
  are faster than axis waves at the same wavelength (anisotropy 0.02% at k = 0.1, 2.2% at k = 1).

## 5. Known limits of v0.1 (on purpose, to fix in v0.2)

* Tokens have **no inertia**: they drift down the field like charges in a resistor. A released
  capacitor discharges and stops; there is no plasma oscillation. The field energy it loses is
  booked as heat, like a resistor. v0.2 should give tokens
  momentum (or move them by the quantum-walk contract, which is the planned combined test).
* At most one positive and one negative token leave a node per tick.
* Threshold 2 exists because a lone token that just hopped sees its own field of 1 on the link it
  crossed; with threshold 1 it hops straight back (a lattice self-force artifact).
* 2D only (Ex, Ey, Bz). 3D needs six field components per node and Courant <= 1/sqrt(3).

## 6. Worked examples (in the tests)

* Round half even: 2/4 -> 0, 6/4 -> 2, -2/4 -> 0, -6/4 -> -2, 3/4 -> 1, 7/4 -> 2.
* A plane wave with 4 wavelengths on a 64-cell ring along x oscillates at w = 0.195401 rad/tick.
* A 300-tick vacuum run followed by 300 inverse ticks returns the identical state root.
