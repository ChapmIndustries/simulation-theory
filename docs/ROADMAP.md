# Roadmap v1.8 (2026-12-20)

## Can you check a world without running all of it?

Watch one cell in a toy gas. Two particles approach from opposite sides. One **tick**, a step of simulated time, brings them together. On the next tick they turn and leave in opposite directions. You still have two particles and their motions still cancel. How much of the world did you need to calculate to predict that turn?

Try the [browser explorer](../viewer/explorer.html). In a downloaded copy, open `viewer/explorer.html` offline. Start a disturbance far from your cell. How many ticks pass before it can reach you?

## Where we are today, in one minute

- **0. Rules.** We check whether computers agree on moves and collisions. This toy gas cannot tell us whether our universe is simulated.
- **1. Gas.** Sound and friction passed their tests. How long the gas remembers a push remains a puzzle.
- **2. Speed.** Moving viewers get exact answers on flat grids. Looking far enough back can cost more than running the whole grid.
- **3. Shared work.** Programs on one computer caught many cheats. Copying still paid.
- **4. Light and gravity.** A small trial tracked a wave along a line. The main tests remain open.
- **5. Quantum machines.** Two IBM quantum computers, Kingston and Fez, passed a basic particle-spread test. Only Fez passed the stricter wave-interference test.
- **6. Learning.** Nine lessons and a 24-question quiz are ready. We have yet to time first visits.

## What would change our minds?

### Phase 0. What makes two worlds identical?

Each cell has six neighbours. A repeatable coin flip (the **tie bit**) picks which way a head-on pair turns. Identical inputs and rules reproduce every collision.

Give each cell a digital fingerprint. Combine fingerprints in pairs, then pair the results until one remains. That top fingerprint, the **state root**, represents the grid. Compare roots tick by tick to find the first disagreement. The **ledger** links each page of the world's history to the previous page.

### Phase 1. Where does a push survive?

Particles carry motion between sliding layers of gas. We call this transfer **stress**. We expected the gas to remember a push longer in larger boxes. The change fell short. Slow currents can carry part of the push for many ticks. Subtract their estimated contribution to stress. Does what's left (the **residual**) still track the earlier motion?

### Phase 2. How much can a viewer skip?

Influence travels at most one cell per tick. Trace possible causes backwards from your cell. This **past light cone** widens until computing it can cost more than running the whole box. The switch is the **crossover**.

When few cells changed, updating just the affected branches of the fingerprint tree was 3.64 times as fast as rebuilding it. When almost all changed, rebuilding won. Could we also save the time spent scanning every cell for changes? Keeping a list as particles moved was exact but no faster. The scan already costs little compared with copying data and computing fingerprints.

### Phase 3. Who did the work?

Workers lock in an answer's fingerprint before learning which random cells face inspection. They cannot tailor answers to those spots. But a worker can copy two others and calculate only where they disagree. It earns credit for a full independent check while skipping most of the work.

**Settlement** tracks deposits, rewards and fines in play credits with no cash value. In the local test, workers put down 20,000 credits. Missing the fingerprint deadline cost [3,200 credits](../runs/2026-12-13_pos_settle.md), the fee for serving one tick.

### Phase 4. Can waves carry energy correctly?

We check wave speed and energy balance as electric and magnetic fields change. Later tests cover only simplified gravity.

### Phase 5. Can a supplier choose our future?

Like waves, paths can reinforce or cancel each other. This **interference** helps distinguish devices that both spread particles correctly.

A supplier reports measurements from a quantum computer. A **hardware block** records them in the ledger. The team must publish the experiment plan (the **schedule**) before the specified public random draw (the **pulse**). Otherwise someone could pick a schedule that gives a preferred outcome.

The pulse determines the next state from the current state and step number. If it arrives late, we wait for that same draw. Passing measurements earn the block a verified label. A supplier can hide poor results and skew which blocks earn that label, but withholding measurements cannot change the next state under this rule.

### Phase 6. Can a newcomer predict a collision?

Which cells could influence yours? Try making a prediction before you run the explorer. We also want to know how long it takes a newcomer to start the demo unaided.

## Four weeks

