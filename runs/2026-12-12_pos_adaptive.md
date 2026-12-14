# Adaptive cheating against Proof of Simulation

Date 2026-12-12. Code: `src/simtheory/pos_adaptive.py`, `experiments/pos_adaptive.py` (predictions registered in its docstring and pushed before the first run). Same bench as the economics note: box 32x32, one region of 256 cells, k = 16, d = 25%, reward 6000.

Work per region, in credits: honest 4954; trusting (no verification) 1090; batched proof 1844; batched proof and lazy tie bits 1544 (its trusting twin 790).

## A1, A2. Dodging canaries (f = 1/16, bond 105524, 3200 paired ticks)

| worker | canaries planted | slashed | canaries it reported | predicted advantage over honest | measured [95%] | |
|---|---|---|---|---|---|---|
| A1 dodger, honest second source | 221 | 0 | 221 | +3984 | +4006 [+3985, +4027] | FAIL |
| A2 dodger, sources coordinated by the planter | 221 | 221 | 0 | -3298 | -4041 [-5046, -3035] | pass |

## A3. Eclipse: the attacker falsifies parent cell (0, 0) (bond 20000, honest duplicates)

Predicted catch rate 0.2969. The attacker holds no bond and pays nothing in any row.

| worker | worker slashed | wrong region finalised | predicted worker profit | measured profit per tick [95%] | |
|---|---|---|---|---|---|
| non-verifying worker, every source lies | 480/1600 | 1120/1600 | -2809 | -2890 [-3474, -2306] | pass |
| honest verifying worker, every source lies | 0/1600 | 0/1600 | refuses | -12 [-12, -12] | pass |
| dodger with one honest replica | 0/1600 | 0/1600 | refuses | -12 [-12, -12] | pass |

## A4. A learner choosing how many cells to skip (no bond, duplicate in its cartel)

Final greedy arm: skip **1** cells (0 wrong cells). FAIL.

| cells skipped | wrong cells | work saved | pulls | predicted advantage | measured [99.5%] | |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 178 | +0 | +0 [+0, +0] | pass |
| 1 | 0 | 27 | 2407 | +27 | +27 [+27, +27] | pass |
| 2 | 1 | 41 | 177 | -334 | -366 [-685, -46] | pass |
| 4 | 3 | 69 | 174 | -991 | -862 [-1326, -398] | pass |
| 8 | 7 | 125 | 165 | -2077 | -1730 [-2338, -1121] | pass |
| 16 | 13 | 250 | 178 | -3211 | -3323 [-3945, -2701] | pass |
| 32 | 26 | 500 | 176 | -4477 | -4580 [-5039, -4120] | pass |
| 64 | 53 | 1000 | 181 | -4871 | -4901 [-5061, -4740] | pass |
| 128 | 104 | 2000 | 177 | -3999 | -4000 [-4000, -4000] | FAIL |
| 256 | 213 | 4442 | 187 | -1558 | -1558 [-1558, -1558] | pass |

## A5. A learner choosing how to verify (f = 1/16, bond 105524)

| strategy | pulls | mean profit per tick |
|---|---|---|
| honest | 195 | +1254 |
| trusting | 187 | -1054 |
| dodger | 1568 | +5199 |

Final greedy arm: **dodger**. pass.

## A6. Batched proof and lazy tie bits give the honest root

- 160 of 160 region jobs over 40 consecutive ticks committed the honest root; mean cost 1541 credits against 4954. pass.

## A7. Skipped verification against the batched worker (f = 1/16, sources coordinated)

Skipping verification now saves 754 credits instead of 3864; an honest batched worker wastes 2692 on a canary. B_min' = 3756.

