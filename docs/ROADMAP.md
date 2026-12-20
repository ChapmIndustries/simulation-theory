# Roadmap v1.6 (2026-12-20)

## Can you check a world without running all of it?

Imagine watching one cell in a gas. Two particles approach from opposite sides. One **tick** of the clock brings them together. On the next tick they turn and leave in opposite directions. You still have two particles and their motions still cancel. How much of the surrounding world did you need to calculate to know that?

Try the [browser explorer](../viewer/explorer.html), an interactive grid you can open offline from `viewer/explorer.html` in a downloaded copy. Start a disturbance far from your cell. Watch how long it takes to arrive.

## Where we are today, in one minute

- **0. Rules.** We agreed how to count particles and check each step. This model cannot tell us whether our universe is simulated.
- **1. Gas.** Collisions carry pressure waves (sound) and smooth out differences in flow (friction). Both tests passed. How long the gas remembers a push is still a puzzle.
- **2. Speed.** On a flat 2D grid we can follow a moving observer, a viewer who changes cells, and reproduce exactly what they see. Looking far enough back can cost more than running the whole grid.
- **3. Shared work.** Programs on one computer caught many cheats. A worker could still earn points by copying two others.
- **4. Light and gravity.** A small trial tracked an electromagnetic wave along a line. The main tests have yet to start.
- **5. Quantum machines.** Two IBM quantum computers passed a particle-spread test. Only one passed the harder test of how waves reinforce and cancel.
- **6. Learning.** Nine lessons and a 24-question quiz are ready. We have yet to time a first visit.

## What would change our minds?

### Phase 0. Agree on what counts as the same world

Each cell has six neighbours. A repeatable coin flip, the **tie bit**, chooses which way a head-on pair turns. The **contract** specifies every rule for a tick. Give two computers the same starting instructions and they should agree on every turn.

A **ledger** links each page of history to the previous page by a short code. To check a whole grid, combine fingerprints of neighbouring entries in pairs, then pair the results until one fingerprint remains. That top of the tree is the **state root**. Compare roots tick by tick to find the first disagreement. **Registration** means publishing the inputs and decision rules before seeing results.

### Phase 1. Where does the gas remember a push?

Imagine two layers of gas sliding past each other. Particles crossing between them carry motion from one layer to the other. We call that transfer **stress**. How much does the transfer now tell us about the transfer many ticks later?

The answer changed less with box size than predicted. Broad flows that persist over many ticks are the **slow motions**. Their contribution passed one test. Subtract that estimate from total stress and the **residual** is what remains. We can measure whether it tracks the slow flows or remembers its own past. Meanwhile, we can check speed and catch skipped work even without knowing why the gas behaves this way.

### Phase 2. How much can a viewer skip?

Influence travels at most one cell per tick. Trace every possible path backwards from the viewer to get the **past light cone**. As it widens, calculating just that region can become slower than running the full box. The switch is the **crossover**.

Checking the result costs time too. When few cells changed, updating the root was 3.64 times as fast as rebuilding it. When almost all changed, rebuilding won. Both methods still inspect every cell. Can we record changes as the gas moves and save that scan?

### Phase 3. Who actually did the work?

A **worker** is a computer paid in play credits, internal points with no cash value. Workers seal answers before finding out which cells will be checked. **Settlement** awards points and charges fines against deposits. A worker can copy two others and do the calculation only where they disagree. That earns credit without providing the independent check we wanted. We still need to catch this shortcut and test payments across separate machines.

### Phase 4. Can waves carry energy correctly?

Give each cell numbers for electric and magnetic fields. Test whether a wave travels at the predicted speed and whether the energy accounts balance. The later gravity model would also store field values and would describe only simplified gravity.

### Phase 5. What can a quantum machine certify?

The **measurement supplier** is the operator reporting a device's answers to the ledger. Could the operator steer the world by withholding an inconvenient answer?

A **quantum walk** tests how a particle spreads over possible positions. IBM's Fez and Kingston both passed that test. Paths can also reinforce or cancel like overlapping waves, an effect called **interference**. Only Fez passed that check. Spread alone cannot tell us whether a machine preserved this wave pattern.

A **quantum block** is a ledger page that can carry a checked measurement. A **hardware block** uses a real device. In **paired simulations** we compared an honest report with a supplier tactic from the same starting conditions and public randomness. No tested tactic changed the next state under the revised rules.

