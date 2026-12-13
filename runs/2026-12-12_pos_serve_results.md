# Accountable serving: a served lie is paid for by whoever served it

Date 2026-12-12. Code: `src/simtheory/pos_serve.py`, `experiments/pos_serve.py` (predictions registered in its docstring and pushed before the first run). Same bench as the adaptive-cheating note: box 32x32, one region of 256 cells, k = 16, d = 25%, reward 6000, worker bond 20000.

Work per region, in credits: signature and Merkle check 1807; signature only 1053; Merkle only 1544; neither 790. Checking a signature costs 263.

## V1. The liar pays (signed lie in parent cell (0, 0), source bond 26000)

- Worker slashed on 489 of 1600 ticks (predicted rate 0.2969, Wilson [0.2835, 0.3286]); claims accepted 489; repaid 9780000 in all.
- Wrong region final on 1111 ticks (1600 - 489 = 1111).
- Worker profit per tick +3104 [+2969, +3240], predicted +3166.
- Source profit per tick -7946 [-8533, -7359], predicted -7719.
- pass.

## V2. A lie without a valid signature (signature-only worker)

| response | refused | slashed | wrong region final | predicted profit per tick | measured | |
|---|---|---|---|---|---|---|
| unsigned | 1600/1600 | 0 | 0 | +0 | +0 to +0 | pass |
| signed with an unregistered key | 1600/1600 | 0 | 0 | -263 | -272 to -272 | FAIL |

## V3. The reference worker under the same signed lie

- Refused on 1600 of 1600 ticks; 1600 claims accepted; bounty 13000 each.
- Worker profit per tick +11974 to +11974 (predicted exactly +11980); source -26000 to -26000 (predicted exactly -26000); wrong regions final 0.
- FAIL.

## V4. Forged claims against an honest source

| forged evidence | attempts | accepted | the ledger's reading |
|---|---|---|---|
| its true response | 200 | 0 | honest |
| a value changed after signing | 200 | 0 | unsigned |
| a proof hash changed | 200 | 0 | unsigned |
| the response to another region relabelled | 200 | 0 | unsigned |
| another registered source named | 200 | 0 | unsigned |
| another key index | 200 | 0 | unsigned |

- Both honest sources' bonds untouched: 26000 and 26000. pass.

## V5. Signed serving gives the honest root

- Reference worker 160 of 160 jobs, signature-only worker 160 of 160, over 40 consecutive ticks; mean cost of the reference worker 1810 credits per region. pass.

## V6. Signature canaries against a worker that verifies data but skips the signature (f = 1/16, 3200 paired ticks)

| bond | canary reward | canaries | skipper slashed | reference reported | predicted advantage of skipping | measured [95%] | |
|---|---|---|---|---|---|---|---|
| 0 | 5000 | 176 | 176/176 | 176/176 | -408 | -316 [-401, -231] | FAIL |
| 20000 | 5000 | 176 | 176/176 | 176/176 | -1658 | -1416 [-1659, -1173] | pass |
| 0 | 0 | 176 | 176/176 | 176/176 | -96 | -41 [-86, +4] | FAIL |

## V7. The source bond that deters (a final wrong region worth 10000 to the attacker; B* = 23684)

| source bond | worker slashed | wrong region final | predicted attacker profit | measured [95%] | predicted worker profit | measured [95%] | |
|---|---|---|---|---|---|---|---|
| 5921 | 509/1600 | 1091/1600 | +5273 | -1884 [-2019, -1748] | -1014 | -1450 [-1908, -991] | FAIL |
| 94737 | 492/1600 | 1108/1600 | -21094 | -29132 [-31274, -26989] | +3166 | +3093 [+2957, +3229] | FAIL |

## Books

- 28800 settled ticks; books out of balance in **0** of them.
- All registered predictions passed: **False**.

Runtime 189 s.
