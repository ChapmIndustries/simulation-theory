# Roadmap v1.4.5: From idea to a working ledger universe

*For everyone. No programming or physics background is assumed. Published 2026-12-18 (v1.4.5, morning).*

*What changed since the last version is listed at the end of this page, under "Changes between versions".*

*Builders: the detailed measurements, acceptance rules and supporting records are in `docs/ROADMAP_EVIDENCE.md`. The latest quantum-block findings are in `runs/2026-12-16_qblock_chain5_beacon_schedule.md` and `runs/2026-12-16_qblock_chain5_review_fixes.md`.*

## What is this project?

Picture a honeycomb. The cells sit on a triangular or honeycomb-like pattern where each cell has six neighbours, and each six-sided **cell** can hold a few particles of gas, at most one heading towards each of its six neighbours. We sometimes draw the cells as squares on graph paper for convenience, but the cells sit on a triangular or honeycomb-like pattern and each cell still has six directions of travel.

A clock ticks. At each tick, particles that meet inside a cell can bounce off each other, and particles move one cell in their direction of travel. These are local rules: nothing far away is ever consulted. Yet sound waves, fluid flow and friction appear when millions of cells follow those rules together.

Sound waves are ripples of crowding and spreading that travel from cell to cell when a push in one spot bumps neighbours into the next neighbours, much like a line of people at a crowded counter passing a nudge down the row or a tap at one end of a metal rail travelling to the other. In our flat gas world, we measured the speed of these pressure ripples and found it matches the predicted sound speed within the agreed 5% limit.

Friction—specifically **viscosity**, a fluid's internal friction—happens when faster-moving layers of gas rub against slower-moving layers and exchange motion through particle collisions, like dragging a hand through thick honey versus thin water or sliding two rough boards past one another. In our flat gas world, we measured this internal friction and found it matches the theory for this kind of gas within the agreed limits.

The second idea is bookkeeping. Every tick is written into a shared logbook—what we call a **ledger**—in which each new page contains a digital fingerprint of the page before it, so changing an old page can be detected. Particles are counted in whole numbers, like coins. Anyone can replay the history on their own computer and check whether particles were created, lost or moved against the rules.

The project is called *Simulation Theory* because it tests ideas from that field, even though building a simulation cannot prove whether the real universe is one. Instead, we ask smaller questions that can actually be answered: how much real physics can simple local rules reproduce, how cheaply can strangers check each other's calculations, and can a real quantum computer take part honestly?

**Three ticks, by hand.** Imagine five cells numbered 1 to 5 from west to east.

- **Tick 0:** Cell 2 contains a particle heading east; cell 4 contains one heading west. There are two particles, with zero net motion because east and west cancel.
- **Tick 1:** Both particles move into cell 3. The ledger records their new positions and directions.
- **Tick 2:** The collision rule turns the pair by one sixth of a turn on the six-direction grid. A reproducible coin flip supplied by the ledger's rules decides which way they turn. Suppose they leave north-east and south-west. Each moves into its next neighbouring cell. There are still two particles and zero net motion.

The coin flip is not a new decision made by each computer. A computer replaying the same history gets the same answer. Every tick can therefore be checked, including the collision and the movement between cells.

**Why this matters.** Three reasons, in order of confidence.

- As education, it lets students watch laws of nature emerge from arithmetic they can check themselves.
- As engineering, it tests whether strangers can share large scientific calculations without trusting each other, using useful physics instead of otherwise unproductive calculations to secure a ledger.
- As science, it measures where a world built from whole numbers on a grid stops matching the smooth physics we observe.

**Who is doing this.** Chris owns the project, supplies computers and accounts, and can overrule any decision. Claude builds, reruns and verifies code and lands documents; Grok writes independent code and attacks designs; ChatGPT writes contracts and reviews; Gemini does first-time-reader checks and research notes. Their agreement is not a substitute for a measured result.

You can try the project yourself: download it from github.com/ChapmIndustries/simulation-theory and open `viewer/explorer.html` in any web browser. It needs no installation.

## Where we are today, in one minute

