# Roadmap v1.5 (2026-12-19)

## Can you check a world without running all of it?

Put two particles on opposite sides of an empty cell, heading toward each other. One **tick** (a step of the clock) brings them together. On the next tick they turn and leave along opposite paths. Count again. Two particles remain and their motions still cancel.

Each cell has six neighbours. A repeatable coin flip called a **tie bit** chooses which way a head-on pair turns. Give two computers the same starting instructions and they should agree on every turn.

We keep a **ledger**, a log whose pages each carry a short code calculated from the previous page. A **state root** is a fingerprint calculated from all the cells. Compare roots after each tick and you can find the first disagreement.

Try the [browser explorer](../viewer/explorer.html) by opening `viewer/explorer.html` in a downloaded copy. Watch a disturbance spread. Which cells could you have skipped if you cared about just one spot?

## Where we are today, in one minute

- **0. Rules.** We agreed how to count particles and check each step.
- **1. Gas.** Sound and friction passed, but we cannot explain how long the gas remembers a push.
- **2. Speed.** We can follow one moving observer exactly in a flat world.
- **3. Shared work.** Programs on one computer caught many cheats and missed one way to skip checks.
- **4. Light and gravity.** A small wave trial ran. The main tests have yet to start.
- **5. Quantum machines.** Two machines passed a basic test. Only one passed the harder test.
- **6. Learning.** Nine lessons, ending in a 24-question quiz, are ready for a first visit. We have yet to time one.

## What would change our minds?

### Phase 0. Agree on the rules

A **contract** gives the exact rules for a tick. We **register** a prediction by publishing its test and limits before seeing the result. A working model can teach us about fluids. It cannot establish whether our universe is simulated.

### Phase 1. Find the missing memory

**Stress** measures how motion passes across a surface. After a push, how closely does later stress track earlier stress? The answer changed less with box size than predicted. The part explained by slow motions passed one test. We will measure what remains, the **residual**, separately. We can still test speed and honesty because both ask whether computers follow the same rules, whatever explains the fluid.

### Phase 2. Measure the cost of looking

Influence travels at most one cell per tick. Trace all possible routes backward from one spot to get its **past light cone**. As we look further back, computing that cone can take longer than running the whole box. The point where the faster choice switches is the **crossover**.

Checking the world also costs time. When few cells changed, updating the fingerprint was 3.64 times as fast as rebuilding it. When almost all changed, rebuilding won. Both methods still inspect every cell. Can the rules tell us which cells changed as they run?

### Phase 3. Check the workers

Workers seal answers before learning which cells will be checked. **Settlement** pays rewards and deducts fines from deposits in play credits. A worker can still copy two sources and check only disagreements. We need to catch that shortcut and test the accounting on separate machines.

### Phase 4. Add light and gravity

Cells would also hold numbers describing electric, magnetic and gravitational effects. First we need to show that waves travel at the right speed and energy balances. Gravity here would be a simplified model.

### Phase 5. What can a quantum machine certify?

- A quantum walk tests how a particle spreads across possible positions.
- Both IBM machines, Fez and Kingston, passed the basic walk.
- Only Fez passed the test of interference, where possibilities reinforce or cancel.
- A **quantum block** is a ledger page that can carry a checked measurement.
- In paired simulations, no tested tactic by the measurement supplier changed the next state.
- ① Publish the schedule before the first scheduled public random number, or **pulse**, appears.
- ② Use the scheduled pulse to choose the next state. A missing pulse means wait.
- ③ Passing measurements earn “verified”. Device failure gives the same move without that label.
- First, two operators using separate IBM identities must retrieve one old job on Chris's PC.
- Then, after independent checks of the evidence and approval, try one registered hardware block.

### Phase 6. Test the explanation

Can someone predict a collision and explain why a distant cell cannot affect it yet? The quiz tests understanding. A separate timed visit tests whether the instructions work.

## The plan for the next four weeks

These are proposed deadlines and tests. Claude checks progress every six hours and saves results, including misses. Chris controls access and spending. No paid work without his explicit approval. A blocked test stays open.