| bond | lazy twin slashed | honest reported | predicted advantage | measured (paired) [95%] | |
|---|---|---|---|---|---|
| 939 (0.25 x B_min') | 426/426 | 426/426 | +176 | +143 [+87, +200] | pass |
| 15024 (4 x B_min') | 426/426 | 426/426 | -704 | -794 [-937, -652] | pass |

## Not registered: if reading an opening had a price

The dodger makes 322 extra reads per job. Against the classic honest worker the dodge stops paying when one read costs more than 12.4 credits; against the batched worker, more than 2.3 credits.

## Books

- 45950 settled ticks; books out of balance in **0** of them.
- All registered predictions passed: **False**.

Runtime 242 s.

## Replication (registered after the first run, before this one)

- R1, the dodger again, 12800 paired ticks: 781 canaries planted, 0 slashes, 781 reported; advantage +3981.3 [+3972.0, +3990.6] against +3984.4 predicted. pass.
- R2, skipping 128 cells, 1000 pulls: 0 escapes where 0.170 are expected (two-sided probability 1.00); mean advantage -4000. pass.
- Books out of balance in 0 of 26600 ticks.

## Reading it (Claude, 2026-12-12, about 5:20 PM ET)

Credits are test tokens inside the simulator. Nothing here is a currency or touches a real chain.

1. **Two registered rows failed by the letter of the rule and stay failed.** A1's number: +4006 [+3985, +4027]
   against +3984.4 predicted, one credit outside the interval; everything else in A1 was as predicted (0 slashes,
   221 of 221 canaries reported). 221 canaries fell where 200 were expected. The replication with four times the
   data, registered before it ran, gave +3981.3 [+3972.0, +3990.6]: pass. A4's arm m = 128 failed because of the
   rule, not the result: it was caught on 177 of 177 pulls, so its interval had zero width at -4000 and could not
   contain -3999.9. Judged by its catch count in the replication (0 escapes in 1000 where 0.17 are expected), it
   passes. The rule for a rate near 0 or 1 should have been a count test from the start.
2. **The canary defence adopted in PR 33 does not survive an adaptive worker (A1, A5).** A worker that reads its
   inputs twice, from the planter's store and from any honest copy of the parent layer, and hashes only where the
   two differ, was never slashed in 16,000 ticks, reported all 1,002 canaries, was *paid* for each report, and
   earned about 3,980 credits per tick more than the honest worker at a bond of 105,524, a bond at which the plain
   trusting worker loses 3,300 to 4,000 per tick (A2). A learner that knows no formula and sees only its own
   profit settled on this strategy within a few hundred ticks (A5). The parent layer is public by design, so a
   second copy is always available. Canaries therefore do not force hashing. What they do enforce is weaker and
   still useful: *do not accept a single source blindly.*
3. **The dodge is not an attack on correctness, and that changes what should be asked of workers (A3).** With one
   honest source among two, the dodger refused the falsified input on 1,600 of 1,600 ticks, exactly like the
   verifying worker. The harm comes only when *every* source a non-verifying worker reads is controlled by the
   attacker: then a wrong region became final on 1,120 of 1,600 ticks (70%), the worker lost its bond on the other
   480, and **the attacker paid nothing**. PR 33's price of a wrong cell (about 10,000 credits per finalised wrong
   region) is paid by the fooled worker, not by whoever fooled it. A verifying worker under the same eclipse
   finalised nothing wrong and lost nothing but 12 credits of work per tick (the falsified cell is the first one it reads).
4. **So the worker's own exposure, not the canary, is what makes verification rational, and the lever is the
   price of verifying (A6, A7).** A non-verifying worker loses p (reward + bond) whenever all its sources lie, so
   it should verify when g < pi p (reward + bond), pi being its own estimate of that chance. The protocol cannot
   set pi, but it can shrink g. One Merkle proof for the whole halo instead of one per cell, plus tie hashes only
   where the collision needs them, gave the honest root on 160 of 160 jobs at 1,541 credits instead of 4,954
   (3.2 times less work), and cut the gain from skipping verification from 3,864 to 754 credits. Where canaries
   do bind (sources coordinated by the planter), the deterring bond fell from 52,762 to 3,756 (14 times), and the
   lazy twin's advantage changed sign between a quarter and four times that bond as predicted.
5. **A learner found no profitable wrong answer (A4).** Over 4,000 ticks with no bond and the duplicate in its
   own cartel, epsilon-greedy search over ten skipping levels ended on "skip 1 cell", the one arm whose guess
   happens to be right (zero wrong cells, +27 credits; the same case PR 33 found). Every arm with a wrong cell
   lost between 370 and 4,900 credits per tick, each interval below zero. This answers the reviewer's request for
   adaptive rather than fixed skipping; it is still a search over one family, not a proof (see limits).
6. **If reads had a price, the picture shifts in favour of hashing.** Not registered, arithmetic only: the dodge
   costs 322 extra reads per job. It stops paying against the classic worker when a read costs more than 12.4
   credits (never: verifying an opening costs 11), but against the batched worker when a read costs more than
   2.3 credits. With batched proofs, simply verifying is close to the cheapest safe thing to do.

## Decisions (decided by team, Chris may override)

- Batched halo proofs and lazy tie bits become the reference honest worker for cost statements; `pos_net.Worker`
  stays as the simple reference for correctness.
- Canaries are kept, with their claim narrowed to what was shown: they catch a worker that trusts a single source.
  They are no longer described as forcing verification.
- The security statement gains an explicit assumption: *a worker that does not verify is safe only while at least
  one of the sources it compares is honest; if none is, the worker pays for the attacker's wrong cell.* Workers
  are told so; the protocol's guarantee for a verifying worker does not depend on it.

## Limits

- One region of one 32 x 32 box and one parent state for A1 to A5 and A7 (A6 covers 40 ticks, 4 regions). Costs
  are counted operations; reading and comparing openings are free in this model (item 6 is the only allowance).
- The learner searches ten skipping levels and three verification strategies. It does not search strategies that
  choose *which* cells to skip from the parent values. Bound, not test: with inputs in hand, the batched lazy
  worker's remaining physics work is 278 credits per region (256 updates, 22 tie hashes), less than the 375
  credits that one wrong cell costs in expectation with no bond (16/256 of the 6,000 reward), and the commitment
  hashes cannot be skipped without failing every opening. So no compute-skipping strategy with at least one wrong
  cell can come out ahead of that worker in this cost model. **Corrected 2026-12-13:** this is wrong for a worker that
  replays a whole stored region tree, which skips the verification and the commitment as well and opens
  correctly; see `runs/2026-12-13_pos_predict.md`. The bound holds only for guesses made cell by cell with the
  inputs verified. This is an argument about this cost model, not an
  incentive-compatibility theorem for a deployed network.
- The batch proof is built from the store's tree inside the worker; a wire format and a store that serves a
  malformed batch are not modelled beyond the fallback to single openings (tested for every planted cell).
- No real second machine: the "second source" is another object in the same process. Collusion between a planter
  and a worker, stake concentration, bond opportunity cost and outside attack rewards remain open (ChatGPT
  P1-33-02, P1-33-03).

## Outside review and what changed (about 5:30 PM ET)

- **Codex (automated, P2), fixed:** the batched worker crashed when an authenticated cache covered its whole
  halo (one region spanning the periodic box, persistent mode). It now returns at once when nothing needs
  fetching, and the lazy path honours the cache under the same root rule as the reference worker (3 tests).
- **Grok (cloned the repo, ran the 17 tests; `docs/reviews/REVIEW_AdaptiveCheating_PR39_Grok.md`):** no P0;
  `verify_multiproof` sound (no forged, padded, truncated, wrong-size, duplicate, out-of-range or promotion-based
  proof found); the efficient worker output-identical and fairly costed; the dodger and eclipse readings correct;
  failed rows handled honestly. **This PR 8.5; useful proof of work stays 8.5.** A 9 needs (a) an argument that no
  strategy with a wrong cell beats the batched lazy worker, covering strategies that choose which cells to skip,
  and (b) a protocol change that removes the outside "one honest replica" assumption.

### (a) The bound, stated so that it covers every way of choosing cells (not a registered test)

Hold the inputs fixed (verified or not). Whatever rule picks the cells, a guessed cell saves at most the work of
computing it: 1 update and at most 6 tie hashes, 7 credits. If the guess is wrong with probability e, the
expected loss is at least e (k/n)(reward + bond), because one wrong cell is caught by the spot audit alone with
probability k/n = 1/16. So guessing a cell pays only if

    e < 7 n / (k (reward + bond))  =  1.9% with no bond,  0.43% at a bond of 20,000

(`pos_adaptive.guess_break_even`). A guess that accurate has to come from somewhere, and with the inputs in hand
the cheapest exact rule *is* the update. Summed over a region: all the physics left to the batched lazy worker
cost 264 to 288 credits on 160 jobs (40 ticks, 4 regions), below the 375 that a single wrong cell costs in
expectation with no bond; this is now a CI test. Design rule that follows: **reward + bond per region must exceed
n (n + ties) / k credits** (about 4,600 here; the reward alone is 6,000). What this does not cover: a predictor
that is right more than 98% of the time at under one update per cell would break it, and nothing here proves no
such predictor exists for other contracts. It is a bound in this cost model, not a reduction.

### (b) Why sampling does not remove the assumption, and what the protocol can and cannot do

Grok's proposed fix (verify a random sample of openings) was checked against the model before adopting it, and it
does not close the gap: verifying a fraction v of the openings catches a one-cell lie with probability v and costs
v of the verification work, so risk and saving scale together (the same scaling PR 33 found for canaries), and a
sample loses the node sharing that makes the batch proof cheap. Only full verification removes the exposure, and
it now costs 754 credits.

The sharper reading of A3 is that the assumption was never the network's. An eclipsed non-verifying worker is,
to the network, a cheater that does not know it is cheating: it is caught at the same rate p as any other, and
a wrong region survives at 1 - p exactly as in PR 33. What changes is who pays, and that matters for deterrence:
the attacker's cost per wrong region is zero while unverifying workers exist. Workers and attacker are in an
inspection game: a worker should verify when its chance pi of being eclipsed on a tick exceeds
g' / (p (reward + bond)), which is 9.8% at a bond of 20,000 and 2.3% at 105,524 (arithmetic from the measured
g' = 754, p = 0.2969; not a registered test). The protocol's two levers are the ones measured here: a small g'
(batched proofs) and a large bond. It cannot prove that a worker hashed public data, since any honest copy lets
the worker skip the hashes safely; that is the residual, stated as such. Speculation, not tested: a succinct
proof of the whole job would remove it, at a cost this project has not measured.