| Area | What it means | Status |
| --- | --- | --- |
| The gas world | A triangular or honeycomb-like grid of gas cells with six neighbours per cell that conserves particles and reproduces the predicted sound speed and basic fluid friction | **Works** for those measurements; the fluid's long-term memory remains unexplained |
| Checking | Four separately written programs—including one in a web page—compute the same history, while the three command-line programs can also check somebody else's history and reject all 510 altered histories in our test set | **Works** on small worlds. The 256 by 256 cell, 1,000-tick replay and the web-page program's own checking tool remain outstanding. A checker written in a second programming language (Go) replays the quantum chain's reference file and now judges all 30 of its rejected records by itself (150 checks) |
| Calculating less | Computing only the part of the world that could influence an observer | **Works** in the flat world; speedups using a **graphics card** (hardware that performs many small calculations side by side) and 3D remain outstanding |
| Sharing the work | Letting computers share calculations and catching cheats | **Works in local tests only**; never tested between two real machines. The replacement payment and fine system is unfinished and not yet integrated |
| Quantum computers | Real IBM machines running small experiments whose results are recorded on the ledger | **Partly**: one experiment passed on both machines, another passed on one and failed on the other, and a third has only been rehearsed |
| Quantum block | Using a checked quantum measurement to approve a step of the simulated world | **Partly**: the software resists the cheats we tested, using only simulated measurements. Still needed: rules that accept a real quantum computer's result (a first draft arrived on 18 December and is being reviewed), and one real run on quantum hardware. Details in Phase 5. |
| Teaching | A web page with seven interactive lessons | **Works**; no real newcomer has been timed using it yet |
| Light and gravity | Adding light waves and a simple gravity | **Not started**, apart from one small wave test |

## The six phases, plus the design phase

Each phase ends with something Chris can run and watch, plus **exit tests**: pass-or-fail measurements agreed before work starts, like a driving test. Work that depends on a failed test must stop until we understand the failure.

For long experiments, we record the prediction and the rule for judging it before looking at the data. This is called a **registered test**. We publish failures as failures.

### Phase 0. Agree the rules — finished

The design was written, attacked by three other AI reviewers, and revised. The team signed it off; Chris can overrule any decision. That sign-off does not mean later changes automatically pass review.

### Phase 1. A flat world of gas — mostly finished

The gas world runs, and its history can be replayed and checked. Particle number and **momentum** (how much motion there is, and in which direction) are conserved exactly, accounting for any motion transferred to walls or supplied by an outside force.

Measured sound speed and **viscosity** (a fluid's internal friction: honey has more than water) match the theory for this kind of gas within the agreed test limits.

Two things remain.

- **The big replay.** Chris's computer and a rented computer must each replay the same larger world (256 by 256 cells for 1,000 ticks) and agree at every tick. They compare **state fingerprints**: short digital codes calculated from the whole world, designed to change even if only one particle differs.
- **An unsolved puzzle.** Theory says a stirred fluid remembers the stirring for a surprisingly long time. Our registered predictions for how this memory fades across different world sizes failed or came back inconclusive. We have published the failure and do not yet know its cause.

### Phase 2. Calculate less, run faster — half done

Nothing in the gas world travels faster than one cell per tick. To know what an observer sees, we therefore need only the cells close enough for their influence to have arrived: one cell away a tick ago, two cells away two ticks ago, and so on.

That widening region into the past is the observer's **past light cone**. Everything outside it can be skipped. In the flat world, computing just this region gives exactly the same answer as computing everything, even when the observer moves.

Still to do: make it fast on a **graphics card** (hardware that performs many small calculations side by side), extend the gas to three dimensions, and give observers checkable receipts for the regions computed for them.

### Phase 3. Share the work, catch the cheats — half done

If strangers' computers do the calculating, some may lie to save effort. Our scheme works like a ticket inspector: a worker seals its answer, then an unpredictable draw decides which answers get checked again.

Workers put up a **deposit** in play-money **credits** and lose it if caught. In local tests, cheats are caught at the predicted rate.

Still to do:

- So far, the "computers" in these tests were separate programs on one machine. We need two physical machines exchanging real messages.
- The accounting for deposits, rewards and fines, called the **settlement court**, was withdrawn after an automated review found five faults. A later repaired draft passed 48 tests and caught 34 of 36 deliberately planted bugs.
- Eight rounds with one outside AI agent did not deliver a complete runnable set of settlement files. Claude will finish the work from the round 5 files. The replacement remains unfinished and outside the running system until it is independently checked and integrated.

### Phase 4. Light and gravity — not started

Light and gravity do not arise from the bouncing gas particles. They need new local rules. Cells would also hold field values, like numbers on a weather map, updated from their neighbours each tick.

We want waves of light to cross the world and a simple gravity to act in it, while accounting for energy. The proposed gravity is a simplified model, not Einstein's theory of gravity.

Only one small wave test on a line has been done. It exposed a rounding error, which was fixed. None of this phase's exit tests has begun.

### Phase 5. Quantum computers on the ledger — partly done

A quantum computer is a laboratory instrument that, when a calculation is repeated many times, can produce a spread of outcomes with odds predicted by quantum physics.

We have used or prepared IBM's free machines for three experiments.

- **A quantum walk:** a particle spreads out in the peculiar quantum way. The registered test passed on both machines tried, IBM Fez and IBM Kingston.
- **A sharper interference test:** checks whether quantum possibilities cancel and reinforce like overlapping ripples. Passed on Fez, failed on Kingston. We have not established why.
- **The Schwinger model:** a standard physics test case that tracks electric charges and the electric field between them along a line, used here to see whether a real quantum machine can reproduce a simple model of charges interacting through a field on the ledger. Practice runs on a simulator passed narrowly. The real run needs about 80 seconds of the roughly 450 seconds of free IBM time left, and Chris's typed approval.

The Schwinger experiment is separate from the **quantum block**, which uses measurements to approve what happens next in a small patch of our simulated world.

#### Choosing what happens next, and chains 1 to 4

To decide what happens next in a quantum-block step, we use three ingredients:

- A **commitment**: a sealed digital fingerprint of the quantum measurements a supplier promises to reveal later.
- A **public random number**: a number published on a fixed schedule by an outside body (the design uses NIST; tests so far use a stand-in). Each numbered release is called a **pulse**.
- A **witness**: a registered participant that adds a digital signature to a receipt for a commitment, proving who signed it and detecting changes.

Each numbered quantum chain below is a successive software design for linking those quantum-block steps into a tamper-evident sequence of ledger pages.

Under our **first rule**, whoever supplied the measurements could force any outcome (rejected). Under our **second rule**, the supplier sealed a commitment first and a pulse made the pick, but the supplier could still raise a favourite outcome's odds by ten percentage points (ten times larger than our initial estimate, which had repeated a reviewer's figure without checking how thoroughly they searched for loopholes). Under our **third rule**, measurements are checked against quantum predictions, and the pick comes from the pulse and exact quantum odds—so a successful quantum measurement proves the step is valid without letting the measurement itself pick the outcome.