1. Publish the schedule before its first **selection pulse**, a scheduled public random value.
2. Use that pulse to choose the next state. If it is late, wait.
3. A passing measurement earns the page a **verified** label. Device failure leads to the same move without the label.

First, two operators with separate IBM logins must retrieve an old job on Chris's PC. Independent checks and approval must precede any new hardware attempt.

### Phase 6. Can a new reader predict a collision?

The quiz asks what happens next and why a distant cell cannot affect the answer yet. Timing a first visit separately tells us whether the instructions work.

## The plan for the next four weeks

These are proposed deadlines. Claude checks every six hours and records misses. Chris controls access and spending. Paid work requires his explicit approval. A blocked test stays open. Each row requires every listed condition. The scoring notes directly below each table are part of the rule.

### December 20–24 · Test the gas and the lessons

[Appendix F](WHITEPAPER.md) lists open research questions. Q2 asks where the stress signal lives. Q4 asks whether collision choices agree unusually often or rarely at particular distances or delays.

| By | Owner and task | Pass only if | If it misses |
| --- | --- | --- | --- |
| 2026-12-20 | ChatGPT and Claude, freeze both pilots | Publish inputs, controls, scoring rules and run commands for [Q2](../runs/2026-12-20_fhp_residual_stress_REGISTRATION.md) and [Q4](../runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md) before collecting data | Delay the affected run |
| 2026-12-22 | Claude, Q2 · run 2026-12-19, INCONCLUSIVE (largest residual term 2.2 SE; [result](../runs/2026-12-20_fhp_residual_stress.md)) | After all validity checks pass, at least one of the three residual averages for width 128 minus width 64 must exceed three positive standard errors in magnitude. | Publish the first mismatch and check time order and scaling. A valid run below or at the threshold is inconclusive |
| 2026-12-23 | Grok and Claude, Q4 · run 2026-12-19, PASS (0 of 64 alarms; [result](../runs/2026-12-20_tiebit_correlation_map.md)) | The copied bits must trigger the one-tick alarm with excess +0.5 and zero of the 64 fresh comparisons may fall outside the simultaneous 95% limits. | Stop on a bad control. Publish every fresh alarm and register a follow-up with new inputs |
| 2026-12-24 | Gemini and Claude, explorer quiz | At least one question per lesson works offline, every option scores correctly and gives the intended feedback, and restarting clears the score | Fix failures before inviting readers |

**Q2 scoring.** For each width use 256 independent starts, 4,000 warm-up ticks and 250,000 measured updates per start. At every integer delay of 64–256 ticks, publish how closely the following pairs track each other, with uncertainty.

- **QR** means residual first, slow motion later. **RQ** reverses the order. **RR** compares residual with residual.
- **QQ** compares slow motion with slow motion. **JJ** compares total stress with total stress, measured directly.

Average both stress components and divide by width squared times 0.5625. In these units, QQ + QR + RQ + RR must match JJ within 0.0000000001 everywhere, including both widths, their difference and all repeat estimates. Wrong counts, nonfinite values, failed final mass or momentum checks or a larger discrepancy mean failure. Missing data leave the run incomplete.

Average all 193 delays equally. A **standard error** estimates uncertainty by leaving out each of 16 groups of 16 starts in turn, dropping the same group number at both widths. Compare each signed difference with its own error and report every qualifying sign. A zero error cannot qualify. The sum checking out by itself tells us nothing about the cause of memory.

**Q4 scoring.** First copy each even tick to the next odd tick. At the same location one tick apart, every pair must agree. A failed control or missing data makes the result inconclusive. Then use eight fresh starts on 64 × 64 grids over 64 ticks. Combine delays 0, 1, 2, 4, 8 with no displacement or displacements (0,d), (d,0), (d,−d) for distances 1, 2, 4, 8. Omit only the comparison of a bit with itself.

For each offset, count disjoint pairs within starts, without wrapping. In tick, row, column order, take the first nonzero step and keep origins in even-numbered strips of that step's width, starting at zero. For **n** pairs the excess is agreements divided by n minus 0.5. Alarm only when its absolute value exceeds `sqrt(ln(2 × 64 / 0.05) / (2 × n))`, using the natural logarithm. Equality passes. One fresh alarm fails the screen. A pass covers only this map and cannot prove independence.

### December 27–January 4 · Check copies, payments and first visits

