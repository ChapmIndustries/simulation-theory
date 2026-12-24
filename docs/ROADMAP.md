# Roadmap v1.9.10 (2026-12-24)

## Can you check a world without running all of it?

Watch one cell with six neighbours. One **tick** (a step of simulated time) brings two particles into the cell from opposite sides. On the next tick the rules send them out along one of the other two axes. A **tie bit**, a coin flip that always comes out the same for the same run, tick and cell, chooses the axis. The particles still move in opposite directions, so their total motion stays zero.

How far away could you change something and still affect that turn? Try the [explorer](../viewer/explorer.html) offline. Start a disturbance several cells away and predict the first tick when it could arrive.

## Where we are today, in one minute

- **0. Rules.** Computers can check the same history independently. This toy world cannot tell us whether our universe is simulated.
- **1. Gas.** Sound and friction passed their tests. A larger follow-up still could not settle whether leftover memory changes with box size. A registered prediction (fixed in public before the test ran) about pairs of particles was confirmed: it accounts for about 97% of the extra friction over the first 64 ticks, and it held at later times too. A finer prediction that also tracks groups of three particles was then confirmed at two densities (1/4 and 1/8), each in a single registered run. The four-particle test CG-v1 at density 1/8 also confirmed, close to its margin (0.000207 of 0.000220). A blind test at density 3/8, where nothing had been measured before, confirmed the four- and three-particle predictions (CH-v1, 2026-12-23).
- **2. Speed.** Local answers match the whole flat grid. Looking too far back erases the saving. Both attempts to skip the search for changed cells lost time.
- **3. Shared work.** Local checks caught many cheats. Copying still paid. The replacement payment code and a real network trial remain open.
- **4. Light and gravity.** A trial tracked a wave along a line. The main tests remain open.
- **5. Quantum machines.** Both IBM devices passed a particle-spread test. Only Fez (one of the two IBM machines) passed the stricter interference test; Kingston missed it at tick 2. The first registered run of the charges-on-a-line (Schwinger) model, on Kingston, missed its pass bar by a single check (16 of 17 passed; one density check missed by 0.003), so its registered verdict is FAIL. The retry on IBM Fez (2026-12-24) also failed, 16 of 17, on a different test (distance at tick 6, 0.096 against 0.080). A classical noise-model control, run on 2026-12-24 after two outside reads, found that all four saved IBM calibrations pass all 17 checks while the real devices did not, and that with two-qubit noise alone the test survives an average error of 0.004 per gate but fails at 0.008 ([result](../runs/2026-12-24_schwinger_noise_v1_RESULT.md)). No device has yet supplied a verified quantum step under the new rules.
- **6. Learning.** The quiz is ready. We still need timed first visits.

## What would change our minds?

### Phase 0. What makes two worlds identical?

Compute a short code, or **fingerprint**, from each cell. Combine codes in pairs and repeat until one remains, the **state root**. Editing a cell should change every code on its path to the root. Compare roots tick by tick to find the first disagreement.

The **ledger** records the history. Each new page includes the previous page's fingerprint. Edit an old page and the next page still points to its old contents. Keep a trusted copy of the latest fingerprint to detect a rewritten history.

### Phase 1. Where does a push survive?

Particles transfer motion between neighbouring layers of gas. We call that transfer **stress**. Broad flows that fade slowly can keep carrying motion long after a push. Estimate their share of stress and subtract it. Does the remainder (the **residual**) still track earlier motion differently in a larger box? That was **Q2**.

The pair test (finished, CONFIRM on 2026-12-21) asked a different question. If two particles meet, can traces of that encounter return and explain extra friction (**viscosity**)? We compare the accumulated memory early and later. Getting the final total right could hide a mistake about when the effect appears.

### Phase 2. How much can a viewer skip?

Influence travels at most one cell per tick. Trace possible causes backwards from your cell. This **past light cone** widens until calculating it can cost more than running the entire box. The switch is the **crossover**.

