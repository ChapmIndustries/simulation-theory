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
