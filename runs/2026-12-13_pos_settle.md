# Authenticated settlement for Proof of Simulation: every registered row passed (S1 to S9)

Date: 2026-12-13. Code: `src/simtheory/pos_settle.py`, `experiments/pos_settle.py`, `tests/test_pos_settle.py` (59 tests after the reviews; 51 at the first run).
Raw results: `runs/2026-12-13_pos_settle.json`. Registration: commit `0332463`, pushed 2:25 PM ET, before the first
registered run; the predictions for S1 to S7 are the docstring of the experiment file and were not edited afterwards
(row S8 was added below them in `cf7cec7` and row S9 in `0c66893`, each before it was run). One run, 8 minutes on one machine (4 cores, loopback), three operating-system processes.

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

Correction after ChatGPT's third review: 987 is the worker's margin in the books of this row, which hold its
computation only. With its traffic, storage and collateral counted (S7) a good tick leaves it about 60, and the
break-even crash rate under the no-show fee is not 23.6%. Row S9 measures it: 1.35%.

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

### S9 (second amendment): the funded rule under honest crashes and an attack

Registered in commit `0c66893` (2:58 PM ET) after ChatGPT's third review
(`docs/reviews/REVIEW_AuthenticatedSettlement_PR52_ChatGPT_2026-12-13.md`: PR 9.1, useful proof of work 8.9, four
deliverables for 9.0). S8's rule, with the source's reserve raised to 50,000 per job, 1.2 times the deterring reserve
when three claims in four arrive. Disclosed before the run: the crash schedules are public and were counted, and the
rate 2% was replaced by 3% because 1% already sits on the predicted threshold. A smoke run of 60 + 240 ticks under
other labels came after the registration and before the run; it showed a wrong report-only field (the worker's
unbooked cost per tick), fixed before the run. No registered quantity was touched.

Honest side, 1,200 ticks per row; the worker process dies after storing the source's answer and before committing.
Net per assigned tick, every cost of S7's table counted, a crashed tick charged the traffic of a completed one:

| Crashes in 1,200 | Worker keeps (registered) | Measured | Source keeps (registered) | Measured | Validators keep (registered) | Measured | |
|---|---|---|---|---|---|---|---|
| 4 (0.33%) | +34 to +58 | **+42.5** | +186 to +210 | +194.4 | +130 to +315 | +157.8 | pass |
| 17 (1.42%) | −11 to +13, sign not predicted | **−2.9** | +151 to +175 | +159.7 | +164 to +346 | +185.3 | pass |
| 39 (3.25%) | −88 to −64 | **−79.7** | +93 to +117 | +101.0 | +220 to +399 | +247.0 | pass |

Every crashed tick was a no-show: 3,200 to the auditors, recorded by the court (4, 17 and 39 records), no fee to the
source, nothing minted. The predictions were arithmetic on S8's costs, which were measured with a smaller key tree;
here the worker's computation costs 1,815 instead of 1,813 and a good tick leaves it 56.4, not 59.9. With that the
measured break-even crash rate of the worker is 56.4 / (56.4 + 3,200 + 928.6) = **1.35%** (predicted 1.43%; S6's
23.6% was the same rule seen through books that held the computation only). The source breaks even near 6%.
So the funded regime of S8 is real and narrow: it carries a worker that loses one job in 300 and not one that loses
one in 70. Minted per assigned tick: 8,965, 8,829 and 8,696.

Attack side, 4,800 ticks: S5's lying source and signature-only worker, claims delivered on 3,632 scheduled ticks.

| | Registered | Measured | |
|---|---|---|---|
| Attacker profit per tick | negative, whole 95% interval below zero | −1,547 [−2,280, −815] | pass |
| Distance from the row's own prediction (−1,852) | within 3 standard errors | 0.81 | pass |

1,374 wrong roots caught, 1,053 claims accepted, 321 not delivered and refused later as registered, 3,426 wrong
regions still final (the limit carried from PR 40: a deterring reserve makes lying unprofitable, it does not undo
the wrong regions an irrational liar leaves).

### Changes after the reviews (all in `0c66893` or the commit after it)

- A ticket covers a digest of the whole job, and the source serves only the one request a job permits (its full
  halo in canonical order); the kept answer is filed under the job digest. Found independently by ChatGPT
  (P1-SETTLE-01) and by the Codex review, whose example is worse than a confused cache: a worker could alter the
  box of its job and obtain an honestly signed answer that the court would judge a lie. Tests: five altered jobs and
  five other requests under a genuine ticket, all refused, no key used.
- The court records a no-show (`ClockCourt.record_noshow`). Rule: the fee stands; a later proof that the source lied
  on that job is paid once, with the bounty, as any report of a lie. Test: lying source, worker dies after storing
  the receipt, pays 250, returns, files, is paid 500 once; reporting at once earns the same and costs no fee.
- One signer per key state: the directory is locked for the life of the object; a second signer, in the same or
  another process, is refused (tested with a second process).
- The worker's commitment cache is bound to the order, not to its serial alone. The secret behind the channel keys
  is drawn at random for each run, no longer a constant in the experiment file.
- Recovery (Codex P2): a page that does not move the cursor forward ends the recovery instead of looping; an answer
  that fits a frame but whose receipt would not is refused like a malformed one and never stored.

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
- Grok's review (`docs/reviews/REVIEW_AuthenticatedSettlement_PR52_Grok.md`): the key state was not safe for threads sharing one object; it now takes a lock (a test hands out 400 indices to 8 threads), and since ChatGPT's third review a file lock refuses a second signer.
- A source that answers with bytes nobody can judge (malformed, or too large) makes the worker miss its commitment
  and pay the no-show fee: cheaper than the whole bond it cost before, and still a way for a source to hurt a
  worker at no cost to itself.
- Open from ChatGPT's third review: the worker's journal does not force its directory to disk; caches have no
  retention rule; key generation is charged per key used (1,026), which assumes the whole tree is used (charged
  per tick of a 1,200-tick run with a 2,048-key tree it is 1,751); authentication is priced from traffic bytes.
- PR 51 adds a fixed charge for a missed commitment in `pos_econ.Params.miss_charge`; this PR does the same thing in `play_settle_tick(noshow=...)`. They agree in effect and should be made one when both have landed.
- The no-show fee goes to the auditors, not to the source that served for nothing.
- Correction to `runs/2026-12-12_pos_procs.md` (ChatGPT): withholding the fee until the window closes does not by
  itself remove the fee from the deterring bond, because a liar still collects it on a wrong region nobody caught.

## Next

An honest worker's margin that survives a 1% crash rate (cheaper one-time signatures or larger regions are the two
levers: the Lamport signature is most of the source's cost and of the bytes); second physical machine (Chris's PC plus this container); a persistent adjudicator; region-size sweep of the cost
ratio (does the 20% extra issuance shrink with larger regions?); strategic workers.
