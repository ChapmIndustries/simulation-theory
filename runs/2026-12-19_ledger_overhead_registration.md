# Ledger overhead | prospective registration

Written 2026-12-18 before any run, including smoke tests. The filename
identifies the planned 2026-12-19 run. Base 02da3737abfd6f8e1988f63f0d5752b5779034d0.

## Question and primary run

For Appendix F, question 5, how much wall time does the reference Merkle
commitment add to one NumPy FHP-I replay with lazy ruleset 1 ties?
How much does the choice of tie source itself cost?

Run `PYTHONPATH=src python3.12 experiments/ledger_overhead.py` from the
repo root on a quiet machine. Record CPU model and load conditions with
the JSON. Use the first complete valid default run. Keep all five repeats,
report interruptions or validation failures and disclose any rerun.
Quick and custom runs are diagnostics only.

## Design

One periodic 256 x 256 box, no obstacles, ledger.genesis_world at 1/4
occupancy per channel, seed bytes(32). Reset to a fresh copy for each
replay. Use fast.step for all 100 transitions, tie tick t = 0 through 99
and resulting height h = t + 1. Include tie generation in every arm.

| Arm | Ties | Timed state roots per replay |
|---|---|---|
| A | tiebit_prf.prf_bits, full grid, key as in tiebit_prf.main | 0 |
| B | fast.tie_bits_lazy | 0 |
| C | same as B | 100, every resulting height |
| D | same as B | 6, at 16, 32, 48, 64, 80, 96 |

Warm each arm once in ABCD order for 16 ticks or the replay length if
shorter. Discard warm-ups. Measure one replay per arm in each round,
in order ABDC, BCAD, CDBA, DACB, ABCD. The first four balance positions
and adjacent ordered pairs within rounds. The fifth leaves some imbalance.
Cycle these orders for custom counts. Quick uses 24 x 24, 19 ticks,
two rounds, so D exercises a checkpoint and an uncommitted tail.

Use perf_counter_ns around the whole loop. Include conversion to a row-major
World, ledger.state_root and keeping each scheduled digest in memory.
Exclude imports, genesis, key setup, reset, verification, reporting and I/O.
After timing, replay independently with ledger.step and ledger.state_root.
Require exact final bytes for every B/C/D replay against that reference,
fresh matching final roots and matching scheduled heights and digests.
Fail closed on disagreement. Never charge an extra terminal root to D.

## Estimands and predictions

For each arm X, M_X is the median of five elapsed ns values divided by
100 and by 1,000,000 (ms/tick). Report min and max on the same scale,
plus raw replay ns. Use actual counts for diagnostics. Compute added
percent as 100 * (M_X / M_Y - 1) before display rounding. Score each
inclusive interval separately on default medians. No outlier removal.

| Comparison | Predicted added time |
|---|---|
| C over B, primary | +1,500% to +3,000% |
| D over B | +90% to +180% |
| B over A | +300% to +800% |

Rationale from docs/PROPOSAL_TieBitPRF_v0.1.md and
runs/2026-12-12_lazy_tiebits.md. Prior timings suggest A near
0.33 + 0.22 = 0.55 ms and B near 3.3 ms, or +500%. A root makes
65,536 leaf, 65,535 parent and one wrapper hash calls. Pricing all
131,072 like the earlier 42.1 ms full tie grid gives 84.2 ms, about
+2,550% over B. Parents avoid coordinate packing, while leaves and
tree levels incur Python allocation costs. The interval allows for
both effects. Six roots in 100 ticks suggest 0.06 times the C increment.

These are predictions for one implementation and trajectory. A changes
the trajectory and pays for a full PRF grid. Only C/B and D/B isolate
the added commitment path. D omits intermediate commitments and cannot
stand in for a full chain. No block construction, validation, audits,
network, storage or settlement costs enter the clock. The range over
repeats describes timing variability, not uncertainty over universes.