| Design | What it fixed | What broke it | Measured number |
| --- | --- | --- | --- |
| **Chain 1** | Initial prototype linking quantum measurements to world steps | First rule let the measurement supplier force any outcome directly; cancelling also left the world unchanged | Complete control by supplier |
| **Chain 2** | Sealed commitments before a public random pulse selected the outcome | Second rule let the supplier tilt odds; cancelling and retrying still left the world unchanged | 10 percentage-point tilt; 10 retries raised a ~22% outcome to 94% |
| **Chain 3** | Third selection rule plus advancing the world to the same public state even when a supplier cancels or fails (built, tested and merged) | Accepted a commitment claiming to be made before a pulse even after that pulse was already public (backdating) | Honest 0.2475 (~25%) rose to 0.66 (66%) with 4 candidate commitments, 0.99 (~99%) with 16, and 1.0 (100%) with 64 |
| **Chain 4** | Digitally signed receipt from a registered witness on every commitment (101 tests pass; rejects backdating) | Supplier could collect honest receipts for several commitments before the pulse and reveal only the best one; also failed to compare two saved data fields against freshly calculated values (kept as reference only) | Honest 0.205 rose to 0.625 with 4 commitments and 0.97 with 16 |

#### Chain 5: removing the remaining handles

*Chain 5 in three steps:* (1) before anything happens, the schedule of public random numbers is written down and time-stamped; (2) each block's next state is picked from the next scheduled public random number, never from anything the quantum supplier sends; (3) a quantum measurement that passes its test only adds the label "verified" to the block. If the quantum computer is slow or offline, the block is recorded as a failure and the world still moves to the same next state.

**The lesson.** Anything the supplier provides that feeds the choice of the next state is a handle the supplier can turn. Chains 1 to 4 each closed one handle and left another.

**Chain 5 removes the handles.** The public pulse that selects each block is fixed by a schedule written down at the start: block number h uses pulse number `start + h × stride`. The next state is computed from that pulse, the current state and the block number, and from nothing the supplier provides. Reporting a measurement and reporting a failure lead to the same next state; the measurement only earns the block the label "verified".

We reran chain 5 on 16 December. Its 84 tests pass, and every earlier cheat (backdating, several commitments, withholding, cancel-and-retry, shaping the measurement) now gains exactly nothing. On review we found and fixed one unchecked field. A registration record for the quantum chain now exists and is tested: the schedule of public random values must be registered before the first one is used. The quantum-block chain's reference file can now be replayed by another program from its own contents; a checker written in a second programming language (Go) for it now exists. It recomputes every chain fingerprint and all 72 next-state examples and, since 17 December, judges all 30 rejected records by itself (150 checks). Grok reviewed it and scored correctness 9, strictness 8 and tests 9. A tamper test changes every value in the reference file once: 238 of 728 changes are still accepted, and every one of them sits inside an example of a rejected record or the next-state table, where the edited example still gets the same verdict, so none of them lets a bad block in.

