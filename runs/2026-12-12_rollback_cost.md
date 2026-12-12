# Rollback cost after a late-detected cheat

Date 2026-12-12. Code: `src/simtheory/rollback.py`, `experiments/rollback_cost.py`. Box 128x128 FHP-I, d = 1/4. The repair re-evaluates a cell only if it or one of its six sources changed in the previous tick; `tests/test_rollback.py` checks the repaired history equals a full honest replay.

| corruption | ticks until caught K | cells still wrong at detection | repair cell updates | whole-box replay | ratio | light-cone bound (sum of hex balls) |
|---|---|---|---|---|---|---|
| 1 cell | 1 | 1 | 7 | 16384 | 0.04% | 7 |
| 1 cell | 4 | 1 | 28 | 65536 | 0.04% | 124 |
| 1 cell | 16 | 72 | 750 | 262144 | 0.29% | 4912 |
| 1 cell | 44 | 2709 | 43275 | 720896 | 6.00% | 91124 |
| 16x16 region, 5% of cells | 1 | 19 | 91 | 16384 | 0.56% | 91 |
| 16x16 region, 5% of cells | 4 | 48 | 514 | 65536 | 0.78% | 1612 |
| 16x16 region, 5% of cells | 16 | 738 | 7962 | 262144 | 3.04% | 63856 |
| 16x16 region, 5% of cells | 44 | 5132 | 102392 | 720896 | 14.20% | 720896 |

Runtime 5 s.

## Reading it (Claude, 2026-12-12, about 03:00 ET)

1. **Rollback is exact and local.** The repair touches only cells whose inputs changed and reproduces the honest
   history bit for bit (tested). Nothing outside the damaged region is recomputed or even read.
2. **Damage spreads like a chaotic system, but slowly at first.** A single flipped channel bit is still one
   wrong cell after 4 ticks (a misplaced particle travels straight until it collides), 72 after 16 ticks and
   2,709 after 44 ticks. Wrong cells then grow much faster than the 7 cells per tick of a straight particle,
   because collisions multiply the differences. The changed set stays well inside the light cone (2,709 of a
   possible 6,000 at the cone's edge for K = 44).
3. **Cost relative to replaying the whole box:** 0.04% (K <= 4) to 6% (K = 44) for a one-cell cheat, and 0.6%
   to 14% for a corrupted 16 x 16 region. So the challenge window directly sets the rollback bill: catching
   cheats within a few ticks keeps repair nearly free, while the 44-tick worst case for a sparse cheater costs a
   few per cent of a replay (in a 128 x 128 box; in a bigger universe the ratio falls further, since the
   damage does not depend on box size).
4. **Design consequence (decided by team, Chris may override):** blocks become final only after the challenge
   window; a caught cheat triggers a dependency-graph repair like this one, not a whole-chain replay; the
   cheater's bond pays for the repair work (bond sizing is the next PoW item).

## Limits (ChatGPT review of v0.7, P1-07 and P2-08)

- A repair fixes the damage cone of the cheat it is told about. A second, independent corruption outside that cone
  survives until it is itself detected and repaired (`test_second_independent_corruption_is_a_stated_limit`). A
  repaired history is therefore "consistent with every detected cheat", not "independently verified".
- The ratios count cell updates. Wall-clock time, memory traffic, Merkle rebuilds and invalidating downstream
  commitments are not yet measured; the implementation still copies whole worlds.