| By | Owner and task | Pass only if | If it misses |
| --- | --- | --- | --- |
| 2026-12-27 | Claude and Grok, changed cells | On all 16 ticks of each dense and sparse December 19 run, the contract lists exactly the changed cells (the **dirty set**), every root matches, a deliberately omitted change is detected and median sparse time including reporting is lower than scanning | Keep scanning and publish the first error or timing loss |
| 2026-12-29 | Chris and Claude, IBM read-only rehearsal | Two independent IBM identities, one with the Reader role (read-only access), fetch the same completed job explicitly marked non-private. Live and offline checks both succeed (exit 0) with identical standardised results and counts | Stop on missing privacy information or disagreement. Save the refusal privately and spend no hardware time |
| 2026-12-30 | Chris and Claude, large replay | Chris's PC and a cloud machine match all 1,000 roots on the same 256 × 256 world | Isolate the first differing cell and tick. Pause dependent comparisons |
| 2027-01-02 | Claude and Grok, settlement | One command passes the five payment cases below and catches all 36 planted faults. Independent review finds zero lost or duplicated credits | Keep the replacement isolated and postpone network testing |
| 2027-01-04 | Chris and Gemini, first visits | At least five uncoached newcomers each run the demo in under 15 minutes. Record first answers and where they hesitate | Revise the first stumbling point and retest with new readers |

**Standardised results** put the provider's data into one consistent format. Spacing may differ in the rehearsal. Reordering individual measurements fails even if the totals match.

**Five payment cases.** Recover a partly written log without losing a later payment. Never charge twice when fraud is proved after a source is suspended. Keep a timely claim alive past the deadline. Cancel all funds held for a proven fraudulent source. Leave no funds stranded when payment finishes late. The [five reproductions](../handoff/settlement_court/repro_five_findings.py.txt) show the original problems. For each of the [36 deliberate code changes](../handoff/settlement_court/test_pos_contract_mutants_grok_round6.py.txt), the named test must pass on clean code and fail with that fault inserted.

### January 6–12 · Measure speed and test independent checks

| By | Owner and task | Pass only if | If it misses |
| --- | --- | --- | --- |
| 2027-01-06 | Chris and Claude, graphics card (GPU) | Chris's RTX 5070 matches the ordinary processor's roots for 1,000 ticks, matches every one-cell query and supplies all crossover timings below | Withhold speed claims on any mismatch. If access slips, publish only ordinary processor results |
| 2027-01-08 | Grok and Claude, three-dimensional crossover | Document the prototype, match every queried cell against the full cube and publish the same timing comparison | Limit conclusions to the flat world if no correct prototype runs |
| 2027-01-10 | ChatGPT, Claude and Grok, hardware review | Live rehearsal passed and at least one reviewer who wrote none of the code signs a published checklist with every hardware check below passing | List each blocker and keep live submission disabled |
| 2027-01-12 | Chris, Claude and Grok, network trial | After replay and settlement pass, two physical machines exchange signed messages using the replacement settlement code, assign work in proportion to deposits, charge 3,200 credits per missed commitment, catch 100% of planted signature and corruption faults and pass every registered range below | Preserve both logs and restrict claims to local tests |

**Crossover.** For both trials use widths 32 and 64. Test delays of one eighth, one quarter, one half, one and two widths in ticks. Use five paired runs per point with identical starting worlds and include initialisation on both sides. Publish all times. Divide cone time by box time in each pair. Report the first adjacent delays where the median ratio crosses one, or report no crossing in range. Either answer qualifies. Timing a cube alone cannot qualify a three-dimensional fluid.

**Hardware checklist.** Show that altered counts, altered records and late schedules are rejected. Restart and confirm the **durable register**, an append-only log that reveals edits, still prevents conflicting registrations and preserves suspensions. Verify **authenticated pulses** by checking the public source's signatures against trusted keys. Verify two independent proofs of publication time for the same registration. A separate auditor must retrieve the evidence using their own credentials and check it independently.

**Network scoring proposal.** Preregistered bounds are limits published before measurement. The two-machine trial still needs registration. This proposal repeats the [local audit](../runs/2026-12-13_pos_audit_region.md) with fixed error counts. Keep the mandatory fault tests separate from random sampling, where a missed spot is expected.