On a mostly empty (**sparse**) grid, updating just the affected branches of the fingerprint tree was [3.64 times as fast](../runs/2026-12-19_incremental_root.md) as rebuilding it. On a busy (**dense**) grid, rebuilding won. Finding the changes is a separate cost. Should we scan the grid, mark changed cells as we go, or record their positions? The timing tests below favour scanning.

### Phase 3. Who did the work?

Workers submit fingerprints before learning which cells face inspection. But a worker can copy two others and calculate only where they disagree. It can then earn credit for a full check while doing little independent work.

**Settlement** tracks deposits, rewards and fines in play credits with no cash value. In the [local test](../runs/2026-12-13_pos_settle.md) a missed fingerprint deadline cost 3,200 credits, equal to one tick's **serving fee** (what the worker pays the data source when the region is finalised). The worker paid that fine and kept the rest of the 20,000-credit bond.

### Phase 4. Can waves carry energy correctly?

We measure how fast waves travel and account for energy as electric and magnetic fields change. The gravity tests cover a simplified model with known limits.

### Phase 5. Can a supplier choose our future?

Like waves, paths can reinforce or cancel each other. This **interference** can distinguish two machines that spread particles equally well.

A **hardware block** records measurements from a quantum computer. Publish the experiment plan (the **schedule**) before a specified public random draw (the **pulse**). Choosing the schedule afterwards could steer the result.

The pulse, current state and step number determine the next state. A late pulse means waiting for that same draw. Measurements determine whether a block earns a verified label. Hiding poor results can make the published successes look more representative of the device than they are. It leaves the next state unchanged.

### Phase 6. Can a newcomer predict a collision?

Try predicting a turn before pressing play. Where did you hesitate? We want to see both the first answer and the time it takes to start the demo unaided.

## Four weeks

Dates are targets. Some results arrived early. The **builder** produces the named work. The **independent reviewer** checks it without having written it. These are proposed assignments for checking the record. A reported result alone does not certify reviewer sign-off. Chris controls access, merges (accepting work into the main version) and spending. Spending needs explicit approval. Claude checks deadlines every six hours and records misses.

A **pilot** is a small trial. **PASS** requires every listed condition. **FAIL** means a required check missed. **INCONCLUSIVE** means the evidence cannot decide the question. Missing evidence leaves work open. A **standard error** estimates the noise in a measurement.

