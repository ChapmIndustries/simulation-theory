# Serving fees in escrow for the claim window; a fixed charge for a missed commitment

Registered 2026-12-13 at 2:13 PM ET (commit d9404a2) before any row was run at its registered size. Predictions
and pass rule: docstring of `experiments/pos_escrow.py`. Code: `EscrowCourt` in `src/simtheory/pos_wire.py`,
`Params.miss_charge` in `src/simtheory/pos_econ.py`, tests `tests/test_pos_escrow.py`. Follows
`runs/2026-12-12_pos_procs.md` and `runs/2026-12-12_pos_window.md` (PR 41).

**What was asked.** Two design questions PR 41 left open. (a) Paid at once, the serving fee makes lying more
attractive: the reserve that deters a lying source rose to 31,263 and the 26,000 in use did not deter. Would
holding the fee until the claim window closes remove that? (b) A worker whose process dies before it commits
lost its whole bond of 20,000 although it committed nothing wrong.

**What was built.** A court that holds every serving fee for the claim window (8 ticks here) and burns the fees
of a source still in escrow when a claim against that source is accepted; and an optional fixed charge (one
reward, 6000) for a missed commitment in place of the whole bond.

**Result in one line.** Seven of eight rows of the first registration passed on the first run (50,146 ticks counting each row's eight tail ticks, books balanced on
every one). E5 failed one statement, its catch rate (43 of 100 lies caught, interval [0.337, 0.528], predicted
0.297); every exact statement of E5 held. A replication of E5 registered after that failure (commit c252168,
400 lies, fresh beacons) passed: 115 of 400 caught, [0.245, 0.334]. The full run was then repeated and gave the same output, failed row included.

**The answer to (a) is "partly", and the limit matters more than the gain.** Escrow removes most of the fee
term for a source that lies on every tick (2250 becomes 142 per tick, so 26,000 deters that source again). It
removes nothing for a source that spaces its lies more than a window apart and serves nothing in between.
Measured after Grok's review (row E6, registered in 88efc66 before its run): nine identities taking turns kept
every fee, 11,268 of 11,268, and came out +1,607 per tick [+1,328, +1,886] at the same 26,000. The reserve rule
of PR 41, (1 - p)(G + f) / p, therefore stays.

## E1. Honest source, fee in escrow for 8 ticks (200 ticks)

- Honest roots 200 of 200; worker profit +978 to +1002, ticks that differ from 6000 - 3200 - c_t: 0.
- Source's books on ticks 0 to 9: [0, 0, 0, 0, 0, 0, 0, 0, 0, 3200]; from then on [3200]. Escrow after ticks 0, 1, 2, ..., 8, 9: [3200, 6400, 9600, 12800, 16000, 19200, 22400, 25600, 28800, 28800].
- Fees released 200 of 200; burned 0. pass.

## E2 to E4. A source that lies on every tick (signature-only worker, 16000 ticks each, window 8)

| row | fee | reserve | slashed [Wilson] | fates / books that differ from the model | fee reaching the source per tick, predicted | measured [95%] | attacker per tick, predicted | measured [95%] | |
|---|---|---|---|---|---|---|---|---|---|
| E2 | escrow | 26000 | 4694/16000 [0.286, 0.300] | 0 / 0 | 134.4 | +142.0 [+117.7, +166.3] | -553.1 | -419.5 [-705.8, -133.2] | pass |
| E3 | at once | 26000 | 4694/16000 [0.286, 0.300] | - | 2250.0 | +2261.2 [+2237.0, +2285.4] | +1562.5 | +1699.7 [+1403.5, +1995.9] | pass |
| E4 | escrow | 21000 | 4764/16000 [0.291, 0.305] | 0 / 0 | 134.4 | +133.8 [+111.7, +155.9] | +931.3 | +903.5 [+677.1, +1130.0] | pass |

- E3 and E2 slash the worker on the same ticks: differences 0 of 16000. E3 minus E2 per tick: predicted +2115.6, measured +2119.2 [+2096.5, +2141.9].
- Fees burned in E2: 33907200 credits (10596 fees of 11306 held).

## E5. One lie in sixteen ticks (1600 ticks, 100 lies)

- Lies caught 43 of 100 [0.337, 0.528]. Fees burned by each accepted claim: [25600] (predicted 25600), on top of the reserve of 26000.
- Fates that differ from the model 0; ticks on which the source's books differ 0; honest ticks with the honest root 1500 of 1500. FAIL.
- Arithmetic: against serving honestly, one lie is worth -9238 with escrow and -1638 with the fee paid at once.

