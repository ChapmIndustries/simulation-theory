# Run: light-cone rendering versus whole-universe simulation, wall-clock (FHP-I)

Script: `experiments/cone_crossover.py`. Engines: `simtheory.fastcone` and `simtheory.fast`, bit-identical answers (tests/test_fastcone.py).

## 1. Per-cell costs (this machine, one core)

| operation | ns per cell |
|---|---|
| genesis (6 BLAKE2b hashes per cell) | 7,705 |
| box step, NumPy, lazy tie bits | 80 |
| fast cone step (genesis subtracted), T = 96 | 73 |
| reference dictionary cone, T = 32 (genesis included) | 5,490 |

Genesis costs as much as about 97 box ticks per cell.

## 2. Crossover: one cone query versus running the whole box

| box L | patch P | T_crit (cone slower from here) | T_crit / L | cone width at T_crit | cone/box time at T = L/8 | at T = L/4 |
|---|---|---|---|---|---|---|
| 128 | 1 | 65 | 0.51 | 131 (1.02 L) | 0.062 | 0.212 |
| 128 | 32 | 53 | 0.41 | 138 (1.08 L) | 0.419 | 0.675 |
| 256 | 1 | 165 | 0.64 | 331 (1.29 L) | 0.054 | 0.213 |
| 256 | 32 | 135 | 0.53 | 302 (1.18 L) | 0.125 | 0.285 |
| 512 | 1 | 396 | 0.77 | 793 (1.55 L) | 0.036 | 0.124 |
| 512 | 32 | 377 | 0.74 | 786 (1.54 L) | 0.056 | 0.179 |

## 3. Checkpoints: random queries into a 512 x 512 history of 512 ticks

| checkpoint every C ticks | storage (MB) | mean latency 1 cell (ms) | mean latency 16 x 16 (ms) | box re-run from genesis, mean (ms) |
|---|---|---|---|---|
| 4 | 33.6 | 0.10 | 0.27 | 7843 |
| 16 | 8.4 | 0.37 | 0.93 | 7843 |
| 64 | 2.1 | 7.61 | 13.31 | 7843 |
| 256 | 0.5 | 586.65 | 651.30 | 7843 |

## 4. Reading

The model that fits these numbers: a cone query from genesis costs about G (P + 2T)^2 + S (P + 2T)^3 / 6, and the box costs G L^2 + S L^2 T, where G is the genesis cost per cell and S the step cost per cell (section 1: G is about 100 S, because genesis hashes six channels per cell).

1. **With a vectorised engine, a cone query is cheaper than the whole box until the cone is about as wide as the box.** Measured T_crit / L is 0.41 to 0.77. Below that the saving is large: at T = L/8 one cell's cone takes 4% to 6% of the box time, a 32 x 32 patch 6% to 42% (the larger figure is the small 128 box, where the patch is a quarter of the box width).
2. **T_crit / L grows with L**, because the one-off genesis layer weighs less as T grows. For large L (genesis negligible) the model gives (2T)^3 / 6 = L^2 T, so T_crit tends to about 0.87 L for one cell. In the other direction a cheaper genesis (a counter-based PRF, as proposed for tie bits in docs/PROPOSAL_TieBitPRF_v0.1.md) moves T_crit towards that limit.
3. **Past T_crit, use the box.** Beyond a cone width of L, the unwrapped cone recomputes cells the box computes once. A renderer should switch to box mode at cone width L; it is then never worse than box mode (to within the switch-over).
4. **Long histories need checkpoints, and they work.** Storing the box every C ticks bounds any query's depth by C, so its cost no longer depends on T. In a 512 x 512 history of 512 ticks, C = 16 (8.4 MB, one byte per cell per checkpoint) answers a random one-cell query in 0.37 ms and a 16 x 16 patch in under 1 ms, against 7.8 s to re-run the box from genesis: four orders of magnitude. Latency grows steeply with C (fixed overheads dominate at small C; deep cones approach C^3) and storage falls as 1/C, so C is a storage-versus-latency dial. At C = 256 (0.5 MB) a query reaches back up to 255 ticks and takes about 0.6 s, still about 13 times faster than a re-run.
5. **Engine speed is now comparable.** The fast cone step costs 73 to 190 ns per cell (small layers carry more NumPy overhead), the same order as the box step (80 to 90 ns) and about 75 times faster per cell than the dictionary reference cone. Wall-clock comparisons in this note are therefore like for like, unlike section 5 of runs/2026-12-12_cone_cost.md.

## 5. What this does not show

- One CPU core, one machine, NumPy; no GPU (roadmap Phase 2 on the RTX 5070 needs Chris's PC).
- Timings vary by about 10% between runs; T_crit is found by bisection on single timings, so treat it to about +-5%.
- 2D FHP-I only. In 3D the cone grows as T^4 against L^3 T for the box; the same reasoning gives T_crit of the order of L but the constant is not measured.
- Checkpoints here are whole-box layers produced by box mode. Checkpoints for an unbounded (open) universe are rectangles that some earlier query computed; that path is tested (tests/test_fastcone.py) but not benchmarked.
