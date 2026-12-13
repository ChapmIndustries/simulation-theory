# Audit cost at the production region size: FHP-I, k = 64, d = 10%

Registered in the docstring of `experiments/pos_audit_region.py` before the run. Command: `PYTHONPATH=src python experiments/pos_audit_region.py --write`.

## 1. Hashes counted where they happen (spot audits alone, one beacon)

| box | region side | cells n | regions | worker tie hashes per region | auditor tie hashes per region | tie ratio | worker other hashes | auditor other hashes | all-hash ratio | lazy worker tie | lazy auditor tie |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 400 | 50 | 2,500 | 64 | 2,702 | 384 | 14.212% | 320,000 | 59,972 | 17.152% | 10,136 | 1436 |
| 400 | 100 | 10,000 | 16 | 10,402 | 384 | 3.692% | 320,000 | 17,058 | 4.770% | 9,753 | 363 |
| 400 | 200 | 40,000 | 4 | 40,802 | 384 | 0.941% | 320,000 | 4,770 | 1.305% | 9,566 | 96 |
| 400 | 400 | 160,000 | 1 | 160,000 | 384 | 0.240% | 320,000 | 1,333 | 0.358% | 9,396 | 24 |
| 480 | 240 | 57,600 | 4 | 58,562 | 384 | 0.656% | 460,800 | 4,870 | 0.922% | 13,862 | 78 |

(Worker and auditor "other" and lazy columns are totals over all regions.)

## 2. Wall clock (median of repeats, this machine, pure-Python reference code)

| region side | workers, seconds | auditor, seconds | ratio |
|---|---|---|---|
| 50 | 0.631 | 0.0747 | 11.838% |
| 100 | 0.628 | 0.0218 | 3.471% |
| 200 | 0.719 | 0.0087 | 1.216% |
| 400 | 0.846 | 0.0050 | 0.589% |
| 240 | 1.159 | 0.0121 | 1.043% |

## 3. Lazy tie bits, side 200, 400 beacons

- Lazy workers hash 9,566 of 163,208 source cells (5.86%).
- Lazy auditor, all regions: mean 89.87 tie hashes per beacon, 95% interval [88.97, 90.77], exact expectation 90.20.
- Ratio to the lazy workers: 0.939% [0.930%, 0.949%].

## 4. Detection and total overhead with duplicates, d = 10%

| cheater in region 0 | wrong cells | caught / beacons | closed form | two-sided binomial p |
|---|---|---|---|---|
| single wrong cell | 1 / 40,000 | 182/2000 = 0.0910 | 0.1014 | 0.129 |
| 1% of cells flipped | 376 / 40,000 | 1024/2000 = 0.5120 | 0.5085 | 0.754 |
| tie hash skipped | 4,357 / 40,000 | 1999/2000 = 0.9995 | 0.9994 | 1.000 |

Duplicated regions: 789 of 8000 draws (p = 0.696 against 10%). Total audit tie hashes over worker tie hashes: 10.61% measured, 10.74% expected.

## Registered rows

| row | result | measured |
|---|---|---|
| E1 exact workers and tie-hash counts | PASS | side 50: [2702]; side 100: [10402]; side 200: [40802]; side 400: [160000]; side 240: [58562] |
| E2 exact auditor counts | PASS | side 50: 384 tie, 59972 other (counter 59972); side 100: 384 tie, 17058 other (counter 17058); side 200: 384 tie, 4770 other (counter 4770); side 400: 384 tie, 1333 other (counter 1333); side 240: 384 tie, 4870 other (counter 4870) |
| E3 tie-hash ratio under 1% from 40,000 cells | PASS | side 50: 14.21%; side 100: 3.69%; side 200: 0.941%; side 400: 0.240%; side 240: 0.656% |
| E4 lazy tie bits | PASS | hashed 5.86%; mean 89.87 [88.97, 90.77] vs 90.20; ratio 0.939% [0.930%, 0.949%] |
| E5 all hashes: over 1% at side 200, under at 240 and 400 | PASS | side 200: 1.305%; side 240: 0.922%; side 400: 0.358% |
| E6 wall clock (machine dependent) | PASS | side 50: 11.838%; side 100: 3.471%; side 200: 1.216%; side 400: 0.589%; side 240: 1.043% |
| E7.1 catch rate, single wrong cell | PASS | 182/2000 vs 0.1014 (p = 0.129) |
| E7.2 catch rate, 1% of cells flipped | PASS | 1024/2000 vs 0.5085 (p = 0.754) |
| E7.3 catch rate, tie hash skipped | PASS | 1999/2000 vs 0.9994 (p = 1.000) |
| E8 duplicate rate | PASS | 789/8000 (p = 0.696); total tie-hash overhead 10.61% vs 10.74% expected |