## G1 to G3. A fixed charge for a missed commitment (6000, one reward)

- G1, honest source, worker dies before committing (100 ticks): reason "missed" 100 of 100; worker's books [-6000] (predicted -6000; PR 41: -20000); bond afterwards [14000]; repairers [6000]; burned 0. pass.
- G2, signed lie, worker dies, claim one tick later (40 lies): accepted 40 of 40; worker per lie [7000] (predicted +7000); source [-26000] (predicted -26000). pass.
- G3, one process, 50 ticks each: never commits [('missed', 6000, 0, 6000)]; commits one wrong cell and withholds when it is asked for: slashed 20000 on 19, paid on 31, charged 6000 on 0; commits and opens nothing: [('caught', 20000, 0, 20000)]. (reason, taken from the bond, paid, bond lost.) pass.

All rows passed: **False**. Runtime 421 s.

## E5R. Replication of E5 with fresh beacons (4 x 1600 ticks, 400 lies)

| run | lies caught | fees burned per accepted claim | fates / books that differ | honest roots |
|---|---|---|---|---|
| e5r1 | 20 of 100 | [25600] | 0 / 0 | 1500 of 1500 |
| e5r2 | 26 of 100 | [25600] | 0 / 0 | 1500 of 1500 |
| e5r3 | 32 of 100 | [25600] | 0 / 0 | 1500 of 1500 |
| e5r4 | 37 of 100 | [25600] | 0 / 0 | 1500 of 1500 |

- Pooled: 115 of 400 caught, Wilson [0.245, 0.334] (p = 0.2969); by the spot audit 25, by the duplicate 90.
  Exact statements hold in all four: True. pass. Runtime 66 s.

## E6. Nine identities take turns, each lies whenever it serves (16,000 ticks, escrow, window 8)

Registered after Grok's review asked for the rotation to be measured (commit 88efc66, before the run). Nine
source processes with their own keys, one reserve of 26,000 bonded each; identity i mod 9 serves tick i.

- Slashed 4732 of 16000, Wilson [0.289, 0.303] (p = 0.2969); claims, repayments, wrong regions and fees on the
  predicted ticks: True.
- Fees that entered escrow 11268; released 11268; burned 0. Fates that differ from the model 0; ticks on which
  the sources' books differ 0.
- Fee reaching the sources per tick: predicted 2250.0, measured +2253.6 [+2230.8, +2276.4]. Attacker per tick:
  predicted +1562.5, measured +1606.6 [+1327.5, +1885.7]. pass. Runtime 833 s.

## Reading it (Claude, 2026-12-13, 2:35 PM ET; point 3 rewritten at 2:55 PM ET after E6)

1. **Holding the fee does nothing by itself; the forfeit does the work.** A lie that the audit misses on its own
   tick is never found later in this model, so its fee would simply arrive W ticks late. What changes the sums
   is that an accepted claim burns everything the source still has in escrow. For a source lying on every tick
   the fee of an uncaught lie then survives only if the next eight lies are missed too: predicted 134.4 per
   tick, measured 142.0 [117.7, 166.3], against 2261 [2237, 2285] when paid at once (E3, same ticks slashed,
   0 differences in 16,000). Of 11,306 fees that entered escrow in E2, 10,596 were burned.
2. **For that attacker 26,000 deters again, narrowly.** Attacker's mean -420 per tick [-706, -133] with escrow,
   +1,700 [+1,404, +1,996] without, at the same reserve. The break-even reserve with escrow is
   ((1 - p) G + (1 - p)^(W+1) f) / p = 24,137; at 21,000 the lie pays again (+904 [+677, +1,130], E4).
   The gain depends on the window and on the catch rate:

   | window W | 0 (paid at once) | 1 | 2 | 4 | 8 | 16 | no fee at all |
   |---|---|---|---|---|---|---|---|
   | break-even reserve at p = 0.297 | 31,263 | 29,013 | 27,431 | 25,537 | 24,137 | 23,711 | 23,684 |

   At a low catch rate it shrinks: with p = 1/16 (spot audit only) the fee term falls from 3000 to 1790, not to
   nothing, and the break-even reserve from 198,000 to 178,643. (Arithmetic, not run.)