| Random check | Inclusive pass range |
| --- | --- |
| 1 wrong cell in 40,000 | 170–237 catches in 2,000 trials |
| 376 wrong cells in 40,000 | 961–1,072 catches in 2,000 trials |
| 4,357 wrong cells in 40,000 | 1,996–2,000 catches in 2,000 trials |
| Duplicate assignments at 10% | 733–867 of 8,000 draws |

Check 64 distinct random cells per region and use honest duplicate workers. The predicted catch chance is one minus 0.9 times the chance all 64 picks miss. The ranges use exact two-sided binomial tests, each requiring a probability value of at least 0.0125. Also require at least 99% of repeated single-cell attacks to be caught within 44 ticks over at least 1,000 trials with 10% duplication and no collusion.

Count the calculations that produce tie bits. Spot checks must cost exactly 6 × 64 = 384 per 40,802 worker calculations, under 1%. With D duplicates the total charged fraction must equal `(384 × 8,000 + 40,000 × D) / (40,802 × 8,000)` with D in the range above. The expected cost is 10.74%. Report elapsed time and network traffic separately.

### January 14–17 · Attempt one hardware block

| By | Owner and task | Pass only if | If it misses |
| --- | --- | --- | --- |
| 2027-01-14 | Claude and Chris, publish one schedule | After review, two independent services prove the same registration existed before its first selection pulse. The auditor verifies both proofs and estimated device time is at most 60 seconds | Discard a late schedule, record the miss and require fresh publication before any job |
| 2027-01-17 | Chris and Claude, first hardware block | All hardware gates pass and Chris explicitly approves. The first attempt returns 4,096 measurements, passes the checks below and the checker admits a verified first block | Record failure or missing evidence. Never resubmit automatically. For a delayed pulse, resume from saved results only |

**Hardware scoring.** Four quantum bits yield four ordinary bits per measurement, so there are 16 possible strings. The **16 outcome counts** include zeros. The auditor must match the original response byte for byte, reconstruct every count, verify the job, device and circuit against the schedule and reproduce the ledger result. Publish the attempt log.

At least 80% of measurements must preserve zero net charge. Among those, sum the absolute differences between observed and predicted fractions across the six allowed strings. Require at most 0.20 in total and an average particle count within 0.20 of its prediction. Count a particle for a zero at an even site or a one at an odd site, numbering from zero.

## Exit tests: what has actually passed?

A pass covers only the named test. [Evidence](ROADMAP_EVIDENCE.md) preserves the numbered requirements and quantum history.

### Rules, gas and speed

A **speed ratio** divides old time by new time. Above one means faster. **Extra cost in physics steps** compares time spent checking with time spent moving the gas one tick. A root costing 68.8 steps adds that much work every time you record it. At that rate, recording every tick of a 1,000-tick run would add roughly 68,800 steps' worth of time. Recording less often means replaying intervening ticks to check them.

| Phase and test | Result | Record |
| --- | --- | --- |
| 0.1 Design review and worked examples | Passed | Evidence §0 |
| 1.1–1.6 Particle count, motion including walls and forces, small replays, sound, friction, history checks and publication of failed predictions | Listed checks passed. The 510 validation cases exist and Python, C and Go pass them. Since 2026-12-20 the JavaScript ledger the browser runs (`viewer/stledger.js`) passes all 510 too, through a node command-line verify tool checked in CI; an in-page browser verifier is still not built. Large replay is a separate open test | Evidence §1 and [white paper](WHITEPAPER.md) |
| 1 Fluid memory | Box-size prediction failed. Cause undecided | [Retest](../runs/2026-12-12_fhp_tail_box3.md) and [follow-up](../runs/2026-12-13_fhp_tail_fourpoint.md) |
| 2.2, 2.6–7 Flat cone, moving observer and storage limit | Passed. A one-cell query became slower than a full box at 65 ticks for width 128 and 396 for width 512 | Evidence §2 and [timings](../runs/2026-12-12_cone_crossover.md) |
| 2.1, 2.3–5 GPU agreement, speed, fingerprint budget and both three-dimensional fluids | Not run | Evidence §2 |
| 2 Cost of recording roots | All predictions passed. Added time was 1,998% every tick and 118% every sixteenth tick. Changing the tie method added 351% in a separate comparison with different motion | [Overhead](../runs/2026-12-19_ledger_overhead.md) |
| 2 Faster full rebuild | All 16 roots matched. Median paired speed ratio 1.79, median extra cost 68.8 physics steps. Both predictions passed | [Rebuild](../runs/2026-12-19_fast_state_root.md) |
| 2 Updating changed cells | All roots matched. Dense and sparse speed ratios 0.959 and 3.64, extra costs 87.4 and 23.3 steps respectively. All four predictions passed | [Update](../runs/2026-12-19_incremental_root.md) |