| By | Owner and task | Pass only if | If it misses |
| --- | --- | --- | --- |
| 2026-12-20 | ChatGPT and Claude, freeze the pilots | Publish inputs, controls, scoring rules and run commands for both [Appendix F](WHITEPAPER.md) questions below before collecting data | Delay the affected run |
| 2026-12-22 | Claude, residual stress (Q2) | For box widths 64 and 128 and delays 64–256 ticks, publish both slow–residual cross-correlations (how one tracks the other in each time order) and residual self-correlation with uncertainties. Adding all three to the slow part must recover total stress correlation within 0.0000000001 in the same units at every delay | Publish the first mismatch and check time order and scaling before interpreting |
| 2026-12-23 | Grok and Claude, tie bits (Q4) | Map departures from chance agreement across the frozen distances and delays. A test map with deliberately copied bits must trigger the alarm and fresh inputs must stay inside the simultaneous 95% limits covering the whole map | Check the control first, then test flagged offsets on new inputs under a new registration |
| 2026-12-24 | Gemini and Claude, explorer quiz | One question per lesson works offline. Test every option for correct scoring and feedback, and confirm restart clears the score | Fix failing questions before inviting readers |
| 2026-12-27 | Claude and Grok, changed cells | The contract reports the exact changed cells (the **dirty set**) on every dense and sparse tick from the December 19 test. All roots agree, an omitted change is detected and median sparse time including reporting beats scanning | Keep scanning and publish the first error or timing loss |
| 2026-12-29 | Chris and Claude, IBM read-only rehearsal | Two independent identities including one with the Reader role fetch the same completed job explicitly marked non-private. Live and offline checks both exit 0 with identical standardised results and counts | Stop on missing privacy information or disagreement. Save the refusal privately and spend no hardware time |
| 2026-12-30 | Chris and Claude, large replay | Chris's PC and a cloud machine match all 1,000 roots on the same 256 × 256 world | Isolate the first differing cell and tick. Pause dependent comparisons |
| 2027-01-02 | Claude and Grok, settlement | One command reproduces the five original cases and catches all 36 planted faults. Independent review finds no lost or duplicated credits | Keep the replacement isolated and postpone network testing |
| 2027-01-04 | Chris and Gemini, first visits | At least five uncoached newcomers each run the demo in under 15 minutes. Record first answers and where they hesitate | Revise the first stumbling point and retest with new readers |
| 2027-01-06 | Chris and Claude, graphics card (GPU) | On Chris's RTX 5070, match the ordinary processor's roots for 1,000 ticks. Match every one-cell query and publish the card timings under the crossover rule below | Withhold speed claims on any mismatch. If access slips, publish only ordinary processor results |
| 2027-01-08 | Grok and Claude, three-dimensional crossover | On a documented three-dimensional prototype, match every queried cell against the full cube and publish the same timing comparison | Keep conclusions limited to the flat world if no correct prototype runs |
| 2027-01-10 | ChatGPT, Claude and Grok, hardware review | Live rehearsal passed. Independent review accepts the hardware rules, rejects altered records and late schedules, and checks a durable register, authenticated pulses, two independent proofs of publication time and a separate auditor | List each blocker and keep live submission disabled |
| 2027-01-12 | Chris, Claude and Grok, network trial | After replay and settlement pass, two physical machines exchange signed messages, assign work by deposits, charge 3,200 credits for missed commitments, catch all planted signature and corruption faults and meet preregistered detection and cost bounds | Preserve both logs and restrict claims to local tests |
| 2027-01-14 | Claude and Chris, publish one schedule | After review, two independent services prove the same registration existed before its first selection pulse. Auditor verifies both proofs and the cost estimate is at most 60 seconds of device time | Discard a late schedule, record the miss and require fresh publication before any job |
| 2027-01-17 | Chris and Claude, first hardware block | With all hardware gates passed and Chris's explicit approval, the first attempt returns 4,096 measurements. Independent retrieval, all 16 outcome counts and ledger replay agree, and the checker admits a verified first block | Record failure or missing evidence. Never resubmit automatically. For a delayed pulse, resume from saved results only |

For both crossover trials use widths 32 and 64, delays of one eighth, one quarter, one half, one and two widths in ticks, and five paired runs per point. Publish all times and the first adjacent delays where the median paired cone time divided by box time crosses one, or report no crossing in range. Compare identical starting worlds and include initialisation on both sides. A three-dimensional timing trial alone cannot qualify a fluid model.

## Exit tests: what has actually passed?

A pass covers only the named test. [Evidence](ROADMAP_EVIDENCE.md) gives the original numbered requirements and the updated quantum record. A speed ratio divides the old time by the new time. Above one means faster. Extra cost counts how many physics steps would take that long.