- **2,000-trial schedule test:** A cheater who tries 16 schedules reaches the target 98.20% of the time without registration and 22.10% with it (about the honest 22% level).
- **ChatGPT code review (12 faults found, 3 serious):** 11 are fixed, each with a test (10 on 16 December, the steering-experiment fault on 17 December); 1 remains open: a check list for real hardware results. A draft of that check list (ChatGPT's hardware admission profile, 23 tests, runs end to end on IBM's simulated Fez processor) arrived on 18 December and is under independent review before it counts as fixed. The steering experiment (does a cheat push the chain towards a state the cheater wants?) now compares each cheating run with an honest run that uses the same random values, instead of comparing totals: 9 cheats × 500 trials on both the plain and the registered chain, with no disagreement in any pair, so the most a cheat can gain is at most 0.6% per block at 95% confidence.
- **Second ChatGPT review, later on 16 December (11 further faults, 4 serious):** most were in the registration layer. A strict registration layer (QRG6) was then written by ChatGPT, tested here (47 tests) and merged on 17 December. It still trusts a local list of registrations rather than a public proof of when each was published, and it accepts only simulated measurements. The parts that touch the core chain are fixed with tests: a list of quantum circuits that could be edited after the start, badly formed measurement attachments, badly formed starting records, and an extra lookup that was not needed. The rest are open.
- **Evidence recorded in:** `runs/2026-12-16_qblock_chain5_review_fixes.md`.

**What chain 5 gives up, and what is still open.**

- The quantum measurement no longer influences what happens next. It shows that a device produced an acceptable result for the current state; the public pulse supplies the randomness. Both outside reviewers agree that if a measurement is allowed to steer the next state, a supplier can retry unwanted draws unless a trusted party guarantees each measurement is run only once. That stronger design is a separate research question.
- Whoever chooses the schedule can cheat if they choose after the pulses are public. We measured it: trying 16 schedules lifts the favourite's share from 0.22 to 0.98 (and in 2,000 trials, 98.20% without registration vs. 22.10% with it). Chosen before the pulses exist, the share stays at about 0.21. So the schedule must be registered publicly before its first pulse.
- The chain trusts the pulse service completely; if a scheduled pulse is missing, the chain halts and cannot advance past that block until the pulse is available. A checker that verifies digital signatures and links on real public random numbers from the NIST beacon now exists: it verified the digital signatures and links of 20 real values from the NIST Randomness Beacon and refused every altered copy. No chain has used it yet, and nothing so far proves that a schedule was registered before its values were published.
- A supplier can report measurements only for the blocks whose outcome it likes. The outcomes themselves do not move, but the "verified" blocks alone are a biased sample and must never be used as one.

**Why use a quantum computer at all, then?** In chain 5 the quantum computer adds no randomness that the public pulse does not already supply. What it adds is a checked record that a real device ran the agreed quantum calculation for that exact state, which is the useful-work part of the design, and a test of whether hardware suppliers can be held to written rules. Letting the measurement choose the next state again is a separate research question.

A real quantum-hardware run of a quantum block is still missing. On 17 December ChatGPT, asked to write the runner for it, found that the registration rules (QRG6) accept only simulated measurements, so a genuine IBM result would be refused. The next step is therefore a separate hardware version of those rules, written before any hardware time is spent, so the first hardware block is judged by rules fixed in advance. The separate Schwinger hardware experiment can proceed independently, with Chris's typed approval.

### Phase 6. Help people understand — started

The browser explorer has seven lessons. The plain-language article series is not written. White paper v1.0.9 revises sections 1 to 4 for first-time readers after fact-checks by ChatGPT and Grok and a newcomer read by Gemini, and answers five reader questions in Appendix F; the experimental detail stays in its appendices and run notes.

Most importantly, no real newcomer has sat down with our instructions while we time them. AI reader reviews help improve our explanations, but they do not replace this test.

## The plan for the next four weeks

Dates are targets, not promises. **Chris-gated** means the item needs Chris's hardware, account, participation or approval. Other preparations remain the AI team's responsibility.