Each section separates results from upcoming checks and sorts both by target date. Follow links for completed work. Bare report names identify planned files in [runs](../runs/). Use the [evidence record](ROADMAP_EVIDENCE.md) for exact values and the [scoring appendix](#appendix-exact-scoring-rules) for the original tests, [responses to misses](#if-a-check-misses) and [phase results](#exit-tests). The appendix opens with the original Q2 and Q4 pilots. Its December 22 response concerns Q2.

### Gas and lessons

**Finished results**

| Target | Builder | Independent reviewer | What to check |
| --- | --- | --- | --- |
| Dec 20 | ChatGPT | Grok | **Registered.** Both [pilot plans](ROADMAP_EVIDENCE.md#pilot-order) fixed inputs, controls, commands and scoring before measurement. A later plan would invalidate the claim. |
| Dec 20 | Claude | Gemini | **One-hour design infeasible.** The [pilot](../runs/2026-12-20_q2_followup_pilot.md) needed positive sample counts and projected noise at most 6.27 × 10⁻⁷. The selected design gave 8.18 × 10⁻⁷. No main samples were used. |
| Dec 20 | Claude | Grok | **Q2 follow-up INCONCLUSIVE.** The revised [two-hour study](ROADMAP_EVIDENCE.md#q2-follow-up) found a difference of −0.74 standard errors. It needed more than 3 in either direction or a range entirely inside the narrow band for a negligible effect. Neither held. Stop here. |
| Dec 21 | ChatGPT | Grok | **Draft review A.** Independently [recalculate the prediction](ROADMAP_EVIDENCE.md#pair-test), explain any discrepancies, catch every planted fault and pass the trial checks. Unresolved errors block registration. |
| Dec 21 | ChatGPT | Gemini | **Draft review B.** Check the [wording and prior research](ROADMAP_EVIDENCE.md#pair-test). Require a single interpretation of the score, no choices after seeing data and clear limits on what earlier studies establish. Resolve objections before publication. |
| Dec 21 | Claude | Grok | **Pair test CONFIRM.** Run once after both reviews and public registration: 19 minutes on 4 cores. Excess over the **Boltzmann prediction** (the friction expected if incoming particles are independent) was 0.0205 at 16 ticks and 0.0338 at 64, predicted 0.0201 and 0.0327; both error ranges inside their bands ([result](../runs/2026-12-21_excess_viscosity.md)). |
| Dec 21 | Claude | Grok, Gemini | **Later-time pair test CONFIRM.** Both reviewers cleared the [registration](../runs/2026-12-21_pair_closure_long_lag_REGISTRATION.md) (Grok FREEZE, Gemini three wording edits, all made); then one run, 24 minutes on 4 cores. The [result](../runs/2026-12-21_pair_closure_long_lag.md): shear memory (how long a push between layers is remembered) lost between ticks 65–96 and 161–256 was 0.000537 ± 0.000094, predicted 0.000502, inside the margin of 0.000150. Pass meant the error plus its uncertainty stayed at or below the margin. |
| Dec 22 (done early) | Claude | Grok | **Original Q2 INCONCLUSIVE.** [Counts, finite values, conservation and sums](#gas-memory) checked out. The largest of three differences between widths 128 and 64 reached +2.21 standard errors. A signal needed more than 3 in magnitude. |
| Dec 23 (done early) | Claude | Grok | **Q4 PASS.** Do turns agree too often or too rarely? The [screen](#collision-choices) caught deliberate copies at +0.5 excess agreement and raised zero alarms in 64 fresh comparisons, as required. |
| Dec 22 (done) | ChatGPT | Grok, Gemini | **Three-particle tests CE-v1 (density 1/4) and CF-v1 (density 1/8): both CONFIRM** (the two-letter codes label registered tests in the order they were written) ([CE result](../runs/2026-12-22_triplet_closure.md), [CF result](../runs/2026-12-22_closure_second_density.md)). Frozen with the shared library code, run once each. At 1/8 a small leftover beyond three-particle groups is visible at 16 ticks, inside the margin. |
| Dec 22 (done) | ChatGPT | Grok, Gemini | **Four-particle test CG-v1 (density 1/8, 16 ticks, 4,096 fresh runs): CONFIRM** ([result](../runs/2026-12-22_degree_four_RESULT.md)); close to its margin (0.000207 of 0.000220; leftover error plus uncertainty stayed just under the allowed 0.000220); three-particle groups 10 standard errors short. At 64 ticks the four-particle number cannot be computed with the exact methods tried ([cost note](../runs/2026-12-22_degree_four_K64_cost.md)). |
| Dec 23 (done early) | ChatGPT | Grok, Gemini | **Blind test at density 3/8 (CH-v1): CONFIRM** ([frozen registration](../runs/2026-12-23_three_eighths_REGISTRATION.md), [result](../runs/2026-12-23_three_eighths_RESULT.md)). Nothing had been measured at density 3/8, so nothing could be tuned to fit. Four-particle prediction at 16 ticks off by 0.000014, three-particle at 64 ticks off by 0.000060, both inside their margins; pair-only refuted at 64 ticks. Grok recomputed the verdict from the summary file. |

**Upcoming checks**

| Target | Builder | Independent reviewer | What to check |
| --- | --- | --- | --- |
| Dec 24 | Gemini | Claude | Verify all [24 answers](../tests/test_explorer_quiz.py) in the [explorer](../viewer/explorer.html). Require coverage of all eight lessons before the quiz, correct scores and explanations for every choice, and a cleared score on restart. |
| Jan 19 | Claude | (outside volunteer) | An outside volunteer with no project access clones the public repo on a clean machine, runs the one-command ledger verification and one registered result replay, and gets byte-identical roots and verdicts without help; record in runs/2027-01-19_external_repro.md. Pass: identical roots and verdicts with no help; anything else is a fail, reported. |

### Recording changes and checking independent work

For speed, the typical time (median) must fall and the range of paired time differences must stay below zero. That means a reliable saving across repeats. For correctness, every state, change list and root must match, and hiding a change must break the root in both worlds.

**Finished results**

| Target | Builder | Independent reviewer | What to check |
| --- | --- | --- | --- |
| Dec 20 | ChatGPT | Grok | **Sparse positions. Correctness PASS, speed FAIL.** [All checks of the answers passed](ROADMAP_EVIDENCE.md#root-comparisons). The dense penalty stayed within 5%. The sparse run needed a reliable gain in the predicted range. It lost 11 of 12 pairs, about 3.6% slower by the reported measure. |
| Dec 27 (done early) | ChatGPT | Grok | **Change marks. Correctness PASS, speed FAIL.** [All answers matched and both omissions were caught](#changed-cells). Marking cells took about 0.7% longer on the sparse grid. Keep scanning. |

**Upcoming checks**

| Target | Builder | Independent reviewer | What to check |
| --- | --- | --- | --- |
| Dec 29 | Chris | Claude | In `2026-12-29_rehearsal.md`, show two operators on Chris's PC retrieving the same completed, explicitly non-private IBM job with separate identities in one account, one read-only. Both [live retrieval and offline replay](#retrieval) must exit 0 and give identical standardised results, including measurement order and counts. |
| Dec 30 | Chris | Claude | In `2026-12-30_replay.md`, start the same 256 × 256 world independently on the PC and in the cloud. All thousand successive roots must match. Stop at the first difference. |
| Jan 3 | Claude | Grok, Gemini | **Schwinger model on a second device (schwinger-n4-v2).** **Done 2026-12-24: registered FAIL on ibm_fez, 16 of 17** ([result](../runs/2026-12-24_schwinger_v2_ibm_fez.md); test C at tick 6). Plan was: two outside reads, freeze commit b4a3ba4, one job from Chris's PC (about 80 s of quantum computer time) on the device the rule picks, Kingston excluded. Same margins as v1. PASS or FAIL is published; a PASS reads "one of two devices", it does not undo the Kingston FAIL. |
| Jan 3b | ChatGPT (draft), Claude | Grok, Gemini | **Classical noise-model control (schwinger-n4-noise-v1).** Same 17 tests on four saved IBM calibrations and on the Fez circuits with only two-qubit depolarizing noise at r = 0.002, 0.004, 0.008. Answers: the lowest tested error rate that fails the registered rule. Two outside reads, freeze, then a classical run (no quantum time). [Registration](../runs/2026-12-24_schwinger_noise_REGISTRATION_DRAFT.md). **Done early, 2026-12-24: first failing rate 0.008** (0.002 and 0.004 pass 17/17; all four snapshots pass) ([result](../runs/2026-12-24_schwinger_noise_v1_RESULT.md)). |
| Jan 2 | Claude | Gemini | In `2027-01-02_settlement.md`, one command must pass [five payment cases](#payments) and catch all 36 planted faults. Gemini, as reviewer, signs a confirmation that no credits disappeared or doubled. |
| Jan 4 | Chris | Gemini | Recruit at least five newcomers. In `2027-01-04_visits.md`, check each ran the [demo](../README.md) unaided in under 15 minutes: opened it, made one arrival-time prediction and finished the 24-question quiz without help (any score counts; completion is the test). Record times, first answers and hesitations. |

### Speed and trust

Stack flat grids like pages to make a cube. Causes can now spread through layers too. Does checking one cell lose its advantage sooner?

**Finished results**

| Target | Result |
| --- | --- |
| — | No results yet for these targets. |

**Upcoming checks**

| Target | Builder | Independent reviewer | What to check |
| --- | --- | --- | --- |
| Jan 6 | Chris | Claude | In `2027-01-06_gpu.md`, find where local updates become slower than updating the whole grid on the [RTX 5070 graphics card](ROADMAP_EVIDENCE.md#phase-2). The card and ordinary processor must agree on a thousand roots and every queried cell. Publish [every paired time](#timing) and the first crossover interval or report no crossing in range. Either qualifies. |
| Jan 8 | Grok | Claude | In `2027-01-08_cube.md`, publish the design and working code. Publish [five paired timings per delay](#timing) at widths 32 and 64 across five delays each. In all 50 paired runs, every local query must match the full cube from the same starting world. Each of the five timings per delay uses a different starting world (seed). |
| Jan 10 | Claude | Grok | In `2027-01-10_review.md`, require a passed live rehearsal and a [checklist](#review) signed by Grok as reviewer. Reject edits and late plans, preserve safeguards across restarts, verify draw signatures and publication times, and retrieve the evidence independently. |
| Jan 12 | Chris | Grok | In `2027-01-12_network.md`, publish both machine logs. Require every check in the [Network scoring proposal table](#network), including the predicted catch counts and cost. |
| Jan 14 | Claude | Chris | In `2027-01-14_schedule.md`, require the Jan 10 pass, two independent public timestamp records (time proofs) for the same plan, both checked before the first [NIST Randomness Beacon 2.0](../src/simtheory/quantum/qblock_beacon.py) draw and showing earlier publication, and at most 60 seconds of estimated device time. Discard a late plan. |
| Jan 17 | Chris | Gemini | In `2027-01-17_attempt.md`, document the Dec 29 retrieval pass, Jan 10 signed review pass, Jan 14 advance registration and Chris’s explicit approval before submission. Require a complete first sample, [independent reproduction and both accuracy checks](#one-hardware-block), a public attempt log and automated acceptance into the ledger. Never retry automatically. |

### Two computers

Replay and settlement must pass first. Publish the [network rules](#network) before measuring. Two physical machines must exchange signed messages using the replacement code. Assign work in proportion to deposits. Charge 3,200 credits per missed fingerprint deadline. Catch every planted forgery and every mandatory corruption test.

Random sampling can miss errors. Count catches separately for 1, 376 and 4,357 wrong cells per 40,000. All three totals and the number of duplicate assignments must fall within the published ranges. With 10% duplication and no workers helping each other cheat, catch at least 99% of repeated single-cell attacks within 44 ticks over at least 1,000 trials.

Each checked cell takes input from six neighbours. Checking 64 cells costs 384 tie-bit calculations. The worker covers a 200 × 200 patch (40,000 cells) plus the 802 distinct bordering cells it reads on the hexagonal grid, giving 40,802 calculations. Match the [full cost formula](#network) and report elapsed time and traffic separately. See the [local measurements](../runs/2026-12-13_pos_audit_region.md).

### One hardware block

Document retrieval, review and advance registration. Chris must explicitly approve submission. The first attempt must return 4,096 measurements. An independent operator using separate credentials must obtain the original response. The reviewer must reproduce the bytes, all 16 counts and the ledger result under the [hardware rules](#hardware).

Require at least 80% of measurements to preserve **zero net charge** (positive and negative charges balance exactly). Among those, total distribution error and average particle-count error must each be at most 0.20. A missing draw means waiting with the saved results. This is separate from the [longer particle experiment](ROADMAP_EVIDENCE.md#phase-5).

## What failed, in one place

- **Gas memory.** We asked how long a push leaves a trace in the gas. The box-size prediction missed. A [difference between collision-choice methods](../runs/2026-12-12_fhp_tie_source.md) disappeared on repetition. Fresh data left Q2 undecided.
- **Recording changes.** To save time, we tried updating only the parts of the fingerprint tree that changed. Rebuilding was faster on a dense grid. Neither method for finding changes beat scanning on the sparse grid.
- **Paying for independent work.** A worker copied two others and escaped detection. Five payment bugs forced us to withdraw the code. Later tests still missed two planted faults. The replacement remains isolated.
- **Wave motion.** We corrected a rounding bias in the wave trial. In a separate test of how paths reinforce or cancel each other, the Kingston quantum computer missed the interference limit at tick 2 for reasons still unknown.
- **Choosing outcomes.** In simulation, a dishonest supplier could steer the next state by forcing outcomes, retrying until it liked a result, backdating a promise or picking a favourable randomness schedule. Fixed schedules blocked the tested steering methods in simulation. Choosing a schedule after seeing the draw can still steer the outcome, and the hardware trial must independently establish when the schedule became public. An early automated search underestimated the possible bias by a factor of ten. A supplier could still hide bad runs and publish only good ones.
- **Schwinger model on hardware.** The first registered run (IBM Kingston, 2026-12-23) failed narrowly, 16 of 17 checks passed: the particle density at tick 4 was off by 0.0401 where 0.0371 was allowed. Every field and distance check passed. That registration is closed; a new one for a different device is frozen ([registration](../runs/2026-12-24_schwinger_n4_v2_REGISTRATION_DRAFT.md); the file name keeps its draft-day name).
- **Checking hardware evidence.** Two reviews found faults that blocked approval. Checks now reject edited counts. Even if two operators download identical records, they cannot tell whether someone replaced the entire record or hid other jobs. Hardware clearance remains open.

## Changes since v1.9.9

- schwinger-n4-noise-v1 frozen (Grok freeze; Gemini freeze with three wording edits, applied) and run once: first failing two-qubit error 0.008; the saved calibrations all pass, so they under-predict the devices. Claude.
- From ChatGPT's outside review QG (roadmap 8): the steering summary no longer says every attack was blocked (it was blocked in simulation, with a fixed schedule; publication time is still unproved); Schwinger results say "16 of 17 checks passed, one failed"; the pair test is in the past tense; "at or below the margin" replaces "under the margin". Its remaining findings (row receipts, task ids, sorting, the 44-tick gate) are open. Claude.

## Changes since v1.9.8

- The Schwinger retry on IBM Fez ran (2026-12-24): registered FAIL (16 of 17 checks passed, one failed); v2 is closed in code. Claude.
- From Gemini's newcomer read of v1.9.8 (whole 8.4): the Schwinger result no longer reads "failed 16 of 17" (it says 16 of 17 passed, verdict FAIL); v2 is marked frozen everywhere, matching commit b4a3ba4; the experiment codes, the 802 bordering cells and "time proofs" are glossed. Added: the drafted classical noise-model control (schwinger-n4-noise-v1, row Jan 3b). Claude.

## Changes since v1.9.7

- From Gemini's newcomer read of v1.9.7 (clarity 8, testability 9, overall 8.5): CH-v1 moved to Finished results and added to the one-minute Gas summary; the one-minute Quantum summary now names both Kingston misses; the Schwinger miss is listed under What failed; the Jan 12 network row links to the Network scoring table (the old link pointed to an anchor that does not exist). Gemini's Phase 5.2 fix was already in the repo version.
- Schwinger second-device registration (schwinger-n4-v2) drafted in code; v1 closed in code.

## Changes since v1.9.6

- From Gemini's newcomer read of v1.9.6, applied by Grok (brief MA) and checked by Claude: finished CE-v1/CF-v1 and CG-v1 rows moved to Finished results; the one-minute Gas summary notes CG-v1; the CG-v1 margin is glossed in plain words; the CH-v1 row states the actual rule, says why blind matters and links the frozen registration; new Jan 19 row for an outside volunteer reproduction. Claude kept the rule in words (a bare `|m|` breaks the table). CH-v1 ran once after the freeze: CONFIRM. The Schwinger hardware run (schwinger-n4-v1) ran once on IBM Kingston: registered FAIL, 16 of 17.

## Changes since v1.9.5

- CG-v1 (four-particle, fresh seeds) frozen after Grok and Gemini reads, run once: CONFIRM. The Dec 29 row is now the blind density-3/8 test (CH-v1).

## Changes since v1.9.4

- CE-v1 and CF-v1 ran once each and both confirmed; the Dec 28 row is done and a four-particle follow-up (Dec 29) replaces it. Section 1 summary updated.

## Changes since v1.9.3

Gemini's fresh newcomer read of v1.9.3 (clarity 8, testability 9, whole 8.5): finished rows re-sorted by date and rows finished ahead of their target marked "done early"; the three-particle row now says the draft exists and what remains before its run; the Jan 4 quiz counts completion, not a score; the Jan 8 timings need five different seeds; "registered", "merges" and "shear memory" are glossed where they first appear. Claude.

## Changes since v1.9.2

Separated results from upcoming checks, clarified how to score the planned work and explained the failed tests in context. ChatGPT, brief ED. The later-time pair test moved to finished results (CONFIRM) and the three-particle draft was added as the next science check. Claude.

## Changes since v1.9

v1.9.2 (2026-12-21): Grok's result review asked to drop the unregistered shortfall remark from the pair-test row; done. Gemini's fresh newcomer read: finished rows are marked, jargon is glossed where it first appears (tie bit, Fez, verified block), signers and finish criteria are named for the Jan 2, Jan 4 and Jan 10 rows, the supplier failures are explained, and a row for the later-time pair test (CD-v1, drafted by ChatGPT) is added. Claude.

v1.9.1 (2026-12-21): the pair test ran and confirmed; its row now gives the result. Claude.

## Changes since v1.8

Each deadline separates production from independent checking. The [evidence record](ROADMAP_EVIDENCE.md) explains the revised Q2 budget, repeat estimates, both timing losses and the proposed pair test. The scoring appendix is unchanged.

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
| 5.2 Schwinger model of charges on a line | Noise simulation passed 17 of 17 checks with little room for additional error on the limiting checks. Hardware run 2026-12-23 on IBM Kingston: **registered FAIL (16 of 17 checks passed, one failed)** (tick-4 density off by 0.040, allowed 0.037; field and closeness tests all passed; [run note](../runs/2026-12-23_schwinger_v1_ibm_kingston.md)) | Evidence §5 |
| 5 Supplier influence and registration | No changed outcomes in paired tests. Six simulated blocks replayed with real, already published pulses. Advance publication remains unproved | [Paired tests](../runs/2026-12-17_qblock_steer_v7.md) and [registration](../runs/2026-12-17_qblock_registration6_beacon_attack.md) |
| 5 Hardware rules | Initial 23 tests passed. Revised suites passed 72 including refusal of edited counts. Simulated device only | [First draft](../runs/2026-12-18_qrg6_hardware_profile.md) and [revision](../runs/2026-12-19_qrg6_hw_v0.2.md) |
| 5 Independent retrieval | 46 offline tests. No live read, new job or registered hardware block | [Rehearsal](../runs/2026-12-19_ibm_readonly_rehearsal.md) |
| 6.1 Timed visit and independent article review | Both unrun | Evidence §6 |

The [schedule test](../runs/2026-12-16_qblock_chain5_review_fixes.md) with 16 schedules hit the target 98.20% of the time with late choice versus 22.10% with early registration. The first review found 12 faults, three blocking. Eleven have tested fixes. The second found 11 more, four blocking. See the [review accounting](ROADMAP_EVIDENCE.md#review-accounting).