| Phase and test | Result | Record |
| --- | --- | --- |
| 0.1 Design review and worked examples | Passed | Evidence §0 |
| 1.1–1.6 Particle count, motion including walls and forces, small replays, sound, friction, history checks and publication of failed predictions | Passed for these parts. Large replay and browser check of all 510 validation cases still open | Evidence §1 and [white paper](WHITEPAPER.md) |
| 1 Fluid memory | Box-size prediction failed. Cause undecided | [Retest](../runs/2026-12-12_fhp_tail_box3.md) and [follow-up](../runs/2026-12-13_fhp_tail_fourpoint.md) |
| 2.2, 2.6–7 Flat cone, moving observer and storage limit | Passed. A one-cell query became slower than a full box at 65 ticks for width 128 and 396 for width 512 | Evidence §2 and [timings](../runs/2026-12-12_cone_crossover.md) |
| 2.1, 2.3–5 GPU agreement, speed, fingerprint budget and both three-dimensional fluids | Not run | Evidence §2 |
| 2 Cost of recording roots | All predictions passed. Added time was 1,998% every tick and 118% every sixteenth tick. Changing the tie method added 351% in a separate comparison with different motion | [Overhead](../runs/2026-12-19_ledger_overhead.md) |
| 2 Faster full rebuild | All 16 roots matched. Median paired speed ratio 1.79, median extra cost 68.8 physics steps. Both predictions passed | [Rebuild](../runs/2026-12-19_fast_state_root.md) |
| 2 Updating changed cells | All roots matched. Dense and sparse speed ratios 0.959 and 3.64, extra costs 87.4 and 23.3 steps respectively. All four predictions passed | [Update](../runs/2026-12-19_incremental_root.md) |
| 3.1–3.8 Worker checks | Local sampling, cost, whole-box repair and single-source penalties passed. Two-source shortcut failed detection. Overlapping repairs, planted regional errors, replacement settlement and network trial open | Evidence §3 |
| 4.1–4.6 Waves, energy and gravity | All six unrun | Evidence §4 |
| 5.1 and 5.3 Walks and replay | Basic walk and independent record checks passed. Interference split | Evidence §5, [Kingston](../runs/2026-12-13_walk_momentum_ibm_kingston.md) and [Fez](../runs/2026-12-14_walk_momentum_v2_ibm_fez.md) |
| 5.2 Schwinger model of charges on a line | Simulation passed 17 of 17 narrowly. Separate hardware run awaits approval | Evidence §5 |
| 5 Supplier influence and registration | No changed outcomes in paired tests. Six simulated blocks replayed with real, already published pulses. Advance publication remains unproved | [Paired tests](../runs/2026-12-17_qblock_steer_v7.md) and [registration](../runs/2026-12-17_qblock_registration6_beacon_attack.md) |
| 5 Hardware rules | Initial 23 tests passed. Revised suites passed 72 including refusal of edited counts. Simulated device only | [First draft](../runs/2026-12-18_qrg6_hardware_profile.md) and [revision](../runs/2026-12-19_qrg6_hw_v0.2.md) |
| 5 Independent retrieval | 46 offline tests. No live read, new job or registered hardware block | [Rehearsal](../runs/2026-12-19_ibm_readonly_rehearsal.md) |
| 6.1 Timed visit and independent article review | Both unrun | Evidence §6 |

The overhead run used Python 3.13.18 instead of 3.12. The faster rebuild ran on a shared host. These tests exclude network and storage costs. Recording less often means replaying the intervening ticks to check them.

## What failed, in one place

- Kingston missed the interference closeness limit at tick 2. The cause remains open.
- Fluid memory predictions failed or were inconclusive across sizes. An early difference between collision-choice methods [did not repeat](../runs/2026-12-12_fhp_tie_source.md).
- Two-source copying escaped detection. Five faults forced withdrawal of settlement. Eight outside rounds left no complete runnable replacement. The repaired draft missed two of 36 planted faults. Claude will start from the fifth draft.
- A rounding error in the small wave trial was fixed. Updating dense worlds was slower despite meeting the prediction.
- Suppliers could force the first quantum choice, bias the second and retry unwanted draws. We understated the second bias tenfold by repeating a search with too narrow a range.
- Later designs accepted promises dated after the draw as if made earlier, then allowed a choice among several honestly signed promises. With 16 schedules, choosing late hit the target 98.20% of the time versus 22.10% with early registration in the [schedule test](../runs/2026-12-16_qblock_chain5_review_fixes.md).
- Removing supplier influence also removed the measurement's influence on the next state. Suppliers can still report selectively. Never analyse just the verified pages as a representative sample.
- The first review found 12 faults, three blocking. Eleven have tested fixes. The hardware checklist still awaits independent clearance. A second review found 11 more, four blocking. Strict simulation rules alone cannot admit IBM evidence.
- The first hardware draft accepted edited counts. The revision rejects that edit, but replacing all local files together or hiding jobs elsewhere remains possible. Matching downloads alone cannot prove execution.

## Changes between versions

**v1.5 (2026-12-19), from v1.4.5.** Shortened the phase summaries, moved quantum history to the evidence record, reconciled the review count, added timing and hardware results and dated each next decision through January 17.

## Words used on this page

- **Tick, tie bit, contract** — one clock step, a repeatable choice of turn and the rules that use it.
- **Ledger and state root** — the linked log and the fingerprint of one world at one tick.
- **Residual stress** — the part of the motion transfer left after subtracting the slow-motion estimate.
- **Cone and crossover** — everything that could affect a view, and when calculating just that region loses its speed advantage.
- **Registration and pulse** — a plan fixed in advance and a scheduled public random value.
- **Verified block** — a page whose measurement passed the agreed checks. The label alone cannot establish who ran the machine.