The overhead run used Python 3.13.18 instead of 3.12. Different versions can change execution time. The faster rebuild ran on a shared host. These tests exclude network and storage costs.

### Workers, fields, quantum devices and learning

The **Schwinger model** describes charges interacting through an electric field along a line. Its small size lets us compare a quantum device with an exact calculation and ask whether it captures the field’s effect.

| Phase and test | Result | Record |
| --- | --- | --- |
| 3.1–3.8 Worker checks | Local sampling, cost, whole-box repair and single-source penalties passed. Two-source shortcut failed detection. Overlapping repairs, planted regional errors, replacement settlement and network trial open | Evidence §3 |
| 4.1–4.6 Waves, energy and gravity | All six unrun | Evidence §4 |
| 5.1 and 5.3 Walks and replay | Basic walk and independent record checks passed. Interference split | Evidence §5, [Kingston](../runs/2026-12-13_walk_momentum_ibm_kingston.md) and [Fez](../runs/2026-12-14_walk_momentum_v2_ibm_fez.md) |
| 5.2 Schwinger model of charges on a line | Noise simulation passed 17 of 17 checks with little room for additional error on the limiting checks. Separate hardware run awaits approval | Evidence §5 |
| 5 Supplier influence and registration | No changed outcomes in paired tests. Six simulated blocks replayed with real, already published pulses. Advance publication remains unproved | [Paired tests](../runs/2026-12-17_qblock_steer_v7.md) and [registration](../runs/2026-12-17_qblock_registration6_beacon_attack.md) |
| 5 Hardware rules | Initial 23 tests passed. Revised suites passed 72 including refusal of edited counts. Simulated device only | [First draft](../runs/2026-12-18_qrg6_hardware_profile.md) and [revision](../runs/2026-12-19_qrg6_hw_v0.2.md) |
| 5 Independent retrieval | 46 offline tests. No live read, new job or registered hardware block | [Rehearsal](../runs/2026-12-19_ibm_readonly_rehearsal.md) |
| 6.1 Timed visit and independent article review | Both unrun | Evidence §6 |

## What failed, in one place

- Kingston missed the interference closeness limit at tick 2. The cause remains open.
- Fluid memory predictions failed or were inconclusive across sizes. An early difference between collision-choice methods [did not repeat](../runs/2026-12-12_fhp_tie_source.md).
- Two-source copying escaped detection. Five faults forced withdrawal of settlement. Eight outside rounds left no complete runnable replacement. The repaired draft missed two of 36 planted faults. Claude will start from the fifth draft.
- A rounding error in the small wave trial was fixed. Updating dense worlds was slower despite meeting the prediction.
- Under the first rule suppliers could force the next state. Under the second they could tilt the odds. Earlier designs also let them retry until they liked the result. We understated the bias under rule two tenfold by repeating a search with too narrow a range.
- Later designs accepted promises dated after the draw as if made earlier, then allowed a choice among several honestly signed promises. With 16 schedules, choosing late hit the target 98.20% of the time versus 22.10% with early registration in the [schedule test](../runs/2026-12-16_qblock_chain5_review_fixes.md).
- Removing supplier influence also removed the measurement's influence on the next state. Suppliers can still report selectively. Never analyse just the verified pages as a representative sample.
- The first review found 12 faults, three blocking. Eleven have tested fixes. The hardware checklist still awaits independent clearance. A second review found 11 more, four blocking. Strict simulation rules alone cannot admit IBM evidence.
- The first hardware draft accepted edited counts. The revision rejects that edit, but replacing all local files together or hiding jobs elsewhere remains possible. Matching downloads alone cannot prove execution.

## Changes since v1.5

**v1.6 (2026-12-20).** Split the plan into shorter tables, added the registered pilot decisions, proposed numerical network limits and made the hardware review checkable. Explained the cost per root, the payment cases and what remains open for browser verification.

**v1.5 (2026-12-19), from v1.4.5.** Shortened the phase summaries, moved quantum history to the evidence record, reconciled the review count, added timing and hardware results and dated each next decision through January 17.