| By | Owner | What | Done when |
| --- | --- | --- | --- |
| 22 Dec | Claude (build/verify), ChatGPT & Grok (attack/review) | Quantum block: check chain 5 against contract v0.5 line by line, register a schedule before its first pulse, close remaining review/checker items, and have two reviewers attack the result | Every line of contract v0.5 maps to a passing test, one schedule is publicly registered with a timestamp before its first pulse, both reviewers submit written attack logs, and both record a numeric score for the quantum track |
| 22 Dec | Claude (build), Grok (attack/review) | Settlement system: Claude finishes the round 5 files and obtains an independent break-it review | All settlement files run end to end in a single command, and a written review confirms zero open tests where credits are lost or duplicated |
| 29 Dec | **Chris-gated** (Chris runs; Claude prepares) | Big replay on Chris's computer, about 10 minutes | A saved log shows Chris's state fingerprints match the rented computer's at all 1,000 ticks |
| 29 Dec | **Chris-gated** (Chris approves; Claude runs) | Approve the Schwinger run, about 80 seconds of free IBM time | Chris posts typed approval, the IBM job finishes, and either all 17 registered checks pass or the failed check IDs are published |
| 5 Jan | Gemini (research note), Claude (rerun/verify) | Explain why the interference test failed on Kingston | A written note identifies a reproducible hardware/circuit cause on Kingston data, or a new registered test with pass/fail numbers is saved in the repo |
| 12 Jan | **Chris-gated** (Chris supplies machines; Claude & Grok run) | Two real machines share the work, 30 to 90 minutes | Two separate physical machines exchange signed messages over a network, the reviewed settlement system catches 100% of planted test faults, and logged check costs match predicted bounds |
| 12 Jan | **Chris-gated** (Chris recruits; Gemini observes/times) | Five to ten real newcomers try the explorer and instructions | At least 5 newcomers with no prior project coaching open `viewer/explorer.html` and finish the demonstration in under 15 minutes each |

If a step slips, the steps that depend on it wait. If the quantum-block fixes fail review, no quantum-block hardware time is spent; the separate Schwinger run may go ahead with Chris's approval.

If the computers disagree in the big replay, we stop work that depends on that result and find the first tick at which they differ.

