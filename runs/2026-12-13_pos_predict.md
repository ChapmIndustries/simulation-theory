# Caching and prediction against Proof of Simulation

Date 2026-12-13. Code: `src/simtheory/pos_predict.py`, `experiments/pos_predict.py`,
`tests/test_pos_predict.py`. Data: `runs/2026-12-13_pos_predict.json`.

Asked for by ChatGPT's review of PRs 39 and 40: the economics should cover caches and probabilistic predictors.
Predictions C1 to C7 and the pass rule were committed and pushed (b31bbdf, 2:13 PM ET) before the first run with
audits. **All 11 registered rows passed on the first run** (7 advantage rows, 2 exactness rows for the honest
cache, 2 dense-bench rows; 107,520 settled ticks for the replayer, 6,144 for the honest worker, 4,000 on the dense
bench; books balanced in every one). The run is deterministic: repeated twice here and once by Grok, same numbers.

## The short version

A worker that answers "this region is still empty" without reading anything is usually right in a sparse
universe, does no work, and under uniform spot audits **beats the honest worker and gets 70% of its wrong
regions finalised**. This retracts a statement in the PR 39 run note. The bond that deters it grows as one over
the fraction of time the region holds matter, without limit. Spending half of the same audit budget on the cells
where the matter is catches every wrong guess in the one-particle world and 98% in the four-particle world, at
no measurable cost to dense regions.

## What was wrong in PR 39

`runs/2026-12-12_pos_adaptive.md` argued that a guessed cell saves at most its own update (7 credits), so no
strategy with a wrong cell beats the batched lazy worker, and concluded that reward + bond per region must exceed
about 4,600 credits, which the reward of 6,000 already does. That argument held the input verification and the
output commitment fixed, saying the commitment "cannot be skipped without failing every opening". A stored tree
skips both: it opens correctly, because it is a real tree, only of the wrong (stale) values. The saving is then
the whole job, not one update.

## Bench

Box 64 x 64, FHP-I, 16 regions of 256 cells, 192 ticks, vacuum with 1 particle (world 1) or 4 particles
(world 4). Reward 6,000; an honest duplicate with probability 1/4. Audit U: 16 uniform spot cells, as in PRs 33
and 39. Audit S, same budget: 8 uniform cells and 8 among the *active* cells. A cell is active when its own
parent value or one of its six source values is non-zero; every other cell is zero at the next tick whatever the
tie bits are (tested on sparse and dense worlds). The active set is a function of the accepted parent layer, so
every auditor derives the same one.

- **Honest baseline, `CachingWorker`.** Verifies its inputs with one batch proof, then reuses a stored output
  tree when the verified inputs match an earlier job and no tie bit matters. It committed the true root on 3,072
  of 3,072 region-ticks in both worlds, paying 808 credits on a hit (the verification) and 1,576 on a miss. Its
  mean cost g is 830 credits in world 1 and 874 in world 4. This is caching as an honest optimisation: exact, and
  about half the cost of the batched lazy worker on an unchanged region.
- **The cheat, `Replayer`.** Commits the vacuum tree for every job. Reads nothing. Cost 0.

## Results

Advantage = replayer's profit minus the honest caching worker's, credits per region-tick, stratified over all
3,072 region-ticks (50 audits per wrong guess in world 1, 25 in world 4).

| row | world | audit | bond | predicted | measured [95% interval] | wrong guesses caught (expected) | wrong regions final | verdict |
|---|---|---|---|---|---|---|---|---|
| C1 | 1 | U | 0 | +718.67 | +719.92 [+716.50, +723.35] | 2,818 of 9,600 (2,850) | 6,782 | pass |
| C2 | 1 | U | 20,000 | +347.58 | +348.59 [+333.74, +363.45] | 2,844 of 9,600 (2,850, sd 44.8) | 6,756 | pass |
| C3 | 1 | U | 151,000 | -2,083.09 | -2,049.36 [-2,138.65, -1,960.06] | 2,817 of 9,600 (2,850) | 6,783 | pass |
| C4 | 4 | U | 0 | +476.34 | +471.73 [+462.60, +480.87] | 5,149 of 16,800 (5,090.07) | 11,651 | pass |
| C4 | 4 | U | 20,000 | -849.20 | -863.40 [-902.93, -823.86] | 5,132 of 16,800 (5,090.07, sd 59.5) | 11,668 | pass |
| C5 | 1 | S | 20,000 | -795.00 exactly | -795.00 | 9,600 of 9,600 | 0 | pass |
| C6 | 4 | S | 20,000 | -4,710.80 | -4,707.20 [-4,717.97, -4,696.42] | 16,486 of 16,800 (16,496.64, sd 16.2) | 314 | pass |

C7, dense bench of PR 33, one flipped cell, 2,000 ticks per audit: caught 608 under U (predicted rate 0.2969,
Wilson interval 0.284 to 0.325) and 612 under S (0.2961, interval 0.286 to 0.327). Pass.

## Findings

1. **Uniform audits are nearly blind to sparse matter (C1, C2).** One wrong cell in 256 is caught with
   probability 19/64. In world 1 the vacuum guess is wrong on 1 region-tick in 16, so the replayer loses
   p (reward + bond) on 1.9% of its jobs and saves 830 credits on all of them. At the bench bond of 20,000 it
   earns 349 credits per region-tick more than honest work, and 6,756 of its 9,600 wrong regions (70%) became
   final: 4.4% of all region-ticks.
