# Authenticated settlement for Proof of Simulation: every registered row passed

Date: 2026-12-13. Code: `src/simtheory/pos_settle.py`, `experiments/pos_settle.py`, `tests/test_pos_settle.py` (51 tests).
Raw results: `runs/2026-12-13_pos_settle.json`. Registration: commit `0332463`, pushed 2:25 PM ET, before the first
registered run; the predictions for S1 to S7 are the docstring of the experiment file and were not edited afterwards
(row S8 was added below them in `cf7cec7`, before it was run). One run, 8 minutes on one machine (4 cores, loopback), three operating-system processes.

## Why

ChatGPT's second review (`docs/reviews/REVIEW_PRs40-41_Round2_ChatGPT_2026-12-13.md`) scored useful proof of work 8.9
and gave six conditions for 9.0. Its central point: PR 41 authenticates what a source serves and nothing around it, so
somebody on the network path could change an order, a commitment or an audit answer. All its P1 findings were
checked against the code and were true.

## What changed

| Finding | What the code does now |
|---|---|
| P1-WIRE-01 unauthenticated settlement messages | Every connection is a channel: handshake under a pairwise key with a nonce from each side, then a 32-byte tag on every frame over session key, direction, counter, kind and payload. The worker takes the source's key root from its own configuration and refuses an order that names another. |
| P1-WIRE-02 the window can be bypassed | `ClockCourt`: the deadline is checked inside `claim` and `assign`; backdated assignments are refused; a reserve is freed only by the clock or by a paid claim; expiry queue instead of a scan (P2-WIRE-04). |
| P1-WIRE-03 recovery in one frame | Receipts are handed over in pages of at most 512 KiB, retired only on the adjudicator's acknowledgement, dropped once their window has closed. |
| P1-WIRE-04 key exhaustion | The source signs only for a job carrying the adjudicator's ticket for that job, worker, source and reserve, and answers a repeated request with the bytes it signed the first time, kept on disk. Requests are checked for sense (P2-WIRE-05) and each connection has a total time limit (P2-WIRE-02). |
| P1-SERVE-03 key reuse after a restart | The next key index is written and forced to disk (file and directory, P2-WIRE-03) before the key signs. Reserves of a source removed for equivocation are burned when they come free. |
| P1-WIRE-05 economics incomplete | Row S7: one account for source, worker and validators, with authentication and durable storage priced. |
| P1-WIRE-06 honest crashes | A missing commitment costs a no-show fee (3,200, the tick's serving fee) instead of the bond. A wrong root or withheld openings still cost the bond. |
| P3-WIRE-01, P3-WIRE-02 | Worker statistics separate the two links; control payloads must be exactly the expected size. |

## Results against the registration

| Row | Registered | Measured | |
|---|---|---|---|
| S1 control, 600 ticks | 600 honest, 600 paid, 0 slashed, profit 986 every tick, 600 keys | the same | pass |
| S1 one frame attacked per tick, 600 ticks | all 600 events happen; otherwise identical to the control | 600 events (128 bit flips, 131 repeats, 116 relabelled, 116 cuts, 109 withheld; 289 on the adjudicator link, 311 on the source link); 600 honest, 600 paid, 0 slashed, 0 no-show, 0 claims, profit 986 on every tick, 600 keys | pass |
| S2a 1,000 requests without a valid ticket | 0 answered, 0 keys, 1,000 refused | 0, 0, 1,000 | pass |
| S2b 200 jobs asked 6 times each | 200 distinct answers, 0 of 1,200 differ, 200 honest | the same | pass |
| S2c source killed mid-signature | 9 restarts, 9 keys wasted, highest index 208, next 209, none used twice | the same | pass |
| S4 150 undelivered claims, worker killed twice | 150 receipts over 4 × 2^20 bytes, no frame over 2^20; 150 accepted once; unacknowledged ones refiled and refused; worker +75,000, source −150,000 | 150 receipts, 4,497,000 bytes, largest frame 509,697; 150 accepted; 58 acknowledgements lost, 58 still held, 58 refused "no-open-assignment"; 0 pending; +75,000, −150,000; books balanced | pass |
| S5 six rows, 1,200 ticks each | see below | see below | pass |
| S6a to S6e | means +514.8, −1,426.5, +641.6, −656.4, −1,406.0; no tick off schedule | exactly those; 0 mismatches in 1,800 ticks | pass |
| S7 400 honest ticks | source 2,950 to 3,030; worker 2,700 to 2,770; validators 2,500 to 3,200; total 8,200 to 8,950; does not close at 7,500 | 2,989.8; 2,740.1; 2,787.4; 8,517.2 | pass |

Reported, not judged, in S1: the adjudicator reconnected 286 times and saw 96 frames with a bad tag; the source refused
103 connections at the handshake and repeated 49 stored answers; the attacked row took 196 s against 13 s (withheld
frames run into the 3 s and 0.5 s time limits).

### S5: claim delivery is part of the deterring bond

Attacker's profit per tick, predicted (1 − p)(G + f) − p q B with p = 19/64, G = 10,000, f = 3,200.

| q | B* | Reserve | Predicted | Measured mean | 95% interval | Caught | Delivered and accepted | Late, refused |
|---|---|---|---|---|---|---|---|---|
| 1 | 31,263 | 15,631 | +4,641 | +4,046 | +3,287 to +4,806 | 381 | 381 | 0 |
| 1 | 31,263 | 62,526 | −9,281 | −10,843 | −12,838 to −8,848 | 381 | 381 | 0 |
| 3/4 | 41,684 | 20,842 | +4,641 | +4,579 | +3,781 to +5,377 | 359 | 269 | 90 |
| 3/4 | 41,684 | 83,368 | −9,281 | −8,523 | −10,739 to −6,307 | 358 | 256 | 102 |
| 1/2 | 62,526 | 31,263 | +4,641 | +4,731 | +3,840 to +5,621 | 346 | 179 | 167 |
| 1/2 | 62,526 | 125,052 | −9,281 | −10,067 | −12,849 to −7,284 | 372 | 184 | 188 |

Every sign is as predicted with the whole 95% interval on that side; every prediction lies inside the 99.9% interval
(largest distance 1.53 standard errors, rows 1 and 2); accepted claims equal caught-and-delivered in every row; all 547
late claims were refused; caught + wrong regions final = 1,200 in every row. Read the third and fifth rows together:
a reserve of 31,263 deters when every claim arrives and earns the liar +4,731 per tick when half of them do.

Checked after the run because it looked odd: the two q = 1 rows both caught 381. They have different labels and so
different beacons; replaying their first 120 ticks gave 44 and 38 catches, on different ticks in 52 cases. Coincidence.

### S6: what a crash costs an honest worker

A good tick earns 987. Before this change a missing commitment cost 20,000, so honest work stopped paying above a crash
rate of 987/20,987 = 4.7%; with the no-show fee it is 987/4,187 = 23.6%. Rows (a) to (d) sit on both sides of both
thresholds and came out exact. Row (e) is the part that is not fixed: a worker that dies after committing, while it is
being audited, cannot open its commitment and loses the whole bond under either rule.

### S7: the whole account, per finalised region, in credits

| | Source | Worker | Validators |
|---|---|---|---|
| Work | 1,207 signing and serving + 1,026 key generation | 1,813 | 1,471 audit + 1,177 duplicate (a quarter of the ticks) |
| Bandwidth | 276 | 346 | 70 |
| Authentication tags | 276 | 346 | 70 |
| Durable storage | 201 | 235 | |
| Collateral carried | 2.8 | 0.2 | 0.2 |
| **Total** | **2,990** | **2,740** | **2,787** |

Total 8,517 credits. Minted per region at PR 33's rewards: 7,500 (6,000 plus a quarter of 6,000). **The account does
not close: 1,017 credits per region, 13.6%, are missing.** Worker and source together cost 5,730, under the reward of
6,000, so any serving fee from 2,990 to 3,260 pays both (3,200 is inside; the worker keeps 60). The validators cost
2,787 against 1,500 minted for duplicates, and nothing at all pays for the spot audit. The smallest issuance that funds
all three roles at these prices is 8,517 per region, for example by an audit payment of about 1,300 on top of today's
rewards. A bare recomputation of the region is 512 credits, so a verified, accountable region costs 16.6 times the
physics at this region size (256 cells). Most of that is fixed cost per job (one-time signatures 2,233, Merkle work,
35 kB of traffic), so it should fall with larger regions; that is not measured here.

### S8 (amendment): a funded regime, with its price

Registered in commit `cf7cec7` (2:49 PM ET) after S1 to S7 had been run and Grok had rated ChatGPT's fourth condition
"partly met", because S7 shows a shortfall and no setting at which everybody is paid. One rule is added: 1,500
credits are minted to the auditors for every commitment they audit, whatever the verdict. Nothing else changes.
400 honest ticks under a new label (other beacons and duplicate draws than S7).

| Per region | Registered | Measured | |
|---|---|---|---|
| Source keeps | +180 to +240 | +210.2 | pass |
| Worker keeps | +45 to +75 | +59.9 | pass |
| Validators keep | +120 to +305 | +162.1 | pass |
| Minted | 8,870 to 9,130 | 9,045 | pass |
| Honest roots paid | 400 | 400 | pass |

So the account closes when 9,045 credits are minted per region instead of 7,500 (20% more), against 8,613 of
measured cost in this row (104 duplicate draws; S7 had fewer and cost 8,517). The funded range, from this row's costs:
serving fee from 2,990 to 3,260, and audit pay of at least 1,338. Outside it somebody works at a loss: at a fee of
2,900 the source keeps −90, at 3,400 the worker keeps −140, at an audit pay of 1,000 the validators keep −338
(arithmetic on this row's measurements, as registered, not separate runs). The margins are thin: the worker keeps 1%
of its reward. The price of the regime is stated, not hidden: one fifth more issuance, or equally a lower reward for
the same issuance if costs fall with region size.

## What this does not show

- One machine over loopback. The pairwise keys are handed out by the experiment file; a deployment needs a key
  agreement between identities on the ledger, which the Python standard library cannot do.
- Tags convince the two ends of a connection, not a third party. A worker still cannot prove what the adjudicator
  told it. The adjudicator remains one trusted process with its court in memory.
- An attacker who blocks a worker's connection from its commitment to the opening deadline still costs it the bond
  (S6e is the same loss by a crash). S1 attacks one frame per tick, not every retry.
- Signature canaries, planter-worker collusion and strategic workers (caching, prediction) are as in PR 40.
- Prices are assumed. Region size, audit rate and network conditions were not varied.
- S6 kills the worker at two fixed points in the protocol, not at random instants.
- Grok's review (`docs/reviews/REVIEW_AuthenticatedSettlement_PR52_Grok.md`): the key state was not safe for threads sharing one object; it now takes a lock (a test hands out 400 indices to 8 threads). Two processes on one directory remain unsupported.
- PR 51 adds a fixed charge for a missed commitment in `pos_econ.Params.miss_charge`; this PR does the same thing in `play_settle_tick(noshow=...)`. They agree in effect and should be made one when both have landed.
- The no-show fee goes to the auditors, not to the source that served for nothing.
- Correction to `runs/2026-12-12_pos_procs.md` (ChatGPT): withholding the fee until the window closes does not by
  itself remove the fee from the deterring bond, because a liar still collects it on a wrong region nobody caught.

## Next

Second physical machine (Chris's PC plus this container); a persistent adjudicator; region-size sweep of the cost
ratio (does the 20% extra issuance shrink with larger regions?); strategic workers.