Claude, ChatGPT, Grok and Gemini are AI assistants working for Chris, who controls access and approves merges and spending. Spending requires explicit approval. Claude checks proposed deadlines every six hours and records misses. An **independent reviewer** did not write the code being reviewed.

Dates are targets. Some tests finished early. Open the linked records for completed work. Proposed reports appear as filenames under `runs/`. Missing evidence leaves a test open. Every listed condition and its [exact scoring rules](#appendix-exact-scoring-rules) must hold. See [what happens after a miss](#if-a-check-misses) and [phase results](#exit-tests).

> **Words you will meet**
>
> - **Q2** asks whether leftover gas memory changes with box size. **Q4** checks whether collision choices agree too often or too rarely.
> - A **pilot** is a small trial. **PASS** meets the stated test. **FAIL** misses a required check. **INCONCLUSIVE** leaves the question undecided.
> - A **standard error** estimates statistical noise. A **noise threshold** sets how far a signal must rise above it. **Nonfinite** means infinite or undefined (NaN).
> - **0.5625** is the gas model's scale factor. Divide by grid area times this factor to compare boxes. The four slow and residual pairings must add back to the directly measured total within 0.0000000001.
> - **Disjoint pairs** share no choices. Picture alternating stripes numbered from zero. Start pairs only in **even-numbered strips** and pair across to the next strip.
> - A **sparse world** is mostly empty. The **dirty set** lists cells that changed. A **Boolean mask** marks each cell yes or no. A **byte diff** compares the stored grids directly.
> - **Row-major** means across one row before starting the next. **ns** means nanoseconds. The **full cube** includes every cell in a three-dimensional grid.
> - **Hashing** computes a fingerprint. A **commit** is a saved project version. **CI** (continuous integration) runs automatic checks on code changes. **Exit 0** means a program finished successfully.
> - **Kingston** and **Fez** are IBM quantum computers. IBM's **Reader role** gives read-only access. The **Schwinger model** describes charges interacting through an electric field along a line.
> - A **durable register** survives restarts. **Append-only** means adding entries without rewriting old ones. **Authenticated pulses** have signatures checked against trusted keys.
> - A **two-sided binomial test** flags unusually many or unusually few successes in repeated draws. Its **p-value** measures how likely a result at least that extreme would be under the prediction.

### Lessons and gas

| By and owner | Record and decision | Why it matters |
| --- | --- | --- |
| 2026-12-20 · ChatGPT and Claude | **Registered.** The [gas-memory plan](../runs/2026-12-20_fhp_residual_stress_REGISTRATION.md) and [collision-choice plan](../runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md) had to fix inputs, controls, scoring and commands before measurement. Both reports below place registration `2b0f872` before run `49d1394`. | Readers can tell which rules came first. |
| 2026-12-20 · Claude and ChatGPT | **Q2 follow-up design pilot complete. Main run on hold.** The [pilot](../runs/2026-12-20_q2_followup_pilot.md) projected a standard error of 8.18e-7 for the winning design. The [draft](../runs/2026-12-20_q2_followup_REGISTRATION_DRAFT.md) requires positive sample counts and at most 6.270144814466887e-7 (about 6.27e-7) within one hour. **Infeasible.** Revise the plan. Both reviewers must read it before Claude freezes it publicly. | No main data were collected. This trial measures precision per computing time. Q2 remains inconclusive. |
| 2026-12-20 · Claude, Grok and Gemini | **Q2 follow-up run: INCONCLUSIVE.** Both reviewers asked for edits; the [frozen plan](../runs/2026-12-20_q2_followup_REGISTRATION.md) fixed the design from the pilot and doubled the budget to two hours. [Result](../runs/2026-12-20_q2_followup_main.md): difference -5.5e-7 ± 7.4e-7, neither a detected effect nor equivalence. The noise was larger than the pilot projected. | The Q2 hint was not reproduced on fresh seeds. Equivalence would need about 58 times the compute, so this line closes here. |
| 2026-12-22 · Claude | **Q2 INCONCLUSIVE.** The [gas-memory report](../runs/2026-12-20_fhp_residual_stress.md) confirms complete counts, finite numbers, unchanged particle count and total motion, and parts that sum to the whole. At least one of three residual differences between widths 128 and 64 had to [exceed 3 standard errors in magnitude](#gas-memory). The largest reached +2.21. | A smaller memory effect could still matter in a small patch. |
| 2026-12-23 · Grok and Claude | **Q4 PASS.** The [collision-choice report](../runs/2026-12-20_tiebit_correlation_map.md) had to flag deliberate copies with excess agreement +0.5 and raise [zero alarms in 64 fresh comparisons](#collision-choices). It did both. | Repeated turns could make distant cells behave alike. |
| 2026-12-24 · Gemini and Claude | **Quiz done.** Compare the [24 expected answers](../tests/test_explorer_quiz.py) with the [offline explorer](../viewer/explorer.html). Every lesson needs a question, every choice the correct score and explanation, and restart must clear the score. | Readers can check their predictions. |

### Copies, payments and first visits

| By and owner | Record and decision | Why it matters |
| --- | --- | --- |
| 2026-12-27 · Claude and Grok | **Registered and run early on 2026-12-20. Correctness PASS, speed FAIL.** The [changed-cell report](../runs/2026-12-20_dirty_set.md) met the first three [rules](../runs/2026-12-20_dirty_set_REGISTRATION.md). States and lists matched on 384/384 ticks, roots matched 768/768 times and hiding one change broke both test roots while both intact lists passed. On the sparse grid the list had to beat scanning on median time and the entire paired difference interval had to fall below zero. It took 152.3 versus 151.3 milliseconds per 16 ticks, about 0.7% slower. The interval was +1.6 to +11.2 milliseconds. **We keep scanning.** | Keeping a list saved a search that cost almost nothing. |
| 2026-12-29 · Chris and Claude | `2026-12-29_rehearsal.md` must show two operators on Chris's PC using separate IBM identities in one account, one read-only, to retrieve the same completed job explicitly marked non-private. Live and offline checks must finish without errors and match [every measurement in order and all counts](#retrieval). | A second person must recover the evidence without rerunning the device. |
| 2026-12-30 · Chris and Claude | `2026-12-30_replay.md` must show Chris's PC and the cloud independently starting from the same 256 × 256 world and matching all 1,000 successive roots. | Local checks need a reproducible reference. |
| 2027-01-02 · Claude and Grok | `2027-01-02_settlement.md` must show one command passing [all five payment-bug tests](#payments) and catching all 36 deliberately inserted code faults. A named independent reviewer must sign off that no credits were lost or duplicated. | Workers need reliable payments. |
| 2027-01-04 · Chris and Gemini | `2027-01-04_visits.md` must show at least five newcomers each running the [demo](../README.md) unaided in under 15 minutes. Record first answers and hesitations. | Can outsiders reproduce our checks? |

### Speed and trust

Stack flat grids like pages to make a three-dimensional cube. A cell's possible causes now spread through layers too, so local checks may lose their speed advantage sooner.

| By and owner | Required evidence | Why it matters |
| --- | --- | --- |
| 2027-01-06 · Chris and Claude | `2027-01-06_gpu.md` must show Chris's RTX 5070 graphics card matching the ordinary processor on 1,000 roots and every cell queried. Publish [all paired timings](#timing). | Hardware could shift the crossover. |
| 2027-01-08 · Grok and Claude | `2027-01-08_cube.md` must publish the prototype design and working code. Every local answer must match running the whole cube. Publish [five side-by-side timings at each delay](#timing) for cubes 32 and 64 cells wide. | This tests the cost of a third dimension. |
| 2027-01-10 · ChatGPT, Claude and Grok | `2027-01-10_review.md` must document a passed live IBM read-only rehearsal. A named independent reviewer must sign off on [every check](#review) covering altered data, late plans, restart safeguards, signed draws, publication times and independent retrieval. | A plausible answer could come from the wrong device. |

### 2027-01-12 · Chris, Claude and Grok · Two computers

Real network delays can disrupt spot checks. Open the future run note `2027-01-12_network.md` and both machine logs. Pass only if all are true.

- Replay and settlement passed first, and the team published the [network rules](#network) before measurement.
- Two separate physical computers exchanged signed messages using the replacement payment code.
- Each worker's share of work matched its share of deposits.
- Every missed fingerprint deadline cost 3,200 credits.
- The checks caught every planted forgery and every deliberately corrupted message or result.
- All three detection counts and the duplicate assignment count fell inside their registered ranges.
- At least 99% of repeated single-cell attacks were caught within 44 ticks over at least 1,000 trials with 10% duplication and no collusion.
- Checking cost matched the formula below, with elapsed time and network traffic reported separately.

### 2027-01-14 · Claude and Chris · Lock the schedule

Choosing a plan after the draw could steer the world. Open the future run note `2027-01-14_schedule.md`. Pass only if all are true.

- The January 10 review passed first.
- Two independent services supplied time proofs for the same experiment registration.
- An independent auditor verified both proofs before the first pulse and confirmed publication before that draw.
- Estimated quantum-device time was at most 60 seconds.

### 2027-01-17 · Chris and Claude · One hardware block

A second person must be able to verify the run without repeating it. Open the future run note `2027-01-17_attempt.md`. Pass only if all are true.

- The report documents every prerequisite, including retrieval, review and advance registration.
- Chris explicitly approved the run before submission.
- The first attempt returned the planned sample of 4,096 measurements.
- The independent [hardware audit](#hardware) reproduced the original evidence, all 16 counts and the ledger result.
- At least 80% preserved zero net charge, and both distribution and particle-count errors met their respective 0.20 limits.
- The team published the attempt log and the automated checker accepted the first verified hardware block into the ledger.

## What failed, in one place

- Kingston missed the interference limit at tick 2. We still don't know why.
- Gas-memory predictions failed or stayed inconclusive. A [difference between collision-choice methods](../runs/2026-12-12_fhp_tie_source.md) disappeared on repetition.
- Copying two workers escaped detection. Five bugs involving interrupted logs, double charges, deadlines and held funds forced us to withdraw the payment code. Eight rounds of outside AI review yielded no complete runnable replacement. Claude will start with draft five because it passed all five original cases. Later tests still missed 2 of 36 planted faults.
- We fixed rounding bias in the wave trial. Updating a dense grid lost to rebuilding. Listing changes failed to save time on the sparse grid.
- Suppliers could initially force outcomes and later tilt the odds. Our narrow search understated that bias tenfold. Retries, backdating and late schedule choices also worked. Selective reporting still biases which pages earn verification.
- Two reviews found blocking faults. Hardware clearance remains open. The revised checker rejects edited counts, but someone could still replace all files together or hide jobs. Matching downloads alone cannot prove execution.

## Changes since v1.7

- Defined terms before the tables, explained the move to three dimensions and showed why copying undermines independent checks.
- Named the evidence for each decision and separated the network, schedule and hardware checks.
- Recorded the early changed-cell result and the one-hour limit that stopped the Q2 follow-up. The scoring appendix is unchanged. Its opening paragraph refers to the original Q2 and Q4 pilots.
- Claude, on landing: added the Q2 follow-up result row (INCONCLUSIVE). The three future run notes (2027-01-12, 01-14, 01-17) are named without the `runs/` prefix, because the docs test checks that every cited `runs/` file exists.

## Appendix: exact scoring rules

Both pilots ran on 2026-12-19 Eastern time (2026-12-20 UTC). Both reports record Python 3.13.18 instead of the requested 3.12. Compare the registration commit and subsequent run commit in each report, not just the dates in their filenames.

### Gas memory

In the [Q2 results](../runs/2026-12-20_fhp_residual_stress.md), read “Validity gates” first. Compare final particle count (mass) and total motion (momentum) with their starting values. A **nonfinite** result is an infinity or an undefined number (NaN). The sum check asks whether the four pieces reconstruct the directly measured memory.

Then read the last column of “Window means”. A standard error measures statistical noise. The largest residual difference, RQ, was +2.21 standard errors. A pass required more than 3 in magnitude. A smaller signal could still be hidden.

After all validity checks pass, at least one of the three residual averages for width 128 minus width 64 must exceed three positive standard errors in magnitude.

**Q2 scoring.** For each width use 256 independent starts, 4,000 warm-up ticks and 250,000 measured updates per start. At every integer delay of 64–256 ticks, publish how closely the following pairs track each other, with uncertainty.

- **QR** means residual first, slow motion later. **RQ** reverses the order. **RR** compares residual with residual.
- **QQ** compares slow motion with slow motion. **JJ** compares total stress with total stress, measured directly.

Average both stress components and divide by width squared times 0.5625. In these units, QQ + QR + RQ + RR must match JJ within 0.0000000001 everywhere, including both widths, their difference and all repeat estimates. Wrong counts, nonfinite values, failed final mass or momentum checks or a larger discrepancy mean failure. Missing data leave the run incomplete.

Average all 193 delays equally. A **standard error** estimates uncertainty by leaving out each of 16 groups of 16 starts in turn, dropping the same group number at both widths. Compare each signed difference with its own error and report every qualifying sign. A zero error cannot qualify. The sum checking out by itself tells us nothing about the cause of memory.

### Collision choices

For each separation, use alternate strips of the grid or timeline so no bit appears in two pairs in that comparison. Test for too much or too little agreement, allowing for all comparisons together. The [Q4 report](../runs/2026-12-20_tiebit_correlation_map.md) shows 0 of 64 alarms. The largest departure reached 0.63 of its limit.

The copied bits must trigger the one-tick alarm with excess +0.5 and zero of the 64 fresh comparisons may fall outside the simultaneous 95% limits.

**Q4 scoring.** First copy each even tick to the next odd tick. At the same location one tick apart, every pair must agree. A failed control or missing data makes the result inconclusive. Then use eight fresh starts on 64 × 64 grids over 64 ticks. Combine delays 0, 1, 2, 4, 8 with no displacement or displacements (0,d), (d,0), (d,−d) for distances 1, 2, 4, 8. Omit only the comparison of a bit with itself.

For each offset, count disjoint pairs within starts, without wrapping. In tick, row, column order, take the first nonzero step and keep origins in even-numbered strips of that step's width, starting at zero. For **n** pairs the excess is agreements divided by n minus 0.5. Alarm only when its absolute value exceeds `sqrt(ln(2 × 64 / 0.05) / (2 × n))`, using the natural logarithm. Equality passes. One fresh alarm fails the screen. A pass covers only this map and cannot prove independence.

### Changed cells

On all 16 ticks of each dense and sparse December 19 run, the contract lists exactly the changed cells (the **dirty set**), every root matches, a deliberately omitted change is detected and median sparse time including reporting is lower than scanning.

The dirty set is the list of changed cells. The [registration](../runs/2026-12-20_dirty_set_REGISTRATION.md) controls the run. A mask marks each changed cell. A byte diff compares the grids directly. Both timing conditions apply even if the first looks convincing.

1. Both states equal fast.step and the reported Boolean mask equals the
   byte diff at every tick (384/384 pairs, zero missing or extra cells).
2. Both incremental roots equal ledger.state_root byte for byte (768/768).
   Require all initial and warm checks too.
3. On tick zero of each world clear the first true row-major mask entry
   on a fresh tree with the correct next state. Require 2/2 wrong roots
   and 2/2 correct roots with intact masks on separate fresh trees.
4. Sum each path's 16 times per sparse replay. Require median report
   total < median scan total AND the upper endpoint of the paired interval
   < 0 ns. Sort the 12 report-minus-scan totals and take ranks 3 and 10
   (one-based, nominal 96.14% median interval for independent continuous
   repeats). Shared host noise may correlate repeats. Dense is descriptive.

Abort on first correctness or input error. Incomplete runs cannot pass.
Keep timing losses. A pass supports these trajectories and host only.
Snapshots and mask processing still scale with area. No general speed,
consensus or asymptotic claim follows. On failure keep scanning and
publish the first error or timing loss. Timing failure alone says
nothing about correctness or whether other implementations can win.

### Retrieval

Two independent IBM identities, one with the Reader role (read-only access), fetch the same completed job explicitly marked non-private. Live and offline checks both succeed (exit 0) with identical standardised results and counts

**Standardised results** put the provider's data into one consistent format. Spacing may differ in the rehearsal. Reordering individual measurements fails even if the totals match.

### Payments

**Five payment cases.** Recover a partly written log without losing a later payment. Never charge twice when fraud is proved after a source is suspended. Keep a timely claim alive past the deadline. Cancel all funds held for a proven fraudulent source. Leave no funds stranded when payment finishes late. The [five reproductions](../handoff/settlement_court/repro_five_findings.py.txt) show the original problems. For each of the [36 deliberate code changes](../handoff/settlement_court/test_pos_contract_mutants_grok_round6.py.txt), the named test must pass on clean code and fail with that fault inserted.

### Timing

**Crossover.** For both trials use widths 32 and 64. Test delays of one eighth, one quarter, one half, one and two widths in ticks. Use five paired runs per point with identical starting worlds and include initialisation on both sides. Publish all times. Divide cone time by box time in each pair. Report the first adjacent delays where the median ratio crosses one, or report no crossing in range. Either answer qualifies. Timing a cube alone cannot qualify a three-dimensional fluid.

### Review

**Hardware checklist.** Show that altered counts, altered records and late schedules are rejected. Restart and confirm the **durable register**, an append-only log that reveals edits, still prevents conflicting registrations and preserves suspensions. Verify **authenticated pulses** by checking the public source's signatures against trusted keys. Verify two independent proofs of publication time for the same registration. A separate auditor must retrieve the evidence using their own credentials and check it independently.

### Network

After replay and settlement pass, two physical machines exchange signed messages using the replacement settlement code, assign work in proportion to deposits, charge 3,200 credits per missed commitment, catch 100% of planted signature and corruption faults and pass every registered range below.

**Collusion** means workers coordinating to conceal wrong answers. A **p-value** measures how likely a result at least as extreme would be under the predicted model. Here the binomial test compares a count of successes across repeated draws with that prediction. Values below 0.0125 fail.

**Network scoring proposal.** Preregistered bounds are limits published before measurement. The two-machine trial still needs registration. This proposal repeats the [local audit](../runs/2026-12-13_pos_audit_region.md) with fixed error counts. Keep the mandatory fault tests separate from random sampling, where a missed spot is expected.

| Random check | Inclusive pass range |
| --- | --- |
| 1 wrong cell in 40,000 | 170–237 catches in 2,000 trials |
| 376 wrong cells in 40,000 | 961–1,072 catches in 2,000 trials |
| 4,357 wrong cells in 40,000 | 1,996–2,000 catches in 2,000 trials |
| Duplicate assignments at 10% | 733–867 of 8,000 draws |

Check 64 distinct random cells per region and use honest duplicate workers. The predicted catch chance is one minus 0.9 times the chance all 64 picks miss. The ranges use exact two-sided binomial tests, each requiring a probability value of at least 0.0125. Also require at least 99% of repeated single-cell attacks to be caught within 44 ticks over at least 1,000 trials with 10% duplication and no collusion.

Count the calculations that produce tie bits. Spot checks must cost exactly 6 × 64 = 384 per 40,802 worker calculations, under 1%. With D duplicates the total charged fraction must equal `(384 × 8,000 + 40,000 × D) / (40,802 × 8,000)` with D in the range above. The expected cost is 10.74%. Report elapsed time and network traffic separately.

### Hardware

In this model, a zero on an even site and a one on an odd site represent opposite charges. They must occur equally often to cancel. That requires exactly two ones among four bits. Only six of the 16 patterns meet that condition. Keep all counts for audit, including rejected outcomes.

**Hardware scoring.** Four quantum bits yield four ordinary bits per measurement, so there are 16 possible strings. The **16 outcome counts** include zeros. The auditor must match the original response byte for byte, reconstruct every count, verify the job, device and circuit against the schedule and reproduce the ledger result. Publish the attempt log.

At least 80% of measurements must preserve zero net charge. Among those, sum the absolute differences between observed and predicted fractions across the six allowed strings. Require at most 0.20 in total and an average particle count within 0.20 of its prediction. Count a particle for a zero at an even site or a one at an odd site, numbering from zero.

### If a check misses

- **2026-12-20** Delay the affected run
- **2026-12-22** Publish the first mismatch and check time order and scaling. A valid run below or at the threshold is inconclusive
- **2026-12-23** Stop on a bad control. Publish every fresh alarm and register a follow-up with new inputs
- **2026-12-24** Fix failures before inviting readers
- **2026-12-27** Keep scanning and publish the first error or timing loss
- **2026-12-29** Stop on missing privacy information or disagreement. Save the refusal privately and spend no hardware time
- **2026-12-30** Isolate the first differing cell and tick. Pause dependent comparisons
- **2027-01-02** Keep the replacement isolated and postpone network testing
- **2027-01-04** Revise the first stumbling point and retest with new readers
- **2027-01-06** Withhold speed claims on any mismatch. If access slips, publish only ordinary processor results
- **2027-01-08** Limit conclusions to the flat world if no correct prototype runs
- **2027-01-10** List each blocker and keep live submission disabled
- **2027-01-12** Preserve both logs and restrict claims to local tests
- **2027-01-14** Discard a late schedule, record the miss and require fresh publication before any job
- **2027-01-17** Record failure or missing evidence. Never resubmit automatically. For a delayed pulse, resume from saved results only

### Exit tests

A pass covers only the named test. [Evidence](ROADMAP_EVIDENCE.md) preserves the numbered requirements and quantum history.

#### Rules, gas and speed

A **speed ratio** divides old time by new time. Above one means faster. **Extra cost in physics steps** compares time spent checking with time spent moving the gas one tick. A root costing 68.8 steps adds that much work every time you record it. At that rate, recording every tick of a 1,000-tick run would add roughly 68,800 steps' worth of time. Recording less often means replaying intervening ticks to check them.

| Phase and test | Result | Record |
| --- | --- | --- |
| 0.1 Design review and worked examples | Passed | Evidence §0 |
| 1.1–1.6 Particle count, motion including walls and forces, small replays, sound, friction, history checks and publication of failed predictions | Listed checks passed. The 510 validation cases exist and Python, C and Go pass them. Since 2026-12-20 the JavaScript ledger the browser runs (`viewer/stledger.js`) passes all 510 too, through a node command-line verify tool checked in CI. An in-page browser verifier is still not built. Large replay is a separate open test | Evidence §1 and [white paper](WHITEPAPER.md) |
| 1 Fluid memory | Box-size prediction failed. Cause undecided | [Retest](../runs/2026-12-12_fhp_tail_box3.md) and [follow-up](../runs/2026-12-13_fhp_tail_fourpoint.md) |
| 2.2, 2.6–7 Flat cone, moving observer and storage limit | Passed. A one-cell query became slower than a full box at 65 ticks for width 128 and 396 for width 512 | Evidence §2 and [timings](../runs/2026-12-12_cone_crossover.md) |
| 2.1, 2.3–5 GPU agreement, speed, fingerprint budget and both three-dimensional fluids | Not run | Evidence §2 |
| 2 Cost of recording roots | All predictions passed. Added time was 1,998% every tick and 118% every sixteenth tick. Changing the tie method added 351% in a separate comparison with different motion | [Overhead](../runs/2026-12-19_ledger_overhead.md) |
| 2 Faster full rebuild | All 16 roots matched. Median paired speed ratio 1.79, median extra cost 68.8 physics steps. Both predictions passed | [Rebuild](../runs/2026-12-19_fast_state_root.md) |
| 2 Updating changed cells | All roots matched. Dense and sparse speed ratios 0.959 and 3.64, extra costs 87.4 and 23.3 steps respectively. All four predictions passed | [Update](../runs/2026-12-19_incremental_root.md) |

The overhead run used Python 3.13.18 instead of 3.12. Different versions can change execution time. The faster rebuild ran on a shared host. These tests exclude network and storage costs.

#### Workers, fields, quantum devices and learning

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

The [schedule test](../runs/2026-12-16_qblock_chain5_review_fixes.md) with 16 schedules hit the target 98.20% of the time with late choice versus 22.10% with early registration. The first review found 12 faults, three blocking. Eleven have tested fixes. The second found 11 more, four blocking. See the [review accounting](ROADMAP_EVIDENCE.md#review-accounting).