Runtime 87 s on the cloud container (Python 3.13). Raw numbers: `runs/2026-12-13_pos_audit_region.json`.
Registration commit 078c769 (2:09 PM ET, 2026-12-13), pushed before the first full run. The run was
repeated once: every count is identical; only the timings move.

## What this shows (Claude, 2026-12-13, about 2:20 PM ET)

1. **Roadmap Phase 3, exit test 4 is met as written.** At 40,000 cells per region and k = 64, the spot auditor
   executes 384 tie hashes against the worker's 40,802: 0.941%. The hashes were counted where they are
   executed, by wrapping the two hash functions, and they equal the pilot's hand-kept counters exactly at
   every size. The worker here is an independent one that reads only its region and a one-cell halo, and its
   answer and Merkle root are exact in all 89 regions.
2. **Lazy tie bits do not change the ratio.** A lazy worker hashes 5.86% of its source cells, a lazy auditor
   hashes about 22 per region instead of 384, and the ratio stays at 0.939% (interval 0.930% to 0.949%).
3. **The honest correction: "under 1%" at 40,000 cells is true for tie hashes only.** Once the Merkle
   commitment and the selection hashes are counted, the auditor costs 1.305% of the worker at 40,000 cells.
   The all-hash cost falls under 1% at 57,600 cells (0.922%). In wall-clock time, on this pure-Python code,
   it is 1.2% at 40,000 cells, 1.04% at 57,600 (0.96% in the repeat run, so on the line) and 0.59% at 160,000. Part of the time is the selection
   shuffle, which builds a list of all n indices to pick 64; a shuffle that stores only the swapped entries
   would remove that part (not built, not tested). **Suggested rewording of exit test 4:** "under 1% of tie
   hashes from 40,000 cells per region (measured 0.941%); under 1% of all hashes from about 57,600 cells
   (measured 0.922%); wall-clock about 1.2% and 1.0% at those sizes on the reference code."
4. **What the larger region costs.** A single wrong cell is caught 9.1% of the time per tick (closed form
   10.14%), against 15.6% at 1,024 cells: spot audits contribute 0.16 of a percentage point and duplicates
   do the rest. Wide cheats are unaffected: 1% of cells flipped is caught 51% of the time by spot audits and
   duplicates together, and the tie-hash skipper 1,999 times in 2,000.
5. **Total overhead with 10% duplicates: 10.6% measured** (789 of 8,000 region draws duplicated; 10.74%
   expected). Duplicates, not spot audits, are the cost at this size, and they are also what catches sparse
   cheats. That trade is the real design choice, and it is priced in `runs/2026-12-12_pos_econ.md`.

Two things in the registration that the run corrects: it said the 1% flipper's closed form would be "about
0.527"; the cheater flipped 376 cells (0.94%), so the closed form the row was judged against is 0.5085, as
the pass rule states. And the quick pilot's low duplicate count (29 of 450, p = 0.009) did not recur on
8,000 draws (p = 0.70): it was chance.

Limits: one machine, pure-Python reference code on both sides (a compiled worker would change the time
ratio, not the hash counts); box mode only, no cone-mode claims; the auditor shares no tie bits between
audited cells; duplicates are charged n tie hashes as in the pilot (a real duplicate reads the halo too,
40,802); ruleset 1 only.

## Follow-up, not registered: what the selection shuffle costs (2:35 PM ET, after Grok's review)

Grok's review of pull request 44 asked for an explicit bound on the selection-shuffle cost.
`python experiments/pos_audit_region.py --shuffle` times the selection step alone, per region, for the
protocol's `pos.pick_cells` (builds a list of all n indices) and for `sparse_pick` in the experiment file
(stores only the entries it swaps, at most 128). The picks are identical on 200 challenges at every size,
and on the cases in `tests/test_pos_audit_region.py`.

| cells n | picks equal | dense list, microseconds | sparse map, microseconds |
|---|---|---|---|
| 2,500 | yes | 66 | 50 |
| 10,000 | yes | 139 | 51 |
| 40,000 | yes | 420 | 49 |
| 57,600 | yes | 863 | 51 |
| 160,000 | yes | 2,707 | 49 |
| 1,000,000 | yes | 17,701 | 50 |

So the sparse selection is bounded at about 50 microseconds per region whatever the region size, where the
dense one grows with n. Put into the table of section 2 by arithmetic (not re-measured end to end): at
40,000 cells the dense selection is 4 x 0.42 = 1.7 of the auditor's 8.7 milliseconds, and the sparse one would
bring the wall-clock ratio from about 1.2% to about 1.0%; at 160,000 cells from 0.59% to about 0.28%.
The protocol module `simtheory/pos.py` is not changed here; swapping in the sparse selection there is a
safe follow-up because the output is identical.