2. **The deterring bond is g / (e p) - reward, and it has no ceiling (C2, C3, C4).** e is the fraction of jobs on
   which the guess is wrong. World 4 (e = 0.219): B* = 7,187, and 20,000 deters. World 1 (e = 0.0625):
   B* = 38,733, and 20,000 does not; 151,000 does. Halve the matter and the bond doubles. No fixed bond deters a
   predictor in a region that is empty often enough (`pos_predict.deterring_bond`).
3. **A profit-seeking predictor's damage is bounded, and the bound depends on the catch rate, not the bond
   alone.** It profits only if e < g / (p (reward + bond)), and its wrong regions become final at rate e (1 - p),
   so the rate of wrong final regions is below g (1 - p) / (p (reward + bond)): 7.6% of region-ticks under audit U
   at the bench bond, **zero when every miss is caught** (`pos_predict.rational_harm`).
4. **Auditing where the matter is closes the gap at the same budget (C5, C6).** With 8 of the 16 spot audits
   drawn from active cells, all 9,600 wrong guesses in world 1 were caught (a lone particle has at most 7 active
   cells in a region, so all of them are opened) and the replayer loses 795 credits per region-tick at the bench
   bond. In world 4, 16,486 of 16,800 were caught; the 314 that became final (1.9% of wrong guesses, against 69%
   under U) are region-ticks with two particles close together, where up to 14 cells are active and 8 are opened.
5. **Dense regions lose nothing measurable (C7).** When every cell is active the split audit is 8 + 8 uniform
   draws; the catch rate of a one-cell flip moves from 0.2969 to 0.2961.
6. **Not registered, reported.** Audit cost per region-tick (mean per region-tick, then over region-ticks):
   2,049 to 2,077 credits under U; 2,118 (world 1) and 2,180 (world 4) under S, 3 to 6% more. The auditor's
   read of an occupied region's halo is paid in full and this implementation then verifies the opened cells'
   inputs a second time; sharing the two reads would remove most of the difference (not measured). With the serving fee
   measured in PR 41 (2,506 credits per served halo, paid by the honest worker and not by the replayer), g rises
   to 3,336: B* under U becomes 173,793 in world 1, and under S 47,376. So with a fee the replayer can still
   profit under S at the bench bond (+1,711 per region-tick, arithmetic), but every one of its misses is caught,
   slashed and redone: the incentive survives, the harm does not.

## Decisions (decided by team, Chris may override)

- The statement in the PR 39 note that no compute-skipping strategy with a wrong cell can come out ahead is
  withdrawn for whole-region replay; a dated correction is added to that note.
- The reference audit becomes the split audit (half uniform, half among active cells). `pos_net.Tick` keeps the
  uniform draw as its default; `pos_predict.ActiveTick` is the split one, through a new `Tick.pick` hook.
- The security statement gains a line: with uniform audits the deterring bond scales as one over a region's
  occupancy; with active-cell audits a wrong sparse region is caught with certainty when it has no more active
  cells than active audits.
- The honest result cache is adopted as an optimisation of the reference worker (exact, tested).

## Limits

- One predictor family (replay the vacuum tree) on two small worlds. A particle on a periodic 64-cell line
  repeats its path, which is why the honest cache also hits on occupied regions after the first lap; on a
  non-repeating path those jobs cost 1,576 instead of 808, g rises and the replayer gains more, not less.
- "Active" uses a fact about this contract: an all-zero neighbourhood stays zero. Another contract needs its own
  quiescent state and proof of it; this is not a general construction.
- A predictor that reads its inputs without verifying them is never wrong while the store is honest. That is the
  trusting worker of PRs 39 and 40, handled there by signed, bonded serving, not by this audit.
- Reads and cache look-ups are free in this cost model; the fee line above is arithmetic from PR 41's numbers,
  not a run. No bond deters at every occupancy, and a wrong cell outside the active set (possible only for a
  worker that writes a non-zero value into provable vacuum) is covered by the uniform half alone.
- The 8 + 8 split is a choice, not an optimum. Opening every active cell when there are few would also have
  caught the 314 misses of world 4; not tested.
- Expected-value economics on one machine with honest duplicates and no collusion. Not an incentive-compatibility
  proof.

## Outside review and what changed (about 2:35 PM ET)

- **Grok** (cloned the repository, ran the tests and the full experiment, numbers equal to the JSON;
  `docs/reviews/REVIEW_CachingPrediction_PR50_Grok.md`): no P0 or P1, all five claims hold, **this PR 9.0, useful
  proof of work 9.4** (was 9.3). Its three P2s are the fee, the contract-specific active set and the 314 misses
  of world 4, all in the limits above. For 9.5 it asks for the fee measured in the same books, a quiescent-state
  interface for a second contract, a predictor that adapts its error rate to the bond, and a non-periodic path.
- **Changed after the first run, registered numbers unaffected:** a store that fails the auditor's halo read can
  no longer switch the active audits off (the region is held with a store fault; Grok had judged the earlier
  silent fallback acceptable, we did not). The audit-cost line in finding 6 was first published as 14 to 16%,
  averaged over audits; Codex pointed out that this over-weights the wrong region-ticks, and it is now averaged
  per region-tick.