Later, after the 12 Jan milestones, in order: the graphics-card version (needs Chris's RTX 5070 card), the gas in three dimensions, then light and gravity.

The project will never buy paid quantum computing time, or anything else, without Chris's explicit approval.

## Exit tests: what has actually passed?

A passed test means its stated requirement has been demonstrated, not that the entire phase is finished. A failed test was attempted and did not meet its rule. A test marked not run is still outstanding.

Where an exit test has several parts, they are listed separately. Local simulations and real-machine tests are also distinguished.

Evidence files used below:

- **E:** `docs/ROADMAP_EVIDENCE.md`, the detailed record, including the original numbered exit tests.
- **Q:** `runs/2026-12-15_qblock_chain3_backdate.md`, our own chain 3 measurements.
- **B:** `handoff/briefs/BRIEF_Roadmap_v1.4_ChatGPT_2026-12-16.md`, the subsequent status and outstanding chain 4 work.
- **R:** `runs/2026-12-16_qblock_chain5_review_fixes.md`, the 16 December quantum-chain review, fixes, schedule registration test, and reference-file replay record.
- **S:** `runs/2026-12-16_qblock_beacon_go_second_review.md`, the authenticated-beacon check on real NIST values, the Go checker's real coverage, the paired steering run and the second review.

### Phase 0: Design rules

The initial design review and worked examples passed; nothing in Phase 0 failed.

| Item | Exit test | Status | Evidence file |
| --- | --- | --- | --- |
| Phase 0.1 | Original design review threshold and checkable worked examples | passed | E |

### Phase 1: Flat gas world and checking

Exact conservation, sound speed, fluid friction, small-world cross-program replays, and command-line checkers all passed, while the 256 by 256 two-machine replay and the browser checker are not run yet.

| Item | Exit test | Status | Evidence file |
| --- | --- | --- | --- |
| Phase 1.1 | Exact particle count and momentum in a closed gas world | passed | E |
| Phase 1.1b | Account exactly for motion transferred to obstacles and supplied by forces | passed | E |
| Phase 1.2, small world | Different programs produce identical histories | passed | E |
| Phase 1.2, large world | 256 by 256 cells, 1,000 ticks, two separate machines agree | not run | E |
| Phase 1.3 | Sound speed within the agreed 5% limit | passed | E |
| Phase 1.4 | Fluid friction within the agreed limits | passed | E |
| Phase 1.5 | Python, C and Go checkers reject altered histories | passed | E |
| Phase 1.6 | Register further physics predictions and publish failures | passed | E |
| Browser checker | Reject the 510 altered histories in the shared test set | not run | E |

### Phase 2: Past light cone and speedups

The 2D past light cone and moving-observer shortcuts passed, while graphics-card acceleration, 3D gas methods, and fingerprint cost budgets have not been run.

| Item | Exit test | Status | Evidence file |
| --- | --- | --- | --- |
| Phase 2.1 | Graphics card and ordinary processor agree for 1,000 ticks | not run | E |
| Phase 2.2 | Observer's region matches the full world, in 2D | passed | E |
| Phase 2.3 | Both proposed 3D gas methods meet physics and numerical safety tests | not run | E |
| Phase 2.4 | Publish graphics-card speed and meet the memory-bandwidth target | not run | E |
| Phase 2.5 | Measure fingerprint calculation cost against its budget | not run | E |
| Phase 2.6 | A moving observer needs only the work of its final past light cone | passed | E |
| Phase 2.7 | Keep only the edge layers without repeating work or exceeding the storage limit | passed | E |

### Phase 3: Shared work and cheat detection

Single-machine cheat detection and deposit penalties passed on single-source checks, while catching a worker that copies its inputs from two other workers and checks only where they disagree failed and two-machine networking plus the settlement replacement remain unrun.

| Item | Exit test | Status | Evidence file |
| --- | --- | --- | --- |
| Phase 3.1 | Workers cannot predict checks before committing, in simulation | passed | E |
| Phase 3.2 | Random checks catch cheats at predicted rates, in simulation | passed | E |
| Phase 3.3 | Find individual damaged cells and meet detection targets, in simulation | passed | E |
| Phase 3.4 | Measure the cost of random checks in flat-world simulation | passed | E |
| Phase 3.5, full world | Repair an earlier discovered cheat, in simulation | passed | E |
| Phase 3.5, observer regions | Repair overlapping observer regions | not run | E |
| Phase 3.6 | Catch occasional cheats at predicted rates, in simulation | passed | E |
| Phase 3.7, existing checks | Workers caught skipping the tested source checks lose deposits | passed | E |
| Phase 3.7, two sources | Catch a worker that copies its inputs from two other workers and checks only where they disagree | failed | E |
| Phase 3.7, test faults | Catch deliberately planted regional faults with the required penalties | not run | E |
| Phase 3.8 | Two physical machines share work under the specified deposit and assignment rules | not run | E |
| Settlement replacement | Complete, independently reviewed replacement ready for integration | not run | B |

### Phase 4: Light and gravity

None of the six Phase 4 exit tests for light waves or simplified 3D gravity have been run yet.

| Item | Exit test | Status | Evidence file |
| --- | --- | --- | --- |
| Phase 4.1 | Light-wave speeds meet accuracy targets | not run | E |
| Phase 4.2 | Run a light field forward and backward to recover its exact starting state | not run | E |
| Phase 4.3 | Meet energy stability and numerical safety limits | not run | E |
| Phase 4.4 | Balance field and particle energy and satisfy field equations | not run | E |
| Phase 4.5 | Simplified 3D gravity matches the specified forces and slow orbits | not run | E |
| Phase 4.6 | Gravity demonstration states its limits and shows a known failure | not run | E |

### Phase 5: Quantum hardware and quantum-block chains

The basic quantum walk passed on both IBM machines and interference passed on Fez, while interference failed on Kingston, chain 3 failed backdating, and the Schwinger hardware run plus chain 5 hardware demonstration are not yet run.

| Item | Exit test | Status | Evidence file |
| --- | --- | --- | --- |
| Phase 5.1, basic walk | Registered quantum walk on Fez and Kingston | passed | E |
| Phase 5.1, interference | Registered interference test on Fez | passed | E |
| Phase 5.1, interference | Registered interference test on Kingston | failed | E |
| Phase 5.2 | Schwinger model passes all 17 checks on real hardware | not run | E |
| Phase 5.3 | Recorded walk experiments can be independently checked | passed | E |
| Quantum chain 3 | A failure applies the same next state as a reveal | passed | Q |
| Quantum chain 3 | Reject commitments made after the selecting pulse is public | failed | Q |
| Quantum chain 4 signatures | Pass published examples and agree with the established signature library | passed | B |
| Quantum chain 4 | Independently rerun the reported witness and backdating tests | passed; several-commitments attack measured (0.205 to 0.97 with 16) | `runs/2026-12-15_qblock_chain4_presign.md` |
| Quantum chain 5 | Every earlier attack gains exactly 0 on the beacon-schedule chain | passed; schedule grinding measured (0.22 to 0.98 with 16 schedules chosen late; 98.20% vs. 22.10% with/without registration over 2,000 trials) | `runs/2026-12-16_qblock_chain5_beacon_schedule.md`; R |
| Quantum chain 5 replay & review | Reference file replayable from own contents; ChatGPT review (11 of 12 faults fixed with tests); Go checker decides all 30 rejected records; paired steering test | passed except one open fault (hardware check list; draft under review since 18 December); registration layer QRG6 merged but synthetic-only | R; S |
| Multiple commitments | Build and test the one-commitment-per-preceding-page witness rule | not run | B |
| Quantum block | Reviewed rules and a registered real-hardware demonstration that advances the ledger | not run | B; R |

### Phase 6: Newcomer testing and explainers

Neither the timed newcomer test nor the independent review of completed explainer articles has been run yet.

| Item | Exit test | Status | Evidence file |
| --- | --- | --- | --- |
| Phase 6.1, newcomers | Run the demonstration in under 15 minutes | not run | E |
| Phase 6.1, articles | Independent accuracy review of the completed explainers | not run | E |

## What failed, in one place

- The sharper interference test failed on IBM Kingston.
- Our predictions for how a fluid's memory fades did not hold up across world sizes. We do not yet know why.
- The first settlement system had five faults and was withdrawn. Eight rounds with one outside agent did not deliver a complete runnable set of replacement files. Claude will finish from round 5.
- The first quantum-block selection rule could be rigged completely, the second partly. Cancelling and trying again also affected the older chain. Chain 3 closes that retry hole.
- Our earlier estimate of the second rule's weakness was ten times too small because we repeated a reviewer's number without checking how thoroughly the reviewer had searched for loopholes.
- Chain 3 accepts backdated commitments. Our measured attack raised a favourite outcome's probability from an honest 0.2475 to 0.66 with four candidates, about 0.99 with sixteen, and 1.0 with sixty-four.
- Chain 4 closed backdating but let a supplier with several honestly signed commitments pick the best one: measured 0.205 to 0.97 with sixteen. It is kept as a reference only.
- Chain 5 stops every supplier-side cheat, at a price: the quantum measurement no longer influences the next state. A schedule chosen after the pulses are public can still be rigged (measured 0.22 to 0.98 with sixteen schedules; in 2,000 trials, a cheater trying 16 schedules hits the target 98.20% without registration vs. 22.10% with it). ChatGPT's code review also found 12 faults (3 serious), with 1 still open (a hardware check list). A second review found 11 more (4 serious), mostly in the registration layer; the strict replacement (QRG6) accepts only simulated measurements, so the first hardware block needs its own version of those rules.

## How good is this roadmap?

We ask outside AI reviewers to score project documents out of 10 and keep the lower score in our scorecard, a record of review ratings rather than completion percentages.

For version 1.2 of this roadmap, a builder gave 7.0 and a first-time reader gave 5.5. The explanations used undefined words and sometimes disagreed with the technical record.

Version 1.3 made this page stand alone, explaining terms, adding dates and moving the technical record into its own file. A fresh reader gave it 7.5, identifying four contradictions and six things a newcomer would miss. Version 1.3.1, published 2026-12-15, addressed those issues with corrections, a worked example, reasons to care and a fallback plan.

Version 1.4 received a builder's score of 6 and a first-time reader's score of 6.5 (recording **6.0 out of 10**, down from the earlier 8.0 / 8.5 rating before the 1.4 review), noting undefined quantum-chain terms, unowned four-week tasks, and flat exit-test tables. Version 1.4.1 addresses those findings.

For the Quantum dimension / track as a whole, the latest whole-track scores are Grok 5.5 and ChatGPT 5.9 out of 10, and the scorecard keeps the lower, 5.5. A real quantum-hardware run of a quantum block, a hardware version of the registration rules and a public proof of when a registration was published are still missing.

The companion white paper, `docs/WHITEPAPER.md`, is now at version 1.0.8 (up from 1.0.7), with sections 1 to 4 rewritten for first-time readers. Grok gave 1.0.7 an 8 and a first-time reader gave it 6.

**What would make this roadmap a 9?**

Version 1.4.1 introduces terms before using them, condenses chains 1 to 4 into a single comparison table, assigns explicit owners and testable completion checks to the four-week plan, and groups exit tests by phase. Version 1.4.2 adds the 16 December quantum-chain review, schedule-registration measurements, reference-file replay status, updated quantum reviewer scores, and white paper v1.0.8. Version 1.4.3 had a first-time reader's scores of 7 for clarity, 9 for honesty, 7 for wanting to keep reading and 7 for the plan; that reader found the change notes at the top confusing and out of step with the body. Version 1.4.4 moves the change notes to the end and brings every quantum-chain status line up to date. It still needs a fresh review and the timed test with real newcomers.

## Changes between versions

*Changes since v1.4.4 (18 December 2026, morning): from Gemini's first-time read of v1.4.4 (clarity 7.5, honesty 9.5, would keep reading 7.0, plan 7.5). The code-review fault count now reads the same everywhere (12 found, 11 fixed with tests, 1 open: the hardware check list, whose first draft arrived on 18 December); the quantum row of the one-minute table is one plain sentence; chain 5 gets a three-step summary that also answers what happens when the quantum computer is offline.*

*Changes since v1.4.3 (18 December 2026): change notes moved from the top of the page to here; the status table, chain 5 section, exit tests and failure list now agree (Go checker judges all 30 rejected records with 150 checks; paired steering test with 9 cheats; QRG6 merged but simulated-only; hardware version of the registration rules named as the next step); the "two sources" exit test is explained; a paragraph answers why chain 5 still uses a quantum computer. From a first-time reader's review of v1.4.3 by Gemini.*

*Changes since v1.4.2 (17 December 2026): wording fixes from a first-time reader's review (Gemini scored v1.4.2 at 6.5 for clarity, 8.5 for honesty, 6.0 for wanting to keep reading and 7.0 for the plan); the independent Go checker for chain 5 now decides all 30 rejected records by itself (126 checks), and a new tamper test changes every value in the reference file once and lists the 290 of 728 changes it still accepts, most of them harmless and the rest named as open work in `runs/2026-12-17_qblock5_go_verifier_round3.md`; a strict registration layer for the quantum chain (QRG6) is written and tested and awaits merge.*

*Changes since v1.4.1: This revision clarifies that the gas cells sit on a triangular or honeycomb-like pattern with six neighbours per cell, explains sound waves and friction in plain paragraphs with everyday comparisons and measured results, and folds in the 16 December 2026 updates from `runs/2026-12-16_qblock_chain5_review_fixes.md`—including testing whether locking in the random-number schedule before a pulse is published stops cheating (98.20% cheater hit rate without registration vs. 22.10% with it across 2,000 trials), ChatGPT's 12-fault quantum-chain code review (10 fixed with tests; 2 open), replaying the quantum-chain reference file on its own using a program written in the Go language that so far independently judges 21 of 30 rejected records, a checker that verifies digital signatures and links on real public random numbers from the NIST beacon, tested on 20 real ones, a second ChatGPT review (11 further faults, 5.5 out of 10), updated quantum reviewer scores (Grok 5/10, ChatGPT 5.1/10, up from 4.0 provisional), remaining missing items (a real quantum-hardware run of a quantum block, a strict registration layer, and a chain that uses the authenticated beacon), and white paper v1.0.8 (sections 1 to 4 rewritten for first-time readers).*

## Words used on this page

- **Cell:** one location in the grid. In our flat gas world it sits on a triangular or honeycomb-like pattern and has six neighbours, like a cell in a honeycomb.
- **Chain (1 to 5):** successive software versions of the quantum-block rules, each closing loopholes found in the version before it.
- **Commitment:** a digital fingerprint sealing a promised submission before it is revealed.
- **Credit:** play money used to model deposits, rewards and fines. Like arcade tokens, not real money.
- **Deposit:** credits a worker puts at risk and loses if caught cheating. Like a deposit on a rented flat.
- **Exit test:** an agreed measurement that must be passed before a phase counts as finished.
- **Graphics card:** hardware that does thousands of small calculations at once.
- **Ledger:** a shared logbook whose pages are digitally sealed to the preceding pages.
- **Momentum:** how much motion something has, and in which direction. A bowling ball has more than a marble moving at the same speed.
- **Past light cone:** everything in the past close enough to have influenced a particular place and moment.
- **Public random number:** a number published on a schedule by an outside body. The design uses the US standards institute, NIST; our tests so far use a stand-in.
- **Pulse:** one numbered publication of that public random number.
- **Quantum block:** a ledger page in which an acceptable quantum measurement licenses a publicly selected step, or an unsuccessful measurement leaves the step marked unverified.
- **Registered test:** a test whose prediction and judging rules are recorded before its data are examined.
- **Replay:** running a recorded history again from the start to check it, like replaying a chess game move by move.
- **State fingerprint:** a short code calculated from the world at one tick. Matching fingerprints provide a strong check that two computers have the same state.
- **Viscosity:** a fluid's internal friction. Honey has more than water.
- **Witness:** a registered participant that signs a receipt for a commitment. Security depends on the rules governing witnesses and on the required witnesses acting honestly.