3. **NOT removed: lies spaced more than a window apart (E5, E5R, E6).** In E5 and E5R the fee of every
   uncaught lie was released (57 of 57 and 285 of 285), because no later claim fell inside its window. E6
   measures the attack that follows from that: nine identities with the same total bond as E2's single source
   take turns, so each lies once every nine ticks. Not one of their 11,268 fees was burned, the fee income is
   the full (1 - p) f (2,254 per tick [2,231, 2,276] against E2's 142), and the attacker is ahead by 1,607 per
   tick [1,328, 1,886] at a reserve of 26,000, as PR 41's formula says (+1,563). Against that attacker the
   deterring reserve is still 31,263. So escrow is not a reason to lower the reserve.
4. **What escrow does buy: a source with honest business has more to lose.** A source that serves honestly
   between its lies loses, on each caught lie, the eight fees in escrow on top of its reserve: exactly 25,600
   on all 43 + 115 caught lies. Against serving honestly, one lie is then worth -9,238 instead of -1,638
   (arithmetic on p, G, f; the exact amounts it uses were measured). The honest source pays for this only by
   waiting: its income starts nine ticks late and 28,800 credits are always in transit (E1: 200 of 200 fees
   released, none burned; at PR 41's price of 10 ppm per tick that is 0.3 credits per job).
5. **A dead worker now pays for the redo, not its bond (G1, G2).** Killed before committing under an honest
   source: -6,000 on 100 of 100 ticks, bond 14,000 left, 6,000 to the repairers, nothing burned (PR 41:
   -20,000). Killed while holding a signed lie and claiming a tick later: +7,000 on 40 of 40 (bounty 13,000
   less the charge; PR 41: 0), still below the +11,977 of a worker that stays up and refuses the lie, and
   paid by the liar (-26,000 each time).
6. **The charge does not open the door after the beacon (G3).** With the charge on, a worker that commits a
   wrong cell and refuses to open when asked for it lost the whole 20,000 on 19 of 50 ticks and was never
   charged 6,000; one that commits and opens nothing lost 20,000 on 50 of 50. The commitment deadline is before
   the beacon, so a worker cannot know it will be audited when it decides to stay silent.
7. **E5's failed statement.** The row gates on a binomial count of 100 with a 95% interval, so it fails one
   time in twenty in a correct theory; 43 is further out than that (about 1 in 300). Checked afterwards: all
   100 lie layers have exactly one wrong cell in the worker's committed region; 10 were caught by the spot
   audit and 33 by the duplicate (6.3 and 23.4 expected). The replication with fresh beacons gave 20, 26, 32
   and 37 of 100. Pooled with the first run, 158 of 500 = 0.316, Wilson [0.277, 0.358]. Read as chance. The
   row stays recorded as failed on the first run.

## Two faults in the socket code of PR 41, fixed in this pull request (automated review)

- The adjudicator's wait for a worker's reply restarted with every byte received, so a worker sending one byte
  at a time could hold a tick open far past the configured patience. The whole reply now has one deadline; a
  reply that misses it is a missed commitment or a withheld opening, as the protocol already says.
- A restarted worker sent all its pending receipts in one frame; past 40 to 70 receipts (they are 19 to 26 kilobytes each)
  the frame exceeded the limit and none was recovered. Receipts now come in pages. Tests for both in
  `tests/test_pos_wire.py`. No registered row is affected (the full run was repeated after E6's changes and gave
  the same output; these two fixes came after that and are covered by the tests and the smoke runs).

## Decided by team, Chris may override

- Adopt the fee escrow with forfeit (window = claim window) as the default serving rule, and keep the reserve
  rule (1 - p)(G + f) / p of PR 41. Escrow is an extra cost of lying for sources with honest income, not a
  substitute for the reserve.
- Adopt a miss charge of one reward for a commitment that never arrives. Whole-bond slashing stays for
  everything a worker does after the beacon.
- Burned, not redistributed: forfeited fees go to nobody, so no party gains from a claim beyond what PR 40
  already pays.

## Limits

- One machine, loopback, one source, one worker, one job per tick; prices (fee 3200, G 10,000, charge 6000)
  are assumed, as in PR 41. Ticks are the unit of the window.
- E6 gives every identity a job in turn. Who assigns a job to which source, and whether an attacker can obtain
  nine registered identities at no cost beyond their bonds, is not modelled.
- An attacker who values a wrong region at more than G needs a larger reserve in proportion; nothing here
  measures G.
- A compromised source key now costs the source its escrow as well as its reserve.
- The miss charge does not model who redoes the region or how the 6,000 reaches them; repeated silence costs
  6,000 a tick until the bond is gone, and reassignment after that is not modelled.
- Intervals for E2 to E4 come from 80 blocks of 200 ticks; the smoke runs and the setup probe are listed in the
  registration.
