# Ledger Universe: building a universe one rule at a time

An educational physics simulator in which space is represented by accounts, matter by balances, and the passage of time by changes that another computer can verify.

Code, experiments and interactive explorer: [ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory)

**White paper v1.0.56** · 2026-12-30 · [Roadmap v1.9.42](ROADMAP.md) · [Changes since v1.0.55](#changes-since-last-version) · [Experiment index](#experiment-index)

## Changes since last version

**How long should we watch a collision before naming its products?** Under TRANSFER, 245 encounters between H and HO₂ reached the original deadline without a decision. A [longer replay with a wider list of products](#what-changed-when-we-watched-longer) found water and a free oxygen atom in 165 of those encounters. Some water formed within the original time limit, but the original test only looked for two other products.

- **[RM-19 · FAIL](#did-coupling-change-the-product-split).** COUPLED passed both rate checks. It produced two OH groups in 78 cases and H₂ + O₂ in 71, short of the required two to one. We retain TRANSFER as the control.
- **[RM-20 · PASS on the point estimate](#how-often-did-oh-make-water).** For OH + HO₂, the new rate moved closer to the reference. Both rules passed. The argon study left the pressure trend open. [YB on Drive](https://drive.google.com/file/d/1mUVfHj9EAQT7l7WhA2PZdtwIws-z04FF/view?usp=drivesdk) supplies the result while [ZA](https://github.com/ChapmIndustries/simulation-theory/blob/e540394/handoff/briefs/BRIEF_ZA_RebaseYB_HO2OH_ChatGPT_2026-12-30c.md) ports the code.
- **[YC · matched molecular starts](#what-if-both-programs-start-together).** Terminal status and product mask matched in 456/456 cases. A [separate clean-room calculation](#which-way-did-the-phase-turn) reproduced the single-qubit demonstration offline. Hardware remains on hold.
- **[Tests and independent reviews](#what-did-ur-and-us-find).** YD caught all four changes missed by UP. Seven other changes survived Grok’s UR tests. Gemini US prioritizes separate temperature checks for hydrogen and oxygen. The [classical-only gap](#classical-only-gap) limits how we interpret hydrogen transfer.

[Appendix D](#changes-in-v1056) identifies the changes against [57b2411](https://github.com/ChapmIndustries/simulation-theory/tree/57b241126e53f1f7e0f75f55c16b1c4213eb9d1b). Project ratings remain **9.0/10 for science** and **8.5/10 for engineering**.

> **The idea in one minute**
>
> Imagine dropping a pebble into a pond and asking a friend to check how the ripples spread. How much of the pond would your friend need to follow to check what happens at the far bank?
>
> Ledger Universe gives each place in a simulated world an account. Its balance records what is there. At each tick, particles move between neighbours and collide according to shared rules. Another computer can replay those changes and compare the results.
>
> In the gas, a disturbance can travel only one cell per tick. Start at the bank and work backwards. You can leave out every place too far away to have mattered in time.
>
> On our two-dimensional grid, we computed only the region that could affect the observation. At the chosen place and time, the particles and their directions matched the full-grid calculation exactly. We also tested how closely the fluid follows theory. Some predictions failed. A faithful record lets us investigate why, without assuming our own universe runs this way.
>
> Now let two sheets of opposite charge move towards each other. They stop. Where did the energy in the electric field go? In the first model we can count it as heat. Give an electron fluid momentum and it can swing past the balance point, then swing back. Now shake one column of that fluid at a steady rate. In a [thin plasma](#contract-3-lattice-electromagnetism) the signal reaches the far side of a ring. Make the plasma four times as dense and the signal fades within a few cells. How far can we predict it will go?

**How to read this**

Start with Section 1 for the one-page overview and status labels. Look for the difference between software checks, predictions and first measurements.

- **Continuous integration (CI)** runs automated software checks on pull requests and updates to the main branch.
- **Registered** or **preregistered**, without the qualifier *local*, means we committed the prediction and the decision rule to the repository before collecting data. We report the result and its uncertainty whether the test passes or fails. The number after ± tells you how far the uncertainty range extends on either side of an estimate. Ranges are not all of one kind (some are 95% intervals, some one standard error), so each experiment’s public **run note** says which kind it is and how to interpret it.
- **Local pre-run predictions** have a weaker timing record. The authors wrote down their predictions and hashed them before the reported runs. A hash identifies the text. It cannot establish when someone wrote it. The field, walk and [lesson 8](../runs/2026-12-25_explorer_lesson8.md#what-was-fixed-in-advance) studies identify these as local registrations without external timestamps. The reversal, walk-charge, viewer and independent two-way checks have the same timing limitation. So do the [recoil](../runs/2026-12-26_recoiling_walker.md#provenance), [dilute-limit](../runs/2026-12-26_walk_plasma2.md#reproduction-and-provenance), [coupled chain](../runs/2026-12-26_coupled_ledger.md#predictions-and-measurements) and [lesson 9](../runs/2026-12-26_explorer_lesson9.md#reproduction-and-provenance) reports. The [PR 114](#reproducing-the-pr-114-results), [PR 115](#reproducing-the-pr-115-results), [PR 116](#reproducing-the-pr-116-results) and [PR 117](#reproducing-the-pr-117-results) records also use local registrations. The [sparse timing plan](../runs/2026-12-25_coupled_cone.md#order-and-provenance) came after the dense result and before the sparse runs.
- **Exploratory** measurements show what happened under the stated conditions. They can suggest a new test. They cannot count as a successful prediction made in advance.

Sections 2 to 8 explain the design. Section 4 opens with a quick glossary. Section 9 discusses novelty, limitations and what we can infer about our universe. Section 9.5 summarizes the measurable questions. Sections 10 and 11 list the open questions. A longer glossary follows. Appendices A and B trace the two longest experimental programs. Appendix D lists changes by version.

---

## 1. The idea in one page

What would happen if we built a simulated universe using some of the ideas behind a blockchain?

A blockchain is a record book in which entries are linked using cryptographic fingerprints. Those fingerprints make unauthorized changes detectable.

Our project, Ledger Universe, uses a similar idea to make a small simulated world whose physical rules, calculations, and history can be examined.

The starting observation is simple: in our universe, information does not travel instantaneously. Distant events cannot immediately affect one another.

Chris's starting observation was that our universe behaves locally in this sense. A computer simulation can reproduce this kind of locality by letting each part of its world interact only with nearby parts (Zuse 1969).

Ledger Universe explores what happens when we combine that local physics with a verifiable computational record.

The record lets us follow [one oxygen atom](#atoms-and-molecules) as it finds a second hydrogen and later loses a partner. A second program can check every recorded step. To test whether the rules describe real chemistry, we can also ask [how often the same kind of collision makes water](#how-close-were-the-collision-rates).

**This project does not claim that our universe is a computer simulation.**

### How to read this paper

You do not need programming or advanced physics to understand the main ideas.

A few terms are useful:

- **Cell:** One location in the simulated world.
- **Account:** The record of what exists at that location.
- **Balance:** A numerical quantity stored in an account.
- **Tick:** One step of simulated time.
- **Block:** A recorded step or collection of verified claims about the simulation.
- **Seed:** A starting value that reproducibly determines an initial state.
- **Hash:** A cryptographic fingerprint of data.
- **Contract:** A rule governing how the simulated state may change.
- **Past light cone:** The collection of earlier places and times that could influence a particular event.

Throughout the paper, we distinguish five statuses:

**Demonstrated:** Tested in the specified environment.

**Registered failure:** A prediction and its test were fixed in advance, and the result did not satisfy the prediction.

**Simulation-only:** Tested in software or a modeled environment, not demonstrated in the corresponding real-world deployment.

**Frozen:** The experimental procedure is fixed, but its result is pending.

**Open:** Not yet established or implemented.

A proposed possibility that has not been demonstrated is labeled **[Speculative]**.

### How the simulated universe works

**Space consists of accounts.**

Imagine a regular grid. Each cell has an address and contains information about the matter at that location.

These are not cryptocurrency wallets owned by people. They are records controlled by the simulation's rules.

**Matter consists of balances.**

In the implemented fluid model, each cell records whether particles are present in particular directions of motion (Frisch et al. 1986, Wolfram 1986).

The records use whole numbers. This avoids replay disagreements from floating-point rounding, which happens when a computer stores a nearby number in place of one it cannot represent exactly.

**Physical laws are local rules.**

Particles move between neighboring cells and collide according to specified rules (Frisch et al. 1986, Wolfram 1986).

These rules determine what changes from one tick to the next.

**Time advances in steps.**

The simplest simulation updates a finite grid one tick at a time.

A cryptographic fingerprint commits to the calculated state, allowing another implementation to check the result.

A second approach computes only the region needed to answer a particular question.

**Information has a computational speed limit.**

If an update depends only on neighboring cells, an event cannot influence arbitrarily distant locations in one tick.

This produces a past light cone: the set of earlier locations that could affect an observation.

The maximum propagation distance permitted by the grid is not the same as the measured speed of a simulated sound wave.

**The world can be computed on demand.**

A reproducible seed defines the starting conditions.

Instead of updating every cell in an enormous world, a renderer can work backward from a requested observation and calculate the earlier cells that could have influenced it.

This can reduce work, but it does not make arbitrary long-duration calculations free.

**Computing physics can become useful work.** Gridcoin rewards volunteer computing (Gridcoin n.d.). HEPchain proposes using particle physics simulations for mining (Hoffmann and Kebschull 2023).

In the proposed distributed system, workers calculate parts of the simulation.

Other participants can audit selected calculations (Anderson 2020, Sarmenta 2001), and an economic system can reward valid work or penalize detectable dishonesty.

The project has tested these mechanisms in simulations and between separate programs running on one computer.

An independently deployed, adversarial, multi-machine network has not been demonstrated.

**Quantum processors may eventually contribute.**

Quantum computers can execute certain physical models, and their measurement distributions can be compared with theoretical predictions (Martinez et al. 2016, Farrell et al. 2024a, 2024b).

The project has performed small experiments on real IBM quantum hardware.

A **quantum block** links a simulation step to a record of a quantum calculation. The quantum-block chain joins these records in order. Chain tests used simulated counts of measurement outcomes. No quantum computational advantage has been demonstrated.

### What has been built?

We built a **lattice gas**, a fluid simulator that counts particles on a grid using whole numbers (Frisch et al. 1986, Wolfram 1986). We can replay its ledger records and cross-check independently written programs. We ran fluid experiments, added rules that push the fluid at individual cells (**local forcing**) and built an interactive web page to explore the results.

**A wider question.** On 2026-12-24 the [project changed direction](https://github.com/ChapmIndustries/simulation-theory/blob/5d4ead605b59757f9e5eed15f58d53f4ec2d726e/handoff/briefs/BRIEF_TD_Docs_v1.9.12_WP1.0.26_ChatGPT_2026-12-25.md). The six-direction gas model (FHP-I) now takes a small share of the research effort. We keep the gas as a benchmark while testing new laws on the same ledger.

In [lattice electromagnetism (EM)](#contract-3-lattice-electromagnetism), charges move across a square grid. We first checked the v0.1 drift rule. An independent program matched every state fingerprint across 20 runs of 100 ticks each. Two additional cases exposed errors even though both programs still counted every charge correctly. Both examples now agree. Both programs also reject an attempt to step beyond the last allowed tick.

In the [plasma model](#how-fast-do-the-electrons-swing-back), cutting the density to a quarter nearly doubled the time for one oscillation. We used that same restoring force to predict how rapidly a light signal would fade in a denser plasma. The predicted distance for the field amplitude to fall to about 37% was **1.62452625 cells**. We [measured **1.62452628**](../runs/2026-12-25_light_in_plasma.md). A [magnetic field](../runs/2026-12-25_magnetized_plasma.md) could also turn the electrons without doing work on them. Reversing the field reversed the turn. In a [separate experiment](#what-changes-when-ions-can-move), freeing the heavier positive charges made the whole plasma oscillate faster.

In the [first combined test](#can-a-walker-detect-flux-inside-a-loop), a walker took two routes around a fixed patch of magnetic flux. Changing the flux changed the odds at the exits. In the [second test](../runs/2026-12-25_coupled_block.md) the field changed while the walker moved. Reading a link one tick late sent all the weight to an exit that should have received half. In both tests the walker could feel the field but left it unchanged. A [separately written program](../runs/2026-12-25_coupled_differential.md) reproduced the second test at every tick.

In [combined test 3](#combined-test-3-can-the-walker-change-its-own-odds), the walker changed the electric field as it crossed a link. On the return trip that change reversed which exit was more likely. The chance of reaching the east detector fell from **9/50 to 1/50**. The north detector gained exactly what the east detector lost. Try the switch in [lesson 9](../runs/2026-12-26_explorer_lesson9.md#what-changed-the-odds). These are probabilities calculated in software. A [one-qubit rehearsal](#can-one-qubit-reproduce-the-detector-switch) tested the first walk’s detector switch on three simulated devices. Two passed all three cases. One missed both flux targets. The [subsequent Fez record](#what-did-the-fez-record-show) passed all three. Its files let us check the scores independently. They leave the provider history open.

When one of two opposite charges [turned around](../runs/2026-12-25_closed_system.md), energy crossed a line that neither charge reached. Then we let the object that turned it [move under the push](../runs/2026-12-26_recoiling_walker.md). A light object caught the other charge and changed the field again. A heavy one stayed within its cell. A [second program](../runs/2026-12-26_recoiling_walker_cleanroom.md) followed both cases and found the same motion. Try [the shorter example in lesson 10](../runs/2026-12-26_explorer_lesson10.md#try-it-offline).

Can the charge in a walk create the field that pulls it back? [The first two attempts](#how-a-walk-makes-its-own-electric-field-oscillate) showed why a repeating signal could fool us. With finer steps for charge and phase, [XB-3](#what-changed-with-finer-phase-steps) made the field swing faster at higher density. [XB-4](#how-does-stripe-spacing-change-the-period) predicted which striped patterns would swing faster. Try the uniform case in [lesson 11](#try-the-zero-crossing-in-lesson-11) and the stripes in [lesson 12](#try-one-ripple-in-lesson-12). [XB-5](#how-far-does-light-reach) turned the field sideways to see how far light could reach. Try the two driving rates in [lesson 13](#try-the-light-cutoff-in-lesson-13). [XB-6](#what-happens-when-we-turn-the-wave) found a difference between waves aimed at mirror-image angles. [DB](#which-mirror-changes-the-wave) traces that difference to the pairings. [Lesson 14](#try-the-clocks-and-the-orbit) lets you compare the two clocks. [EA](#can-a-small-wave-grow) finds a separate effect when the feedback amplifies a small wave.

A separate [magnetic walk](#why-did-the-walker-miss-the-turn) tests how a packet turns in fields set by the experimenter. The original pairing precludes a closed two-dimensional orbit. With a change to the mixing and arrival rules, the centre circled. [Adding an electric field](#what-makes-the-circle-drift) moved the centre of the circle. Try reversing either field in [lesson 15](#try-the-clocks-and-the-orbit). In a separate [feedback experiment](#who-supplied-the-energy), the field the walker created changed its path. We saw an outgoing wave and failed to find the predicted energy loss.

[XB-8b](#how-fast-did-the-drift-error-fall) failed to predict how fast the drift error shrinks. [XB-8c](#could-we-predict-which-way-the-packet-would-go) predicted the error for nine specific observations. A rule that works for one recording time can miss when we wait longer.

[XB-9b](#what-if-we-change-only-the-starting-signs) showed why the path and the wave alone cannot tell us whether our measure of the walker’s energy went up or down. [XB-9c](#how-much-energy-crossed-the-squares) missed its work limit. A control stopped [XB-9d](#what-if-we-stop-the-current) before a pulse delay could be reported. [XB-9e](#why-did-more-energy-cross-the-outer-square) used a compact source and found that energy stored between the detectors mattered even with zero work there. In [XB-9f](#how-far-did-the-pulse-carry-energy), counting from the start of a pulse let us measure what crossed three larger squares and what remained between them. [XB-9g](#where-does-the-power-go) then predicted the power crossing each side at a given frequency.

[XB-12](#can-the-walker-pay-for-the-wave) switched off the supply of work. The original walk had no way to pay for the first wave. A [separate dipole](#can-a-moving-dipole-pay) lost mechanical energy and turned faster. The predicted loss rate was too low at the weaker guide setting. [NB](../runs/2026-12-28_nb_recoil.md#terminal-receipts) reproduced both outcomes. A [bound source with its own energy store](../runs/2026-12-28_massive_walker.md) then powered a wave and slowed down at both guide settings.

[XB-10](#what-happens-when-the-wave-reaches-plasma) measured reflection and transmission for a charge on a guided track. [KD](#could-another-program-reproduce-the-guided-walk) reproduced those integer histories from the written rule. [XB-10b](#what-supplied-the-heat) used the original Grover walk with a different starting wave and measured how much power became heat. [LB](#could-another-program-reproduce-the-heat) matched that heat record independently. [XB-11](#why-did-the-short-echo-miss) tested the walker inside a magnetized plasma. Its short echo missed. An [independent replay](#did-the-walker-take-the-same-steps) matched every recorded state. [XB-11b](#can-we-predict-a-fresh-echo) predicted the echo on fresh launches after checking the accuracy of the calculation at each frequency.

For the original walker with feedback, we can [replay each step](#how-do-we-check-a-radiating-walk). [IC](#why-did-the-independent-ledger-disagree) found an undefined total in the instructions. [JB](#could-another-program-use-the-corrected-instructions) reproduced the ledger using the corrected definition.

In two-dimensional gas tests, computing only the cells needed for the requested region gave the same answer as evolving the entire grid, bit for bit (every binary digit matched). How much work this saves depends on how far ahead the observation is and how large the region is (Section 3.5). For one EM cell at tick 4, [local replay](../runs/2026-12-25_em_cone.md) needed 140 updates on a 128 × 128 grid. For a [one-way walker on a changing field](../runs/2026-12-25_coupled_cone.md), we asked for a 4 × 4 patch four ticks ahead. On a 12 × 12 grid that still required every starting field cell. On a 13 × 13 grid we could skip five. We also [verified two complete EM chains](../runs/2026-12-25_em_ledger.md) of 1,000 steps each. [Four chains with walkers](../runs/2026-12-26_coupled_ledger.md) passed full replay too. [A new check](../runs/2026-12-26_coupled_local_replay.md) matched the full calculation for selected cells. It still had to read complete snapshots to check their fingerprints. A [separate uniform walk chain](#can-a-sample-certify-the-walk) replayed for 1,000 steps. Its sample would miss a single false published cell 249 times in 250 on average.

In a [separate field test](#what-can-a-sample-of-field-cells-tell-us), a checker picked 16 of 4,096 cells after the other program committed to the whole grid. With one error on the grid it caught only two in 500 attempts. Passing this test means we predicted the detection rate correctly. A sample can still miss bad work. [KC](#when-was-checking-16-cells-ten-times-as-fast) found that checking 16 cells saved more time on larger grids, where those 16 cells also covered less of the grid. In [LC](#what-if-the-sample-misses), an early decision could be challenged. Full replay still decided which steps became final. [MC](#what-if-the-data-are-missing) added a test before even that early decision. Could the checker obtain and retain the data needed to challenge it? [NC-A](../runs/2026-12-28_publication.md) made the same two copies with less intermediate copying. [NC-B](../runs/2026-12-28_watcher_incentives.md) asks when someone would volunteer to check them. [OD](../runs/2026-12-28_availability_square.md#reconstruction-and-controls) tested how to recover missing pieces before checking the proposed step.

Sound speed and several directional properties matched predictions. An initial **channel-flow batch** (a group of runs simulating fluid flowing between parallel walls) failed its registered test. A registered rerun passed.

A [new model of atoms](#atoms-and-molecules) lets pairs form and split. [Two different starts](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51) led to much the same average number of pairs. Both missed the prediction. [Counting only close pairs](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) left out energy carried by nearby atoms that still attracted each other.

Two fluid predictions failed the tests we set in advance. First, we watched ripples in the flow fade. Viscosity (resistance to flow) stayed above a simple collision estimate. As the distance between crests grew, it rose faster than predicted over one range and then levelled off. A later registered test showed that pairs of particles meeting again account for about 97% of that extra stress memory over the first 64 ticks; the long-wave level remains unexplained. Second, increasing the box size changed **stress memory** less than predicted. Stress memory measures how closely internal forces at one moment track those at a later moment. Section 4.1 explains both failures.

On IBM quantum computers we ran a different experiment, a **quantum walk** in which a single particle hops along a line (Kempe 2003). Both processors passed the **position-distribution test**, which checks how often the particle lands at each spot. Only one passed the stricter **interference-sensitive test**, which checks for the pattern made when paths reinforce or cancel each other. The other failed. See the project’s [Fez](../runs/2026-12-14_walk_momentum_v2_ibm_fez.md) and [Kingston](../runs/2026-12-13_walk_momentum_ibm_kingston.md) interference tests.

The team repeatedly tested how a supplier could manipulate the outcome and redesigned the software in response. Marking a quantum step “verified” means the evidence submitted for it passed the checks. The measurements cannot choose what happens next in the simulation.

The following remain open or pending:

- An independent distributed deployment.
- A complete 3D fluid simulation.
- Measuring packet speeds away from the tested diagonal, finding what limits [wave growth](#can-a-small-wave-grow), separating [the work supplied by the apparatus](#who-supplied-the-energy) from any energy lost by the turning packet, and developing realistic three-dimensional electromagnetism and gravity.
- Large GPU-based fluid demonstrations.
- Implemented observer accounts.
- A passing hardware test of the Schwinger model, in which charged particles interact with an electric field along a line (Martinez et al. 2016). Each run failed one required check. Both registrations are closed. The first ran on [IBM Kingston](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) on 2026-12-23 (16 of 17 checks). The second ran on [IBM Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md) on 2026-12-24 (16 of 17 checks). The [revised third plan](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) remains a draft for local simulation only.
- A way for an independent checker to confirm that a real device produced the measurements for a quantum block.
- A secure mechanism by which genuine quantum measurements could determine the successor state.

### Why build it?

The immediate goal is a reproducible, understandable physics simulator.

A learner should be able to inspect the rules, change the starting conditions, repeat an experiment, and understand why the result succeeded or failed.

The longer-term goal is to investigate whether independent computers can perform useful physics calculations under a shared verification protocol. Section 9.1 compares two ways to reward scientific computing (Gridcoin n.d., Hoffmann and Kebschull 2023).

The ledger makes calculations, commitments, experimental history, and verification rules explicit. Section 2.5 sets out its limits.

The remaining sections explain the architecture, the scientific results, and the limitations.

Technical details and experimental evidence belong in the appendices.

---

## 2. Why a ledger at all?

A physics simulation does not need a blockchain.

A normal computer program can calculate particle motion, store checkpoints, and reproduce experiments.

So what might a ledger contribute?

### 2.1 Verifiability

A cryptographic hash summarizes a calculated state.

If the underlying state changes, the hash will ordinarily change too.

A second implementation can replay the calculation and compare its result with the recorded commitment. A checker can also verify a receipt for a program and its public outputs in a system such as the RISC Zero virtual machine (RISC Zero n.d.).

In the gas ledger you can check that one cell matches the recorded state without downloading the whole grid. A Merkle tree combines fingerprints in pairs until one fingerprint covers the grid. To check the cell, combine its fingerprint with the supplied partner at each level and compare the result with the recorded top fingerprint. The [coupled walk](../runs/2026-12-26_coupled_ledger.md#what-one-spot-check-costs) uses a single fingerprint over the entire state, so checking it still requires a full grid.

These techniques do not require cryptocurrency.

### 2.2 Distributed computation

[Speculative — deployment goal]

If many computers are to help simulate the same universe, the system needs rules for deciding whose calculations to accept.

Workers could submit commitments to their results.

Auditors could then recalculate selected regions and compare the answers (Anderson 2020 on replication, Sarmenta 2001 on spot checks).

Dishonest work might be detected and penalized.

Spot checks can miss incorrect calculations. Compare checks on test jobs (Sarmenta 2001), hidden targets in a search (Golle and Mironov 2001) and full duplicate jobs (Anderson 2020).

The project has tested several auditing and settlement mechanisms, including attacks that exploit their assumptions.

### 2.3 Provenance

A recorded experiment can identify its seed, rule set, implementation version, and resulting state.

That makes it easier to reproduce a result and detect later changes.

A retained, authenticated record provides evidence of what was committed.

It does not guarantee that every experiment was recorded, that all records will be stored forever, or that the original input was truthful.

### 2.4 Education

Accounts, balances, transactions, and contracts provide a familiar way to explain unfamiliar physics.

A cell is an account.

A particle occupation is a balance.

A movement or collision is a state transition.

A physical law is a rule that determines which transitions are permitted.

![In one tick a head-on pair turns by 60 degrees and then moves into opposite neighbouring cells.](figures/fhp_tick.svg)

**Step 1 (collide).** The two particles meet head-on in one cell and turn 60° while still facing opposite directions. **Step 2 (stream).** Each moves one cell in its new direction, so they end up in opposite neighbours (Frisch et al. 1986).

This is an analogy, not a claim that ordinary financial blockchains obey the same physical laws.

### 2.5 What the ledger does not do

> **Limits.** A ledger cannot by itself improve numerical accuracy or prevent dishonest work. The audit tests do not establish the security of an independently deployed network. A ledger cannot make every quantum system efficient to simulate on a classical computer or prove that our universe is computational.

Its value is in explicit, reproducible rules and the possibility of sharing verifiable work.

---

## 3. Space, time and accounts

The basic picture is a grid of locations evolving in discrete steps.

There are two important ways to calculate its history.

**Box mode** advances a finite grid.

**Cone mode** calculates only the earlier region that could influence a requested observation.

### 3.1 The lattice

A lattice is a regular grid of cells. Each cell has integer coordinates (which can be negative), and time advances in ticks.

In the lattice gas, one tick moves a particle at most one step to a neighboring cell.

We borrow the letter physicists use for the speed of light and write the gas grid’s speed limit as c = 1 (one cell per tick).

This limit depends on the rule. Trace backwards two grid edges per tick for the [original drift and plasma rules](../runs/2026-12-25_em_cone.md). The [one-way walker](../runs/2026-12-25_coupled_cone.md#why-the-two-laws-fit-in-one-cone) fits inside that field region once the links and instructions are given. Two edges also suffice for the prepared [two-way chains](../runs/2026-12-26_coupled_local_replay.md#a-renderer-with-two-nearest-neighbour-stages) and the [mobile-ion fluid](contracts/CONTRACT_LatticeEM_v0.5.md). The separate [magnetized rule](contracts/CONTRACT_LatticeEM_v0.4.md#3-crossings-circuits-and-locality) can require four edges. These distances tell us where to look for possible influences. A [long vacuum wave](../runs/2026-12-25_lattice_em_first.md) travels only half a cell per tick. None of these figures measures the speed of light in nature.

The implemented fluid model uses a hexagonal arrangement of neighboring cells (Frisch et al. 1986).

Why hexagons?

A square grid favors certain directions (Hardy et al. 1973, Wolfram 1986, §3.2). That can create artificial effects when particles move or collide.

On a square grid with four neighbours, a diagonal trip takes a combination of horizontal and vertical steps. Here a particle can move directly to any of six equally spaced neighbours. When we average particle motion, the simplest averages depend less on direction. That is what **low-order directional symmetry** means here (Frisch et al. 1986, Wolfram 1986, §3.2).

It does not possess perfect rotational symmetry at every scale.

Directional differences must still be measured.

### 3.2 Cell accounts

The ledger calculates a cell’s address from its grid coordinates. For a given layer and address format, the same coordinates always give the same address.

The cell is not controlled by a person's private key.

Its state changes only according to the simulation rules.

In the lattice-gas model, a cell has six directional particle channels (Frisch et al. 1986).

Each channel is either occupied or empty.

Additional field quantities can use **scaled integers** (fixed-point numbers). Each whole number counts units of a fixed size, so it can represent a fractional amount.

This permits exact integer bookkeeping for the implemented rules.

It does not mean that every possible physical quantity can be represented exactly with a finite integer.

### 3.3 Where do people's keys fit?

**Status: proposed observer-account design, not implemented functionality.**

A public key is an identifier that can be shared.

A private key is a secret used to authorize actions.

A seed phrase is a secret recovery mechanism.

The proposal is to derive an observer's home location from their public key, never from a private key or seed phrase.

An observer might eventually be able to sign requests to view (compute) a region, authorize experiments, receive rewards for verified work, and own the results of experiments they launched (a seed and rule set).

Those capabilities should not be confused with the existing keyless cell-account implementation.

There is also a security consideration.

Someone can generate many public keys until one maps to a desirable location.

Therefore, an observer's location must not confer privileged control over nearby physical cells.

That remains a design requirement.

### 3.4 Time

In box mode, each global tick produces a new simulated state.

The ledger specification associates this transition with information such as:

- The previous block's fingerprint.
- The tick number.
- The rules used.
- The resulting state commitment.
- Relevant worker commitments and audit records.

A state commitment is not the same as storing a complete copy of every cell.

Unchanged information may be represented without rewriting it in full.

### 3.5 Box mode and cone mode

**Box mode**

Imagine a small simulated aquarium.

The program updates every cell at each tick.

This is straightforward to understand, replay, and audit.

The disadvantage is that the entire grid must be evolved, even if we only want to inspect one small area.

**Cone mode**

Now imagine asking what happened at one particular location after a thousand ticks.

Because information moves locally, only a bounded region of earlier events could have affected that location.

A cone renderer can calculate those earlier events rather than the entire universe.

![Box mode updates every cell while cone mode narrows the work by one cell on each side per tick toward the observer.](figures/box_vs_cone.svg)

Trace the cone backwards in time from the observer. In this gas example, at each earlier tick, the cone widens by one cell on each side to include every possible source of influence. Box mode updates the whole grid at every tick.

The initial state is defined reproducibly from the seed.

Each step uses the previous step's output. Recording fingerprints of intermediate layers lets an auditor check a step against those inputs without replaying the whole cone from the beginning (Appendix C).

**One EM cell, four ticks ahead.** Start with a checked v0.1 drift or undriven v0.2 plasma snapshot. In each direction a charge transfer can depend on what a neighbouring cell saw on its far side. Allow two steps along grid edges for every tick we trace backwards. On a 128 × 128 grid that takes us to a diamond eight steps out from the target. Read its 145 starting cells. Work forwards through ever smaller diamonds.

| Tick | 1 | 2 | 3 | 4 | Total updates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Local replay | 85 | 41 | 13 | 1 | **140** |
| Full grid | 16,384 | 16,384 | 16,384 | 16,384 | **65,536** |

The [lazy EM renderer](../src/simtheory/em_cone.py) computes a cell only when the question needs it. The [comparison](../runs/2026-12-25_em_cone.md) covered the drift and undriven plasma rules. Every requested value matched the full box across 9,888 random comparisons and another 2,556 results in 84 timed pairs. A separate control kept all immediate neighbours unchanged and altered a cell two steps away. The answer changed under both laws.

**When does the saving disappear?** Join opposite edges of a 16 × 16 grid to make a torus. By tick 8 even a one-cell question needs every starting cell. The cone still uses 960 updates against 2,048, but it also has to work out which cells to visit. Here are the [original median times](../runs/2026-12-25_em_cone.md#selected-cold-queries) in milliseconds for a fresh query, three pairs per case.

| Tick | Drift, cone | Drift, box | Plasma, cone | Plasma, box |
| --- | ---: | ---: | ---: | ---: |
| 4 | 1.380 | 2.839 | 1.884 | 5.552 |
| 8 | 10.677 | 7.892 | 11.484 | 9.194 |

These samples bracket a timing crossover on that host for both laws. The work counts are repeatable, but the faster method can change with machine load. The clocks include planning and reading the cone from a resident snapshot. They exclude preparing and validating the common starting state. The [local plan](../runs/2026-12-25_em_cone.md#original-prediction-record) tested equality and work counts. It set no speed threshold.

**What changes when a walker crosses the field?** Consider the one-way walk. Suppose we want everything in a 4 × 4 patch four ticks from now. We need the field at each cell, the phase on each of its two outgoing positive links and the amplitudes for all four directions of the walk. Follow each possible arrival backwards, splitting a path when two inputs can mix. The [coupled renderer](../src/simtheory/coupled_cone.py) needs the old electric field along these paths. Those cells already lie inside the field’s cone.

Across 96 randomized histories, [all 16,176 local comparisons](../runs/2026-12-25_coupled_cone.md#exactness-evidence) matched the full calculation exactly, including empty channels. The table counts only the electromagnetic part of the [four-tick experiment](../runs/2026-12-25_coupled_cone.md#cost-model-and-timing-protocol). Following links and walk amplitudes takes additional work.

| Periodic grid | Starting EM cells read | Starting EM cells skipped | EM updates in the cone | EM updates in the box |
| --- | ---: | ---: | ---: | ---: |
| 12 × 12 | 144 | 0 | 304 | 576 |
| 13 × 13 | 164 | 5 | 316 | 676 |
| 32 × 32 | 256 | 768 | 344 | 4,096 |

**Why side 13?** Four ticks give a reach of eight horizontal or vertical steps. On the 12 × 12 grid every cell can reach the patch in eight steps or fewer when paths can wrap around the edges. On the 13 × 13 grid the farthest cell is ten steps away. Its four neighbours are nine steps away. Those five starting cells can be skipped. The first saving in updates came earlier, at side 5.

**Which method finished first?** The [original local plan](../runs/2026-12-25_coupled_cone_REGISTRATION.md) predicted a loss for the cone on the smallest grid with all walk channels occupied. That prediction failed. The cone was faster at all 22 measured sides from 4 to 96. It also did less checking. Only the full calculation validated the whole state.

The team then [recorded a second local plan](../runs/2026-12-25_coupled_cone_sparse_REGISTRATION.md) and started the walker in just one channel at one cell. The box could now skip empty walk sites. For each size, the [benchmark](../runs/2026-12-25_coupled_cone.md) divided the cone time by the box time in each of seven pairs and took the median of those ratios. A ratio below one favours the cone.

| Sparse walk | First switch from box to cone | Paired ratios | What happened next |
| --- | --- | --- | --- |
| With a time-dependent phase grid | Side 12 → 13 | 1.10574 → 0.98633 | Box faster at 14, cone faster at 15 and 16 |
| With zero temporal input | Side 11 → 12 | 1.21094 → 0.89572 | Box faster at 13, cone faster at 14–16 |

The [order of the runs](../runs/2026-12-25_coupled_cone.md#order-and-provenance) matters. The sparse tests followed the dense result. Neither plan had an external timestamp. Timing was descriptive on one host. Side 13 is the exact crossover for starting EM reads in this four-tick, 4 × 4 query.

A [local calculation](../runs/2026-12-25_coupled_cone.md#using-the-renderer) assumes a checked snapshot, a fixed sequence of instructions and a valid full history. It could miss an overflow on the far side of the grid. It cannot certify an entire block, compute its full fingerprint or audit a network of workers.

**Worked example**

Suppose you want to know the temperature at one park bench at 5 PM.

Box mode resembles calculating the temperature everywhere in the city, minute by minute.

Cone mode resembles tracing only the earlier locations that could have affected that bench.

The second approach can save computation when the region of influence is much smaller than the entire world.

For sufficiently distant future observations, however, the past cone can become large.

Computational savings depend on the requested region, elapsed time, and implementation.

---

## 4. Tokens: what matter is made of

The project begins with a simple form of physics whose rules can be checked exactly.

It then investigates more complicated physical models.

> **What has been tested?** Software tests cover the gas, 2D drift, [light in plasma](../runs/2026-12-25_light_in_plasma.md), [magnetic rotation](../runs/2026-12-25_magnetized_plasma.md), [moving ions](#what-changes-when-ions-can-move) and three combined walk tests plus their follow-ups. In the [third walk](#combined-test-3-can-the-walker-change-its-own-odds), the walker itself changes the field. The [walk plasma studies](#how-a-walk-makes-its-own-electric-field-oscillate) tested a uniform field, standing waves and [transverse light](#how-far-does-light-reach). The hardware experiments used different systems. Realistic gravity and a hardware-backed quantum block remain open.

> **Quick glossary**
>
> - **HPP and FHP** are the square-grid model of Hardy, Pomeau and de Pazzis and the hexagonal model of Frisch, Hasslacher and Pomeau, respectively (Hardy et al. 1973, Frisch et al. 1986).
> - **Viscosity** measures how strongly neighboring layers of fluid resist sliding past each other.
> - **Stress memory** measures how closely later stresses in the fluid track earlier ones.
> - **Staggered momentum** is a grid effect found by counting momentum with alternating signs across rows (Zanetti 1989).
> - **Schwinger model** describes charged particles interacting with an electric field along a line (Martinez et al. 2016).
> - **Support** means the fixed apparatus and medium that take up momentum when a packet turns in [v0.3](../runs/2026-12-25_closed_system.md#energy-and-recoil).
> - A **tag** is the neutral body that turns a packet and recoils in [v0.4](../runs/2026-12-26_recoiling_walker.md#where-the-momentum-went). A **grain** is a neutral body that carries the remaining local push and work.
> - **Shadow energy** is the grid’s energy tally using values taken at different points in a tick. [Its sign matters](#glossary).
> - **Public randomness** comes from a **beacon**, a service that publishes random values for everyone to use. One example is drand (Romailler 2023). A **pulse** is one such release. A **schedule** specifies the starting pulse and spacing that assign a pulse to each quantum step.

### 4.1 Level 1: lattice-gas tokens

Imagine a tiny particle traveling from one grid cell to another.

Each cell records which directions contain particles.

A tick has two steps.

**Collision:** Particles already in a cell change their directions according to local rules (Frisch et al. 1986).

**Streaming:** The particles move to neighboring cells in their assigned directions (Frisch et al. 1986).

The rules conserve particle number and momentum during ordinary collisions (Frisch et al. 1986).

When external forces or obstacles act, their momentum transfers must be included in the accounting.

If you watch the flow from a steadily moving train, the laws of fluid motion should be the same as on the platform. This principle is called **Galilean invariance**. In this lattice gas the flow equation can depend on the observer’s speed (Wolfram 1986, §2.6). We also have to average measurements to reduce noise. The **Reynolds number** compares inertia with the damping effect of viscosity. Our model reaches only modest values, which limits how much turbulence we can study.

The implemented model is based on FHP, named after Frisch, Hasslacher, and Pomeau (Frisch et al. 1986).

It uses a hexagonal lattice with six moving directions (Frisch et al. 1986).

An earlier square-grid model, HPP, has undesirable directional artifacts and additional conserved quantities (Hardy et al. 1973, Margolus et al. 1985, Wolfram 1986).

FHP provides a better starting point for approximating fluid behavior.

When many particles are averaged together, the model can reproduce aspects of continuous fluid motion (Frisch et al. 1986, Wolfram 1986).

The grid still leaves some directional effects in the results (Frisch et al. 1986, Wolfram 1986).

#### What matched the predictions?

**Sound speed and direction — demonstrated**

To predict the sound speed, look at how fast particles move along the wave’s direction. Averaging the square of that component over the six equally spaced directions gives 1/2. Its square root gives the predicted sound speed of 1/√2 ≈ 0.7071 cells per tick (Wolfram 1986, Eq. 2.6.6). [We measured](../runs/2026-12-12_fhp_sound_prereg.md) 0.7078 ± 0.0013 cells per tick.

The speed estimates along the grid’s three main axes (see Appendix E) differed by about 0.25%. The ± value above describes uncertainty in the pooled speed. The run note gives no separate uncertainty for the directional spread.

Both results passed acceptance rules written down before the run (density 1/4; exact settings and tolerances in Appendix A).

**Viscosity — demonstrated, with an unexplained excess**

Viscosity describes a fluid's resistance to flow.

A longer ripple spans more cells, so it lets us ask whether the grid gives the same resistance to flow at different scales. We timed how fast ripples faded, measuring distance in cells and time in ticks.

At [the first wavelength](../runs/2026-12-12_fhp_viscosity_prereg.md) we found a viscosity of 0.692 ± 0.011, about 4% above the **Boltzmann estimate** of 0.665. That estimate treats successive collisions as unrelated (Wolfram 1986, pp. 500–501). [A longer ripple](../runs/2026-12-12_fhp_viscosity_sources.md) gave 0.7024 (about 5.6% high). At the longest wavelengths the values levelled off near 0.704 (5.9% high). See Appendices A and F.

The first result passed the test despite the gap because it fell within the tolerance set in advance (Appendix A).

The registered tests below explain most of this excess at 16 and 64 ticks. The long-wave plateau near 0.704 is still unexplained.

**Friction from particle memory: a ladder of registered tests.** The Boltzmann estimate assumes each collision forgets the past (Wolfram 1986, pp. 500–501). To explain the extra friction, we tested a ladder of models that follow small groups of particles carrying a memory of earlier collisions. Each model adds up how strongly the fluid's internal stress remembers earlier moments; adding up that stress memory from tick 0 to a chosen tick gives the **running viscosity** at that tick, and its excess over the Boltzmann estimate is what each model predicts, with no parameter fitted. Each test below was registered: the prediction and the decision rule were committed, reviewed by two outside AI reviewers and frozen before the fresh runs were made.

- **Pairs (degree two).** A [pair-correlation calculation](research/excess_viscosity_v0.1.md) predicted the excess after 16 and 64 ticks. The [registered test](../runs/2026-12-21_excess_viscosity.md) (512 runs, 128 × 128 box, density 1/4) **confirmed** it: measured 0.0205 and 0.0338 against 0.0201 and 0.0327 predicted. Pairs explain about 97% of the 64-tick excess. A [second registered test](../runs/2026-12-21_pair_closure_long_lag.md) (4,096 runs, 64 × 64) **confirmed** how much shear memory fades between ticks 65–96 and 161–256: 0.000537 ± 0.000094 against 0.000502 predicted. In a finite box the pair sum keeps creeping upward at long lags because total momentum is conserved, so on its own it cannot give a long-wave viscosity ([long-lag calculation](../experiments/fhp_pair_closure_long_lag.py)).
- **Triplets (degree three), density 1/4: CE-v1, CONFIRM.** On a 64 × 64 box the three-particle model predicted the excess within its registered margins: measured 0.020464 against 0.020451 predicted at 16 ticks, and 0.033875 against 0.033831 at 64 ticks ([result](../runs/2026-12-22_triplet_closure.md)).
- **Triplets (tracking up to three particles at once) at a lower density, 1/8 (one-eighth of direction channels filled): CF-v1, CONFIRM.** Predicted 0.062646 (16 ticks) and 0.205567 (64 ticks); measured 0.063110 and 0.206042. The three-particle model covers 92% and 97% of what the pair model misses ([result](../runs/2026-12-22_closure_second_density.md)).
- **Post hoc, not part of any registered rule.** Looking closer after CF-v1, degree three (the three-particle model) is not exact at density 1/8: it falls 8.8 standard errors short at 16 ticks, far outside random measurement noise. A degree-four calculation, computed from the collision rule before the CF-v1 measurement was published, gives 0.063091, leaving 0.35 standard errors ([note](../runs/2026-12-22_degree_four.md)). On a tiny 4 × 4 box, however, degree four still fails badly, so this ladder is an approximation rather than an exact law.
- **Quadruplets (degree four), fresh seeds: CG-v1, numerical CONFIRM.** Because the degree-four agreement was first seen after the fact, it was registered for a replication on 4,096 fresh runs at density 1/8 and 16 ticks, with a margin of 0.000220 (half the gap between degree three and four). The measured value was 0.063180 against 0.063091 predicted (difference +0.000088, combined uncertainty 0.000119, together just inside the margin), and a separate comparison made after the run put degree three about 10 standard errors short. The first launch was cut off by a tool time limit before it produced any output and was rerun unchanged. The numerical decision stands separately from the [open review](ROADMAP.md#gas-and-lessons) of the no-retry rule and total CPU time. See the records ([registration](../runs/2026-12-22_degree_four_REGISTRATION.md), [result](../runs/2026-12-22_degree_four_RESULT.md)).

All of these check our simulator against our own calculations in one or two box sizes; published FHP measurements disagree with one another. Our [literature note](research/fhp_viscosity_literature_v0.1.md) compares the estimates and discusses earlier channel experiments (Kadanoff et al. 1989). The long-wave plateau near 0.704 was not tested.

**Directional viscosity — demonstrated**

The experiment found direction-dependent behavior consistent with the tested calculation.

This does not imply exact rotational symmetry.

**Channel flow — demonstrated after a failed test**

The project measured viscosity using [flow through a channel](../runs/2026-12-12_fhp_poiseuille.md) and compared it with measurements from decaying waves. Earlier experiments used the parabolic flow profile in a channel to study lattice gas behaviour (Kadanoff et al. 1989).

An initial registered batch failed.

A subsequent registered run produced agreement within its specified criteria.

Both outcomes belong in the record.

**Staggered momentum — conserved in even-sided periodic boxes without obstacles or forcing**

Add momentum along one row, subtract it along the next and keep alternating (a checkerboard sign pattern). Repeating this for the three grid directions reveals three extra totals called **staggered momenta** (Zanetti 1989, Kadanoff et al. 1989). Real fluids lack these totals.

In a box with even side lengths and wrap-around edges, these patterns can persist and add internal push-and-pull (stress) because the rules preserve all three totals as long as there are no obstacles or external pushes (Zanetti 1989, Kadanoff et al. 1989). Appendix A gives our [test of these patterns](../runs/2026-12-12_fhp_staggered.md).

All three matched the registered predictions under the tested conditions.

This does not establish that those artifacts are harmless under every possible condition.

**Long-time stress memory — partially demonstrated**

Fluid correlations can decay slowly because large-scale motions retain information about earlier states.

The project observed a slow stress correlation in a fixed box.

Its amplitude was consistent with the tested prediction within statistical uncertainty.

This agreement in one box does not validate the whole theory. The test across box sizes failed, as described below.

**Body forcing — demonstrated**

A reproducible local forcing rule applies momentum to the fluid.

The ledger checks the momentum accounting.

Tests also rejected manipulated forcing information.

**Flow around an obstacle — demonstrated for smooth flow**

The project tested flow past a disc-shaped obstacle and checked the relevant conservation accounting.

Large-scale turbulent vortex streets remain an open goal.

#### What failed?

**Viscosity growth with wavelength — registered failure**

An earlier lattice gas study found logarithmic growth (Kadanoff et al. 1989). We tested our own prediction for its rate.

Over the first range of wavelengths, viscosity [grew faster than predicted](../runs/2026-12-12_fhp_green_kubo.md) (growth rate 0.0123 ± 0.0037 measured against 0.0072 ± 0.0025 predicted); when the wavelength was doubled again, it stopped growing and levelled off near 0.704.

**Stress-memory dependence on box size — registered failure**

The observed box-size behavior was substantially below the theoretical prediction.

The discrepancy persisted when the prediction was rebuilt using independently measured simulation inputs.

This is an unresolved scientific result, not a successful validation.

#### What remains open?

Degree four cannot yet be computed at 64 ticks: the exact methods tried need at least 21 GiB of memory or far more arithmetic than a two-hour run allows ([cost note](../runs/2026-12-22_degree_four_K64_cost.md)). **Blind test, CH-v1.** At density 3/8 the [project record](../runs/2026-12-23_three_eighths_REGISTRATION.md#prior-information) contained no prior measurement of the excess through 16 or 64 ticks. A short comparison of two implementations revealed neither value. Grok and Gemini reviewed the predictions before the registered run of 9,000 fresh simulations. CONFIRM: the four-particle prediction at 16 ticks was off by 0.000014 and the three-particle prediction at 64 ticks by 0.000060, both inside their margins with uncertainty included, while the pair-only prediction at 64 ticks was refuted (about 14 standard errors off) and the density-1/4 value did not carry over ([result](../runs/2026-12-23_three_eighths_RESULT.md)). So in this single blind run at density 3/8, the ladder predicted friction memory at 16 and 64 ticks without tuning; whether it holds at other densities, larger boxes or longer lags remains untested. The long-wave plateau near 0.704 and the box-size gap in stress memory remain unexplained. Large-scale GPU turbulence remains undemonstrated in the verified ledger. Section 4.2 covers the open 3D models.

### 4.1.1 One tick, worked example

Consider two particles approaching one another from opposite directions.

Their total momentum is zero.

A permitted collision redirects them into one of two alternative outgoing pairs (Frisch et al. 1986).

The seed identifies the run, the tick tells us when and the coordinates tell us where. Every computer combines all three into the same fingerprint and takes a single 0-or-1 digit from it (one fixed binary digit of the fingerprint), a coin toss that every computer gets the same way. The six directions are numbered 0 to 5 around the hexagon (Appendix E shows the numbering). A 0 turns the pair one step around the hexagon in the direction of decreasing channel numbers. A 1 turns it the other way. We aim for a fair coin toss whenever a collision needs a choice. Even if the two outcomes are equally likely, knowing one toss might still help predict another. We have no proof that the choices are independent. An auditor can recompute one cell's collision step and its streaming step separately from the published post-collision and post-streaming states.

The particles then stream to neighboring cells.

Because the collision rules and random-choice mechanism are specified, another implementation can reproduce the transition.

An auditor can check the inputs, collision result, and relevant neighboring cells.

The essential idea is that the calculation can be repeated without trusting the worker who first performed it.

### 4.2 Fields, light and the remaining 3D models

#### Contract 3. Lattice electromagnetism

**How far can a signal travel?** We can ask which cells could affect the next tick, how far a wave actually travels, or whether its timing changes what a detector sees. Each question has a different test. All the results in this subsection come from classical software.

“Contract 3” follows the walk and the Schwinger model in Appendix C. Under the [2026-12-25 decision in the core ledger specification](SPEC_CORE_LEDGER.md#9-open-points), **ruleset 2 belongs to LatticeEM v0.1**. That [drift rule](contracts/CONTRACT_LatticeEM_v0.1.md) has five grids. The [v0.2 plasma](contracts/CONTRACT_LatticeEM_v0.2.md) adds two momentum grids and uses `0x454D0002`. The [v0.3 light experiment](contracts/CONTRACT_LatticeEM_v0.3.md) keeps the plasma identifier, grid layout and free evolution. It can also drive one column from outside. The [v0.4 magnetized fluid](contracts/CONTRACT_LatticeEM_v0.4.md) has its own identifier, `0x454D0004`, and eight grids. Its header records the imposed magnetic field and the choice of external circuit.

The [v0.5 draft](contracts/CONTRACT_LatticeEM_v0.5.md) gives the positive ions momentum. It has ten grids and records the ion mass setting and electron pressure switch. [Section 9](SPEC_CORE_LEDGER.md#9-open-points) reserves `0x454D0005` for this box. The EM chain still accepts just drift and undriven v0.2 plasma. The [two-way walk](contracts/CONTRACT_CoupledBlock_v0.2.md) uses that earlier plasma with fixed ions. The [coupled ledger](../runs/2026-12-26_coupled_ledger.md#protocol-and-trust) assigns separate identifiers to two rules that share the same straight-through schedule. The names LatticeEM and CoupledBlock refer to different sets of rules, each with its own version numbers.

The [engine](../src/simtheory/contracts/lattice_em.py) hashes the identifier, dimensions, tick and ordered integer grids together. The two earlier fingerprint formats remain unchanged. The [v0.4 program](../src/simtheory/contracts/lattice_em_magnetized.py) stores two integer momentum numerators and a shared positive denominator at each cell to represent the turn exactly. The decision in §9 supersedes the old reservation in §11. A future gas rule would need a free number. Gas rules 1 and 3 retain their original meaning.

**What moves in a v0.1 tick?** Imagine a square grid with opposite edges joined. A node holds counts of positive and negative tokens. Each link carries an electric field. Each square carries a magnetic field. All are integers. The model first updates the magnetic field from the electric field around each square, rounding halfway cases to the nearest even integer. The electric field guides the tokens. For a positive token choose the strongest outward field. For a negative one choose the strongest inward field. A move needs a strength of at least 2. Break ties in the order east, north, west, south. At most one token of each sign can leave a node per tick. Each crossing contributes to the signed current on its link. The updated magnetic field and the current then change the electric field, and the tokens arrive.

**What stays exact?** Count the electric field pointing out of a node, subtract the field coming in, then subtract the net charge there. This difference is the **Gauss residual**. If it starts at zero, it stays zero. If the starting data contain a mismatch, the rule preserves that mismatch. Each crossing changes the net outward field and net charge by the same amount. The magnetic contributions cancel in the outward sum, even when the magnetic update has rounded. The two token totals also stay fixed separately. The contract calls the checks **A1** (token totals and nonnegative counts) and **A2** (each node’s residual). They apply to accepted updates made with exact integer arithmetic.

The [first exploratory measurements](../runs/2026-12-25_lattice_em_first.md#exact-laws-audited) include 150 ticks of moving charges with and without random initial electric fields. Both checks held throughout. The scalar and NumPy engines also reproduced the same roots over four sets of 60 ticks. Each stage reads only neighbouring data. A token arriving here can depend on the field on the far side of its previous cell. Allow two cells per tick when tracing possible causes.

##### Can another program reproduce the history?

**A3 checks replay.** ChatGPT’s [TA implementation](../impl/lattice_em_ref2.py) followed the v0.1 text before consulting the project code. For each of 20 starting worlds it ran 100 ticks. The [comparison](../tests/test_lattice_em_differential.py) matched all five grids and **2,000/2,000 post-tick roots** against each engine. Both comparisons used the same worlds. The digest of the entire sequence also includes the 20 starting roots.

Why check the whole state if charge always balances? In the [TA review](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md) of the earlier engine, two additional inputs produced wrong but apparently balanced answers. A large difference wrapped around before rounding. In the other case a sign change overflowed and two tokens stayed put when they should have moved. Both errors passed A1 and A2.

At [PR 109, revision `e9f3389`](https://github.com/ChapmIndustries/simulation-theory/tree/e9f3389335d52cd0e3cafaf5909933750868ab3e), both arithmetic examples agree. The [boundary test](../tests/test_lattice_em_differential.py) also shows that both full-step programs stop at tick 2⁶³ − 1 for v0.1. Even a correct final root cannot identify the starting state on its own. Two different charged arrangements can lead to the same successor. Start replay at a trusted checkpoint. [Appendix C](#replaying-the-em-checks) gives the boundary cases.

##### How well do the waves follow the grid formula?

**How fast does light travel?** Count the waves across the grid in each direction (mx, my). Larger wave number k means shorter wavelength. The angular frequency w measures the rate of oscillation in radians per tick. Divide w by k to get the speed of a crest in cells per tick. The table reproduces the five examples in the [run note](../runs/2026-12-25_lattice_em_first.md#light) on a 64 × 64 grid.

| Wave (mx, my) | k | Measured w | Yee formula | Speed w/k |
| --- | ---: | ---: | ---: | ---: |
| (1, 0) | 0.0982 | 0.049073 | 0.049073 | 0.4998 |
| (4, 0) | 0.3927 | 0.195401 | 0.195401 | 0.4976 |
| (8, 0) | 0.7854 | 0.385058 | 0.385058 | 0.4903 |
| (1, 1) | 0.1388 | 0.069406 | 0.069406 | 0.4999 |
| (8, 8) | 1.1107 | 0.548030 | 0.548028 | 0.4934 |

[All eight measured frequencies](../runs/2026-12-25_lattice_em_first.json) match the Yee dispersion relation, the unrounded vacuum rule connecting frequency to wavelength and direction, to better than 4e-6 in relative error. Long waves approach the design speed of 1/2 cell per tick.

**Does direction matter?** Compare waves of the same wavelength. The [runner](../experiments/lattice_em_run.py) uses the relation tested above to compare diagonal and axis directions at the same k. The ratios below are calculated from the formula. The eight measured frequencies come from the wave numbers that fit on the grid.

| k | Diagonal speed / axis speed |
| ---: | ---: |
| 0.1 | 1.0002 |
| 0.5 | 1.0053 |
| 1.0 | 1.0218 |
| 1.5 | 1.0517 |

A ratio above one means the diagonal crest moves faster. This difference with direction, called **anisotropy**, grows as the wavelength shortens in these examples. It tells us something measurable about this grid. It says nothing about whether our own space is a grid. The [TA review, finding 10](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md) gives a useful limit. On an even-width grid, alternate the vertical electric field between +1 and −1 by column, with everything else zero. The magnetic update rounds each half-unit to zero and the pattern stands still. The wave formula alone cannot predict every integer pattern.

**Where does energy go?** In vacuum the electric and magnetic updates are staggered in time. The unrounded rule conserves a specific combination of field values at neighbouring times, called **shadow energy**. The [pulse experiment](../runs/2026-12-25_lattice_em_first.md) followed this quantity relative to its initial value on a 48 × 48 grid for 100,000 ticks.

| Peak amplitude | Min | Max | Final | Trend per 10k ticks |
| ---: | ---: | ---: | ---: | ---: |
| 5,000 | 0.99788 | 1.03651 | 1.03409 | +0.38% |
| 5,000,000 | 1.00000 | 1.00002 | 1.00002 | +0.000% |

“Final” is the last recorded sample. The [runner](../experiments/lattice_em_run.py) samples every 500 iterations. The displayed +0.000% is rounded. Rounding by a fixed amount matters more for a weak pulse, so the note recommends typical field values well above 1,000. These examples leave the broader stability test open.

Can a wave run backwards even if its energy drifts? Yes, in this vacuum rule. [Gemini’s SG note](../handoff/reviews/RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25.md) incorrectly attributed a loss of vacuum reversibility to rounding. [Claude’s spot-check](../handoff/reviews/NOTE_Gemini_SG_spotcheck_2026-12-25.md) explains the correction. First undo the electric update using the new magnetic field. That recovers the exact electric field from which the rounded term was computed. Recompute that same integer and undo the magnetic update. In the [vacuum test](../tests/test_lattice_em.py), 300 ticks forward and 300 back returned the original root. Moving charges can erase information, as the two possible parents above illustrate.

##### Where did the capacitor’s energy go?

On a 32 × 32 grid, one column held 3 positive tokens per node and a second column 4 cells away held 3 negative tokens per node. The field between them matched their charge. The [capacitor run](../runs/2026-12-25_lattice_em_first.md) checked Gauss residuals and token totals every 10 ticks for 400 ticks. All checks were exact. The dipole moment per row, a signed measure of separation, went from −12 at the start to −10, −6 and −2, then stayed at −2. The [saved instantaneous field sums](../runs/2026-12-25_lattice_em_first.json) are 832 after the first update and 64 after the last.

**A4 counts work as heat.** The charges have no inertia in v0.1. Recover the current on each link from the change in electric field and the new magnetic field. Multiply that current by the sum of the electric fields before and after the step, then add over links. The [function `tick_heat`](../src/simtheory/contracts/lattice_em.py) derives this integer from **two consecutive committed states**. There is no stored heat field and no change to the root format.

The [original capacitor](../experiments/lattice_em_run.py) gives a simple check. At release, 32 rows each have four links of strength 3. The squared field total is 32 × 4 × 3² = 1,152. The magnetic field stays zero, so A4 here equals the drop in that total. The first tick transfers 1,152 − 832 = 320 units. Across the whole discharge, 1,088 units go to heat and 64 remain in the field. For general fields the energy check, **A5**, also needs a timing correction. [Appendix C](#replaying-the-em-checks) gives the formula.

##### How fast do the electrons swing back?

The [v0.2 plasma model](contracts/CONTRACT_LatticeEM_v0.2.md) puts fixed positive ions and mobile electrons in a slab. This simplified model treats the electrons as a cold fluid. Each conducting link carries an integer momentum per equilibrium carrier. It describes the local flow of electrons as a group. Even when the electric field reaches zero, that momentum can carry the electrons past equilibrium. The resulting separation creates a field that pulls them back.

On a periodic 24 × 5 grid, the [release experiment](../runs/2026-12-25_lattice_em_plasma.md) displaced 2²² electrons per row from one edge of the slab to the other and released the fluid from rest. The slab as a whole was neutral. The signed measure of charge separation (the dipole moment) crossed zero repeatedly. Using every downward crossing over 4,096 ticks gave the following angular frequencies.

| Ions per occupied site | Predicted rad/tick | Measured rad/tick | Signed relative error | Downward crossings | Peak fractional energy drift |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2²⁸ | 0.250655662336131 | 0.250655645872822 | −6.56810 × 10⁻⁸ | 163 | 9.35113 × 10⁻⁶ |
| 2²⁶ | 0.125081523592983 | 0.125081509142516 | −1.15528 × 10⁻⁷ | 81 | 8.30359 × 10⁻⁶ |

**Both densities passed the local pre-run prediction.** The run note records a hash of the first 2,973 bytes fixed before execution. There was no external registration or independent timestamp. Each run required at least 75 downward crossings, absolute relative frequency error at most 0.000020 and peak fractional drift in combined field and motion energy at most 0.001. Quartering the density nearly doubled the period. The small departure from exact doubling follows from the discrete time step.

For each density the [runner](../experiments/lattice_em_plasma.py) checked all 4,097 states including release. Both token totals stayed fixed. Counts remained nonnegative, ions stayed in place and the Gauss residual stayed zero at every node. The scalar and NumPy grids and roots matched. Every requested transfer went through. These drift bounds apply to this release and time window. Depleted cells can limit transfers and change that balance.

The old capacitor had an empty gap. The new slab contains an electron fluid and fixed ions. Changing the geometry and material as well as the rule prevents a direct estimate of inertia’s effect alone. The oscillation here runs along the electric field with zero magnetic field throughout. To study light we turned the motion sideways.

##### How far does light travel in plasma?

Imagine a row of electrons that can move up and down while a light wave travels to the right. The moving electrons create a current that changes the electric field. More electrons give a stronger response. As the density rises, so does the lowest frequency at which a wave can travel, the **cutoff**.

We first let waves travel freely around a 64 × 3 grid with opposite edges joined. Five wavelengths at each of two densities gave ten tests of **dispersion**, the relation between wavelength and frequency. [All ten waves](../runs/2026-12-25_light_in_plasma.md#freely-traveling-waves) travelled predominantly in the predicted direction. The largest relative frequency error was 4.10 × 10⁻⁹ against a limit of 2 × 10⁻⁵. We tracked the oscillation of a wave throughout the ring. The [lesson 8 pulse](../runs/2026-12-25_explorer_lesson8.md) measures the movement of a peak in vacuum separately.

Then we started two 48 × 3 rings at rest. We drove one column with the same repeating signal, one cycle every 16 ticks. Its angular frequency was about 0.393 radians per tick. The [v0.3 calculation](contracts/CONTRACT_LatticeEM_v0.3.md) put that frequency above one cutoff and below the other.

| Ions per cell | Predicted cutoff in radians per tick | What happened at the drive frequency |
| ---: | ---: | --- |
| 2²⁸ | 0.251 | Waves travelling both ways around the ring interfered and formed a standing pattern. |
| 2³⁰ | 0.505 | The field amplitude fell at each of the first eight steps away from the source. |

Below cutoff a field can still oscillate near the source. This fading response is called an **evanescent wave**. The [local registration](../runs/2026-12-25_light_in_plasma_REGISTRATION.md) predicted the distance over which the amplitude would fall to 1/e of its initial value, about 37%. The [measured length](../runs/2026-12-25_light_in_plasma.md#what-changed-at-the-cutoff) came from the slope of the logarithm of the amplitude at columns 1 through 8.

| Quantity | Prediction | Measurement | Relative error | Allowed |
| --- | ---: | ---: | ---: | ---: |
| Evanescent length in cells | **1.62452625** | **1.62452628** | 2.14 × 10⁻⁸ | 0.002 |

The relative error uses the unrounded values. This length describes **electric field amplitude** at one frequency. The squared amplitude decays over half that distance. The two rings bracket the cutoff without measuring its exact location. They tell us neither the fraction of power transmitted through a slab nor what a detector would see at every instant.

The ions stayed fixed. No electron transfer hit its limit. This was a linear transverse test without magnetic rotation of the fluid. The [runner](../experiments/lattice_em_light_in_plasma.py) matched the direct and array states and roots at all 13,324 snapshots, including 12 starts. Its energy check accounted for the work of the source and the effect of rounding. The pre-run hash has no independent timestamp.

##### Try it in lesson 8

Open the [explorer](../viewer/explorer.html) offline and select **8. Light & plasma**. Launch the pulse. Where will the peak be after 128 ticks? The broad vacuum pulse moved 32 cells in 64 ticks and 64 in 128. The guide line advances half a cell per tick. The [local speed prediction](../runs/2026-12-25_explorer_lesson8_REGISTRATION.md) applies to the vacuum peak only.

Next choose **2. Two sources**. Keep the density fixed at 2²⁸ ions per cell and change the beat. This reverses the choice in the earlier experiment, where we kept the beat fixed and changed the density. The slower source repeats every 32 ticks, below the cutoff frequency. The faster one repeats every 16 ticks, inside the band that can propagate.

At tick 320, the [detector 24 cells away](../runs/2026-12-25_explorer_lesson8.md#what-the-comparison-checks) reads **1.40%** of the source amplitude for the slower beat and **100.01%** for the faster one. Each reading uses the electric field at the drive frequency over ticks 128–319. The finite window and the waves launched at startup can put a reading slightly above 100%. These readings do not establish energy gain or measure reflection.

All four runs used a 224 × 3 periodic grid. [Python and JavaScript](../runs/2026-12-25_explorer_lesson8.md) agreed on 900 state fingerprints, counting each start. The two pulses contributed 129 each and the two driven examples 321 each. The page also ran offline in a browser. The [teacher guide](TEACHER_GUIDE_Explorer_v0.1.md) gives a nine-minute exercise.

**Would the same code work on a less tidy example?** The [XC comparison](../runs/2026-12-25_viewer_em.md) gave the JavaScript program 216 starting grids, 72 each for drift, free plasma and driven plasma. It took five steps from each start, always using its own previous answer. Python independently supplied the reference values. The programs agreed on all 120,384 grid integers and 1,296 state fingerprints, including the starts. The test included 686 values outside JavaScript’s ordinary safe integer range. Reading them as exact integers matters because rounding even one value can change a later step.

On each pull request the [continuous integration workflow](../.github/workflows/tests.yml) checks the saved reference data against Python, then runs [15 Node tests](../tests/lattice_em.test.js) on the same [field program](../viewer/lattice_em.js) the explorer uses. In local trials the tests caught all 16 deliberate changes. This tests the calculation. The separate offline browser check exercises the lesson controls.

##### Can a magnetic field turn the fluid without doing work?

Give the electron fluid momentum (20, 0) per carrier. With no electric field, a positive magnetic field perpendicular to the grid turns the flow towards positive y. In the [v0.4 example](contracts/CONTRACT_LatticeEM_v0.4.md#6-worked-examples-and-limits) its new momentum is (12, 16). The squared length is still 400. The wrong turn (12, −16) and no turn at all also give 400. A check of energy alone would accept both mistakes. The [signed test](../runs/2026-12-25_magnetized_plasma.md#failing-first-checks) caught both.

The fluid moves charge, and moving charge changes the electric field. We can isolate the turn by supplying an external current that cancels the fluid current along both axes. Remove the return current along x and the electric field along x can drive the electrons back. Remove both return currents and two circular motions can coexist. The [local plan](../runs/2026-12-25_magnetized_plasma_REGISTRATION.md) specified a different prediction for each circuit.

| Circuit in the uniform tests | What the [measurements](../runs/2026-12-25_magnetized_plasma.md#protocol-and-result) showed | Radians per tick |
| --- | --- | ---: |
| Both currents cancelled, C2 and C3 | Reversing the guide field reversed the cyclotron turn. | +0.489957326 and −0.489957326 |
| Only the y current cancelled, U3 and U4 | The longitudinal oscillation, called the upper-hybrid mode, kept its frequency under reversal. | 0.700211556 in both cases |
| No return current, F1 | Two modes rotated in opposite directions at the same density and guide field as U3. | −0.311964902 and +0.801922228 |

The [16 cases](../runs/2026-12-25_magnetized_plasma.md) passed all **3,597 block audits**. Fourteen uniform runs lasted 256 ticks each. Two further checks lasted 12 ticks and one tick. The total number of each species and each cell’s Gauss residual stayed fixed. In one nonuniform case the magnetic field evolved without an imposed guide. It changed on all 12 ticks and bent the motion at all 240 pairs of links examined.

**What stays exact?** The magnetic force does zero work on each pair. The electric field can exchange energy with the fluid. An exact balance equation accounts for changes in the model’s energy measure, called shadow energy, due to rounding, limits on charge transfers and work by the external circuit. The largest fractional change in the 14 uniform runs was 3.377 × 10⁻⁷, below the limit of 5 × 10⁻⁵. In a separate [stress test](../runs/2026-12-25_magnetized_plasma.md#protocol-and-result) with zero magnetic field, one donor had only five electrons to give. It granted 2, 2, 1 and 0. The energy measure fell by 1/16. The balance equation accounted for the whole change.

An electron travels at most one link in a tick. Whether an electron arrives can depend on a field [four links from its destination](contracts/CONTRACT_LatticeEM_v0.4.md#3-crossings-circuits-and-locality). The model pairs links at a common starting point, holds ions fixed and allows external circuits. These tests address the stated grid dynamics. They leave total momentum with the apparatus, long runs and the accuracy of nonlinear plasma dynamics open.

An [independent implementation](../impl/lattice_em_magnetized_ref.py) of the magnetized rule matched all eight grids and the fingerprint at [9,757 checkpoints](../runs/2026-12-25_magnetized_differential.md). Its energy calculation agreed term by term over 8,205 steps. The comparison included the original 16 cases and 1,536 random starts. It left the original frequency measurements unchanged.

##### What changes when ions can move?

Pull electrons a little way from the positive ions and let go. The electric field pulls the electrons back. With the ions held still, the electrons must cover the whole gap. Free the ions and both groups move towards each other. They meet sooner. Make the ions heavier and their share of the motion shrinks.

[WB](../runs/2026-12-25_two_species.md) tested this recoil on a 12 × 3 grid. The [v0.5 rule](contracts/CONTRACT_LatticeEM_v0.5.md) starts from the v0.2 fluid. It omits the magnetic turn of v0.4. Each species can send only the tokens it held at the start of the step. The same transfers update both the inventories and the electric field. An ion crossing east contributes the opposite current to an electron crossing east.

| Ion mass in electron masses | Predicted frequency | Measured frequency | Predicted increase in s | Measured increase in s |
| --- | ---: | ---: | ---: | ---: |
| Held fixed | 0.355421202 | 0.355421201 | 0 | 0 |
| 16 | 0.366481963 | 0.366481963 | 1/128 | 0.007812500701 |
| 64 | 0.358217009 | 0.358217009 | 1/512 | 0.001953125323 |

Frequency here means the angle ω advanced per tick, in radians. The grid formula uses **s = 4 sin²(ω/2)**. At the chosen density the fixed-ion value of s is 1/8. For ions 16 times as heavy, add one sixteenth of that, or 1/128. Quadrupling their mass cuts this addition to a quarter. Apply that rule to s before converting back to frequency.

**Can a neutral squeeze start a wave?** Now crowd the two kinds of charge together in the same places. Their fields initially cancel. Turn on electron pressure and the electrons spread out. This sets up a field that pulls the heavier ions along. The [local plan](../runs/2026-12-25_two_species_REGISTRATION.md) predicted two rhythms at each of four wavelengths. In the slow **ion-acoustic mode**, both densities rise together. In the fast mode one rises as the other falls. With pressure off, the same starting pattern as case A2 stayed still for all 64 control ticks.

The [measurements](../runs/2026-12-25_two_species.md#frequency-measurements) found both modes at all four wavelengths. Across those eight frequencies and the three cold cases above, the largest error was **2.85 × 10⁻⁹ radians per tick**. The limit was 2 × 10⁻⁶. These finite waves leave the sound speed at arbitrarily long wavelengths unmeasured.

**How can the energy check pass when energy changes?** It asks whether the change in the model’s energy measure agrees exactly with the work due to rounding and limits on transfers. All 7,257 blocks passed that check, the matter impulse check and the separate charge counts. Each cell kept its starting Gauss residual. The largest fractional energy change across the seven frequency runs was 3.259 × 10⁻⁶, below 2 × 10⁻⁴. In a separate [one-tick control](../runs/2026-12-25_two_species.md#exact-checks-controls-and-limitations), a cell ran out of both species. Energy rose by **0.7353%**. The work equation accounted for all of it. The frequency runs’ drift limit did not apply to this control.

##### Can a walker detect flux inside a loop?

The first combined test (TC-AB-1) used the [two-dimensional quantum walk v0.2](contracts/CONTRACT_QuantumWalk_v0.2.md) on the same cells as a **static EM v0.1 snapshot**. In this Aharonov–Bohm test, two routes surround a patch of magnetic flux and meet again. A second, opposite patch lies outside the loop so the total flux on the periodic grid is zero. The electric and magnetic fields touching the routes and detectors are exactly zero, even before reducing values to quarter-turns.

How can the walker tell the difference? The [program](../src/simtheory/contracts/quantum_walk_gauge.py) prepares a phase on each oriented link from the magnetic grid. A phase rotates the pair of integers representing an amplitude by a multiple of a quarter-turn. The turns around this square add up to the enclosed flux modulo four. Preparing the links takes 20 neighbour rounds on this 12 × 10 grid. After preparation each hop reads just one link. The walker never reads the enclosed flux directly.

At tick 8 the paths meet in different direction channels. Looking only at the position then gives the same answer for every flux. Mixing the channels and taking one last step turns the phase difference into two observable probabilities. For the primary input K, [the prediction](../runs/2026-12-25_walk_aharonov_bohm_REGISTRATION.md) and [the software result](../runs/2026-12-25_walk_aharonov_bohm.md) at tick 9 were identical.

| Enclosed quarter-turns | D+ predicted | D+ observed | D− predicted | D− observed |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 8/12 | 8/12 | 4/12 | 4/12 |
| 1 | 10/12 | 10/12 | 2/12 | 2/12 |
| 2 | 4/12 | 4/12 | 8/12 | 8/12 |
| 3 | 2/12 | 2/12 | 10/12 | 10/12 |

**12/12 exact.** The three inputs K, X and Y each faced four flux settings. Both integer weights and their denominator matched in every case. No probability leaked to another position at readout. Total probability stayed one at every tick. Changing the local phase conventions consistently left all channel and position probabilities unchanged. This is **gauge invariance**. With both patches outside the loop the primary input gave its zero-flux result. With just one arm the two exits split evenly for every setting.

The predicted weights and the SHA-256 of the prediction file were posted in the task conversation before the first walk. The [timing record](../runs/2026-12-25_walk_aharonov_bohm.md#what-was-fixed-and-when) has no independent timestamp or pre-run Git commit. These are exact calculations in software. The [original circuit proposal](../runs/2026-12-25_walk_aharonov_bohm_IBM_PLAN.md) led to a [three-device simulation using input X](#can-one-qubit-reproduce-the-detector-switch). The [later Fez record](#what-did-the-fez-record-show) passed the count checks. Its provider origin remains unverified.

**The coupling in this first test goes one way.** The EM clock stayed at zero throughout the nine walk ticks. The four EM roots identify the four field snapshots. The next test advances both clocks.

##### Combined test 2. Does a single tick change the detector counts?

In [UA-1](../runs/2026-12-25_coupled_block.md), the walker takes two short routes across a 4 × 4 plasma grid. One arm crosses a link while the field is strong. The other crosses the opposite link a tick later, when the magnetic field has vanished. The two arms meet at tick 2. Their position alone cannot reveal the difference. At tick 3 they mix and separate, turning the difference in phase into an observable split.

One [coupled block](contracts/CONTRACT_CoupledBlock_v0.1.md) advances the plasma, updates the phases on the links and then moves the walker one step. The program accepts both new states together. Keep the same starting input X, charge +1 and route. Change only the time at which the walker reads the links.

| Links used for each hop | East weight | North weight | Chance of going east |
| --- | ---: | ---: | ---: |
| Newly updated | 2 | 2 | 1/2 |
| Frozen at injection | 0 | 4 | 0 |
| One tick old | 4 | 0 | 1 |

The detector counts are **exact integer weights**. Dividing by four gives probabilities for this input. No device sampled these exits. Every row sums to four, so checking the total alone would miss either timing mistake.

The [local plan](../runs/2026-12-25_coupled_block_REGISTRATION.md) set three starting inputs and four probe charges. All 12 predictions matched in both phase conventions, called gauges. One convention changes with time. Leaving out the corresponding rotation at the start of a hop also sent all the weight east in the example above. The hash of the plan was posted before the run without an external timestamp.

The [runner](../experiments/coupled_block_run.py) replayed 24 histories of four blocks each. All **120 joint roots** matched on replay, counting 24 starts and 96 updates. Each root commits to the EM state, probe charge, walk amplitudes, links and walk counters in a particular gauge. Different gauges can have different roots while all detector probabilities agree. Keep the ordered instructions separately. At tick 4 the seven EM grids had returned to their starting values. Both clocks and the walker had advanced.

**One-way coupling in test 2.** Only the electrons supply current. The energy check covers them and the field. The [coupling rule](contracts/CONTRACT_CoupledBlock_v0.1.md#2-one-atomic-block) requires the electric field on every link to be divisible by four at the start of each block.

##### Can a second program reproduce the same walk?

The author of the [clean-room implementation](../impl/coupled_block_ref.py) used the contracts, earlier EM material and the two experimental plans. The [work log](../runs/2026-12-25_coupled_differential.md#independence-and-scope) records that the author wrote the engine before loading the project modules and compared the programs through their public interfaces. The [predictions](../runs/2026-12-25_coupled_differential.md#predictions-frozen-before-execution) were hashed locally without an external timestamp.

The programs initially disagreed on [two details](../runs/2026-12-25_coupled_differential.md#discrepancy-log-and-proposed-wording). A permutation can say where each input goes or which input each output takes. A swap conceals the difference. A three-way cycle exposed it. Output direction d takes the post-mix channel P[d]. The other difference was the clock. Drift stops at 2⁶³ − 1. Plasma and the joint walk can step past that tick, up to 2⁶⁴ − 1. The reference program adopted these conventions. The project code and predictions stayed fixed.

Across [1,024 random cases](../runs/2026-12-25_coupled_differential.md#coverage), the final comparison matched every state and fingerprint within each phase convention. Across conventions it checked the required changes to links and amplitudes and identical EM fields. It also reproduced all **120 joint snapshots** from the changing-field walk and **13,324 plasma snapshots** from the earlier light experiment. That checks the histories used for the measurements. The comparison included no new frequency or decay-length fit. The [magnetic turn](../runs/2026-12-25_magnetized_differential.md), [mobile ions](../runs/2026-12-25_two_species.md) and [two-way walk](#can-a-second-program-reproduce-the-feedback) have separate comparisons.

##### Combined test 3. Can the walker change its own odds?

Suppose a wave travels out along two routes and returns along the same links. If the first crossing changes a link, the returning wave can feel its own earlier passage. We call that effect **backreaction**.

[CoupledBlock v0.2](contracts/CONTRACT_CoupledBlock_v0.2.md) gives the walker a current. On each link, subtract the charge crossing backwards from the charge crossing forwards. Use that difference to update the electric field. The hop just made used the old electric field to set the link’s phase. The new field can change the next hop. There is no circular dependence within a tick.

**Try the arithmetic.** In the [5 × 5 example](../runs/2026-12-25_walk_backreaction.md#why-the-detectors-changed), two waves meet at the origin. Add their amplitudes for the east exit and subtract them for the north exit. Square the answers to get the weights. Switching on the walker’s current changes the relative phase by half a turn. In the starting phase convention that changes a plus sign to a minus sign.

| What the walker supplies | Returning amplitudes at tick 2 | East at tick 3 | North at tick 3 |
| --- | --- | ---: | ---: |
| No current | 2 and 1 | (2 + 1)² / 50 = 9/50 | (2 − 1)² / 50 = 1/50 |
| Current from its crossings | 2 and −1 | (2 − 1)² / 50 = 1/50 | (2 + 1)² / 50 = 9/50 |

Where did the other 40 units go? They are elsewhere on the grid in both runs. These detectors see only a fifth of the total. The control keeps the walker sensitive to the field. Only its ability to supply current is switched off. The [local prediction](../runs/2026-12-25_walk_backreaction_REGISTRATION.md) held in vacuum and full-density plasma, for either sign of charge and in both phase conventions. The result is exact in this model.

**Try it in [lesson 9](../runs/2026-12-26_explorer_lesson9.md#what-changed-the-odds).** Open [Walker feedback](../viewer/explorer.html), make a prediction and reveal the two shares. Return to **2 Back** and switch modes. With feedback, the fields on the two return links are 32 and 8 after the first tick. The next hop rotates the waves by −8 and −2 quarter turns. Two full turns leave the first wave unchanged. Half a turn flips the sign of the second. That one sign accounts for both changes in the table.

**Can we see the change away from the walker?** On a 15 × 15 vacuum grid a packet moved east from (4, 6). Watch the magnetic field at (4, 6) on tick 2, then move the probe one row north per tick. At ticks 2 through 6 the [readings](../runs/2026-12-25_walk_backreaction.md#field-away-from-the-packet) were **256, 64, 16, 4, 1**. At x = 4, the magnetic field one row farther north still read zero on each tick. With the source off every reading was zero. We followed the edge of the disturbance. A probe that stays put would answer a different question about decay. A separate electric probe at (4, 11) read −1 on tick 6. That value can be stored, but the next step would have to divide it by four. The rule rejects that step and leaves the last state intact.

**What balances?** The [audit](../runs/2026-12-25_walk_backreaction.md#audit-and-replay) found zero error in local charge flow across 7,000 site updates. The net outward field matched the combined charge at all 8,300 site observations, including the starts. That charge includes a fixed opposite charge left behind where the walk began. All 108 snapshots from 20 histories replayed exactly.

The signed work explained the change in field and plasma energy on every one of the 88 blocks. In the moving example the energy measure divided by the electron mass **rose by 1,048,576 per tick**. The rule prescribes the route and holds the balancing charge and ions still. It supplies no corresponding account of the walker’s mechanical energy or of recoil by those supports. The electromagnetic field here is classical. The next version changes how the exchanges are recorded.

##### Can a second program reproduce the feedback?

Imagine checking the flow through a doorway. You can count people leaving one room or arriving in the next. The two counts should agree, even if people walk in both directions and the number in each room stays the same.

In [XE-1](../runs/2026-12-25_backreaction_ref.md), a second program counted departing charge. The project program counted arrivals. The author of the [clean-room implementation](../impl/backreaction_ref.py) worked from the written rules and fixed that program before reading the project code or tests. The [comparison plan](../runs/2026-12-25_backreaction_ref_REGISTRATION.md) specified 2,400 random histories and 20 histories from the original detector and packet tests. The programs agreed on every state, link flow and work calculation across **4,888 steps**. Including starting states, all **7,308 snapshots** matched.

For each snapshot the programs also compared three fingerprints, one for the field model and two for successive layers of the combined model. All **21,924 comparisons** agreed, and a fresh replay agreed again. Two implementations can share a misunderstanding of the written rule. This evidence applies to CoupledBlock v0.2 and these inputs.

##### Where did the energy go when one packet turned?

Send two small packets of opposite charge east on the same row of a 33 × 33 grid. Both supply current. As long as they stay together, their contributions cancel on every link and all fields stay zero. At tick 3 they reach a fixed point that can send one packet back west. **Predict what a detector just north of the track will read if we swap which packet turns.**

In [XA-1](../runs/2026-12-25_closed_system.md), the paths separated on tick 4. Two electric links changed. On tick 5 the first magnetic reading was **−4,194,304** when the positive packet turned. Turning the negative one gave **+4,194,304**. Across the track to the south, each sign reversed. Energy travelled outwards for either choice of turn.

**Which arrival would you time?** The [local registration](../runs/2026-12-25_closed_system_REGISTRATION.md) asks two questions. When does the first nonzero magnetic value reach each row? When does a radius calculated from the change in the whole magnetic pattern reach the same distance? Here are four of the twelve northern rows for the positive turn.

| Distance from track in cells | First nonzero tick | Magnetic reading then | Tick when the radius reaches that distance |
| ---: | ---: | ---: | ---: |
| ½ | 5 | −4,194,304 | 5 |
| 1½ | 6 | −1,048,576 | 7 |
| 5½ | 10 | −4,096 | 15 |
| 11½ | 16 | −1 | Beyond the run |

Each row’s first reading arrived one tick after the previous row’s and had a quarter of its magnitude. The [radius](#checking-the-reversal) grew by **half a cell per tick**, the long-wave speed of this grid. At 5½ cells, the first trace had already arrived five ticks before the radius reached the detector. Only six of the twelve radius crossings fell within the 16 ticks observed.

At each first arrival the program also measured energy flowing north across a line beyond the row. The flow was positive on all twelve lines for either turn. No charge crossed them. **Radiation** here means that the field carries energy away from the path. The packets continue to separate, so the result includes their later field. It cannot tell us how much came from acceleration alone or establish a radiation law far from the source.

**Who paid for the field?** [CoupledBlock v0.3](contracts/CONTRACT_CoupledBlock_v0.3.md) replaces the fixed opposite charge with a second walker. At the turn each packet’s work account decreased by half of the field’s gain. If an electron supply runs short, a separate entry accounts for how much charge actually moved. The program checks each cell’s change in energy against the work and energy crossing its boundary before adding up the box. All 49 steps passed across four histories, including a separate test with limited supply. All 53 snapshots replayed exactly.

**What does “closed” mean?** The v0.3 model keeps a total fixed by adding signed work entries to the staggered field and carrier energy. This energy measure, called *shadow energy*, can be negative. The **support** is the fixed steering apparatus and medium. Recording the push on it balances both components of momentum. The records describe the exchange and never steer a later hop. In [version 0.4](contracts/CONTRACT_CoupledBlock_v0.4.md), a body can move under the push and change what happens next.

**Try the other panel in [lesson 9](../runs/2026-12-26_explorer_lesson9.md#which-front-is-shown).** Select **Radiation front** and **Turn −**. Track the first reading in each new row. At x = 16 the last five come on ticks 12–16 and give **256, 64, 16, 4, 1**. The positive turn reverses the signs. Going straight leaves all readings zero. The single packet above gave the same five magnitudes on ticks 2–6. This panel uses the two-packet v0.3 turn.

##### What if the object that turns the packet moves?

Only the lighter body reached the second packet in time to turn it. In [YA-1](../runs/2026-12-26_recoiling_walker.md), the object is a neutral body called the **tag**. It turns one packet west and receives a push east. It can turn the second packet only if it gets to the right cell in time. The test changed just the tag’s mass between paired runs. Write K for the charge scale, 16,777,216. Follow the case where the positive packet turns first.

| Observation | Heavy tag, mass 64K | Light tag, mass 4K |
| --- | --- | --- |
| Tag on tick 4, after the same push | Within cell 16 | In cell 17 with the other packet |
| Second packet on tick 5 | Continues east | Turns west |
| First magnetic reading at (17, 16), tick 6 | −5,242,880 | −1,048,576 |

The [first changed electric reading](../runs/2026-12-26_recoiling_walker.md#registered-results) came on tick 5. The magnetic grids first differed one tick later. The light case has a smaller signal at this detector because the second packet has changed course. The rule for spreading a wave stayed the same. [All 88 first arrivals](../runs/2026-12-26_recoiling_walker.md#what-the-detectors-saw) matched the prediction. The factor of five applies to the first row only.

**Where did the rest of the push go?** The tag takes the push from the reversal. The field can transfer momentum elsewhere. Small neutral bodies called [grains](../runs/2026-12-26_recoiling_walker.md#where-the-momentum-went) receive that transfer locally. The tag pays for its increased speed from a finite supply of internal energy. The light tag spent the last of it on tick 5 and coasted through tick 16. The full energy tally and both components of total momentum stayed fixed. The [rule](contracts/CONTRACT_CoupledBlock_v0.4.md) still prescribes which packet turns and permits no mixing. It describes an active scatterer in a lattice model. It does not establish an elastic collision law or a law of radiation in free space.

##### Can another program reproduce the recoil?

A second program found the same motion and the same local transfers at every step. The author built the [clean-room model](../impl/recoiling_walker_ref.py) from the rule and the original test plan, then recorded its fingerprint before reading the production code. The author then wrote [separate encoders](../runs/2026-12-26_recoiling_walker_cleanroom.md#independence-and-evidence) for the inherited fingerprint formats. The comparison checked decoded values before fingerprints. Two wrong transfers could otherwise cancel in a box total.

[ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom.md#what-ran) covered the six original cases and 256 distinct seeded starts. Counting one initial snapshot per history, 849 steps gave **1,111 snapshots, 0 differences and 0 rejected histories**. The 88 first detector readings also matched. [The rerun](../runs/2026-12-26_recoiling_walker_cleanroom.md#claude-acceptance-rerun-2026-12-26-4-am-et) confirmed the result. These are valid examples lasting one to 16 ticks. The [questions for the next draft](../runs/2026-12-26_recoiling_walker_cleanroom.md#contract-clarifications-for-the-next-draft) explain choices such as which grain receives a push when two occupy the same cell.

##### Try the recoil yourself

A body that moves after the first impact can turn another packet. Open [10. Recoil](../viewer/explorer.html) offline and predict where the tag will land. [The lesson](../runs/2026-12-26_explorer_lesson10.md#try-it-offline) pauses at tick 2. The first kick moves the tag half a cell. The rule places a body exactly on that boundary in cell 5, where it meets the second packet.

| In the lesson | Moving body, v0.4 | **Freeze the body**, v0.3 |
| --- | --- | --- |
| Tick 2 | Waits in cell 4 | Waits in cell 4 |
| Tick 3 | Takes the kick and enters cell 5 | Stays in cell 4 |
| Tick 4 | Turns the second packet and reaches cell 6 | Misses the packet |

The switch selects a separate run at the same time. The smaller lesson example turns the second packet one tick earlier than YA-1. [The chart](../runs/2026-12-26_explorer_lesson10.md#how-to-read-the-chart) tracks both components of momentum and the change from each run’s own starting energy. [All 40 frames in seven examples](../runs/2026-12-26_explorer_lesson10.md#evidence-and-scope) agreed between Python and JavaScript, including the joint fingerprints. Whether the lesson improves a learner’s predictions remains open.

#### How a walk makes its own electric field oscillate

Pause [lesson 11](../runs/2026-12-26_explorer_lesson11.md#see-it-in-a-minute) at the first downward crossing of zero. Which way is the charge moving? **More charge still crosses east than west.** The flow continues through the moment of balance. That flow builds a field pointing the other way. Soon the charge slows, turns and heads back.

That is the motion we wanted to explain. In a plasma, charges can move relative to a background of opposite charge. Here a **quantum walk** carries the mobile charge. Each tick its paths meet, combine and split again. The electric field changes how the paths combine. Charge crossing from one cell to the next changes the field. We can switch off either effect and ask what survives.

The [standard cold plasma calculation](https://ocw.mit.edu/courses/22-611j-introduction-to-plasma-physics-i-fall-2003/75c75c5df51f8fba1b2a903fde937ddc_chap5.pdf) gives us a guide. With the positive charges fixed, four times as many electrons in the same space should double the frequency of a small oscillation. Each cycle would then take half as long. Could a walk do that?

##### Why did a four-tick rhythm fail the plasma test?

The walk could repeat every four ticks without any help from the field.

[XB-1](../runs/2026-12-25_walk_plasma.md) returned to **CoupledBlock v0.2**. It used a 4 × 4 grid with opposite sides joined, walk charge spread evenly over it, an opposite charge pinned at each site and no ordinary electrons or ions. Charge can circulate around this grid while every site keeps the same balance. The test therefore measured the fraction crossing a link in one direction minus the fraction going the other way, alongside the electric field.

| Starting change | What would count as evidence | What happened |
| --- | --- | --- |
| Apply an initial field representing a displacement | A continuing oscillation of flow and field | The field stayed constant. The net flow stayed zero. |
| Give the walk a small initial current | Feedback must change the flow, and higher density must raise the frequency | The flow repeated every four ticks at all three densities. The peak field grew ninefold at nine times the density. |

**Break the loop in two different places.** First let the walker move without supplying current to the field. The field vanished in the current test. The walk kept its four-tick beat. Then restore the source but make the walker insensitive to the field. The field oscillated again, and the walk kept exactly the same beat. The walker’s own mixing rule explains the repetition. Seeing a repeating electric signal alone would have been misleading.

**XB-1 verdict on the plasma signature (local registration) — FAIL.** At densities in the ratio 1:4:9, the [rule fixed before the run](../runs/2026-12-25_walk_plasma_REGISTRATION.md#locked-decisions) required a feedback-dependent oscillation with frequencies rising approximately as 1:2:3 in at least one of the two tests. The only resolved frequencies there were in the ratio 1:1:1. A separate three-hop example detected feedback with a different sequence of moves. Three hops cannot establish a period.

The plan predicted all the integer results, including the failure. Every sample and replay matched. **The software check passed and the plasma test failed.** The smallest changes in phase on these links come in quarter turns. Together with the integer charge required for 32 mixing steps, that kept this setup far outside the low densities needed to test the square-root law. [XB-1 could not test that limit](#checking-the-walk-plasma-decision). Could we get around those limits by putting the same charge in a wider box?

##### Why does a low average charge leave a strong interaction?

Picture a very long row with nearly every cell empty. Two paths still meet at one cell. Adding empty space reduces the average charge without changing how much charge those paths bring to the meeting.

[XB-2](../runs/2026-12-26_walk_plasma2.md#what-is-ruled-out) gives two reasons why the weak, smooth limit is inaccessible in CoupledBlock v0.2 and v0.3.

1. **Charge at the meeting.** The first time a walker’s own field changes a channel weight, two nonzero amplitudes from the same charge species must meet. Each brings at least two charge units because the mixer must be able to halve its charge scale exactly. That makes at least four locally. The proposed smooth, uniform oscillation requires at most 8/π units per site, less than three. An opposite charge can cancel this in the net balance. It cannot lower the amount needed by the responding species.
2. **Size of a phase step.** The field can change the relative phase of two paths only in quarter turns. Following more links still gives whole numbers of quarter turns. Even a large uneven box cannot turn that smallest jump into an arbitrarily small rotation of the two paths.

In the [wide-box check](../runs/2026-12-26_walk_plasma2.md#what-the-checks-found), a mean charge of 1/64 per sign hid 8 units at the mixer. Multiplying the incoming amplitudes by three raised the mean to 9/64 and the local charge to 72. Dividing the positive walk’s east and north arrival weights by the square of the amplitude multiplier gave (0, 4) in both runs. These short trials tested the response to a phase change. They measured no period.

**A counting error matters.** The [original plan](../runs/2026-12-26_walk_plasma2_REGISTRATION.md) predicted 6,144 comparisons costing at most two units. Only 3,072 qualified. The original numerical verdict is **FAIL**. After that miss the author recorded a [separate four-channel plan](../runs/2026-12-26_walk_plasma2_SUPPLEMENT_REGISTRATION.md) before running it. That check **passed**, with 12,288 low-cost cases in 110,592. The tests overlap. The [proof](../runs/2026-12-26_walk_plasma2.md#what-is-ruled-out) stands independently of the counts. It leaves open other collective effects from large local changes.

##### What changed with finer phase steps?

With smaller charge units and finer turns, quadrupling the charge per cell cut the time for one swing from about 113 ticks to 57. [XB-3](../runs/2026-12-26_walk_plasma3.md) used a separate rule, [RationalPhaseWalk v0.1](contracts/CONTRACT_RationalPhaseWalk_v0.1.md). It allows fractions of a charge unit and much smaller rotations of phase, the angle that controls how paths combine. The program stores the fractions as integers. Every cell of the 4 × 4 periodic grid sees the same electric field.

**Follow the first two steps.** The [first hop](../runs/2026-12-26_walk_plasma3.md#why-the-controls-matter) changes the phase while the net flow is zero. On the second hop, mixing the paths produces a current that reduces the field. The current continues as the field crosses zero. The reversed field then changes the flow. We measure a period by averaging the time between successive downward crossings of zero.

| Mobile charge per cell | [Predicted slow period](../runs/2026-12-26_walk_plasma3_REGISTRATION.md#prediction-independent-of-the-measured-record) | [Base period](../runs/2026-12-26_walk_plasma3.md#measured-periods) | Twice the phase resolution | Half the initial field |
| --- | ---: | ---: | ---: | ---: |
| 1/64 | 113.335–113.336 | 113.342318 | 113.342298 | 113.342260 |
| 4/64 | 56.514–56.515 | 56.510670 | 56.510666 | 56.510624 |
| 9/64 | 37.502–37.503 | 37.499560 | 37.499535 | 37.499466 |

**All periods are in ticks.** Each measurement at the lowest density was just above the predicted bracket. All six measurements at the higher densities were just below their brackets. The brackets bound a smooth approximation. The [pass rule](../runs/2026-12-26_walk_plasma3_REGISTRATION.md#decisions-fixed-before-execution) required each measured period to be within **1% of both endpoints**. Across all nine runs even the larger of the two differences was always below **0.0095%**. The complete field and velocity records also passed their checks. No parameter was fitted to these periods.

Why did every measurement miss the narrow bracket? A small, fast ripple from the walk’s mixing step rides on the slow plasma swing. A ripple can shift the instant at which a line crosses zero. [Gemini SV](../handoff/reviews/REVIEW_SV_XB3_Gemini_2026-12-26.md#1-period-derivation) proposed that explanation. [BC tested it](../runs/2026-12-26_spectral_xb34.md#does-the-faster-rhythm-explain-the-offset). Running the old timing method on a calculated signal with both rhythms reproduced the direction and size of the shifts. With only the slow rhythm, each uniform estimate came within 0.000019 tick of its theoretical period. This comparison leaves the original measurements in place.

**Could a rhythm in the walk alone explain this?** In [one control](../runs/2026-12-26_walk_plasma3.md#why-the-controls-matter), the field could turn the walk but the walk could supply no current to the field. In the other the field could no longer change the walk’s phase. All 18 controls kept a constant field. Each had a different velocity record from its connected partner.

**XB-3 PASS** covers these three densities and this uniform configuration. [The cost](../runs/2026-12-26_walk_plasma3.md#error-and-cost-accounting) grows with every step because exact fractions need more bits. A field that is identical everywhere tells us nothing about how fast a wave travels from one place to another. Three finite densities cannot establish the limiting square-root law. The earlier failure and the obstruction for CoupledBlock v0.2 and v0.3 still stand.

##### How does stripe spacing change the period?

**XB-4.** Picture a square sheet with opposite edges joined. Give the field a striped pattern across the diagonal. Watch the field rise and fall in each stripe. The stripes stay in place. That is a **standing wave**. Here the charge moves along the direction in which the field varies, so the motion is **longitudinal**. This is the sense in which we call it a Langmuir wave in the walk plasma.

[RationalPhaseWalk v0.2](contracts/CONTRACT_RationalPhaseWalk_v0.2.md) lets neighbouring cells feel different forces. Each cell on the 32 × 32 grid started with 9/64 unit of mobile charge. Going across the pattern, we could fit one repeat, two or three. We also started a new uniform case for comparison.

| Pattern | [Predicted slow period in ticks](../runs/2026-12-26_walk_plasma4_REGISTRATION.md#derivation-in-advance-of-measurement) | [Measured ticks](../runs/2026-12-26_walk_plasma4.md#prediction-and-measurement) | Compared with uniform |
| --- | ---: | ---: | --- |
| Uniform | 37.502–37.503 | 37.499979 | Baseline |
| One repeat | 37.800–37.801 | 37.799957 | Longer |
| Two repeats | 35.932–35.933 | 35.931893 | Shorter |
| Three repeats | 28.960–28.961 | 28.960941 | Shortest |

**XB-4 PASS.** The first change is the surprise. Going from a uniform field to the broadest stripes *slows* the motion. Making the stripes narrower speeds it up. [The plan](../runs/2026-12-26_walk_plasma4_REGISTRATION.md#gates-fixed-for-all-histories) required exactly this order and a period within 0.4% of **each** end of its prediction interval. The first three measurements fell just below their brackets. Only the last landed inside. Each estimate used two or three complete intervals in 136 ticks. The [uniform case](#checking-the-standing-waves) used a different starting pulse and timing method from XB-3. The digits let us check the calculation. They say little about longer runs.

**Why does one repeat take longer?** The field acts on the links between neighbouring cells. With a broad stripe, the pushes on either side of a cell reinforce each other a little less than they do in a uniform field. That weakens the pull back towards balance. A second effect comes from the way the walk itself moves across a changing pattern. It starts out weaker, then wins for two and three repeats. [Gemini SX](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md) checked [how these effects compete](#checking-the-standing-waves).

**A clock alone could get this wrong.** Imagine the right rhythm passing through the wrong cells. The test therefore compared the field and the flow of charge with their predicted values across the grid at each tick. Both patterns passed. In all eight trials with one connection cut, the field stayed fixed. The total field flowing out of each cell matched the enclosed charge exactly, even across a stripe boundary. This is [Gauss’s law in a case where the answer varies by cell](../runs/2026-12-26_walk_plasma4.md#controls-and-exact-identities).

**What was known, and what did we learn?** In the ideal cold, unmagnetized plasma with fixed ions, the longitudinal frequency is independent of stripe spacing. [Hutchinson, chapter 5](https://ocw.mit.edu/courses/22-611j-introduction-to-plasma-physics-i-fall-2003/75c75c5df51f8fba1b2a903fde937ddc_chap5.pdf) derives that result and treats light separately. [Arnault and Debbasch (2016)](https://arxiv.org/abs/1508.00038) already showed how a walk’s conserved current can couple to a discrete electromagnetic field. Here we found why our original rule failed, changed its charge and phase steps, and predicted the change of direction in the period for this particular walk. [The calculation](#checking-the-standing-waves) depends on how the paths combine on this grid. We have measured neither the speed of a travelling pulse nor the effect of temperature.

##### Does the whole wave tell us what happens at one link?

[BC](../runs/2026-12-26_spectral_xb34.md) asked two questions about the same XB-3 and XB-4 records. First, could a clock separate a small, fast ripple from the slow swing? Then, if we start with the opposite push, does *every* reading change sign?

**P1 PASS.** Fitting both rhythms together put 13 of 13 slow periods inside their predicted ranges. Counting crossings or peaks had put just one there. The new fit also recovered all 13 fast rhythms. All 26 disconnected fields remained constant. [The old tests](#checking-the-standing-waves) used wider tolerances and still pass.

**P2 FAIL.** Pick one link and add the readings from the two opposite starts. Exact reversal would give zero at every tick. For one, two and three repeats the sum first differed from zero at tick 3 on x link 0. When both connections were on, the field and velocity each missed in all three patterns. Turning feedback off kept the field fixed but left the velocity mismatch. Turning the phase kick off gave exact reversal for both readings. That makes [six failed pairs out of 39](../runs/2026-12-26_spectral_xb34.md#what-reversed-when-the-pulse-changed-sign).

Think of a crest centred on a site. One link arrives from the left and a second leaves to the right. Reflect the picture about the crest. The links exchange places. That tells us where to look for a reading of the opposite sign. Comparing reflected partners gave **39/39** exact reversals. Measuring the strength of the original pattern over the whole grid also gave **39/39**.

**[CE-1 PASS](../runs/2026-12-26_sign_symmetry.md).** For these ripples, a shift of half a wavelength puts each crest where a trough was. Any odd number of half wavelengths does the same. It gives the same starting pattern as reversing the pulse. The walk follows the shifted pattern exactly. Reflection gives another way to pair the links because these starts are symmetric about the crest. A uniform push hides the difference between a link and its partner. A striped push exposes it on the third hop. The [derivation](#checking-the-mirror-links) predicts the size and sign of that difference. BC required the same link throughout, so **BC strict remains FAIL**.

##### How far does light reach?

In XB-4 the field and the charge flow pointed along the direction in which the pattern varied. Now turn the push sideways. A wave can advance along one diagonal while the field shakes charge along the other. That makes it **transverse**. The [earlier plasma experiment](../runs/2026-12-25_light_in_plasma.md) used an electron fluid. In [RationalPhaseWalk v0.3](contracts/CONTRACT_RationalPhaseWalk_v0.3.md) a walk carries the charge on the same grid as the electric and magnetic fields. Each affects the other.

**How far apart are two stripes?** Join the cells with the same sum of coordinates, x + y. Step one cell east. You reach the next stripe, but only part of your step carried you across the stripes. The perpendicular distance is 1/√2 cell. Two such gaps span one square’s diagonal. This is the distance scale for the decay lengths below.

**[XB-5 PASS](../runs/2026-12-26_walk_light5.md).** Start with the fields at rest. Drive the grid once below and once above the predicted cutoff frequency at each density. Below cutoff, the field still oscillates near the source. Its amplitude fades with distance. This is an **evanescent** wave. Its decay length is the distance over which a single decaying contribution falls to about 37% of its initial amplitude. The grid wraps around, so the fit includes the contribution arriving from the other side.

| Mobile charge per cell | Predicted decay length | Measured decay length | Above cutoff |
| ---: | ---: | ---: | --- |
| 4/64 (s = 2) | 6.4213 cells | 6.4214 cells | Peaks advanced |
| 9/64 (s = 3) | 3.4599 cells | 3.4602 cells | Peaks advanced |

At the same low drive the field penetrated farther in the thinner plasma. At the higher drive, peaks advanced in the preferred direction at both densities. In each case the backward wave had less than one quarter of the amplitude of the forward wave. [These checks](../runs/2026-12-26_walk_light5.md#driving-the-medium-from-rest) distinguish moving peaks from a pattern pulsing in place. A [separate experiment](#what-happens-when-we-turn-the-wave) tracked a packet. Energy flow remains unmeasured.

A separate [standing-wave check](../runs/2026-12-26_walk_light5.md#standing-waves) tested three spacings at each density. All six frequencies agreed with the grid prediction to within 0.0047%, well inside the 0.5% limit. Breaking either connection recovered the vacuum fields. Charge still moved when its feedback was disabled. With the field’s steering effect disabled, the measured walk current vanished.

[The calculation](#checking-transverse-light) covers one direction and one branch of the waves on a finite grid. To isolate the drive, the analysis used the model’s own predictions of how the grid rings after switch-on. The two drives tested opposite sides of the predicted cutoff. Locating the threshold by scanning many frequencies remains a separate question.

**Why do we need a model to hear the beat?** Switching on the source also sets the ring vibrating at its own frequencies. In this calculation the ringing persists. For each spatial pattern we fit the source rhythm and three predicted free rhythms to 128 readings. Only the fitted source part goes into the distance test. The spatial fit then has to find the decay length or travelling wavelength and direction for itself.

##### What happens when we turn the wave?

**[XB-6 PASS](../runs/2026-12-26_walk_light6.md).** Draw two arrows from the same point. Both go two cells east. One goes a cell north, the other a cell south. Now use the arrows to set the directions of two wave patterns with equal spacing. How often does the electric field swing back and forth at a fixed place?

| Direction at 4/64 charge per cell | Predicted angular frequency | Measured angular frequency | Along-wave field as a fraction of sideways field |
| --- | ---: | ---: | ---: |
| Northeast | 0.461528 | 0.461620 | 7.3% |
| Southeast | 0.471045 | 0.471045 | 27.3% |

Frequencies are in radians per tick. The last column compares root mean square field amplitudes at the starting wavelength. Both electric fields started perpendicular to the direction of travel. As the walk moved charge, part of the field came to point along the wave. The size of that part depended on the direction.

The walk mixes east with north and west with south. Reflecting the wave changes its orientation relative to those fixed pairs. When we cut either connection between the field and the walk, the mirror patterns kept time together. With both connections active, the measured difference was **0.009424671 radians per tick**, within 1% of the predicted difference. The [calculation](#checking-the-turned-waves) also predicts what the short recording does to the estimate. The result concerns this grid, mixing rule and starting state.

**How fast does a group of waves travel?** Combine nearby wavelengths to make a short packet. A crest can move through that packet, so following a single crest can give the wrong speed. We tracked the centre of the squared electric field after the source stopped. On the diagonal, the change of frequency with wave number predicted a **group velocity of 0.4689 cells per tick**. The centre moved at **0.4682** with both connections on and **0.4960** with either connection off. The test leaves open how quickly a first disturbance reaches a new site.

**What if we push twice as hard?** In a linear response, dividing by the starting pulse height would make the two traces coincide. We compared a smooth nonlinear turn with its linear approximation after that division. At both 4/64 and 9/64 charge per cell, the difference grew by a factor of **four**. The actual walk also rounds each turn. Its total difference from the linear prediction shrank in these two trials. The [three-way comparison](../runs/2026-12-26_walk_light6.md#separating-the-amplitude-effects) separates the effects.

##### Which mirror changes the wave?

**[DB PASS](../runs/2026-12-26_walk_light_chiral.md).** Draw a square and join the arrows pointing east and north. Join west and south as well. A diagonal mirror preserves those pairs. A horizontal mirror would join east to south. The square grid alone treats all these reflections alike. The rule that mixes directions, often called the **coin**, distinguishes them.

A wave pushes on charge. Which arrivals mix determines where the charge goes next. That current changes the field in return. Reflecting the pattern can change the strength and timing of this response. A half turn still preserves the pairs, so reversing both coordinates gives a tie. Both diagonal mirrors also survive. This is a dependence on orientation, called **anisotropy**. It gives no evidence for an intrinsic handedness or for different speeds going forwards and backwards.

The [test](../runs/2026-12-26_walk_light_chiral_REGISTRATION.md) used 40 signed directions at two densities, with the effect of the field on the phase switched on and off. The calculation predicted which patterns would tie and which would split. At two orientations the faster member of the pair switched as the density rose. With the phase response off, the differences vanished to numerical precision. The [derivation](#the-mirror-calculation) also explains why two fits to the same 65 samples give slightly different numbers.

##### Can a small wave grow?

**[EA PASS](../runs/2026-12-27_walk_instability.md).** Start with a weak striped pattern. If the moving charge reinforces it on each swing, the pattern can grow. To tell growth from an ordinary swing through zero we fit several oscillations together. The rate below is the natural logarithm of the amplitude multiplier per tick. For example, a rate of 0.05391 means multiplying that part of the wave by about 1.055 each tick.

| Pattern | Charge per cell | [Target](../runs/2026-12-27_xb6_linear_instability_map_REGISTRATION.md) | Integer simulation | Ticks in fit |
| --- | ---: | ---: | ---: | ---: |
| U1, 12 cells per cycle along x | 4/64 | 0.05391 | 0.05391448 | 0–82 |
| U2, 16 cells along x | 4/64 | 0.04619 | 0.04619220 | 0–94 |
| U3, 8 cells along x | 9/64 | 0.07133 | 0.07133223 | 0–63 |
| C1, northeast control | 4/64 | Below 0.005 | 0.00000216 | 0–400 |

What kind of growth is this? The resting walk carries two equal, opposite streams along the diagonals, and growth is strongest across them. [Gemini's review](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md) names the closest continuum analogue as the oblique or current-filamentation instability of counterstreaming cold beams (classified by [Bret, Gremillet and Dieckmann, 2010](https://doi.org/10.1063/1.3514586)), not the Buneman instability, since there is only one moving species. In a cold beam, growth at ever longer wavelengths with a rate falling toward zero is expected, because nothing thermal cuts it off. This label is a reviewer's reading, not a test we ran, and the saturation of the growth has not been simulated.

The three growth rates had to fall within 10% of the targets. Each did. Cutting either connection made the fitted growth zero to eight decimal places. In one control the charge could move without changing the field. In the other the field could no longer turn the walk. The two controls gave identical electric and magnetic histories.

**How common is growth?** The [smooth calculation](#checking-growth-on-the-grid) first appeared to show growth in most patterns. A numerical error inflated that count. At densities 1/64, 4/64 and 9/64, the corrected shares on the finer grid were **9.40%, 17.73% and 25.64%**. These percentages describe sampled wavelengths and directions. The integer simulation tested just the four rows above.

The three growing runs stopped before the next link angle would reach 0.0035 radian. They leave the eventual size of the waves unknown. The small fitted rate for C1 clears the limit during observation. It cannot guarantee that the control remains bounded forever. **One hypothesis** is that the interaction between two oppositely moving groups drives the growth of U1–U3. Establishing the mechanism would require another test.

##### Why did the walker miss the turn?

**[XB-7 original FAIL](../runs/2026-12-26_walk_landau7.md).** This experiment supplied a uniform magnetic field and allowed exact phase changes finer than the v0.3 wave setup permits. In the original rule H, a walker starting in the east–north pair adds one to x + y on every hop. Going through a periodic boundary still counts as a step forward. West–south always subtracts one. If the pairs have equal weight the centre must stay on a line of constant x + y. If the weights differ it drifts. Neither case can trace a closed circle.

At 1/16 of a flux quantum through each square, two frequencies measured after a single eastward launch gave a beat of 32.08 ticks. In a [separate test](../runs/2026-12-26_walk_landau7_REGISTRATION.md#packet-tests) with both east and north present, the plan predicted that the centre would keep moving away. At tick 32 it was 22.627417 cells from the start, far outside the 0.1-cell allowance. A detector can see a repeating pattern while the packet keeps moving away. H also failed the test for nearly flat frequency bands.

**Turning orbit PASS.** Rule G uses a four-way Grover mixing step and labels an arrival by the direction it came from. We prepared a combination of two levels whose difference in frequency predicts a period. A fit to the centre’s motion received the positions alone.

| Flux per square in units of one quantum | Period predicted in ticks | Period measured in ticks | Fitted radius in cells |
| ---: | ---: | ---: | ---: |
| 1/16 | 19.7378021 | 19.7378021 | 1.226071 |
| 1/32 | 27.6335994 | 27.6335999 | 1.726918 |

The result applies to these prepared states in finite boxes. The launch selected two levels deliberately. Whether a generic packet circles remains open. A [separate six-tick test](../runs/2026-12-26_walk_landau7_feedback_REGISTRATION.md) let the **original** paired walker affect the field. The first hop changed the field. Compared with the control that switched off the induced phase, both density and electric field first differed on tick three. The [longer XB-9 test](#who-supplied-the-energy) used the four-way turn and kept the uniform magnetic bias.

**Why the overall FAIL stands.** A separate requirement said the frequency polynomial would have ordinary integer coefficients. At flux 1/8 one coefficient is 72 − 8√2. Keeping exact integer weights for terms involving roots of unity handles such numbers. The [corrected test XB-7C](../runs/2026-12-26_walk_landau7_coefficients_REGISTRATION.md) was frozen separately before computing the spectra. All seven fluxes failed the original requirement and passed the correction. [DF](../runs/2026-12-26_walk_magnetic_ref_ERRATA.md) independently reproduced 3,864 transport steps. It checked how states advance, leaving the interpretation of the orbit to the motion test.

##### What makes the circle drift?

**[XB-8 PASS](../runs/2026-12-27_walk_crossed8.md).** Keep the turning rule and point the magnetic field out of the grid. Turn on an electric field pointing east. The packet still circles, but the centre of the circle moves south. It is like tracking a point on a rolling wheel. The point rises and falls as the wheel travels. Following one short piece of that path can give a poor estimate of the motion of the whole wheel. The drift itself is not new: [Arnault and Debbasch (2016)](https://arxiv.org/abs/1508.00038) recovered E × B drift and Bloch oscillations for a two-dimensional walk in crossed fields in the weak-field limit. What XB-8 adds is an exact-integer, two-gauge ledger version with a registered numerical target, checked by a [clean-room second implementation](../runs/2026-12-27_FB_cleanroom_ERRATA.md) with zero differences ([Gemini review](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md)).

| Applied change on the 16 × 16 grid | Predicted northward velocity | Measured northward velocity |
| --- | ---: | ---: |
| Eastward drive, outward magnetic field | −0.062500 | −0.06115253 |
| Double the electric drive | −0.125000 | −0.12136230 |
| Reverse only the electric drive | +0.062500 | +0.06142970 |
| Reverse the magnetic field and circular preparation | +0.062500 | +0.06115308 |

Speeds are in cells per tick. Negative means south. A fifth crossed-field case on a 32 × 32 grid gave −0.12230895 against −0.125. All five and four controls passed. The worst error in full-window sideways speed was **2.91%**. [How we average](#measuring-the-drift) matters. The tests use imposed fields and do not establish an exact drift law, a continuum limit or the behaviour of a real particle.

##### What did the second walker check?

**[FB PASS](../runs/2026-12-27_FB_cleanroom_ERRATA.md).** Two walks can give the same probabilities while their underlying numbers differ. For instance, reversing the sign of every amplitude leaves its square unchanged. FB compared the actual integers, including zeros. The [second program](../impl/walk_crossed_ref.py) sends values out from each site. The original collects them at their destination. The builder fixed the new program before reading the original code. Each program prepared its own start and advanced without copying its partner.

Both used two equivalent ways of writing the same fields, called gauges. For each gauge there were seven runs of 120 steps and two of 168. Across both gauges that gives 18 starts, **2,352 transitions** and 2,370 states. All **576,454,656** integer coefficients agreed. Changing gauges also gave the expected transformation on all 1,185 paired states. All 24 deliberate changes produced unequal numbers, including an error introduced on the very last hop of a 120-step run.

This is an independent check of the discrete motion. The test used the original analysis for the drift. [Gemini TI](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md) cautions that several errors can offset one another, and the two runs with the same field ratio changed more than grid size. [The measured speeds](#measuring-the-drift) cannot tell us how fast the error would fall on finer grids.

##### How fast did the drift error fall?

**[XB-8b registered FAIL](../runs/2026-12-27_walk_crossed8b.md).** Keep the electric and magnetic settings in the ratio 1 to 8. The centre should move south by one cell every eight ticks. Halve both fields between runs in each series. If the error falls by a factor of four each time, the exponent is 2. The [local plan](../runs/2026-12-27_walk_crossed8b_REGISTRATION.md) predicted an exponent of 1.5. It required a steady fall and an exponent between 1 and 2 inclusive in **both** series.

| Magnetic setting b, in units of 1/256 turn | 64 | 32 | 16 | 8 | Fitted exponent |
| --- | ---: | ---: | ---: | ---: | ---: |
| Box width in cells, growing series | 4 | 8 | 16 | 32 | — |
| Drift error, growing box | 73.497% | 45.473% | 2.917% | 2.145% | 1.925902 · PASS |
| Drift error, fixed 32 × 32 box | 112.159% | 36.389% | 2.883% | 2.145% | 2.078374 · FAIL |

An error over 100% means the centre went north. The two rows share their last measurement. They use the planned windows of 10, 14, 20 and 28 ticks. With a common window of 28 ticks, the error grew at the last step in both series. The apparent rate depends strongly on the middle step. These data do not establish how the error scales on arbitrarily fine grids.

**What changed the answer?** With the magnetic setting and box width both at 16, changing the packet width to 0.8, 1 or 1.25 times its reference value gave errors of 3.95%, 2.92% and 5.18%. At the reference width, doubling the box changed the velocity by just −0.00004226 cell per tick. The [separate error checks](#measuring-the-drift) caught eight misses in eleven matched cases. The original XB-8 result still applies to its own launches.

**Control with the magnet off.** Start with an asymmetric plane wave that already carries current. Reversing the electric drive reversed the early change in that current. A search using only the measured currents found a period of 256 ticks for either drive. With no drive, the current stayed steady within tolerance. A period in the current alone does not imply that the whole state repeats.

**[Why the rate failed](../runs/2026-12-27_XB8b_DIAGNOSIS.md).** Imagine timing a cyclist who circles on a moving platform. Stop the clock partway through a lap and some of the apparent drift comes from where the cyclist finished. At the weakest field, the timing of the last observation contributed 1.505 of the 2.145 percentage points of error. At stronger fields the main problem was a predicted cancellation that broke down. The [detailed calculation](#measuring-the-drift) separates the two effects. The **XB-8b FAIL** stands.

##### Could we predict which way the packet would go?

**[XB-8c PASS](../runs/2026-12-27_walk_crossed8c.md) for nine observation windows.** At the same field settings, the centre travelled south in a box four cells wide and north in one eight cells wide. Both directions were predicted. The simple target for both was one cell south every eight ticks.

| Box width | Predicted vertical speed | Measured vertical speed | Direction |
| ---: | ---: | ---: | --- |
| 4 cells | −0.028734 | −0.028788 | South |
| 8 cells | +0.022039 | +0.021993 | North |

Speeds are in cells per tick. Both examples use magnetic setting 64 and a 10-tick window. The calculation kept the slow beats that survive averaging. It used the prepared packet, the size of the grid and the planned observation times. The authors fixed the [test](../runs/2026-12-27_walk_crossed8c_REGISTRATION.md) and [recorded their forecasts](../runs/2026-12-27_walk_crossed8c.md#freeze-and-execution-record) before measuring the full integer walk.

For each window the test asked for the signed drift error and two contributions to it. All **27 of 27** forecasts met the tolerance of 0.005 times the target speed. All seven planned comparisons passed. Six launches supplied the nine windows, so several readings share the same history. This result gives no general rate for ever weaker fields.

[Gemini TO](reviews/REVIEW_XB9c_XB8c_Gemini_TO_2026-12-27.md) confirmed that the team made these forecasts before running the six launches. The calculation kept selected frequencies of the known rule and fitted no parameters to the observations. [One small deviation](#measuring-the-drift) was about 47% larger in the forecast than in the data. A future test could flag such relative errors while keeping this test’s absolute limit intact.

##### Who supplied the energy?

**[XB-9 FAIL, 0 of 2](../runs/2026-12-27_walk_radiate9.md).** We launched the two circling packets from XB-7 on a larger grid, 96 cells on a side. The magnet stayed on. We ran each packet twice for 124 steps. In both runs the moving charge made an electric and magnetic disturbance. In the **one-way control** the walker ignored that disturbance. With **feedback on**, the electric field could change which paths reinforced one another on the next steps.

**Did the walker feel its own field? Yes.** At flux 1/16 the first change to a link came on step 11. The charge pattern and electric field first differed from the control on step 12. At 1/32 those steps were 16 and 17. This happened locally, before a wave could get to the outer probes and back. The stationary charge used to balance the launch also contributes to the field.

**Did a wave travel out?** Four probes 24 cells from the launch centre saw energy flow outward on average. To time the wave, we took the first of two consecutive ticks above or at a quarter of the late signal’s root mean square strength. The threshold was crossed 16 ticks later at 24 cells than at 16 cells in both feedback runs. Much smaller signals appeared earlier. The strongest distant frequencies came within 3.37% of the original XB-7 frequencies. Those targets were fixed before feedback changed the paths. A peak near an old target cannot show that the field kept pace with the new motion.

| Test with feedback | Flux 1/16 | Flux 1/32 |
| --- | ---: | ---: |
| Fitted orbit frequency below the fixed target, 8% allowed | 27.72% · FAIL | 13.96% · FAIL |
| Mean radius below its reference, 25% allowed | 27.00% · FAIL | 11.58% · PASS |
| Threshold crossings 16 and 24 cells out, allowed ticks 24–40 and 40–56 | 24 and 40 · PASS | 21 and 37 · FAIL |
| Both opposite probe pairs below −0.5 correlation | East–west −0.4848 · FAIL | Both PASS |
| All radiation conditions together | **FAIL** | **FAIL** |
| Local feedback detected | PASS | PASS |
| Predicted fall in the signed walker measure | **FAIL** | **FAIL** |

Only the 1/16 one-way control passed every radiation condition. The 1/32 control had the same early arrivals as the feedback run. Four probes sample the wave at points. To measure how much energy escapes a region we would have to add up the flow around its entire boundary.

**Where did the energy come from?** The [plan](../runs/2026-12-27_walk_radiate9_REGISTRATION.md#energy-test-and-prediction) picked a signed measure K for the walker. It asked whether the change in K with feedback, minus its change in the control, would be less than −10⁻⁹ at step 124. K stayed exactly constant in the controls. With feedback both differences were positive.

| Change from launch to tick 124 with feedback | Flux 1/16 | Flux 1/32 |
| --- | ---: | ---: |
| Walker measure K | +0.05456182 | +0.00880876 |
| Field energy above the fixed background | +4.47107622 | +4.24865559 |
| Support account | −4.52563804 | −4.25746435 |
| Sum before rounding | 0 exactly | 0 exactly |

At 1/16, stopping at tick 31 would have given the opposite sign. The plan set the endpoint at tick 124. The smaller orbit radius also cannot stand in for an energy measurement. The **support** records exchanges with the prescribed apparatus and has no motion of its own. Its balance can fall as both other accounts rise. The [accounts balance](#the-energy-test-in-xb-9) for either sign of the change in K. The positive sign fails the registered test. It cannot establish a gain in mechanical energy.

In the original experiment the two gauges agreed on 500 paired states, including the starts, across 992 transitions. They describe the same four histories in two conventions. The [ledger now replays this rule](#how-do-we-check-a-radiating-walk). A [separate experiment](#how-much-energy-crossed-the-squares) measured flow around two complete boundaries with feedback off. [XB-12](#can-the-walker-pay-for-the-wave) then separated mechanical energy from the apparatus and tested the first unsupported step.

**Why the prediction was ill-posed.** [Gemini TK](../handoff/reviews/REVIEW_TK_XB9_Gemini_2026-12-27.md) raised a P0 about the prediction. K measures a phase relation between the packet and its next step. Two states with the same motion can have different phases. The [diagnosis](../runs/2026-12-27_XB9_DIAGNOSIS.md) also found that the support account can supply the field’s entire gain. Even when the walker ignored its own field, the field gained 5.87468023 and 4.55209325 at the two settings while K stayed fixed. The support balance is a record of work. The model sets no limit on how far it can fall.

**Did the packet slow down?** The fitted frequencies fell by 27.72% and 13.96%. The fit gives more weight to parts of a distorted orbit farther from its centre. At flux 1/32, counting the turns directly gave 0.0365256 turn per tick with feedback and 0.0361878 without. The packet actually completed slightly more turns with feedback. A lower fitted frequency alone cannot show energy loss.

##### What if we change only the starting signs?

**[XB-9b PASS for energy attribution](../runs/2026-12-27_XB9_DIAGNOSIS.md).** Picture the grid as a checkerboard. Reverse the sign of every starting amplitude on the dark squares. Leave the starting links unchanged. Let both packets drive their own fields. The new packet starts with the same weights. Every hop changes square colour. The [new prediction](../runs/2026-12-27_walk_radiate9b_REGISTRATION.md) was that the current, orbit and field would still match at every tick, while the change in K would reverse exactly.

| Flux per square | Change in K, original | Change in K, alternate signs | Field gain in either run | Matching times |
| --- | ---: | ---: | ---: | ---: |
| 1/16 | +0.05456182 | −0.05456182 | 4.47107622 | 125/125 |
| 1/32 | +0.00880876 | −0.00880876 | 4.24865559 | 125/125 |

The prediction held at both fluxes from launch through tick 124. Both controls passed, and the tests caught all 14 planted faults. The earlier tracks were already known. The new test predicted the relation between the two preparations. It did not change the original rule or the original score. **XB-9 remains FAIL, 0/2.** Reversing the inequality would just select the other packet.

##### How much energy crossed the squares?

**[XB-9c registered FAIL](../runs/2026-12-27_walk_radiate9c.md).** Put a square fence around the orbit and a larger one beyond it. Count energy flowing out as positive and energy flowing in as negative. The difference between the two totals tells us how much energy stayed between the fences or went into work there. A small difference alone cannot tell us how large either contribution was.

The source followed one prescribed orbit. We let it drive the field without letting that field steer it back. For each charge we measured the transverse part of the field, after removing the part associated with charge buildup and the spatial average. From step 102 through 180 every side of each square had positive net outward flow. The squares extended 22 and 30 cells from the centre along each axis.

| Mobile charge | Energy out at radius 22 | Energy out at radius 30 | Projected work magnitude between squares | Maximum allowed |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 0.700498 | 0.710261 | 0.010203 | 0.008867 |
| 3 | 1.576119 | 1.598087 | 0.022956 | 0.019951 |
| 4 | 2.801990 | 2.841043 | 0.040811 | 0.035468 |

The flow and work columns give totals over 79 steps in the model’s energy units. The [plan](../runs/2026-12-27_walk_radiate9c_REGISTRATION.md) allowed work equal in magnitude to one average step of the inner flow. In each row the magnitude of the work reached **1.15064 times that allowance**. The change in stored energy and the difference between the two flow totals both passed their own limits. All conditions had to pass.

Doubling the charge quadrupled the measured flow. This checks the field calculation because the field responds linearly to the same path and the flow uses a product of two fields. The three rows share a source. They establish outward transport at these distances. They leave open how much escapes at great distance and whether a freely moving charge slows down. [Why the work limit failed](#why-did-the-work-limit-fail) explains how the analysis can assign work to a region where very little charge moved.

##### What if we stop the current?

**[XB-9d INVALID](../runs/2026-12-27_walk_radiate9d.md).** Let the walker drive the field for 39 ticks, about two turns. Then hold every charge still. The electric and magnetic fields remain. With no further current anywhere, we can ask how much of the pulse crosses squares 52 and 68 cells out and how long it takes to travel between them. The integer walker supplied the inputs. A separate numerical observer followed the fields on a 544 × 544 grid.

To test whether the turning mattered, the control applied the same time-averaged current at every tick of the drive. It moved the same net charge. We expected it to leave at most a tenth as much energy near the orbital frequency as the turning source did. The [source calculation](../runs/2026-12-27_walk_radiate9d.md#a-forecast-already-missed-before-the-stop) gave **0.039130 ÷ 0.129031 = 30.33%**. Both energies use the same normalization by charge squared. This forecast missed before either receiver could affect the answer.

**Why the run stopped.** Averaging put the most distant part of the final current into the very first tick. The [plan](../runs/2026-12-27_walk_radiate9d_REGISTRATION.md) required an exactly quiet strip two cells wide at the boundary. The control reached that strip. The first current could already extend 47 cells from the centre. The safety bound required 47 + 255 + 2 < 272, which fails. A later [reconstruction](../runs/2026-12-27_walk_radiate9d.md#why-the-guard-failed) places first contact at tick 226. That contact alone cannot establish that a periodic image reached either detector.

The completed turning cases recorded about 99.999% and 99.992% of the predicted pulse energy at the two squares. These are partial diagnostics. The program stopped before reporting a delay or testing a fitted exponent. A separate static control after the stop and 21 detected test faults cannot qualify the run. The registration allowed one attempt. A new design must address both the control’s reach and its frequency content. Neither experiment establishes mechanical damping.

##### Why did more energy cross the outer square?

**[XB-9e registered FAIL](../runs/2026-12-27_walk_radiate9e.md), local freeze.** Count the energy that crosses two boundaries during the same interval. Even if no charge moves between them, the counts need not agree. Energy in the field there at the start can leave before the end.

JA replaced the spreading walker with a charge driven around a 20-site ring once every 20 ticks. At each link the observer subtracted the known electric field of stationary charges. The current stayed local. Both the original and corrected fields satisfied the energy balance. The stationary control gave zero flow on every side. The boundary stayed quiet on all 960 transitions.

For the four cycles from step 161 through 240, let the two flow counts be positive outwards. The inner count minus the outer count equals the change in stored energy plus the work done on current between them. That work was exactly zero. Here are the corrected counts for charge 4, rounded after the decision.

| Square radii in cells | Flow out of inner square | Flow out of outer square | Change in stored energy | Excess over inner flow | Pair test |
| --- | ---: | ---: | ---: | ---: | --- |
| 22 to 30 | 1.000435 | 1.016003 | −0.015568 | 1.5561% | PASS |
| 22 to 38 | 1.000435 | 1.064718 | −0.064284 | 6.4256% | FAIL |
| 30 to 38 | 1.016003 | 1.064718 | −0.048716 | 4.7948% | FAIL |

The [plan](../runs/2026-12-27_walk_radiate9e_REGISTRATION.md) allowed at most 0.025 energy units **and** at most 2.5% of the inner flow. The same two pairs failed at charges 2 and 3. The outermost flow also fell 6.233% between the first and second halves, above the 4% limit. At that square only the north probe captured the required 90% of the magnetic signal in the predicted waveform. Two pair failures, one decline and three probe misses at each of three proportional drives give **18 correlated misses**.

All 36 corrected side totals were positive. Doubling charge quadrupled flow, as expected for a linear field. The delayed signals agreed better than the simultaneous ones, but a repeating source measures phase only up to whole cycles. These observations establish outward transport at finite distances. They leave the first arrival time and power far from the source unresolved. Both the source and measurement changed since XB-9c. This run cannot isolate the effect of that earlier subtraction or establish damping of the original walker. [Claude reran XB-9e](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KE_Docs_ChatGPT_2026-12-28a.md). The FAIL stands.

##### How far did the pulse carry energy?

**[XB-9f PASS](../runs/2026-12-28_walk_radiate9f.md), local freeze.** In XB-9e, energy already on its way out could cross the outer square during the test without ever crossing the inner square during that same interval. KB began with empty space between the detectors and counted from the first transition through the last, 768 in all.

The source replayed the current from all link crossings over 79 steps of the one-way XB-9c walker. A smooth envelope brought the imposed current up from zero and back down to zero. The receiver calculated how much charge each transfer left behind. After the current stopped, that charge stayed in place. The field could keep travelling but could never change the source.

**What crossed each square?** Add the outward flow over every side and tick, counting inward flow as negative. This gives the signed energy crossing the boundary, called fluence here. All 36 side totals were positive. The following numbers use the largest charge, 4/512, and are rounded after scoring.

| Radius in cells | Net energy through the square | Net energy per unit perimeter |
| ---: | ---: | ---: |
| 144 | 5.328190162 × 10⁻⁶ | 4.625165071 × 10⁻⁹ |
| 176 | 5.328182054 × 10⁻⁶ | 3.784220209 × 10⁻⁹ |
| 208 | 5.328162508 × 10⁻⁶ | 3.202020738 × 10⁻⁹ |

**99.999481%** of the inner total crossed the outer square. The field between them retained the difference, **2.765355344 × 10⁻¹¹**. The exact balance had zero residual and zero work there. The average per unit perimeter fell roughly as the inverse radius. Intensity could still vary along each side. With charges 1/512, 3/512 and 4/512 the total scaled exactly as charge squared. All three used the same orbit and a linear receiver, so they are dependent tests.

**How long did it take?** Weight each tick by the magnetic energy at a probe and take the average time. Across the extra 64 cells, the four probes gave delays of **132.05–132.10 ticks**, compared with **133.25** predicted. These times locate the centre of the pulse. The leading edge could have arrived earlier.

**What did the controls rule out?** The static and gradient controls had zero magnetic field and zero flux on every side. A third control held the current’s spatial pattern fixed while matching its time integral on every link. It retained about **0.109%** of the moving signal’s magnetic power in the chosen frequency band at the probes, yet about **9.25%** of the total outward energy. The first figure cannot tell us what fraction of the total energy came from turning.

This [test](../runs/2026-12-28_walk_radiate9f_REGISTRATION.md) establishes **finite-distance transport only** for the tapered one-way current. It cannot establish mechanical damping, radiation reaction, a uniquely cyclotron mechanism or steady power at arbitrarily large distances. Some frequencies may still be outside the far-field regime. XB-9c and XB-9e remain FAIL. XB-9d remains INVALID.

##### Where does the power go?

**[XB-9g PASS](../runs/2026-12-28_walk_radiate9g.md), local registration.** A pulse tells us how much energy passed a detector. A steady tone lets us ask how much crosses it per tick. LD tested a **lattice Larmor law** for that power. Think of a square fence around the source. If we drive the same horizontal link faster, does most of the power still cross the same pair of sides?

[The point source at radius 208](../runs/2026-12-28_walk_radiate9g.md#spectrum-at-the-outer-square) gives a striking answer. The [direction measurements](../runs/2026-12-28_walk_radiate9g.md#measured-angular-fractions-at-r208-percent) show where the energy went. The table compares the measured power with the prediction for a continuous plane. A plus sign means the grid radiated more.

| Frequency in radians per tick | Power compared with the continuum | Share through east and west together |
| ---: | ---: | ---: |
| [0.88357](../runs/2026-12-28_walk_radiate9g.md#spectrum-at-the-outer-square) | +52.16% | 17.12% |
| [1.17810](../runs/2026-12-28_walk_radiate9g.md#spectrum-at-the-outer-square) | +42.89% | 70.51% |

The link never turned. Waves on the grid carry energy in different directions as the frequency changes. The [corner readings](../runs/2026-12-28_walk_radiate9g.md#measured-angular-fractions-at-r208-percent) cover parts of the sides. Adding them to the side totals would count some power twice.

**What is the law?** For readers who want the formula, let ω be angular frequency and D = 4 sin²(ω/2). For a single link, the [predicted power per squared peak current](../runs/2026-12-28_walk_radiate9g.md#how-the-forecast-was-made) is sin(ω) K(D(2 − D))/(2π). Here K is the complete elliptic integral of the first kind, with its argument written as a parameter. Power is per unit length perpendicular to the plane. At low frequency the formula approaches ω/4. For a fixed dipole moment the current amplitude also grows with ω. That gives the ω³ dependence for this two-dimensional comparison.

**How was it tested?** A separate calculation used the current alone to predict the outgoing field on each detector. The simulation then measured it. The [sources](../runs/2026-12-28_walk_radiate9g.md#what-the-two-sources-mean) were the single link and a distributed current from the same 79 steps of one walker. Each was filtered at six frequencies. Waves from different links can reinforce or cancel. The single-link formula alone cannot predict the walker's pattern.

The [three squares](../runs/2026-12-28_walk_radiate9g.md#matched-observation-ticks) had radii 144, 176 and 208 cells. We allowed for travel time at each frequency and compared the same 512 ticks relative to arrival. [All 324 power checks, 72 complex field checks and 36 comparisons between squares passed](../runs/2026-12-28_walk_radiate9g.md). The largest relative **power** error was **8.2422 × 10⁻⁷**, below **0.001**. The static, longitudinal and zero-input [controls](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/runs/2026-12-28_walk_radiate9g.md?plain=1#L235-L239) gave zero magnetic field and zero outward flow.

The score concerns [power at the selected frequency](../runs/2026-12-28_walk_radiate9g_REGISTRATION.md#retarded-measurement-and-decision) and at finite distances. The [infinite-distance calculation](../runs/2026-12-28_walk_radiate9g.md#independent-direction-check-after-registration) was a separate diagnostic. The imposed current supplied the work. The results cannot establish radiation reaction, mechanical damping or a three-dimensional law.

##### Can the walker pay for the wave?

A motor can keep a source moving while it radiates. The [XB-9g power law](../runs/2026-12-28_walk_radiate9g.md#what-the-two-sources-mean) describes what a prescribed current sends out. Its six filtered walker signals all came from the same motion. To find out whether a walker would slow down, [XB-12](../runs/2026-12-28_walk_reaction.md#what-was-predicted-before-evolution) let the field affect the next move and switched off the supply of work.

**[Damping FAIL, 0/2](../runs/2026-12-28_walk_reaction.md#first-hop-and-recurrence-results).** Call the walker’s mechanical energy *M* and the field energy *H*. With no outside work, a gain in *H* requires the same loss in *M*. The [proposed account](contracts/CONTRACT_WalkReaction.md#n-mechanical-state-of-the-native-walk) assigns a nonnegative energy to the motion. Its scale is a modelling choice. The first turn reads the old, empty field. The walk therefore preserves *M* exactly even as charge crosses links and creates an electric field.

| Magnetic flux | Change in M on the proposed first step | New field energy H | Steps admitted out of 124 |
| --- | ---: | ---: | ---: |
| [1/16](../runs/2026-12-28_walk_reaction.md#first-hop-and-recurrence-results) | 0 | 0.059691139968 | 0 |
| [1/32](../runs/2026-12-28_walk_reaction.md#first-hop-and-recurrence-results) | 0 | 0.030518885329 | 0 |

Multiplying zero by a different energy scale cannot cover either debit. The [decision rule](../runs/2026-12-28_walk_reaction_REGISTRATION.md#decisions) required both unsupported trajectories. Their loss rates and frequency changes are **undefined**. Recording two measurements of zero would falsely suggest that the orbits had continued unchanged.

**[Obstruction PASS, 2/2](../runs/2026-12-28_walk_reaction.md#first-hop-and-recurrence-results).** Could a completely different function of the same variables pay? The [two-step construction](contracts/CONTRACT_WalkReaction.md#o-why-the-obstruction-is-stronger-than-one-bad-energy-choice) puts amplitudes around a rectangle. After one move the field changes, but the change is too small to move a phase link to the next allowed value. After two moves the normalized walker and all sampled phase links return exactly. The field started empty and now holds **128/1,296** or **256/4,624** energy units, depending on the rectangle.

Any time-independent energy determined solely by that returning state and the fixed inputs must have its starting value again. It cannot fund the leftover field. This argument concerns the unchanged transfer rule. A new mechanical variable, a different coupling or access to the unrounded field changes what must be proved.

**[Turn the support back on](../runs/2026-12-28_walk_reaction.md#the-supported-control).** Both runs reproduced the earlier XB-9 account histories in frame A. At flux 1/16 the reserve fell by 19.297012225 units. The walker gained 14.825936001 and the field gained 4.471076224. Those gains sum to the debit. The walker gained energy at 1/32 too. In both runs energy flowed out across a square of radius 16. An outward flow alone cannot tell us who paid.

##### Can a moving dipole pay?

[Yes, under a different rule](contracts/CONTRACT_WalkReaction.md#d-recoil-with-a-dynamical-velocity). Two perpendicular currents at a pivot respond to the local field. The source carries velocity and can lose kinetic energy *K*. A guide changes the direction and can take momentum while doing zero work. Its turning rate depends on energy by design. The [forecast](../runs/2026-12-28_walk_reaction.md#recoil-with-a-different-local-force-law) uses the prescribed-current law to predict the mean loss, then predicts how the turn rate changes. The update itself uses the local force.

| Guide setting | Predicted loss per tick | Measured loss per tick | Rate error, limit 20% | Drift error, limit 30% | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| [20](../runs/2026-12-28_walk_reaction.md#recoil-with-a-different-local-force-law) | 0.127580419 | 0.150500168 | 17.96% | 21.08% | PASS |
| [15](../runs/2026-12-28_walk_reaction.md#recoil-with-a-different-local-force-law) | 0.101352626 | 0.146259965 | **44.31%** | 21.76% | FAIL |

**[Separate dipole prediction FAIL, 1/2](../runs/2026-12-28_walk_reaction.md).** Drift is the mean turn per tick over the last 32 ticks minus the mean over the first 32 of 128 ticks. Both dipoles turned faster and both drift errors passed. At setting 15, kinetic energy fell from 32 to 13.278724537. Dividing the loss by 128 gives 0.146259965 per tick. The field gained the full 18.721275463 units. The [independent check](../runs/2026-12-28_walk_reaction.md#independent-check-after-the-registered-runs) recovered the kinetic checkpoints and turn averages. It also found intervals when energy came back. The cause of the rate miss remains open.

[Both detector squares](../runs/2026-12-28_walk_reaction.md#recoil-with-a-different-local-force-law) recorded outward transport. The same energy can cross the inner square and then the outer one, so adding those readings would double count it. Some field energy also remains near the source. These runs establish energy transfer for the dipole. How much of the energy escapes to large distances remains open.

##### Can another program reproduce the refusals?

**[NB replay PASS](../runs/2026-12-28_nb_recoil.md#terminal-receipts).** A second program followed the [written XB-12 rule](contracts/CONTRACT_WalkReaction.md). Both programs refused the first unsupported step at each setting and left the starting state intact. They also agreed when the support paid, when the charge was switched off and when the source was a dipole. The [D15 loss error remained 44.31%](../runs/2026-12-28_nb_recoil.md#verdict) against 20% allowed. Agreement tells us the two programs produced the same motion. The prediction of that motion still failed.

The [comparison](../runs/2026-12-28_nb_recoil.md#how-the-comparisons-work) converted different representations of the same fractions to a common integer scale. All [23,368 field comparisons across 1,030 snapshot pairs](../runs/2026-12-28_nb_recoil.md#terminal-receipts) agreed exactly, including starts, refusals and short diagnostic branches. All 14 terminal hash pairs matched too. A field can be an entire array.

The [reference was frozen separately](../runs/2026-12-28_nb_recoil.md#scope-of-independence) before the author read the program under test. The native walk started from the same supplied packet. The independent check covered evolution from that packet. It left the launch design, forecast and orbit fitting outside its scope. [Proposed clarifications](../runs/2026-12-28_nb_recoil.md#ambiguities-and-proposed-wording) include a useful distinction for a neutral packet. Its probability can move even when its electric current is zero.

##### How can a bound walker pay?

**[XB-13 funding PASS 2/2 and forecast PASS 2/2](../runs/2026-12-28_massive_walker.md#registered-comparisons).** In the old loop the walker could return to the same state while leaving energy in the field. [The new walker](../runs/2026-12-28_massive_walker.md#how-the-forecast-was-made) carries an extra number that can change even when the pattern of charge repeats. It records the energy still available. Each step subtracts the work done on the field or adds back what the field returns. The remaining energy affects how fast the packet turns.

The [packet occupies three sites](../runs/2026-12-28_massive_walker.md#how-the-forecast-was-made), a pivot and two neighbours. Four amplitudes describe it, two at the pivot. A fixed mount can take momentum without doing work. The guide setting controls the turn. It has a different meaning from the flux denominator in the original walk. The [local calculation](../runs/2026-12-28_massive_walker.md#what-was-checked-independently) uses integer and rational accounts. It needs no measurement of the whole grid to decide what the packet does next.

| [Guide](../runs/2026-12-28_massive_walker.md#registered-comparisons) | Predicted loss per tick | Measured loss per tick | Predicted change in angular frequency | Measured change |
| ---: | ---: | ---: | ---: | ---: |
| 11 | 2.44910 × 10⁻⁹ | 2.45041 × 10⁻⁹ | −0.00235812 | −0.00230658 |
| 14 | 1.22717 × 10⁻⁹ | 1.22832 × 10⁻⁹ | −0.00088059 | −0.00087642 |

[Loss](../runs/2026-12-28_massive_walker.md#registered-comparisons) is a weighted average of all 240 energy changes, giving the middle of the run more weight. The last two columns compare the mean turn in ticks 81–240 with the mean in ticks 1–160, in radians per tick. Both changes were negative. The largest relative errors were 0.094% against 15% allowed for loss and 2.19% against 25% for the change in frequency. Each early and late frequency also met its separate 2% limit.

**Can the source gain energy while a wave travels away?** [At setting 14](../runs/2026-12-28_massive_walker.md#where-the-energy-went), between ticks 120 and 240 the packet’s share of its original energy rose from 92.21% to 96.30%. Over the same interval the share beyond radius 16 rose from 0.728% to 1.701%. The field close to the packet could supply both gains. At setting 11 the net share outside that square reached 3.365% by tick 240.

The [controls](../runs/2026-12-28_massive_walker.md#controls-and-accounting) help identify the source of the energy. With charge off or the field held at zero the store stayed full. With the support on, the support paid and the store again stayed full. Only the two runs with the field active and the outside supply switched off drew on the internal store. All six controls followed the unloaded motion. The two older supported XB-9 histories also matched their recorded hashes.

[Dividing the start-to-end loss by 240](../runs/2026-12-28_massive_walker.md#where-the-energy-went) gives substantially larger rates than the weighted ones above. A later calculation estimated how much endpoint energy sat in the longitudinal field associated with the charge distribution. That diagnostic leaves the scored measure unchanged. A test at two finite distances with a confined source leaves open the power at very large distances and the motion of a free, extended packet.

##### Where was the energy at the end?

Imagine drawing a square around the walker. Energy can cross the square in either direction. Subtract what comes back from what goes out. Then check how much of the energy the walker supplied is still in the field inside the square. A wave that has yet to reach the edge counts as inside. Adding the readings of nested squares would count some of the same energy twice.

[XB-14](../runs/2026-12-28_near_far.md) kept the source confined at guide setting 11 and tried two smaller charges. The charge is *q = g/Q* for a fixed *g*, so the larger denominator gives the smaller charge. In each run, the internal account paid the field, the support did no work and the field could return energy. The program selects a turn rate from discrete bins, so small debits can leave the rate unchanged. The test required at least one change for **each** charge.

| [Test over 216 ticks](../runs/2026-12-28_near_far.md) | Larger charge, Q = 4 | Smaller charge, Q = 8 |
| --- | ---: | ---: |
| [Largest energy deficit, in units of q²](../runs/2026-12-28_near_far.md) | 0.10634 | 0.10645 |
| [Deficit that must be exceeded to change the turn, in units of q²](../runs/2026-12-28_near_far.md) | 0.03125 | 0.125 |
| [First step with a different turn](../runs/2026-12-28_near_far.md) | 12 | None |
| [Largest error in signed energy crossing a square, weighted windows](../runs/2026-12-28_near_far.md#signed-outgoing-energy) | 0.77448% | 0.58051% |
| [Net debit still inside radius 24 at the end](../runs/2026-12-28_near_far.md#which-energy-is-stored) | 46.09% | 48.05% |
| [Transport / storage](../runs/2026-12-28_near_far.md) | PASS / PASS | FAIL / PASS |

**[Registered FAIL](../runs/2026-12-28_near_far.md).** The smaller charge spent energy but never crossed the threshold. Its motion followed the same turns as if its account had stayed full. Measuring only the outgoing wave would have missed that difference.

The [transport calculation](../runs/2026-12-28_near_far.md#signed-outgoing-energy) used six radii from 2 to 24 cells. It allowed for travel time, gave less weight to the ends of each window and kept inward crossings negative. The spread across radii stayed below 0.6% for each charge. Without weighting, the diagnostic spreads were 3.470% and 3.036%, both above the registered 3% limit for the weighted statistic. That limit applies only to the planned windows.

The [storage calculation](../runs/2026-12-28_near_far.md#which-energy-is-stored) instead used the same time window for every square. Mean field energies were within 0.15% of prediction. The endpoint fractions in the table include waves in transit. Neither the full debit nor everything inside the square measures energy radiated to infinity. The [controls](../runs/2026-12-28_near_far.md#controls) detected smaller reflections with an absorbing boundary. The earlier [XB-12 dipole forecast](../runs/2026-12-28_walk_reaction.md) concerned a different source and keeps its failed verdict.

##### What changed when the centre could move?

**[XB-15 passed all four locally registered tests](../runs/2026-12-28_free_recoil.md#decisions) at both charges.** Imagine the mount sliding as the source emits a wave. Its motion changes where charge moves next. The [new rule](contracts/CONTRACT_MassiveWalker_v0.2.md) also gives the source a finer choice of turns. The two effects can be seen at different times.

| [Observation](../runs/2026-12-28_free_recoil.md#motion-changed-the-current) | Larger charge, Q = 4 | Smaller charge, Q = 8 |
| --- | ---: | ---: |
| Motion of the centre changes the current by step | 3 | 3 |
| First change of turn relative to the unloaded orbit | 3 | 5 |
| [Root mean square speed, steps 1–216](../runs/2026-12-28_free_recoil.md#a-fixed-source-forecast-for-216-ticks), measured relative to forecast | −0.648% | −0.160% |
| Mean kinetic energy, steps 1–216, measured relative to forecast | −1.292% | −0.320% |

At the smaller charge a loss greater than 0.0078125 in units of q² now changes the turn. The loss before step 5 was 0.008433. The old threshold was 0.125. This resolves a response that the previous rule could not show. **XB-14 remains FAIL.** A [short pulse](../runs/2026-12-28_free_recoil.md#exact-free-wave-prediction) matched the exact velocity, energy and position predictions. Both [longer comparisons](../runs/2026-12-28_free_recoil.md#a-fixed-source-forecast-for-216-ticks) passed the 10% limit. At fixed mass both depend on the same average squared speed, so they provide one test of that motion.

**Who paid?** The internal store paid for the field and the centre’s kinetic energy. No external support supplied work or took momentum. [Freezing the balance used to choose the turn](../runs/2026-12-28_free_recoil.md#controls) still left a finite account to pay the costs. With charge switched off the centre stayed put. The [checks](../runs/2026-12-28_free_recoil.md#exactness-audit-trail-and-limits) covered 1,338 transitions, including the controls.

**Which field balances the recoil?** At [tick 216](../runs/2026-12-28_free_recoil.md#live-state-at-216) the centre’s momentum plus the field momentum inside and outside radius eight summed to zero exactly. The inside term mattered. The [closing current at 217](../runs/2026-12-28_free_recoil.md#release-at-217-then-coast-through-221) cost energy and changed the direction of recoil. Through 221 the centre and the remaining free wave carried opposite momenta, including the effect of that stroke.

##### What crossed the sides of the square?

**[XB-16](../runs/2026-12-29_xb16_momentum_ledger.md) kept the XB-15 motion fixed.** Draw a square of half-width R around the moving centre. A wave can carry momentum across the sides and still leave part of its momentum inside. The [observer](../src/simtheory/momentum_ledger.py) measures the push on the sides from the electric and magnetic fields independently of the motion inside.

**Change in the centre’s momentum + change in the enclosed field momentum = net inward impulse across all four sides.**

For this [discrete identity](../runs/2026-12-29_xb16_momentum_ledger.md#the-local-identity), opposite contributions cancel between neighbouring cells. Assigning a force to a link instead of to its neighbouring site changes a boundary term. Each tested square encloses the centre and all the places where the source applies force, so that extra term vanishes. A cut through the source would need its own accounting. The field includes the part associated with charge as well as the travelling wave.

| [Local prediction](../runs/2026-12-29_xb16_momentum_ledger.md#what-the-calculation-tests) | Decision | Evidence |
| --- | --- | --- |
| 1. Exact balance | **PASS** | All eight transcripts matched. All 1,338 transitions balanced at radii 4, 6, 8 and 10, for 5,352 checks. No extra lattice impulse remained. |
| 2. First crossing | **FAIL under the strict reading** | All 24 charged cases reached the boundary at tick R + 2 within the size band. Sixteen first impulses differed from the Q = 4 reference pulse. |
| 3. Start and release | **PASS** | The initial field, the short pulse and the coast after release met the exact checks. |
| 4. Driven motion | **PASS** | Both charge settings met the size limits at all four radii. At radius eight each reported component agreed within 10⁻⁸. |

**One [example at tick 216](../runs/2026-12-29_xb16_momentum_ledger.md#measured-balances).** For Q = 4 and radius eight, the eastward component of the centre’s momentum was about −0.00222734 in units of q², where q = 1/(256 Q). The enclosed field carried +0.00554469. The sum was +0.00331735, the cumulative inward impulse. The exterior carried −0.00331735. We can check the same exchange from the sides or from the exterior. Adding both as separate transfers would count it twice. Even at tick 221, four ticks after release, some momentum remained inside every square at both charges.

**Why did the first impulse differ?** The [local plan](../runs/2026-12-29_xb16_momentum_ledger_REGISTRATION.md) gave timing and size limits and described a leading front shared by the first two strokes. The scorer interpreted that description as exact equality of the first impulses, a stronger requirement than the explicit bands. The [later derivation](../runs/2026-12-29_xb16_momentum_ledger.md#follow-up-derivation-outside-the-registration) showed that magnetic stress multiplies values on two neighbouring faces. The third stroke already reaches the inner face when the first signal reaches the outer one. This explains the difference after scoring.

These results apply to the chosen field momentum and source on a finite grid. Direct sums over the entire grid were checked [60 times](../runs/2026-12-29_xb16_momentum_ledger.md#reproduction-and-audit-limits). The local balance was checked on every transition. Neither establishes the radiation seen at arbitrarily large distances.

##### Can the third stroke predict the first impulse?

**[XB-17 local PASS](../runs/2026-12-29_xb17_first_impulse.md).** Imagine two neighbouring faces of the grid, one just inside the square and one on its edge. The pressure depends on the product of the magnetic field values on those faces. The third current starts later but has one less cell to cross to reach the inner face. It can change the product at the very tick when the first front reaches the edge. It changes the strength and direction of the first push without changing its arrival time.

The [new prediction](../runs/2026-12-29_xb17_first_impulse_REGISTRATION.md) computed the third current from the starting settings. The measured current served only as a check. At each half-width R from 4 to 11 the first nonzero impulse arrived at **R + 2**. Both signed components and the electric and magnetic parts agreed exactly for **48/48** charged rows. Without the correction only the 16 pulse rows matched. Both neutral histories stayed at zero through tick 13. Across 832 cut transitions the momentum accounting error was zero.

In a [separate check after scoring](../runs/2026-12-29_xb17_first_impulse.md#supplemental-check-after-scoring), concentrating the third current at the pivot changed 32 values and no arrival times. This isolates the effect of where the charge moved. Four even radii revisit the XB-16 data. The four odd radii sample the same six charged histories. The result explains those waves exactly. Independent launches would test its reach.

##### What happens when the wave reaches plasma?

**[XB-10 PASS](../runs/2026-12-27_walk_slab.md), local freeze.** In [WalkSlab v0.1](contracts/CONTRACT_WalkSlab_v0.1.md), a charge follows a rectangular path. Each hop drives the local electric field. The field acts both on the charge and on electrons in a layer of plasma. This is the first test in the project with the walk, field and plasma on the same cells. All rows repeat the same pattern. The main tracks run in front of the slab. A smaller test places both currents on one link.

The proposed law `0x5250000A` uses a guided classical walk with a finite energy supply. The charge waits if a hop would leave its energy negative. The field and cold electrons still evolve while it waits. The original XB-9 Grover walk uses a different rule. This proposal adds no block format or admission rule to the ledger.

**What passed through?** First give the charge enough energy to make every hop. Repeat the same motions in vacuum and with plasma layers three, five and seven columns thick. Measure power at the frequency of the repeated motion. A slower repetition means more ticks per cycle. The cutoff, about 0.50536 radians per tick, separates waves that decay in bulk plasma from waves that travel through it.

| Ticks per cycle | Relative to cutoff | Predicted transmission, seven columns | Measured transmission | Measured reflection |
| ---: | --- | ---: | ---: | ---: |
| 20 | Below | 0.00929% | 0.00929% | 99.99071% |
| 16 | Below | 0.06410% | 0.06410% | 99.93590% |
| 10 | Above | 69.03042% | 69.03034% | 30.96960% |
| 8 | Above | 87.68859% | 87.68859% | 12.31141% |

The [forecast](../runs/2026-12-27_walk_slab_REGISTRATION.md) includes reflections at both faces. A thicker layer passed less power at each low frequency. At eight ticks per cycle, five columns passed **99.6993%**, more than either three or seven columns. The reflections can reinforce or cancel each other. We measured the returning wave on the near side against the vacuum run and measured the outgoing wave on the far side independently. Across the 12 slab cases the two power fractions summed to one within 6.53 × 10⁻⁷. The electrons can store kinetic energy and return it. There is no thermal account in this rule.

**Did the returning wave change the source?** With 224 units on board and a 16-tick cycle, the charge waited 170 times in vacuum and 89 times facing seven plasma columns. The first changed decision was at step 149 counting from zero. The two runs differed on 81 of 320 decisions. This measures when the available energy first changed a choice. The wave may have arrived earlier. With zero starting energy the charge stayed pinned and the fields stayed zero for 640 ticks.

**Two different accuracy checks.** The power fractions above come from a numerical measurement of one frequency. The full energy check uses exact integers for the walk, field and electron motion, including the offsets in their update times. Its residual was exactly zero at every one of **11,520 transitions in 19 runs**. [Claude reproduced the output byte for byte](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KE_Docs_ChatGPT_2026-12-28a.md). Neither check establishes heating, free orbital motion or the response of the original XB-9 walker.

##### Could another program reproduce the guided walk?

**[KD PASS](../runs/2026-12-28_walk_slab_cleanroom.md), local freeze.** The author wrote a [reference implementation](../impl/walk_slab_ref.py) using the WalkSlab contract as the only physics source, then froze it before reading the original implementation. Each program started from the same settings and advanced its own state. The comparison covered the walk, fields, plasma momentum and individual energy accounts at every tick, down to each column.

| Inputs | Trajectories | Transitions | States including starts |
| --- | ---: | ---: | ---: |
| Original XB-10 | 19 | 11,520 | 11,539 |
| Seeded cases | 372 | 35,283 | 35,655 |
| Total | 391 | 46,803 | 47,194 |

There were **zero differing integers** across these states, including 16,254,651 column checks. All terminal fingerprints agreed. The programs reproduced 14,131 refusals to move and 827 resumptions. This checks the guided rule on a finite shared domain. It gives no error rate for arbitrary inputs and makes no independent measurement of the spectrum.

**The programs sometimes disagreed before the first tick.** The [plan](../runs/2026-12-28_walk_slab_cleanroom_REGISTRATION.md) excluded four input probes from scoring in advance. The reference alone allowed a four-column grid, a track wrapping at the edge and a slab wrapping at the edge. The repository alone allowed an empty slab to start one column past the end. The [proposed wording](../runs/2026-12-28_walk_slab_cleanroom.md#contract-errata-proposed-for-input-validation) requires width at least five, keeps both intervals unwrapped and permits that empty case. Neighbour reads remain periodic. The proposal changes no evolution equation.

##### What supplied the heat?

**[XB-10b PASS](../runs/2026-12-28_grover_slab.md), local freeze.** The guided walker in XB-10 could wait until it had enough energy for a move. In [GroverSlab v0.1](contracts/CONTRACT_GroverSlab_v0.1.md), proposed rule `0x5250000B`, we used the frozen XB-9 Grover walk. We repeated the same starting wave across every row. Three magnetic modes and a stationary component together produced four frequencies chosen in advance. This symmetry let one row represent a square 1,120 cells wide.

**Cold plasma.** A wave below the cutoff of 0.50536 radians per tick fades inside a thick layer. Some power can still cross a thin one. Above the cutoff, waves reflected at the two faces can reinforce or cancel each other. For five columns the measured power fractions were as follows.

| Frequency in radians per tick | Reflected | Transmitted |
| ---: | ---: | ---: |
| 0.318332 | 99.77% | 0.2085% |
| 0.435702 | 98.22% | 1.7986% |
| 0.754034 | 8.21% | 91.79% |
| 0.965094 | 9.35% | 90.60% |

All **eight cold comparisons** passed across widths three and five. The largest relative error in transmission was at most 0.0651%. The finite recording window limits how closely the measured fractions can sum to one.

**Heating.** A wave that fails to cross can simply have bounced back. To measure heat separately, the rule reduces the particles’ momentum at fixed electric field and credits the lost energy to a thermal account. We predicted absorption from the outgoing waves and measured it independently from the local momentum just before each collision.

| Collision rate | Predicted absorption at 0.754034 radians per tick | Measured absorption |
| ---: | ---: | ---: |
| 1/1,024 | 0.741998% | 0.742003% |
| 1/512 | 1.477832% | 1.477842% |
| 1/256 | 2.931221% | 2.931241% |

All **twelve heating comparisons** passed. Absorption rose with collision rate at every frequency. Over all twelve, the largest relative error was at most **0.0565%** for the finite-rate calculation and **1.65%** for the approximation linear in the collision rate. The [full table](../runs/2026-12-28_grover_slab.md#heating-and-its-independent-measurement) compares both predictions at all four frequencies.

**Who paid?** The integer accounts balanced exactly on **3,584 transitions** across seven runs of 512 ticks. The pinned control stayed dark. In the illuminated runs the returning fields differed but no link switched. The walks were identical and ended with the same signed energy measure. That measure does not give a particle’s kinetic energy.

**The support supplied the energy** gained by the field and plasma, including heat. The test demonstrates heating under the specified relaxation rule. It establishes neither orbital damping nor a return force on this launch. Microscopic thermalization and the spectrum of one localized orbit remain open.

##### Could another program reproduce the heat?

**[LB PASS](../runs/2026-12-28_grover_slab_cleanroom.md).** LB built an independent program from the written GroverSlab rules. The [plan](../runs/2026-12-28_grover_slab_cleanroom_REGISTRATION.md) required a freeze of that program before calling the original. The earlier outcome and short fingerprints were public. Each program evolved its own copy of the starting state.

The [seven runs](../runs/2026-12-28_grover_slab_cleanroom.md#evidence-and-coverage) each had a starting state and 512 updates. Across **3,591 paired snapshots**, the programs differed on **zero of 362,026,665 state integers**. That count includes **32,175,360 heat coefficients**. All [seven final fingerprints](../runs/2026-12-28_grover_slab_cleanroom.md#final-sha-256-results) matched. Every illuminated layer with collisions gained heat. The comparison covers the evolving state. It did not repeat the fits used to measure absorption.

**Where may a packet start?** Of [12 separate input probes](../runs/2026-12-28_grover_slab_cleanroom.md#contract-erratum-lb-1--where-to-enforce-the-x-guards), both programs rejected 11. An extra amplitude in the leftmost column, x = −16, exposed the difference. The new program refused to start. The existing one allowed it. The scored runs all kept their boundary strips clear.

[Line 33 of GroverSlab](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/docs/contracts/CONTRACT_GroverSlab_v0.1.md?plain=1#L33) says when the guards apply. It leaves open who checks them. [LB proposes](../runs/2026-12-28_grover_slab_cleanroom.md#contract-erratum-lb-1--where-to-enforce-the-x-guards) making the experiment responsible. At the start and after every tick, reject any departure in matter, field, current, heat or potential in the [outermost two columns at each end](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/runs/2026-12-28_grover_slab_REGISTRATION.md?plain=1#L77-L82). A standalone periodic grid may allow the same state. The contract should specify whether the setup routine must enforce this restriction too. This is a proposed clarification.

##### Why did the short echo miss?

**[XB-11 registered FAIL](../runs/2026-12-28_walker_magnetized_plasma.md) under a [local plan](../runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md).** The walker and a cold electron fluid now share the same links. An [imposed magnetic field](contracts/CONTRACT_WalkerMagnetizedPlasma_v0.1.md) turns the fluid's motion. The walker can drive the fluid where the two overlap. LA asked whether the resulting waves and their reflections followed predictions.

| Part of the test | What happened |
| --- | --- |
| [E · Energy](../runs/2026-12-28_walker_magnetized_plasma.md#e--exact-accounts-and-actual-overlap) | **PASS.** Across 10 runs and 2,592 transitions the largest imbalance was zero. The magnetic turn did zero local work. The steering apparatus supplied the work in the uniform runs. |
| [S · Driven response](../runs/2026-12-28_walker_magnetized_plasma.md#s--driven-spectrum) | **PASS.** All 96 comparisons of current, electric field and fluid momentum met the 10⁻⁶ relative limit. The fitted frequencies, including the upper hybrid resonance and the cutoffs, passed too. |
| [O · Reflection at an angle](../runs/2026-12-28_walker_magnetized_plasma.md#o--oblique-harmonic-scattering-passed-transient-echo-failed) | **FAIL.** All four tone comparisons passed. Both short echoes missed. |
| [C · Controls](../runs/2026-12-28_walker_magnetized_plasma.md#c--controls) | **PASS.** Removing the magnetic guide recovered the earlier cold layer result. The vacuum check passed. A pinned source stayed quiet. |

**Why ask twice?** Combining observations to isolate one frequency tells us what fraction of a steady wave comes back. The [pulse test](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md?plain=1#L126-L136) used the actual current from the first launch, including current inside the layer. It had to separate the incoming wave and local sources from the echo. It compared the whole returning waveform.

For [tangential phases +π/4 and −π/4](../runs/2026-12-28_walker_magnetized_plasma.md#o--oblique-harmonic-scattering-passed-transient-echo-failed), the relative waveform errors were **0.009173786508** and **0.011012754450**. The limit for each was **0.00001**. Even with exact energy accounting, those misses decided the score.

**What did the later audit find?** Substituting the computed answers back into the measuring equations exposed large errors. The [audit](../runs/2026-12-28_walker_magnetized_plasma.md#post-hoc-numerical-investigation--outside-the-score) kept the same observations, time interval and comparison rule. It changed only the way it solved the linear equations. Both a least-squares method and a cyclic elimination method brought the echo errors below **4.3 × 10⁻¹⁴**.

This identifies an inaccurate solve on the original installation. It does not identify a particular faulty library or device. The audit used data already seen. **The failure stands.**

##### Can we predict a fresh echo?

**[XB-11b PASS](../runs/2026-12-28_stable_echo.md).** The [new plan](../runs/2026-12-28_stable_echo_REGISTRATION.md) fixed the solver, its accuracy tests and the original 10⁻⁵ waveform limit before measurement. Two launch patches shifted one cell in opposite directions. We tried both at each of two magnetic guide strengths. The wave now reached the layer from a different distance and the walker sampled a different bias.

**[Check the calculation first](../runs/2026-12-28_stable_echo.md#n--numerical-acceptance).** Substitute each solution back into its equations. The amount left over is the residual. The solver used least squares and exactly one correction computed from the residual. For the periodic systems the check used the original bands, including both joins across the boundary. All **6,400 systems** passed the accuracy checks. Among the 4,096 periodic systems the largest relative residual was below **1.09 × 10⁻¹⁵**. That checks the equations. The echo still has to match the observed wave.

**[Compare the whole echo](../runs/2026-12-28_stable_echo.md#t--eight-finite-source-echoes).** Start with the measured current, including current inside the layer. Account separately for the incoming wave and for sources near and inside the plasma. Compare the predicted reflection with what remains at the detector over all 48 samples. Four launches and two signs of tilt gave eight comparisons. The signs share the same real input and give conjugate signals. The worst relative waveform error was **3.978 × 10⁻¹⁴**. This is a prediction conditional on the current. Forecasting the current from the launch is a separate question.

**[What changed with direction?](../runs/2026-12-28_stable_echo.md#corrections-at-each-signed-angle)** The 64 optical cases reuse those four records. At guide parameter 1/8 and frequency 0.754034 radians per tick, reversing the tilt produced a striking split.

| Fraction of incident power reflected | Positive tilt, bin +32 | Negative tilt, bin −32 |
| --- | ---: | ---: |
| [Grid model](../runs/2026-12-28_stable_echo.md#corrections-at-each-signed-angle) | 0.108614 | 0.809545 |
| [Continuum comparison](../runs/2026-12-28_stable_echo.md#corrections-at-each-signed-angle) | 0.340913 | 0.340913 |

The **0.700931** difference between directions is a prediction of this grid. The [largest relative error in reflected power](../runs/2026-12-28_stable_echo.md#a--direction-optical-reflection-and-the-hall-response) against the measured grid response was only **2.29 × 10⁻¹⁴**. The [local Hall response](../runs/2026-12-28_stable_echo.md#local-hall-response), the sideways motion driven by the magnetic guide, stayed a quarter cycle out of phase. The phase difference between reflections varied with tilt. Those are different measurements.

[Exact dynamics](../runs/2026-12-28_stable_echo.md#e--exact-dynamics) passed across 1,920 transitions with zero energy imbalance and an explicit support account. The [cold-layer, vacuum and pinned controls](../runs/2026-12-28_stable_echo.md#c--xb-10b-cold-limit-vacuum-and-pinned-control) passed too. The fresh test leaves the original [XB-11 failure](../runs/2026-12-28_walker_magnetized_plasma.md) intact.

##### Did the walker take the same steps?

**[MB PASS, zero differences](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#result).** The clean-room program went back to the ten original XB-11 jobs. Its [reference](../runs/2026-12-28_walker_magnetized_plasma_cleanroom_REGISTRATION.md) was frozen before comparison. It stores the data in a different order and computes the midpoint momentum by a different route. Both programs start with fresh copies of the same input and evolve independently.

Across [2,592 steps and 2,602 states including starts](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#what-was-compared), the two programs agreed on **361,668,214 state integers, 72,856 account coefficients and 26,481,488 grid values**. The totals include repeated values and overlapping checks. For each of the ten jobs, both programs produced the original terminal fingerprint. In the two diagonal jobs, link powers changed 69 and 35 times. The agreement therefore covers feedback as well as quiet controls.

[Twenty additional probes](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#edges-controls-and-limits) agreed outside the score. Some entered the strip reserved to guard against waves wrapping around the box. A periodic simulation can accept such a state even though the experiment must exclude it. The [proposed wording](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#proposed-clarifications-to-contract_walkermagnetizedplasma_v01md) distinguishes the two decisions. Matching the integer history leaves open whether a program reads the echo correctly. MB did no optical fitting.

##### Can a second program reproduce the light?

**[CB PASS](../runs/2026-12-26_walk_light_cleanroom.md).** The author wrote [a second implementation](../impl/walk_light_ref.py) from the published rule and the XB-5 plan, then froze it before reading the production code. Both programs agreed on the fields, moving charge, work accounts and fingerprints in all 278 histories. Counting the initial states as well as the 3,488 steps gives **3,766 pairs of snapshots**. This checks the calculation behind XB-5. It does not independently measure the frequencies.

Why keep the inputs as well as a final fingerprint? With feedback switched off, the walk should do zero work on the field. An [import test](contracts/ERRATA_RationalPhaseWalk_v0.3.md#3-saved-states-and-trust) added one unit to that account and took one from the generator. The total still balanced and the local checks accepted the snapshot. Replaying the first step from the recorded start showed that the split was impossible. The proposed clarifications leave the original contract intact.

##### Try the zero crossing in lesson 11

Open [the explorer](../viewer/explorer.html) offline. Lesson 10 uses CoupledBlock v0.4 to show recoil. Choose **11. Walk plasma** for the uniform XB-3 rule, RationalPhaseWalk v0.1. Set the density to **1/64** and select **Both on**. Before revealing the curves, predict what will happen to the direction of motion when the field reverses.

Compare ticks 27 and 28. The field goes from positive to negative while the average velocity stays positive. Turn feedback off and the field stays flat even though the walk moves. Turn phase transport off instead and the opposing flows cancel. Look at the velocity to tell the two controls apart.

**Reproduction PASS.** [Python and JavaScript](../runs/2026-12-26_explorer_lesson11.md#what-was-compared) agree over 9,225 frames including the nine starting frames. They also agree on every one of the 2,313 plotted pairs. **AE-1 predictions FAIL.** Try to reproduce [both misses](../runs/2026-12-26_explorer_lesson11.md#two-misses-retained).

| What the lesson predicted | What the same data show |
| --- | --- |
| The short graph at 1/64 would give the long-run display of 113.3 ticks. | Two intervals in 256 ticks average 113.354553, which rounds to **113.4**. Eight intervals in 1,024 ticks average 113.342318, which rounds to **113.3**. |
| At 9/64 the speed at the first sample after crossing would reach at least 80% of the peak magnitude through tick 64. | At tick 9 the speed reached **72.87%** of that peak. A faster reading two ticks later cannot replace the specified one. |

The [lesson’s scoring command](../runs/2026-12-26_explorer_lesson11.md#reproduce-from-the-repository-root) returns failure for these predictions. Its separate reproduction check passes.

##### Try one ripple in lesson 12

Open [12. Walk waves](../viewer/explorer.html). Choose one ripple. Before revealing the curves, decide whether a ripple or a flat field will repeat first. Press **+1** twice. Look at sites 8 and 24. One has gained charge and the other has lost it. The [numbers show the change](../runs/2026-12-26_explorer_lesson12.md#try-it) from the same starting share. A negative reading means a deficit relative to that start.

Choose **Compare all four periods**. The flat field finishes first against one ripple, 37.50 ticks against 37.80. Two and three ripples finish sooner, in 35.93 and 28.96 ticks. These are XB-4’s original peak measurements. The later two-frequency fit answers a separate question.

**[BE-1 PASS](../runs/2026-12-26_explorer_lesson12.md#where-the-integers-came-from).** Python and JavaScript agreed exactly on 17,536 field samples, 17,536 density samples, 17,408 current samples and four period fractions. [Offline browser checks](../runs/2026-12-26_explorer_lesson12.md#local-checks) covered 35,072 plotted points and the 156 choices available at that time. [Questions 37–39](../viewer/quiz_walk_waves.json) now appear on tab 16. These checks establish that the lesson shows the recorded waves. How much a first-time reader learns remains open.

##### Try the light cutoff in lesson 13

Open [Explorer](../viewer/explorer.html) offline and choose **13. Light cutoff**. Pick a beat that repeats every 80 ticks. Guess what happens halfway round the ring. Move the slider from stripe 6 to stripe 12. A strong wave can pass through zero just as a weak one can. Use the dashed line to compare how far the field swings.

| Charge per cell | Size of the slow beat at stripe 12 relative to stripe 6 | What to try next |
| --- | ---: | --- |
| 4/64 | 81.55% | Compare the grey field with the turquoise beat. |
| 9/64 | 54.05% | Hide the grey field and follow the crest at the faster setting. |

At a period of 18 ticks two sources drive the wave a quarter-cycle apart to favour one direction. A crest advances at both densities. The raw field also includes oscillations set off when the sources started. The turquoise curve isolates the beat supplied by the sources.

**[CE-2 PASS](../runs/2026-12-26_explorer_lesson13.md#verification).** The four XB-5 histories cover 128 steps each, plus their starting states. JavaScript independently reproduced all 12,384 raw field readings. It used coefficients fitted in Python to reconstruct the beat. The fitted curve at tick zero is an extrapolation. Use the raw reading for the actual start. Tests caught all 32 deliberate changes. Try [questions 40–42](../viewer/quiz_walk_light.json) on **16. Quiz**. Whether this helps a first-time reader predict the outcome remains open.

##### Try the clocks and the orbit

Open the [Explorer](../viewer/explorer.html) offline. In **14. Turning light**, predict which of two mirrored waves will repeat faster. Reveal the clocks at tick 64. With either connection off the hands agree. Choose **Walk plasma**. The southeast hand leads. Its wave repeats 2.04% faster. These hands show the measured rates of standing waves. Timing a travelling pulse would require following it between places.

In **15. Crossed fields**, start with E = +1 and B = +16. North counts as positive. Watch the dot move briefly north while the gold squares move south. The squares average over the turns. Their drift is −0.06115253 cell per tick. Flip the electric field and the drift reverses. Restore it, then flip the magnet. The matching launch reverses the initial swirl as well. With B = 0 the lesson starts from a symmetric point and never divides by zero.

Seven of the 15 settings repeat XB-8 on the small grid. The eight marked **Exploration** go beyond those tests. **Rebuild this track** checks both coordinates at all 121 times. [FD’s offline checks](../runs/2026-12-27_explorer_fd.md#local-verification-and-limits) covered 390 plotted points for the clocks, 1,815 readings for the tracks and all 192 answer choices. Try [questions 43–45](../viewer/quiz_walk_light_turn.json) and [46–48](../viewer/quiz_walk_crossed.json) on **16. Quiz**. The [teacher guide](TEACHER_GUIDE_Explorer_v0.1.md) gives the classroom exercise. A first-visit study is still open.

#### What remains open in three dimensions

A complete three-dimensional fluid and realistic electromagnetic and gravitational dynamics remain open.

Two approaches to 3D fluid modeling are proposed:

- A 24-direction lattice-gas model.
- A lattice Boltzmann model (d’Humières et al. 2002). We propose integer arithmetic with careful accounting for rounding.

The earlier one-dimensional test also used a grid method for electromagnetism (Yee 1966).

In the [reported rounding test](../experiments/integer_yee_rounding.py), energy remained within approximately 0.1% over 100,000 ticks.

That test used a different grid and pulse from the two-dimensional measurements above.

A separate integer transport model for testing the ledger and a weak-field Newtonian gravity demonstration remain planned.

These models would be educational approximations, not demonstrations of general relativity or a complete theory of nature.

### 4.3 Level 3: quantum tokens

Quantum mechanics describes systems whose possible outcomes can interfere with one another.

The project investigates whether small quantum calculations can become verifiable parts of a simulated universe.

There are two separate questions.

First, can a quantum processor produce measurement distributions consistent with a registered physical model?

Second, can those measurements safely determine the next state of a shared ledger without giving the measurement supplier an opportunity to manipulate the outcome?

The first question has been tested on small real quantum processors. All three [combined tests](#can-a-walker-detect-flux-inside-a-loop) in Section 4.2 calculate probabilities exactly on a classical computer. The circuit rehearsal below samples a noisy simulation of one part of the first test.

The second remains unresolved.

#### 4.3.1 What is a quantum block?

Imagine a small region containing charged particles and an electric field (Martinez et al. 2016).

Quantum theory assigns probabilities to the possible results of its evolution.

A quantum block records evidence about such a calculation and associates that evidence with a simulated step. It is still called a quantum block because the evidence is meant to come from a quantum calculation, even though the present software checks of that evidence are classical.

In software tests, a supplier could steer the result by choosing which attempts to report, so we changed how the simulation picks what happens next.

A **state** is one possible arrangement of the particles and field. A **retry** lets the supplier discard an unwanted result and try again.

We tested five successive designs in software. The percentages show how often the supplier got its preferred state with a single attempt or choice and then with the extra chances shown. We round to the nearest tenth of a percentage point, rounding ties up. [Appendix C](#attack-measurements-and-design-changes) gives the underlying measurements and limits.

| Design | Tested weakness | Reported result |
|---|---|---|
| Choice of measurements | A supplier could construct acceptable measurements that selected any of six states. | All six states selectable |
| Retries | The supplier could discard a loss and start again. | Ten retries raised the target share from 22.3% to 93.9%. |
| Dated commitments | A submission could falsely appear to have been registered earlier. | Sixteen candidates raised the share from 25.0% to 99.3%. |
| Witness receipts | Several genuine receipts could be obtained, with only the favorable one published. | Sixteen submissions raised the share from 20.5% to 97.0%. |
| Public schedule | A schedule could be selected after the relevant public randomness became known. | Sixteen schedules raised the share from 22.3% to 98.2%. |

These tests used simulated measurements. We have yet to test a live chain backed by quantum hardware.

**Who decides what happens next?**

The rules give the measurements and the public random number different jobs.

The simulation picks the next state using theoretical probabilities agreed in advance and a scheduled public random number. The public randomness comes from a beacon: a service, such as the one run by the US National Institute of Standards and Technology (NIST), that publishes a fresh signed random number (a pulse) every minute, which nobody can predict in advance.

**Why use a quantum processor?** Its records could help a reader check whether a provider ran the agreed circuit for the stated starting state and hold that provider accountable. A hardware `VERIFIED` label would distinguish device records that passed the published checks from a software rehearsal.

The measurements cannot steer the next state. With the schedule fixed, none of the supplier tricks we tested changed how often each next state occurred.

Today `VERIFIED` means the submitted evidence passed the applicable checks. We have yet to run a block with hardware evidence under these rules (Appendix F).

**What could still go wrong?**

The schedule must be fixed before the relevant randomness becomes known.

The beacon and its authentication must be handled correctly.

Missing beacon values require a defined protocol response.

Selective reporting can also make the set of verified blocks unrepresentative of all outcomes.

To check that the schedule was fixed in time, we need trustworthy records of both the timing and the random values.

**Further software progress (to 19 December 2026)**

- A separate checker written in Go replays the current reference file and rejects all 30 records it should reject (150 checks).
- The project added checks for advance registration. They currently accept only simulated measurements. Draft rules for accepting hardware evidence arrived on 18 December and are under independent review.
- With the schedule fixed, none of the tricks we tried changed the outcome in a paired comparison. Other tricks and live hardware remain untested here. See [how much gain the trials could miss](#supplier-tests) in Appendix C.
- The hardware runner now records a provider job ending in `ERROR` or `CANCELLED` as an `ERROR` outcome. Each journal event type accepts exactly its specified fields.
- The IBM read-only rehearsal tool compares measurements retrieved under two IBM identities for the same finished, non-private job. **Offline tests only.** No live job was created or read. Matching copies alone cannot establish independent retrieval or prove execution.

#### Worked example: why retries matter

Imagine a game in which a player may secretly roll a die several times and publish only the roll they prefer.

The published roll might look perfectly ordinary.

The problem is not the roll itself. It is the hidden opportunity to choose among several outcomes.

The quantum-chain tests exposed analogous selection mechanisms.

The current design addresses the tested measurement-selection problem by separating the physical successor from the submitted measurement evidence.

The remaining schedule-selection vulnerability illustrates why public randomness alone is not enough: the schedule for consuming that randomness must also be fixed in advance.

#### The quantum walk: does a quantum particle spread differently?

An ordinary random walker moves according to classical probabilities.

A quantum walker's possible paths can reinforce or cancel one another through interference (Kempe 2003).

The project ran registered position-distribution experiments on IBM Fez and IBM Kingston.

Both passed their reported position-distribution criteria.

This establishes agreement with the registered probability distributions under the tested conditions.

It does not independently establish that phase-sensitive interference survived.

#### The phase-sensitive test: does interference survive?

A separate experiment was designed to detect interference more directly.

The registered test passed on IBM Fez.

IBM Kingston missed the registered threshold. That leaves open how much interference survived.

A failed acceptance test is a scientific result and must remain visible.

Neither experiment demonstrates quantum computational advantage.

#### Can one qubit reproduce the detector switch?

In the [fixed-field walk](#can-a-walker-detect-flux-inside-a-loop), the two routes meet after eight hops. At tick 9 their relative phase determines which exit lights up. The [25 December WE-AB-1 draft](../runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md) represents those two paths with one quantum bit, a **qubit**. It uses the equal-arm input X for the first two rows, different from input K in Section 4.2. Open just one arm and the two exits should be equally likely.

| Input and phase | Ideal chance at D+ | D+ out of 8,192 | D− out of 8,192 | Error with margin |
| --- | ---: | ---: | ---: | ---: |
| Both arms, zero | 1 | 8,087 | 105 | 0.036113 |
| Both arms, half-turn (π) | 0 | 114 | 8,078 | 0.037334 |
| One arm, zero | 1/2 | 4,055 | 4,137 | 0.037822 |

**25 December, local rehearsal PASS, 3/3.** The [Aer simulation](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md) used a saved Fez calibration (`fake_fez`). Each row had to stay strictly below 0.10 including the margin. Two shared readout checks brought the total to 40,960 simulated trials. The [raw counts](../runs/quantum/2026-12-25_walk_gauge_fake_fez.jsonl) received no correction.

The circuit applies a chosen phase directly. It cannot show a field propagating across space, the walker changing that field, or how a live device performs today. Zero and π alone cannot distinguish opposite signs of phase.

[Gemini SP](../handoff/reviews/REVIEW_HardwareDraft_Backreaction_Gemini_SP_2026-12-25.md) rated the draft **8/10** and the work reviewed **9/10 overall**. The reviewer judged the draft **unready to freeze**. The [revised procedure](../runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md#proposed-hardware-procedure-disabled-in-this-draft) incorporates all three requested changes.

1. Record a nonempty `software.repo_commit` from a clean Git checkout. The original rehearsal ran from an archive and left this entry empty.
2. Publish the fingerprint of the ordered circuit list, the **manifest hash**, outside the writer’s control before a submission. Use a public commit and, where available, an independent timestamp. Archive the provider’s job ID there immediately after submission. This would let another checker establish which plan came first and which job to retrieve.
3. Explain the device operation. On Heron, the half-turn Rz(π) changes the phase reference without adding a pulse. The zero and π circuits use the same physical gate sequence. A detector switch would test logical phase tracking. It cannot measure the error of an extra physical pulse.

**26 December, [CC rehearsal PASS](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md).** The new [local registration](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md) fixed the circuits and scoring before the three simulations. Each used a saved calibration, five circuits and 8,192 shots per circuit. The first three counts below are plus-detector readings. The contrast is the first count minus the second, divided by 8,192.

| Simulated device | Zero phase | Half-turn | One arm | Contrast | Science verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| Fez | 8,087 | 114 | 4,055 | 0.973267 | PASS, all three |
| Kingston | 8,103 | 83 | 4,045 | 0.979004 | PASS, all three |
| Torino | 6,854 | 1,329 | 4,044 | 0.674438 | FAIL, both flux cases missed |

Why can the [rehearsal](#auditing-the-gauge-walk-rehearsal) pass when Torino fails? The plan predicted both misses from the saved readout error. Misreading a bit can readily spoil a nearly unanimous vote while barely moving an even split. Torino passed the one-arm control. Its failure remains in the science record. These simulated counts alone cannot establish the cause of an error on a real device.

##### What did the Fez record show?

**WE-AB-1 science PASS on the saved counts. Provider origin UNVERIFIED.** The [job record](../runs/2026-12-27_WE-AB-1_ibm_fez.md) reports one submission to IBM Fez on 26 December at 11:18 pm Eastern time. The result note is dated 27 December. The three science circuits and two readout checks each have 8,192 shots, or 40,960 trials in all.

| Circuit | Zero / D+ | One / D− | Ideal share of zeros | Error with margin | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Both paths, zero phase | 8,093 | 99 | 100% | 0.035137 | PASS |
| Both paths, half turn | 368 | 7,824 | 0% | 0.070781 | PASS |
| One path | 4,415 | 3,777 | 50% | 0.073955 | PASS |
| Prepare zero | 8,121 | 71 | 100% | — | Recorded |
| Prepare one | 238 | 7,954 | 0% | — | Recorded |

Changing the phase dropped the first detector’s share from **98.79% to 4.49%**. The difference, 7,725/8,192 or **94.30 percentage points**, exceeded the forecast threshold of 0.84. The [plan](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md) scored each of the first three rows separately. Contrast had no extra vote. The one-path result, 53.89% at the first detector, met its tolerance despite a visible imbalance. The last two rows record 71 and 238 readout errors. No correction was applied.

**What did the chip have to do?** One quantum bit stood for the two paths. The compiled circuits used zero two-qubit gates. The half turn can be a change of phase reference. As [Gemini TG](../handoff/reviews/RESEARCH_TG_WEAB1_Placement_Gemini_2026-12-27.md) observes, this is familiar Ramsey interference. The contribution is a checkable chain from an integer prediction to circuits and counts. There is no claim of new physics. The test establishes neither spatial motion on the chip nor a physical magnetic flux, entanglement, field feedback or quantum advantage.

**How many independent experiments?** [ED’s second reading](../runs/2026-12-27_WE-AB-1_second_reading.md) used a separately written program. Both saved reads of the **same job** agree shot for shot. Counting them twice would double the apparent sample size. The reader reproduced all five pairs of counts and all three decisions. This checks arithmetic on the archive. [Full hardware sign-off remains on hold](#auditing-the-fez-job) pending separate evidence from the provider and the people present at launch.

##### Could the chip also represent position?

**[WE-AB-2 is frozen](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) and awaiting its single run on `ibm_fez`.** Four qubits record position. A fifth tracks direction and a sixth can mark the path. Two paths meet after six steps. A half turn inside the loop should switch the exit. Moving it outside should restore the first exit. Giving each path a different label should remove the preference. Two halfway measurements probe position before the paths meet.

The [runner](../experiments/walk_gauge_hardware2.py) now supports one hardware attempt on the fixed chain of qubits 141, 142, 143, 136, 123 and 124. The plan specifies nine circuits with 8,192 shots each. The main circuits use 11 two-qubit controlled phase gates each, the tagged ones 12 and the halfway checks five. The starting estimate of 27.8048 processor seconds for 73,728 shots is a planning calculation. The larger of two estimates must fit within 40 seconds. The [operator guide](../runs/2026-12-27_WE-AB-2_RUNBOOK.md) requires an independent review and a witness. The operator must check calibration and remaining time and obtain separate approval. There is no retry.

**[FE second builder PASS, local only](../runs/2026-12-27_FE_second_builder.md).** A second builder used the draft and the walk contract to construct the circuits before reading the production implementation. The target counts were public. On simulated Fez, Kingston and Torino, the builders agreed on the nine circuits’ ideal outcome probabilities, gate depths, ordered two-qubit connections and readout wires. All **42 rounded forecasts** matched across the three snapshots. All three simulated decisions passed. No quantum processor time was used.

**How close were the forecasts?** The production packet stores the 42 rounded forecasts as constants. FE calculated them from a simple noise model and matched all 42. That model underestimated counts at the wrong exit on all three snapshots. With the phase inside the loop on simulated Fez, it forecast nine counts at the first exit and the simulator gave 109. A pass here cannot establish how accurately the model describes a live processor.

**Why specify a barrier?** A barrier marks a boundary for the compiler. The second builder put one after flipping the six bits in the all-ones control. The production builder went straight to measurement. This changed that control’s circuit text before and after compilation on each of three devices. **48 of 54** texts matched exactly. The [paired check](../runs/2026-12-27_FE_second_builder.md#observations) found zero changes among 221,184 ordered six-bit outcomes. Both builders used the same simulator, noise model and seed. The comparison tells us nothing about how a processor would schedule those gates.

FE advised against freezing the hardware draft as written. The [readout addendum](../runs/2026-12-27_WE-AB-2_ADDENDUM_barrier.md) leaves the pinned draft intact. The frozen hardware registration now includes this rule.

| Circuit | Last operations before reading all six qubits |
| --- | --- |
| `all0` | Start at zero and measure directly. No gates or barriers. |
| `all1` | Apply X once to each qubit and measure directly. No barrier. |
| Seven walk circuits | Keep the full six-wire barrier after the final listed layer. Measure without adding another barrier. |

Read qubit j into classical bit j in order from 0 through 5. [Grok TH](../handoff/reviews/REVIEW_PR120_WEAB2_Grok_TH_2026-12-27.md) gave the [earlier draft](../runs/2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md) a **procedural NO-GO for live use**. At that point the software lacked a live mode. Python 3.10.21 could not run the pinned 3.12 rehearsal.

**What changed after review?** [GA](https://github.com/ChapmIndustries/simulation-theory/commit/a48842d4884b28f959de0e5466ff699016798fa5) added the hardware procedure and pinned the [ordered circuit hashes](../src/simtheory/quantum/weab2_batch.py). Claude reported two byte-identical local rehearsals on each of three device models. All offline checks passed, including the independent comparison and 99 focused tests. These runs used zero quantum processor time.

**Checking again and sending again are different actions.** If a read times out while the job is pending, a later read can collect the same job’s result. A recorded intent to submit must stop another send immediately. [Grok TL](reviews/REVIEW_PR122_Grok_TL_2026-12-27.md) found that a later safeguard still stopped a second send even when the early check was removed, so the tests missed the removal. The [updated test](../tests/test_weab2_live.py) requires the specific `prior intent` refusal before any credential read in three offline cases. Removing the check now fails all three. The change affects the test only. The release source remains at `f43f628` and **the single Fez run is still pending**.

**What can we check offline?** [IA](../runs/2026-12-27_ia_xb9b_weab2_REGISTRATION.md) added [three tests](../tests/test_weab2_live.py#L460-L487) to the existing 29. One reads the proposed submission and requires the registered format `WE-AB-2/hardware/1`. One checks that the simulator receives seed 2026 and the evidence records it. The third compares all 14 forecast counts for simulated Fez, beginning with 7,728. These tests exercise the existing implementation. The frozen thresholds, one-attempt rule and hardware permissions stay in force.

**What would count as a pass?** Keep every shot in the denominator. Compare the change in the first exit’s frequency with the changes in both controls. After allowing for sampling error, the switch must beat the larger absolute control effect by more than 0.55. For the midpoint check, add the rates for the expected position pair and even parity. Subtract one and the sampling allowance. The result must exceed 0.65. The [full rule](../runs/2026-12-27_WE-AB-2_REGISTRATION.md#one-decision-per-snapshot) also checks the individual exits and readouts. A valid miss is FAIL. Missing or inconsistent evidence is INVALID. The plan predicts a hardware PASS. The result is pending. The freeze gives no launch authority.

#### Which way did the phase turn?

**[XC · WE-AB-3, frozen, offline PASS](../runs/2026-12-30_gauge_walk_hw3.md).** A phase is an angle carried by a quantum amplitude. Add half a turn to one path or subtract half a turn and the two amplitudes meet in the same way. The older switch test therefore could not tell whether the sign was reversed. The new test makes the sign visible by giving the paths a different starting phase and comparing a positive quarter-turn with a negative one.

One qubit represents the two paths in a static field. The [plan](../runs/2026-12-30_gauge_walk_hw3_REGISTRATION.md) fixes twelve circuits, each with 3,072 shots, and the decision rules. The team pinned the logical and compiled circuits before sampling. Ideal Aer and a seeded noisy model of Fez each passed on **36,864 simulated shots**. The [saved packet](../runs/quantum/2026-12-30_gauge_walk_hw3.json) records both rehearsals.

| Setting | Prediction at detector D+ | Noisy rehearsal, counts out of 3,072 per setting |
| --- | --- | ---: |
| Opposite turns, Y1 and Y3 | Bright then dark | 3,018 and 31 |
| Four phase settings with one source | K1 > K0 > K2 > K3 | 2,516 > 2,035 > 1,036 > 548 |
| X0 and Outside | Same circuit, repeated | 3,033 and 3,027 |

The [decision](../runs/2026-12-30_gauge_walk_hw3.md#what-the-new-data-show) compares Wilson interval endpoints, including a lower bound above 0.80 for the Y1 minus Y3 difference. The noisy bound was 0.953376. X0 and Outside have identical circuit text, so their agreement checks repeatability. One simulated batch cannot estimate the chance of a pass on a device.

**[YC · clean-room hw3 PASS offline](../runs/2026-12-30_yc.md#independent-reconstruction).** The second implementation used the contract and frozen plan, which already disclosed the predictions. It reproduced both the ideal and the noisy results. After a [format conversion](../runs/2026-12-30_yc.md#every-xc-field) to the XC record, all **389 scalar fields** matched. The same seed reproduced the same 73,728 bits. Repetition checks the calculation without adding independent trials.

[Gemini US](reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md) describes this as a single-qubit Ramsey interference demonstration. A single qubit carries the relative phase between the paths. No register tracks position and no gate couples two qubits. A device run could check the sign of that phase. To demonstrate transport, a future design would have to shift a position register and read out where the walker went.

**Hardware HOLD, UNRUN.** This test leaves the [WE-AB-1 evidence review](#what-did-the-fez-record-show) and the separate [six-qubit position test](#could-the-chip-also-represent-position) unchanged. The [operator plan](../runs/2026-12-30_gauge_walk_hw3.md#later-hardware-procedure-for-the-designated-operator) allows for one batch with up to 4 seconds overhead and 400 microseconds per shot, giving 18.7456 seconds. That estimate cannot guarantee the charge. A reviewed release, witnessed freeze, current calibration and capacity, independently confirmed budgets and a strict limit below 20 seconds, and Chris’s specific approval for one attempt are still required.

#### The Schwinger model: charged quantum matter

The Schwinger model describes charged particles interacting with an electric field in one spatial dimension (Martinez et al. 2016). Earlier hardware experiments prepared the vacuum (Farrell et al. 2024a) and tracked a moving wave packet (Farrell et al. 2024b).

Earlier simulated-hardware rehearsals passed with narrow margins. The team then tested the four-site model on two real quantum processors. Both registrations are closed.

The frozen v1 test then ran once on IBM Kingston on 2026-12-23: [registered FAIL](../runs/2026-12-23_schwinger_v1_ibm_kingston.md), 16 of 17 tests passed (the tick-4 density was off by 0.040 against 0.037 allowed). On 2026-12-24 the second-device retry (v2) ran once on IBM Fez: also [registered FAIL](../runs/2026-12-24_schwinger_v2_ibm_fez.md), 16 of 17 (the tick-6 distance to the predicted distribution was 0.096 against 0.080 allowed; every density and field test passed). A classical noise-model control (`schwinger-n4-noise-v1`), frozen after two outside reads and run on 2026-12-24, found that models built from all four saved IBM error-rate snapshots passed all 17 checks although the devices did not, and that under a simple noise model that randomly scrambles the two qubits after each two-qubit gate (depolarizing noise), the test passes at an error rate of 0.004 (0.4% per gate) and fails at 0.008 ([result](../runs/2026-12-24_schwinger_noise_v1_RESULT.md)). The Kingston and Fez models under-predicted the observed errors on those days. The control cannot identify the cause of either miss.

**Schwinger v3 remains DRAFT.** After [Grok’s first review](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md) and [ChatGPT’s second review](../handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md), the [revised plan](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) asks two separate questions. Do the retained science outcomes in one job pass all 17 checks? Where do intervals from repeated gates on each isolated pair of qubits fall relative to two simulation reference rates? Only the first answer sets the verdict. The second describes the readings. The local simulator passed all 17 checks with an inconclusive comparison (OPEN). The draft permits local simulation only. Both hardware failures stand.

#### From quantum evidence to quantum state selection

Separating the evidence from the choice of state is a deliberate trade-off. Under the assumptions above it blocks the tested ways a supplier could steer the result, but gives measurements no say in what happens next.

**[Speculative]** A future design might allow genuine quantum measurements to determine the next physical state while retaining resistance to selective reporting, retries, and other manipulation.

For the detailed attack history, registration requirements, and technical limitations, see Appendix C.

### 4.4 Fungible and non-fungible matter

A fungible quantity consists of interchangeable units.

In the fluid model, the occupation balances represent identical particles governed by the same rules.

An optional tracer particle would be different.

A tracer is a label attached to a particle or trajectory so a learner can follow its apparent movement through the simulation.

It might be assigned a unique identity, making it non-fungible as a software record.

However, identical physical particles are interchangeable in the underlying model.

The tracer's identity is a bookkeeping convention, not a new physical law.

### Atoms and molecules

**Can the model turn hydrogen and oxygen into water? Yes.** Atoms change partners under local forces. The program counts the groups afterwards. Two hydrogen atoms can pair up as H₂. An oxygen with one hydrogen makes OH. Adding a second hydrogen can make H₂O. Linking a second oxygen instead can make the H–O–O chain called HO₂. The [counting rule](../runs/2026-12-29_rm7_REGISTRATION.md) requires a group of its own with the right bonds. It uses both distance and bond strength. These labels describe arrangements of atoms. [RM-15](#how-close-were-the-collision-rates) gives us a first check on how often those groups react.

**Why does water form and then break up?** Start with a hot box of [128 hydrogen molecules and 64 oxygen molecules](../runs/2026-12-28_rm_h2o.md#heating-and-prediction). Each starts as a pair of like atoms. Collisions can split those pairs and bring different partners together. An oxygen atom that binds two hydrogen atoms can settle into a lower-energy shape. The released energy goes into motion. No cold wall carries that heat away. A later collision can put enough energy back into a bond to break it.

**Watch it happen.** [Oxygen 262](../runs/2026-12-28_rm_h2o.md#watching-one-molecule-form) held hydrogen 272 at tick 724. At 725 it also held hydrogen 157. By the sample at 805 only 157 remained. At 821 the sole partner was 272 again. We count a water molecule when one oxygen and two hydrogens form a group of their own with two O–H bonds. A bond near the counting threshold can flicker. Counting every appearance as a new lasting molecule would overstate production.

The water count first reached its peak of **14 molecules at tick 10,704**. At tick 16,384 the box held **five water molecules, 33 oxygen–hydrogen pairs (OH) and 138 single hydrogen atoms**. Free hydrogen won the three-way comparison as predicted. [RM-H₂O failed](#which-mixture-counts-missed) because three average counts missed their targets. Trapped heat offers a reason for repeated breakup. This single short run cannot establish equilibrium or tell us how much water a real flame would leave.

**Is there a problem with the hot gas?** [Gemini UE](reviews/REVIEW_RMH2O_RM3_XB15_UE_Gemini_2026-12-29.md) estimated an endpoint near **13,000 K** in this insulated box. Free atoms should be abundant at such a temperature. Free hydrogen leading the count is consistent with adiabatic heating and dissociation. That observation alone gives no evidence of a model defect. The failed prediction concerns the amounts of O, O₂ and OH. Excess O₂ could reflect slow breakup of the original pairs over just 1.3 picoseconds. This explanation remains open.

**What changed when heat could escape?** [RM-5](../runs/2026-12-29_rm5.md#time-course) branched from the same gas at tick 4,096. Each run gave individual atoms a small chance of exchanging momentum with a heat bath set to 1,800 K. The two runs used different sequences of collisions. In the closed box, the longest observed spell of water lasted 1,152 recorded states. In the cooled gas one oxygen, 277, kept hydrogens 245 and 366 together for more than 12,000 states in each run. Both spells were still in progress when recording ended.

| Inventory at tick 16,384 | [Closed](../runs/2026-12-28_rm_h2o.md) | [Bath A](../runs/2026-12-29_rm5.md#registered-decisions) | [Bath B](../runs/2026-12-29_rm5.md#registered-decisions) |
| --- | ---: | ---: | ---: |
| Free hydrogen atoms | 138 | 7 | 14 |
| OH pairs | 33 | 19 | 16 |
| Water molecules | 5 | 20 | 22 |
| Oxygen atoms outside water | 123 | 108 | 106 |

Water outnumbered both free hydrogen atoms and OH pairs after cooling. H₂ was still the most numerous molecule. **A majority requires more than 64 of the 128 oxygen atoms in water.** Neither cooled run reached that mark in any of the last 8,192 ticks. The [late averages](#where-was-the-oxygen-after-cooling) also fell far below the forecast. The gas reached its temperature range while the mixture was still changing.

#### Does the starting mixture still matter?

**[RM-7 failed](../runs/2026-12-29_rm7.md) after cooling in stages.** Both boxes reached the temperature range and the number of H₂ molecules levelled off. They ended with 39 and 31 waters. Neither reached 65 at any tick. The [calculation for a settled mixture](../runs/2026-12-29_rm7_forecast.json) now allowed HO₂ and hydrogen peroxide (H₂O₂). It still predicted nearly 128 waters. A steady count for one kind of molecule can coexist with a changing mixture.

**[RM-9 failed](../runs/2026-12-29_rm9.md) after a much longer wait.** Keep the same atoms, assign the same incoming momentum to each and use the same bath collisions. Start one box with 128 H₂ and 64 O₂ molecules and the other with 128 waters. They have different binding energies, so each box has its own opening energy account. The first box repeats and extends RM-7 A.

| When we count | Waters in the H₂ and O₂ start | Waters in the water start | Gap |
| --- | ---: | ---: | ---: |
| Initial count | 0 | 128 | 128 |
| After the hot start, before any bath hit | 5 | 37 | 32 |
| At the start of the 1,500 K hold | 37 | 72 | 35 |
| After 52.12 ps in all | **46** | **78** | **32** |
| Mean over the final 5.21 ps | 46.00 | 77.67 | 31.67 |

One picosecond (ps) is a trillionth of a second. Most of the initial gap disappeared **before the bath acted**. During the 49.84 ps hold, the two boxes gained nine and six waters respectively. That closed just three of the 35 waters separating them at the start of the hold. The water start retained a majority despite losing 50 waters overall. The other start never reached one.

**Where did the hydrogen go?** Look at the first box when the hold ends. It has 77 H₂ molecules. They use 154 of its 256 hydrogen atoms, leaving 102 for everything else. Water needs two each. That leaves room for at most **51 waters** until more pairs split. The other box has only 36 H₂, leaving room for 92 waters.

The [same 77 pairs](../runs/2026-12-29_rm9.md#what-the-boxes-contained) appear in every one of the 154 widely spaced views of the hold. Only eight of the original 128 pairs appear at the end. Many atoms had already changed partners by the start of the hold. A pair can also split and rejoin between views.

**[What happened between views?](../runs/2026-12-29_rm12.md#did-rs-persistent-hydrogen-simply-lack-neighbors)** We replayed the earlier RM-9 gas one tick at a time. Of the 77 pairs, 39 met the bond rule throughout. The other 38 crossed the distance limit 109 times in all. Every time, the same two atoms paired up again without gaining another partner. A count of apparent breakups would have missed that distinction.

Each pair also met OH. An encounter began when either hydrogen came within 1.80 Å of the oxygen. Only three of 1,151 complete encounters reached 1.60 Å, and none produced a new O–H bond under the rule. The molecules often reached the outer edge of the force. None came as close as the first peak on the [calculated transfer path](#how-hard-is-it-to-move-one-hydrogen).

**[Would a different schedule help?](#did-staged-cooling-bring-the-boxes-together)** In RM-12, we cooled in four stages. On the primary run, the box that began with hydrogen and oxygen ended with **34 waters**. The box that began with water ended with **79**. Repeating the test with two different sequences of bath collisions gave gaps of 43 and 47. The forecasts anticipated persistent separation. The experiment asked whether the counts actually agreed within eight. They failed that test every time.

#### Do better bonds make better predictions?

A molecule can fit its measured shape and still require the wrong amount of energy to react. Think of the energy needed to pull two atoms apart. Its lowest point tells us where they prefer to sit. To predict a change of partner, we also need the energy along the path from one arrangement to the next.

[RM-10](../runs/2026-12-29_reactive_md_rm10.md) adjusted the forces for water and for groups containing an O–O bond. The isolated molecules met the chosen targets. In a short comparison after ignition, the average late water count stayed at **6.83** under both rules. HO₂ rose from **12.88 to 14** when it was predicted to fall. Fresh gas produced neither group at any sampled time. The comparison used a different way of cooling the gas, so its counts cannot extend the RM-9 time series.

A [later search](../runs/2026-12-29_reactive_md_rm10.md#unregistered-checks-and-limitations) found an extra low point in energy at an oxygen separation of about 1.79 Å in both HO₂ and H₂O₂. An ångström (Å) is one ten-billionth of a metre. Beyond 1.60 Å the counter no longer sees an O–O bond, even though the forces still depend on that distance. A group near the extra minimum could therefore look like separate fragments. Nobody measured how often the gas occupied either extra minimum.

**[RM-11](#what-kept-the-ho2-count-high) tried a different fit.** The extra dips disappeared from the tested stretches. We then replayed the same hot starting mixture with three sets of forces. All three ended with seven waters. Over the last 64 samples, the new version averaged 6.75 waters against a minimum of 6.828125. The bigger miss concerned HO₂. We expected fewer than three and counted **15.75** on average. Most sightings involved the same fifteen groups of atoms.

**Why can the fit succeed and the reaction fail?** The depth of a molecule’s energy minimum tells us how much energy it takes to pull it apart. When a hydrogen changes partners, the old bond stretches while the new one forms. The energy can rise on the way. We call the rise above the separated reactants the **barrier**. Even a model with good isolated molecules can make that rise too large.

The [earlier H₂ + OH scan](#how-hard-is-it-to-move-one-hydrogen) found a barrier of about 1.07 electron volts (eV), roughly four times the published electronic value. The old rule also required energy to make the products. The v0.8 refit fixed the direction of that energy change but left no barrier at all on the chosen path. The [v0.9 rule](contracts/CONTRACT_ReactiveMD_v0.9.md) raised it to nearly the target of 0.244 eV.

**[Did the change help OH take a hydrogen from H₂?](#where-did-the-extra-water-come-from)** If it does, OH becomes water and the other hydrogen is left free. We tracked the individual atoms. Just two oxygen atoms explained the higher late water count. One spent more time in the same water molecule. The other changed partners. Neither drew a hydrogen from the 59 pairs present at the start. A higher average alone cannot tell us whether H₂ reacted more often.

**[How do we know when a molecule has broken up?](#when-does-a-breakup-count)** Consider HO₂, a hydrogen attached to an oxygen pair. If the hydrogen moves a little too far from its oxygen, the counter reports H and O₂. The atoms may still be close enough to rejoin. In a separate test on v0.7, the hydrogen stayed within 1.60 Å of one of its original oxygens during 138 of 150 such gaps. To measure a reaction rate we need to know which products survive.

**Does a better barrier give a better rate?** In [RM-15](../runs/2026-12-29_rm15.md), we sent H₂ towards OH under 2,800 different starting conditions at 1,500 K. The older rule let OH take a hydrogen and leave as water 283 times. With the revised rule, that happened just 29 times. The drop helped. Measured rates imply that this reaction is comparatively rare. The [rate estimate](#how-close-were-the-collision-rates) fell from 28.10 to 2.88 times the reference.

**Why can the box still make too little water?** OH has to come from somewhere. A hydrogen atom meeting HO₂ can make two OH groups, each able to take a hydrogen from H₂. It can also leave as H₂ alongside O₂, supplying no OH that way. In our sample, [the second outcome occurred more often](#why-does-the-choice-of-products-matter). That gives us a reason to check the supply of OH before trying to speed up the water reaction. The tests leave the cause of the earlier gas result open. These classical forces omit explicit electron and spin dynamics and quantum tunnelling. We still cannot predict ignition times or final water yields.

[The follow-up trials](#did-the-original-molecules-return) separate three questions. Can incoming molecules reach bonding distance? Does the new bond last? Does the surrounding gas change the answer? The [larger collision sample](#did-better-saddles-improve-the-rates) and the [bath comparison](#does-bulk-temperature-explain-the-difference) answer different parts of that problem.

**Can a quantum calculation help?** For two fixed hydrogen nuclei, [one simulated qubit](#how-deep-is-the-hydrogen-well) found nearly the same preferred distance as the original atom model but required about 17% more energy to pull them apart. [Two qubits](#what-does-a-second-qubit-test) let us check an entangling operation. Both calculations use the same small set of electron orbitals.

[Helium hydride](#what-limited-the-helium-hydride-test) tests the limits of that approach. With two different nuclei, both qubits matter even in this small model. Two independent calculations agreed with one another and still put the nuclei about 18% too far apart compared with spectroscopy. A [revised way to measure the energy](#did-reducing-the-bias-help) reduced the average error in software. The uncertainty of a single job still rules out a hardware trial under the current plan.

The [eight-step check](#how-can-a-checker-accept-eight-steps-together), [adaptive timing](#what-made-the-calculation-faster) and [isolated water calibration](#how-closely-does-the-model-describe-water) address separate questions. The [technical record](#how-were-the-two-cooling-tests-scored) gives the rules and thresholds used in each cooling test.

#### How we got here

[Start with 128 hydrogen atoms](../runs/2026-12-28_reactive_md_hydrogen.md). In one run they start apart. In another they start as 64 pairs. A collision can break a pair. When atoms meet, another atom can carry away enough energy for a new pair to stay together. We count an H₂ molecule when the bond rule joins two hydrogen atoms in a group of their own.

**How many pairs form?** [In RM-1](../runs/2026-12-28_reactive_md_hydrogen.md), the late averages were 28.77 and 28.68. The starts agreed with each other. Both fell short of the predicted 32.72. Energy drift and the frequency of larger groups also missed their limits. [RM-1b](../runs/2026-12-28_reactive_md_hydrogen.md) gave the atoms more room. The shortfall first grew and then shrank. Both experiments failed.

**Why did the model predict too many pairs?** The [ideal calculation](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) stopped counting a molecule at 1.10 Å, but hydrogen atoms still attracted each other out to 1.70 Å. Those neighbours lower the energy of the gas. At fixed total energy, the ideal calculation assigns that contribution to molecules instead. [An equilibrium test without time steps](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget) reproduced the shortfall. Removing only the direct attraction in that narrow shell closed **95.47%** of the dense gap. [RM-3](#how-small-a-step-did-hydrogen-need) kept the attraction and predicted the counts on new samples.

**What did the earlier cooling demonstration show?** In an [exploratory run with loose H and O atoms](../runs/2026-12-28_reactive_md_hydrogen.md#water-demonstration-not-registered), the hot gas contained H, O, OH, H₂, O₂ and a little H₂O. With cooling, the program reported **19–20 H₂O groups out of 32 possible**. The first rule favoured straight H–O–H. An [independent check](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) also found that each displayed bond graph referred to the positions just before the displayed move. The initial ingredients, force rule and cooling all differ from the hot mixture above. The two runs cannot isolate the effect of cooling.

**Did it bend?** [RM-2](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures) began with a prepared water molecule under a different rule. Its preferred local shape bent to **104.5°**. Its bend and both stretches met the vibration targets. The model used the angle and bend stiffness as inputs. This tests the shape and small motions near a fitted minimum. It tells us nothing about how often water forms under that rule.

**What stayed exact?** The atoms kept their identities, opposite kicks conserved total momentum and [reversal recovered the original integers](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions). Energy has a separate tolerance. Water stayed inside it. Hot hydrogen missed it during a [close encounter](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay), so **RM-2 failed**. And two reversible programs can follow different histories. The [independent v0.1 comparison failed](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) because rounding a force parameter changed the integer kicks even when both programs counted the same molecules.

[PA](#what-did-the-guards-change) fixed the precision and rejection rules for v0.1. [PB](#how-small-a-step-did-hydrogen-need) kept the v0.2 forces and used smaller steps in a research setting. [PC](#how-was-the-faster-calculation-checked) sped up the original v0.2 calculation for the mixture. These answer separate questions about reproducibility, time resolution and speed.

See the [earlier gates](#how-many-hydrogen-molecules-should-form), [water modes and energy checks](#what-did-rm-2-measure), [shell calculation](#what-changes-when-the-shell-is-counted) and [independent comparison](#why-did-the-independent-history-differ).

---

## 5. Determinism: the rule that makes everything else work

*We replayed the same gas records in four independently written programs and got matching fingerprints after fixing a bug. That agreement lets one computer check another’s work down to the last bit.*

Even the order of operations can change a rounded answer. Volunteer computing systems must account for differences between machines (Anderson 2020, §3.3). For example, processors, compilers and maths libraries can differ in how they combine multiplication and addition. To make every computer produce the same bits, the ledger follows four rules.

- The ledger uses **integers or fixed-point integers**. Exact sums agree in any order. Use enough space for intermediate calculations, even if the final answer is small. Reject a block if its final values cannot be stored. The [EM review](#replaying-the-em-checks) shows how a sign change at the limit of a machine integer can send a token the wrong way or prevent a move.
- The initial random placement of particles (the “airdrop” in Section 7.2) and the choices in gas collisions come from reproducible seeded hashes. For [initial placement](../src/simtheory/ledger.py), the inputs are the seed, cell and direction. For a [collision choice](../src/simtheory/contracts/lattice_gas.py), they are the seed, tick and cell.
- Every contract is versioned. A block names the rule-set version it used.
- Python sets the reference answer. For the gas, the fast NumPy programs for boxes and cones and the independent C, JavaScript and Go ledgers must match it exactly.

Random tests caught a mistake the published examples missed. The fingerprint routine reads data in 128-byte chunks and must flag the last chunk as final. When the total message length was an exact, nonzero multiple of 128 bytes (leaving no partial final chunk), the [original Go program](../impl/go/README.md#what-the-test-found) produced the wrong fingerprint. It flagged an extra empty chunk as final. The team fixed it and added [examples](../tests/golden/obstacle_block_boundary.json) all four ledgers must pass. The graphics processor (GPU) engine is still unbuilt. See the boundary tests for [Go](../tests/test_go_impl.py) and [C](../tests/test_c_impl.py), and the [replay checks](#replay-checks) in Appendix C.

### 5.1 Four different kinds of "correct"
Every contract and every exit test says which of these it checks. None implies the next.

| Kind | Question | Example check |
|---|---|---|
| (a) Determinism | Do two machines get the same bits? | State roots match on two machines |
| (b) Exact invariants | Are conserved integers unchanged? | Particle count and momentum identical every block |
| (c) Numerical stability | Does the scheme stay bounded over a stated set of states, grid sizes and parameters? | Discrete energy within a stated band, slope bounded above by a preregistered tolerance, over 10^5 ticks, many initial conditions |
| (d) Physical fidelity | Does it match real physics in the right limit? | Compare sound speed, viscosity, wave speeds and orbit periods with theory. Check convergence as the grid is refined and constraints such as Gauss's law (charge matching the net outward electric field). |

A run can be perfectly deterministic and conserve everything exactly while being bad physics. A validator that only checks (a) and (b) will accept a wrong collision rule that happens to conserve mass and momentum, which is why audits recompute transitions instead of just checking totals (section 6.2).

---

## 6. Useful proof of work: "Proof of Simulation"

*In plain words: in Bitcoin, miners use electricity solving puzzles that help decide who appends a block (Hoffmann 2022, Merlina et al. 2024). Here the miners' work is computing the next step of the simulation. The difficulty is checking them without redoing everything: a worker first publishes a fingerprint of its result, then a few cells are picked at random and recomputed, and some regions are redone by a second worker. A cheater is caught with a known probability, loses a deposit (a "bond"), and the region is redone. Section 6.2 ends with a table of what has been measured. All of it is so far simulation only: no network of real, independent machines exists yet.*

### 6.1 Why ordinary proof of work (PoW) needs to change
Bitcoin-style proof of work is a lottery: puzzles are hard to solve, trivial to check, and their difficulty can be tuned (Hoffmann 2022, Merlina et al. 2024). Simulating the next tick is different: it is deterministic, so everyone gets the same answer and there is nothing to win by luck, and checking it naively costs as much as doing it. Replacing a hash puzzle with a scientific calculation can lose a needed property, such as adjustable difficulty or cheap verification (Hoffmann 2022, Merlina et al. 2024). Compare Primecoin (King 2013), Ofelimos (Fitzi et al. 2022) and cuPOW (Komargodski and Weinstein 2025) in Section 9. So we separate two jobs that Bitcoin's PoW does at once:

1. **Doing and checking the work** (useful).
2. **Deciding who appends the block** (ordering and anti-spam). Gridcoin uses stake for this decision (Gridcoin n.d.). HEPchain and Ofelimos instead build useful work into mining (Hoffmann and Kebschull 2023, Fitzi et al. 2022).

### 6.2 The design

A **source** supplies data from the previous tick, a **worker** computes the next tick for a region and an **auditor** checks the work. In our simulations a second worker helped catch errors, but that protection largely disappeared when the workers teamed up.

**The gas design in six steps** (full text with formulas in Appendix C).

1. **Split.** Each tick's work is cut into regions. In the gas, a worker needs only its region and a one-cell border around it. For the [two EM rules in the ledger test](../runs/2026-12-25_em_ledger.md), allow a two-cell border. Workers can then compute a tick independently.
2. **Commit first.** A worker publishes a fingerprint (Merkle root) of its result before anyone knows what will be checked.
3. **Then spot-check.** Random cells are chosen after the commitment, so a worker cannot get only the checked cells right, and auditors recompute them. Some systems use separate test jobs (Sarmenta 2001) or hidden search targets (Golle and Mironov 2001). We sample the submitted work itself. With uniform sampling, if 5% of a region's cells are wrong, recomputing 64 randomly picked cells catches the error about 96% of the time in a large region. Against one wrong cell in 40,000, 64 distinct random picks alone give a chance of just 64 in 40,000 ([Appendix C](#section-62-the-audit-design-in-full)).
4. **Redo some regions.** A random share of regions (10% to start) is recomputed by a second worker, chosen after the commitment. BOINC also uses independent copies to check results (Anderson 2020). If the two fingerprints differ, the disagreement is narrowed down to one cell, which anyone can recompute. This resembles narrowing a dispute to one execution step (Canetti et al. 2011, Teutsch and Reitwießner 2017). Suppose a worker corrupts one region every tick. With independent draws and honest duplicates, the [predicted](../runs/2026-12-12_pos_audit.md) chance of catching that worker by duplication alone within 44 ticks is 99%.
5. **Wait before it is final.** An error that slips through does not fix itself, because later ticks build on it. So results become final only after a challenge window (proposed: 1,000 ticks or 24 hours) in which anyone may replay a tick and prove it wrong; a proven error rolls the chain back and redoes only what depended on it. Optimistic rollups also leave time for challenges (Ethereum.org 2026, Arbitrum n.d.). The [tested field rule](contracts/CONTRACT_SampledChallenge_v0.1.md) uses its own short window and requires full replay before finality.
6. **Put something at stake.** Once a machine outside Chris's own takes part, work is assigned in proportion to a deposit (a bond), and a caught cheater loses it.

#### What can we check on an EM chain?

Start with a magnetic pulse and a uniform electric field on a 12 × 10 grid. The [EM ledger](../src/simtheory/em_ledger.py) records one header for the starting state and one for every step. Each new header points to its predecessor and commits to the new state. The [demonstration](../runs/2026-12-25_em_ledger.md) built two undriven chains under a [local pre-run plan](../runs/2026-12-25_em_ledger_prereg.md). The [command-line verifier](../src/simtheory/verify_tool.py) ran in EM mode (`verify_tool --verify --em`) with a separately trusted starting fingerprint.

| Chain | Ruleset | Successor blocks | Headers including the start | Verifier output |
| --- | --- | ---: | ---: | --- |
| Drift | `2` | 1,000 | 1,001 | `ok 1000` |
| Plasma | `0x454D0002` | 1,000 | 1,001 | `ok 1000` |

**Why replay the step?** Change one bit of the magnetic field and recompute the fingerprint. All the charges still balance. Full replay catches the change because the rule gives a different field. The [tests](../tests/test_em_ledger.py) also reject a substituted parent, a switch of law and a repeated block. The starting fingerprint matters because two different inputs can produce the same next state.

**What if we check only one tile?** The [Proof of Simulation (PoS) check](../src/simtheory/em_pos.py) selects a tile after the worker commits to its result. In a [diagnostic](../runs/2026-12-25_em_ledger.md#what-a-region-check-proves), one altered cell lay in one of 30 tiles. The checker detected that same error in 36 of 1,000 drift challenges and 37 of 1,000 plasma challenges, exactly when it picked that tile. The demo derives repeatable challenges from the block height. A live audit would need fresh randomness revealed after commitment. Full replay caught it in both chains.

Only the calculation of the next tile is local. Each EM fingerprint covers an entire state. The checker still reads both snapshots to verify the fingerprints and audit charge. These tests establish neither a proof from a tile alone nor agreement among independent machines. The verifier’s EM mode covers drift and the undriven v0.2 plasma. The driven column, coupled walks, [magnetic rotation](../runs/2026-12-25_magnetized_plasma.md) and [mobile ions](../runs/2026-12-25_two_species.md) lie outside these chains.

#### How much does checking one coupled step cost?

A balanced total can hide a wrong transfer. Move one unit of work from the positive walk to the negative walk and recompute the snapshot’s fingerprint. The total in [XA-1](../runs/2026-12-25_closed_system.md#energy-and-recoil) still balances. The [coupled verifier](../runs/2026-12-26_coupled_ledger.md#protocol-and-trust) replays the step from a trusted parent and catches the change to the individual accounts.

[YC-1](../runs/2026-12-26_coupled_ledger.md#predictions-and-measurements) used two draft rules in the standard 148-byte header. Each walk goes straight on every step with no mixing or added temporal phase. All four [predicted final fingerprints](../runs/2026-12-26_coupled_ledger_REGISTRATION.md) matched. The prediction calculated the endpoints without stepping but shared the code that encodes the state. Here is what the [verifier](../runs/2026-12-26_coupled_ledger.md#reproduce) accepted.

| Input | CoupledBlock rule | Steps after the start | What the result establishes |
| --- | --- | ---: | --- |
| Single packet with its source off | v0.2, `0x43420002` | 1,000 | Long replay of the control with K = 0 |
| Single packet with its source on | v0.2, same identifier | 6 | An electric link reaches −1. Step 7 needs an exact division by four and is rejected without changing the parent. |
| Charged sheet | v0.2, same identifier | 1,000 | A different starting pattern sustains current. The field builds up while the phase links stay fixed. |
| Seeded plasma with two moving signs | v0.3, `0x43420003` | 200 | Both work accounts grow beyond signed 64-bit range. Energy and both momenta still balance. |

These are 2,206 steps and four starting headers. The checker needs an independently trusted starting fingerprint. A shorter valid history can pass too, so check the intended length and final header or stream digest independently. The [published rules](../runs/2026-12-26_coupled_ledger.md#protocol-and-trust) fix the instructions for each hop. Other programs would need their own trusted schedules. The chains here exclude v0.4 recoil.

**Pick one step.** After the worker commits to the last header, use fresh independent randomness to choose a height from 1 through N. [The checker](../runs/2026-12-26_coupled_ledger.md#what-one-spot-check-costs) needs only the state just before that height. It still reads **every cell** in that state and computes one complete successor. Given only the trusted last header, it follows N − h + 2 headers to bind the chosen pair at height h. In the 1,000-step sheet, the sample at 398 needed 604 headers and a 225-cell grid. With available data and a trusted anchor, one uniform draw catches d fixed invalid transitions with probability d/N. It gives no verdict on the other heights. The next check changes what gets sampled.

#### What if we check a few cells at every step?

A local calculation gave the same answers as full replay for every cell requested. [ZC-1](../runs/2026-12-26_coupled_local_replay.md#a-renderer-with-two-nearest-neighbour-stages) used the four straight-moving YC-1 chains above. First each cell looks at its neighbours to decide what it can send. Then its neighbours collect those transfers. An input two edges away can change the answer in one tick. Looking back d ticks, a radius of 2d grid edges suffices for a complete cell. The calculation starts from an accepted state. It covers CoupledBlock v0.2 and v0.3 only.

**When do four requests cost more than the whole box?** Count a starting cell read or one later cell calculated as one unit. Four clients working separately repeat parts of one another’s calculations. [On the 15 × 15 grids](../runs/2026-12-26_coupled_local_replay.md#work-at-the-crossover) the cost crossed the full-grid count between four and five ticks. Sharing the overlapping cells kept the total lower.

| Ticks since the starting state | Four separate requests | Same four together | One full replay |
| ---: | ---: | ---: | ---: |
| 4 | 1,124 | 364 | 1,125 |
| 5 | 1,864 | 564 | 1,350 |

[All 30 depth cases](../runs/2026-12-26_coupled_local_replay/bench.txt) gave the predicted comparison. Authenticating a region still requires the two complete endpoint snapshots and the intervening header record. The counts exclude authentication and do not establish a speed advantage.

**How much could a dishonest worker hide?** The [sampled audit](../runs/2026-12-26_coupled_local_replay.md#sampled-verification) checked complete snapshot fingerprints and global constraints. It recomputed selected output cells at each step and accepted all 2,206 honest transitions. On the two-walk chain it also checked account transfers using work summed across the grid. A matching total alone would miss a transfer between accounts.

Suppose the parent is correct and the worker commits to a wrong child before learning which cells will be checked. If the alteration passes global checks and d out of N output cells are wrong, a uniform sample of k distinct cells misses them all with probability C(N−d,k)/C(N,k). Here C counts the ways to choose a sample. For one wrong cell the catch probability is simply k/N.

[All 13 detection rates](../runs/2026-12-26_coupled_local_replay.md#fixed-error-trials) met the exact binomial limits over **13,312 trials**. With one wrong magnetic value and 15 of 225 cells sampled, the predicted chance was 1/15. The checker caught **62 of 1,024** such claims (allowed 43–97) and missed **962**. A different edit to a single link broke a global check and was always caught. A sample can miss a real error even when the detection model passes. The calculation assumes fixed errors and independent draws. It gives no protection against a worker who knows the sample in advance. Full chain acceptance still calls for full replay.

#### How do we check a radiating walk?

Give the [checker](../src/simtheory/verify_tool.py) a trusted starting fingerprint and the starting packet. It rebuilds the first state, advances the walker and field together for one tick, then compares the result with the next block. It repeats this for every block. A shorter correct history can also pass. If the last step matters, confirm the expected length and final header independently.

**[HD replay PASS](../runs/2026-12-27_radiate_ledger.md).** The ledger now supports a third rule in which the walker and field affect each other. [Rule `0x52500008`](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md) keeps the original XB-9 motion. These checks used feedback. At each tick the [implementation](../src/simtheory/radiate_ledger.py) commits to the settings, clock, scale, five account vectors and every cell. The state stores exact integers. The earlier XB-9 energy digest covered only the account history. These new whole-state fingerprints are outputs of the replay study.

| Phase steps per turn on the 96 × 96 grid | First tick when feedback changed a link from the imposed pattern | Fingerprints matching the direct calculation | Steps verified from the start |
| ---: | ---: | ---: | ---: |
| 16 | 11 | 33 of 33 | 32 |
| 32 | 16 | 33 of 33 | 32 |

The first fingerprint is the starting state. The link changes were predicted effects of feedback. The checker and direct calculation use the same physical rule and agreed throughout. The [HD account check](../experiments/radiate_ledger_check.py) uses the total **including support**. That distinction mattered when a second program worked from the contract. [XB-9’s damping FAIL](#who-supplied-the-energy) stands.

**Cost on a smaller grid.** In five paired measurements on a 16 × 16 case spanning the periodic edge, the median bare step took 23.8 ms. Producing a block added 57.9 ms (3.43 times the bare cost in total). Verifying one added 57.3 ms (3.40 times in total). These timings come from the original HD host. The larger replay runs above were separate checks.

#### Why did the independent ledger disagree?

**[IC clean-room FAIL](../runs/2026-12-27_radiate_ledger_cleanroom.md).** The independent implementation ([`archived: impl/radiate_ledger_ref.py`](https://github.com/ChapmIndustries/simulation-theory/blob/619e31e92b0d99883e39e80b979e3bb9572bd4d0/impl/radiate_ledger_ref.py)) matched the start of every chain, then disagreed on the first step of every one. Of 203 chains, two used the 96 × 96 packets above, one crossed the periodic edge and 200 used seeded starts. The first differing number was always coefficient zero of `total` in record 1. Every changed header affects the next block’s parent.

Consider the edge-crossing example at height 1. Write H for field energy, K for the walker measure, D for the scale and S for the support account. This account records the contribution of the apparatus. The numbers below are exact integer numerators in common units.

| Reading of the same step | H | D × K | S | Value recorded as total |
| --- | ---: | ---: | ---: | ---: |
| Frozen reference, H + DK | 5,122,176 | 0 | −5,122,176 | 5,122,176 |
| Ledger, H + DK + S | 5,122,176 | 0 | −5,122,176 | 0 |

The original contract listed five accounts without defining the last one. The [frozen reference](../runs/2026-12-27_radiate_ledger_cleanroom_REGISTRATION.md) followed the fourth vector of a supplementary worksheet. The [erratum](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) defines the stored value as `total = field + D*k + support`. Since D quadruples each tick, the stored numerator obeys `total′ = 16 × total` and the balance after division by 4D² stays constant. The [worksheet](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#acceptance-and-replay) retains H + DK. The [published account checks](../runs/2026-12-27_radiate_ledger_cleanroom.md#four-vector-cross-check) match only with support included. The ledger code and historical roots are unchanged.

| Comparison | Matching starts | Unequal successor roots | Unequal block hashes | Unequal headers |
| --- | ---: | ---: | ---: | ---: |
| Primary, frozen before ledger inspection | 203/203 | 4,096/4,096 | 4,096 | 4,096 |
| Separate diagnostic including support | 203/203 | 0/4,096 | 0 | 0 |

The [diagnostic plan](../runs/2026-12-27_radiate_ledger_cleanroom_DIAGNOSTIC.md) came after code inspection and before the trajectories. It added only the reference program’s own support at serialization and linked each new header to its own predecessor. All **4,299 heights** then agreed byte for byte on roots, hashes and headers. Each validator also rejected all eight deliberate faults against its own valid record. The diagnostic explains the discrepancy. The original independent test retains its failure.

#### Could another program use the corrected instructions?

**[JB clean-room PASS](../runs/2026-12-27_radiate_ledger_cleanroom2.md).** The first comparison asked what a reader would infer from an undefined total. The second asked whether a reader given the corrected definition could reproduce the exact record. The author knew to include the support account. The [new program](../impl/radiate_ledger_ref2.py) was frozen before consulting the launch fixtures or running the comparison. Both sides received the same starting inputs and computed their own histories.

The [plan](../runs/2026-12-27_radiate_ledger_cleanroom2_REGISTRATION.md) specified two large starts, the example crossing the periodic edge and 200 seeded starts. The seed was 202612271206. Including the starting record of each chain gives **203 + 4,096 = 4,299 heights**. There were **zero differences** in launch bytes, state roots, headers or block hashes. Both validators rejected all eight planned changes and an extra change to a claimed coefficient. Honest retries succeeded. No chain ran past height 32. The random cases used only the smaller 16 × 16 grid at phase order 16.

**Which text should an implementer follow?** The [contract](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) now identifies IC as a historical reading. The [worksheet](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#acceptance-and-replay) keeps the partial sum H + DK. The transmitted total includes S. The later wording specifies east, north, west, south for the four wave components and a four-byte little-endian length for each integer magnitude. Reject a sign byte above one, negative zero and any unnecessary zero byte at the high end of the magnitude. These clarifications followed JB’s freeze. They leave the earlier worksheet digest, ledger roots and IC verdict intact.

#### What did the second process check?

**[ID loopback PASS](../runs/2026-12-27_replica_runner.md).** A producer and a replica in separate processes built the same starting state independently on one computer. For each proposal, the producer sent a header and a compressed description of what changed. The replica computed the next state itself, rebuilt the proposed bytes and required an exact match before advancing. This exercised communication, ordering and recovery using shared code.

| Rule | Grid widths | Clean blocks agreed | Fault sessions recovered at width 16 |
| --- | --- | ---: | ---: |
| Radiating walk, phase order 16 with feedback | 16, 32, 64 | 3 × 32 = 96 | 2/2 |
| Electromagnetic drift, rule 2 | 16, 32, 64 | 3 × 32 = 96 | 2/2 |

In one fault session per rule, a bit changed in the update for block 2. In the other, block 3 came before block 2. Each time the replica rejected the proposal, retained the block-1 root and accepted the correct blocks 2 and 3. A fresh process replayed all ten transcripts. [Claude reproduced](https://github.com/ChapmIndustries/simulation-theory/blob/7ea25eb3ddbe2b55e381cae0cd65df75cce0b394/handoff/briefs/BRIEF_JE_Docs_ChatGPT_2026-12-27f.md) all ten [complete record hashes](../runs/2026-12-27_replica_runner.md#transcript-identities). A file hash covers the recorded exchange, including compressed bytes. Its final state root identifies the ledger state. Compression versions can change the former while preserving the latter.

The six clean sessions sent 20,731,143 application bytes forward and 8,640 back, excluding setup and shutdown. Full validation repeated the work. The [two-machine trial](ROADMAP.md#network), the cost of remote spot checks and agreement under hostile conditions remain open.

#### What can a sample of field cells tell us?

**[JC detection PASS, registered cost FAIL](../runs/2026-12-27_em_spot.md), local freeze.** Suppose a producer publishes a grid with exactly one wrong cell. A checker draws 16 different cells from 4,096. The chance of catching the mistake is 16/4,096, about 0.39%. In 500 attempts the checker caught **two**. That small count matches the prediction. It also shows how easily an isolated error escapes.

**What did the checker see?** Two processes on one machine started from the same electromagnetic drift rule. The producer fixed a fingerprint of the next grid before learning the requested cells. The checker then supplied a fresh random value to choose them. A tree of fingerprints, called a Merkle tree, lets the producer show that individual values belong to the grid it committed to. For each requested output the checker verified the relevant earlier values within two neighbour steps, recomputed one tick and compared the result with the committed output.

The [sampled protocol JC01](../src/simtheory/em_spot.py) uses a separate tree root. It does not prove that this root and the original single digest describe the same grid. Given a correct parent, the comparison checks only the chosen outputs. A missed error could enter the next parent in live use. The experiment discarded each damaged copy regardless of detection. Full replay under RR01 remains the authority for the entire step. The radiating walk still uses full replay.

**Detection.** For N cells, m wrong cells fixed before the challenge and k distinct draws, the chance of catching at least one is `1 − C(N−m,k)/C(N,k)`. Here C counts possible sets. Each of 12 combinations used 500 damaged proposals. All 12 counts lay within their own 99% prediction bands. This is a separate test per row. The table shows the four rows for 16 draws.

| Grid | Wrong cells | Caught out of 500 | Predicted 99% count range |
| --- | ---: | ---: | ---: |
| 32 × 32 | 1 | 5 | 2–16 |
| 32 × 32 | 64 | 326 | 296–351 |
| 64 × 64 | 1 | 2 | 0–6 |
| 64 × 64 | 256 | 310 | 294–350 |

All 1,000 clean continuations passed. [Claude reproduced both detection transcripts](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KC_SublinearSpotCheck_ChatGPT_2026-12-28a.md) with the published trial keys. Replays add no new trials. A published key is useful for repetition only.

**Cost.** The [plan](../runs/2026-12-27_em_spot_REGISTRATION.md) required the verifier to beat full replay at every sample size from 1 to 16 on each grid. It did so in **30 of 32** comparisons. On the 32 × 32 grid, means for 13 and 14 draws were **16.934 and 30.539 ms** per block against **16.162 ms** for full replay. The separate prediction that 16 draws would cost more than one held on both grids.

The verifier’s time excludes waiting for network traffic. The whole exchange includes the producer and the wait. On the 64 × 64 grid with 16 draws, the verifier used 19.25% of full verification time, yet the average whole exchange rose from **217.411 to 489.646 ms**. The verifier can check one step in O(k log N) work after setup. The producer still builds and holds trees for the whole grid.

After the misses, a [separate plan](../runs/2026-12-27_em_spot_control_REGISTRATION.md) interleaved methods on identical steps in one process without sockets. At 13 and 14 draws the [mean CPU times](../runs/2026-12-27_em_spot.md#separate-matched-timing-control) were 3.224 and 3.995 ms against 15.252 ms. That control passed. It cannot explain the earlier spikes, reverse the original FAIL or predict the cost on separate machines.

#### When was checking 16 cells ten times as fast?

**[KC registered FAIL](../runs/2026-12-28_spot_crossover.md), local freeze.** KC kept the JC01 proof format. The new verifier reads the opened cells together and combines adjacent branches of the fingerprint tree in order. This saves repeated sorting. It still checks the previous and proposed roots separately and recomputes the chosen outputs from neighbouring cells.

The [forecast](../runs/2026-12-28_spot_crossover_REGISTRATION.md) covered four grid sizes. At each size the verifier sampled 1, 4, 16 or 64 cells from the whole grid. At each of 32 successive steps on a given grid, divide the elapsed time for a sampled decision by the time for full replay of that step. Take the median of these 32 ratios. Every one of the 16 medians had to fall between half and twice its forecast.

**Eleven of 16** met that condition. All four ratios on side 64 and the four-draw ratio on side 128 fell below half the forecast. All other gates passed. For example, at 16 draws on side 64, the forecast ratio was 0.0410. The measured 0.0122641 beat the speed target, yet fell below the lower limit of 0.0205. The forecast overestimated the time the sample would take relative to full replay.

| Grid | Sampled time / full time at 16 draws | Gain over full replay | Chance of catching one fixed error |
| --- | ---: | ---: | ---: |
| 32 × 32 | 0.1089527 | 9.18× | 1.5625% |
| 64 × 64 | 0.0122641 | 81.54× | 0.390625% |
| 128 × 128 | 0.0074706 | 133.86× | 0.09765625% |
| 256 × 256 | 0.0036785 | 271.85× | 0.0244140625% |

The gain is the reciprocal of the paired median. **64** was the first tested side to reach tenfold speed at 16 draws. Using totals instead would give a ratio of 0.0840 even on side 32, moving the answer across the threshold. We kept the original statistic. Against the earlier sampled verifier, the reductions on the same paired metric were **7.0%, 14.1%, 12.6% and 21.9%**. The much larger gains in the table compare procedures that check different amounts of evidence.

**Who still does the work?** On this one host the verifier times excluded sockets, producer work, initial setup and diagnostics. At side 256, advancing the whole grid alone took the producer a median **831.09 ms**. Updating its cached tree took another **83.22 ms** by a separate median. The producer still does work proportional to grid area. At 16 draws it sent a mean **35,769 bytes** forward, versus **12,785.2** for full replay. The experiment gives no equivalent gain in overall throughput or prediction for a remote network. Elapsed time and CPU time differed. The cause was not isolated.

**What can slip through?** With one wrong output, the chance of selecting it is 16 divided by the grid area. The last column gives these probabilities. Replaying JC’s 6,000 corrupted proposals and 1,000 clean continuations reproduced the records without adding independent observations. JC’s cost FAIL stands.

Acceptance checks only the opened outputs given a valid parent. A missed error can propagate. This supplies no proof of global conservation, availability, protection against retries, consensus or equality between the sampled root and the flat ledger digest. Full replay remains authoritative. [LC](#what-if-the-sample-misses) tested what happens when a full replica disputes a pending block.

#### What if the sample misses?

**[LC PASS](../runs/2026-12-28_sampled_challenge.md), local registration.** Suppose one magnetic field value is wrong on a [256 × 256 grid](../runs/2026-12-28_sampled_challenge.md#a-escaping-challenge-and-reaching-finality). A checker looking at 16 distinct cells has just **1 chance in 4,096** of finding it. In this case it missed all **512** times. A reliable watcher caught every error on the last tick of the challenge window. With no watcher, all reached full replay and all were rejected.

The [rule](contracts/CONTRACT_SampledChallenge_v0.1.md) distinguishes **pending** work from the **canonical** history, the steps the computer has accepted as final.

1. A sample that passes puts a proposal in a queue. The final state stays put.
2. A watcher can show that a claimed output disagrees with the local rule. The checker verifies the input and output against their recorded fingerprints. It [recomputes one cell from 13 inputs in two neighbour stages](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/docs/contracts/CONTRACT_SampledChallenge_v0.1.md?plain=1#L95-L105). A valid proof drops the bad step and every pending step built on it.
3. At the [end of the third tick](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/runs/2026-12-28_sampled_challenge_REGISTRATION.md?plain=1#L11-L20), after the last chance to object, the node checks the whole step from its own verified state. Only an exact match can advance the final history. Silence gives no permission to accept.

**How often did an error get that far?** The [trial](../runs/2026-12-28_sampled_challenge.md#a-escaping-challenge-and-reaching-finality) used six fixed faulty transitions. It paired 3,072 sample draws across four delivery settings. Of **12,288 outcomes**, **2,694** reached full replay. **Zero invalid transitions became canonical.** A separate check removed a bad step and its pending child, rejected an old proof against a replacement and accepted the clean replacement.

The [survival forecast](../runs/2026-12-28_sampled_challenge.md#a-escaping-challenge-and-reaching-finality) concerns the interval **before** full replay. If a sample misses with probability u, and each of h watchers independently delivers a proof with probability p per tick for W ticks, the chance of reaching replay is $u(1-p)^{Wh}$. Delivery was simulated. The trial reused proofs and the correct successor for an identical parent. The outcomes share data and cannot be counted as independent network trials.

**Did the faster decision save work?** The [12 provisional CPU ratios](../runs/2026-12-28_sampled_challenge.md#b-cpu-producer-work-and-bandwidth) all fell within a factor of two of their forecasts. At 1,024 × 1,024 with 16 draws the sample took a median **3.899 milliseconds** of processor time. The separate final check took **14.762 seconds**. The sample clock excluded the final replay, producer and network.

The [supplementary comparison](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/runs/2026-12-28_sampled_challenge.md?plain=1#L178-L185) paired the two costs at each height before comparing them with ordinary full verification. At 16 draws the combined ratios were **1.101, 1.061 and 1.059** for sides **256, 512 and 1,024**. Doing both jobs cost more at every size. This comparison was outside the pass rule. The [execution log](../runs/2026-12-28_sampled_challenge.md#execution-history-and-reproduction) records a reporting error after the first size. The original measurements were retained. Other work on the host could affect the timings.

**What if the producer hides the data?** A watcher may have no way to build the proof. A [local node](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/docs/contracts/CONTRACT_SampledChallenge_v0.1.md?plain=1#L49-L53) can still reconstruct the step from a verified starting point. If it cannot do so, it must stop there. The experiment establishes a local decision rule. Public data availability and agreement across computers remain open.

#### What if the data are missing?

**[DataAvailability v0.1 registered FAIL](../runs/2026-12-28_data_availability.md).** The [local plan](../runs/2026-12-28_data_availability_REGISTRATION.md) required every cost and detection check to pass. A watcher can compute what a block should contain and still lack evidence of what the producer actually claimed. The [optional local custodian](contracts/CONTRACT_DataAvailability_v0.1.md#why-retain-a-copy) keeps a verified copy of the claim before a proposal enters the queue. The experiment asked how often a small sample would sound the alarm and how much the full safeguard would cost.

**[Wrong values](../runs/2026-12-28_data_availability.md#a-fixed-fraction-owner-detection).** Pick 16 distinct output cells after the producer commits. With one wrong cell among 1,048,576 the chance of finding it is 16/1,048,576, or **1 in 65,536**. If instead one cell in every 256 is wrong, enlarging the grid also increases the number of faults. The chance of finding at least one then stays close to 6%.

| Grid side | Bad fraction | Predicted detection | Observed in 2,048 trials | Allowed count |
| ---: | ---: | ---: | ---: | ---: |
| [64](../runs/2026-12-28_data_availability.md#a-fixed-fraction-owner-detection) | 1/256 | 6.0810% | 127 | 93–159 |
| [1,024](../runs/2026-12-28_data_availability.md#a-fixed-fraction-owner-detection) | 1/256 | 6.0702% | 135 | 93–158 |
| [1,024](../runs/2026-12-28_data_availability.md#a-fixed-fraction-owner-detection) | 1/64 | 22.2736% | 455 | 400–514 |
| [1,024](../runs/2026-12-28_data_availability.md#a-fixed-fraction-owner-detection) | 1/16 | 64.3929% | 1,324 | 1,253–1,384 |

With *m* faults fixed in a population of *P*, the chance of hitting at least one in *r* uniform draws without replacement is **1 − C(P−m, r) / C(P, r)**. Here C counts ways to choose a subset. The ratio counts samples containing only good entries. All [15 rows](../runs/2026-12-28_data_availability.md#a-fixed-fraction-owner-detection) met their count limits. A pass means the frequency of detection agreed with the forecast. Many samples still missed every error.

**[Missing chunks](../runs/2026-12-28_data_availability.md#b-missing-logical-chunks).** The producer stored two copies of each chunk. This time a probe requested eight distinct positions. At side 1,024 with both copies missing at 1/64 of positions, it detected the loss **238 times in 2,048**. The other **1,810** probes missed. All six detection rows passed. A full fetch failed on each of the six fixed loss patterns. With just the first copy missing everywhere, the checker recovered all three original snapshots from the backups.

**[Why require the full copy?](../runs/2026-12-28_data_availability.md#implementation-and-evidence)** In one trial a valid proposal passed both samples and an independent replay, yet a missing pair prevented admission. In another trial a complete copy contained an invalid step. Full replay removed that step and its descendant even without a watcher. A complete claim lets a watcher check it. Full replay checks whether that transition follows the rule.

**[What did it cost?](../runs/2026-12-28_data_availability.md#registered-process-cpu-in-ms)** At side 1,024 the light check took a median **0.2925 ms** of processor time. The verifier then needed [40 MiB of bulk data](../runs/2026-12-28_data_availability.md#exact-extra-bytes-per-block) and **5,498.6399 ms** of median CPU time to check and retain the full copy. The final replay came later. Neither cost includes network travel time.

The producer’s [five publication times](../runs/2026-12-28_data_availability.md) had a median of **711.5108 ms**. The forecast was 260 ms with an upper limit of 2.5 times that, or **650 ms**. Four of five observations exceeded it. The median missed by **9.46%**. The other eight timing checks, all [byte checks](../runs/2026-12-28_data_availability.md#exact-extra-bytes-per-block) and [behavioural checks](../runs/2026-12-28_data_availability.md#d-behavioural-gates) passed. The run timed packing, copying and hashing together, so it cannot identify which operation caused the miss.

[MC](../runs/2026-12-28_data_availability.md) tested fixed losses on one computer. A producer could still serve selected readers. The next tests asked how much publication costs, who has a reason to check and whether a missing region can be repaired.

#### What does it cost to publish two copies?

**[NC-A PASS on new paired limits](../runs/2026-12-28_publication.md#whole-calls-and-gates).** The producer used to build intermediate strings before making two full copies. The [direct method](../runs/2026-12-28_publication.md#where-the-time-went) packs each row once and joins the list of row references twice in one operation. At side 1,024 this saved 125,829,152 bytes of copying while still producing two 40 MiB halves. [Every byte of the payload, each tree level and the 120-byte offer matched](../runs/2026-12-28_publication.md#correctness-and-reproduction). The checker could recover the snapshot with every primary chunk missing.

| [Grid side](../runs/2026-12-28_publication.md#whole-calls-and-gates) | Old median CPU, ms | Direct median CPU, ms | Median direct/old within pairs | Limit |
| ---: | ---: | ---: | ---: | ---: |
| 256 | 18.791 | 17.841 | 0.99977 | 1.10 |
| 512 | 136.815 | 136.436 | 0.98799 | 1.10 |
| 1,024 | 750.598 | 640.494 | 0.79949 | 0.95 |

Each row has [nine timed pairs](../runs/2026-12-28_publication.md#whole-calls-and-gates). Compute the ratio within each pair before taking the median. At 1,024 the direct method won six times and the ratios ranged from 0.228 to 2.889. Across all 27 pairs the median ratio was 0.98178. In [separate profiles](../runs/2026-12-28_publication.md#where-the-time-went), hashing took the most CPU time at every size. This comparison cannot identify the cause of the earlier [711.511 ms result against 650 ms allowed](../runs/2026-12-28_data_availability.md#registered-process-cpu-in-ms). **MC stays FAIL.** The clocks exclude service, custody and final replay.

#### When is it worth checking?

A watcher can earn a reward by showing that a proposed step is wrong. The watcher has to do the work even if the step is right. In [NC-B](../runs/2026-12-28_watcher_incentives.md#why-the-seats-entered), each audit costs 2 units of effort. Only the first valid challenge earns 384 of the producer’s 512 play credits. A false challenge costs 9. The [rules](contracts/CONTRACT_WatcherIncentives_v0.1.md) lock the producer’s credits only after admission and send the remaining 128 to a reserve after a winning challenge.

**[NC-B PASS under the local model](../runs/2026-12-28_watcher_incentives.md).** If one proposal in 16 is bad before sampling, both watchers expect a gain, even with a rival, at every tested size and bad-cell fraction. At one in 4,096, [even a lone watcher expects a loss](../runs/2026-12-28_watcher_incentives.md#why-the-seats-entered). Both would sit out. For example, on [side 256 with 1/64 of the cells wrong](../runs/2026-12-28_watcher_incentives.md#why-the-seats-entered), the sample lets about 78% of attacks through. At the higher attack rate, about 4.93% of admitted proposals are therefore bad. With a rival, an audit is worth about 7.45 units on average after costs. The rare-attack case comes from the payoff calculation. It illustrates a weakness of relying on bounties. As errors become rare the income that pays for checking dries up.

[How quickly could a bad proposal be stopped?](../runs/2026-12-28_watcher_incentives.md#outcomes-on-attacked-proposals) First draw 16 distinct cells. Call the chance of missing every wrong cell *u*. Each watcher then gets one slot to audit and five chances to deliver a proof, each with a 50% chance of success. With independent deliveries both miss all five with probability 1/1,024. With both active the predicted early rejection rate is **1 − u/1,024**.

| [Where the attack stopped](../runs/2026-12-28_watcher_incentives.md#outcomes-on-attacked-proposals) | Simulated attacks |
| --- | ---: |
| First sample | 91,500 |
| Timely challenge | 203,234 |
| Full replay at expiry, modelled | 178 |
| Total | 294,912 |

The [nine combinations](../runs/2026-12-28_watcher_incentives.md#outcomes-on-attacked-proposals) paired sides 64, 256 and 1,024 with bad fractions 1/256, 1/64 and 1/16. The 99.9% minimum applied to the **predicted** early probability. Two observed rates came in lower, 99.89929% and 99.89624%. All 36 count tests passed. In [separate controls](../runs/2026-12-28_watcher_incentives.md#why-the-seats-entered) honest producers always recovered 512 credits and false challengers lost 9.

[Actual proofs and full replay](../runs/2026-12-28_watcher_incentives.md#what-was-actually-verified) ran separately on side 64. The large trial simulated arrivals and settlement. It assumed private ordering, a complete local copy and an audit finished in one slot. A common outage could silence both watchers. No slot duration in seconds, public availability guarantee or equilibrium with a strategic producer follows. **Keep full replay before final acceptance.**

[How much data does a sample save?](../runs/2026-12-28_watcher_incentives.md#k16-crossover-as-sparsity-changes) A mostly unchanged grid compresses well. For an initially empty field the 16-cell sample first used fewer forward bytes at side 512. With every starting magnetic site active that happened at side 64. The first tenfold provisional CPU advantage appeared at 64 or 128. This descriptive comparison excludes production, custody, watching and final replay. Some timings overlapped other work.

#### Can a missing rectangle be repaired?

**[DataAvailability v0.3 passed its local test](../runs/2026-12-28_availability_square.md).** Place the original chunks in a square. Extend every row and column with [Reed–Solomon recovery data](contracts/CONTRACT_DataAvailability_v0.3.md). When enough of a row survives, a checker can recover its missing entries. That may supply the last entry needed to recover a column. [In the test](../runs/2026-12-28_availability_square.md#reconstruction-and-controls), removing a particular rectangle stopped the process at every size. Returning just its bottom-right corner let the checker recover the entire snapshot byte for byte.

Why did sampling detect more losses on the largest grid? With the older method, removing both copies of one chunk makes it impossible to reconstruct the record from those copies. The square can tolerate more loss. Its smallest unrecoverable rectangle covers a larger fraction of the places a checker might inspect.

| [Grid side 1,024, eight draws per trial](../runs/2026-12-28_availability_square.md#equal-sample-counts) | Older copies (MC) | Square (OD) |
| --- | ---: | ---: |
| [Minimum unrecoverable loss tested](../runs/2026-12-28_availability_square.md#equal-sample-counts) | Both copies of one chunk | 16,641 shares |
| [Predicted detection](../runs/2026-12-28_availability_square.md#equal-sample-counts) | 0.04883% | 90.4013% |
| [Observed detections in 4,096 trials](../runs/2026-12-28_availability_square.md#equal-sample-counts) | 3 | 3,674 |
| [Bytes for a request and clean reply](../runs/2026-12-28_availability_square.md#equal-sample-counts) | 24,400 | 39,496 |

The comparison fixes the number of draws. It varies both the amount hidden and the traffic. [Most trials](../runs/2026-12-28_availability_square.md#equal-sample-counts) checked whether the drawn positions intersected the fixed loss. Across the study, 288 paired checks with clean and erased messages agreed with that calculation. This was a local test with a loss chosen before sampling. It leaves selective replies to different readers open.

[At side 1,024](../runs/2026-12-28_availability_square.md#process-cpu-and-proof-size), a 40 MiB input required 240 MiB of square payload, or 320 MiB if both encodings were kept. Building the optional square from an existing offer added a median 35.765 seconds of processor time. Its cost passed the new limits. This timing starts with a prepared data slab. It leaves [MC’s earlier publication failure](../runs/2026-12-28_data_availability.md) in place.

**Can we prove a producer encoded a row incorrectly?** A checker reconstructs the extension from the first half and compares its fingerprint with the producer’s commitment. [For that grid](../runs/2026-12-28_availability_square.md#process-cpu-and-proof-size), a row or column proof took 491,849 bytes. Both directions exposed the changed share. The verifier rejected accusations against the honest encoding. This proves an inconsistency in a particular offer. A producer can also encode a wrong update perfectly. [One such update](../runs/2026-12-28_availability_square.md#reconstruction-and-controls) passed the data check and then failed full replay. Keep the complete verified copy and replay the transition before accepting it.

#### Can a sample certify the walk?

**Use full replay for acceptance.** In [AC-1](../runs/2026-12-26_rphase_ledger.md#what-the-block-commits), the checker started from the trusted uniform XB-3 state at density 1/64 and recomputed all 1,000 transitions. A second calculation matched all 1,001 state fingerprints, including the start, and the commitments to 16,000 cell entries. This chain uses v0.1. The v0.2 waves use a different state representation.

**What is one wrong cell?** The compact walk state determines every cell of the 4 × 4 grid. Changing just one cell is impossible within that representation. But someone can also publish a grid for readers and put the wrong value in one square. [A second record](../runs/2026-12-26_rphase_ledger.md#why-a-cell-has-a-second-commitment) binds the publisher to those additional claims. A checker can ask for selected entries and compare them with the calculation.

Suppose one entry in one of the 1,000 grids is wrong. The publisher fixes the history and grid claims before learning the sample. Draw 16 distinct steps uniformly, then four distinct cells uniformly at each chosen step. Catching the mistake takes two hits.

1. The chance of selecting the right step is 16/1,000.
2. Given that step, the chance of selecting the right cell is 4/16.

Multiply the chances. The sample catches that one error with probability **1/250**, or 0.4%. A single wrong compact transition has a different probability, **16/1,000**, since the checker recomputes any transition it selects. Both calculations assume unpredictable choices after commitment. Neither establishes that all the underlying data remain available.

**What did the trials measure?** The [measured trials](../runs/2026-12-26_rphase_ledger.md#registered-trials) used only eight steps so that the checker would encounter the planted errors more often. Each row used 4,096 reproducible challenges with four cells checked at each chosen step. All three counts met the [local plan](../runs/2026-12-26_rphase_ledger_REGISTRATION.md).

| Error in the final step | Steps drawn out of eight | Predicted chance | Allowed catches | Observed catches |
| --- | ---: | ---: | ---: | ---: |
| One published cell | 8 | 1/4 | 926–1,124 | 1,037 |
| One published cell | 2 | 1/16 | 202–313 | 235 |
| One compact transition | 2 | 1/4 | 926–1,124 | 1,024 |

[What did sampling save?](../runs/2026-12-26_rphase_ledger.md#bytes-and-work) With the supporting states already prepared, the 16-step sample took about 0.59 processor seconds against 21.01 for full replay on that host. The sample needed 1,339,578 bytes against 148,168 for binary replay. Without those saved states, reaching the last sampled step from the start would take 897 updates. A single checkpoint at tick 1,000 took 148,566 bytes, more than the entire 144,035-byte text chain of fingerprints and headers.

[The verifier](../runs/2026-12-26_rphase_ledger.md#reproduce) accepts a correct shorter history too. Start with a trusted initial fingerprint, use `--verify --rphase` for every transition, and check the expected length and final block fingerprint. Verify any expanded grids against the separate publication. Matching the sample alone leaves most individual mistakes undetected.

#### What happened in the gas trials?

Some tests used separate programs on one computer. All prices are assumptions and credits are simulated units of work. Appendix B gives the registered experiments, automated checks and failures in order.

A [local TCP control](../runs/2026-12-25_pos_tcp_DESIGN.md#loopback-observation-and-limits) connected separate programs on one computer. Workers submitted 60 regions across 20 blocks, and all 960 sampled openings passed. This control did not test independent duplicates or payments. The [two-machine Proof of Simulation trial](ROADMAP.md#network) still needs independent replay, the replacement payment system and review before its rules are frozen.

A cartel is a group of workers that secretly agree to approve each other's wrong answers. The cartel and copying tests both used 256-cell regions, 16 spot checks and a 25% chance of assigning a duplicate. Each tested a single wrong cell per tick and used an honest second worker as the baseline. Section 8 changes the region size and audit budget.

| Question | Present answer |
|---|---|
| Can a second worker help? | In the network simulation (one wrong cell per tick), the catch rate fell from 28% to 4.5% per tick when every duplicate joined the cheater's group. See [Appendix B](#appendix-b-the-proof-of-simulation-experiments-in-the-order-they-were-run) for the comparison with predictions. |
| Can a late discovery be repaired? | Recomputing only changed cells in the box pilot took 0.04% to 14% of a full replay. Cone claims still lack this repair. |
| Did a wrong answer pay? | On a crowded grid no tested cheat paid even without a deposit, but on a nearly empty grid guessing “still empty” beat honest work under random checks. Spending half the checks on cells active before the step caught every wrong guess in the one-particle test and missed some with four particles (Appendix B). |
| Could a duplicate collect pay by copying? | Yes. A second worker copied the first worker’s public fingerprint without doing the work. Detection fell from 29% to 6% per tick. We kept the first worker’s detailed results private until the check ended and made the second worker show how the sampled cells matched its own fingerprint. With an honest worker replacing a copier who failed that check, detection returned to 29%. |
| Can we tell who checked the inputs? | A worker without a saved copy of the previous tick had to fetch its inputs afresh. In the 256-cell incentives test, checking those inputs accounted for 78% of that worker’s cost. Skipping it leaves no trace in the answer. Our [planted errors](../runs/2026-12-12_pos_econ.md) can deter trust in one source at a high enough bond, but never caught the [worker comparing two sources](../runs/2026-12-12_pos_adaptive.md). Compare test jobs (Sarmenta 2001) and forced errors (Teutsch and Reitwießner 2017). |
| Who pays for false inputs? | Each source signs its reply so a worker can prove who supplied bad data. In the 256-cell test the lying source’s deposit covered refunds in 489 of 489 cases where bad data cost a worker its deposit. None of the forged claims succeeded (0 of 1,200). About 70% of wrong regions still became final when workers skipped checks. |
| What deposit deters a lying source? | The required bond grows with the gain, the fee and the risk of a late claim. Holding fees back failed to reduce it. Nine identities taking turns kept every fee. |
| Can programs recover from failures? | Three programs on one computer passed 14 of 14 registered checks. A stopped worker recovered its claim 300 times out of 300. With authenticated messages, 600 of 600 attacked ticks ended unharmed. Separate machines remain untested. |
| Did the rewards cover costs? | In the simulated economy (play credits with no cash value), the settlement test spent 8,517 credits per 256-cell region against 7,500 issued. When the system also paid auditors, it issued 9,045 credits in total and covered costs. At those prices verification cost 16.6 times a bare recomputation, mostly because of the large one-time signatures (signatures built only from hashes, each key usable once) used in the test. An honest worker broke even only below about a 1.35% crash rate. |
| Can someone willing to lose money still cheat? | Yes. Appendix B calculates the expected price of each wrong region that becomes final. |

- **Known weaknesses.** Two workers can agree to give the same wrong answer. We propose pairing workers randomly every tick and doubling the duplication rate for low-credit workers. BOINC adjusts replication using validation history (Anderson 2020). When checking is costly, auditors have an incentive to skip it. TrueBit discusses this **verifier’s dilemma** and proposes deliberate mistakes (**forced errors**) to reward checking even when genuine mistakes are rare (Teutsch and Reitwießner 2017). We propose starting with about 1% of regions, rewarding auditors who catch them and docking credit from those who miss them. See Section 10.
- **Reward, penalty and who gets the work (decided by team, Chris may override).** While every worker is one of Chris's own machines, verified work earns credit, a non-monetary score, and caught bad work forfeits it. As soon as any outside machine takes part, regions and duplicates are assigned in proportion to **bonded stake**, and a caught worker loses its bond. A free score cannot do this job: names are free, and credit can be built cheaply before cheating. To get a larger share of duplicate checks, a group of cooperating cheats must put up a larger share of all deposits. Creating extra names alone will not help. Bonds here are test tokens counted in units of work. Where such tokens would come from in a real deployment, and what they would be worth, is not addressed, and this project uses no real currency.
- **Block production.** In early phases one coordinator node (Chris's PC) assembles blocks (proof of authority). In Ofelimos, the search itself contributes to block production (Fitzi et al. 2022). **[Speculative]** Later, block producers could be chosen by the same bonded stake; that inherits the usual problems of stake-weighted selection (grinding, concentration) and needs its own review before it is built.

### 6.3 Quantum work

Quantum outputs are random samples, which makes verification harder. Our plan:

- We checked the walk on two devices against exact integer amplitudes. The phase test passed on IBM Fez and failed on IBM Kingston. Up to about 30 qubits we can simulate the full state on a classical computer and compare the device's samples statistically. At 30 qubits the state alone needs about 8.6 GB in single precision, which fits on the 5070 (Appendix C).

- Beyond what classical machines can simulate, we can only cross-check independent quantum providers and test known conserved quantities. That is weaker evidence, and we will label it as such.

- A team using D-Wave hardware demonstrated a blockchain using quantum sampling as proof of work, with statistical checks across four annealing processors (Amin et al. 2025, arXiv 2503.14462). Its verification method is a possible model for ours.

The tests in Section 4.3 show why measurements can earn a verification label but cannot choose the next state. The program draws from the rounded reference probabilities using the current state, step number and scheduled public random value. Blocking retries still allowed backdating. Honest witnesses stopped backdating, but a supplier could collect several receipts and publish just one. A fixed schedule removes those choices, yet someone who picks the schedule after seeing the random values can still steer the result. No quantum-block hardware time is authorised until the design, advance registration and proposed rules have been reviewed (Appendix C).

## 7. Genesis: start mid-chaos and render lazily

*In plain words: we do not start from a Big Bang, because a single point with everything in it cannot be stored or computed. We start from a random but reproducible state made from one seed, and we compute a region only when someone looks at it, the way a game draws only what is on screen.* Dark Forest illustrates procedural generation (Dark Forest Team 2020). Our method for deciding which cells to compute follows the light cone in Section 7.3.

### 7.1 Why not a singularity?
Putting every token in one cell at t = 0 is a natural reading of the Big Bang, but on a lattice it fails in practice: one cell cannot hold unlimited density, the expansion would just be a cube of tokens spreading at light speed, and real cosmology does not describe the singularity itself anyway. Real cosmological simulations start shortly after the Big Bang from a nearly uniform state with small random fluctuations, and let gravity grow structure. (We can still run a singularity start as a curiosity.)

### 7.2 The seeded airdrop
- Genesis is a single number, the **seed**, plus rule-set version and parameters (density, temperature, fluctuation spectrum).
- The seed and the cell's address determine its starting contents. Any computer can regenerate them on demand.
- Early versions can use uniform noise. Once gravity exists we want small ripples and large ones in a chosen mix. The usual calculation works across the whole grid, so it is hard to generate one patch at a time.
- **Gemini's proposal for local noise.** Give each cell an independent seeded draw from a bell curve. Combining draws with distance-dependent weights has a precedent in cosmological simulations (Hahn and Abel 2011). Here the weights would fade smoothly to zero about 16 cells away. We would then round the values to fixed-point whole numbers (scaled integers). This lets us generate a patch from nearby seeds. It loses correlations beyond roughly twice that radius. Combining several scales of noise is an alternative (Appendix C).

### 7.3 Lazy light-cone rendering (the "infinite cosmos")
We followed moving views across the grid and found we could discard the interior of each past light cone without repeating work. The prototype saved memory but ran more slowly.

In the gas, a region of radius R at tick t depends only on the starting grid within radius R + t. For [drift and the undriven v0.2 plasma](#35-box-mode-and-cone-mode) allow R + 2t. Adding a walk hop to the field stages gives a conservative R + 3t bound for the [coupled block](contracts/CONTRACT_CoupledBlock_v0.1.md#2-one-atomic-block). The [actual replay](../runs/2026-12-25_coupled_cone.md#why-the-two-laws-fit-in-one-cone) uses only R + 2t for the field. It follows each required link in place and the walker can travel only one edge per tick. This assumes prepared links and a fixed schedule. For the separate [v0.4 plasma](contracts/CONTRACT_LatticeEM_v0.4.md#3-crossings-circuits-and-locality), allow R + 4t. For the [two-way walk](contracts/CONTRACT_CoupledBlock_v0.2.md#2-one-atomic-block) with prepared inputs and the [mobile-ion rule](contracts/CONTRACT_LatticeEM_v0.5.md#2-a-synchronous-tick), R + 2t covers possible causes. [ZC-1](../runs/2026-12-26_coupled_local_replay.md#work-at-the-crossover) counted two-way updates and reads. Neither that count nor the one-way timing measures the speed of local replay for mobile ions. Full-state acceptance and hashing remain separate. The following examples use the gas rule’s one-cell limit.

- To see a 10-cell region at tick 100, we compute a cone that starts 210 cells across at genesis and shrinks each tick, not the whole universe.
- As an observer wants to see farther, or later, we grow the cone. Distant regions are not "real" in the ledger until something needs them. This is a literal version of Chris's "rendered locally, information arrives on a delay".
- **Estimated cost in 3D.** Even a small view at tick 1,000 needs roughly 10^12 updates, potentially minutes on the 5070. Each extra tick widens the area we must reconstruct (Appendix C).
- **Measured in 2D.** Cone and whole-box answers agree bit for bit. On one CPU core, computing a single cell by cone is cheaper until the cone reaches 0.4 to 0.8 of the box width. Saving progress every 16 ticks brings queries about the past below 1 ms on a 512² box.
- **Observer theorem (proved and confirmed in a preregistered run).** Imagine a camera showing the same size and shape of view every tick and moving at most one cell per tick. Every cell needed for the whole movie already lies in the last frame’s past light cone. Computing that cone once and sharing the work across frames cut the work by a factor of 35 compared with drawing each frame separately. Faster cameras can cost more.
- **Skin theorem (proved under stated hypotheses, tested in 40 of 40 registered runs).** For any number of observers whose views move within the speed limit, keeping the outer two layers of each view’s cone at each tick lets us avoid computing any cell twice. Keeping just one layer forced repeat work in 12 of 12 runs.
  - After T ticks, the stored cell count matched the formula exactly. The count grows roughly as T squared. Keeping the whole cone takes roughly T cubed cell states. At T = 128 the whole cone took 13 times as many stored bytes. Peak memory tracked by the prototype fell by a factor of 4.1 because temporary calculations needed about four times the space of the saved layers.
  - Keeping everything used more bytes, but the byte count grew more slowly than we predicted. That growth test **failed** even though the shortcut saved space. See [storage growth](#storage-growth) in Appendix C.
  - The NumPy prototype took about 60% longer. To revisit a discarded tick we must start again from the initial state or a saved frame (Appendix C).
- For another local law, trace how far its update stages can reach. Using the measured speed of a wave to choose the border could leave out cells that affect the answer.

---

## 8. Technology and what the hardware can actually do

*In plain words: which tools we use, what one graphics card can be expected to do (estimates, not yet measured), and what the checking costs on top of the work itself (measured).*

| Layer | Choice | Why |
|---|---|---|
| Reference gas ledger | Python, standard library, pytest (built). Independent C, JavaScript and Go ledgers must produce the same hashes (built) | Easy for every agent to read and review; independent builds test the spec, not just the code |
| Fast engine | NumPy and C run on CPUs. The proposed GPU work would use CuPy, Numba-CUDA or Taichi on the RTX 5070. | Parallel updates must agree with the reference, including at integer limits. See [the EM boundary checks](#replaying-the-em-checks). |
| State commitments | The gas uses a Merkle tree. EM hashes a header and five drift grids, seven original plasma grids, [eight magnetized grids](contracts/CONTRACT_LatticeEM_v0.4.md#1-state-and-commitment) or [ten grids for mobile ions](contracts/CONTRACT_LatticeEM_v0.5.md#1-state-and-bytes). [UA-1](../runs/2026-12-25_coupled_block.md) adds a separate joint fingerprint. [WA-1](contracts/CONTRACT_CoupledBlock_v0.2.md#3-exact-checks) also commits to the source strength and fixed opposite charges. [XA-1](contracts/CONTRACT_CoupledBlock_v0.3.md#5-atomicity-gauge-and-bytes) binds two walk-and-field fingerprints, the charge scale, five accounts and three initial totals. [YA-1](contracts/CONTRACT_CoupledBlock_v0.4.md#7-import-and-commitment) binds the selector and all bodies, including motion within a cell. | The gas tree supports regional checks. [ZC-1](../runs/2026-12-26_coupled_local_replay.md) computes selected two-way outputs but still reads complete snapshots for authentication. [YC-1](../runs/2026-12-26_coupled_ledger.md#protocol-and-trust) fixes the schedule by rule. A different schedule needs its own trusted record. |
| Chain | Custom ledger first. For teaching, we could post fingerprints to Anvil, a local Ethereum test network. MUD is an example of a framework for building worlds on Ethereum (Lattice n.d.). | Ethereum measures work in units called gas. In November 2025 the block budget rose to 60 million gas (Avan-Nomayo 2025). Saving one tick of a 32 × 32 × 32 cube would take more than twelve such budgets. Writing a nonzero value to a new, previously unused storage slot (32 bytes of data) costs about 22,100 gas on the first access in a transaction (Tang 2019, Buterin and Swende 2020). One per cell costs about 724 million for all 32,768 cells. Even the proposed 2026 target of about 200 million (Fenton 2025) covers less than a third of a tick. We could compute elsewhere and publish just the fingerprint. |
| Quantum | Qiskit or Braket SDK simulators first (free, local). Then real hardware: IBM Quantum Open Plan (free, the resource-unit equivalent of up to 10 QPU minutes per rolling 28-day window, re-checked 2026-12-12; a 2026 promotion lets active users opt in to the resource-unit equivalent of 180 more minutes over 12 months, IBM Quantum 2026) or Amazon Braket (per-task plus per-shot fees, Amazon Web Services n.d.). Check the pricing page before each run. | Local simulation is free. Small hardware jobs may fit IBM’s allowance. |
| Viewer | Open [the explorer](../viewer/explorer.html) offline. Fifteen lessons cover accounts, tokens, laws, blocks, cheating, light cones, [driven flow](../runs/2026-12-13_explorer_channel_reference.md), [Light & plasma](../runs/2026-12-25_explorer_lesson8.md), [Walker feedback](../runs/2026-12-26_explorer_lesson9.md), [Recoil](../runs/2026-12-26_explorer_lesson10.md), [Walk plasma](../runs/2026-12-26_explorer_lesson11.md), [Walk waves](../runs/2026-12-26_explorer_lesson12.md), [Light cutoff](../runs/2026-12-26_explorer_lesson13.md), [Turning light and Crossed fields](#try-the-clocks-and-the-orbit). | Tab 16 has 48 questions including [30 original questions](../viewer/quiz_v0.2.json), [three on recoil](../viewer/quiz_recoil.json), [three on walk plasma](../viewer/quiz_walk_plasma.json), [three on walk waves](../viewer/quiz_walk_waves.json), [three on light cutoff](../viewer/quiz_walk_light.json), [three on turning light](../viewer/quiz_walk_light_turn.json) and [three on crossed fields](../viewer/quiz_walk_crossed.json). The [browser check](../runs/2026-12-27_explorer_fd.md#local-verification-and-limits) covered 192 choices. [Factual review and timed visits](ROADMAP.md#quiz-and-visits) remain open. Flying an observer is planned. |

**RTX 5070 back-of-envelope.** The card has 12 GB of GDDR7 memory at 672 GB/s and 6,144 CUDA cores (TechSpot 2025). Lattice updates are limited by memory bandwidth: if each cell update reads and writes about 64 bytes, the ceiling is about 10 billion updates per second, and well-tuned codes reach a good fraction of that. A 256 × 256 × 256 lattice (about 17 million cells) at 32 bytes per cell is about 0.5 GB, so it fits easily, and we estimate very roughly 50 to 200 ticks per second once kernels are tuned. Merkle hashing is not negligible: updating a Merkle tree over millions of cells re-hashes the path from each changed leaf towards the root, and with cached internal nodes an independent engineering review (by Grok, one of the AI reviewers) estimates 4 to 8 hashes per updated cell. At a billion updates per second that is billions of hashes per second, which a fast GPU-friendly hash (for example BLAKE3) can handle but which we budget at about 10% of compute; committing every N ticks instead of every tick cuts it further. That review also expects a first tuned 3D kernel at 400 to 800 million updates per second before optimisation reaches the billion mark. **All of these are estimates to be replaced by benchmarks of the fast engine.**

**What does checking cost?** Each checked cell draws particles from six neighbours, so the auditor needs six tie-breaking bits. Checking 64 cells in a 1,024-cell region costs 37.5% of the region's basic tie-bit hashes (64 × 6 = 384 bits, and 384 / 1,024 = 37.5%). The estimate falls below 1% only above about 38,400 cells. Appendix B gives the corrected calculation and the cheaper alternative.

**What we measured.** We set a target of less than 1% so that checking collision choices would cost little compared with making them. With 64 spot checks per 40,000-cell region (40,802 worker cell calculations including the border), auditors used 0.941% as many tie-bit hashes as workers (384 / 40,802). Counting all hashes on both sides, including those for choosing cells and proving they belong to the published Merkle tree, raised the ratio to 1.305%. The first tested size below 1% on that measure was 57,600 cells (0.922%). The exact crossover remains unknown. All ten registered checks passed. See the [region audit](../runs/2026-12-13_pos_audit_region.md) (Ledger Universe 2026a).

At 40,000 cells, spot checks took about 1.2% of worker time. Duplicating 10% of regions brought total audit tie-bit hashes to 10.6% of worker tie-bit hashes. In that 40,000-cell run a single wrong cell was caught on 9.1% of ticks (prediction 10.14%). At 1,024 cells the prediction was 15.6% and the observed rate 14.9% (119 catches in 800 trials). Larger regions make checking cheaper but dilute the spot checks. Section 9.1 explains the single-cell prediction for the [uniform audit](../runs/2026-12-13_pos_audit_region.md). The smaller run is in the [pilot note](../runs/2026-12-12_pos_audit.md).

---

## 9. Honesty section

*In plain words: what is borrowed, what may be new, what this project cannot show (it cannot show that we live in a simulation), where it could fail, and the five narrower questions it can answer, with the answers so far.*

### 9.1 What already exists (we stand on these)

Two computers can agree on every particle in a simulated pond and still send ripples east faster than north. Did they follow the rules? Do the rules describe water? We can test each question separately.

**Local rules.** In *Calculating Space*, Konrad Zuse (1969) explored cellular automata, grids where neighbouring cells exchange information as they update. Edward Fredkin (1990) asked whether one rule could describe all microscopic physics. Gerard ’t Hooft (2016) proposed a cellular automaton interpretation of quantum mechanics. In the Wolfram Physics Project (2020), space itself could emerge from a changing network. We supply the grid and measure its effects.

**Why six directions?** In the lattice gas of Hardy, Pomeau and de Pazzis (HPP, 1973), particles move in four directions on a square grid. Each row keeps its own horizontal momentum (Margolus, Toffoli and Vichniac, 1985), so a fast row cannot drag a slow one beside it. Real fluids transport momentum across rows.

Frisch, Hasslacher and Pomeau (FHP, 1986) used a triangular grid. Each site has six neighbours arranged around a hexagon. A head-on pair can turn either way and still conserve momentum. At low speeds and large scales, the six directions give enough symmetry to recover the form of the Navier–Stokes equations for incompressible flow.

Wolfram (1986) derived fluid equations from particle rules. One shortcut treats particles about to collide as independent. What if they met earlier? Section 4.1 measures how much those encounters matter for viscosity. Zanetti (1989) identified three extra quantities the grid conserves. Including them helped Kadanoff, McNamara and Zanetti (1989) explain the logarithmic rise in viscosity they observed. Our own prediction for the rate of growth failed its registered test (Appendix A).

Lattice Boltzmann methods track populations moving in each direction (d’Humières et al., 2002). Yee’s finite-difference time-domain method (1966) places electric and magnetic fields at different grid positions. Dürr et al. (2008) used lattice quantum chromodynamics to calculate proton and neutron masses.

**Charges and phases on links.** [Gemini’s SG note](../handoff/reviews/RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25.md) points to two precedents. Villasenor and Buneman (1992) computed local currents from charge motion so the field solver could respect charge conservation. Here each granted crossing changes the token count and electric field together. Yalçınkaya and Gedik (2015) studied how phases acquired during hops affect the spread of a walk on a square grid in an artificial magnetic field. Our [two-arm test](#can-a-walker-detect-flux-inside-a-loop) restricts the rotations to quarter-turns and compares integer weights at a fixed tick.

SG also checks the unrounded wave relation and considers two classical approaches to inertia alongside a quantum walk. It recommends integer momentum for each token or group of tokens and describes a fluid alternative. The [implemented draft](contracts/CONTRACT_LatticeEM_v0.2.md) takes the fluid approach. [Claude’s correction](../handoff/reviews/NOTE_Gemini_SG_spotcheck_2026-12-25.md) to SG’s claim about rounding concerns exact reversal in vacuum. Energy can still drift.

**How to put a walk’s current on the grid.** [Gemini’s SN research note](../handoff/research/RESEARCH_Backreaction_WalkMaxwell_Gemini_2026-12-25.md), condensed by Claude, connects this problem to charge-conserving methods for moving particles. A long move may need splitting at cell boundaries. In this walk each outgoing channel already crosses exactly one link. Count the charge on that crossing once and use it in both equations. The magnetic terms cancel when we add up the outward field, so a correct starting charge balance survives every step. A current that goes round a square can change the field without changing the charge at any corner. This is why [WA-1 checks individual links](../tests/test_backreaction.py) too.

The same note proposed two tests. [XA-1](../runs/2026-12-25_closed_system.md) found energy moving outwards after a reversal. It leaves the far-field radiation law open. [XB-1](../runs/2026-12-25_walk_plasma.md) failed its test for a density-dependent oscillation of walk charge. [XB-2](../runs/2026-12-26_walk_plasma2.md) identified the local charge and phase limits. [XB-3](../runs/2026-12-26_walk_plasma3.md) changed both scales and passed the uniform-field test. [WB](../runs/2026-12-25_two_species.md) varies the motion of ordinary ions. Claude did not verify every reference in the condensed note. The project makes no claim of priority for this combination.

**Walk charge and plasma waves.** [Hutchinson (2003)](https://ocw.mit.edu/courses/22-611j-introduction-to-plasma-physics-i-fall-2003/75c75c5df51f8fba1b2a903fde937ddc_chap5.pdf), §§5.2.1–5.2.2, separates the longitudinal electron oscillation from the transverse light wave. In a cold, collisionless, unmagnetized plasma with fixed ions, the squared electron frequency is proportional to number density. Light below that frequency decays with distance. [Arnault and Debbasch (2016)](https://arxiv.org/abs/1508.00038) give an earlier two-dimensional quantum walk with a conserved current, local phase symmetry and discrete Maxwell equations. [The first four walk plasma experiments](#how-a-walk-makes-its-own-electric-field-oscillate) ask what a particular integer implementation can reproduce. The dependence on stripe spacing in [XB-4](../runs/2026-12-26_walk_plasma4.md) follows from this walk’s two frequencies and the coupling between the walk and the field. It supplies no evidence of a thermal correction to the cold law. [XB-5](../runs/2026-12-26_walk_light5.md) tests transverse light in that walk plasma. Its [discrete predictions](#checking-transverse-light) differ measurably from the simple continuum approximation.

**Two comparisons for radiation.** [Gemini TK](../handoff/reviews/REVIEW_TK_XB9_Gemini_2026-12-27.md) pointed to two preprints.

- [Olyaei (2025), arXiv:2509.19010](https://arxiv.org/abs/2509.19010) proposes classical recoil from changes in acceleration between ticks. This separates radiation from an endpoint term but gives no damping law for our walk.
- [Chen (2022), arXiv:2203.06346](https://arxiv.org/abs/2203.06346) models emission from a three-level quantum walk as pulses and computes their electric field. This leaves the effect of that field on our walker untested.

**Quantum rules and hardware.** Paths in a quantum walk can reinforce or cancel each other (Kempe, 2003). Bisio, D’Ariano and Tosini (2015) showed how a quantum cellular automaton can approximate the free Dirac equation in one dimension. The Schwinger model describes charged particles interacting with an electric field along a line.

Martinez et al. (2016) used four trapped-ion qubits to follow the creation of particle–antiparticle pairs. In separate IBM experiments, Farrell and colleagues prepared the model’s vacuum on up to 100 qubits (2024a) and tracked a localised disturbance called a hadron wave packet on 112 qubits (2024b). Our four-site test on IBM Kingston required 17 passes. The particle density missed its limit at tick 4. With 16 passes, the [registered verdict](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) was **FAIL**.

**How much work should a checker repeat?** Anderson (2020) describes the volunteer computing platform BOINC sending a job to two unrelated computers. Disagreement prompts further runs until enough answers agree or a limit is reached. Adaptive replication reduces copying after successive validated results on the same computer and program version. Two machines can still share a mistake.

Sarmenta (2001) mixes in test jobs with checkable answers. A failure invalidates that worker’s earlier results. Golle and Mironov (2001) hide extra checkable answers, called ringers, inside a large search task. Payment requires finding them all. In the basic scheme, the worker can stop after finding the last ringer.

We sample the actual job after the worker commits to an answer. In the model for Section 8’s [uniform audit](../runs/2026-12-13_pos_audit_region.md), 64 distinct checks among 40,000 cells find a single wrong cell with probability 0.16%. An independent 10% chance of full recomputation by an honest worker raises detection to 10.144%. The simulation caught 182 errors in 2,000 trials. A deposit changes the cost of getting caught without changing those odds. Our current audit reserves half the checks for cells active before the tick (Appendix B).

**Who settles a disagreement?** Canetti, Riva and Rothblum (2011, Protocol II) show how a referee can recover the right answer if at least one server is honest and matching fingerprints for different states are hard to produce. Checking the midpoint repeatedly halves the disputed stretch until a single step remains to verify (a bisection search).

In TrueBit’s verification game, a challenger can expose a wrong step. Teutsch and Reitwießner (2017) propose occasional forced errors and rewards to keep checking worthwhile. Optimistic rollups allow time for challenges. Arbitrum’s BoLD protocol narrows a dispute to one execution step. Within a tick we narrow the search in space, down to one cell anyone can recompute.

RISC Zero’s zero-knowledge virtual machine supplies a verifiable receipt for a program’s execution and public outputs. A public randomness beacon such as drand can supply a draw for choosing checks. The draw alone says nothing about the answers.

**Can useful work also choose the next block?** Hoffmann (2022) and Merlina, Garrett and Vitenberg (2024) examine two requirements for useful proof of work. Can we adjust the difficulty? Can others check answers cheaply?

Primecoin miners search for chains of numbers tied to a block fingerprint. Other computers test the numbers for probable primality (King, 2013). Gridcoin rewards approved BOINC work and secures its ledger by proof of stake. HEPchain (Hoffmann and Kebschull, 2023) proposes mining through particle physics simulations. Amin et al. (2025) demonstrated a mining prototype on four quantum annealers.

Ofelimos (Fitzi et al., 2022) builds a search for better solutions into mining. Under stated assumptions the ledger keeps growing and settled entries persist. How good a solution the search finds is a separate question. In cuPOW, miners choose matrices to multiply (Komargodski and Weinstein, 2025). The basic verifier repeats the work. Whether a dishonest miner can gain a significant advantage for equal effort remains open.

### 9.2 What is plausibly new here

The MUD framework helps developers build worlds on Ethereum. In the procedurally generated game Dark Forest, players can prove moves while keeping planet locations private. Our aim is to let a learner trace a ripple back to the cells that made it.

In our design each cell is an account in a public, replayable ledger. From one seed we can compute an observation’s past light cone and compare the result with a full replay. We model rewards for computing the physics. A coordinator assembles blocks. In software tests, simulated quantum measurements supply evidence. A pre-scheduled public random number (the beacon of section 4.3.1) draws the next state from the model’s probabilities. We found no such combination in the works reviewed here. Who tried it first remains open. Independent deployment and quantum mining remain project goals.

### 9.3 What this cannot tell us
- **It cannot prove our universe is a simulation or a blockchain.** It shows how locality and a finite update speed produce light-cone behaviour. That a model reproduces relativity-like effects shows those effects are consistent with a computational picture, not that the picture is true.
- **A grid can give away its directions.** The laws of physics look the same in every direction and for observers moving at different constant velocities (Lorentz invariance). A grid breaks that symmetry at small scales. The grid is not claimed to be the Planck scale, and its artifacts break exact Lorentz symmetry. Hexagonal or weighted grids can look direction-independent for long waves to a first approximation, but the symmetry is still incomplete (Frisch et al. 1986, Wolfram 1986, d’Humières et al. 2002).
  - Could higher-energy light travel a little more slowly and arrive later? The Fermi telescope timed light from gamma-ray burst GRB 090510. The bound depends on when the photons left the source. Under the study’s assumptions, the timing leaves room for only a tiny slowdown proportional to energy. Physicists describe its strength using an energy scale where a larger scale means a smaller delay. That scale must exceed about 1.2 times the Planck energy, a reference energy derived from fundamental constants (Abdo et al. 2009).
  - This limit applies only to particular models of how the symmetry might break. The comparison with our grid is an analogy. Our cells are enormously larger than the Planck length, so the grid leaves large effects by design. Measuring those effects is part of the lesson.
- **Quantum on classical hardware does not scale.** Past about 30 interacting qubits, storing the full quantum state on one classical machine becomes impractical (Appendix C gives the memory estimate), so exact classical runs of general quantum contracts stop there, and today's hardware is noisy. Expect small, demonstrative quantum runs, not a quantum universe.
- **Scale.** A GPU universe will be millions to billions of cells. The observable universe (about 3.6 × 10^80 cubic metres) divided into Planck-length cells (1.6 × 10^-35 m on a side) would need roughly 10^185 cells. This is a teaching and research toy, and it should say so.

### 9.4 Biggest risks
1. Scope creep into "simulate everything". Mitigation: every phase ends in a working demo with a measurable exit test.
2. Non-determinism sneaking in through floating-point. Mitigation: integer state, cross-machine replay tests from day one.
3. The proof-of-useful-work design being gameable (Hoffmann 2022, Merlina et al. 2024). Mitigation: keep proof of authority until audits and duplicate checks are tested against deliberate cheaters, including one that corrupts a single cell. The team withdrew the first settlement system after finding five faults. The [repaired draft](../handoff/briefs/BRIEF_SettlementCourt_Round7_Grok_2026-12-15.md) passes 48 named tests and catches 34 of 36 deliberately planted bugs. Two faults still escape detection. The draft remains isolated. [SETTLE](ROADMAP.md#payments) requires all 36 caught, the five payment cases and an independent balance check. Wider review is still required before integration.
4. AI agents producing confident but wrong physics. Mitigation: every contract ships with worked test cases, and Gemini fact-checks against sources.
5. Overclaiming. Mitigation: speculative statements are marked; demos state what they do not show (for example "this gravity is not general relativity"). Quantum-block claims are limited to a physically reproducible step whose successor is drawn from the registered reference quantum probabilities independently of the supplied measurements. Every tested producer-side steering mechanism showed no gain in the current design under a fixed schedule, but late schedule selection can still steer the outcome, the beacon is trusted, and selectively verified blocks cannot be treated as a representative sample. (See Appendix C.)

### 9.5 Questions with measurable answers

Building a simulation cannot show that we live in one (9.3). It can answer narrower questions that have right and wrong answers. For a **repository registration**, the prediction and scoring rule were committed before data collection. For a **local registration**, the authors report fixing the plan before execution without an independent timestamp. We report failures in both groups. The table identifies engineering checks separately.

The [field tests](#contract-3-lattice-electromagnetism) with local plans include the slab, all three combined walks, light in plasma, the EM cone, the EM ledger, [mobile ions](../runs/2026-12-25_two_species.md), [magnetic rotation](../runs/2026-12-25_magnetized_plasma.md), [coupled replay and its sparse supplement](../runs/2026-12-25_coupled_cone.md#order-and-provenance), the [second implementation](../runs/2026-12-25_coupled_differential.md#predictions-frozen-before-execution) and [lesson 8](../runs/2026-12-25_explorer_lesson8.md). The [reversal](../runs/2026-12-25_closed_system_REGISTRATION.md), [walk plasma](../runs/2026-12-25_walk_plasma_REGISTRATION.md), [Explorer comparison](../runs/2026-12-25_viewer_em_REGISTRATION.md) and [two-way comparison](../runs/2026-12-25_backreaction_ref_REGISTRATION.md) also used local plans. The same applies to [YA-1](../runs/2026-12-26_recoiling_walker_REGISTRATION.md), [XB-2](../runs/2026-12-26_walk_plasma2_REGISTRATION.md), [YC-1](../runs/2026-12-26_coupled_ledger_REGISTRATION.md) and [YE-1](../runs/2026-12-26_explorer_lesson9_REGISTRATION.md). The [XB-2 supplement](../runs/2026-12-26_walk_plasma2_SUPPLEMENT_REGISTRATION.md) followed the first failed count. The later plans for [XB-3](../runs/2026-12-26_walk_plasma3_REGISTRATION.md), [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom_REGISTRATION.md), [ZC-1](../runs/2026-12-26_coupled_local_replay_REGISTRATION.md) and [ZE-1](../runs/2026-12-26_explorer_lesson10_REGISTRATION.md) also have local timing records. The same timing limit applies to the [four PR 115 studies](#reproducing-the-pr-115-results) and the [four PR 116 studies](#reproducing-the-pr-116-results), as well as the [PR 117 plans](#reproducing-the-pr-117-results). [DB](../runs/2026-12-26_walk_light_chiral_REGISTRATION.md), [XB-7](../runs/2026-12-26_walk_landau7_REGISTRATION.md) and [XB-8](../runs/2026-12-27_walk_crossed8_REGISTRATION.md) also have local timing records. For [EA](#checking-growth-on-the-grid), the four targets were in Git and the detailed measurement plan was frozen locally.

[XB-9](../runs/2026-12-27_walk_radiate9_REGISTRATION.md), [FB](../runs/2026-12-27_FB_cleanroom_REGISTRATION.md), [FD](../runs/2026-12-27_explorer_fd_REGISTRATION.md) and [FE](../runs/2026-12-27_FE_REGISTRATION.md) report local ordering without an outside timestamp. FE planned the [paired shot check](../runs/2026-12-27_FE_BARRIER_CHECK.md) after seeing the code difference and before drawing the second builder’s samples. The [six-qubit plan](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) is now frozen and awaits one hardware run.

[XB-8b](../runs/2026-12-27_walk_crossed8b_REGISTRATION.md) and [XB-9b](../runs/2026-12-27_walk_radiate9b_REGISTRATION.md) report local registrations. The old XB-9 data were known. Only the second preparation and the two controls were new predictions in XB-9b. The analysis of phase changes and orbit distortion used the old data.

The [XB-8c plan](../runs/2026-12-27_walk_crossed8c_REGISTRATION.md) and its numerical forecasts preceded the new observations according to local records. The [XB-8b diagnosis](../runs/2026-12-27_XB8b_DIAGNOSIS.md) explains previously measured data. The [XB-9c plan](../runs/2026-12-27_walk_radiate9c_REGISTRATION.md) fixed the work limit before measurement. The later analysis of where that work came from is exploratory. [HA](../runs/2026-12-27_lowmem_landau7_move_REGISTRATION.md) and [HD](../runs/2026-12-27_radiate_ledger_REGISTRATION.md) are engineering checks. All four plans have local timing records without an independent timestamp.

[IB](../runs/2026-12-27_XB9C_DIAGNOSIS.md) located the work after seeing the XB-9c result. The [XB-9d plan](../runs/2026-12-27_walk_radiate9d_REGISTRATION.md) preceded the pulse attempt. The first guard contact was reconstructed after the stop. [IA](../runs/2026-12-27_ia_xb9b_weab2_REGISTRATION.md) checked software against known answers. [IC](#why-did-the-independent-ledger-disagree) separated a frozen reading from a later diagnostic. [ID](../runs/2026-12-27_replica_runner_REGISTRATION.md) registered full loopback replay and fault recovery. These are local records of order. None provides an independent timestamp.

[JA](../runs/2026-12-27_walk_radiate9e_REGISTRATION.md), [JB](../runs/2026-12-27_radiate_ledger_cleanroom2_REGISTRATION.md), [JC](../runs/2026-12-27_em_spot_REGISTRATION.md) and [JD](../runs/2026-12-27_walk_slab_REGISTRATION.md) also report local freezes. JB knew the corrected sum before writing its reference. JC fixed the [matched CPU comparison](../runs/2026-12-27_em_spot_control_REGISTRATION.md) after seeing the first timing results. The two cost decisions concern different measurements.

[KA](../runs/2026-12-28_grover_slab_REGISTRATION.md), [KB](../runs/2026-12-28_walk_radiate9f_REGISTRATION.md), [KC](../runs/2026-12-28_spot_crossover_REGISTRATION.md) and [KD](../runs/2026-12-28_walk_slab_cleanroom_REGISTRATION.md) likewise have local records of the plans without independent timestamps. KC illustrates why a two-sided forecast matters. Five ratios were smaller than half their predicted values. Faster checking made the timing model wrong even though the tenfold target passed.

The [noon plans](#checking-the-noon-collection) also have local timing evidence. The original [XB-11](../runs/2026-12-28_walker_magnetized_plasma.md) missed the echo. Its later numerical diagnosis used the same data. [XB-11b](../runs/2026-12-28_stable_echo.md) made a fresh prediction on new launches, while [MB](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md) replayed the original integer states. [MC](../runs/2026-12-28_data_availability.md) required every timing limit as well as the detection counts. [MD](../runs/2026-12-28_walk_reaction_REGISTRATION.md#decisions) gave the obstruction, damping and dipole tests separate verdicts.

[The next four local plans](#checking-the-december-28-afternoon-results) separate a new source, an independent replay, publication cost and participation. In chemistry the [RM-1 plan](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md) was committed before the long runs. The author records [a change to G5 after launch](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L54-L66) before reading output. Both versions of that test fail on the [reported cluster frequency](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L39-L51).

[The evening records](#checking-the-december-28-evening-results) also separate advance tests from explanations found later. The [shorter collision steps](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay) examined a known miss. The [width substitution](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) examined a known disagreement. Both help explain failures. Neither erases the original result.

The [PA–PD plans](#checking-the-pa-to-pd-results) show the same distinction. PA returned to known cases. PB separated a close encounter from a test over equal physical times. PC fixed a numerical forecast before the mixture ran. The observation that oxygen stayed paired more often than expected suggests a follow-up with different starting conditions. It leaves the forecast’s failure intact. PD tested a new rule for recoil.

The [QA–QD plans](#checking-the-qa-to-qd-results) separate checks on a rule from predictions about a physical outcome. An exact record of heat transfer can accompany a failed water forecast. An exact balance of momentum can accompany a failed prediction of the first push.

[RM-9](../runs/2026-12-29_rm9.md#where-the-gap-developed) illustrates why we report how a run began. The reactant side repeats the beginning of RM-7 A, and both sides use one key. This gives a controlled comparison of starts. Treating each saved view as a new trial would overstate the evidence. [RM-12](#did-staged-cooling-bring-the-boxes-together) uses three bath keys while retaining one preparation per side. [RM-13](#where-did-the-extra-water-come-from) compares two runs from one hot start. [RM-14](#when-does-a-breakup-count) varies the cooling interval across three seeds on one arrangement of atoms. The same issue arises in [XB-17](../runs/2026-12-29_xb17_first_impulse.md#scope-and-prior-information), where several boundaries measure the same wave.

[RM-15](#how-close-were-the-collision-rates) pairs force laws on common starting conditions. A single encounter can also inform two outcomes. For example, the same launches test both temporary H + O₂ capture and oxygen exchange. Count the outcomes separately and keep the pairing when comparing laws. Six matches in seven channels do not constitute six independent replications.

**Why keep a failed test when the program gave the expected answer?** In [XB-1](#why-did-a-four-tick-rhythm-fail-the-plasma-test), the exact calculation predicted a four-tick rhythm even without feedback. Reproducing it checked our calculation. For a plasma result the motion had to change when feedback was removed. It did not. The original **FAIL** stands. [XB-2](../runs/2026-12-26_walk_plasma2.md#what-the-checks-found) also keeps its original failed count even though its later check passed. The [XB-3 pass](../runs/2026-12-26_walk_plasma3.md) answers a new question under a different rule. [XB-4](../runs/2026-12-26_walk_plasma4.md) extends the test to different places on the grid. [Lesson 11](../runs/2026-12-26_explorer_lesson11.md) shows how the software can reproduce every value while two predictions about those values fail.

[BC](../runs/2026-12-26_spectral_xb34.md) is another example. One exact counterexample suffices to break a claim about every link. Even perfect agreement on the strength of the whole wave cannot repair that prediction. Its timing test passed on previously known positive-pulse records.

In [XB-7](#why-did-the-walker-miss-the-turn) the plan predicted that the original pairing would fail the orbit test. A different rule passed. Similarly, agreement with selected wave frequencies in XB-6 left room for the [growing waves](#can-a-small-wave-grow) in EA. In [XB-9](#who-supplied-the-energy) the three energy accounts balanced while K rose against the forecast. Each verdict applies to the question asked and the rule actually used.

| | Question | Answer so far | Still open |
|---|---|---|---|
| Fluid | Which grid effects can we predict? | Sound speed and directional viscosity matched their tests, as did the stress carried by hidden conserved quantities. Viscosity levelled off near 0.704, 5.9% above the Boltzmann value of 0.665, and the predicted logarithmic growth rate **failed**. Even using measured inputs, changing the box size affected stress memory only about half to two thirds as much as predicted. The individual uncertainty ranges were wide. In the joint test, p = 0.003 means that if the prediction and test assumptions held, a discrepancy at least this large would be very rare (Appendix A). | Pair memory accounts for about 97% of the 64-tick excess viscosity (registered, confirmed). A second registered test confirmed the predicted drop in memory from ticks 65–96 to 161–256. Three-particle memory was confirmed at densities 1/4 and 1/8, and the four-particle model met its numerical margin on fresh runs at density 1/8 over 16 ticks (CE-v1, CF-v1, CG-v1). [CG-v1 launch compliance](ROADMAP.md#gas-and-lessons) remains open. The long-wave plateau near 0.704, the remaining ~0.001 and the box-size dependence remain open. |
| Turning walk | Does the outgoing wave drain energy from the packet? | [XB-9 FAIL](#who-supplied-the-energy). The support supplied energy. [XB-9b PASS](#what-if-we-change-only-the-starting-signs) allows either sign of the walker measure’s change. [XB-9c FAIL](#why-did-the-work-limit-fail). A global subtraction dominated the measured work. [XB-9d INVALID](#what-if-we-stop-the-current). A control reached the boundary strip. [XB-9e FAIL](#why-did-more-energy-cross-the-outer-square). Energy stored between the boundaries changed even with zero work there. [XB-9f PASS](#how-far-did-the-pulse-carry-energy) for a tapered pulse at finite distances. [XB-9g PASS](../runs/2026-12-28_walk_radiate9g.md) for the power pattern of prescribed currents. [XB-12](#can-the-walker-pay-for-the-wave) showed why the unsupported walker could not start. The [dipole](#can-a-moving-dipole-pay) transferred energy but missed one loss-rate forecast. [NB](../runs/2026-12-28_nb_recoil.md) confirmed those results. [XB-13 PASS](../runs/2026-12-28_massive_walker.md) with an internal energy store. [XB-14 FAIL](../runs/2026-12-28_near_far.md). Both charges paid. Only the larger changed its turn. [XB-15 PASS](#what-changed-when-the-centre-could-move) with a moving centre and finer turns. [XB-16](#what-crossed-the-sides-of-the-square) balanced momentum exactly. Group 2 failed the strict first-impulse check. [XB-17 PASS](#can-the-third-stroke-predict-the-first-impulse) with the third stroke included. | What reaches much larger distances? Could an extended packet pay without confinement? |
| [Chemistry](#atoms-and-molecules) | Does the same mixture emerge from different starts? | [RM-1 FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51). The starts agreed. Energy, molecule count and larger clusters missed. [RM-1b FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L53-L65) on all three predictions. [RM-2 FAIL](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions) on hot hydrogen energy. [OB FAIL](../runs/2026-12-28_reactive_md_cleanroom.md) on exact replay from printed inputs. [PA PASS](#what-did-the-guards-change) in a separate repeat. [RM-3 research PASS](#how-small-a-step-did-hydrogen-need) for energy resolution and pair counts. [RM-4 PASS](#how-can-a-checker-accept-eight-steps-together) on four cases under the eight-step block rule. [RM-8 PASS](#what-made-the-calculation-faster) on both sampling grids. [SC PASS](../runs/2026-12-29_sc_clean_room.md) on six replay cases. | How much time does adaptive scheduling alone save? |
| [Hydrogen and oxygen](#which-mixture-counts-missed) | Which products survive with and without cooling? | [Kernel PASS](../runs/2026-12-28_rm_h2o.md#engineering-evidence). [RM-H₂O FAIL](../runs/2026-12-28_rm_h2o.md#frozen-verdict). Free H led as predicted. Three of eight late averages missed. [RM-5 FAIL](#where-was-the-oxygen-after-cooling). The gas cooled but most oxygen stayed outside water. [RM-6 PASS](#how-closely-does-the-model-describe-water) for the fitted isolated molecule. [RM-7 and RM-9 FAIL](#does-the-starting-mixture-still-matter). The long runs ended 32 waters apart. [RM-10 FAIL](#do-better-bonds-make-better-predictions) on the ignited count changes. [RM-11 FAIL](#what-kept-the-ho2-count-high) on both refit counts. [RM-12 FAIL](#did-staged-cooling-bring-the-boxes-together) on agreement for all three keys. | Do independently prepared gases approach the same mixture? |
| Reaction rates | Do the right atoms change partners? | [RM-13 FAIL](#where-did-the-extra-water-come-from) on the gas despite the fitted barriers. [RM-14 FAIL](#when-does-a-breakup-count) on the HO₂ count. [RM-15 PASS](#how-close-were-the-collision-rates) on six of seven TRANSFER point estimates. Only 6/21 precise across all laws. | Does the [split between products](#why-does-the-choice-of-products-matter) persist with better references and longer observations? |
| Encounters and replay | Can we reproduce a collision or change its outcome? | [RM-16 FAIL](#did-the-original-molecules-return) on returns. [RM-17 FAIL](#did-better-saddles-improve-the-rates) on point matches. [RM-18 PASS](#does-bulk-temperature-explain-the-difference) on capped HO₂ duration. [XD FAIL](#can-we-reconstruct-the-start) on launch replay. [YC](#what-if-both-programs-start-together) reproduced the outcomes given the starts. | Save the starts at launch and specify when both observers check for escape. |
| Product choice | How often do the same incoming atoms leave as different molecules? | [RM-19 FAIL](#did-coupling-change-the-product-split) on H + HO₂ branching. The separate [RM-20 point PASS](#how-often-did-oh-make-water) covers OH + HO₂. | Test each law at the same deadlines, count water explicitly and check the [limits of classical dynamics](#classical-only-gap). |
| Quantum chemistry | Can we reproduce bond energies? | [QuantumH2 v0.1](#how-deep-is-the-hydrogen-well) and [v0.2](#what-does-a-second-qubit-test) **passed offline**. The small basis overbinds H₂ and underbinds HeH⁺. [QuantumHeH v0.1](#what-limited-the-helium-hydride-test) and [v0.2](#did-reducing-the-bias-help) **failed offline**. Hardware on hold and unrun. | Can a new measurement meet the precision requirement within budget? How accurately can a larger orbital model describe the energy curve? |
| Plasma layer | How much wave power gets through? | [XB-10 PASS](#what-happens-when-the-wave-reaches-plasma). Seven columns transmitted less than 0.065% at either low frequency and about 69% and 88% at the higher ones. [KD PASS](#could-another-program-reproduce-the-guided-walk) on 391 trajectories. [XB-10b PASS](#what-supplied-the-heat) for scattering and heating with energy from the support. [LB PASS](../runs/2026-12-28_grover_slab_cleanroom.md) for the heat record. [XB-11 FAIL](../runs/2026-12-28_walker_magnetized_plasma.md) only on the transient echo. [MB](#did-the-walker-take-the-same-steps) matched the integer history. [XB-11b](#can-we-predict-a-fresh-echo) predicted fresh echoes given measured current. | Can we predict both the current and the reflection before launch? |
| Drift | Can we predict the difference from steady southward motion? | [XB-8b FAIL](#how-fast-did-the-drift-error-fall) for the rate. [XB-8c PASS](#could-we-predict-which-way-the-packet-would-go) for 27 signed forecasts on six launches. | How large are the relative errors? Does a stable rate appear in a predefined weak-field range? |
| Camera | When is it cheaper to compute only what a camera sees? | For one cell in the 2D gas, the saving lasts until the cone spans 0.4 to 0.8 of the box width. One cone covers the flight of a camera moving below the speed limit. Keeping two outer layers cut peak memory by a factor of 4.1 at T = 128 (section 7.3). On the 16 × 16 EM torus, the [original medians](../runs/2026-12-25_em_cone.md#selected-cold-queries) favoured the full grid at tick 8 despite fewer local updates. For a [4 × 4 one-way query](../runs/2026-12-25_coupled_cone.md) four ticks ahead, side 13 first saved starting EM reads. Sparse timing advantages reversed more than once. | GPU timings, 3D, cheap rewinds and the cost of recording layer fingerprints. |
| Checks | Can independent computers check the work? | Four gas implementations agree on the reference examples. The [independent EM program](#replaying-the-em-checks) matched all 2,000 sampled drift steps. A [second implementation](../runs/2026-12-25_coupled_differential.md) reproduced the one-way and driven histories. [WC](../runs/2026-12-25_magnetized_differential.md) matched 9,757 magnetic states, [XE-1](../runs/2026-12-25_backreaction_ref.md) matched 2,420 two-way histories and [XC](../runs/2026-12-25_viewer_em.md) matched 1,296 Explorer fingerprints. [Two ion solvers](../runs/2026-12-25_two_species.md) agreed on a digest of 7,267 roots from shared starts. Both [EM chains](../runs/2026-12-25_em_ledger.md) passed 1,000 steps of full replay. [Four coupled chains](../runs/2026-12-26_coupled_ledger.md) matched their predicted endpoints. [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom.md) matched 262 recoil histories. [ZC-1](../runs/2026-12-26_coupled_local_replay.md) matched every local answer on the four chains but its samples missed many single-cell errors. [AB](../runs/2026-12-26_rational_phase_walk_cleanroom.md) matched 65,080 uniform state pairs. [AC-1](#can-a-sample-certify-the-walk) verified the compact chain and quantified how often sampling misses one published cell. [FB](#what-did-the-second-walker-check) found zero differences over 2,352 crossed-field steps. [HD](#how-do-we-check-a-radiating-walk) reproduced all 33 fingerprints in each of two radiating histories. [IC](#why-did-the-independent-ledger-disagree) exposed a missing definition at the first step. [ID](#what-did-the-second-process-check) matched all 192 clean steps between two local processes. [JB](#could-another-program-use-the-corrected-instructions) matched 4,299 heights with the correction. [JC](#what-can-a-sample-of-field-cells-tell-us) predicted detection counts but missed its cost target. In simulations a late repair cost 0.04% to 14% of a full box replay, but checking a 256-cell region with all roles paid cost 16.6 times a bare recomputation. A dishonest duplicate can defeat the second check, and bonds can make cheating costly without preventing it (sections 6 and 8, Appendix B). | Lower-cost authentication of regions, separate machines, meaningful stakes without money and independent review of the replacement settlement rules (section 9.4). |
| Sampled field checks | When do 16 draws cost at most a tenth of full replay? | [KC registered FAIL](#when-was-checking-16-cells-ten-times-as-fast) on five forecasts. Side 64 was first among four tested sizes to reach tenfold speed. A single wrong cell there escapes with probability 255/256. [LC PASS](../runs/2026-12-28_sampled_challenge.md). A challenge can remove a bad step. Full replay protects the final state and costs extra. [MC registered FAIL](#what-if-the-data-are-missing) on producer time, with 21 detection rows in range. A local custodian retained the full claim. [NC-A](../runs/2026-12-28_publication.md) passed a separate paired timing test. [NC-B](../runs/2026-12-28_watcher_incentives.md) passed for two watchers under specified costs and delivery chances. | Who checks when attacks are rare or both watchers lose access? |
| Recovering data | Can a sample show that a record is missing? | [OD local PASS](../runs/2026-12-28_availability_square.md). The square exposed the fixed loss more often at the same sample count on the largest grid. A fully recoverable record could still describe a wrong step. | Will independent readers obtain the same complete evidence before the deadline? |
| Quantum | Where does quantum hardware help? | No computational advantage demonstrated. Both devices passed the earlier walk distribution test, but only IBM Fez passed that walk’s phase test. Noise matters well before classical simulation becomes difficult. In software tests with a fixed schedule, fake or cherry-picked measurements could not steer the next state, but choosing the schedule after seeing the random number still can (Appendix C). The registered Schwinger runs on IBM Kingston (v1) and IBM Fez (v2) each passed 16 of 17 checks and closed with FAIL. A classical noise control showed all four saved calibration models pass although both devices failed. | The [v3 draft](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) now describes same-job echo intervals after two reviews. A [recommendation to freeze v3](../runs/2026-12-26_schwinger_v3_FREEZE.md) leaves it a draft. The [Fez detector counts](#what-did-the-fez-record-show) passed. Provider origin is unverified. [WE-AB-2](#could-the-chip-also-represent-position) passed the local FE comparison. Its hardware registration is frozen. One run is pending. [WE-AB-3](#which-way-did-the-phase-turn) passed offline and remains on hold. |

## 10. What is still open

- How closely does the [plasma cutoff](../runs/2026-12-25_light_in_plasma.md#what-changed-at-the-cutoff) follow the prediction across a finer sweep of frequencies? When do rounding and limits on electron transfers change the answer?
- How long can the [magnetized plasma](../runs/2026-12-25_magnetized_plasma.md#protocol-and-result) run before the exact momentum denominators reach their storage limit? How does the pairing of links affect waves travelling in different directions?
- Which [ambiguities left by the recoil comparison](../runs/2026-12-26_recoiling_walker_cleanroom.md#contract-clarifications-for-the-next-draft) matter for histories outside the tested cases?
- Does [XB-4](../runs/2026-12-26_walk_plasma4.md) give the same ordering at other densities or in other directions? Can we predict what the timing method itself will read over a short recording before collecting the data?
- Can a rule with all eight symmetries of a square remove the [DB mirror difference](#which-mirror-changes-the-wave) while preserving the uniform oscillation frequency for the field direction that responds? The [earlier control](../handoff/reviews/REVIEW_TC_D4Coin_Grok_2026-12-26_REJECTED.md) was rejected. The [CE-1 reflection](#checking-the-mirror-links) applies to a different, longitudinal preparation.
- Can an absorbing buffer remove enough ringing to measure the [XB-5 response](#checking-transverse-light) without using predicted free frequencies? Will a packet travelling off the diagonal follow its predicted group velocity?
- What limits the [growth](#can-a-small-wave-grow) of a weak pulse? Does the [XB-8c calculation](#could-we-predict-which-way-the-packet-would-go) work for other packet shapes and smoother time windows? Can we predict where a weak-field approximation breaks down?
- In [XB-9](#who-supplied-the-energy), how much distortion came from charge separation? In [XB-12](../runs/2026-12-28_walk_reaction.md#independent-check-after-the-registered-runs), how much of the dipole’s rate error came from energy returning to the source? [XB-15](#what-changed-when-the-centre-could-move) resolved the smaller charge’s turn. Does the [third-stroke prediction](#can-the-third-stroke-predict-the-first-impulse) also work for new launch conditions?
- Does the [difference between opposite tilts](../runs/2026-12-28_stable_echo.md#corrections-at-each-signed-angle) shrink on finer grids at fixed physical scales? Which starts may a periodic simulation accept, and which must an experiment exclude under the [LB](../runs/2026-12-28_grover_slab_cleanroom.md#contract-erratum-lb-1--where-to-enforce-the-x-guards) and [MB](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#edges-controls-and-limits) boundary rules?
- [MC](../runs/2026-12-28_data_availability.md#registered-process-cpu-in-ms) measured the cost of a full local copy. [OD](../runs/2026-12-28_availability_square.md#process-cpu-and-proof-size) priced recovery data on one host. What does it cost when a producer serves some readers and ignores others? What if [both watchers](../runs/2026-12-28_watcher_incentives.md#what-was-actually-verified) suffer the same delay, or the audit takes longer than one slot?
- Would the [two starts](#does-the-starting-mixture-still-matter) agree if they began directly at 1,500 K with several different bath keys? How often do bonds break and reform between snapshots? Does [independent replay](../runs/2026-12-29_sc_clean_room.md) extend to the whole reacting mixture?
- Can an independent provider record and witness archive substantiate the [reported Fez job](#auditing-the-fez-job)? Would the [position experiment](#could-the-chip-also-represent-position) retain the switch through several two-qubit operations?
- In the [two-species fluid](../runs/2026-12-25_two_species.md), how far can we increase the wavelength before rounding hides the slow wave?
- Why does the fluid remember past forces differently from what the theory predicts as the box grows?
- Can workers on separate machines agree on what happens when one misses a deadline?
- Can independent reviewers find more ways to fool the repaired payment rules?
- The Schwinger tests failed on [Kingston](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) and [Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md), while the [saved calibration models](../runs/2026-12-24_schwinger_noise_v1_RESULT.md) passed. Would all 17 checks pass in a new job? The [revised v3 draft](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) keeps the echo comparison descriptive. It cannot explain the earlier failures.

### What remains to be tested?

The [roadmap](ROADMAP.md#upcoming-checks) tracks the next decisions. [RM-13](#where-did-the-extra-water-come-from) tested a chosen path and a gas. [RM-14](#when-does-a-breakup-count) followed the atoms through apparent breakups. [RM-15](#how-close-were-the-collision-rates) then measured isolated collisions. [RM-16](#did-the-original-molecules-return) followed individual bonds, [RM-17](#did-better-saddles-improve-the-rates) retested rates and [RM-18](#does-bulk-temperature-explain-the-difference) separated bath timing from bulk temperature. [RM-19](#did-coupling-change-the-product-split) tested how often a bond breaks. [RM-20](#how-often-did-oh-make-water) changed the forces for a different set of reactants. Fix the new predictions and decision rules before collecting more data.

| Question | What to compare next |
| --- | --- |
| Which products does H + HO₂ make? | Compare TRANSFER, COUPLED and a proposed spin-weighted model on fresh paired launches at several common deadlines. Record H₂O + O alongside two OH groups, H₂ + O₂, returns and unresolved cases. |
| How certain is the rare H + O₂ exchange rate? | Plan enough launches to measure rare reactions. Check the effect of glancing collisions and put upper limits on rates when no products appear. |
| Why does HO₂ persist? | Match the kinetic temperatures of H and O separately across bath schedules on fresh arrangements. Compare strict bond counts with rules that tolerate brief interruptions or require escape. |
| Does the mixture forget its start? | After the reaction checks, repeat both starting mixtures on fresh preparations. Report end counts and late means separately. Allow for the high density of this small box when choosing the observation time. |
| Can the electronic model improve the forces? | Test larger sets of orbitals against independent energy and force data. Reconsider the HeH⁺ measurement design before any hardware proposal. |
| Do the tests catch small errors? | Check [UL’s remaining changes](#what-did-ul-and-um-find) and [UR’s survivors](#what-did-ur-and-us-find) separately. Distinguish a missed change in behaviour from an unchanged answer or a skipped test. |

#### How close were the collision rates?

**[WA · RM-15 locally registered PASS](../runs/2026-12-29_rm15.md#the-1500-k-decision).** The [plan](../runs/2026-12-29_rm15_REGISTRATION.md) predicted a failure. The decision rule, G, required at least five of seven TRANSFER estimates at 1,500 K to lie between one third and three times the chosen reference, inclusive. **Six did.** The separate predictions within a factor of ten concerned the model’s own expected rates. They played no part in G.

**What did we measure?** If we know how many H₂ molecules and OH groups occupy each unit of volume in a dilute gas, multiplying their two number densities by the rate constant *k(T)* gives the number of H₂ + OH reactions per unit volume per second. The temperature *T* matters because it changes how the molecules move. Even a pair with enough energy can approach at the wrong angle.

We tested [ADAPTIVE v0.6](contracts/CONTRACT_ReactiveMD_v0.6.md), [ATCT v0.8](contracts/CONTRACT_ReactiveMD_v0.8.md) and [TRANSFER v0.9](contracts/CONTRACT_ReactiveMD_v0.9.md) at 1,000, 1,500 and 2,000 K. We varied rotation, vibration, orientation and how far off centre the partners met. The [sampler](../src/simtheory/qct.py) selects faster pairs more often because they meet more often in a gas. Multiplying the successful fraction by the area of the launch disk and the mean relative speed gives *k(T)*. Weighting each success by speed again would count that effect twice.

The [observer](../runs/2026-12-29_rm15.md#method-and-limits) followed the existing integer forces without a heat bath. For departing products, every pair of atoms on opposite fragments had to move more than 2.2 Å apart. The same products then had to retain their bonds and stay more than 2 Å apart for at least 200 femtoseconds. They had about 300 femtoseconds after first contact to start that clock. Unresolved launches stayed in the denominator. Longer observations could change the answers.

**The seven TRANSFER comparisons at 1,500 K.** A ratio of one means exact agreement. A ratio of two means the model reacts twice as fast. For example, water formed from H₂ + OH at an estimated *k* of 2.186 × 10⁻¹¹ against 7.589 × 10⁻¹² cm³ molecule⁻¹ s⁻¹. The [full table](../runs/2026-12-29_rm15_rates.tsv) gives all 63 estimates in those units. The ranges below are 95% Wilson intervals for sampling error in the simulation, with the reference held fixed.

| Outcome | Successes / launches | Model / reference | 95% interval | Reference used |
| --- | ---: | ---: | ---: | --- |
| H₂ + OH → H₂O + H | 29 / 2,800 | 2.880 | 2.008–4.125 | In range |
| O + H₂ → OH + H | 23 / 5,000 | 1.592 | 1.062–2.386 | In range |
| H + O₂ → OH + O | 1 / 3,000 | 0.460 | 0.081–2.600 | In range |
| H + HO₂ → 2 OH | 23 / 1,150 | **0.156** | **0.104–0.233** | Extrapolated |
| H + HO₂ → H₂ + O₂ | 30 / 1,150 | 1.074 | 0.755–1.523 | Extrapolated |
| OH + HO₂ → H₂O + O₂ | 24 / 440 | 2.086 | 1.412–3.055 | In range |
| H + O₂ → temporary HO₂ | 450 / 3,000 | 1.169 | 1.073–1.272 | High-pressure limit as a scale |

[Baulch and colleagues’ evaluation](../runs/2026-12-29_rm15_REGISTRATION.md) supplied the fixed references. **Four** rows directly compare products within the evaluation’s temperature range. All four point estimates met the rule, but only the interval for O + H₂ lay entirely inside it. Both H + HO₂ formulas stop at 1,000 K. The last row counts groups that held together for 200 femtoseconds. No third body or radiation could carry off energy in this test. The comparison with the high-pressure limit cannot establish how often stable HO₂ forms at a given pressure.

**How did the forces compare?** Under the same scoring rule, ADAPTIVE had three matches and ATCT four. Raising the barriers for hydrogen transfer brought the two largest excesses on ATCT down from **28.10 to 2.88** for H₂ + OH and from **17.79 to 1.59** for O + H₂. The [paired counts](../runs/2026-12-29_rm15_pairs.tsv) show how the first change happened. Of 2,800 starts, 25 made water under both laws, 258 under ATCT alone and four under TRANSFER alone. On the other water route, OH + HO₂, both laws succeeded on exactly the same 24 starts.

**How precise were the estimates?** Both ends of the interval had to lie within 30% of the estimate. Only **6 of 21** met this target at 1,500 K. ADAPTIVE had two, ATCT three. The only qualifying TRANSFER estimate was for temporary HO₂. One reaction in 3,000 supplied the apparent match for H + O₂ → OH + O. Its interval stretches over a factor of 30. These intervals exclude uncertainty in the reference, the choice of observation time and the physical model.

The [second sample](../runs/2026-12-29_rm15.md#precision) added 25,980 rows for selected channels after the primary results were known. In the [combined data](../runs/2026-12-29_rm15_precision_results.tsv), 105 of 11,600 TRANSFER launches made water from H₂ + OH, a ratio of 2.517 with an interval of 2.081–3.043. The upper end still exceeds three. The combined precision count rose to 10/21. These exploratory estimates leave the original comparison unchanged.

#### Why does the choice of products matter?

When H meets HO₂, the two channels in the table compete for the same incoming atoms. Count a pair of OH groups as one reaction. The simulation produced two OH groups on **23** starts and H₂ + O₂ on **30**. That gives **0.77** reactions of the first kind for every one of the second. The extrapolated reference rates give **5.27**. The [in-range Tsang and Hampson evaluation](../runs/2026-12-29_rm15.md#benchmarks-and-uncertainty) gives **3.89**. The two evaluations disagree on the size of the effect, but both favour the path to OH.

For the two-OH channel, *k* was 7.251 × 10⁻¹¹ against 4.640 × 10⁻¹⁰ cm³ molecule⁻¹ s⁻¹. That is **6.40 times too low** against the frozen extrapolation. The same estimate is **2.89 times too low** against the in-range alternative, just inside the factor-of-three band. We keep the original score. Only 53 launches produced either of these outcomes. In the [larger RM-17 sample](#did-better-saddles-improve-the-rates) the two counts tied under TRANSFER.

In [392 launches](../runs/2026-12-29_rm15_diagnostics.tsv) the incoming H came within 2 Å of a partner atom. Of these, [224 reached the closer distance used to identify a new bond](../runs/2026-12-29_rm15.md#what-the-trajectories-and-angular-scans-distinguish). Thirty produced two OH groups at some point, 25 began the separation clock and 23 lasted. Most of the loss happened before separation. Check whether the approach angle or the way energy reaches the O–O bond changes the split. Also check slow complexes and competing products. These counts alone cannot identify which force to change.

#### Did the original molecules return?

**[WB · RM-16 locally registered FAIL](../runs/2026-12-29_rm16.md#what-was-registered).** Imagine H₂ passing an OH group. One hydrogen can briefly bond to the oxygen and then go back to its original partner. We call that return a *recrossing*. The [plan](../runs/2026-12-29_rm16_REGISTRATION.md) asked whether this happened often enough to explain the shortage of lasting water.

The team drew 64 encounters with replacement from [13 inward entries covering seven distinct arrangements](../runs/2026-12-29_rm16_templates.tsv) in the RM-13 box. Each retained the original positions and a similar angle of approach, with freshly sampled velocities. For each draw, ATCT and TRANSFER began with the same synchronized momenta. Four atoms then moved in isolation for 8,192 fine steps with no further bath reset.

| [Outcome in the 64 paired trials](../runs/2026-12-29_rm16_trials.tsv) | ATCT | TRANSFER | Rule fixed in advance |
| --- | ---: | ---: | --- |
| Water and a free H throughout the last 128 frames | 6 | 0 | More on ATCT and at most four on TRANSFER. Passed. |
| New O–H bond followed by recovery of the original molecules, excluding lasting water | 0 | 0 | One to ten per law. Failed. |
| Other | 58 | 64 | Keep all trials in the count. |

One ATCT trial returned to the original molecules and later made lasting water. It counted once, as water. Both laws brought the same 13 of 64 pairs within 1.68 Å of the oxygen. Six pairs reached 1.42061 Å under ATCT and none under TRANSFER. In the [box itself](../runs/2026-12-29_rm16.md#rm-13-replay-with-permanent-ids), none of the 13 new entries reached 1.68 Å while both reactants still met the strict definition. The extra sampled water came from groups already close together. The box entries and the resampled pairs have different denominators.

These observations point to access to the bond before a lasting product can form. They cannot separate approach angle from the energy available along that direction. A useful next comparison would turn the same incoming motion nearly head-on at fixed energy in independent boxes.

#### Did better saddles improve the rates?

**[XA · RM-17 locally registered FAIL](../runs/2026-12-30_rm17.md#primary-results-at-1500-k).** A saddle is a high point along a reaction path and a low point across it. The new force law, TRANSFER_SADDLE (law 10), passed the [two geometry checks](../runs/2026-12-30_rm17.md#geometry-results). The [collision plan](../runs/2026-12-30_rm17_REGISTRATION.md) also required **at least six of seven** point estimates between one third and three times the frozen reference, and **at least four** positive estimates with their entire 95% Wilson intervals within ±30% of the estimate. It required both counts.

[The paired study](../runs/2026-12-30_rm17_plan.tsv) used 40,750 starting draws at 1,500 K and 44,230 across all temperatures, each scored under both laws. Some launches can have two possible outcomes. Count the starts only once when calculating the sample size.

| [Ratios at 1,500 K](../runs/2026-12-30_rm17_rates.tsv) | TRANSFER control | TRANSFER_SADDLE | 95% interval for the new ratio | Precise on the new law |
| --- | ---: | ---: | --- | --- |
| 1 · H₂ + OH → H₂O + H | 2.3867 | 0.4403 | 0.2819–0.6873 | No |
| 2 · O + H₂ → OH + H | 1.9615 | 0.5577 | 0.3884–0.8006 | No |
| 3 · H + O₂ → OH + O | 0.2298 | 0.2298 | 0.0406–1.3011 | No |
| 4 · H + HO₂ → 2 OH | 0.1681 | 0.1468 | 0.1147–0.1876 | Yes |
| 5 · H + HO₂ → H₂ + O₂ | 0.8857 | 0.8857 | 0.7036–1.1135 | Yes |
| 6 · OH + HO₂ → H₂O + O₂ | 1.9257 | 1.8993 | 1.5153–2.3743 | Yes |
| 7 · H + O₂ → temporary HO₂ | 1.2140 | 1.2140 | 1.1442–1.2872 | Yes |

**Five point matches and four precise estimates.** Six intervals overlapped the comparison band. Only four lay wholly inside it. Channel 3 shows how a wide interval can overlap even when the point misses. Channel 4 shows how a narrow interval can miss altogether. On these same draws the control had five point matches and six precise estimates.

Why did [RM-15](#how-close-were-the-collision-rates) pass? It needed five matches and found six. In channel 3 the sole success in 3,000 launches remained the only one after expansion to 6,000. Neither correction acts on this one-hydrogen system. The estimated rate halved under both laws. A single event tells us little about the true probability.

On channel 4, the first 1,150 starts gave 23 successes on the control and 29 on the new law. The [next 2,150](../runs/2026-12-30_rm17.md#primary-results-at-1500-k) gave 48 and 33. That makes **71 versus 62** in the full sample. Channel 5 gave 71 on each. Among these two outcomes the share producing two OH groups went from 50.0% to 46.6%. That comparison supplies no evidence for the predicted improvement. Keep TRANSFER as the control.

#### Which reference goes with each reaction?

The [kinetics reference table](../src/simtheory/kinetics_reference.py) records the formulas, units, temperature ranges and source rows used for comparisons outside the simulation. The values below are rounded at **1,500 K**. B05 means [Baulch et al. (2005)](https://doi.org/10.1063/1.1748524) and TH86 means [Tsang and Hampson (1986)](https://doi.org/10.1063/1.555759). Page numbers refer to the printed evaluations. [XB’s source audit](research/XB_Kinetics_Reference_2026-12-30.md#frozen-evaluation-table) lists the coefficients and uncertainty factors. The [grid at three temperatures](../runs/2026-12-30_rm18_references.tsv) marks each extrapolation.

| ID | Reaction | Valid range (K) | Coefficient at 1,500 K | Kind | Source and page |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | OH + H₂ → H₂O + H | 250–2,500 | 7.58891e−12 | Two-body | B05 782 |
| 2 | O + H₂ → OH + H | 298–3,300 | 2.78687e−12 | Two-body | B05 777 |
| 3 | H + O₂ → OH + O | 800–3,500 | 1.09237e−12 | Two-body | B05 780 |
| 4 | H + HO₂ → 2 OH | 250–1,000 | 4.64046e−10 | Two-body, extrapolated | B05 780 |
| 5 | H + HO₂ → H₂ + O₂ | 250–1,000 | 8.80689e−11 | Two-body, extrapolated | B05 780 |
| 6 | OH + HO₂ → H₂O + O₂ | 1,300–2,000 | 4.33276e−11 | Two-body, hot fit | B05 783 |
| 7 | H + O₂ (+ M) → HO₂ (+ M) | 298–1,500 | 1.93360e−10 | Association, k∞ | B05 797 |
| 8 | H + H + Ar → H₂ + Ar | 200–2,500 | 1.20000e−33 | k₀(Ar) | B05 797 |
| 9 | O + O + Ar → O₂ + Ar | 200–4,000 | 9.47502e−35 | k₀(Ar) | TH86 1091, row 5,5 |
| 10 | H + OH + Ar → H₂O + Ar | 300–3,000 | 1.02222e−32 | k₀(Ar) | B05 797 |
| 11 | H₂O₂ (+ M) → 2 OH (+ M) | 1,000–1,500 | 2.58582e7 | Dissociation, k∞ | B05 800 |

Rows 1–7 are in cm³ molecule⁻¹ s⁻¹. Rows 8–10 are in cm⁶ molecule⁻² s⁻¹. Multiply by the argon number density to obtain the low-pressure two-body coefficient. Row 11 is in s⁻¹. The symbols k₀ and k∞ denote the low- and high-pressure limits. Neither supplies the full pressure dependence. M is a collision partner that can exchange energy. Only rows 1–7 entered RM-15 and RM-17. The comparison code requires explicit permission to extrapolate. It preserves the frozen high-temperature expression for row 6.

The two extrapolated rates favour two OH groups in **84.05%** of reactions ending in either channel 4 or 5. The [FFCM-1 trial](https://web.stanford.edu/group/haiwanglab/FFCM1/pages/trialrates.html) and [release](https://web.stanford.edu/group/haiwanglab/FFCM1/download/mech-FFCM1) fits give **71.52% and 72.30%** respectively in the [1,500 K rows for channels 4 and 5](../runs/2026-12-30_rm18_references.tsv). Their temperature ranges remain unverified. These are sensitivity checks. A third product route, H₂O + O, lies outside all three fractions. The simulation intervals above hold the reference fixed and therefore exclude uncertainty in the evaluations.

The [choice of reference](research/XB_Kinetics_Reference_2026-12-30.md#disputed-pre-exponentials) matters even for a single rate. Divide the original TRANSFER estimate for two OH groups by the extrapolated B05 value and the ratio is 0.156. Divide it by the FFCM-1 release value and it becomes 0.820. The observed share among the two products stays at 23/53, or 43.4%, below both reference shares.

#### What does the 200 fs clock tell us?

[Gemini UQ](reviews/REVIEW_UQ_Gemini_RM15-HeH_2026-12-30.md) flagged a limit of the [original isolated collisions](../runs/2026-12-30_rm17.md). A product must start separating within 300 fs of contact. The **200 fs clock** measures whether that product then persists. A slow complex can miss the deadline. A temporary group can outlast the clock and still break up. In channel 7 of that study there was no third body to carry energy away. The residence time measures capture and k∞ supplies a reference scale. The [argon experiment](#how-often-did-oh-make-water) tests stabilization separately.

#### Did coupling change the product split?

**[YA · RM-19 locally registered FAIL](../runs/2026-12-30_rm19.md#registered-decision).** When hydrogen approaches HO₂, a temporary HOOH arrangement can store energy in its O–H bonds. [COUPLED](../runs/2026-12-30_rm19.md#local-law-and-force-checks) lets strain in those bonds help stretch the O–O bond. The energy exchange is reversible. The project identifies this rule as law 11, ruleset `0x434D000B`.

The [protocol](../runs/2026-12-30_rm19_REGISTRATION.md) required all three conditions at 1,500 K. The [interaction](../runs/2026-12-30_rm19_LAW.md) was fixed after the descriptive TRANSFER study and before evaluating COUPLED. Both laws use the same incoming draws. The last row counts a split into two OH groups as one event. An abstraction gives H₂ + O₂.

| [Test at 1,500 K](../runs/2026-12-30_rm19_gate.tsv) | Required | TRANSFER | COUPLED |
| --- | ---: | ---: | ---: |
| Rate estimates within a factor of three of reference | At least 6/7 | 6/7 | 6/7 |
| Split rate divided by reference | At least ⅓ | 0.3722 | 0.4089 |
| Splits per abstraction | At least 2 | 71/71 = 1.0000 | **78/71 = 1.0986** |

Why did both laws clear the first test when the earlier control had five matches? [RM-19 used the in-range Tsang–Hampson evaluation](../runs/2026-12-30_rm19.md#reference-choices) for channels 4 and 5. Both laws give 5/7 with the older extrapolated Baulch values. The change of reference has no effect on the ratio of observed events.

Of [3,300 paired H + HO₂ launches](../runs/2026-12-30_rm19_pairs.tsv), 18 split under both laws, 60 under COUPLED alone and 53 under TRANSFER alone. The net gain of seven hides how often the outcome changed. COUPLED would have needed **142 splits** with 71 abstractions. Keep TRANSFER as the control.

#### What changed when we watched longer?

The [descriptive replay](../runs/2026-12-30_rm19.md#what-happens-after-the-short-deadline) used **TRANSFER alone**. It moved the latest allowed start of separation from 300 fs to **2 ps** after contact, kept the 200 fs hold and tracked water and returning H + HO₂ alongside the original products. Some water outcomes could already qualify during the short window. The change therefore cannot be attributed to extra time alone.

| Fate of the [245 unresolved encounters](../runs/2026-12-30_rm19_fates.tsv) at 1,500 K | Count |
| --- | ---: |
| Two OH groups | 47 |
| H₂ + O₂ | 0 |
| H₂O + O | 165 |
| Return or escape | 24 |
| Still connected at the end | 9 |

Across all starts, 71 early splits plus 47 more gave **118 splits to 71 abstractions**, a ratio of **1.662**. One of the **165 waters** began its hold by 2 ps and finished after it. Requiring confirmation by 2 ps would give 164 and leave one pending. The [individual trajectories](../runs/2026-12-30_rm19_residence.tsv) describe isolated encounters. They cannot predict the water content of a gas or change the COUPLED verdict.

#### How often did OH make water?

**[YB · RM-20 locally registered PASS](https://drive.google.com/file/d/1mUVfHj9EAQT7l7WhA2PZdtwIws-z04FF/view?usp=drivesdk).** Here the incoming OH brings an extra oxygen atom. The target reaction is OH + HO₂ → H₂O + O₂. The five-atom correction, HO2OH_SADDLE, can act on this channel. Channels 1–5 and 7 lack the required atoms, so they retain the TRANSFER trajectories exactly. That identity was part of the test.

| [YB channel 6 at 1,500 K](https://drive.google.com/file/d/1mUVfHj9EAQT7l7WhA2PZdtwIws-z04FF/view?usp=drivesdk) | Retained / launched | Rate / reference | Conditional 95% Wilson interval |
| --- | ---: | ---: | ---: |
| TRANSFER | 73/1,450 | 1.9257 | 1.5388–2.4034 |
| HO2OH_SADDLE | 62/1,450 | 1.6355 | 1.2813–2.0822 |

The original estimate was high. Retaining fewer products brought it closer to the [high-temperature reference](#which-reference-goes-with-each-reaction). **Both point estimates** lie in the required range from 0.5 to 2. Both intervals extend above 2 even with the reference held fixed. The search found a candidate crest above the incoming energy. It did not establish a submerged saddle.

**Could argon carry away enough energy to stabilize HO₂?** A separate H + O₂ experiment added mobile argon atoms. At each of three densities **0/1,024** launches passed all checks for a lasting, isolated and energetically bound product after a collision with Ar. Equal zero counts leave the pressure dependence unresolved. They do not establish a zero rate.

The source is `runs/2026-12-30_rm20.md` and its tables inside [YB-handoff_ChatGPT_2026-12-30b.txt](https://drive.google.com/file/d/1mUVfHj9EAQT7l7WhA2PZdtwIws-z04FF/view?usp=drivesdk), based on [4fb8841](https://github.com/ChapmIndustries/simulation-theory/tree/4fb88418eb35f95c3ad24e1b964102db3a013d3e). YB’s original law number overlaps COUPLED on the current base. [ZA](https://github.com/ChapmIndustries/simulation-theory/blob/e540394/handoff/briefs/BRIEF_ZA_RebaseYB_HO2OH_ChatGPT_2026-12-30c.md) is porting the law under a separate identifier. This report uses the original YB measurements.

#### Classical-only gap

In the [quasi-classical trajectory (QCT) calculation](../runs/2026-12-29_rm15.md#method-and-limits), vibrating bonds have no quantum zero-point energy (ZPE) floor. That changes which vibrations can supply energy to a reaction. Hydrogen also cannot tunnel through a barrier here, so the calculation misses that route to hydrogen transfer. A [comparison of classical and quantum H₂ + OH calculations](https://doi.org/10.1039/a605699g) illustrates why a classical barrier alone cannot set the rate.

At **1,500 K**, the [model-to-reference ratios](#did-better-saddles-improve-the-rates) describe classical motion on the chosen surface. The missing effects give no universal correction factor or guaranteed direction of error. An agreement can hide compensating errors, and a low rate alone cannot identify tunnelling as the cause.

#### Does bulk temperature explain the difference?

**[XB · RM-18 locally registered PASS](../runs/2026-12-30_rm18.md#registered-results).** In [RM-14](#when-does-a-breakup-count), changing how often the bath replaced velocities also changed the average temperature. This time the PEROXIDE force law and the initial positions of 256 hydrogen and 128 oxygen atoms stayed fixed. Two pilot runs and the long-interval reference determined the settings for the shorter intervals. The team froze those schedules before measuring the shorter runs. Each of three seeds contributed one scored history at each interval, with 8,192 fine steps per history.

An HO₂ spell lasts as long as the same three atoms form a complete group, with the same oxygen in the centre, at every step. A missing frame or a change of centre ends it. To treat new groups equally, the [plan](../runs/2026-12-30_rm18_REGISTRATION.md) counted starts at steps 1 through 6,145 and capped each duration at 2,048 steps. Each seed contributed equal weight, even if it produced fewer spells.

| [Interval between resets](../runs/2026-12-30_rm18_cells.tsv) | Mean temperature (K) | Eligible spells | Reached cap | Mean capped duration (steps) |
| ---: | ---: | ---: | ---: | ---: |
| 256 | 2,783.08 | 44 | 33 | 1,598.53 |
| 1,024 | 2,792.52 | 123 | 27 | 931.99 |
| 4,096 | 2,786.05 | 137 | 18 | 754.42 |

The ratio of the short-interval mean duration to the long-interval one was **2.11888** against a minimum of **1.10**. All three paired differences were positive. All three pairs of schedules passed the checks on full and late mean temperatures and on differences between eight time bins. The largest root mean square difference between binned means was 4.34% of the midpoint, below the 10% limit.

The [temperature breakdown](../runs/2026-12-30_rm18.md#sensitivity-and-remaining-confounding) still showed a gap between hydrogen and oxygen of about 41 K with frequent resets and 734 K with rare resets. The runs share one arrangement and a common calibration reference. The longer observed spells establish a schedule effect under these conditions. They leave the mechanism, the lifetime of an isolated molecule and the result on new arrangements open.

#### Can we reconstruct the start?

**[XD · clean-room QCT replay FAIL](../runs/2026-12-30_xd.md#registered-comparison).** The [original code replay](#checking-the-chemistry-follow-ups) and an independent reconstruction answer different questions. Reusing the original sampler reproduced the published rows. Building a sampler from the written distributions leaves choices about which random draws each launch key receives.

| Check | Finding | What it establishes |
| --- | --- | --- |
| Decode the published clocks | Recovered the status and product bits on 46,470 of 46,470 primary rows | The labels agree internally with the recorded times. |
| Recreate the offset and incident energy | Each matched on 0 of 450 preselected keys and 0 of six extra examples selected by outcome | The launches already differ. |
| Compare the integer starts | Zero comparisons possible | RM-15 supplies neither the initial coordinates and momenta nor a start digest. A row hash cannot stand in for one. |
| Compare both terminal fields | [380/450 primary, 0/6 extra](../runs/2026-12-30_xd_summary.tsv) | Of 380 matches, 378 had no counted outcome. The other two recorded temporary capture on one shared draw. No separated-product success matched. |

XD had different launches, so that run could not isolate a disagreement in the dynamics. Its integrator also used the public force calculations. The [proposed corrections](../runs/2026-12-30_xd.md#proposed-rm-15-errata-and-gaps) identify the information needed for a fair comparison.

#### What if both programs start together?

**[YC · matched-start QCT PASS](../runs/2026-12-30_yc.md#outcome-comparison).** YC replaced only the input draw to the independent integrator. In the original 450 cases plus six deliberately chosen successes, **456/456** terminal statuses and complete valid product masks agreed. Each mask records which products passed the observation rules. The extra cases check that the code recognizes positive outcomes. They cannot estimate a rate.

| [What the programs agreed on](../runs/2026-12-30_yc_summary.tsv) | Matches | Interpretation |
| --- | ---: | --- |
| Status and full product mask | 456/456 | The same products qualified and both programs gave the same reason for stopping. |
| [Integer state at the independent program’s stopping tick](../runs/2026-12-30_yc_native.tsv) | 456/456 | The compiled program reached the same state when asked to stop there. |
| [All 19 original fields](../runs/2026-12-30_yc_detail.tsv) | 37/456 | The two observers can report different histories for the same outcome. |

The [differences](../runs/2026-12-30_yc.md#why-the-full-rows-differ) were confined to `ticks`, the energy change `dE`, the candidate mask `seen` and the reuse flag `common`. The programs check escape at different times and handle a second pending clock differently. One marks a possible product before checking for a remaining bond between fragments. Reuse records how the program saved work. These distinctions leave the verdict on XD’s original sampler and the RM-15 rate decision intact.

**How to check a new launch.** For RM-15, the [launcher](../experiments/reactive_md_rm15.py) now accepts `--start-digest` to append a SHA-256 fingerprint of the ordered integer frame before integration. Use `--starts-only` to export the actual frames and fingerprints without advancing the atoms. Compare by law, case, temperature and index. Record the digest at launch and preserve the frame or the exact sampler.

YC published [46,470 digests](../runs/2026-12-30_yc_digests.b64) for regenerated primary starts, with a [key and group summary](../runs/2026-12-30_yc_starts.tsv). A digest can check a frame but cannot reconstruct it. These retrospective fingerprints cannot prove which starting state the historical run used. The [matched replay](../runs/2026-12-30_yc.md#replay-design) shares the force calculation and checks states at selected times. Independent force validation and agreement at every intermediate step remain open.

## 11. What is still open in the design

- Can independent reviewers confirm that the software follows the written rules, fixes the schedule in time and checks where the quantum data came from?
- Can the [regional checker](../runs/2026-12-26_coupled_local_replay.md#work-at-the-crossover) authenticate inputs cheaply? How much would [sampling the walk](../runs/2026-12-26_rphase_ledger.md#bytes-and-work) cost if the checker had to request states across a network?
- Which local checks should reject an imported state before replay? [BB](../runs/2026-12-26_walk_waves_cleanroom.md) reproduced the v0.2 histories and [CB](#can-a-second-program-reproduce-the-light) reproduced the v0.3 light histories. The [earlier proposals](contracts/ERRATA_RationalPhaseWalk_v0.1-v0.2.md) and [v0.3 proposals](contracts/ERRATA_RationalPhaseWalk_v0.3.md) are separate from the frozen laws.
- Could measurements ever choose the next state safely if a supplier can hide unwanted results?
- How much work can a graphics card save when a camera moves or rewinds in a three-dimensional world?
- Can we extend the fluid and field models to three dimensions and add gravity while keeping an accurate account of matter and energy?

Appendix D records the project decisions and research priorities behind these questions.

The [roadmap](ROADMAP.md#upcoming-checks) separates outstanding work from [completed checks](ROADMAP.md#finished-results).

## Glossary

- **Account / wallet:** an entry in the ledger with an address and a balance. Here, each lattice cell is one.
- **Contract:** a rule the ledger runs automatically. Here, a law of physics.
- **Merkle root:** one short hash that fingerprints a whole data set; changing any cell changes it, and you can prove one cell's value with a short path of hashes.
- **Light cone:** the set of places a signal could have reached by a given time.
- **Lattice gas / lattice Boltzmann:** fluid simulations in which particles (or averaged particle counts) hop between grid cells (Frisch et al. 1986, d’Humières et al. 2002).
- **Fraud proof / bisection:** when two parties disagree on a long computation, they narrow the disagreement down step by step until one tiny step can be checked directly (Canetti et al. 2011, Teutsch and Reitwießner 2017, Arbitrum n.d.).
- **Viscosity:** how strongly a fluid resists shearing, its "stickiness". In a lattice gas it comes out of the collision rules and can be predicted and measured (Wolfram 1986, Kadanoff et al. 1989).
- **Mode coupling / long-time tail:** in a fluid, a disturbance does not die away at once; slow, large-scale motions keep a memory of it. Mode-coupling theory predicts the size of that memory. Our registered tests found less of it than the formula predicts.
- **Propagator:** how one slow motion of the fluid fades with time. An ingredient of the mode-coupling formula, which we first took from theory and then measured.
- **Registered (preregistered) test:** the prediction and the rule for judging it are committed to the repository before the data exist, so the result cannot be tuned afterwards. A registered failure is a prediction that lost such a test.
- **Local registration.** A plan written and hashed before the reported calculation. An external timestamp would give other people evidence of when it existed.
- **Evanescent length.** The distance over which the amplitude of a fading wave falls to 1/e of its starting value, about 37%.
- **Backreaction.** The walker changes a field that can influence it later. [Test 3](#combined-test-3-can-the-walker-change-its-own-odds) lets it do this. In tests 1 and 2 the field receives no current from the walker.
- **Support.** In [v0.3](../runs/2026-12-25_closed_system.md#energy-and-recoil) the fixed steering apparatus and medium take a push without moving. The support impulse records the push.
- **Tag and grain.** In [v0.4](../runs/2026-12-26_recoiling_walker.md#where-the-momentum-went) the tag turns a packet and takes its recoil. Grains are neutral bodies that take up impulse and work where the field exchanges them.
- **Signed shadow energy.** The local field and carrier term `u` combines values from different points in a tick and can be negative. The [staggered invariant](contracts/CONTRACT_CoupledBlock_v0.4.md#4-energy-proof) includes the bodies’ kinetic and internal energy. In v0.4 the grains handle the local bookkeeping for the part of the v0.3 support impulse left after the tag takes its kick.
- **Ion recoil.** The positive charges move in response to the electric field. Heavier ions move less for the same push.
- **Ion-acoustic mode.** A slow compression wave in which the two densities rise and fall together. In [WB](#what-changes-when-ions-can-move) electron pressure supplies the restoring force.
- **Period and frequency.** A period is the time for one cycle. Frequency counts cycles per unit time. Doubling the frequency halves the period.
- **Standing wave.** A pattern that oscillates in place. Timing it tells us how fast it repeats. Following a travelling pulse would tell us how fast a signal moves.
- **Longitudinal and transverse.** In a longitudinal wave the electric field points along the direction in which the pattern varies. In a transverse wave it points across that direction.
- **Plasma cutoff.** In the cold, unmagnetized example, light driven below this frequency fades exponentially with distance. The fluid and [XB-5 walk](../runs/2026-12-26_walk_light5.md) tests use different rules.
- **Spot audit / duplicate:** two ways to check a worker: recompute a few of its cells picked at random, or have a second worker redo the whole region (compare Sarmenta 2001 and Anderson 2020).
- **Bond:** a deposit a worker or data source puts up and loses if caught cheating. Here always test tokens, never real money.
- **Optimistic rollup:** a blockchain technique that accepts results provisionally and allows time to challenge them (Ethereum.org 2026, Arbitrum n.d.). Our challenge window serves a similar purpose.
- **One-time (hash) signature:** a signature built only from hashes, where each key may sign once. Simple and checkable by anyone, but large, which is why it dominates the measured costs.
- **Region, tick, halo.** A region is a block of cells given to one worker. A tick is one step of time. The halo is the border of neighbouring inputs needed for an update. Allow one cell for the gas, two for drift, the original plasma, [two-way chains](../runs/2026-12-26_coupled_local_replay.md) or mobile ions and [four for the magnetized fluid](contracts/CONTRACT_LatticeEM_v0.4.md#3-crossings-circuits-and-locality). The [one-way walker](../runs/2026-12-25_coupled_cone.md#why-the-two-laws-fit-in-one-cone) needs prepared links and instructions, but no extra field layer.
- **Total variation distance:** a number from 0 to 1 saying how different two lists of probabilities are; 0 means identical.
- **Navier-Stokes equations:** the standard equations of fluid flow. At low speeds and large scales, averages over a suitable lattice gas can recover their form, with known limitations (Frisch et al. 1986, Wolfram 1986).
- **Galilean invariance:** the rule that physics looks the same from a steadily moving viewpoint. Simple lattice gases can break this symmetry (Wolfram 1986).
- **Reynolds number:** a number saying how turbulent a flow can become; high values need large grids.
- **Boltzmann theory:** the textbook way to compute a gas's properties by assuming that colliding particles are uncorrelated (Wolfram 1986). Against 0.665, the first test gave 0.692 (4.0% high), a longer wave gave 0.7024 (about 5.6% high) and the long-wave plateau was near 0.704 (5.9% high) (Appendix F, question 2).
- **Green-Kubo method:** measuring stickiness from the way random stress fluctuations fade in a gas at rest.
- **Wavelength / wavenumber (k):** the size of a ripple; wavenumber is 2π divided by wavelength, so small k means a long ripple.
- **Staggered momenta:** three extra totals conserved by this particular grid and collision rule, which alternate in sign from row to row (Zanetti 1989). An artifact of the lattice.
- **Two-point / four-point correlation:** how the values of a quantity at two (or four) places or times vary together.
- **CI (continuous integration):** tests that run automatically on every change to the code.
- **Floating point:** a way to store numbers with limited precision, so some values need rounding.
- **Bit for bit:** every binary digit matches.
- **Hash:** a fingerprint of data made here with a cryptographic function such as BLAKE2b.
- **Merkle tree:** a tree of paired fingerprints that lets you check one part against the whole.
- **Tie bit:** the binary digit that chooses between two allowed collision outcomes.
- **Vectorised CPU code:** instructions that apply an operation to batches of values on the computer's main processor.
- **Autocorrelation:** how closely a quantity tracks itself over time.
- **Cross-correlation:** how closely two different quantities track each other, possibly with a time delay.
- **Synthetic credits:** make-believe money used to compare costs in the economic simulator.
- **QPU (quantum processing unit):** the device that runs a quantum circuit.
- **Golden vectors:** stored inputs with their known correct outputs, used to check that every implementation agrees.
- **Fixed-point numbers:** fractions stored as whole numbers with an agreed scale, so every machine rounds identically.
- **Proof of authority:** a chain in which one trusted machine assembles the blocks. Our starting arrangement.
- **Cartel:** workers that secretly cooperate, so that one checking another proves nothing.
- **Eclipse attack:** feeding a worker false data from every source it listens to.
- **EVM / gas:** Ethereum's built-in computer and its price per operation; far too expensive to run physics on directly.
- **Loopback:** a network connection from a computer to itself; a test over loopback involves only one machine.
- **Postselection:** keeping only the measurement results that satisfy a condition (here, total charge zero) and reporting how many were discarded.
- **Schwinger model / Trotter step:** a small model of charged particles and their electric field on a line; a Trotter step is one tick of its evolution, built from a few quantum gates (Martinez et al. 2016).
- **Qubit / quantum cellular automaton:** a quantum bit; a lattice of qubits updated by local quantum gates (Bisio et al. 2015).
- **Selection rule (quantum block):** the procedure that chooses the next state of a small quantum region. In the current beacon-schedule design, the accepted measurement supplies evidence for a step but does not select its outcome. See Appendix C for the earlier rules.
- **Abort-and-retry:** an attack in which a producer records a FAIL that leaves the quantum state unchanged and draws again. Measured to raise a 0.2225 outcome to 0.9385 with ten retries. Later designs blocked this retry by advancing to the same state whether the supplier reported measurements or cancelled (Appendix C).
- **Settlement court:** the accounting module for deposits, rewards and fines. Withdrawn after five faults; repaired draft passes 48 tests and catches 34 of 36 planted bugs but is not yet in the running system. See Appendix B.

## Sources

References 1–37 and 41–44 cover the work discussed in Sections 9.1 and 9.2. Entries 38–40 identify the project runs and code behind the comparisons. The two Farrell papers cover vacuum preparation (2024a) and hadron dynamics (2024b). An undated page is marked “n.d.” Entries 1–40 retain the 24 December 2026 source check. Entries 41–42 were checked on 25 December. Entries 43–44 were checked on 26 December against the course notes and the authors’ paper. Entries 45–46 were checked against the preprints on 27 December 2026. Section 9.1 explains their relevance to the radiation question.

| No. | Author | Year | Title | Venue or record | DOI or link |
| ---: | --- | --- | --- | --- | --- |
| 1 | D. P. Anderson | 2020 | BOINC: A Platform for Volunteer Computing | Journal of Grid Computing 18, 99–122 | [PDF](https://boinc.berkeley.edu/boinc_a_platform_for_volunteer_computing.pdf) · DOI 10.1007/s10723-019-09497-9 |
| 2 | L. F. G. Sarmenta | 2001 | Sabotage-Tolerance Mechanisms for Volunteer Computing Systems | IEEE/ACM CCGrid, 337–346 | [PDF](https://groups.csail.mit.edu/cag/bayanihan/papers/ccgrid01/ccgrid01.pdf) · DOI 10.1109/CCGRID.2001.923211 |
| 3 | P. Golle and I. Mironov | 2001 | Uncheatable Distributed Computations | CT-RSA, LNCS 2020, 425–440 | [PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/04/dist.pdf) · DOI 10.1007/3-540-45353-9_31 |
| 4 | R. Canetti, B. Riva and G. N. Rothblum | 2011 | Refereed Delegation of Computation | Manuscript, 17 February, Protocol II | [PDF](https://guyrothblum.wordpress.com/wp-content/uploads/2017/08/crr11.pdf) |
| 5 | J. Teutsch and C. Reitwießner | 2017 | A scalable verification solution for blockchains | TrueBit manuscript, 16 November. Posted as arXiv:1908.04756v1 in 2019 | [arXiv, v1](https://arxiv.org/abs/1908.04756) |
| 6 | S. King | 2013 | Primecoin: Cryptocurrency with Prime Number Proof-of-Work | Primecoin white paper, 7 July | [PDF](https://primecoin.io/primecoin-paper.pdf) |
| 7 | M. Fitzi, A. Kiayias, G. Panagiotakos and A. Russell | 2022 | Ofelimos: Combinatorial Optimization via Proof-of-Useful-Work – A Provably Secure Blockchain Protocol | CRYPTO, LNCS 13508, 339–369 | [Preprint](https://www.pure.ed.ac.uk/ws/portalfiles/portal/443828958/FitziEtalCRYPTO2022OfelimosCombinatorialOptimization.pdf) · DOI 10.1007/978-3-031-15979-4_12 |
| 8 | I. Komargodski and O. Weinstein | 2025 | Proofs of Useful Work from Arbitrary Matrix Multiplication | arXiv:2504.09971v4 | [arXiv, v4](https://arxiv.org/abs/2504.09971) |
| 9 | K. Zuse | 1969 | Rechnender Raum (Calculating Space) | Vieweg, Schriften zur Datenverarbeitung 1. English translation, MIT Project MAC, 1970 | [PDF](https://people.duke.edu/~ng46/meteorites/nc-meteorites/zuse-rechnenderraum.pdf) |
| 10 | E. Fredkin | 1990 | Digital mechanics: An informational process based on reversible universal cellular automata | Physica D: Nonlinear Phenomena 45, 254–270 | [Record](https://scispace.com/papers/digital-mechanics-an-informational-process-based-on-3txzvkqnlf) · DOI 10.1016/0167-2789(90)90186-S |
| 11 | G. ’t Hooft | 2016 | The Cellular Automaton Interpretation of Quantum Mechanics | Springer, Fundamental Theories of Physics 185 | [arXiv](https://arxiv.org/abs/1405.1548) · DOI 10.1007/978-3-319-41285-6 |
| 12 | S. Wolfram | 2020 | A Class of Models with the Potential to Represent Fundamental Physics | Complex Systems 29, 107–536 | [arXiv](https://arxiv.org/abs/2004.08210) · DOI 10.25088/ComplexSystems.29.2.107 |
| 13 | J. Hardy, Y. Pomeau and O. de Pazzis | 1973 | Time evolution of a two-dimensional model system. I. Invariant states and time correlation functions | Journal of Mathematical Physics 14, 1746–1759 | [Record](https://scispace.com/papers/time-evolution-of-a-two-dimensional-model-system-i-invariant-iesjlmff8p) · DOI 10.1063/1.1666248 |
| 14 | N. Margolus, T. Toffoli and G. Vichniac | 1985 | Cellular Automata Supercomputers for Fluid Dynamics Modeling | MIT Laboratory for Computer Science, Technical Memo MIT/LCS/TM-296 | [Source](https://dspace.mit.edu/entities/publication/243ad822-8a16-416f-9dc8-88a1397172c2) |
| 15 | U. Frisch, B. Hasslacher and Y. Pomeau | 1986 | Lattice-Gas Automata for the Navier-Stokes Equation | Physical Review Letters 56, 1505–1508 | [Record](https://openalex.org/W2014786311) · DOI 10.1103/PhysRevLett.56.1505 |
| 16 | S. Wolfram | 1986 | Cellular Automaton Fluids 1: Basic Theory | Journal of Statistical Physics 45, 471–526 | [Record](https://openalex.org/W2151177494) · DOI 10.1007/BF01021083 |
| 17 | G. Zanetti | 1989 | Hydrodynamics of lattice-gas automata | Physical Review A 40, 1539–1548 | [Record](https://pubmed.ncbi.nlm.nih.gov/9902290/) · DOI 10.1103/PhysRevA.40.1539 |
| 18 | L. P. Kadanoff, G. R. McNamara and G. Zanetti | 1989 | From automata to fluid flow: Comparisons of simulation and theory | Physical Review A 40, 4527–4541 | [Record](https://openalex.org/W2070465413) · DOI 10.1103/PhysRevA.40.4527 |
| 19 | D. d’Humières, I. Ginzburg, M. Krafczyk, P. Lallemand and L.-S. Luo | 2002 | Multiple-relaxation-time lattice Boltzmann models in three dimensions | Philosophical Transactions of the Royal Society A 360, 437–451 | [Record](https://openalex.org/W2095283463) · DOI 10.1098/rsta.2001.0955 · [NASA report](https://ntrs.nasa.gov/citations/20020075050) |
| 20 | K. S. Yee | 1966 | Numerical solution of initial boundary value problems involving Maxwell’s equations in isotropic media | IEEE Transactions on Antennas and Propagation 14, 302–307 | [Record](https://scispace.com/papers/numerical-solution-of-initial-boundary-value-problems-1kka1ovapd) · DOI 10.1109/TAP.1966.1138693 |
| 21 | S. Dürr et al. | 2008 | Ab Initio Determination of Light Hadron Masses | Science 322, 1224–1227 | [arXiv](https://arxiv.org/abs/0906.3599) · DOI 10.1126/science.1163233 |
| 22 | J. Kempe | 2003 | Quantum random walks: An introductory overview | Contemporary Physics 44, 307–327 | [arXiv](https://arxiv.org/abs/quant-ph/0303081) · DOI 10.1080/00107151031000110776 |
| 23 | A. Bisio, G. M. D’Ariano and A. Tosini | 2015 | Quantum field as a quantum cellular automaton: The Dirac free evolution in one dimension | Annals of Physics 354, 244–264 | [arXiv](https://arxiv.org/abs/1212.2839) · DOI 10.1016/j.aop.2014.12.016 |
| 24 | E. A. Martinez et al. | 2016 | Real-time dynamics of lattice gauge theories with a few-qubit quantum computer | Nature 534, 516–519 | [arXiv](https://arxiv.org/abs/1605.04570) · DOI 10.1038/nature18318 |
| 25 | R. C. Farrell, M. Illa, A. N. Ciavarella and M. J. Savage | 2024a | Scalable Circuits for Preparing Ground States on Digital Quantum Computers: The Schwinger Model Vacuum on 100 Qubits | PRX Quantum 5, 020315 | [arXiv, v3](https://arxiv.org/abs/2308.04481) · DOI 10.1103/PRXQuantum.5.020315 |
| 26 | R. C. Farrell, M. Illa, A. N. Ciavarella and M. J. Savage | 2024b | Quantum simulations of hadron dynamics in the Schwinger model using 112 qubits | Physical Review D 109, 114510 | [arXiv, v2](https://arxiv.org/abs/2401.08044) · DOI 10.1103/PhysRevD.109.114510 |
| 27 | Ethereum.org contributors | 2026 | Optimistic Rollups | Ethereum developer documentation, updated 23 November | [Source](https://ethereum.org/developers/docs/scaling/optimistic-rollups/) |
| 28 | Arbitrum | n.d. | Overview of BoLD · How BoLD bisection works | Arbitrum documentation | [Bisection](https://docs.arbitrum.io/how-arbitrum-works/bold/how-bold-bisection-works) · [Overview](https://docs.arbitrum.io/how-arbitrum-works/bold/gentle-introduction) |
| 29 | RISC Zero | n.d. | zkVM Overview | RISC Zero Developer Docs | [Source](https://dev.risczero.com/api/zkvm/) |
| 30 | Y. Romailler | 2023 | `quicknet` is live on the League of Entropy mainnet | drand blog, 16 October | [Quicknet](https://docs.drand.love/blog/2023/10/16/quicknet-is-live/) · [Beacon](https://drand.love/) |
| 31 | F. Hoffmann | 2022 | Challenges of Proof-of-Useful-Work (PoUW) | arXiv:2209.03865 | [arXiv](https://arxiv.org/abs/2209.03865) |
| 32 | A. Merlina, T. Garrett and R. Vitenberg | 2024 | On Replacing Cryptopuzzles with Useful Computation in Blockchain Proof-of-Work Protocols | arXiv:2404.15735v4 | [arXiv, v4](https://arxiv.org/abs/2404.15735) |
| 33 | Gridcoin | n.d. | Gridcoin Whitepaper | Gridcoin project, draft | [PDF](https://gridcoin.us/assets/docs/whitepaper.pdf) |
| 34 | F. Hoffmann and U. Kebschull | 2023 | HEPchain: Novel Proof-of-Useful-Work blockchain consensus for High Energy Physics | arXiv:2304.13507 | [arXiv](https://arxiv.org/abs/2304.13507) |
| 35 | M. H. Amin et al. | 2025 | Blockchain with proof of quantum work | arXiv:2503.14462v1 | [arXiv, v1](https://arxiv.org/abs/2503.14462) |
| 36 | Lattice | n.d. | MUD: Framework for onchain applications | MUD project site | [Source](https://mud.dev/) |
| 37 | Dark Forest Team | 2020 | Announcing Dark Forest | Dark Forest Blog, 2 August | [Source](https://blog.zkga.me/announcing-darkforest) |
| 38 | Ledger Universe | 2026a | Audit cost at the production region size: FHP-I, k = 64, d = 10% | Run note, 13 December | [Run note](../runs/2026-12-13_pos_audit_region.md) |
| 39 | Ledger Universe | 2026b | schwinger-n4-v1 on IBM hardware | Kingston run note, 23 December | [Run note](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) |
| 40 | Ledger Universe | 2026c | Proof of Simulation: commit, post-commit challenge, spot audits, duplicates, bisection | Source code at `25c2931` | [Uniform checks](../src/simtheory/pos.py) · [Active cells](../src/simtheory/pos_predict.py) |
| 41 | J. Villasenor and O. Buneman | 1992 | Rigorous charge conservation for local electromagnetic field solvers | Computer Physics Communications 69, 306–316 | [Publisher](https://www.sciencedirect.com/science/article/abs/pii/001046559290169Y) · DOI 10.1016/0010-4655(92)90169-Y |
| 42 | İ. Yalçınkaya and Z. Gedik | 2015 | Two-dimensional quantum walk under artificial magnetic field | Physical Review A 92, 042324 | DOI 10.1103/PhysRevA.92.042324 · [Preprint](https://arxiv.org/abs/1508.03083) |
| 43 | I. Hutchinson | 2003 | Electromagnetic Waves in Plasmas | MIT OpenCourseWare, 22.611J, Introduction to Plasma Physics I, chapter 5, §§5.2.1–5.2.2 | [Lecture notes](https://ocw.mit.edu/courses/22-611j-introduction-to-plasma-physics-i-fall-2003/75c75c5df51f8fba1b2a903fde937ddc_chap5.pdf) |
| 44 | P. Arnault and F. Debbasch | 2016 | Quantum walks and discrete gauge theories | Physical Review A 93, 052301 | [arXiv:1508.00038](https://arxiv.org/abs/1508.00038) · DOI 10.1103/PhysRevA.93.052301 |
| 45 | Hadi Z. Olyaei | 2025 | Causal Finite-Tick Dynamics as a Resolution of the Classical Radiation Reaction Problem | Preprint, v2 | [arXiv:2509.19010](https://arxiv.org/abs/2509.19010) |
| 46 | Xiaoguang Chen | 2022 | Spatial distribution of electric field of equal probability quantum walks based on three-level quantum system | Preprint | [arXiv:2203.06346](https://arxiv.org/abs/2203.06346) |

### Additional sources for methods, hardware and costs

| No. | Author | Year | Title | Venue or record | DOI or link |
| ---: | --- | --- | --- | --- | --- |
| S1 | O. Hahn and T. Abel | 2011 | Multi-scale initial conditions for cosmological simulations | Monthly Notices of the Royal Astronomical Society 415, 2101–2121 | [arXiv](https://arxiv.org/abs/1103.6031) · DOI 10.1111/j.1365-2966.2011.18820.x |
| S2 | D. Levesque and L. Verlet | 1993 | Molecular dynamics and time reversibility | Journal of Statistical Physics 72, 519–537 | [Record](https://scispace.com/papers/molecular-dynamics-and-time-reversibility-25q88i9j0p) · DOI 10.1007/BF01048022 |
| S3 | W. Myrvold, M. Genovese and A. Shimony | 2024 | Bell’s Theorem | Stanford Encyclopedia of Philosophy, Spring 2024 edition | [Source](https://plato.stanford.edu/archives/spr2024/entries/bell-theorem/) |
| S4 | A. A. Abdo et al. | 2009 | A limit on the variation of the speed of light arising from quantum gravity effects | Nature 462, 331–334 | [Record](https://openalex.org/W1986842102) · DOI 10.1038/nature08574 · [Preprint](https://arxiv.org/abs/0908.1832) |
| S5 | TechSpot | 2025 | Nvidia GeForce RTX 5070 | GPU specifications, 2025 model | [Source](https://www.techspot.com/specs/gpu/305060-nvidia-geforce-rtx-5070.html) |
| S6 | IBM Quantum | 2026 | Plans overview | IBM Quantum Platform documentation, Open Plan | [Source](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview) |
| S7 | Amazon Web Services | n.d. | Amazon Braket pricing | AWS pricing, quantum processors | [Source](https://aws.amazon.com/braket/pricing/) |
| S8 | N. Avan-Nomayo | 2025 | Ethereum raises block gas limit to 60M as ecosystem throughput hits new records ahead of Fusaka upgrade | The Block, 27 November | [Source](https://www.theblock.co/post/380687/ethereum-block-gas-limit-fusaka) |
| S9 | W. Tang | 2019 | EIP-2200: Structured Definitions for Net Gas Metering | Ethereum Improvement Proposals | [Source](https://eips.ethereum.org/EIPS/eip-2200) |
| S10 | V. Buterin and M. Swende | 2020 | EIP-2929: Gas cost increases for state access opcodes | Ethereum Improvement Proposals | [Source](https://eips.ethereum.org/EIPS/eip-2929) |
| S11 | A. Fenton | 2025 | Ethereum in 2026: Glamsterdam and Hegota forks, L1 scaling and more | Cointelegraph Magazine, 25 December | [Source](https://cointelegraph.com/news/ethereum-2026-glamsterdam-hegota-fork-scaling) |

---

## Appendix A: the fluid measurements in detail

Section 4.1 summarises the current results in plain language; Appendix E, section 4.1, keeps the detailed measurement table. This is the full account, for readers who know the field: first the measurements, then the three stress-tail tests in the order they were run. Our collision rule follows the six-direction lattice gas (Frisch et al. 1986).

**Measured (preregistered; density 1/4):** [c_s = 0.7078 ± 0.0013](../runs/2026-12-12_fhp_sound_prereg.md) (direction spread 0.25%) and [ν = 0.692 ± 0.011](../runs/2026-12-12_fhp_viscosity_prereg.md) against the Boltzmann-level 0.665, both inside the contract's tolerances. The viscosity excess was then chased through six further registered tests, two of which failed:
- *It is not mainly a long-time tail.* Two-dimensional fluids are expected to show a viscosity that grows logarithmically with wavelength in mode-coupling theory. A lattice gas experiment observed this trend (Kadanoff et al. 1989). [We predicted the growth rate](../runs/2026-12-12_fhp_green_kubo.md) from an equilibrium Green-Kubo measurement and tested it on fresh shear waves: 0.0072 ± 0.0025 predicted, 0.0123 ± 0.0037 measured, a registered failure. The Green-Kubo sum reaches about 0.700 within 64 ticks and is flat to 512 ticks, so most of the excess is short-time correlation beyond Boltzmann theory. Doubling the wavelength again (L = 1024) changed the viscosity by +0.0004 ± 0.0032: it levels off near 0.704, 5.9% above Boltzmann. A tail below about 0.005 per e-fold (an e-fold is a stretch of wavelength by a factor e ≈ 2.718) is not excluded; our own estimate including the staggered modes is 0.0021. **The slow part, measured directly.** A finite periodic box has no 1/t tail but a discrete set of slow modes, and mode-coupling theory predicts their contribution to the stress correlation with no free parameter. Present state: the slow correlation is **demonstrated** (1.14 ± 0.24 of the predicted size in a 128 × 128 box, nine standard errors from zero). Its predicted dependence on box size is a **registered failure**: on fresh seeds with a window fixed in advance, the difference between boxes came out at 0.71 ± 0.29 and 0.57 ± 0.38 of the prediction, and at 0.64 ± 0.27 and 0.51 ± 0.36 (together p = 0.003) when the prediction was rebuilt from two-point propagators measured in the simulation instead of Boltzmann ones. The registered conclusion, in the wording fixed before the result: the discrepancy persists after replacing the Boltzmann two-point propagators with measured ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at these lags and box sizes. In plain terms the box dependence is between about half and two thirds of the predicted one, with wide intervals. The result does not say which part of the approximation fails: neglected connected four-point correlations, limits of projecting the stress onto pairs of slow modes, higher-order terms and dynamical corrections to the couplings all remain possible. Limits: two box differences that share the small box, intervals wide enough that 0.9 is only just excluded, one lattice gas at one density, and the measured-input test reused the re-test's stress data. No parameter was fitted to the target data. The three registered tests behind this, including the explanation we proposed and then had to withdraw, are told in order below. We have no theory for the 5.9% itself, nor for the transient.
- *Half of the wavelength dependence is plain kinetic theory.* The linearised Boltzmann operator gives a k² correction, computed exactly with no simulation. It also predicts that viscosity at finite wavelength depends on the wave's direction relative to the lattice. Registered and confirmed: +0.040 ± 0.005 measured, +0.0375 predicted at k near 0.1. Any quoted lattice viscosity therefore states its wavelength and direction.
- *A second method agrees.* An earlier lattice gas study examined the parabolic profile of channel flow (Kadanoff et al. 1989). We drove gas down a channel between bounce-back walls and estimated viscosity from the curvature of the steady velocity profile. Our [channel result](../runs/2026-12-12_fhp_poiseuille.md) agrees with the shear-wave value at the same wavenumber: +0.008 ± 0.014 at 64 rows; at 128 rows the first batch sat +0.017 ± 0.015 high (a registered failure) and a registered re-run with 16 fresh seeds gave −0.001 ± 0.010 (0.698 against 0.699). The first result is kept as failed; chance is supported, not proven. Momentum is deliberately not conserved here, and the integer book still balances exactly: momentum = initial + 2 × (forcing events) − (impulse given to the walls).
- *The lattice's hidden conserved quantities behave as predicted (pull request 36).* The hexagonal lattice with these collision rules keeps three extra totals, the staggered momenta, that no real fluid has (Zanetti 1989, Kadanoff et al. 1989). A gas started with one of them non-zero must carry a steady shear stress; we derived its size with no adjustable number, registered it, and [all nine registered cases](../runs/2026-12-12_fhp_staggered.md) (three axes, three strengths) came out within 2% of the prediction; pooled after the run, which is an analysis we did not register, the largest strength gives 1.0001 ± 0.0004. These modes diffuse nine times faster across their axis than along it (9.05 predicted, 9.00 ± 0.14 measured). They are an artifact a careful user must know about, so a genesis block should state its staggered momenta next to mass and momentum. They are conserved exactly only in a periodic box with an even number of cells per side and no obstacles or forcing (the gas tests used the original and experimental tie choices, before [ruleset 2 went to EM](SPEC_CORE_LEDGER.md#9-open-points)); with walls, obstacles or a body force they are not conserved, and the block should then state them as initial values only. The fast C physics kernel used for these long runs draws its tie bits differently from the ledger; a registered comparison against the ledger's own hash came out different at two standard errors, and a registered replication with five times the data found no difference (pooled −0.0001 ± 0.0023).

**The stress-tail tests in order.** We then looked for the slow part directly (pull request 38; `runs/2026-12-12_fhp_tail_box.md`): 36 billion ticks in two small periodic boxes with a new bit-packed kernel, against a prediction with no free parameter for a finite box (a box has no 1/t tail but a discrete set of slow modes). Registered result, mixed: in the 128 × 128 box the slow correlation is there at 1.14 ± 0.24 of the predicted size, nine standard errors from zero, the first detection after a series of bounds compatible with zero; but the primary test, the difference between the 128 and 64 boxes, came out at 0.61 ± 0.31 of the prediction, which excludes both zero and one. By the registered rule that is "neither seen nor ruled out". Looked at afterwards (not registered), the shortfall seemed to sit at lags 32 to 63, where a local transient we cannot predict is many times larger than the box difference. A window chosen after seeing the data proves nothing, so we registered a re-test on fresh seeds with the window fixed at lags 64 to 256 and a third box of 192 × 192 (pull request 45, in review; registration reviewed by Grok and ChatGPT and amended twice before any data was read; 16,700 seeds, 67 billion ticks). **It failed cleanly:** the difference between the 128 and 64 boxes is 0.71 ± 0.29 of the prediction and between the 192 and 64 boxes 0.57 ± 0.38, with both registered diagnostics passing. The explanation by the transient is therefore withdrawn. One obvious escape remained: the prediction used Boltzmann-theory propagators for the slow modes, and those might simply be wrong. A third registered test (pull request 53, in review; analysis committed, reviewed by both outside reviewers and amended before the new inputs were looked at) showed that replacing them with measured propagators does not resolve the discrepancy. It used fresh measurements of the theory's inputs and the stress data of the re-test, so it is not a third independent measurement of the stress correlation. The static couplings of the theory turn out to be exact, because the equilibrium state is a product over channels (measured: ordinary coupling 1.014 ± 0.020 and staggered coupling 1.011 ± 0.026 times their exact values). The propagators of every slow mode were then measured in 160 fresh runs and put into the prediction in place of the Boltzmann ones; that makes the prediction 6% larger, and against it the same data give 0.64 ± 0.27 and 0.51 ± 0.36, which together reject the prediction at p = 0.003. No parameter was fitted to the target data in any of the three tests. The registered conclusion, in the wording fixed before the result: the discrepancy persists after replacing the Boltzmann two-point propagators with measured ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at these lags and box sizes. In plain terms the slow stress correlation exists, and its box dependence is between about half and two thirds of the predicted one, with wide intervals. The result does not say which part of the approximation fails: neglected connected four-point correlations, limits of projecting the stress onto pairs of slow modes, higher-order terms and dynamical corrections to the couplings all remain possible. The next proposed registered test examines the first two; it is not guaranteed to identify the mechanism. The limits are plain: two box differences that share the small box, intervals wide enough that 0.9 is only just excluded, one lattice gas at one density.

## Appendix B: the Proof of Simulation experiments in the order they were run

Section 6.2 gives the present answers. Read the figures below by experiment. A one-time hash signature signs one message per key using fingerprints. Loopback means that programs on the same computer talk through its network interface. In the network test, predicted catch rates fell within the measured 95% intervals.

- **Network and incentive runs.** Both used 32 × 32 boxes, 256-cell regions, 16 checks and 25% duplication. The network run varied collusion (28% to 4.5% caught per tick, 400 trials per row). The incentive run varied copying (29% to 6%, 1,600 trials per row). In the formula below, P_spot is the chance that spot checks detect the error and d is the fraction duplicated.
- **Credit comparisons.** The incentive, signed-source and sparse prediction tests used a 6,000-credit reward per 256-cell region. The sparse test used a 64 × 64 box. Its 349-credit advantage is relative to honest work. The 7,500 and 9,045 figures are total issuance per 256-cell region in a separate settlement model (about a 20% increase). At a 20,000-credit bond, uniform checks let 70% of wrong one-particle regions become final. The split checks caught 9,600 of 9,600 wrong regions with one particle and 16,486 of 16,800 with four (details below).
- **Audit size (pull request 44, in review).** For k checks among n cells, six sources per check give 6k/n of the basic tie hashes before border costs. A cheaper tie-bit function could reduce time (PROPOSAL_TieBitPRF_v0.1). As a rough work budget, duplicating fraction d adds about d (10% for d = 0.1), forced errors (an idea from TrueBit, Teutsch and Reitwießner 2017) about 1% and hashing about 10%. See `runs/2026-12-12_pos_audit.md` and `runs/2026-12-13_pos_audit_region.md`.
- **Review record for Q3 at the time of those runs.** Since v1.0, pull request 40 merged and 41 was in review. Since v1.0.1, pull requests 44, 50, 51 and 52 were in review. Pull request 46 added the [viewer’s channel lesson](../runs/2026-12-13_explorer_channel_reference.md). A [separate JavaScript check](../runs/2026-12-13_forced_chain_js_replication.md) agreed with Python, C and Go on 20,544 forced blocks. Pull request 47 covered 510 validation cases including valid, corrupt and malformed inputs and usage errors. The first run exposed one fault each in C and Go. Both were fixed. Python, C and Go passed. JavaScript initially lacked the equivalent tool. The [roadmap exit tests](ROADMAP.md#rules-gas-and-speed) now record that its command-line verifier passes all 510 cases. Verification within the web page remains open.

- **What the simulators show (v0.7, [simtheory.pos](../src/simtheory/pos.py), `pos_net`, `rollback`).** Catch rates match 1 − (1 − P_spot)(1 − d(1 − h)) within 95% intervals, where h is the chance a duplicate is in the cheater's cartel; forged openings and withholding after the challenge are counted as caught, so they gain nothing; with h = 1 a single-cell cheater's catch rate falls from 28% to 4.5% per tick (spot audits only). Workers verify every halo cell against the parent block's committed layer root, so an untrusted state provider cannot feed them a false past. A late-caught cheat is repaired by recomputing only changed cells (0.04% to 14% of a full replay in the pilot). Since v0.7 outside reviewers have also run code: Grok clones the repository and re-runs named scripts and tests in its own sandbox before scoring.
- **What the incentive simulator shows ([simtheory.pos_econ](../src/simtheory/pos_econ.py), run note `runs/2026-12-12_pos_econ.md`; predictions registered before the run, 35,200 audited ticks, integer books balanced in every one).** (1) In every strategy tested, a worker that commits a wrong cell loses money with no bond at all, because the reward is withheld when it is caught (this is a measured result for those strategies, not a proof for all strategies: one wrong cell costs 375 credits in expectation, so a strategy that saved more than that per wrong cell would pay); the registered claim that skipping a single cell never pays failed, since a skipped cell whose true value was guessed correctly is not wrong and cannot be punished. (2) A duplicate that merely repeats the primary's public root was paid for no work and cut the catch rate of a single-cell cheater from 29% to 6%, with no collusion needed; the rule that a region's data is released only after its audit, and that a duplicate must open the challenged leaves against its own root, removed this. (3) The verifier's dilemma (Teutsch and Reitwießner 2017) is sharpest on the input side in our test: 78% of a stateless worker's cost is verifying its inputs, and skipping that is invisible in its output. Our analogue of a test job (Sarmenta 2001) is an opening known to be wrong. Planted bad openings at rate f deter a worker that trusts a single source once the bond exceeds about g/f (g = work saved): 23 ticks of honest work at f = 1/32. They do not force verification: a later registered experiment (pull request 39; `runs/2026-12-12_pos_adaptive.md`) found that a worker reading its inputs from two sources and hashing only where they differ is never caught by a planted opening. Planted openings catch trust in one source; making verification itself cheap (batched proofs) is the stronger lever. (4) An attacker indifferent to profit pays p(R + B)/(1 − p) per wrong region that becomes final (p catch rate, R reward, B bond): malice is priced, not prevented, unless every region is duplicated by an honest pool. Credits are test tokens inside the simulator, not a currency.
- **Who pays for a served lie ([simtheory.pos_serve](../src/simtheory/pos_serve.py), [simtheory.pos_wire](../src/simtheory/pos_wire.py); run notes `runs/2026-12-12_pos_serve.md`, `runs/2026-12-12_pos_procs.md`, `runs/2026-12-12_pos_window.md`; pull request 40, merged, and 41, in review when this was written; every prediction registered before its run).** The adaptive-cheating experiment left a gap: a worker that does not verify its inputs was safe only while one of its sources was honest, and when all of its sources lied (an eclipse) it was slashed on 480 of 1,600 ticks, a wrong region became final on the other 1,120, and the attacker paid nothing. The change: whoever serves parent data is a registered, bonded **source** and signs each response with a one-time hash signature naming the source, the tick, the region and the parent root. A signed response that does not rebuild the parent root is a fraud proof the ledger checks with hashes alone; a worker slashed because of it is repaid from the source's bond, and a worker that verified and refused is paid a bounty from it. Measured: every one of 489 slashed workers was repaid and the lying source lost 7,946 credits per tick; 0 of 1,200 forged claims against honest sources were accepted; a response with one corrupted signature element, planted as a test, caught the worker that skips the signature check 3,034 times out of 3,034. The first run failed 6 of its 11 registered rows by the letter, because the registration had written the cost of checking a signature as a constant when it grows with the logarithm of the number of keys; the note reports them as failed, and the corrected replication passed 5 of 7, the two failures being a pass rule that gated on a count set by chance. Then the same protocol was run as three operating-system processes (source, worker, adjudicator) that share nothing but bytes over sockets: all 14 registered rows passed over 8,500 ticks, a worker killed in mid-job recovered its claim from its on-disk journal 300 times out of 300, and claims are paid if and only if filed within the claim window. What this found that the design had wrong: once the worker pays the source a fee f for serving, the bond that deters a lying source rises from (1 − p)G/p to (1 − p)(G + f)/p (p catch rate, G the attacker's gain per wrong final region), and the bond used in the first experiment no longer deters (the attacker gained 1,710 credits per tick); and a source that serves every tick with a claim window of W ticks needs W + 1 bonds locked at once. Costs per job of reward 6,000: source 2,506, worker 2,087, most of both being the one-time signature, which is a textbook scheme with no cryptographic review. **What this does not do:** it is deterrence, not prevention. A worker that skips the Merkle check can still be led into a wrong region, which becomes final at rate 1 − p (about 70% on this bench) like any other cheat; one bond buys the liar (1 − p)/p, about 2.4, wrong final regions in expectation. All of it ran on one machine over the loopback interface, with assumed prices for bytes and locked collateral; an honest worker that crashes before committing still loses its whole bond. Two design points were open in v1.0.1, withholding the fee until the claim window closes and a gentler rule for a missed commitment; both were then tried, see the next two items.
- **Skipping the work by predicting it (pull request 50, in review; 11 registered rows, all passed).** The earlier experiments gave a cheater no cheap way to be mostly right. A sparse universe gives one: most regions are empty and stay empty, so a worker that replays "still empty" without computing is right almost always and wrong only where a particle has just arrived. Under uniform spot audits, with one particle in the region, that worker earned 349 credits per region and tick more than an honest one at a bond of 20,000, and 70% of its wrong regions became final. The bond that deters it is g/(e·p) − R (g work saved, e chance its prediction is wrong, p chance a wrong region is caught, R reward): 38,733 with one particle and without limit as regions empty out, so no fixed bond covers it. The repair is in where the auditor looks: half of the spot-audit budget is spent on cells that are active in the committed parent state (half of the budget, not half of the active cells). That caught 9,600 of 9,600 wrong regions with one particle and 16,486 of 16,800 with four, costs 3% to 6% more, and leaves the catch rate in a dense region unchanged. The split audit is now the reference audit. See the [split-audit run](../runs/2026-12-13_pos_predict.md) and the [active-cell selection code](../src/simtheory/pos_predict.py) (Ledger Universe 2026c). An honest cache, which skips recomputing cells whose inputs did not change, gives exactly the right answer at about half the work, and is allowed. Limits: one contract, a periodic particle path, and a predictor that does not adapt its error rate to the bond. This exposes and removes one attack we had missed; it is not a proof against adaptive predictors.
- **Authenticated settlement and the whole account (pull request 52, in review; registered, all rows passed first run).** Review of the three-process run asked for six things, and this is them: every frame carries a tag under a pairwise key, and 600 of 600 ticks ended unharmed with one frame attacked in each; a source spends a one-time key only on a request that carries a ticket for the whole job (1,000 requests without one used no key); a source killed in the middle of signing nine times never reused a key; the ledger side keeps its own clock and deadlines; 150 undelivered claims (4.5 MB) were recovered in pages after two crashes and each paid once. Then the first account of all three roles in one set of books: per region the source spends 2,990 credits, the worker 2,740 and the auditors 2,787, in total 8,517, against 7,500 minted. **The account did not close; auditing was unpaid.** With an audit payment of 1,500 per audited commitment it closes at 9,045 minted (20% more), every role slightly ahead (source +210, worker +60, auditors +162 per region). All of these figures hold for this experiment's assumed prices, its 256-cell regions, its signature scheme, its audit policy and its failure model; they are not properties of the protocol in general. Two of them a reader should keep: in that configuration a verified, accountable region costs 16.6 times a bare recomputation (the one-time signatures are most of it; larger regions or a cheaper signature are the levers), and the modelled honest worker stops breaking even at a crash rate of about 1.35%, where an earlier row that left costs out had said 23.6%. The same run showed that the bond which deters a lying source depends on whether claims arrive: if a valid claim reaches the adjudicator in time with probability q, the bond is (1 − p)(G + f)/(pq). ChatGPT and Grok both scored useful proof of work 9.0 after this, ChatGPT calling the funded economics "met, narrowly".
- **Fee escrow and a charge for a missed commitment (pull request 51, in review; 7 of 8 registered rows passed, one failed a catch-count gate at 43 of 100 and passed its registered replication at 115 of 400).** A worker that misses a commitment now pays a fixed charge instead of its whole bond (6,000 instead of 20,000 here). Fees held until the claim window closes, and burned when a claim against the source is accepted, do make one persistent liar lose (−420 credits per tick, against +1,700 when fees are paid at once). They do not lower the bond that must be required: nine identities lying in turn had every one of 11,268 fees released and gained 1,607 per tick at the same bond. So escrow does not reduce the required bond against the tested rotating-identity attack: with reliable claim delivery the rule (1 − p)(G + f)/p stands, and with delivery probability q it is (1 − p)(G + f)/(pq). Escrow is kept only because it raises what a caught source with honest income loses. One conflict is unresolved: pull request 51 charges 6,000 credits for a missed commitment and pays the bounty on a later fraud proof, pull request 52 charges 3,200 and treats the bounty differently. One rule has to be chosen and its combined economics tested before the two count as integrated.

---

## Appendix C: technical detail moved out of the main text

This appendix preserves the assumptions, measurements, rules and failures behind the main text.

Run notes for the sound measurement (`runs/2026-12-12_fhp_sound_prereg.md`), offline IBM rehearsal (`runs/2026-12-19_ibm_readonly_rehearsal.md`), cone storage (`runs/2026-12-12_skin_eviction.md`) and audit pilot (`runs/2026-12-12_pos_audit.md`).

### Supplier tests

With and without advance registration, we tried nine strategies using simulated measurements and a fixed schedule. For each strategy in each setup, we compared 500 pairs of honest and manipulated runs. Each pair shared the same public pulses and produced matching outcomes. For each strategy at each tested step the one-sided 95% upper confidence bound on the gain was 0.6% per block ([run note](../runs/2026-12-17_qblock_steer_v7.md)).

### Storage growth

A power of 2 means stored bytes grow with the square of elapsed ticks. We measured 1.89 for the two outer layers and 2.44 for the whole cone. Full storage failed the registered requirement of a power above 2.5 over the tested range. The test concerned bytes, while the exact formulas count cell states.

### Replay checks

In the [comparison of Go with C](../impl/go/README.md#what-the-test-found), 5 of 300 random chains exposed the original Go fingerprint bug. After correction all 300 matched. Automated checks cover Python 3.11 to 3.13 and 1,000 blocks recorded on another machine.

### Implementation details for sections 5 and 7

The C ledger (`impl/c/stledger.c`) shares no code and implements BLAKE2b independently. Automated checks run C with runtime error detectors (sanitizers). JavaScript runs in the explorer. Grok implemented Go from SPEC_CoreLedger and the lattice-gas contract alone, reproducing every ledger rule from the text.

A 30-qubit state in single precision takes 2^30 × 8 bytes ≈ 8.6 GB. The initial rule is state(x, y, z, t=0) = Airdrop(seed, x, y, z). For a rule with a one-cell reach per tick, a 3D cone of final radius R after t ticks costs roughly (R + t)^3 × t updates. A single-cell cone in 2D over T ticks costs exactly (T + 1)^3 updates.

For the proposed initial field, convolve seeded Gaussian noise with a smoothly tapered real-space kernel of radius R_k near 16 cells. With the same one-cell reach, this extends the seed radius from R + t to R + t + R_k. Correlations are lost beyond about 2R_k cells.

**Q4 comparison.** Pull request 49 froze the standalone Schwinger test. Total variation distance measures how far two probability distributions differ, from 0 (identical) to 1 (no overlap). Across the 3- to 4-qubit walk circuits with up to 123 two-qubit gates, IBM Fez gave 0.03 to 0.11 against the exact walk and 0.23 to 0.43 against the classical walk. IBM Kingston passed five of five with thinner margins. These distributions alone cannot establish phase fidelity. On noise models the six-site Schwinger signal fades near 100 two-qubit gates and the frozen four-site rule passes narrowly. In the separate chain-5 software schedule test, choosing among sixteen schedules after publication raised the target share from 0.2230 to 0.9820. Measurements label verification only.

The quantum-block results below distinguish experiments rerun by the project team from results supplied by reviewers, mathematical predictions, proposed contract requirements and physical-hardware measurements. They are not interchangeable forms of evidence.

### Section 3.1: neighbourhoods and the four speeds

- **Neighbourhoods and direction bias.** A rule may read the 6 face neighbours (von Neumann) or all 26 (Moore). With 26 neighbours a signal can step diagonally, so along a body diagonal it covers √3 ≈ 1.73 lattice units per tick, while along an axis it covers 1. With 6 neighbours the reverse happens: reaching the diagonal point (n, n, n) takes 3n ticks, so diagonal signals are slower (about 0.58 units per tick). Either way the raw lattice has a preferred direction, which real physics does not (it is isotropic). Lattice physicists fix this by choosing rules whose large-scale behaviour is isotropic, for example the hexagonal lattice in 2D (Section 4.1, Frisch et al. 1986, Wolfram 1986) or weighted velocity sets in 3D (d’Humières et al. 2002). We will measure the remaining direction bias rather than assume it away.
- **Speed limit is not the speed of light.** Four different speeds must not be confused: the *graph cone* (the furthest a rule can reach, one neighbour step per tick for the gas, two for EM v0.1 and v0.2 including the [prepared one-way walk](../runs/2026-12-25_coupled_cone.md#why-the-two-laws-fit-in-one-cone), and four for the separate [v0.4 rule](contracts/CONTRACT_LatticeEM_v0.4.md#3-crossings-circuits-and-locality)); the *model speed* c that a field rule is designed to have; the *phase* and *group* velocities that simulated waves actually have, which on a lattice depend on wavelength and direction; and the speed of a visible front, which depends on the threshold used to see it. Only the first is exact. The wider programme calls for measurements over at least 12 directions and several wavelengths in Phases 1 and 4. The [first EM run](../runs/2026-12-25_lattice_em_first.md) compared axis and diagonal modes only. Lattice rotational symmetry at long wavelengths is not Lorentz invariance, and nothing in this project shows that a lattice underlies real spacetime.

### Section 3.5: how cone claims are committed and audited

In the proposed audit design, a worker commits to the intermediate layers of the cone as well as the final region. Without those intermediate commitments, an auditor checking one output cell would have no trusted inputs and would have to recompute that cell's whole backward cone to genesis, which is not cheap. With them, cone claims are checked like box-mode work (section 6): a spot audit recomputes a cell at tick s from the committed layer at tick s - 1, and a dispute first bisects over ticks to the first layer where two workers disagree, then over the Merkle tree to the first differing cell. The first search resembles a dispute over a sequence of execution steps (Canetti et al. 2011, Teutsch and Reitwießner 2017, Arbitrum n.d.). The second locates a cell within a layer. Layer 0 needs no commitment, because anyone can regenerate it from the seed. Two claims about overlapping regions must also agree on the cells they share; a mismatch is a dispute, settled the same way. Committing every layer costs extra hashing, comparable per cell update to box mode (section 8 gives the budget). To cut that, a claim may commit only every s-th layer (for example s = 4) plus the final one: a spot audit then recomputes a cell from the committed layer s ticks earlier, which needs a cone of radius s for gas (a few hundred cells in 3D for s = 4) or a conservative 2s for drift or undriven v0.2 plasma, and a dispute bisects to an s-tick segment before descending the Merkle tree. The stride is tuned in Phase 2. A useful built-in test: a region computed through a cone must equal, bit for bit, the same region taken from a full box run that is large enough not to feel its walls.

**The drift and v0.2 plasma renderer.** Let A(r) count distinct cells within r horizontal or vertical steps of the requested region, allowing paths across the original periodic seams. For t ticks from the checkpoint, a cold query reads A(2t) cells and computes A(2t − 2) + A(2t − 4) + … + A(0) updates. For a single point before wraparound, row counting gives A(r) = 1 + 2r(r + 1). That yields the [work counts in Section 3.5](#35-box-mode-and-cone-mode). The [benchmark](../experiments/em_cone_bench.py) counts extra work for donors and magnetic updates separately. The [renderer](../src/simtheory/em_cone.py) uses unsigned tick metadata. For drift, separately enforce the v0.1 limit and check that the full trajectory is valid. The renderer produces local values. The proposed layer commitments remain separate.

**Counting the coupled cone.** In the [one-way block](../runs/2026-12-25_coupled_cone.md#why-the-two-laws-fit-in-one-cone), a positive link from p to h with temporal phase g updates by A′ = A − E_old(p)/4 + g(h) − g(p) modulo four. The division must be exact. A reverse hop negates the updated link phase. At age k a path to the answer lies within k steps of it. The positive link owner stays in place when traced further back, inside the EM region of radius 2k. In [WA-1](contracts/CONTRACT_CoupledBlock_v0.2.md#2-one-atomic-block) the current on an edge can be computed from its two senders. The hop uses old E to update the link before the new current enters the field. This keeps the prepared-state bound at two edges per tick. An actual local replay must also follow those senders. The one-way timing and read counts do not cover that work.

For a square patch of side a, before wrapping, A(r) = a² + 4ar + 2r(r − 1). Count the square, four strips and four triangular corners. With a = 4 the [benchmark](../runs/2026-12-25_coupled_cone.md#cost-model-and-timing-protocol) reads A(8) = 256 and updates A(6) + A(4) + A(2) + A(0) = 172 + 104 + 52 + 16 = 344 on the 32 × 32 grid. On a periodic square of side L the farthest distance is 2 floor((L − 3)/2). This explains the change from eight to ten in Section 3.5. Link and channel counts are separate. These counts exclude authentication of the checkpoint.

### Section 4.2: electromagnetism and gravity (Courant number means grid spacings travelled by a wave per time step)

- **Electromagnetism, what we found.** The grid scheme updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed (Yee 1966). In vacuum the unrounded scheme conserves a modified discrete energy. The original white paper v0.2 underestimated the difficulty of fixed-point arithmetic. An integer leapfrog update can always be made bit-exactly reversible (as in integer molecular dynamics, Levesque and Verlet 1993), but reversible is not the same as energy-conserving: an invertible integer map can still grow the sum of squares. Our 1D experiment ([experiments/integer_yee_1d.py](../experiments/integer_yee_1d.py) in the repo) found no energy drift only at Courant number 1, the special time step where no rounding is needed (the simple energy still oscillates by about ±3%, and its trend is about 0.02% per 10,000 ticks over 30,000 ticks). Even that needs a caveat: Courant 1 is the stability limit, where the checkerboard (shortest-wavelength) mode grows linearly in amplitude. Our rounded starting pulse contained a tiny checkerboard component, invisible at 30,000 ticks (0.1% of the energy) but, by a closed-form calculation of the mode's growth (not a direct run), larger than the whole starting energy by 10^6 ticks; with that component removed first, the mode stays exactly zero and energy stays bounded. At Courant numbers 1/2 and 1/4, where rounding is needed, energy grew steadily, by 14% to 46% per 10,000 ticks, **but that drift turned out to come from the rounding rule, not from rounding as such**: the script rounded halves upward, a systematic bias. With unbiased round-half-to-even ([experiments/integer_yee_rounding.py](../experiments/integer_yee_rounding.py)), the scheme's own discrete energy stayed within about 0.1% over 100,000 ticks at both Courant numbers, with a residual trend near 0.005% per 10,000 ticks. That is one 1D test with one pulse; it makes Track A more promising but proves nothing about 2D or about all initial data. In 2D and 3D the Yee scheme is only stable at Courant numbers up to 1/√2 and 1/√3, so rounding cannot be avoided there.
- **Two-dimensional follow-up.** [Contract 3](#contract-3-lattice-electromagnetism) covers the v0.1 drift law, the v0.2 plasma, v0.3 light in that plasma, the [v0.4 magnetized fluid](../runs/2026-12-25_magnetized_plasma.md) and [v0.5 mobile ions](../runs/2026-12-25_two_species.md). Three walks test a fixed field, an evolving field and [two-way coupling](../runs/2026-12-25_walk_backreaction.md). Two follow-ups test [energy after a reversal](../runs/2026-12-25_closed_system.md) and [whether walk charge oscillates like a plasma](../runs/2026-12-25_walk_plasma.md). Later work measures [recoil](../runs/2026-12-26_recoiling_walker.md) and derives a [limit on weak feedback](../runs/2026-12-26_walk_plasma2.md). [XB-3](../runs/2026-12-26_walk_plasma3.md) tests smaller charge and phase steps. [XB-4](../runs/2026-12-26_walk_plasma4.md) adds diagonal standing waves. [BB](../runs/2026-12-26_walk_waves_cleanroom.md) checks those histories independently, [BC](../runs/2026-12-26_spectral_xb34.md) examines timing and sign reversal and [XB-5](../runs/2026-12-26_walk_light5.md) tests a transverse wave. [AB](../runs/2026-12-26_rational_phase_walk_cleanroom.md) and [AC-1](../runs/2026-12-26_rphase_ledger.md) cover the uniform rule. [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom.md) independently checks recoil. [ZC-1](../runs/2026-12-26_coupled_local_replay.md) checks selected outputs on the earlier chains. The [draft](contracts/CONTRACT_LatticeEM_v0.1.md) uses a Courant number of 1/2. The [run note](../runs/2026-12-25_lattice_em_first.md) gives a finite test with two pulse amplitudes. It leaves the broader Track A comparison below open.
- **Electromagnetism, the plan: two tracks.** *Track A (the faithful target):* 2D transverse electric (TE) mode on a staggered grid (Yee 1966) in 64-bit fixed point with 128-bit intermediate products, round-to-nearest-even, overflow rejected, Courant number 1/2 or 1/4, measuring both the plain energy and the scheme's own discrete energy against a 64-bit floating-point reference. A general energy bound over the planned states for 10^5 ticks still needs testing. *Track B (an exact transport automaton, not a fallback):* a "shift and scatter" integer model in which each tick applies, inside every cell, a fixed swap-and-sign-flip of the cell's integer field channels, then moves each channel one cell along its direction. Both steps only rearrange numbers and flip signs, so the sum of squares of all channels is conserved **exactly, every tick, forever** (barring overflow), and the update is exactly reversible. The catch is severe: each channel's value moves whole, so a pulse never splits, spreads or interferes. Track B therefore cannot show wave behaviour (dispersion, interference, polarisation, divergence constraints) at all; it is a baseline for the ledger and its invariant checks, **not a model of light and not a fallback for Track A**. The trade-off is forced: among linear maps given by square integer matrices, the only ones that preserve the plain sum of squares exactly are such signed permutations (nonlinear maps and other discrete energies are not covered by this argument and remain open), so a rotation-like Yee update with rounding cannot preserve it exactly. A Cayley transform of the full spatial curl operator would require a coupled solve across the grid. The [v0.4 rotation](contracts/CONTRACT_LatticeEM_v0.4.md#2-local-field-and-rotation) solves only for two momentum components at one node. It preserves the local magnetic work identity while the field update still rounds. If Track A fails, we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide drift by rescaling or clipping the fields. **[Open question 4]**
- **Gravity: a scalar toy, in 3D only.** Newton's gravity acts instantly at a distance, which breaks our locality rule. We will use a scalar potential φ obeying a wave equation that travels at a finite speed c_g and is sourced by mass density, chosen so that a static source gives Newton's ∇²φ = 4πGρ; tokens feel the force −∇φ. This reproduces Newtonian gravity only for slow bodies in weak fields, and only in 3D: in 2D the same equation gives a logarithmic potential, so 2D orbits cannot be compared with Kepler's laws. A periodic box also needs a uniform background subtracted. A finite-speed scalar field produces its own artefacts (orbit drift from retardation) and is **not** general relativity: it gets light bending wrong, has no tensor gravitational waves and gets perihelion precession wrong. Demos test the static limit first, then slow orbits as c_g/v grows, and state at least one known failure next to the results. **[Open question 5]**

#### Replaying the EM checks

For the checks through PR 112, use [`fb7433d`](https://github.com/ChapmIndustries/simulation-theory/tree/fb7433df238a03900088e7463fc55f767cf886a1) with the `dev` and `fast` extras in [the package configuration](../pyproject.toml). The experiments and tests are identical to [`656009b`](https://github.com/ChapmIndustries/simulation-theory/tree/656009b4ee4cd12c35842ea6a2c74425df415f97). The later commit adds briefs, two reviews and the revised hardware draft. Keep the original registration files with LF line endings. Run from the repository root with a fresh output directory for the ledger example. These local commands require no quantum service.

```sh
python -m pytest -q -s tests/test_lattice_em_differential.py tests/test_lattice_em.py tests/test_quantum_walk_gauge.py tests/test_coupled_block.py tests/test_lattice_em_light_in_plasma.py tests/test_em_cone.py tests/test_em_ledger.py
python -m pytest -q tests/test_lattice_em_magnetized.py tests/test_coupled_cone.py tests/test_plasma_work.py tests/test_coupled_block_differential.py
PYTHONPATH=src python experiments/lattice_em_plasma.py
PYTHONPATH=src python experiments/walk_aharonov_bohm.py
PYTHONPATH=src python experiments/coupled_block_run.py
PYTHONPATH=src python experiments/lattice_em_light_in_plasma.py
PYTHONPATH=src python experiments/em_cone_bench.py
PYTHONPATH=src python experiments/lattice_em_magnetized.py
PYTHONPATH=src python experiments/coupled_cone_bench.py
python -m pytest -q tests/test_backreaction.py tests/test_backreaction_oracle.py tests/test_lattice_em_two_species.py tests/test_two_species_oracle.py
PYTHONPATH=src python experiments/walk_backreaction.py
PYTHONPATH=src python experiments/lattice_em_two_species.py
PYTHONPATH=src:. python tests/test_two_species_oracle.py
PYTHONPATH=src python experiments/em_ledger_chain.py --output em-demo
PYTHONPATH=src python -m simtheory.verify_tool --verify --em em-demo/drift.bin 586c307834210bede264b1caffd219648fe6fa8b1ca0597688acd6f8dd21bf9f < em-demo/drift.chain
PYTHONPATH=src python -m simtheory.verify_tool --verify --em em-demo/plasma.bin d959441b6cd5f835bc21dfe17544dba7e4f870752008e081f59d4b10cd40b417 < em-demo/plasma.chain
```

The [ledger example](../runs/2026-12-25_em_ledger.md#reproduce) supplies the two **genesis state roots** above. The final two commands should each print `ok 1000`. A valid prefix also passes at its own height. Insist on the expected height and obtain the starting fingerprint independently of the chain under test. The [drift comparison](../tests/test_em_ledger.py) uses the separate TA implementation. The plasma comparison uses the array calculation in the project module. Both checks independently encode the headers.

The [magnetized run](../runs/2026-12-25_magnetized_plasma.md#reproduction-and-recorded-stdout) reports SHA-256 `7cfeee22dfba84fdf87f5e2d0201b1c238f02fad72588b922b010676d8e15ca2` over 3,613 roots including 16 starts. This is a post-run comparison value. The second calculation using fractions shared scenario preparation. The [clean-room implementation](../runs/2026-12-25_coupled_differential.md#independence-and-scope) instead targets the earlier coupled block and plasma rules. In the [cone benchmark](../runs/2026-12-25_coupled_cone.md#reproduce), compare outputs and work counts exactly and retain timing variation.

**How to compare PR 111 replays.** The first column below identifies the local prediction file. Its digest alone cannot prove when the plan was fixed. The last column is a check on the published run, computed afterwards. Hash the raw 32-byte roots in the order given in each run note, including each start once.

| Local registration and SHA-256 | What to concatenate | SHA-256 of the result |
| --- | --- | --- |
| [WA-1](../runs/2026-12-25_walk_backreaction_REGISTRATION.md) `1c29edbe6b4f3bab5376d28d41c71df98df625e36fbaee0270c542f01838802f` | [108 joint roots](../runs/2026-12-25_walk_backreaction.md#reproduction) across 20 histories | `cc9e68ee9979e60fb83c37b1dfb9bd2ea6b9d861924ca90a78c04149d1b0d1f0` |
| [WB](../runs/2026-12-25_two_species_REGISTRATION.md) `db27e3e80229b78e8c5a1307042aec1121c412af1597bce07b5f677de9ee1ec5` | [7,267 state roots](../runs/2026-12-25_two_species.md#exact-checks-controls-and-limitations) across ten histories | `7aedaa780b566af33f896dbd02118fe902308ad83f3acc52c97e696480f57257` |

The [WA-1 checks](../tests/test_backreaction_oracle.py) used a separate implementation with flat arrays to compare the decoded states and inner roots. All 54 control snapshots matched the original one-way states. The two versions use different joint fingerprint formats. The [WB solver](../tests/test_two_species_oracle.py) implements the update and byte packing separately, but shares the initial states. A common mistake in preparing them could survive. The 7,257 blocks comprise seven runs of 1,024 plus controls of 64, 24 and one. Add ten starts for the root count.

The [WA-1 mutation report](../runs/2026-12-25_walk_backreaction.md#independent-tests-and-mutations) records 11 of 11 deliberate source changes caught. The [WB report](../runs/2026-12-25_two_species.md#mutation-evidence) records 10 of 10. An earlier WB variant that stopped during validation did not count. These tests are separate from the PR 110 review below.

**Replaying the PR 112 results.** Run the following checks at the same revision. The full two-way comparison includes 2,400 random histories. The ordinary Python tests sample that set. The fixture check reads the saved file without replacing it. Use Node for the JavaScript step.

```sh
python -m pytest -q tests/test_magnetized_differential.py tests/test_closed_system.py tests/test_closed_system_oracle.py tests/test_walk_plasma.py tests/test_backreaction_ref.py tests/test_backreaction_differential.py
PYTHONPATH=src python experiments/closed_system.py
PYTHONPATH=src python experiments/walk_plasma.py
python3 tests/fixtures/generate_lattice_em.py --check
node --test tests/lattice_em.test.js
PYTHONPATH=src python -m experiments.backreaction_differential
```

| Record | What to compare, counting each start once | SHA-256 of the indicated bytes |
| --- | --- | --- |
| [XA-1](../runs/2026-12-25_closed_system.md#provenance-and-reproduction) | Standard output, including the final LF. Four histories, 53 snapshots. | `56c66f2e43b9ab0eeb24fb28ba4a2e7c26f934f1bed7af8e984b5d6fea5e83e9` |
| [XB-1](../runs/2026-12-25_walk_plasma.md#reproduction-record) | Standard output, including the final LF. The expected last line is `plasma_signature=FAIL dilute_limit=INACCESSIBLE`. | `1bbce5e2a490559b763244a0c9676e254c4297903fffc2de5e83ef0c1bf306c4` |
| [XC](../runs/2026-12-25_viewer_em.md#reproduction) | [Saved Python examples](../tests/fixtures/lattice_em.json), 722,792 bytes | `c702f2f02491de4e4d9a35fcda1ce69cf5c0cb6011a0981d0d215e50bbaff6a9` |
| [XE-1](../runs/2026-12-25_backreaction_ref.md#observed-agreement) | 7,200 raw v0.2 joint roots in random-case order. The other 108 give the WA-1 digest above. | `f5b7cc60536795232748baff6f6a2fc1be2fa4ce69314d148a27d2fc76beefb1` |

For separate fault checks, run the following commands. Tests caught [17 changes to the v0.3 rule](../runs/2026-12-25_closed_system.md#independent-verification-and-mutation-report), [16 to the viewer](../runs/2026-12-25_viewer_em.md#mutation-evidence) and [eight to the v0.2 project code](../runs/2026-12-25_backreaction_ref.md#regression-and-fault-checks). Seven of those eight had already appeared in the 11 WA-1 trials. Count 12 distinct versions across WA-1 and XE-1.

```sh
python experiments/closed_system_mutants.py
python experiments/viewer_em_mutants.py
PYTHONPATH=src python -m experiments.backreaction_differential --mutants
```

With Node available, run `python -m pytest -q -s tests/test_explorer_light.py` for the [900-root comparison](../runs/2026-12-25_explorer_lesson8.md#local-execution-record). The separate offline browser check uses Playwright and Chromium. The run notes identify the authors’ earlier source revisions. The integrated plasma module adds a work audit.

**Replaying PR 113.** For the four new reports use [`cc75598`](https://github.com/ChapmIndustries/simulation-theory/tree/cc755983685a16f9915fa4a287f4bc52e915da79). Keep the original local plans unchanged, including both XB-2 files. [The integration record](https://github.com/ChapmIndustries/simulation-theory/commit/70364c984fe7b7cd6a20622f21153e961e9d5f03) confirms that the proposed comment in [the v0.3 source](../src/simtheory/contracts/closed_system.py) and the proposed note in [the v0.4 contract](contracts/CONTRACT_CoupledBlock_v0.4.md) were withheld. The clean-room runner checks those exact files.

| Local result | Reproduction check | SHA-256 of the comparison file |
| --- | --- | --- |
| [YA-1](../runs/2026-12-26_recoiling_walker.md#reproduction) | Standard output, 850 bytes. Six histories, 81 transitions and 87 replayed snapshots. | `34b462a96660827e3fced015d736602f846762fff09c52e7dc67cab45a7cfdec` |
| [XB-2](../runs/2026-12-26_walk_plasma2.md#reproduction-and-provenance) | Standard output, 926 bytes. Reproducing the failed subtotal is required. The checks cover 207 histories and 828 replay pairs. | `252df25728671ca956657e1bf60282731b337c723c595c8ca93e2ec18ef2e7b0` |
| [YC-1](../runs/2026-12-26_coupled_ledger.md#reproduce) | [Standard output](../runs/2026-12-26_coupled_ledger/stdout.txt), 1,973 bytes. The four published chains also have individual digests. Times and random spot selections go to a separate log. | `bd3ea06ebc643b6852b794458402e0ef98474c4b6076f9bb0cab3cec0edbd5f4` |
| [YE-1](../runs/2026-12-26_explorer_lesson9.md#reproduction-and-provenance) | [Lesson data](../tests/fixtures/walk_lab.json), 145,088 bytes. Eight starts and 65 steps give 73 field roots. JavaScript checks the lesson dynamics. It omits the signed work accounts and the joint fingerprint. | `526086413a2b6e3c8e1e665683e55199671553448f299f7fec17ab9c9d17a96d` |

The linked notes give reproduction commands and the checks on the original plans. From the repository root on a system with Python, Node and the test dependencies, use the following short check. For the ledger use the [four direct verification commands](../runs/2026-12-26_coupled_ledger.md#reproduce) with the published starting fingerprints from an independently trusted copy. They should report heights 1,000, 6, 1,000 and 200.

```sh
export PYTHONPATH=src
python experiments/recoiling_walker.py | sha256sum
python experiments/walk_plasma2.py | sha256sum
sha256sum runs/2026-12-26_coupled_ledger/stdout.txt
python tests/fixtures/generate_walk_lab.py --check
node --test tests/walk_lab.test.js
```

The run notes report that named tests detected [25 changes to the recoil code](../runs/2026-12-26_recoiling_walker.md#exact-mutation-stdout), [13 to the plasma test and rules](../runs/2026-12-26_walk_plasma2.md#captured-mutation-stdout), [15 to the ledger checks](../runs/2026-12-26_coupled_ledger.md#verification-and-corrections) and [16 to the lesson code](../runs/2026-12-26_explorer_lesson9.md#deliberate-edits). These are the authors’ tests. The [browser check](../runs/2026-12-26_explorer_lesson9.md#browser-and-regression-evidence) exercised predictions, reset, signs and the straight control in an offline copy. It measured no learning outcomes.

##### Reproducing the PR 114 results

The [integration record](https://github.com/ChapmIndustries/simulation-theory/commit/70364c984fe7b7cd6a20622f21153e961e9d5f03) reports reruns of all four deliveries. It follows the original local runs, including notes that still describe the rerun as pending. For a common checkout use [`fb12df0`](https://github.com/ChapmIndustries/simulation-theory/tree/fb12df0a005284cd353db5a992cd7148b448b2d1). Each linked run note gives its commands. The local registrations for [XB-3](../runs/2026-12-26_walk_plasma3_REGISTRATION.md), [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom_REGISTRATION.md), [ZC-1](../runs/2026-12-26_coupled_local_replay_REGISTRATION.md) and [ZE-1](../runs/2026-12-26_explorer_lesson10_REGISTRATION.md) specify the decisions. The digests below identify **output or fixture bytes**, separate from the plan hashes.

| Check | Bytes to compare | SHA-256 |
| --- | --- | --- |
| [XB-3](../runs/2026-12-26_walk_plasma3.md#verification-and-provenance) | Standard output, 2,590 bytes. All 27 histories ran for 1,024 ticks each. | `946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce` |
| [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom.md#reproduction) | Standard output, 1,126 bytes. The comparator checks decoded states before hashes. | `4d15feccab213019c3a66450db7672cd05e4794d57f1cb4124b4793c22423d22` |
| [ZC-1 replay](../runs/2026-12-26_coupled_local_replay.md#reproduce-from-the-repository-root) | [Benchmark](../runs/2026-12-26_coupled_local_replay/bench.txt), 2,233 bytes. | `556cc7785096aaa8c3502023783d2f88ae3d63f83bcf5c8b4970781569cd9852` |
| [ZC-1 sampling](../runs/2026-12-26_coupled_local_replay.md#fixed-error-trials) | [Audit](../runs/2026-12-26_coupled_local_replay/audit.txt), 1,950 bytes. | `1ca836bb3b9f19aaadadbae85f91cb28fdefdf44e30cdd10c43697fb83444d6c` |
| [ZE-1](../runs/2026-12-26_explorer_lesson10.md#reproduction) | [Python reference frames](../tests/fixtures/recoil_lab.json), 87,083 bytes. | `770215d25f73aab076edcdbfcda88a03801439a7636a9167e5b1d5e0bc2a36e4` |

The [XB-3 note](../runs/2026-12-26_walk_plasma3.md#verification-and-provenance) distinguishes the locally registered test from a later calculation in different coordinates. The latter matched all 27,648 comparisons. Only the checks in the local plan determine the verdict.

##### Reproducing the PR 115 results

The [integration record](https://github.com/ChapmIndustries/simulation-theory/commit/cf13eee70c63ff080d4a11c98630e65344330bac) reports Claude’s reruns at [`cf13eee`](https://github.com/ChapmIndustries/simulation-theory/tree/cf13eee70c63ff080d4a11c98630e65344330bac). Each study has a local pre-run plan. Use the instructions in the first column from the repository root. Compare the indicated bytes with their final line feed. Keep timings separate.

| Reproduction instructions | Record | SHA-256 |
| --- | --- | --- |
| [XB-4](../runs/2026-12-26_walk_plasma4.md#compatibility-cost-and-reproduction) | Standard output, 1,089 bytes | `e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057` |
| [XB-4 deliberate edits](../runs/2026-12-26_walk_plasma4.md#mutation-evidence) | Standard output, 2,291 bytes. Behaviour tests caught 24 of 24. | `1647cc5dd5cadf0657d4d7223230415b43da4a7124052eda32997c111fae84d5` |
| [AB](../runs/2026-12-26_rational_phase_walk_cleanroom.md#reproduction-and-checks) | Standard output, 1,522 bytes | `3c27bf160f9688300068559e6821d7999e86d2d1dd881ceb08a547e5bde817fd` |
| [AC-1](../runs/2026-12-26_rphase_ledger.md#reproduce) | [Standard output](../runs/2026-12-26_rphase_ledger/stdout.txt), 1,778 bytes | `4a38e86258c4ae96900487d7da30bc87a760ed4f67633092932cda0fe981c0b8` |
| [AE-1](../runs/2026-12-26_explorer_lesson11.md#reproduce-from-the-repository-root) | [Reference data](../tests/fixtures/walk_plasma_lab.json), 89,369 bytes | `617c7b75539a8a39a46a80884992eda94fcbd0b666de1c5622df12210f174aba` |

For [AC-1](../runs/2026-12-26_rphase_ledger.md#packet-integrity), check the three regenerated files against the saved packet and compare the final block with the [expected tip](../runs/2026-12-26_rphase_ledger.md#what-the-block-commits). For the lesson, the generator’s `--check` validates the saved data. Its `--score` returns 1 for [the two misses](../runs/2026-12-26_explorer_lesson11.md#two-misses-retained). The [JavaScript tests](../runs/2026-12-26_explorer_lesson11.md#mutation-evidence) detected 20 of 20 deliberate edits.

**What was independent in AB?** The [reference program](../impl/rational_phase_walk_ref.py) was built from the v0.1 text and the XB-3 plan before inspecting the production walk. The [comparison](../runs/2026-12-26_rational_phase_walk_cleanroom.md#evidence-and-scope) covered 27 prescribed histories plus 270 seeded stopping times. It found **0 differences** in integers and roots across 64,783 transitions and 65,080 paired states including starts. Repeated prefixes reduce that to 27,954 distinct combinations of parameters and tick. These runs check the uniform calculation. They add no independent frequency fit or spatial replication.

The two programs [screened impossible inputs differently](../runs/2026-12-26_rational_phase_walk_cleanroom.md#ambiguity-list). One input contradicted the accumulated phase required with feedback off. The other had an impossible denominator with phase transport off. Neither arose in replay. The [proposed errata](contracts/ERRATA_RationalPhaseWalk_v0.1-v0.2.md) describe checks for future imports. The two pinned contracts are unchanged.

##### Reproducing the PR 116 results

Use [`8f21374`](https://github.com/ChapmIndustries/simulation-theory/tree/8f21374b8721f297a7c716db4b16cdb37585a63c) and the instructions in each run note. The plans for [XB-5](../runs/2026-12-26_walk_light5_REGISTRATION.md), [BB](../runs/2026-12-26_walk_waves_cleanroom_REGISTRATION.md), [BC](../runs/2026-12-26_spectral_xb34_REGISTRATION.md) and [BE-1](../runs/2026-12-26_explorer_lesson12_REGISTRATION.md) have local timing records. The [integration record](https://github.com/ChapmIndustries/simulation-theory/commit/8f21374b8721f297a7c716db4b16cdb37585a63c) identifies the code revision. Compare the complete standard output with the final line feed for each entry below.

| Instructions | Expected result | SHA-256 of standard output |
| --- | --- | --- |
| [XB-5](../runs/2026-12-26_walk_light5.md#audit-and-replay) | PASS, 2,575 bytes | `ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c` |
| [XB-5 deliberate changes](../runs/2026-12-26_walk_light5.md#complete-mutation-stdout) | 25/25 caught, 1,078 bytes | `7879020067083efa036fcbaeb03a85ced5c70b5149d11efb6b5f536e226451a4` |
| [BB](../runs/2026-12-26_walk_waves_cleanroom.md#reproduction-and-checks) | PASS, 2,577 bytes | `de7c43e895b3cce42de52be8b0ff9e44a9a580edd70c56b38e8c464cda9ae8bd` |
| [BC](../runs/2026-12-26_spectral_xb34.md#reproduction-and-scope) | P1 PASS, P2 FAIL, exit 1, 3,560 bytes | `c9e8521f1fffd5b2b6978f289ca47f1be79b6a87b1f85f3a31b16ae445318878` |
| [Lesson 12 deliberate changes](../runs/2026-12-26_explorer_lesson12.md#repeat-from-the-repository-root) | 31/31 caught | `269866643e92f87f5268f06a585c3a7ffa3a2ced99f9672bda10574f3db0062b` |

**What does BB establish?** Its author [froze a second program](../runs/2026-12-26_walk_waves_cleanroom.md#independence-and-execution-order) using only the v0.2 contract and XB-4 plan for the physics before opening the production calculation. One program sends each contribution out to its neighbours. The other gathers those contributions from the receiving end. Each advances from its own previous state.

[The comparison](../runs/2026-12-26_walk_waves_cleanroom.md) covered 12 wave and control histories, 27 compatibility histories, two magnetic and gauge checks and 256 seeded nonuniform starts. The programs matched every compared integer and state fingerprint across 3,528 transitions plus 297 starting states. This checks agreement on those histories. It supplies no new period estimate or guarantee for arbitrary imported states. The [eight points needing interpretation](../runs/2026-12-26_walk_waves_cleanroom.md#ambiguity-list) remain separate from the zero differences.

For BC, run `PYTHONPATH=src:. python -m experiments.spectral_xb34`. Require the [complete record](../runs/2026-12-26_spectral_xb34.md#captured-bc-stdout) and exit status 1 together. An interrupted program can also return 1. A matching failure reproduces the finding without changing it.

##### Reproducing the PR 117 results

Use [`d8746ac`](https://github.com/ChapmIndustries/simulation-theory/tree/d8746ace1a3065a5291d0021350246760a7f8993) and follow each linked record. The authors report local plans made before the respective checks. These hashes identify the saved bytes. They provide no independent timestamp. For text streams keep the final line feed and capture standard error separately. The expected values below come from the project records.

| Record | What the digest covers | SHA-256 |
| --- | --- | --- |
| [XB-6](../runs/2026-12-26_walk_light6.md#reproduction-and-provenance) | Complete output, 5,177 bytes, PASS | `52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64` |
| [XB-6 deliberate changes](../runs/2026-12-26_walk_light6.md#complete-mutation-stdout) | Output, 34/34 caught | `6fa0934b233480872c4e51be73f98b587893dc6b80a6468175e8e65d4d56e9ab` |
| [CB](../runs/2026-12-26_walk_light_cleanroom.md#captured-stdout) | Comparison output, 2,578 bytes, PASS | `ee6c97cc534e433db1a10ac257626144cbbbd0ee6d758002d5264435504d926f` |
| [CC](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md#ordering-and-reproduction) | Combined [simulator output](../runs/2026-12-26_gauge_walk_hw_stdout.txt), including Torino FAIL | `32f2d18f85356a95c0fd05c9925876a46d2685bf7d1d7117575ddf58c76858cb` |
| [CE-1](../runs/2026-12-26_sign_symmetry.md#prediction-and-check) | [Exact third-hop predictions](../runs/2026-12-26_sign_symmetry_predictions.tsv) | `bad7b249205978e86856f396e300b7d7004f072392685864e628bc4b6375e50e` |
| [CE-2](../runs/2026-12-26_explorer_lesson13.md#provenance-and-existing-files-edited) | [Four driven histories for the browser](../tests/fixtures/walk_light_lab.json), 885,505 bytes | `5ee081587288f7e9567c10265482858d40ee1c971893c4480faf04670ef2466c` |

**[CB](../runs/2026-12-26_walk_light_cleanroom.md#what-was-frozen-and-when).** The reference author used the [v0.3 text](contracts/CONTRACT_RationalPhaseWalk_v0.3.md) and [XB-5 plan](../runs/2026-12-26_walk_light5_REGISTRATION.md), then froze the implementation before seeing the production law. The published XB-5 digest was known when the comparison was planned. The [comparison](../runs/2026-12-26_walk_light_cleanroom_REGISTRATION.md) covers 18 standing histories (1,440 steps), four driven histories (512 steps) and 256 seeded histories (1,536 steps). The programs agreed on every field they compared and on every root. The 3,766 roots on each side include genesis. Both programs also reproduced the XB-5 digest when they grouped the roots in the original XB-5 order.

**Why the [errata](contracts/ERRATA_RationalPhaseWalk_v0.3.md) matter.** The applied external drive has zero divergence. The walk current can have nonzero divergence as charge changes from cell to cell. Turning feedback off cancels that current in the field update while leaving the measured current available for the continuity check. The proposal also specifies the stripe layout, which arrival receives a source, the 136-step limit, integer encoding and digest order. The extra import probes are outside the 278 forward histories. Strengthening an import check would change which constructed states are accepted and needs its own review.

##### Replaying the new walk tests

Use commit [`f86e8c2`](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab) (`f86e8c2043e01327e27598da114368f10250e0ab`) with CPython 3.12.16 and NumPy 2.3.5. The earlier table used [`2688319`](https://github.com/ChapmIndustries/simulation-theory/tree/2688319f0f1e4514d2fa229800e6a20cd03a5aea). The [XB-5 helper plan](../runs/2026-12-27_xb5_helper_move_REGISTRATION.md) lists earlier commands and hashes. From the repository root set the following shell variables. Each SHA-256 covers all of standard output, including the final line feed. Save standard error separately. A byte match preserves failed predictions too.

    export PYTHONPATH=src:. PYTHONHASHSEED=0 LC_ALL=C.UTF-8
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1
    export QISKIT_PARALLEL=FALSE QISKIT_NUM_PROCS=1
    export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1

Run each command separately from the repository root.

| Run | Command | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| [DB forecast](../runs/2026-12-26_walk_light_chiral_REGISTRATION.md) | `python experiments/walk_light_chiral.py --predict` | 1,487 | `86922324a470c14a617eb05d3c5f625047a64b0e364db5e9f269e62d212886f8` |
| [DB](../runs/2026-12-26_walk_light_chiral.md) | `python experiments/walk_light_chiral.py` | 2,976 | `3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7` |
| [XB-7, original FAIL](../runs/2026-12-26_walk_landau7.md) | `python experiments/walk_landau7.py` | 7,447 | `67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2` |
| [XB-7B](../runs/2026-12-26_walk_landau7_feedback_REGISTRATION.md) | `python experiments/walk_landau7_feedback.py` | 202 | `c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac` |
| [XB-8](../runs/2026-12-27_walk_crossed8.md) | `python experiments/walk_crossed8.py` | 6,371 | `76a60722b685c4a940791f01f2ccd7aad9f72e1621269c347c74b43c43ca13db` |
| [EA](../runs/2026-12-27_walk_instability.md) | `python experiments/walk_instability.py` | 6,847 | `5479b3c8c2b6d256279329eb6d3396fedc720f9391d631721767bbb17ede75b2` |

**Reproducing XB-9, FB and FE at [`f86e8c2`](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab).** The table gives the commands for the new outputs. The first four run independently. The FE comparison requires the preparation below. In XB-9 look for the printed **conjunction=FAIL** even when the command exits successfully.

| Check | Command from the repository root | Bytes | SHA-256 of stdout |
| --- | --- | ---: | --- |
| [XB-9 FAIL](../runs/2026-12-27_walk_radiate9.md#xb-9-stdout) | `python -u experiments/walk_radiate9.py` | 4,888 | `e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b` |
| [XB-9 mutations](../runs/2026-12-27_walk_radiate9.md#xb-9-mutants-stdout) | `python experiments/walk_radiate9_mutants.py` | 1,463 | `47de5f31347394edae6b62fe553a93e2d4abbfa133148797607bc6b130cab556` |
| [FB comparison](../runs/2026-12-27_FB_cleanroom_ERRATA.md) | `python -u -m experiments.walk_crossed_differential` | 2,461 | `df23e2e4b737bcd8762ee42de6d9699ab81fc184175a4311a5db91cbde09ebcc` |
| FB mutations | `python -u -m experiments.walk_crossed_ref_mutants` | 4,173 | `8395eae9d92d7733181ca8aded2856316f55e19725e22d278b6ec803e10d640e` |
| [FE exact builder](../runs/2026-12-27_FE_second_builder.md) | `python impl/weab2_second_builder.py` | 792 | `bc885a82706d43d6baf2342565d2d40c3078e9b5527011931e38bb34f788fb89` |
| FE production run | `python experiments/walk_gauge_hardware2.py --dry-run work/first` | 3,225 | `a141a1ebdf069abc631840a26c451429168817a02895902f5f2c7f5226b6dcdc` |
| FE layouts | `python experiments/weab2_layout_check.py` | 823 | `a16c45c8ee4d21105c134a5fec0a97f154b7932ee96a52865f3463a4fe1bc009` |
| FE final comparison | `python experiments/weab2_compare.py work/first work/second work/fe` | 5,909 | `5a0a9fe64e5a9b80bc922d3e3a633b009f8ef6bb7100fe68f8e1d7ec0877cb91` |

**Which bytes?** The [XB-9 report](../runs/2026-12-27_walk_radiate9.md) includes both output blocks. The [FB note](../runs/2026-12-27_FB_cleanroom_ERRATA.md#reproduce-from-the-repository-root) and [FE note](../runs/2026-12-27_FE_second_builder.md#reproduction) refer to the stream records in *FB-handoff_ChatGPT_2026-12-27b.txt* and *FE-handoff_ChatGPT_2026-12-27b.txt*. Those records supply the console hashes. The three JSON hashes in the FE note cover saved packets. Each listed command has empty standard error in its source record.

**FE, local simulation only.** Use Qiskit 2.6.3, Aer 0.18.4, qiskit-ibm-runtime 0.52.1 and qiskit-qasm3-import 0.6.0. Start with an empty work directory. The commands create the three subdirectories first, second and fe. They must be absent at the start. Run the following commands in order. The second production run should print the same bytes as the first. The sample command checks the state vectors before drawing. The final command compares the two production runs and the second builder.

    python impl/weab2_second_builder.py
    python experiments/walk_gauge_hardware2.py --dry-run work/first
    python experiments/walk_gauge_hardware2.py --dry-run work/second
    python experiments/walk_gauge_hardware2.py --verify work/first/fake_fez.json
    python experiments/walk_gauge_hardware2.py --verify work/first/fake_kingston.json
    python experiments/walk_gauge_hardware2.py --verify work/first/fake_torino.json
    python experiments/weab2_layout_check.py
    python experiments/weab2_compare.py --sample work/fe
    python experiments/weab2_compare.py work/first work/second work/fe

The [readout addendum](../runs/2026-12-27_WE-AB-2_ADDENDUM_barrier.md) specifies the rule now in the hardware registration. Preserve the extra barrier in the original FE builder for this comparison. Use the [FD instructions](../runs/2026-12-27_explorer_fd.md#how-to-reproduce-the-checks) to check the offline lessons and quiz.

**What moved?** [DE](../runs/2026-12-26_xb4_helper_move_REGISTRATION.md) put shared XB-4 launch, pattern, reference and timing code in [walk_plasma_xb4.py](../src/simtheory/walk_plasma_xb4.py). The spectral test uses it too. [EB](../runs/2026-12-27_xb5_helper_move_REGISTRATION.md) put XB-5 launch, schedules, fixed-point calculations and fits in [walk_light_xb5.py](../src/simtheory/walk_light_xb5.py), shared with the comparison and lesson generator. Each current source check requires **both** its runner and the extracted module. Follow the [BB addendum](../runs/2026-12-26_bb_pin_addendum.md) and [CB addendum](../runs/2026-12-27_cb_pin_addendum.md). BB’s source declarations changed while its comparison output from `first_seed=` onward stayed the same. CB still prints the original list. Preserve the earlier records, including BC’s failed same-link test.

**Which checks are independent?** [DF](../runs/2026-12-26_walk_magnetic_ref_ERRATA.md) froze a separate magnetic implementation before reading the production rule. One program sent amplitudes from each occupied channel and the other gathered arrivals. The comparison covered 232 starts, 3,864 transitions and 2,048 additional checks between two ways of assigning link phases, called gauges. [The comparison](../experiments/walk_magnetic_differential.py) found no step differences and caught all 20 deliberately changed rules. It did not independently fit an orbit.

##### Checking the December 27 follow-ups

Use [`4ea780e`](https://github.com/ChapmIndustries/simulation-theory/tree/4ea780eb4521ae047cc98f67e29d63a30f29d300) for the integrated programs. Keep the earlier commands at their own revisions. Use CPython 3.12.16 and NumPy 2.3.5 for these walk checks. Use the environment above and save standard output and error separately. The table gives the authors’ reported bytes and SHA-256 values, including the last line feed.

| Record | Command or stage | Bytes | SHA-256 of stdout |
| --- | --- | ---: | --- |
| [XB-8b](../runs/2026-12-27_walk_crossed8b.md#reproduce) | `python experiments/walk_crossed8b.py` | 9,251 | `069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5` |
| XB-8b deliberate changes | `python experiments/walk_crossed8b_mutants.py` | 2,730 | `6003920aaf4a5838cd7c44660196077fd66f81f3c773af2c852eee5b838f9d11` |
| [GC replay of XB-9](../runs/2026-12-27_XB9_DIAGNOSIS.md#reproduction-and-integrity) | `python -u experiments/walk_radiate9b_replay.py report` after the four cases | 4,888 | `e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b` |
| XB-9b exact work table | `python experiments/walk_radiate9b.py --exact` after capture | 429,847 | `c9015c657306fa96132a745b9d42cc8f3235f79394e0fabe52654eb71d4f459e` |

**GD.** The Python and accelerated runs matched. The original run took 4,422.182 seconds and missed the 1,800-second target. The final one-core runs took 654.745 and 221.249 seconds respectively. All 31 deliberate changes were caught. The [integration check](https://github.com/ChapmIndustries/simulation-theory/commit/1345dedb2ae11b5f4c531da20860ebdbfa7c5613) also matched the 9,251 bytes. A zero exit code here accompanies a scientific FAIL.

**GC.** Follow the [ordered steps](../runs/2026-12-27_XB9_DIAGNOSIS.md#reproduction-and-integrity) from capture through metrics, replay, controls and scoring. Use a fresh private directory and only its own cache. After a worker stopped, GC reran the four original cases separately from launch. All 236 previously saved slices matched. These are the author’s results. At [`4ea780e`](https://github.com/ChapmIndustries/simulation-theory/tree/4ea780eb4521ae047cc98f67e29d63a30f29d300), Claude’s separate rerun was still in progress.

**GB.** The [helper move](../runs/2026-12-27_xb6_helper_move_REGISTRATION.md) put shared predictions, launch and measurement code in [walk_light_xb6.py](../src/simtheory/walk_light_xb6.py). The XB-6 and EA runners now import that module. Both programs and both mutation suites produced **byte-identical** output before and after the move. The four lengths were 5,177, 1,123, 6,847 and 2,462 bytes in the order listed in the plan. All 34 XB-6 and 21 EA deliberate changes were caught. The [integration check](https://github.com/ChapmIndustries/simulation-theory/commit/1345dedb2ae11b5f4c531da20860ebdbfa7c5613) matched the same four digests.

**WE-AB-2.** The [frozen text](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) has SHA-256 `6dddc033afe36ef296f118575572f13d5bc72f79ffc8467814426b08f131b988` with LF endings. The [operator guide](../runs/2026-12-27_WE-AB-2_RUNBOOK.md#2-rehearse-offline) separates simulation from the one hardware attempt. The hardware result remains pending.

##### Checking the drift, radiation and ledger results

Check out [`0d8b736`](https://github.com/ChapmIndustries/simulation-theory/tree/0d8b73636689591cdb4a0afcdff2a8f570508d6d) and run these commands from the repository root with `PYTHONPATH=src:.`. Compare the final decision as well as the program output. The [drift report](../runs/2026-12-27_walk_crossed8c.md#reproduce) gives the single-thread settings. The [radiation report](../runs/2026-12-27_walk_radiate9c.md#provenance-and-replay) explains why a successful exit can still print a failed prediction.

| Decision | Command | SHA-256 of standard output, including the last line break |
| --- | --- | --- |
| XB-8c PASS | `python experiments/walk_crossed8c.py` | `356d6b2eb630de405507fa136a554cf412e1b784599c05ff82798095952f99da` |
| XB-9c FAIL | `python -m experiments.walk_radiate9c --sequential` | `a9393518563f0a5fdb759fce1e55aa5c00c0cd8c74518d4888cc3df889d7b1f0` |
| HD replay PASS, order 16 | `python -u -m experiments.radiate_ledger_check --xb9 16` | `db849af0d39fc484e2e59ed01cf3f53e56241f35b7eb3b99cecd466caa015e77` |
| HD replay PASS, order 32 | `python -u -m experiments.radiate_ledger_check --xb9 32` | `5d229092943eca2a2b5c424e29d3ad66c701041a9da5b9626c3f3f34f5244e51` |

The first 894 bytes of the 2,878-byte drift output are the forecasts. Run the same script with `--forecast-only` to check those first. The radiation output is 3,123 bytes. A [separate calculation](../tests/walk_radiate9c_crosscheck.py) recovers the six fluxes from a scalar wave equation. The [ledger instructions](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#acceptance-and-replay) also include a smaller example for the command-line verifier. These comparisons check the recorded answers on known inputs.

##### Checking the December 27 ledger comparisons

Use [`dcdc5b8`](https://github.com/ChapmIndustries/simulation-theory/tree/dcdc5b89a18b5e38effe625de4e72bef66aa5851) with Python 3.12, NumPy 2.3.5 and `PYTHONPATH=src:.` from the repository root. Use one numerical thread. The plans below identify the inputs. Check their hashes before running comparisons. Keep standard output and errors separate. Compare bytes including the final line feed.

**[IA](../runs/2026-12-27_ia_xb9b_weab2_REGISTRATION.md).** Six command scripts now expose routines from the package. Start with empty, separate record directories for the original and revised code. Follow the replay, capture, metrics and control order in the plan. The target streams are 4,888 bytes for the XB-9 reference, 1,040 for the controls and 5,375 for the XB-9b summary. The plan gives the full hashes. [The tests](../tests/test_walk_radiate9b.py) also check the saved inputs, recovery after an interrupted capture and the public names that callers import.

| Record | What to compare | How to interpret it |
| --- | --- | --- |
| [IB](../runs/2026-12-27_XB9C_DIAGNOSIS.md#replay-and-checks) | `python -m experiments.walk_radiate9c_diagnosis` at charge 4 | This explains an old miss. Keep the [stopped pulse attempt](../runs/2026-12-27_walk_radiate9d.md#provenance) closed. |
| [IC](../runs/2026-12-27_radiate_ledger_cleanroom.md#provenance-and-reproduction) | `python -u -m experiments.radiate_ledger_differential --workers 7` in a worktree of `619e31e` (see [ARCHIVE](ARCHIVE.md#pre-erratum-radiate-ledger-reference-pr-125)) | Expect exit 1 for the primary comparison. Compare all three difference counts separately for each convention. |
| [ID](../runs/2026-12-27_replica_runner.md#reproduce-from-the-repository-root) | `PYTHONHASHSEED=0 python -m experiments.replica_runner --sweep id-rr` in a fresh location, then `PYTHONHASHSEED=914 python -m experiments.replica_runner --replay id-rr/*.rr` | Check the ten terminal roots and SHA-256 values of the complete RR01 files. The original run used zlib 1.4. Exclude console timings from the comparison. |

##### Checking the midnight collection

Use [`f8d3072`](https://github.com/ChapmIndustries/simulation-theory/tree/f8d30727eb78858c7890cf6c59139f738e202e5b) from the repository root with Python 3.12, NumPy 2.3.5, `PYTHONPATH=src:.` and one numerical thread. Check the local plan hashes against the run notes first. Keep standard output and errors separate. These commands replay published work. Disclosed inputs and repeated cases add no new observations.

| Record | How to repeat the comparison | What should agree |
| --- | --- | --- |
| [JA](../runs/2026-12-27_walk_radiate9e.md#provenance-and-replay) | `python -u -m experiments.walk_radiate9e --sequential` | The program exits 0 after completing the checks. Its scientific decision is `XB-9e FAIL misses=18`. Compare the 8,943 bytes of runner output with the note’s SHA-256. |
| [JB](../runs/2026-12-27_radiate_ledger_cleanroom2.md#replication) | `python -u -m experiments.radiate_ledger_cleanroom2 --jobs 1` | Compare the individual records, then all five ordered digests, including height zero where specified. The contract hash in the note identifies the text before the later wording edits. |
| [JC](../runs/2026-12-27_em_spot.md#reproduction-and-controls) | Use both published `--spot-trials` commands with their respective `--trial-key` values. | Compare the 12 counts and the two transcript hashes under [side 32](../runs/2026-12-27_em_spot.md#side-32) and [side 64](../runs/2026-12-27_em_spot.md#side-64). Running `--spot-timing` measures the current host anew. |
| [JD](../runs/2026-12-27_walk_slab.md#reproduction-and-falsification) | `python -m experiments.walk_slab` | Compare the power, phase, controls and energy records and the line `physics and controls PASS []`. The published command 008 hash covers a combined stream. It is unsuitable for checking the runner alone. |

The [collection brief](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KE_Docs_ChatGPT_2026-12-28a.md) reports Claude’s rerun of JA and byte-identical replay of JD. The [KC brief](https://github.com/ChapmIndustries/simulation-theory/blob/dea7bcf36c66acb94cf5f7c7feb15e74907b630e/handoff/briefs/BRIEF_KC_SublinearSpotCheck_ChatGPT_2026-12-28a.md) records the two identical JC detection transcripts. This attribution concerns replays of known answers.

##### Checking the 4 AM collection

Use the integrated files at [`d80a725`](https://github.com/ChapmIndustries/simulation-theory/tree/d80a725f70b677b88fd145154842c205e461af36) for the 28 December collection. The original runs used [`f8d3072`](https://github.com/ChapmIndustries/simulation-theory/tree/f8d30727eb78858c7890cf6c59139f738e202e5b) with the files supplied for each task. The run notes give full reproduction commands. From the repository root set `PYTHONPATH=src:.` and `OPENBLAS_NUM_THREADS=1`. The reported environment used Python 3.12.16, NumPy 2.3.5 and pytest 9.2.0. Before running, compare the SHA-256 of each plan with the hash recorded in its handoff.

| Record | How to check | What to compare |
| --- | --- | --- |
| [KA](../runs/2026-12-28_grover_slab.md#reproduction) | `python -u -m experiments.grover_slab` | Check the seven jobs, 3,584 exact transitions, zero residual and both decisions, C and H. The link histories show whether the returning field switched a link. |
| [KB](../runs/2026-12-28_walk_radiate9f.md#reproduction) | Use an unused checkpoint path with `python -u -m simtheory.far_source ../walker.bin`. Pass that path and the published checkpoint SHA-256 to `python -u -m experiments.walk_radiate9f`. | The checkpoint must hash to `f665da6c17e1484d90c0046ce6766c2c032b4b47e9dad4b77e1cfc90ac3181b1`. Compare side integrals, delays, controls and the decision. The reported run used `--jobs 4`. One worker is the default. |
| [KC](../runs/2026-12-28_spot_crossover.md#reproduction) | Extract the **earlier** JC verifier from `f8d30727eb78858c7890cf6c59139f738e202e5b` as described in the note. Run `python -m experiments.spot_crossover --baseline ../jc_original.py`. | The required baseline SHA-256 is `35a754e9939d6ec3dfeaaadad82f5009ee029f97f224347f44b6e8a93a1b0d4c`. Read the timing flag separately from the other gates. New challenges and timings can differ. The two published keys reproduce JC’s detection trials only. |
| [KD](../runs/2026-12-28_walk_slab_cleanroom.md#replay-and-evidence) | `python -m experiments.walk_slab_cleanroom` | Check 391 cases, zero differences and the four unscored input probes. Combined SHA-256 `c07ad795e8b03676b7fa1238f03a2ec922f55925dbf1e9049451edc6884147c9`. |

**Which bytes were measured?** Two files acquired type annotations during integration. In [far_field.py](../src/simtheory/far_field.py) the local variable `traces` gained `dict[int, list]`. In [em_spot.py](../src/simtheory/em_spot.py) the constructor gained a declaration for `self.levels`. The original KB receiver hash and KC verifier hash identify the measured files. Use the original handoffs for byte comparisons.

| File | SHA-256 in the original handoff | SHA-256 at `d80a725` |
| --- | --- | --- |
| KB receiver | `0d5e89b9739c2057c3b1af03c0006140856f3131f8b8c1531b74dbd54eff774d` | `c27b62159ea891b010c362af8308a0592ac4676a04f52361594c6a9d07db411f` |
| KC verifier | `5028cdb4706a39f40b3819147a5866d07166d7e074523b9675772b7ae7aee0ed` | `c3733aae368755fc64eaa8aa31aca0ad0c9911e9eeb4fc5edd5a1cd3b7527736` |

##### Checking the 8 AM collection

Use a clean copy of [`142ec5e`](https://github.com/ChapmIndustries/simulation-theory/tree/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b) with the project's fast and dev extras. The authors used [`d80a725`](https://github.com/ChapmIndustries/simulation-theory/tree/d80a725f70b677b88fd145154842c205e461af36) plus their delivered files. Run from the repository root in Bash with assertions on. Use fresh output paths. The [original environment](../runs/2026-12-28_walk_radiate9g.md#reproduction) included Python 3.12.16, NumPy 2.3.5 and pytest 9.2.0. [Claude](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L3-L6) used Python 3.13. Compare each plan with its recorded digest **before** running the corresponding command. A hash identifies the plan. The local records provide no outside timestamp.

```bash
export PYTHONPATH=src:. PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 LC_ALL=C.UTF-8
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum runs/2026-12-28_{walker_magnetized_plasma,grover_slab_cleanroom,sampled_challenge,walk_radiate9g}_REGISTRATION.md
sha256sum impl/grover_slab_ref.py
```

| Check against the original note | Expected SHA-256 |
| --- | --- |
| [LA plan](../runs/2026-12-28_walker_magnetized_plasma.md) | `1f9a5fc5f5d62d58330e907ecd778cf0d44cc81d540ad2332b55fe871eeab2d6` |
| [LB plan](../runs/2026-12-28_grover_slab_cleanroom.md#evidence-and-coverage) | `4b8d212a6b507d8ad7a50ed52c66b817ff2faa9ed6431a0d49d27a3117c164df` |
| [LC plan](../runs/2026-12-28_sampled_challenge.md) | `3a568769e05bb616eefbf07e0526f0147d81e4556bfbe7404442502116f44db4` |
| [LD plan](../runs/2026-12-28_walk_radiate9g.md) | `1947c37f8347e8fb0f65f1cd135b837ad03d2fdf49e08f623cdfe5342a91ec32` |
| [LB independent program](../runs/2026-12-28_grover_slab_cleanroom.md#evidence-and-coverage) | `30723ca1dcea1aa9d440270125061b1a91c86ed78f2f2517ce0522512052614f` |

**[LA · Echo](../runs/2026-12-28_walker_magnetized_plasma.md#reproduction-and-engineering-evidence).** Run `python -u -m experiments.walker_magnetized_plasma` separately. The [recorded exit was 1](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L10). Read the component scores to distinguish the two echo misses from a program error. Keep the original measuring code even if a different installation returns different answers. Run `python tests/walker_plasma_echo_audit.py` only as a [separate diagnostic](../runs/2026-12-28_walker_magnetized_plasma.md#post-hoc-numerical-investigation--outside-the-score).

**[LB · Independent program](../runs/2026-12-28_grover_slab_cleanroom.md#reproduction-and-checks).** Run `python -u -m experiments.grover_slab_cleanroom`. Compare results sorted by job name with the [final state digests](../runs/2026-12-28_grover_slab_cleanroom.md#final-sha-256-results). Parallel jobs can finish in a different order. Check the separate guard probe as well.

**[LC · Challenges](../runs/2026-12-28_sampled_challenge.md#execution-history-and-reproduction).** The first command checks detection. The second measures costs on your machine. The last checks the recorded decisions and accounting. Inspect the verdicts even if the commands exit normally. Fresh timings and cost draws can differ.

```bash
python3 -m experiments.replica_runner --sampled-challenge detection > detection.txt
python3 -m experiments.replica_runner --sampled-challenge cost > cost.txt
python3 -m experiments.challenge_audit detection.txt cost.txt
```

**[LD · Power spectrum](../runs/2026-12-28_walk_radiate9g.md#reproduction).** Use little-endian Linux with g++, C++17 and OpenMP. The packed buffers alone need up to about 5.4 GB of virtual address space. Run the receivers in sequence. Hash the forecast before either measurement. Use your own file hashes when scoring. The [original identifiers](../runs/2026-12-28_walk_radiate9g.md#run-identifiers) let you compare the files as well as the verdict.

```bash
python3 -u -m simtheory.far_source walker.bin
g++ -O3 -march=native -std=c++17 -fopenmp -fPIC -shared src/simtheory/yee_coast.cpp -o coast.so
python3 -u -m experiments.walk_radiate9g forecast walker.bin green.npz
G=$(sha256sum green.npz | cut -d' ' -f1)
OMP_NUM_THREADS=8 python3 -u -m experiments.walk_radiate9g measure P walker.bin coast.so green.npz "$G" point.npz
OMP_NUM_THREADS=8 python3 -u -m experiments.walk_radiate9g measure W walker.bin coast.so green.npz "$G" walk.npz
P=$(sha256sum point.npz | cut -d' ' -f1)
W=$(sha256sum walk.npz | cut -d' ' -f1)
python3 -u -m experiments.walk_radiate9g score green.npz "$G" point.npz walk.npz "$P" "$W"
```

**[What Claude reproduced](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md).** All 37 delivered files matched their hashes before integration. Claude merged the LC command into the reorganized runner and made a type-checking fix in `far_spectrum.py`. [The four new test files passed 112 tests](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L14).

| Replay | Check against the original |
| --- | --- |
| [LA](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L10) | Exit 1. All 84 lines of standard output matched. |
| [LB](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L11) | All seven state digests matched. Zero differences in 362,026,665 integers. The guard disagreement also returned. |
| [LC](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L12) | Detection matched on all outcome fields, including the zero count of invalid final states. Timings differed. Claude did not repeat the cost sweep. |
| [LD](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L13) | With three OpenMP threads, the source, forecast and both measurement files matched their hashes. No scored comparison missed. |

[Claude’s first LB attempt](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L16-L19) loaded stale Python bytecode from the M03 test. Clearing the cache restored the expected result. When testing deliberate changes, use a clean copy for the next replay.

##### Checking the noon collection

Start from [`852717b`](https://github.com/ChapmIndustries/simulation-theory/tree/852717b4d4b0bf05739ad3aeabf5baddc81f8b31), which includes the integrated files. The [original delivery check](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L3-L4) covers 33 files in MA–ME against the earlier base `142ec5e`. [Claude also records two lint fixes](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L12-L13). The digests identify the submitted files but cannot date the local registrations.

Use Bash from the repository root, with the project’s fast and dev extras and assertions enabled. Compare the five digests below before running the experiments. Stop on any mismatch.

```bash
export PYTHONPATH=src:. PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum runs/2026-12-28_{stable_echo,walker_magnetized_plasma_cleanroom,data_availability,walk_reaction}_REGISTRATION.md
sha256sum impl/walker_magnetized_plasma_ref.py
```

| Local evidence | SHA-256 including final newline |
| --- | --- |
| [MA plan](../runs/2026-12-28_stable_echo_REGISTRATION.md) | `f63bc864730e11fd269c2dca2b2251260150dea880a2fc4b775630fa4ab2f446` |
| [MB plan](../runs/2026-12-28_walker_magnetized_plasma_cleanroom_REGISTRATION.md) | `d08516d7aeee6962c3eca14e2bd6687afeb1958042154f2b221edea46694d81e` |
| [MC plan](../runs/2026-12-28_data_availability_REGISTRATION.md) | `965b9bf045703e12daa284d5d4224565b662fb6a1daf08e2b0f3e7068a4d9b3c` |
| [MD plan](../runs/2026-12-28_walk_reaction_REGISTRATION.md) | `62383398f4806cb1d9aad445135e38cbeb0555767c0957ef8b467e397119027f` |
| [MB reference](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#reproduction) | `2d2e730129d36d393717b766712454e0e8e95be22dd9ebe6e7ff5f33dc0c2482` |

**[MA](../runs/2026-12-28_stable_echo.md#reproduction-and-test-evidence) and [MB](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md#reproduction).** Record the numerical library configuration. Compare MA by gate and numerical value. Compare MB by job name because workers can finish in a different order. The [runner](../experiments/walker_magnetized_plasma_cleanroom.py#L283-L300) prints separate totals for the ten scored jobs and twenty probes.

```bash
python3 -c 'import numpy as np; np.show_config(); np.show_runtime()'
python3 -u -m experiments.stable_echo
python3 -u -m experiments.walker_magnetized_plasma_cleanroom --workers 2
```

**[MC](../runs/2026-12-28_data_availability.md#reproduction).** Use a fresh output directory and run each stage separately. Preserve the exit status and raw records even if the timing check fails. Run the audit on all three complete streams. An audit that confirms a failed gate can itself exit successfully. A new cost run measures the current machine.

```bash
out=$(mktemp -d) || exit 1
python3 -m experiments.data_availability owner > "$out/owner.jsonl"
python3 -m experiments.data_availability hide > "$out/hide.jsonl"
cost_status=0
python3 -m experiments.data_availability cost > "$out/cost.jsonl" || cost_status=$?
printf 'Cost exit %s\n' "$cost_status"
python3 -m experiments.data_availability_audit "$out/owner.jsonl" "$out/hide.jsonl" "$out/cost.jsonl"
```

**[MD](../runs/2026-12-28_walk_reaction.md#reproduction-and-scope).** Save the forecast before evolution. Compare the printed forecast digest, both XB-9 histories and all four joint transcripts with the [run table](../runs/2026-12-28_walk_reaction.md#reproduction-and-scope). The six hashes cover selected accounts. Read the printed primary, obstruction and companion decisions even if the program exits normally.

```bash
forecast=$(mktemp) || exit 1
python3 experiments/walk_reaction.py forecast > "$forecast" || exit 1
cat "$forecast"
python3 experiments/walk_reaction.py all
python3 -m pytest -q tests/test_{stable_echo,stable_echo_oracle,walker_magnetized_plasma_cleanroom,data_availability,walk_reaction,dipole_recoil,reaction_forecast,reaction_green}.py
python3 -m pytest -q tests/test_docs_match.py
```

**What did Claude reproduce?** The [verification note](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md) records **153 passes** in the eight new test files and **eight passes** in the documentation suite for that integration. The tests and the scientific verdicts answer different questions.

| Rerun | What matched | Limit |
| --- | --- | --- |
| [MA](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L8) | All verdicts and the structure of all 212 lines. | On 101 lines the last digits differed. The largest relative difference above 10⁻¹⁰ was 4.9 × 10⁻¹³. The output hashes differ. |
| [MB](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L9) | All ten scored final hashes matched the reference, public implementation and original table. The twenty probes reported zero differences. | No optical rescore. |
| [MC](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L10) | Every fixed-fraction owner count and bound, including 135, 455 and 1,324 hits at side 1,024. | The note reports the owner phase only. Use the original [missing-pair counts](../runs/2026-12-28_data_availability.md#b-missing-logical-chunks) and [timings](../runs/2026-12-28_data_availability.md#registered-process-cpu-in-ms). |
| [MD](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L11) | All six transcript digests and all three decisions. | The [original runner history](../runs/2026-12-28_walk_reaction.md#execution-record-and-repairs) distinguishes the first separate runs from the later reporting change. |

##### Checking the December 28 afternoon results

Use [35308bc](https://github.com/ChapmIndustries/simulation-theory/tree/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a) for NA, NB and NC. The authors report local freezes. These hashes identify the files. They provide no independent timestamp. The [XB-13 record](../runs/2026-12-28_massive_walker.md#reproduction) documents an early integer-width repair and a corrected rejection test. The [NB record](../runs/2026-12-28_nb_recoil.md#scope-of-independence) separates the frozen reference from the later comparison code.

| Source | SHA-256 including the file’s final newline |
| --- | --- |
| [NA plan](../runs/2026-12-28_massive_walker_REGISTRATION.md) | `bf3e941065fa76fa19c305343ef5d8dc1e5905c59f02f68a1a113b1a82083632` |
| [NB plan](../runs/2026-12-28_nb_recoil_REGISTRATION.md) | `4530c1bdd5d64f72f3e938a956115daa3deac4c6201f511b87f41e788eb2d959` |
| [NB reference](../impl/dipole_recoil_ref.py) | `d316f34f68c5bc496fc7a9463741a039f42ed91170e2848d3fe12bc18b7a4ef2` |
| [NC-A plan](../runs/2026-12-28_publication_REGISTRATION.md) | `1efd15572616ece5c0dda12c9ad3c71cb7d7b007fa2d67121b4debf2f101b786` |
| [NC-B plan](../runs/2026-12-28_watcher_incentives_REGISTRATION.md) | `45f032e164005a75616557bd83de8bec5b9a313ecb94991796fee9af4dd29748` |

From the repository root in Bash, check the hashes first. Run [the new packet](../runs/2026-12-28_massive_walker.md#reproduction) and [the independent XB-12 comparison](../runs/2026-12-28_nb_recoil.md#reproduction) separately. For the original settings use CPython 3.12.16, NumPy 2.3.5 and pytest 9.2.0.

```bash
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONHASHSEED=0
sha256sum runs/2026-12-28_{massive_walker,nb_recoil,publication,watcher_incentives}_REGISTRATION.md impl/dipole_recoil_ref.py
python3 -u experiments/massive_walker.py forecast
python3 -u experiments/massive_walker.py all
python3 -u tests/test_massive_green.py
python3 -u experiments/walk_reaction.py forecast
python3 -u experiments/walk_reaction.py all
python3 -u experiments/nb_recoil.py all
```

Compare the [eight new account digests and two compatibility digests](../runs/2026-12-28_massive_walker.md#controls-and-accounting) with the matching histories. NB uses [different encodings](../runs/2026-12-28_nb_recoil.md#terminal-receipts) for its 14 terminal pairs. Check the comparisons at intermediate ticks as well. An account digest alone cannot certify every field value.

For [publication](../runs/2026-12-28_publication.md#correctness-and-reproduction) and [incentives](../runs/2026-12-28_watcher_incentives.md#reproduction), save each stream separately. Run the timing job alone. The audit checks agreement with the supplied records. Even a successful audit can confirm a missed time limit, so read the printed decisions and keep the publication exit status.

```bash
out=$(mktemp -d)
publication_status=0
python3 -m experiments.publication_cost > "$out/publication.jsonl" || publication_status=$?
printf 'publication exit %s\n' "$publication_status"
python3 -m experiments.watcher_incentives crossover > "$out/crossover.jsonl"
python3 -m experiments.watcher_incentives trials > "$out/trials.jsonl"
python3 -m experiments.watcher_audit "$out/publication.jsonl" "$out/trials.jsonl" "$out/crossover.jsonl"
python3 -m pytest -q tests/test_{massive_walker,massive_green,nb_recoil,watcher_incentives}.py
```

For [hydrogen and water](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md#reproduce) use a separate checkout of [2864ae4](https://github.com/ChapmIndustries/simulation-theory/tree/2864ae48a46026c9decdc298adcf6996fdba89e1). The [setup](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L23-L45) specifies two seeds for each start at 30 Å. The [follow-up](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L67-L90) uses only the paired start at 38 and 48 Å. Keep the boxes separate when summarising. The [runner](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/experiments/reactive_md_hydrogen.py) keys results by start and seed, which repeat across boxes.

##### Checking the December 28 evening results

Use the [collected revision](https://github.com/ChapmIndustries/simulation-theory/tree/3ebfda1ffbbb368444404d12f92e9cf671355626) for the files below. The authors recorded the plans locally. Matching a digest identifies the bytes and supplies no independent timestamp. The references in the last column give the commands, checks and limits.

| Frozen input | SHA-256 of the recorded plan | Reproduction notes |
| --- | --- | --- |
| [OA · RM-2](../runs/2026-12-28_reactive_md_rm2_REGISTRATION.md) | `e62c4ca058fd8c0602cc29bdcdad09d1d40acb76df756f7f2738b8f4b1ab439e` | [Geometry, hot run and equilibrium arms](../runs/2026-12-28_reactive_md_rm2.md#reproduction-and-scope) |
| [OB · independent comparison](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/handoff/raw/2026-12-28e/OB-handoff_ChatGPT_2026-12-28e.txt#L7-L56) | `1f879c74468673e0e062059b9a88108d5160094b15bfb6d35bfd2f4298ac15c9` | [Original comparison and full difference record](../runs/2026-12-28_reactive_md_cleanroom.md#reproduction-and-complete-difference-record) |
| [OC · XB-14](../runs/2026-12-28_near_far_REGISTRATION.md) | `458cbdc7930453972e2d658cb72925f61c55c320bf68fcfd9060fda5dcaee331` | [Forecast before trajectories, then controls](../runs/2026-12-28_near_far.md#reproduction) |
| [OD · coded square](../runs/2026-12-28_availability_square_REGISTRATION.md) | `7a37599df15bd88e4a005b8849827fa5c700a1c1d3ec6d6e5179e0d917986df5` | [Runner and targeted tests](../runs/2026-12-28_availability_square.md#reproduce) |

- **OA.** The [collision plan](../runs/2026-12-28_rm2_collision_plan.md) followed the hot run. Its [separate hash](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay) is `6b1d8cf7884ada281618ba2c549f59426bb407e8232f3f3587907bdeea4c52e7`. Compare the original cross energy before looking at the synchronized replay.
- **OB.** The plan is embedded in the [archived handoff](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/handoff/raw/2026-12-28e/OB-handoff_ChatGPT_2026-12-28e.txt#L7-L56). Hash the plan body with its final LF, excluding the fences. The [run note](../runs/2026-12-28_reactive_md_cleanroom.md) records a separate digest for the frozen implementation. The initial equality assertion is now a strict expected failure. Use the documented `--runxfail` option to expose it. Matching the recorded discrepancies is a regression check.
- **OC.** Read the physics decision in the [scoring output](../runs/2026-12-28_near_far.md#reproduction). Process success alone cannot determine the verdict. The [authors corrected the order of subtraction](../runs/2026-12-28_near_far.md#independent-checks-and-limitations) for the static rings, reran the affected cases and found unchanged ledger hashes. The echo test has its own decision.
- **OD.** Compare [the draws and paired message checks](../runs/2026-12-28_availability_square.md#equal-sample-counts) separately. The [targeted suite](../runs/2026-12-28_availability_square.md#reproduce) omitted a legacy registration test. Its results describe this selection only.

##### Checking the PA to PD results

Use the [collected revision](https://github.com/ChapmIndustries/simulation-theory/tree/5c8f0ea85220430b4f74cada02fbdcf71232685d) for the following files. Each SHA-256 identifies the bytes of the linked file, including its final newline where present. The authors describe local pre-run commitments. The hashes alone supply no independent timestamp. [Claude’s PA–PD verification](reviews/VERIFY_PA-PD_Claude_2026-12-29.md) reproduced RM-3 PASS, RM-H₂O FAIL and XB-15 PASS. It records the guard tests separately from the 96-trajectory comparison, which he did not repeat. [His checks of two UB findings](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md#claude-verification-2026-12-29) concern those tests alone.

| Local record | SHA-256 | How to interpret the check |
| --- | --- | --- |
| [PA · v0.1.1](../runs/2026-12-28_reactive_md_pa_REGISTRATION.md) | `30520d2301ec27181fb819e376344d9ffedc30cd9355f5f821cac38def3ff807` | Use [the named differential test](../tests/test_reactive_md_guards.py) with the exact widths. Retain OB’s failed printed-width test. |
| [PB · collision diagnosis](../runs/2026-12-28_rm3_diagnostic_plan.md) | `5b2b3bc426965c5ee2ab8f0df4d5e29b003c027c544ecd207eb185801e2daebd` | [Revisit the known collision](../runs/2026-12-28_reactive_md_rm3.md#why-the-hot-trajectory-failed) separately from the full runs. |
| [PB · RM-3](../runs/2026-12-28_reactive_md_rm3_REGISTRATION.md) | `63d9e30545692cfaa880be4b56d6f26dfee6216176e5a3b048acaf8c3293b872` | [Match physical time](../runs/2026-12-28_reactive_md_rm3.md#reproduce-from-repository-root). Save the insertion prediction before the independent census. |
| [PC · design](../runs/2026-12-28_rm_h2o_REGISTRATION.md) | `d78c3a22a77140e4781b43fa9fb820cf4655457f8ee39504eab74828a2f3bb6c` | [Check fast and reference paths](../runs/2026-12-28_rm_h2o.md#engineering-evidence) separately from the product forecast. |
| [PC · numerical forecast](../runs/2026-12-28_rm_h2o_forecast.json) | `bb116cbc3fe9a6709154ea18315b5d563dfa24c5310efbf4da1be9f31d8b1c5f` | Fixed after sampling and before dynamics. [Replay in a separate checkout](../runs/2026-12-28_rm_h2o.md#reproduce) because the runner writes the trajectory file. |
| [PD · XB-15](../runs/2026-12-28_free_recoil_REGISTRATION.md) | `f381731ce9b655239b7cbef1fd2d4a193029c20c33f0ad3cb04ec0fe89fcaead` | [Run the independent forecast first](../runs/2026-12-28_free_recoil.md#verification-and-reproduction). Compare the moving source and the short pulse with their respective predictions. Keep the neutral and frozen controls separate. |

The [prior collection](#checking-the-december-28-evening-results) preserves the earlier chemistry and confined-walker tests. The [PE documents](https://github.com/ChapmIndustries/simulation-theory/blob/5c8f0ea85220430b4f74cada02fbdcf71232685d/docs/ROADMAP.md) described PA–PD as open at their earlier cutoff. [Version 1.0.48](#changes-in-v1048) recorded their decisions.

##### Checking the QA to QD results

The [collected revision](https://github.com/ChapmIndustries/simulation-theory/tree/d17d6736d990cbc0e51366a867e35a068f46c80a) contains the following plans and the separate RM-5 forecast. These are local commitments. SHA-256 identifies the file bytes and gives no independent timestamp. [Claude’s subsequent verification](reviews/VERIFY_QA-QD_Claude_2026-12-29.md) confirmed the four decisions and the expected nonzero XB-16 score exit.

| File | SHA-256 | What to compare |
| --- | --- | --- |
| [QA · RM-4](../runs/2026-12-29_reactive_md_rm4_REGISTRATION.md) | `eb7b46f01f213110801b12797e1e91105e9889bf31e618c33cd7d1a58f152082` | [Check](../runs/2026-12-29_reactive_md_rm4.md#admission-and-reversibility) the child roots in order, integer extrema and both sampling schedules. CPU time varies. |
| [QB · RM-5 design](../runs/2026-12-29_rm5_REGISTRATION.md) | `b7a381e1ac6298116294e59d1ccced4b5d52c9be1009d3bb55355c4c05e92627` | [Replay](../runs/2026-12-29_rm5.md#verification-and-reproduction) both keys, 291229 and 291230. The first writes the explorer file. Use a scratch copy. |
| [QB · numerical forecast](../runs/2026-12-29_rm5_forecast.json) | `7bb46ff527d037260749d3a56e63cc76d4521d6098e8214c3997c09777c9b3e5` | This second commitment preceded the dynamics. Compare the eight means over all late ticks. The [movie](../runs/2026-12-29_rm5.json) samples only a few frames. |
| [QC · RM-6](../runs/2026-12-29_reactive_md_rm6_REGISTRATION.md) | `9fb243e5c72b02e59c7f050a920ee548453d498d45151d4000ef22e68a6ce1cc` | [Compare](../runs/2026-12-29_reactive_md_rm6.md#integrity-engineering-and-reproduction) both starts, three grids, all pair cases and the 512-step trajectory. |
| [QD · XB-16](../runs/2026-12-29_xb16_momentum_ledger_REGISTRATION.md) | `425abf1b9ce036d654e846a9aa8e5b029dc5128501f7801392627629c68a8e2d` | [Replay then score](../runs/2026-12-29_xb16_momentum_ledger.md#reproduction-and-audit-limits) in a fresh directory. The scorer returns 1 for a missed prediction. Inspect group 2 separately from the balance checks. |

The [experiment index](#experiment-index) links the five new programs. The original XB-15 transcripts cover the scalar and current records. XB-16 supplements those comparisons with exact boundary checks at every step and sampled sums over the entire grid.

##### Checking the December 29 follow-ups

The [collection](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db) contains these seven local plans and two numerical forecasts. SHA-256 identifies the bytes, with no independent timestamp. RM-7 fixed the numerical forecast before the trajectories. RM-9 specified separate forecast and trajectory calculations under one plan. XB-17 revisits known waves. SC checks an independent implementation on known fixtures. The second O–O minima in RM-10 came from later analysis.

| Local plan or input | SHA-256 | What to compare |
| --- | --- | --- |
| [RA · RM-7](../runs/2026-12-29_rm7_REGISTRATION.md) | `26d8f7ed2978d358a92d5d95a629f6d8b1fe0d1db9489ce11c63a950a4caadaf` | [Keys 291207 and 291208](../runs/2026-12-29_rm7.md) and [frames](../runs/2026-12-29_rm7.json) |
| [RA · forecast](../runs/2026-12-29_rm7_forecast.json) | `24d0b1cbebf032a001bf1c9f0db4a19a0a6a915562c01929194ee7780e9e3f7b` | Compare the ten count bands with the window means. |
| [RB · RM-8](../runs/2026-12-29_reactive_md_rm8_REGISTRATION.md) | `93e093f4e5a9ee9199687f68f4b72be7a3303208fbfcad1d0f2efd228dfcfdff` | [Compare both energy grids](../runs/2026-12-29_reactive_md_rm8.md) and time the controls separately. |
| [RD · XB-17](../runs/2026-12-29_xb17_first_impulse_REGISTRATION.md) | `c93bdeeb92e83a1a68ffbf989441869e219cd39f719bdf4973aeae978f7037ca` | [Check both components](../runs/2026-12-29_xb17_first_impulse.md) and neutral controls. |
| [SA · RM-9](../runs/2026-12-29_rm9_REGISTRATION.md) | `7d60484b6c0fbd00f7c7ddc96718f37e3ff03f46cc6a63c7942a62d81bf21c81` | [Run record](../runs/2026-12-29_rm9.md), [R](../runs/2026-12-29_rm9_R.json), [P](../runs/2026-12-29_rm9_P.json) and [receipts](../runs/2026-12-29_rm9_receipts.json) |
| [SA · forecast](../runs/2026-12-29_rm9_forecast.json) | `9434690e4edb2641c3618ee57e334c8188d5bc9a9bd097cfc4a54626ad5538e2` | 1,500 K and 1,200 K static calculations. Only 1,500 K had a dynamical hold. |
| [SB · RM-10](../runs/2026-12-29_reactive_md_rm10_REGISTRATION.md) | `5594b1590510d049596cdee714c892a4408d90abe724a19386505ddc5f40a15f` | [Check calibration, paired boxes and signed changes](../runs/2026-12-29_reactive_md_rm10.md) separately. |
| [SC · second implementation](../runs/2026-12-29_sc_clean_room_REGISTRATION.md) | `7a90c2d8f9852f77769d6eabb9131acc8cee9c8ebd48f6cfa93d33d063c46406` | [Compare six streams](../runs/2026-12-29_sc_clean_room.md) against the pinned rules. |
| [SD · QuantumH2](../runs/2026-12-29_quantum_h2_REGISTRATION.md) | `d89736179652a7dfbf368441f3b9d706735646613ac93e578e84edc032963a35` | [Reproduce the electronic comparison](../runs/2026-12-29_quantum_h2.md#reproduction) offline. |

[Claude’s RA–RD report](reviews/VERIFY_RA-RD_Claude_2026-12-29.md) reproduced RM-7 apart from CPU timings, the five RM-8 summaries and the XB-17 replay. It records 176 passing tests. It also records an earlier RC comparison of v0.1 bath and v0.4 gas as a chat report without collected files. Keep that claim separate from SC. The [SC note](../runs/2026-12-29_sc_clean_room.md) preserves output hashes from the original comparison. A documentation check can verify the records without simulating these trajectories again.

##### Checking the chemistry follow-ups

[TB–TD](https://github.com/ChapmIndustries/simulation-theory/tree/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2) recorded the earlier cooling, circuit and replay studies. Use [aa725ef](https://github.com/ChapmIndustries/simulation-theory/tree/aa725ef34d509fe607f9554555cfdb56356916d7) for the RM-11 port and VA–VD. The SHA-256 digests identify local plans. They supply no independent timestamp. Keep the RM-9 replay and path scan separate from the RM-12 decision.

| Study | SHA-256 of the plan | Record to check |
| --- | --- | --- |
| [TA · RM-11](../runs/2026-12-29_reactive_md_rm11_REGISTRATION.md) | `669ed1c5046abda84efe6eb18914ff7df4830b106d721f875e98d68c5cea022a` | [Original targets](#what-kept-the-ho2-count-high) and [VA replay](#rm-11-source). |
| [TB · RM-12](../runs/2026-12-29_rm12_REGISTRATION.md) | `0177e1bac4661c1e9434757e490bb5e0e620c510eec5a00d6044e9b182da382e` | [Receipts](../runs/2026-12-29_rm12_receipts.json) and [file guide](../runs/2026-12-29_rm12.md#reproduction-and-file-guide). Compare each key separately. |
| [TC · QuantumH2 v0.2](../runs/2026-12-29_quantum_h2_v02_REGISTRATION.md) | `2fd91d40e2e288bb88537a8a408e78263e6e5ba799ebaf412ba6badaddf4b2a7` | [Forecast](../runs/2026-12-29_quantum_h2_v02.md#forecast). The offline option `--tc` selects two qubits. The default still runs the original draft. |
| [TD · software replay](../runs/2026-12-29_td_REGISTRATION.md) | `303143d173d867e6e7e76d80f7b78f64bfd87a882d77b7476db3c05cc3a884d3` | [Comparison procedure](../runs/2026-12-29_td.md#reproduction) and [retired paths](ARCHIVE.md#chemistry-laws-on-29-december-2026). |
| [VA · RM-13](../runs/2026-12-29_rm13_REGISTRATION.md) | `d62c144335736bdecf7c37121ed327c371b7271ad48bb695e56f41b0c1f27455` | Compare [path heights](../runs/2026-12-29_rm13.md#what-the-seven-numbers-measure), [history digests](../runs/2026-12-29_rm13.md#digests) and the paired gas counts separately. |
| [VB · RM-14](../runs/2026-12-29_rm14_REGISTRATION.md) | `7c68a9b740d2cdc42c048a835a5ee98dd887e99f22060b7e57f5090ecf6856a1` | [Scores and hashes](../runs/2026-12-29_rm14_results.json), [nine runs](../runs/2026-12-29_rm14_cells.tsv) and [data guide](../runs/2026-12-29_rm14.md#7-verification-and-reading-the-files). |
| [VC · QuantumHeH v0.1](../runs/2026-12-29_quantum_heh_REGISTRATION.md) | `fbfe1ca57813ef229768b32347e1deb050565f3f0528258fd481d38ad88a403b` | [Molecular check and offline forecast](../runs/2026-12-29_quantum_heh.md#verification-and-reproduction). Hardware on hold. |
| [VD · UJ tests](../runs/2026-12-29_vd_REGISTRATION.md) | `3857a7311b2bbed3a53aa1fb2ec0da0efdf946918bfa1bd40c07b0e18fea05a2` | [Regression coverage](#which-errors-do-the-new-tests-catch). The plan also describes a historical comparison. |
| [WA · RM-15](../runs/2026-12-29_rm15_REGISTRATION.md) | `238d4351822739e9e787a998705ced50617279bc1541627b1751b2a11ce1b0a4` | [Launch counts](../runs/2026-12-29_rm15_plan.tsv), [primary rows](../runs/2026-12-29_rm15_primary_raw.tsv), [rates](../runs/2026-12-29_rm15_rates.tsv) and [replay procedure](../runs/2026-12-29_rm15.md#reproduction-and-audit-trail). |
| [WA · extra sample](../runs/2026-12-29_rm15_precision.tsv) | `c5affbbae41b9c26c38ff90a35f21b8c28c73d1701b40edef8b632d00293baf8` | [Separate draws](../runs/2026-12-29_rm15_precision_raw.tsv) selected after the primary comparison. Keep [combined results](../runs/2026-12-29_rm15_precision_results.tsv) exploratory. |
| [WC · QuantumHeH v0.2](../runs/2026-12-29_quantum_heh_wc_REGISTRATION.md) | `ac8dab87a742ebc005d702b4df687ae902aba5236e95facd64b838916796d92a` | [Offline replay and stream hashes](../runs/2026-12-29_quantum_heh_wc.md#reproduction). Use the packaged snapshot, the `--wc` option and a fresh output directory. |
| [WB · RM-16](../runs/2026-12-29_rm16_REGISTRATION.md) | `485906e21a1c0f0fb224b06e4d83ae044535374986bd1c64ac7fad6c91be9d75` | [Paired trials](../runs/2026-12-29_rm16_trials.tsv) and [box summaries](../runs/2026-12-29_rm16_summary.tsv) have different units of observation. |
| [XA · RM-17](../runs/2026-12-30_rm17_REGISTRATION.md) | `b96e3ba6eac5ee06b2a5a259b5b25b568885278aae4f1f9e5bd025a9d97ae9e2` | [Paired counts](../runs/2026-12-30_rm17_pairs.tsv), [rates](../runs/2026-12-30_rm17_rates.tsv) and [geometry](../runs/2026-12-30_rm17_geometry.tsv). |
| [XB · RM-18](../runs/2026-12-30_rm18_REGISTRATION.md) | `884c98e26262f4bcba63993bf8528f26ee93406df365fa835ac0dd3d5785ae83` | [Spells](../runs/2026-12-30_rm18_spells.tsv), [temperatures](../runs/2026-12-30_rm18_temperatures.tsv) and [results](../runs/2026-12-30_rm18_results.json). |
| [XD · independent QCT](../runs/2026-12-30_xd_REGISTRATION.md) | `7092ebf20e647deb388c238cdcd2b14729d72d4faa5a167e727355418462a6c0` | [Per-key comparison](../runs/2026-12-30_xd_detail.tsv). The extra six examples are deliberately selected. |
| [XC · WE-AB-3](../runs/2026-12-30_gauge_walk_hw3_REGISTRATION.md) | `d00c957f287a341e5f11735e0eef7c7ccf1dd7e5fd5d2ee445b881cecd3a1208` | [Manifest and packet fingerprints](../runs/2026-12-30_gauge_walk_hw3.md#evidence-and-reproducibility) identify the offline evidence. No hardware approval. |
| [YD · UP tests](../runs/2026-12-30_yd_REGISTRATION.md) | `3a095011d0ac2c87cde693dac90e2a5976bf0ddcb112f0e6dc9550603f756869` | [Python tests](../tests/test_rm15.py) for the four missed changes. |
| [YA · RM-19 protocol](../runs/2026-12-30_rm19_REGISTRATION.md) | `c92ae475f4bc62865b13f4dac893b313decc7702278e031e4a53c734f777c4be` | [TRANSFER replay](../runs/2026-12-30_rm19_residence.tsv) before the new law was fixed. |
| [YA · COUPLED law](../runs/2026-12-30_rm19_LAW.md) | `59a1edcd06edeb192de6bfefc09ba32759009271187b8a5f5ce8396748ad378e` | [Rate comparisons](../runs/2026-12-30_rm19_rates.tsv) and [decision](../runs/2026-12-30_rm19_gate.tsv). Use the [corrected chain count](../runs/2026-12-30_rm19.md#what-happens-after-the-short-deadline) for the descriptive analysis. |
| [YB · RM-20 on Drive](https://drive.google.com/file/d/1mUVfHj9EAQT7l7WhA2PZdtwIws-z04FF/view?usp=drivesdk) | `2d4d223b468fdfd5f39a3820f020a2c113e667dfea96c4d9f904c5dff1c08ba9` | In the handoff, see `runs/2026-12-30_rm20_channel6.tsv` and `runs/2026-12-30_rm20_argon.tsv`. |
| [YC · offline and matched launches](../runs/2026-12-30_yc_REGISTRATION.md) | `1638c3b19793890e8901acbbad98872af19fc3c568ff07618e9faff818d8188a` | [Independent circuit output](../runs/quantum/2026-12-30_yc.json) and [keyed comparisons](../runs/2026-12-30_yc_detail.tsv). |
| [YC · same-tick check](../runs/2026-12-30_yc_native_REGISTRATION.md) | `3232b30ce7edcd35cc2377a68667a20f702945f2347a277980ec3a8e21b065c2` | The [compiled diagnostic](../runs/2026-12-30_yc_native.tsv) compares states at XD’s stopping tick. The later [observer diagnosis](../runs/2026-12-30_yc_observer_REGISTRATION.md) followed inspection of the discrepancies. |

**What did the collection check establish?** At [0cdfbb2](https://github.com/ChapmIndustries/simulation-theory/tree/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a), [Claude](reviews/VERIFY_WA-WE_Claude_2026-12-30.md) checked all 35 delivered file hashes. The two RM-15 reruns matched every one of the 46,470 primary and 25,980 additional rows by law, case, temperature and index. The primary sorted-row SHA-256 was `39b7a18923ba26c7fde8fa7fbffefd1048cd94246f08e9149fabfcdb96c22c10`. Shared calculations mean that 46,470 rows represent 35,099 distinct primary integrations. Replaying those starts checks repeatability without adding trials.

For WC, Claude recorded 24 passing tests and three skips after fixing a test that assumed an optional package was installed. The [512-job result](../runs/2026-12-29_quantum_heh_wc.md#registered-results) comes from the offline study. Claude also checked the WE documents against the repository. [WB and WD](reviews/VERIFY_WA-WE_Claude_2026-12-30.md#not-collected) were outside that collection. The [subsequent RM-16 record](#did-the-original-molecules-return) now includes the plan, paired trials and box histories.

**What did TD combine?** One [heat_bath.py](../src/simtheory/contracts/heat_bath.py) holds the constant and scheduled rules and the paired starting states. Each law keeps its own parameter order, draws and identifiers. The [forecast module](../src/simtheory/bath_forecast.py) selects RM5, RM7 or RM9 separately from the ledger. The [reactive_md package](../src/simtheory/contracts/reactive_md/__init__.py) provides `BOND_ORDER` and shares [block handling](../src/simtheory/contracts/reactive_md/blocks.py) across `SYNCHRONIZED`, `ADAPTIVE` and `PEROXIDE`. [Coordination terms](../src/simtheory/contracts/reactive_md/coordination.py) still distinguish the peroxide law. The [archive](ARCHIVE.md#chemistry-laws-on-29-december-2026) identifies all 14 retired paths at `ada99f7`. Published measurements retain their original implementations.

**What matched?** The [replay](../runs/2026-12-29_td.md) covered 65,536 blocks in each of four RM-4 cases, both seeds of RM-5 and RM-7 through tick 4,096, the first 16 RM-8 mixture blocks and both RM-9 starts through tick 8,192. The TD handoff reports 11 matching records and three byte-identical regenerated forecasts. These checks preserve earlier results within their stated ranges. [Claude’s integration check](reviews/VERIFY_TA-TE_Claude_2026-12-29.md) also matched the block and bond records of all six RM-12 runs, the earlier transfer scan and the QuantumH2 v0.2 forecast. Replaying the same starts adds no independent measurement of water formation.

##### RM-11 source

TA’s original report in `TA-handoff_ChatGPT_2026-12-29d.txt` gives the [RM-11 counts](#what-kept-the-ho2-count-high) and the long sequences of repeated sightings. Its run-note body has SHA-256 `d7171d5e5c33550144ed26d9b46470777fd6eddbd9b5ed60074d4f2dcd7eefb0`. The [v0.8 contract](contracts/CONTRACT_ReactiveMD_v0.8.md), [shared implementation](../src/simtheory/contracts/reactive_md/coordination.py) and [original plan](../runs/2026-12-29_reactive_md_rm11_REGISTRATION.md) are in this checkout.

VA’s [historical replay](../runs/2026-12-29_rm13.md#isolated-molecules-and-historical-replay) reproduced the isolated molecules, path scans and angle checks. [All eight progress records and 22 final fields](../runs/2026-12-29_rm13.md#digests) matched apart from timing. The v0.8 water and HO₂ values in RM-13 were known replay targets. The new prediction concerned the change under v0.9.

##### Which errors do the new tests catch?

[Grok UJ](reviews/REVIEW_SA-SD_UJ_Grok_2026-12-29.md) listed 11 changes that individual test runs had missed or skipped. The [VD plan](../runs/2026-12-29_vd_REGISTRATION.md#uj-probes) separates ten changes that affect behaviour from one control that merely adds zero. The [collection record](https://github.com/ChapmIndustries/simulation-theory/commit/aa725ef34d509fe607f9554555cfdb56356916d7) reports the fixes. The tests now check the following results directly.

| UJ cases | What must stay the same |
| --- | --- |
| 5, 6 | [Atom totals](../tests/test_bath_forecast.py) accept a discrepancy just inside the tolerance and reject one just outside it. |
| 9, 11, 20 | [HO₂ and H₂O₂ energies](../tests/test_reactive_md_peroxide.py) agree in integer units at fixed atom positions. |
| 13, 14 | An [independent calculation](../tests/test_sc_clean_room.py) produces the expected receipt for a step with a coasting atom. |
| 15, 22 | [Length and energy conversions](../tests/test_h2_curve.py) retain the specified constants even when rounding would hide the change in a plot. |
| 18 | [Both RM-9 starting states](../tests/test_rm9.py) give the published digests even without the compiled extension. This check had been skipped. |

These checks protect the software against specific changes. The [additional replay procedure](../runs/2026-12-29_vd_REGISTRATION.md#td-identity) describes what to compare. The earlier [TD report](../runs/2026-12-29_td.md) remains the result record for that comparison.

##### Running on a smaller computer

Run one command at a time. For example, in a Unix shell at the repository root, use `PYTHONPATH=src:. ST_WORKERS=1 python experiments/walk_radiate9.py`. The [worker guide](EXPERIMENT_WORKERS.md) gives the PowerShell equivalent and lists the five supported scripts. With one worker the [scheduler](../src/simtheory/experiment_workers.py) runs all cases in the calling process. The grid, number of steps, checks and printed order stay the same. The largest case still has to fit.

| [HA measurement](../runs/2026-12-27_lowmem_landau7_move.md) | Default peak MiB | One worker, peak MiB | Reduction |
| --- | ---: | ---: | ---: |
| XB-9 radiation | 1,405.98 | 507.71 | 63.9% |
| FB crossed-field comparison | 498.84 | 279.54 | 44.0% |
| EA wave growth | 742.87 | 129.57 | 82.6% |

The measurements sum resident memory across each program and its children at each sample. They can count shared pages twice or miss short peaks. The shared Linux host had about 9.8 GiB. These figures establish neither a 2 GiB guarantee nor a speedup. The other two supported scripts already tested deliberate changes one at a time by default.

Five XB-7 preparation functions moved into [walk_landau7.py](../src/simtheory/walk_landau7.py). XB-9 now gets the packet and angles from that same module. [HA](../runs/2026-12-27_lowmem_landau7_move.md#code-review-and-controls) matched all 42 planned outputs byte for byte before and after the change. The five one-worker runs and two extra two-worker checks matched too. The twelve sets of deliberately changed programs caught all 314 changes. These checks preserve the scientific verdicts, including the failures.

##### Implementation checks and reviews

**TA sample and boundaries.** The [comparison](../tests/test_lattice_em_differential.py) draws fields from −50 through 50 and counts from 0 through 4 for seeds 20261225 through 20261244. The [independent program](../impl/lattice_em_ref2.py) was written and hashed locally from the contract before inspecting the engine. The 20 starting roots and 2,000 post-tick roots, in seed then tick order, give SHA-256 `e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a`. This is a digest of 2,020 raw roots, with each trajectory counted once.

The [TA review](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md) covers the earlier revision `5eb2f00`. To check the boundary cases below, use its five inputs, let each implementation step independently, and include both stepping and hashing in the overflow check. For the array path supply the successor tick when rebuilding the state. The table separates the earlier findings from the current behaviour.

| Input or issue | Earlier finding | Behaviour at `e9f3389` |
| --- | --- | --- |
| Alternating vertical field ±2⁶² | A difference wrapped before division by four | All three roots agree. The [array path](../src/simtheory/contracts/lattice_em.py) falls back to exact arithmetic near the limit. |
| Horizontal field −2⁶³ with both signs at one node | Its positive opposite cannot fit in a signed 64-bit word | All three roots agree. The two tokens move in opposite directions. |
| Final field or count too large | The implementations could publish different outcomes | All three reject both examples. The project engine checks shape, range and counts. |
| Tick 2⁶³ − 1 in vacuum | At [`93e00cb`](https://github.com/ChapmIndustries/simulation-theory/tree/93e00cb7e85c28c54c7e22994297c171cf6225e2) the project accepted another tick | The [v0.1](contracts/CONTRACT_LatticeEM_v0.1.md) header limit is now enforced. The project and independent full steps [both reject](../tests/test_lattice_em_differential.py) the successor at 2⁶³. |
| Magnetic field 2³² on one face, other values zero | The array shadow energy wrapped to zero | Multiplying after widening gives 2⁶⁶. |

**Rule details that matter.** For each available sign, multiply the outward fields by that sign and choose the first maximum in east, north, west, south order. Require that signed score to reach 2. A threshold of 1 could cause a token to return along its own field if that direction wins. A return would depend on the other links. Arrivals cannot be spent until the next tick. The [directed examples](../tests/test_lattice_em_differential.py) cover the two-cell dependency, all 7⁴ small outward field tuples and two different parents with one child. The conservative border for t ticks is 2t. TA also derives a tighter t + 1 bound for the five v0.1 grids before wraparound, excluding global acceptance. We use the conservative allowance for drift and undriven v0.2 plasma.

**Adversarial review.** In [SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md), Grok reports that all six intentional changes at `5eb2f00` caused test failures. They changed the rounding convention, update order, horizontal current sign, tie order, periodic shift or vertical electric update sign. Grok also reports reproducing the v0.1 wave, pulse and capacitor results. TA’s extreme-value cases lay outside that evidence.

The following reviewer ratings apply to the earlier work named in each record. They cover different questions. None rates the revised code, these documents or the project as a whole.

| Review and source | Scope | Reported ratings out of ten |
| --- | --- | --- |
| [ChatGPT TA](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md#scores-for-the-pinned-draft-and-engine) | v0.1 text and engine at `5eb2f00`, before the arithmetic changes | Clarity 8, correctness 6, tests 7, overall for that review 7 |
| [Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md) | v0.1 at `5eb2f00`, as summarised by Claude | Contract 9, code 9, tests 9, physics claims 8 |
| [Gemini SG](../handoff/reviews/RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25.md) | v0.1 physics, subject to [Claude’s correction](../handoff/reviews/NOTE_Gemini_SG_spotcheck_2026-12-25.md) on reversal | Physics correctness 9 |
| [Grok SH](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/reviews/REVIEW_PR108_Grok_SH_2026-12-25.md) | PR 108 at `93e00cb`. Repeated the slab and static walk. All 12 deliberate changes triggered test failures. | **WHOLE 9/10** |
| Gemini SI, [ratings recorded in VD](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/briefs/BRIEF_VD_Docs_ChatGPT_2026-12-25.md) | PR 108 plasma and static walk. Recalculated both oscillation frequencies and the 12 pairs of detector weights. | **Physics 9/10, honesty 9.5/10** |
| [Grok SJ](../handoff/reviews/REVIEW_PR109_Grok_SJ_2026-12-25.md) | PR 109 at `e9f3389`. Repeated the four experiments and reported that the tests detected all 20 deliberately introduced changes. | **WHOLE 9/10** |
| [Grok SL and Claude’s check](../handoff/reviews/REVIEW_PR110_Grok_SL_2026-12-25.md) | PR 110. Grok reproduced the magnetic and local replay results and reported 16 of 19 deliberate edits caught. Claude could not reproduce the three reported survivors. | **WHOLE 8/10, tests 7/10**, contract and physics 9/10 each |
| [Grok SO](../handoff/reviews/REVIEW_PR111_Grok_SO_2026-12-25.md) | PR 111 at `1eab575`. Reproduced WA-1 and WB. All 18 new edits triggered test failures. The reviewer requested signed accounting and a bound on the growth of walk weights. | **WHOLE 8.5/10**, contract 9, code 8, tests 9, physics 9, ledger 8, draft readiness 8 |
| [Gemini SP](../handoff/reviews/REVIEW_HardwareDraft_Backreaction_Gemini_SP_2026-12-25.md) | CoupledBlock v0.2, mobile ions and the one-qubit plan. Recomputed the fringe and statistical limit. Three [draft corrections](#can-one-qubit-reproduce-the-detector-switch) applied after review. | **WHOLE 9/10**, hardware draft 8, both physics reviews 9.5 each, newcomer clarity 8 |
| [Grok SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) | PR 112 at `656009b`. Reproduced [XA-1](../runs/2026-12-25_closed_system.md), [XB-1](../runs/2026-12-25_walk_plasma.md), [XC](../runs/2026-12-25_viewer_em.md) and [XE-1](../runs/2026-12-25_backreaction_ref.md). Rechecked the exchange, first arrivals and weight growth through 12 mixes. | **WHOLE 9/10**, contract 9, code 9, tests 9, physics 8, ledger 9, education 8 |
| [Gemini SR](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Gemini_SR_2026-12-26.md) | PR 112 at `fb7433d`. Re-derived the [energy, momentum and flux identities](../runs/2026-12-25_closed_system.md#energy-and-recoil). The walk momentum and fixed support remain model conventions. | **WHOLE 9/10**, v0.3 physics 9, XB-1 honesty and design 10, newcomer clarity 8 |
| [Grok SS](../handoff/reviews/REVIEW_PR113_Grok_SS_2026-12-26.md) | PR 113 at `cc75598`. All 13 new code changes triggered test failures. The verifier rejected all three damaged chains. No P0. | **WHOLE 8/10** |
| [Gemini ST](../handoff/reviews/REVIEW_PR113_Gemini_ST_2026-12-26.md) | PR 113 at `cc75598`. Rechecked the energy and momentum balances, the weak-response obstruction and the proposed phase rotation. | **WHOLE 9/10**, newcomer clarity **7/10** |
| [Grok SU](../handoff/reviews/REVIEW_SU_PR114_Grok_2026-12-26.md) | PR 114 at `fb12df0`. Five outputs matched and behaviour tests caught all 15 new edits. No P0 or P1. | **WHOLE 9/10**, educational 8/10 |
| [Gemini SV](../handoff/reviews/REVIEW_SV_XB3_Gemini_2026-12-26.md) | XB-3 at `fb12df0`. Rechecked the two frequencies, controls, storage bound and limits of a uniform field. | **WHOLE 8.5/10**, physics 8, exactness 10, design 9, clarity 7 |
| [Grok SW](../handoff/reviews/REVIEW_SW_PR115_Grok_2026-12-26.md) | PR 115 at `cf13eee`. Four reruns matched. Assertions caught 11 of 12 deliberate changes. | **WHOLE 9.1/10**, contract 9.5, code 9, tests 8.5, physics 9.5, ledger and audit 9, education 9 |
| [Gemini SX](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md) | XB-4. Re-derived the four slow periods and examined the link coupling, exact identities and measurement limits. | **WHOLE 9/10**, physics 9, exactness 10, design 9, clarity 8 |
| [Grok SY](../handoff/reviews/REVIEW_SY_PR116_Grok_2026-12-26.md) | PR 116. Matched all five outputs, including the strict BC failure. Recovered the standing frequency and decay length, checked the cell-index fix and reported no P0 or P1. | **WHOLE 9.2/10**, engineering **9.0/10**, physics 9.5, education 8.5 |
| [Gemini SZ](../handoff/reviews/REVIEW_SZ_XB5_Gemini_2026-12-26.md) | XB-5 physics. Re-derived the discrete cubic, the driven work balance and the scope of the sign comparison. | **WHOLE 9/10**, physics 9, exactness 10, design 9, clarity 8 |
| [Grok TA](../handoff/reviews/REVIEW_TA_PR117_Grok_2026-12-26.md) | PR 117. The initial process hold lifted after the Python 3.12 replay. | Overall 7 in round one, 8 in round two |
| [Gemini TB](../handoff/reviews/REVIEW_TB_XB6_Gemini_2026-12-26.md) | XB-6. Asked for a stability map, symmetry control and packet speeds on both tilts. | Overall 9, physics 9, exactness 9.5, design 9.2, clarity 8 |
| [Grok TE](../handoff/reviews/REVIEW_TE_XB7_Grok_2026-12-26.md) | XB-7. Original failure and separate turning test. | Overall 9, physics 9, exactness 9, design 8, tests 9, clarity 8 |
| [Grok TF](../handoff/reviews/REVIEW_TF_PR119_Grok_2026-12-27.md) | Mirror and magnetic checks, Fez recount and the original numerical screen. | Overall 8.7, engineering 8.5 |
| [Gemini TG](../handoff/reviews/RESEARCH_TG_WEAB1_Placement_Gemini_2026-12-27.md) | Standard one-qubit interference. The review’s references remain unchecked. | Qualitative assessment only |
| [Grok TH](../handoff/reviews/REVIEW_PR120_WEAB2_Grok_TH_2026-12-27.md) | PR 120 and WE-AB-2. Matched XB-8 and its 31 mutations. Procedural **NO-GO** on the draft. | **WHOLE 8.5/10**. Physics and exactness 9 each. Engineering, tests and clarity 8 each. Honesty of limits 9. |
| [Gemini TI](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md) | Written review only, no code run. The crossed-field result has prior art. The proposed interpretation of growth leaves saturation untested. | **XB-8 8.5/10, EA 9/10** overall. Physics 9 and honesty 9.5 for each. Novelty 7 and 8 respectively. |
| [Grok TJ](../handoff/reviews/REVIEW_TJ_PR121_Grok_2026-12-27.md) | PR 121. Reproduced FB and the Explorer checks. No P0. [HA](#running-on-a-smaller-computer) addresses the request for a low-memory mode. | **WHOLE 8/10**. Physics 7, exactness 9, engineering 8, tests 8, clarity 8, honesty of limits 9. |
| [Gemini TK](../handoff/reviews/REVIEW_TK_XB9_Gemini_2026-12-27.md) | XB-9. The damping prediction was ill-posed. The P0 concerns its physical basis. The recorded FAIL stands. | **WHOLE 7/10**. Registration physics 4/10, run-note honesty 10/10, value of the FAIL 9/10. |
| [Grok TL](reviews/REVIEW_PR122_Grok_TL_2026-12-27.md) | PR 122 at `4ea780e`. No P0. Reproduced the WE-AB-2 offline rehearsal and verification, XB-8b and XB-6. Identified the retry test gap and reported a disputed EA output. | **WHOLE 8.5/10**. Physics 9, exactness 8.5, engineering 8.5, tests 7.5, clarity 9, honesty of limits 9. |
| [Gemini TM](reviews/REVIEW_XB8b_XB9b_Gemini_TM_2026-12-27.md) | XB-8b and XB-9b. Agreed with the failed drift verdict and the symmetry argument. P0 applies to future power-law tests. | **WHOLE 8.8/10**. XB-8b registration physics 7, honesty 10, value 8. XB-9b physics 9.5, value 9.5. |
| [Grok TN](reviews/REVIEW_PR123_Grok_TN_2026-12-27.md) | PR 123 at `0d8b736`. Reproduced the order-16 ledger check and all 27 drift forecasts. No P0 or new P1. | **WHOLE 8.7/10**. Physics 9, exactness 9, engineering 8, tests 9, clarity 8, honesty 9. |
| [Gemini TO](reviews/REVIEW_XB9c_XB8c_Gemini_TO_2026-12-27.md) | XB-9c and XB-8c at `0d8b736`. Upheld the work FAIL and the prospective drift PASS. | **WHOLE 8.5/10**. XB-9c registration physics 7, honesty 10, value 8.5. XB-8c physics 8, honesty 9.5, value 8.5. |
| [Grok TP](reviews/REVIEW_PR124_Grok_TP_2026-12-28.md) | PR 124 at `dcdc5b8`. No P0. Eight behavioural changes to the replica runner were caught. Upheld XB-9d INVALID. | **WHOLE 8.5/10**. The contract now distinguishes the original IC reference from the corrected one. |
| [Gemini TQ](reviews/REVIEW_PR124_Gemini_TQ_2026-12-28.md) | PR 124 documents at `7ea25eb`. Agreed with the XB-9c diagnosis and XB-9d INVALID. No execution or file rehashing. | **WHOLE 8.5/10**. Clarified the worksheet, integer encoding and port order. Flagged control design and the limits of one-host replay. |
| [Grok TR](reviews/REVIEW_PR125_Grok_TR_2026-12-28.md) | PR 125 at `f8d3072`. Grok reported rerunning XB-10 and checking the JC01 tests, the ledger correction and XB-9e. | **WHOLE 9/10**. Physics 9, exactness 10, engineering 8, tests 9, clarity 8 and honesty 10. |
| [Gemini TS](reviews/REVIEW_PR125_Gemini_TS_2026-12-28.md) | Seven PR 125 documents at `f8d3072`. Gemini could not verify code, raw logs, hashes, test counts or Claude’s rerun. | **WHOLE 8/10**. XB-10 8.5, XB-9e 8.0 and JC01 7.0. |
| [Grok TT](reviews/REVIEW_PR126_Grok_TT_2026-12-28.md) | PR 126 at `d80a725`. Replayed XB-10b. Tested deliberate changes. | **WHOLE 9/10**. No P0. Claude closed the M03 finding with an existing test. |
| [Gemini TU](reviews/REVIEW_PR126_Gemini_TU_2026-12-28.md) | PR 126 materials at `36c6702`. Document review only. | **WHOLE 9/10**. No P0. Asked for fair comparisons, available data and better control of host load. |
| [Grok TV](reviews/REVIEW_PR127_Grok_TV_2026-12-28.md) | PR 127 at [`df7f80e`](https://github.com/ChapmIndustries/simulation-theory/tree/df7f80e661592b1eb8e798a5d50daef9bdefaff4). Repeated XB-11 and three test files. | **WHOLE 9/10**. Four deliberate changes survived the selected tests. [Follow-up checks](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md#grok-tv-survivors) caught all four. |
| [Gemini TW](reviews/REVIEW_PR127_Gemini_TW_2026-12-28.md) | Six PR 127 files at [`df7f80e`](https://github.com/ChapmIndustries/simulation-theory/tree/df7f80e661592b1eb8e798a5d50daef9bdefaff4). Text and arithmetic only. | **WHOLE 8.5/10**. P0 on solver choice and accuracy, P1 on access to data, incentives and fixed-fraction detection. |
| [Grok TX](reviews/REVIEW_TX_MA-MD_Grok_2026-12-28.md) | MA–MD at 852717b. Reported 24 echo, 42 independent walk, 26 availability and 58 XB-12 tests passed. | **WHOLE 9/10**. Physics, exactness, tests and honesty 9. Engineering and clarity 8. The selected tests caught 14 changes and missed a relaxed error limit. |
| [Gemini TY](reviews/REVIEW_TY_XB11b_XB12_DA_Gemini_2026-12-28.md) | XB-11b, XB-12 and DataAvailability v0.1 at 4d4dd01. | **WHOLE 9.0/10**. Component scores 9.5, 8.5 and 8.5 respectively. No P0. [Follow-up questions](#what-did-tx-and-ty-find) concern the source of the wave and the availability of evidence. |
| [Grok TZ](reviews/REVIEW_TZ_PR129_XB13_Grok_2026-12-28.md#scores) | ReactiveMD v0.1 at [2864ae4](https://github.com/ChapmIndustries/simulation-theory/tree/2864ae48a46026c9decdc298adcf6996fdba89e1) and XB-13 at [35308bc](https://github.com/ChapmIndustries/simulation-theory/tree/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a). | **WHOLE 8.3** for chemistry and **WHOLE 7.8** for the walker. Separate assessments. |
| [Gemini UA](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md#scores) | ReactiveMD v0.1 and XB-13 physics. | **WHOLE 8.0** combined, with 7.5 for chemistry and 8.5 for the walker. [Scope and findings](#what-did-tz-and-ua-find). |
| [Grok UB](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md) | OA–OD at 3ebfda1. | Four overall scores out of ten, 8.2 for ReactiveMD v0.2, 8.3 for XB-14, 8.8 for the coded square and 8.0 for the independent atom comparison. |
| [Gemini UC](reviews/REVIEW_ReactiveMD_v0.2_UC_Gemini_2026-12-28.md) | ReactiveMD v0.2, RM-2 and part of XB-14. | **WHOLE 7.0/10**. [Limits and follow-up](#what-did-ub-and-uc-find). |
| [Grok UD](reviews/REVIEW_PA-PD_UD_Grok_2026-12-29.md) and [Gemini UE](reviews/REVIEW_RMH2O_RM3_XB15_UE_Gemini_2026-12-29.md) | PA–PD and the hot hydrogen–oxygen gas. | [Findings and scores](#what-did-ud-and-ue-find). [RD](reviews/VERIFY_UD_survivors_RD_2026-12-29.md) classified all four surviving changes. |
| [Grok UF](reviews/REVIEW_QA-QD_UF_Grok_2026-12-29.md) and [Gemini UG](reviews/REVIEW_RM5_RM6_RM4_XB16_UG_Gemini_2026-12-29.md) | QA–QD, including cooling and isolated water. | [Timing, tests and physics](#what-did-uf-through-ui-find). UG overall **8.2/10**. |
| [Grok UH](reviews/REVIEW_UH_RA-RD_Grok_2026-12-29.md) and [Gemini UI](reviews/REVIEW_UI_RM7-RM8-XB17_Gemini_2026-12-29.md) | RA, RB, RD and the scope of a quantum test. | [Caveats and priorities](#what-did-uf-through-ui-find). UI overall **7/10**. |
| [Grok UJ](reviews/REVIEW_SA-SD_UJ_Grok_2026-12-29.md) and [Gemini UK](reviews/REVIEW_RM9-RM10-QH2_UK_Gemini_2026-12-29.md) | RM-9, RM-10 and QuantumH2 v0.1. UJ also covered SC. | [Tests and physical limitations](#what-did-uj-and-uk-find). UK rated the reviewed set **5/10**. |
| [Grok UL](reviews/REVIEW_UL_Grok_TB-TE_2026-12-29.md) and [Gemini UM](reviews/REVIEW_UM_Gemini_RM11-RM12-QH2_2026-12-29.md) | UL examined TD, TB and TC. UM covered RM-11, RM-12 and QuantumH2 v0.2. | [Review findings](#what-did-ul-and-um-find). UL **8.5/10** and UM **8.3/10** for their respective sets. |
| [Grok UN](reviews/REVIEW_UN_Grok_VA-VC_2026-12-30.md) and [Gemini UO](reviews/REVIEW_UO_Gemini_RM13-RM14-HeH_2026-12-30.md) | RM-13, RM-14 and QuantumHeH v0.1. | [Scope and limits](#what-did-un-and-uo-check). UN **7.6/10**, UO **8/10**. [Claude’s checks](reviews/VERIFY_WA-WE_Claude_2026-12-30.md) distinguish the reported tests from the ones repeated. |

###### Priorities from the PR 125 reviews

Both reviews concern the work before KA–KD. Grok raised no P0 or P1. Its P2 finding upheld JC’s cost FAIL separately from detection. Grok reported that tests caught 12 deliberate changes. Claude independently applied four of them and behavioural tests caught all four. The other eight remain claims by the reviewer.

[Gemini TS](reviews/REVIEW_PR125_Gemini_TS_2026-12-28.md#findings) gave two highest-priority recommendations and two further priorities.

| Priority | Recommendation | Status after the [8 AM collection](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md) |
| --- | --- | --- |
| P0 | Expand the radii and delay the scoring window until the initial disturbance has cleared. | [XB-9f](../runs/2026-12-28_walk_radiate9f.md) counted a complete pulse. [XB-9g](../runs/2026-12-28_walk_radiate9g.md#matched-observation-ticks) aligned its windows by flight time at each frequency. |
| P0 | Keep sampled acceptance separate from the canonical chain unless backed by a fraud-proof procedure with a full replica or by a complete proof. | [LC](../runs/2026-12-28_sampled_challenge.md) added challenges and retained full replay before finality. |
| P1 | Tighten XB-10’s spectral tolerances toward 10⁻⁴ to 10⁻⁵. | [XB-11](../runs/2026-12-28_walker_magnetized_plasma.md) kept the earlier verdicts. Its own [spectrum](../runs/2026-12-28_walker_magnetized_plasma.md#s--driven-spectrum) limit was 10⁻⁶. The [echo](../runs/2026-12-28_walker_magnetized_plasma.md#o--oblique-harmonic-scattering-passed-transient-echo-failed) missed 10⁻⁵. |
| P1 | Gate verification costs on CPU time at grid sizes of at least 256 × 256. | KC scored elapsed time. [LC](../runs/2026-12-28_sampled_challenge.md#b-cpu-producer-work-and-bandwidth) scored provisional CPU ratios on sides 256, 512 and 1,024. The full check cost extra. |

At P2, Gemini asked us to distinguish the guided `0x5250000A` rule from the magnetic orbit and to time the producer’s tree construction separately. [KC](../runs/2026-12-28_spot_crossover.md#producer-and-transport) reports that cost. See the [later publication comparison](../runs/2026-12-28_availability_square.md#process-cpu-and-proof-size).

###### What did the PR 126 reviewers check?

**[Grok TT](reviews/REVIEW_PR126_Grok_TT_2026-12-28.md) gave WHOLE 9/10.** Grok repeated XB-10b and found zero ledger imbalance. One of 12 deliberate changes survived the selected tests. M03 reversed a sign in the cold plasma kick. The selected heat test exercised a different branch. [Claude ran the wider GroverSlab suite](reviews/REVIEW_PR126_Grok_TT_2026-12-28.md#claude-check-of-the-m03-survivor), excluding the slow registration test. The existing `test_east_plasma_boundary` caught M03. That closed the issue without changing code.

**[Gemini TU](reviews/REVIEW_PR126_Gemini_TU_2026-12-28.md) gave WHOLE 9/10** from the documents. Gemini did not run code or verify hashes. It recommended tighter heating tolerances and a sweep of power by frequency and direction. [XB-9g](../runs/2026-12-28_walk_radiate9g.md) supplies the sweep for prescribed currents.

For [KC](../runs/2026-12-28_spot_crossover.md), Gemini pointed out a tradeoff. With a fixed number of draws, the chance of selecting one faulty cell [falls by a factor of 64 from side 32 to side 256](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/docs/reviews/REVIEW_PR126_Gemini_TU_2026-12-28.md?plain=1#L15-L19). The larger grid has 64 times as many cells. Compare timing at a fixed **fraction** of faulty cells and control other work on the computer. The speed gain alone says little about the chance of finding a fault.

A second point concerns **data availability**. A fingerprint can let you check a value someone hands you. It cannot make the producer hand it over. [LC](../runs/2026-12-28_sampled_challenge.md) retains full replay. [MC](#what-if-the-data-are-missing) measured the cost of keeping an authenticated copy on one computer.

###### What did the PR 127 reviewers check?

[Grok TV](reviews/REVIEW_PR127_Grok_TV_2026-12-28.md) and [Gemini TW](reviews/REVIEW_PR127_Gemini_TW_2026-12-28.md) reviewed [`df7f80e`](https://github.com/ChapmIndustries/simulation-theory/tree/df7f80e661592b1eb8e798a5d50daef9bdefaff4). Their whole scores apply to that earlier revision. The [project ratings](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L21-L22) carry forward separately.

**[Grok TV · WHOLE 9/10](reviews/REVIEW_PR127_Grok_TV_2026-12-28.md#scores).** The [rerun](reviews/REVIEW_PR127_Grok_TV_2026-12-28.md#re-runs-grok-sandbox-19-gib) reproduced the original XB-11 failure on the two echoes. Grok ran the heat, sampled-challenge and spectrum tests. Memory ruled out the XB-9g measurement itself. Four of [14 deliberate changes](reviews/REVIEW_PR127_Grok_TV_2026-12-28.md#mutants-pasted-diffs-full-file-tails) survived. Two changed relative errors, one added 0.1 to the phase drift measure and one allowed an extra byte in a fraud proof.

[Claude’s follow-up](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md#grok-tv-survivors) caught all four. The [spectrum tests](../tests/test_far_spectrum.py#L186-L202) check numerical values. Random input can also give tiny drift, so that measure alone cannot tell us a signal has settled. The [message test](../tests/test_sampled_challenge.py#L420-L436) checks that a proof one byte beyond the limit is refused before replay.

**[Gemini TW · WHOLE 8.5/10](reviews/REVIEW_PR127_Gemini_TW_2026-12-28.md).** Gemini checked numbers against the text without executing code. It rated XB-11 **8**, XB-9g **9.5** and SampledChallenge **7.5** out of ten. The [recommendations](reviews/REVIEW_PR127_Gemini_TW_2026-12-28.md#findings) have different levels of follow-through.

| Request | Evidence and remaining work |
| --- | --- |
| P0 · Choose the solver first and check each solution | [MA](../runs/2026-12-28_stable_echo_REGISTRATION.md#n--mandatory-solver-checks) fixed least squares with one correction and [checked the residuals](../runs/2026-12-28_stable_echo.md#n--numerical-acceptance). The correction uses the same solver twice. The [independent tests](../runs/2026-12-28_stable_echo.md#reproduction-and-test-evidence) do not amount to a second solver for every bin. |
| P1 · Compare equal bad fractions and address unavailable data and incentives | [MC](../runs/2026-12-28_data_availability.md) tested fixed fractions and local custody. [LC](../runs/2026-12-28_sampled_challenge.md) still needs full replay. [NC-B](../runs/2026-12-28_watcher_incentives.md#what-was-actually-verified) tested a six-slot model. A network deadline remains open. |
| P2 · Identify the numerical libraries and test how sparsity changes the timing crossover | The [run](../runs/2026-12-28_stable_echo.md#reproduction-and-test-evidence) and [rerun](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md?plain=1#L3-L8) give software and thread settings. Record the loaded BLAS and LAPACK versions when comparing machines. [NC-B](../runs/2026-12-28_watcher_incentives.md#k16-crossover-as-sparsity-changes) reports a descriptive crossover for seven starting densities. |

###### What did TX and TY find?

[Grok TX](reviews/REVIEW_TX_MA-MD_Grok_2026-12-28.md) found a P2 gap in the echo tests. Raising the allowed relative residual of the square solve from 10⁻¹⁰ to 10⁻⁸ still let all 24 tests pass. A residual measures how closely the computed answer satisfies the equations. [The measured residuals](../runs/2026-12-28_stable_echo.md#n--numerical-acceptance) were small enough to pass either limit. [OC added a rejection test](../runs/2026-12-28_near_far.md#independent-checks-and-limitations). All 30 tests passed with the production solver. Relaxing the limit to 10⁻⁸ gave four failures and 26 passes. This closes the test gap independently of XB-14’s physics result. [Gemini TY](reviews/REVIEW_TY_XB11b_XB12_DA_Gemini_2026-12-28.md) also noted that the +π/4 and −π/4 echoes form conjugate pairs. Counting both signs does not give independent repetitions.

[TY’s first P1](reviews/REVIEW_TY_XB11b_XB12_DA_Gemini_2026-12-28.md) concerned the energy source. The [XB-12 dipole at setting 15](../runs/2026-12-28_walk_reaction.md#recoil-with-a-different-local-force-law) gave 18.72 units to the field but only 9.26 had crossed radius 16 by tick 128. Storage near the source and a rapidly changing orbit could help explain the rate miss. The [bound source](../runs/2026-12-28_massive_walker.md#how-the-forecast-was-made) implements the internal energy idea. [XB-14](../runs/2026-12-28_near_far.md#which-energy-is-stored) measured transport and storage in that bound model. The earlier dipole’s rate error remains unexplained.

[TY’s second P1](reviews/REVIEW_TY_XB11b_XB12_DA_Gemini_2026-12-28.md) concerns missing data across machines. Losing [both copies of one chunk](../runs/2026-12-28_watcher_incentives.md#comparison-with-the-literature) can block complete recovery. [OD](../runs/2026-12-28_availability_square.md#reconstruction-and-controls) tested a two-dimensional Reed–Solomon code and proved inconsistent rows and columns under a fixed local offer. [NC-A](../runs/2026-12-28_publication.md#where-the-time-went) addresses profiling. [NC-B](../runs/2026-12-28_watcher_incentives.md#what-was-actually-verified) assumes delivery opportunities. Neither demonstrates that the evidence arrives in time despite censorship. The reviews predate these follow-ups and do not score them.

###### What did TZ and UA find?

[Grok TZ](reviews/REVIEW_TZ_PR129_XB13_Grok_2026-12-28.md) flagged the empirical basis of the [earlier chemistry energy band](../runs/2026-12-28_reactive_md_hydrogen.md) and the assumption of a separate internal store for [XB-13](../runs/2026-12-28_massive_walker.md). Grok reported that the tests caught all 16 deliberate changes. [Claude’s spot check](reviews/REVIEW_TZ_PR129_XB13_Grok_2026-12-28.md) confirmed the sign error was caught but found 6 failures and 9 passes where Grok reported 10 and 5. Disabling a guard is detected only if a test actually requires rejection. Treat the wider tally as unconfirmed.

[Gemini UA](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md) prioritised a prediction with the same bond definition as the measurement, attraction outside the bond distance and a lifetime test to distinguish transient encounters from stable groups. [RM-2’s intervention](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget) supports the attraction mechanism. The proposed rounding explanation for [RM-1’s slow drift](../runs/2026-12-28_reactive_md_hydrogen.md) remains untested by that intervention. [UA](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md#constants) also distinguished checked OH data from constants it could not independently retrieve.

Both reviews concern the earlier rules. The [bound walker](../runs/2026-12-28_massive_walker.md) can pay for the wave because its internal store can change even when the charge pattern repeats. The fixed mount can take momentum at zero work. [UA’s proposals](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md#priorities) to let the mount recoil and smooth the response to small debits led to [XB-15](../runs/2026-12-28_free_recoil.md), which uses finer discrete turns. The reviews give no new score to the later experiments.

###### What did UB and UC find?

**[Grok UB](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md).** In a box of side 2³³ in integer units, a separation of 2³² squared to zero in fixed-width arithmetic. The code could give distant atoms a kick. [PA](contracts/CONTRACT_ReactiveMD_v0.1.1.md#10-overflow-and-atomicity) excludes that distance before squaring. UB classified this as P1 and reported no P0 in the first three collections. The review confirmed that v0.2 had a private decimal context and that the team reported the RM-2 failure correctly. A correctly reported failure counts as honest evidence here, regardless of a reviewer’s numerical rating.

Two of 21 deliberate changes escaped the original tests. [Claude reproduced both escapes](reviews/REVIEW_OA-OD_UB_Grok_2026-12-28.md#claude-verification-2026-12-29). The [new bond test](../tests/test_reactive_bend.py) arranges four hydrogen atoms around a fifth. A bond order near 0.451 falls below the required half. Lowering the threshold to one third would create false bonds. The [dipole test](../tests/test_near_far.py) checks that the field’s discrete divergence recovers a neutral pair. Changing one charge to leave a net charge now fails. These are improvements to the tests.

**[Gemini UC](reviews/REVIEW_ReactiveMD_v0.2_UC_Gemini_2026-12-28.md).** The reviewer rated exactness 9.5, the water minimum and vibrations 8.5, energy under stress 4.0, chemical fidelity 5.5 and XB-14 recoil 7.5 out of ten. UC flagged the energy jump during a close collision as P0 and the omitted attraction beyond the counting distance as P1. [RM-3](#how-small-a-step-did-hydrogen-need) tested both ideas in a research setting. [RM-4](#how-can-a-checker-accept-eight-steps-together) then tested the eight-step admission rule on four inputs. UC’s real-gas estimates were approximate and unverified. They supply no numerical target for this closed box.

UC also pointed out that field momentum still near the source and stress across a boundary can matter. Its input ended partway through XB-14. It did not cover [XB-15](#what-changed-when-the-centre-could-move). [XB-16](#what-crossed-the-sides-of-the-square) subsequently measured that transfer.

##### What did UD and UE find?

**[Grok UD](reviews/REVIEW_PA-PD_UD_Grok_2026-12-29.md) reviewed PA–PD.** The scores out of ten were **8.8** for the PA guards, **8.7** for PB’s RM-3, **8.2** for PC’s faster calculation and mixture and **8.5** for PD’s recoil model. Grok reported 21 guard tests and 15 fast calculation tests passing. The fast and slow histories matched. For hot start H0 the energy span fell from 0.1847283 eV at four steps to 0.05600852 at eight.

The tests detected 12 of 16 deliberate changes. Grok reported no P0. The two P1 changes narrowed the margin around a cell (C12) and changed the divisor used to build the cell list (C13). The two P2 changes altered the comparison at exactly the drift limit (B9) or the neighbourhood boundary (C10). A surviving change may preserve behaviour or reveal a missing test. [RD](reviews/VERIFY_UD_survivors_RD_2026-12-29.md) found that B9 rejects a valid boundary step, C10 changes the candidate set alone and C12 changes a kick and the child root. C13 makes larger bins but preserves the required pair set and forces.

**[Gemini UE](reviews/REVIEW_RMH2O_RM3_XB15_UE_Gemini_2026-12-29.md) rated RM-H₂O 7, RM-3 9, XB-15 9 and the collection 8 out of ten.** The review estimated a temperature drop from about 21,400 K to 13,100 K in the closed box at about 0.277 g/cm³. At that temperature substantial dissociation is expected. Free hydrogen leading the count is consistent with the physics of a hot, insulated gas. The detailed equilibrium estimates were unverified. The three failed count comparisons stand.

UE’s first priority (P0) was a local bath with an exact record of heat transfer at 1,200–1,500 K. The 1,800 K run tested a different target. P1 compares molecular and dissociated starts over longer runs. P2 calls for locally chosen steps that preserve the steep repulsion at short distances. The reviewer accepted the XB-15 balance of the internal store, field and kinetic energy with zero support work. Relativistic motion, radiation reaction at the tiny measured displacement and the limit at large distance remain untested.

**[What Claude repeated](reviews/VERIFY_PA-PD_Claude_2026-12-29.md).** All 37 file hashes in PA–PE matched. The 21 guard tests passed. The previous suites had 53 passes and one existing expected failure. In-range roots stayed unchanged. Claude reproduced the five RM-3 decisions, the three recorded hashes and failed census in RM-H₂O, and all eight XB-15 transcripts. [Claude’s later QA–QD verification](reviews/VERIFY_QA-QD_Claude_2026-12-29.md) reports 129 tests passed, both RM-4 and RM-6 passes reproduced, the RM-5 failure reproduced on both keys and the strict XB-16 miss reproduced.

##### What did UF through UI find?

| Review | Scores out of ten | What the review covered |
| --- | --- | --- |
| [Grok UF](reviews/REVIEW_QA-QD_UF_Grok_2026-12-29.md) | QA 8.5, QB 8.7, QC 7.7, QD 8.0 | 129 tests passed. One of 17 deliberate changes escaped detection. |
| [Gemini UG](reviews/REVIEW_RM5_RM6_RM4_XB16_UG_Gemini_2026-12-29.md) | RM-5 6.5, RM-6 9.0, RM-4 8.5, XB-16 9.5, overall 8.2 | Longer cooling from both sides, checks at every short step and a moving third current. |
| [Grok UH](reviews/REVIEW_UH_RA-RD_Grok_2026-12-29.md) | RM-7 8.5, RM-8 8.2, XB-17 8.5, boundary tests 8.7 | The review used Python. Two of 21 changes passed their full test files. |
| [Gemini UI](reviews/REVIEW_UI_RM7-RM8-XB17_Gemini_2026-12-29.md) | RM-7 5, RM-8 8, XB-17 9, overall 7 | Residual H₂ and excess HO₂, the native control, related wave histories and the limit of a one-qubit test. |

**How long should we wait?** UG compared RM-5’s roughly 1.3 ps total time with an estimated 10–100 ps to reach a water majority near 1,800 K, and potentially longer at lower temperatures. These are the reviewer’s estimates. RM-7 held at 1,500 K for only 2.28 ps. RM-9 held for 49.84 ps at that temperature and still showed a large difference. That tests one pair under the model’s schedule. It cannot settle a timescale for real gas. UI’s concern that HO₂ forms too readily or disappears too slowly calls for a direct test of reaction paths.

**Which checks belong where?** UF’s doubled increment bound (A5) let the old tests pass. [SC](../runs/2026-12-29_sc_clean_room.md) added a case distinguishing an allowed half-unit tie from an erroneous three-quarter-unit drift. The [proposed clarification](reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md) assigns the peak accumulated error limit to the experiment, which tracks the whole history. A single step can check its own identities and error bound. [TD](../runs/2026-12-29_td.md) added tests for both changes that escaped UH. Including a zero-weight bin as bound shifts the OH and O₂ forecasts. The second change makes the neighbour grid coarser. The test checks grid resolution directly and checks pairs across a periodic seam. Each edit now fails two tests. No trajectory change was demonstrated for the coarser grid.

**What did the speed test establish?** [Claude’s rerun](reviews/VERIFY_RA-RD_Claude_2026-12-29.md) built the native code. UH could only exercise the Python path. UI highlights the difference between the two [timing ratios](#what-made-the-calculation-faster) and recommends testing an entangling operation for quantum chemistry. The scores above apply to the reviewed components.

##### What did UJ and UK find?

| Review of the earlier studies | Scores out of ten | What the review could establish |
| --- | --- | --- |
| [Grok UJ](reviews/REVIEW_SA-SD_UJ_Grok_2026-12-29.md) | RM-9 **6**, RM-10 **6**, SC **9**, QuantumH2 v0.1 **8** | Tested the code at `ada99f7` without repeating the long experiments. The missing `gmpxx.h` header prevented the native build. |
| [Gemini UK](reviews/REVIEW_RM9-RM10-QH2_UK_Gemini_2026-12-29.md) | RM-9 **5**, RM-10 **5**, QuantumH2 v0.1 **7**. Combined **5**, with **9** for rigor and **4** for realism. | Questioned the physical reaction paths, the low curvatures and torsional barriers in the oxygen fit and the limits of the small electronic basis. |

**Which failures need a software fix?** Grok lowered the delivery scores for two reported scientific failures. Both experiments supplied a result and missed their targets. Changing a test to make the counts pass would erase evidence. In a separate exercise, Grok marked 11 of 24 deliberate code changes as surviving. One merely added zero and one lacked native coverage. The other nine concern tolerances, fitted constants, the independent calculation and unit conversions. [VD added direct checks](#which-errors-do-the-new-tests-catch) for these nine changes and the previously skipped case. TD’s two new tests addressed the earlier UH review.

**How long should the gas take?** Gemini cautions that one dense pair of boxes can remain different after 52 ps. A more specific clue is the repeated appearance of the same 77 pairs. [Closer inspection](#how-hard-is-it-to-move-one-hydrogen) distinguishes returns to the same partner from transfers to a new one. UK recommends checking reaction paths before a longer run and keeping the small basis’s excess binding out of the classical fit. Neither review reassessed the entire project.

##### What did UL and UM find?

**[Grok UL](reviews/REVIEW_UL_Grok_TB-TE_2026-12-29.md)** scored TD **9**, TB **8**, TC **9** and the set **8.5/10**. Missing GMP headers prevented the native build. Grok did not repeat the long trajectories. Individual test files detected 14 of 20 deliberately introduced changes. Two of the six that escaped affected unit conversions below the precision of the plotted curve. [VD](#which-errors-do-the-new-tests-catch) checks the constants directly. Four other edits change the forecast cutoff, a forecast coefficient, block length or the rule identifier. An edit that escapes one test file may still fail elsewhere. Check those four against the full suite.

**[Gemini UM](reviews/REVIEW_UM_Gemini_RM11-RM12-QH2_2026-12-29.md)** scored RM-11 **7.5**, RM-12 **9**, QuantumH2 v0.2 **8.5** and the set **8.3/10**. The review recommended checking H₂ + OH in isolation before another long bath run. The 1.07 eV rise and uphill reaction belonged to the older rule. [RM-13](#where-did-the-extra-water-come-from) brought the peak close to the chosen target and left the collision rate for [RM-15](#how-close-were-the-collision-rates) to measure. [RM-14](#when-does-a-breakup-count) supports cooling as one contributor to persistence. How often groups form and how long they remain together are separate questions.

For hydrogen, UM recommended current calibration of the chosen qubit pair and a confirmed processor budget below 20 seconds before considering hardware. The [helium hydride study](#what-limited-the-helium-hydride-test) failed its own offline requirement. Neither review changed the project scores.

##### What did UN and UO check?

**[Grok UN](reviews/REVIEW_UN_Grok_VA-VC_2026-12-30.md)** scored RM-13 **8.2**, RM-14 **7.2**, QuantumHeH v0.1 **7.2** and the reviewed work **7.6/10**. The review traced the transfer barrier to three integer coefficients and checked that the new laws kept neighbour-only reads and distinct receipt identifiers. Grok could not build the native kernel or run the long simulations. Grok reported that tests caught all 16 deliberate changes but supplied no summaries for the full suite. [Claude](reviews/VERIFY_WA-WE_Claude_2026-12-30.md#reviews) repeated two targeted checks. Changing the boundary identifier broke two tests and changing the HeH⁺ measurement count broke one. The full set remains unverified.

**[Gemini UO](reviews/REVIEW_UO_Gemini_RM13-RM14-HeH_2026-12-30.md)** scored RM-13 **8**, RM-14 **8**, QuantumHeH v0.1 **9** and the set **8/10**. Raising the H₂ transfer barriers relative to ATCT gave reason to expect fewer reactions. The energy peaks fell at the boundary between fitted regions, with H–H still at 0.74144 Å. Check whether the model also places the peak correctly as the bond stretches. For RM-14, separate the cooling interval from the resulting gas temperature and vary the initial neighbours. The review supported the hardware hold on v0.1. [WC](#did-reducing-the-bias-help) tested a new proposal separately.

**How much of the rate table was checked?** UO supplied values at 1,500 K for H₂ + OH, O + H₂, H + O₂ exchange and the high-pressure association limit. [Claude’s comparison](reviews/VERIFY_WA-WE_Claude_2026-12-30.md) put these four within 7% of the frozen references. UO left the two H + HO₂ rates and OH + HO₂ unverified. This comparison checks the reference values, including the scale used for temporary capture. It supplies no independent measurement of the seven simulated rates.

##### What did UP and UQ check?

[Grok UP](reviews/REVIEW_UP_Grok_WA-WC_2026-12-30.md) gave WA and WC **8/10 overall**. Four changes escaped the selected tests without the compiled observer. With the same extension absent, [YD’s Python tests](../tests/test_rm15.py) [caught all four individually](https://drive.google.com/file/d/1FvPflc7o9PTMBfSmMvNoEygpAnAqlEx8/view?usp=drivesdk). Narrowing the point band failed two cases. Narrowing the interval overlap band failed four. Widening the precision band failed two. Halving the 200 fs wait failed the clock check, which now runs alongside the 300 fs deadline check even when the compiled observer is absent. The [test plan](../runs/2026-12-30_yd_REGISTRATION.md) covers the Python decisions only. UP’s Python 3.10 issue lies below the [project minimum](../pyproject.toml) of 3.11.

[Gemini UQ](reviews/REVIEW_UQ_Gemini_RM15-HeH_2026-12-30.md) gave RM-15 **7/10**, QuantumHeH v0.2 **9/10** and the pair **7.5/10**. The [limitations of the clock and forces](#what-does-the-200-fs-clock-tell-us) motivate a longer observation and an explicit test of energy transfer. The review’s suggested correction factors are hypotheses. The helium hydride hardware hold remains in force. These ratings apply to the individual studies.

##### What did UR and US find?

[Grok UR](reviews/REVIEW_XA-XD_Collection_UR_Grok_2026-12-30.md) reviewed [4fb8841](https://github.com/ChapmIndustries/simulation-theory/tree/4fb88418eb35f95c3ad24e1b964102db3a013d3e). The targeted suite ran without the compiled kernel. **149 tests passed and 17 skipped.** The WHOLE ratings ranged from **7.0 to 9.0** across components.

| Part | [UR WHOLE](reviews/REVIEW_XA-XD_Collection_UR_Grok_2026-12-30.md) | [US score](reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md) |
| --- | ---: | ---: |
| RM-16 encounters | 7.8 | 8 |
| RM-17 saddle | 8.0 | 7 |
| RM-18 (UR also rated the reference code) | 9.0 | 8 |
| Gauge walk hw3 | 8.4 | 7 |
| XD collision replay | 7.0 | — |
| UP and UQ review record | 9.0 | — |

**Seven surviving changes.** [UR’s tests](reviews/REVIEW_XA-XD_Collection_UR_Grok_2026-12-30.md#mutants-targeted-suite-one-line-each) missed six edits to TRANSFER_SADDLE (M2, M3, M7, M8, M10, M11) and one to the independent program’s radii (M18). [YD](https://drive.google.com/file/d/1FvPflc7o9PTMBfSmMvNoEygpAnAqlEx8/view?usp=drivesdk) detected the earlier **four UP survivors**. The seven UR cases still need [separate tests without native extensions](https://github.com/ChapmIndustries/simulation-theory/blob/e540394/handoff/briefs/BRIEF_ZC_RebaseWD_Helpers_ChatGPT_2026-12-30c.md). UR also asked for sources for individual force constants and a way to check the launch sampler. [YC](#what-if-both-programs-start-together) now supplies the latter check for regenerated frames.

[Gemini US](reviews/REVIEW_RM16-18_hw3_US_Gemini_2026-12-30.md#priorities) gave the four studies **WHOLE 7.5/10**. The review raised the following priorities.

- **P0.** Check hydrogen and oxygen kinetic temperatures separately across bath schedules. Use a rule that allows brief interruptions or requires escape before declaring a breakup. [Matching the bulk temperature](#does-bulk-temperature-explain-the-difference) can leave the species far apart. For H + HO₂, compare every law at the same set of deadlines.
- **P1.** Test H + HO₂ with separate singlet and triplet surfaces weighted by spin. The current calculation has no spin selection. A proposed weighting is an input to test, and the product split remains an output to measure. Compare nearly collinear H₂ + OH collisions within energy bands and report the [classical limitations](#classical-only-gap).
- **P2.** Keep hw3 on hold. A [single-qubit interference test](#which-way-did-the-phase-turn) leaves motion through a position register untested.

**Project scorecard.** In v1.0.28, science moved from **8.5 to 9.0** and engineering from **8.0 to 8.5** out of ten. The [roadmap](ROADMAP.md) explains the timing and cutoff tests, local rendering and verified chains behind the changes. The ratings carry forward unchanged. SO and SP reported no priority-zero issues in their scopes. XA-1 addresses SO’s request for signed accounting. [SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) supplied the walk-weight bound. SS and ST cover PR 113. SU covers PR 114. SV evaluates XB-3 only. SW scores PR 115 and SX evaluates XB-4. SY scores PR 116 and SZ evaluates XB-5. The ratings apply to those scopes. [TA](../handoff/reviews/REVIEW_TA_PR117_Grok_2026-12-26.md) reviewed PR 117. [TF](../handoff/reviews/REVIEW_TF_PR119_Grok_2026-12-27.md) assessed the earlier snapshot at `9adeaa0`, before EA corrected the instability estimate.

**What did the independent rerun settle?** TH reported the same EA decisions and the same corrected growth percentages, but a different hash for the 6,847-byte output on Python 3.10.21. Its mutation output matched. The [archived EA comparison](../runs/2026-12-27_walk_radiate9.md#preserving-the-earlier-experiments) gives the full Python 3.12 digest above. GB traced the difference to rounding in NumPy. TI also notes that matching root counts at 64 and 100 digits supports the classification without proving it by rigorous bounds.

##### Why did the EA hash change?

The GB handoff (`GB-handoff_ChatGPT_2026-12-27c.txt`) reports a controlled comparison of the same EA program. Both NumPy 2.2.6 runs used OpenBLAS 0.3.29. NumPy 2.3.5 used OpenBLAS 0.3.30.

| Python | NumPy | First 16 characters of SHA-256 | Bytes |
| --- | --- | --- | ---: |
| 3.10.22 | 2.2.6 | `ec69733b639fd36f` | 6,847 |
| 3.12.16 | 2.2.6 | `ec69733b639fd36f` | 6,847 |
| 3.12.16 | 2.3.5 | `5479b3c8c2b6d256` | 6,847 |

With Python fixed, rounding in one matrix multiplication changed 30 bytes on eight of 85 lines. All eight were controls. The residuals were near 10⁻¹⁴. In the last pair, a value printed as +0.00000000 on one build and −0.00000000 on the other. Substituting just that matrix product switched the displayed results. The field hashes, full runs, growth percentages and decisions agreed. Keep the [original comparison hashes](../runs/2026-12-27_xb6_helper_move_REGISTRATION.md) for the pinned software.

**Limits of TJ’s rerun.** On a machine with about 2 GiB of memory, TJ lost the parallel XB-9 run after the header. Neither the complete XB-9 output nor EA was reproduced there. TJ did reproduce all nine FB cases in both gauges. TJ’s eight extra edits were checked only on a short slice. They add no confirmed detections to FB’s 24.

**TL follow-up.** The [prior-intent check](#could-the-chip-also-represent-position) now has a regression test. The separate P1 about EA remains unconfirmed. TL reported 6,847 EA bytes with digest prefix `677bfcd9` on the pinned setup. Claude and [HA](../runs/2026-12-27_lowmem_landau7_move.md) obtained `5479b3c8`. We need the exact command and differing lines. The [earlier rounding explanation](#why-did-the-ea-hash-change) concerns TH on another setup. [TN](reviews/REVIEW_PR123_Grok_TN_2026-12-27.md) timed out on Python 3.10.21 and NumPy 2.2.6 before a full comparison. This leaves the suspected environment effect unconfirmed. [IA’s offline tests](#could-the-chip-also-represent-position) now cover the format, seed and forecast gaps TL identified. The Python 3.12 requirement was deliberate.

**TM follow-up.** A power law predicts how much a quantity changes each time a field is halved. The **P0** is to score that prediction only inside a weak-field window fixed in advance, or register a model for how the behaviour crosses over between regimes. TM’s P1 suggests finer phase resolution or a smoother time window before quoting an exponent. TM’s P2 asks how radius weighting in a circle fit affects XB-7 frequencies. TM reviewed the earlier pair of studies. The later XB-8c and XB-9c verdicts come from their own plans.

**TN follow-up.** Grok initially reported seven of ten planted faults detected. When Claude repeated the remaining three, [`test_token_limit`](../tests/test_radiate_ledger.py#L217-L222) already caught the shortened read. The other two escaped. One doubled the allowed coefficient size to 8,192 bytes. The other allowed a nonzero reserved mass. The new [`test_reserved_fields_and_component_bound`](../tests/test_radiate_ledger.py#L278-L297) catches both. A 4,097-byte coefficient must fail the size check. A 4,096-byte coefficient in the altered example reaches the separate starting-root check.

**TO follow-up.** The priority for a new radiation experiment is to use the physical electric field, magnetic field and current in a region free of sources. TO proposes local removal of the static field, three guarded boundaries and a stationary-charge control. Scaling with charge squared checks consistency. The drift recommendation is to flag large relative misses as well as measuring absolute errors. TO reviewed XB-9c and XB-8c before the separate pulse result.

**TP and TQ follow-up.** Both reviews concern the preceding work. The [current byte rules](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) address the wording issues. For the XB-9d averaged control, a safe half-width had to exceed 47 + 255 + 2 = 304 cells. A new test should also check whether switching the current on and off puts power in the very band the control is meant to suppress. Tapering the ends of a pulse can reduce that spread. For a two-host test TQ recommends authenticating the connection, comparing uncompressed states across versions and checking against an independently trusted starting fingerprint. These recommendations remain distinct from the one-host results.

##### What the reviews leave open

SU asked us to name the slow branch, distinguish the angle guard from the storage cap and separate the [recoil](#try-the-recoil-yourself) and [plasma](#try-the-zero-crossing-in-lesson-11) lessons. [Gemini’s P0](../handoff/reviews/REVIEW_SV_XB3_Gemini_2026-12-26.md#scores) required a spatial test in which the field leaving each cell actually varies. [XB-4](../runs/2026-12-26_walk_plasma4.md#controls-and-exact-identities) supplies that test for three nonzero wave numbers at one density. Testing the second suggested density remains open.

**SV follow-up.** [BC](../runs/2026-12-26_spectral_xb34.md) separated the two frequencies as requested. Reversing the field failed its strict same-edge test. The XB-3 and XB-4 introductions explain the original experiments. The [XB-4 note](../runs/2026-12-26_walk_plasma4.md) also explains the two timing criteria and what each control switches off.

**SW follow-up.** Adding one to the cell index in [the audit](../src/simtheory/rphase_audit.py#L64) survived the old tests. The independent comparison ran separately from pytest. The [new regression](../tests/test_rphase_audit.py#L235-L253) checks rows at heights 1–3 against the published record and independently packs the height and index for cell 5 at height 7. Claude reports that the same edit now fails. This closes the test gap without changing the published format.

**SX and SZ follow-up.** [XB-5](../runs/2026-12-26_walk_light5.md) tested transverse waves. [XB-6](#checking-the-turned-waves) predicted the effect of a finite recording, added axial and oblique standing waves, doubled two pulses and tracked a diagonal packet. A doubled-pulse check on the original longitudinal XB-4 cases remains open. The [transverse light calculation](#checking-transverse-light) explains the stripe distance and stepped rotation. The [fit description](../runs/2026-12-26_walk_light5.md#what-the-fit-can-establish) separates model-assisted timing from the free spatial fit. SZ’s proposed steady drive with an absorbing buffer and independent public timing evidence remain open.

**What the PR 112 reviews changed.** [Grok](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) reported no blocking P0 and two P1 requests. The [v0.3 contract](contracts/CONTRACT_CoupledBlock_v0.3.md) and [weight calculation](#two-way-current-and-work) give the bound. The pinned v0.4 text already forbids mixing. [XB-1](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here) links the dilute-limit proof. The [run note](../runs/2026-12-25_closed_system.md#energy-and-recoil) explains the fixed support and the local check. [Gemini’s suggestions](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Gemini_SR_2026-12-26.md) led to the [donor example](../runs/2026-12-25_closed_system.md#energy-and-recoil) and a [three-tick calculation](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here).

**Why did the timing lines look missing?** [Grok SS](../handoff/reviews/REVIEW_PR113_Grok_SS_2026-12-26.md) captured result lines and timing lines together. The [spot-check report](../experiments/coupled_ledger_chain.py#L102-L106) and [block timings](../experiments/coupled_ledger_chain.py#L149) both go to standard error (`stderr`). The [published file](../runs/2026-12-26_coupled_ledger/stdout.txt) records standard output (`stdout`). Claude checked the two streams and rejected the P1 finding. No result lines needed repair.

**What changed for readers?** [Gemini ST](../handoff/reviews/REVIEW_PR113_Gemini_ST_2026-12-26.md) asked for simpler openings and a definition of the signed energy. [YA-1](../runs/2026-12-26_recoiling_walker.md) and [XB-2](../runs/2026-12-26_walk_plasma2.md) now open with the result. The [glossary](#glossary) explains the staggered total and the roles of the fixed support, tag and grains. The clean-room comparison still uses the original contract bytes.

**One testing gap remains.** [SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) found that named tests detected six deliberate changes to the closed rule and five to the viewer. Five more edits to the separate reference implementation changed its file fingerprint. That check detects any edit, including a harmless one. It gives no evidence that the tests would notice wrong physics, so those five do not count.

**Why keep the lower score?** A surviving edit is one the tests fail to detect. In Claude’s reconstructions, the turn test rejected unreduced momentum (M4), phase checks caught both changes to the allowed range 0–3 (C2), and the count of exactly 145 input cells caught an extra cell (C4). [Grok SO](../handoff/reviews/REVIEW_PR111_Grok_SO_2026-12-25.md) supplied the exact three changes and reported that the current tests caught all of them. This reconciles the checks on current code. The original 16/19 and PR 110 score stay on the record. [XC](../runs/2026-12-25_viewer_em.md) separately added direct tests for the viewer.

**A4 and A5 for drift.** Write B′ for the new magnetic field, E and E′ for old and new electric fields, and Cᵀ for the signed differences of neighbouring magnetic values in the electric update. Recover J = E + CᵀB′ − E′. A dot sums products over the grid. For the transition from n to n + 1 the [v0.1 specification](contracts/CONTRACT_LatticeEM_v0.1.md) gives

- field shadow energy Sₙ = 4 B′·B′ + E·E′,
- A4 work Qₙ = (E + E′)·J,
- A5 adjusted energy Wₙ = Sₙ + (sum of Q before n) + E·J.

The last term of Wₙ aligns the times at which field and work are evaluated. Wₙ stays constant without Faraday rounding. In the [default capacitor](../experiments/lattice_em_run.py), the magnetic field vanishes and J = E − E′. Thus Qₙ = E·E − E′·E′. The first three transfers are 320, 512 and 256. The remaining 397 transfers are zero. Wₙ is 1,152 throughout. The [tests](../tests/test_lattice_em.py) include a separate 24 × 24 capacitor and a moving-charge case with rounding. Exact integer work does not guarantee constant Wₙ with rounding.

**Plasma prediction.** In the [v0.2 release](../runs/2026-12-25_lattice_em_plasma.md), the ion count N on active links is 2²⁸ or 2²⁶ and the mass parameter M is 2³². The momentum starts half a step behind the field, with p = E/2 on active links so the centred release is at rest. Ignoring quantisation and assuming every request is granted, the update is p′ = p − E and E′ = E + (N/M)p′. Eliminate p to get

    E[n+1] − (2 − N/M) E[n] + E[n−1] = 0
    ω = 2 asin(√(N/M) / 2) radians per tick.

The integer rule rounds the requested crossings to the nearest integer, with ties to even. Each donor can spend only its old electron count. The actual crossings update both field and charge, with no rounding in the electric update. The [runner](../experiments/lattice_em_plasma.py) evaluates Hₙ = M Sₙ + Σ N_link (p′)² for each of 4,096 transitions. It divides the largest absolute change from H₀ by H₀. For frequency, interpolate each downward zero crossing of the signed dipole linearly. Divide 2π times the number of complete intervals by the elapsed time from first crossing to last. Only the frequency prediction, crossing times and reported ratios use floating point. The v0.2 fluid model omits pressure, advection, magnetic force on the carriers and ion recoil. The fixed background can absorb momentum.

**From an oscillation to a cutoff.** For the [transverse wave](contracts/CONTRACT_LatticeEM_v0.3.md), let k be the angle advanced per cell, ω the angle per tick, u = N/M and M = 2³². With uniform density and no rounding, clipping or drive, the grid equation gives

    4 sin²(ω/2) = u + sin²(k/2).

At k = 0 this recovers the slab frequency. At the drive frequency f = 2π/16, set δ = u − 4 sin²(f/2). In the dense ring u = 1/4 and δ is positive. There is no real k. A spatial profile proportional to exp(−αx) gives sinh²(α/2) = δ. The [prediction](../runs/2026-12-25_light_in_plasma_REGISTRATION.md) is therefore

    1/α = 1 / (2 asinh(√δ)) = 1.624526248828019 cells.

The runner started at rest, isolated the drive frequency and fitted the log amplitude with a free intercept. The negative reciprocal slope gave 1.624526283550 cells. The [separate profile check](../runs/2026-12-25_light_in_plasma.md#what-changed-at-the-cutoff) included waves from both directions on the finite ring. The density ratio in this test is four, with N = 2²⁸ and 2³⁰. Keep these values distinct from the two slab densities above.

**Accounting for plasma work.** The [two-state audit](../runs/2026-12-25_coupled_cone.md#plasma-work-from-two-committed-states) replays the grants from the old stock. For v0.2 and the v0.3 sheet drive, let F denote the signed electron transfers, S the external increment, C the grid curl, and N the smaller ion count at the two ends of each link. A prime denotes the successor. Dots sum products over links or faces. In the notation of that audit,

    D = N p′ − M (F + S)
    R = M (B + B′) · [C E + 4(B′ − B)]
    Q = (E + E′) · D − R
    W = H + sum of earlier Q + E · D − R.

H already includes carrier motion. Adding the full current work as heat would count some energy twice. Q is a signed correction. The [checks](../runs/2026-12-25_coupled_cone.md#plasma-work-from-two-committed-states) recovered a constant W with rounding, limited transfers and changing external drives even when H varied. Each increment needs two states. W also needs the running total. Inferring a drive does not establish permission for it. This full-state audit is separate from local rendering.

**Magnetic rotation in v0.4.** For the [uniform predictions](contracts/CONTRACT_LatticeEM_v0.4.md#5-uniform-predictions), let u = N/M and t = 2(B₀ + B)/M for imposed and uniform dynamic fields in stored units. Here t measures magnetic strength. With z = pₓ + i pᵧ and e = Eₓ + i Eᵧ, the centred equations give (1 − it)z′ = (1 + it)z − e. Holding both electric components at zero gives a rotation by 2 atan(t). With only the transverse return, Eᵧ stays zero and the unrounded longitudinal update gives 4 sin²(ω/2) = (u + 4t²)/(1 + t²). With both fields free, the two signed phases are atan(t) ± acos((1 − u/2)/√(1 + t²)). The [uniform cases](../runs/2026-12-25_magnetized_plasma_REGISTRATION.md#uniform-series-and-measurement) C2, U3 and F1 use u = t = 1/4. C3 and U4 reverse t to −1/4.

Multiply each [centred momentum equation](contracts/CONTRACT_LatticeEM_v0.4.md#4-block-acceptance-and-energy) by the sum of its old and new components. The two magnetic terms have equal magnitude and opposite signs. The verifier clears the shared denominators to check cancellation exactly. The [local registration](../runs/2026-12-25_magnetized_plasma_REGISTRATION.md) allowed absolute errors of 2 × 10⁻¹³ radians per tick for signed turns and 5 × 10⁻⁷ for the other frequencies. The [observed maxima](../runs/2026-12-25_magnetized_plasma.md#protocol-and-result) were 1.110 × 10⁻¹⁶ for the turns, 2.866 × 10⁻⁹ for the constrained oscillation and 1.035 × 10⁻⁹ for the free modes. A denominator reached 1,542 bits by tick 256. Each momentum integer has a 65,536-bit limit. The rule rejects overflow.

**Walk calculation.** A unit positive probe acquires a factor i raised to a link’s integer exponent. Reversing a hop negates the exponent. The [link construction](contracts/CONTRACT_QuantumWalk_v0.2.md) uses W + H − 2 neighbour rounds, then a local consistency check. The product around the square in Section 4.2 is iᶠ for enclosed flux f. With inputs u and v, the tick-9 weights are the squared magnitudes of (u − v) ± (u + v)iᶠ. The common denominator is 4 times the sum of the squared magnitudes of u and v.

For K, u = 1 + i and v = −i. At f = 1 the amplitudes in stored units are 1 + 3i and 1 + i. Their weights are 10 and 2 out of 12. The [target table](../runs/2026-12-25_walk_aharonov_bohm_REGISTRATION.md) also gives X and Y. The [runner](../experiments/walk_aharonov_bohm.py) checks the raw fields on the paths, the loop, the unchanged EM root, the occupied sites and the norm. It checks two gauges from ticks 0 through 9, transforming both links and input. The EM root does not include the walker.

**Timing in the coupled walk.** In the [4 × 4 example](contracts/CONTRACT_CoupledBlock_v0.1.md#5-worked-example-and-scope), the [coupled step](../src/simtheory/contracts/coupled_block.py) uses the electron momentum change to update the phase. The momentum change on a conducting link is −E with E taken at the start of the block. Divide this change by four to update the link’s number of quarter-turns. If the phase convention changes with time, rotate the source amplitudes as well as adjusting the links. For input X and charge +1 the two meeting amplitudes in the original convention are 1 and −i. Mixing and routing give −1 + i and 1 + i. Their squared magnitudes are 2 and 2.

For [replay](../runs/2026-12-25_coupled_block.md#replay-and-independent-byte-check), concatenate the raw joint roots in input order X, Y, K, then charges +1, −1, 0, 2, then the two gauges, then ticks 0–4. The SHA-256 is `997ca0fefe250bbf39b8a2e9f44ad818130e4ac1bf3c3cc43a82b471816841c8`. This digest is a post-run comparison value. The [pre-run plan](../runs/2026-12-25_coupled_block_REGISTRATION.md) predicted the detector weights and required replay equality. It did not predict the numerical digest.

The [VC comparison](../runs/2026-12-25_coupled_differential.md#coverage) checked the 120 roots and replayed the same histories afresh. The random cases contributed 5,120 joint snapshots and 6,144 standalone plasma snapshots including starts. They also gave 2,560 paired checks of how a change of phase convention transforms the walk. The paired checks reuse the same snapshots. For the light experiment, 10 × 513 free snapshots plus 2 × 4,097 driven snapshots give 13,324. The scalar and array comparisons counted each state once.

#### Two-way current and work

In [CoupledBlock v0.2](contracts/CONTRACT_CoupledBlock_v0.2.md#1-state-and-conventions), q sets the phase response and K sets the source charge per initial unit of squared amplitude. For the detector test K = 8q, with q = +1 or −1. The control sets K = 0 at the same q. A sum-and-difference mix doubles raw squared weight, so after m mixes the charge per raw unit is K/2ᵐ. Require an exact integer. If w is the local raw weight, the mobile charge is ρ = Kw/2ᵐ. The fixed charge β = −K w₀ cancels it at injection.

**Exact weight bound for the quarter-turn CoupledBlock rules.** Let n0 > 0 be one walk’s initial total raw weight. For each pair, |a+b|² + |a−b|² = 2(|a|² + |b|²). Phases, routing and hops preserve the sum. After m mixes the total weight is `n0 << m` and its bit length is exactly `bit_length(n0) + m`. For [v0.3](contracts/CONTRACT_CoupledBlock_v0.3.md) apply the formula to each sign separately. The initial weight fits in 64 bits. Since 2ᵐ divides positive K < 2⁶³, each walk permits at most 62 mixes and at most 126 bits of total weight. A field or amplitude can reach its own limit earlier. [Version 0.4](contracts/CONTRACT_CoupledBlock_v0.4.md) rejects mixing, so m stays zero. The [lesson 9 example](../runs/2026-12-26_explorer_lesson9.md#what-changed-the-odds) in v0.2 takes 25 to 50 in one mix, from five bits to six.

Let J be the signed walk charge crossing each link after mixing, F the granted electron flux and C the grid curl. A prime denotes the next state. The [update](../src/simtheory/contracts/backreaction.py) satisfies three equations.

    ρ′ − ρ = −div J
    E′ = E + Cᵀ B′ + F − J
    div E = pos − neg + ρ + β

The last equation holds initially and survives because div Cᵀ = 0. The electron count changes by −div F. A check using only the plasma charges would omit ρ + β. The [work identity](contracts/CONTRACT_CoupledBlock_v0.2.md#4-signed-work-and-impulse) for the field and plasma measure U takes the following form.

    U′ − U = (E + E′) · [M F − N p′ − M J].

Here M is the electron mass, N the fixed link density and p′ the new carrier momentum. Sum over links. The first two terms in brackets account for departures from ideal electron flow. The last accounts for work from the walk. For the moving packet K = 1,024, so U/M grows by K² on each of the six steps. That growth is compatible with a zero error in the identity.

#### Checking the reversal

[CoupledBlock v0.3](contracts/CONTRACT_CoupledBlock_v0.3.md#3-energy-proof-including-transport-between-cells) uses two signed currents J₊ and J₋. Let e = E + E′ and M = 2³². For each site take the dot products over its east and north links. In the model’s scaled energy units, each walk adds ℓₛ = M e · Jₛ to its work balance. The electron correction is r = e · (N p′ − M F), where F is what the donors actually granted. For the local field and carrier energy u and outward energy flow Φ, the check is

    Δu + ℓ₊ + ℓ₋ + r = −div Φ.

The flow cancels in the periodic sum. With each current measured separately, the check can catch a mistake at one site that cancels an opposite mistake elsewhere. In the supply test E1 each donor could supply one of two requested east crossings. The electric field rose from 4 to 5. Opposite work entries of +36M and −36M cancelled, while the plasma correction was +108M.

In [the reversal](../runs/2026-12-25_closed_system_REGISTRATION.md) set K = 4¹². On tick 4 the field gained 2MK², each walk booked −MK² and the support gained 4K along x in doubled momentum units. The [support entry](contracts/CONTRACT_CoupledBlock_v0.3.md#4-momentum-proof-and-the-role-of-the-supports) takes the calculated impulse on matter less the kicks to the fluid and the changes of walk direction. The checks conserve the enlarged totals. They provide neither a positive energy function for a free walker nor a rule for moving the support.

Let s be the sign of the packet that turns, and count north face rows d = 0 through 11 from the track. The shortest path adds a factor 1/4 per row. On tick 5 + d the first magnetic value in each of the two probe columns is −sK/4^(d+1). At that instant the outward energy across the northern cut is 2M(K/4^(d+1))². The sign of the field drops out of the flux.

For the [second timing measure](contracts/CONTRACT_CoupledBlock_v0.3.md#7-when-the-signal-arrives), sum the change in magnetic field along each row. Weight these row sums by z or z³, where z = 2(y − 16) + 1 is twice the signed transverse distance. Over n = t − 4 from 1 to 12, the two sums are D₁ = −sKn and D₃ = −sKn³. The squared radius D₃/(4D₁) equals n²/4. At distance d + ½ this gives tick 5 + 2d. At d = 5 the first trace thus arrives on tick 10, the radius on tick 15. Both moments vanish in the straight control, so it has no such radius.

#### Checking recoil

The [v0.4 rule](contracts/CONTRACT_CoupledBlock_v0.4.md#4-energy-proof) pays each cell’s work to a local grain. Let G = 2⁶⁴, D = 4G/M and P be a body’s doubled momentum. For mass m, kinetic energy in the new units is (G/m) times the squared length of P. The grain receives D(ℓ₊ + ℓ₋ + r). Each body pays any increase in kinetic energy from its credit and internal store. The tag gets zero credit. A negative store invalidates the step. In the contract’s notation, the conserved total is H = D Σu + Σ(T_body + V), with kinetic energy T_body and internal energy V. The signed field and carrier density u can change locally through work W and outward flux Φ, according to Δu + W = −div Φ.

In [YA-1](../runs/2026-12-26_recoiling_walker.md#where-the-momentum-went) the first reversal gives the tag 4K in doubled x momentum. The displacement is 4K/(2m), or 1/32 cell for the heavy tag and 1/2 cell for the light tag. The tie goes east. The second reversal raises the light tag’s momentum to 8K, giving one cell per tick. [The local grain impulses](contracts/CONTRACT_CoupledBlock_v0.4.md#5-momentum-proof) sum to the field’s transfer to matter minus the carrier kicks. This accounts for momentum even away from the tag.

For sign s turning first and north row offset d = 0 through 10 at x = 17, the [first readings](../runs/2026-12-26_recoiling_walker.md#what-the-detectors-saw) arrive at tick 6 + d. The light prediction is −s(d+1)K/4^(d+2), the heavy prediction −s(d+5)K/4^(d+2). The two signs, two sides, two masses and eleven rows give 88 checks. The [51 heavy snapshots](../runs/2026-12-26_recoiling_walker.md#registered-results) match the v0.3 field bytes across two turns and one straight control. Replaying v0.4 matched its own joint roots across all six histories, including the one-step plasma case. The two versions encode different states.

#### Checking the walk plasma decision

[XB-1](../runs/2026-12-25_walk_plasma_REGISTRATION.md) measured normalized x crossings v and electric field Eₓ for 32 ticks. The shortest exact repeating period P from 2 to 10 had to work for both measurements. A constant series could not qualify. At each of three densities the crossing series had to differ from both the source-off and the phase-off series. The periods had to fall strictly as density rose, with the second and third frequencies within 10% of twice and three times the first. The plan required one of the two primary preparations to pass every condition.

- In the displacement test D, the electric field stayed (4, −4). No period qualified.
- In the current test T, v repeated (−128, 0, 128, 0)/16,385 eight times in all three preparations and their matched controls. With feedback on, Eₓ repeated (peak, peak, 0, 0). The peak rose in the ratio 1:4:9.
- The other preparations checked a quiet start, a large phase shift and sensitivity to feedback. Their outcomes could not override D and T. Across 39 histories and 1,161 steps, all 1,200 snapshots matched on replay.

**Why the low-density law remains open.** Write n for charge per site. A smooth approximation with continuously variable phase and unit phase charge would give 4 sin²(ω/2) cos(ω) = πn/16. Its low-frequency solution approaches √(πn/16) at small n. The real branches meet at n = 8/π. The smallest positive density in the 32-tick runs was 281,492,156,579,840. Each mix halves the charge per raw unit of weight. The scale K must therefore be divisible by 2³² for 32 consecutive mixes. The actual four-phase rule also has no arbitrarily small phase shift.

For these uniform, unrouted pairs a source on mix r can first affect another intensity on mix r + 2. For r ≤ 30, the difference between the x and y currents is a multiple of 16. Dividing by four in the link update adds a whole number of full turns to the relative phase. This [explains the identical crossings](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here) even when the field changed. The argument assumes a mix on every tick. The three-hop control begins with an unmixed step and does show feedback. The [three-tick trace](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here) uses the first measured peak to show the delay.

**What holds beyond that schedule?** The [XB-2 proof](../runs/2026-12-26_walk_plasma2.md#what-is-ruled-out) compares legal histories with the same incident state, instructions and phase convention. For a pair to produce the first difference in channel weights, both incoming amplitudes must be nonzero Gaussian integers. With the source on, the magnitude of the charge scale before mixing is at least two, so the pair carries at least four units of one sign. A field-induced change to the relative transport along two paths is a power of i. The smallest nonzero angle is π/2. This statement concerns the paths’ relative phase factors. It puts no such restriction on the phase of an arbitrary sum of amplitudes.

There is a further [identity for the vacuum sweep](../runs/2026-12-26_walk_plasma2.md#3-exact-alias-in-the-three-density-sweep). Start at zero fields with the same links and triple all incoming amplitudes at fixed K, phase charge and routing. Fields and currents scale by nine. At each common legal tick the difference in link kicks is −8(E/4), a multiple of four quarter turns. The links therefore agree again and normalized weights coincide at densities in ratio 1:9. This depends on common scaling and the stated vacuum assumptions.

In [the failed subtotal](../runs/2026-12-26_walk_plasma2.md#what-the-checks-found), eight eligible inputs times 16 phase choices times 24 routes give 3,072. The prediction also included eight inputs at cost four. The later check found no low-cost changes. In the 4 × 4 test, 24 of 64 histories differed from both controls, including a change at exactly four units. These checks show finite responses without establishing a dilute oscillation.

#### Checking the uniform restoring motion

The calculation predicts how long one slow swing should take. In the [small-pulse approximation](../runs/2026-12-26_walk_plasma3_REGISTRATION.md#prediction-independent-of-the-measured-record), let n be mobile charge per cell, g = 355/904 and ω the angle advanced per tick. The one-step delay between a phase change and a current response gives

    4 sin²(ω/2) cos(ω) = g n / 2
    cos(ω) = (1 ± √(1 − g n)) / 2.

The plus sign gives the slow period 2π/ω. Both branches contribute to the reference traces. The [scoring rule](../runs/2026-12-26_walk_plasma3_REGISTRATION.md#decisions-fixed-before-execution) requires at least seven downward zero crossings. For a field e falling through zero on the next step, interpolate at t + e(t)/(e(t) − e(t+1)). Divide the interval from first to last by the number of gaps. For each endpoint b of the [predicted bracket](../runs/2026-12-26_walk_plasma3.md#measured-periods), require the absolute difference between the measured period and b divided by b to be at most 1%. Each setting gave 9, 18 and 28 crossings in order of increasing density.

[Over all 1,024 samples](../runs/2026-12-26_walk_plasma3.md#error-and-cost-accounting), the sum of squared errors divided by the reference sum of squares had to be at most 1/400 for the field and for the velocity separately. Comparing two settings after scaling by the initial pulse used a tighter limit of 1/10,000 against the unit-pulse reference. The largest bounds for velocity were 0.000001116951 and 0.000002020315 respectively. The detector uses east minus west arrival weight divided by all arrival weight. A uniform density alone cannot reveal the flow.

**Cost of smaller rotations.** The [rational rule](contracts/CONTRACT_RationalPhaseWalk_v0.1.md#1-admissible-slices) has raw weight 4 × 2ᵗ × L² per cell, where L is the shared integer factor of the amplitude denominator. The [storage bound](contracts/CONTRACT_RationalPhaseWalk_v0.1.md#5-state-root-and-storage) gives L exactly 1 + 62t bits at the base resolution and 1 + 64t at twice that resolution. At tick 1,024 this means 63,489 and 65,537 bits. An 8,193-byte budget for L alone allows 1,057 and 1,024 ticks respectively. [All original XB-3 runs stopped at 1,024](../runs/2026-12-26_walk_plasma3.md#error-and-cost-accounting). A sufficiently small angle still rounds to zero at fixed resolution. The angle guard can halt a run before it reaches the storage limit. The later [AB comparison](../runs/2026-12-26_rational_phase_walk_cleanroom.md#evidence-and-scope) reached tick 1,057 for the base case at 9/64 with both connections active.

#### Checking the standing waves

In [XB-4’s local plan](../runs/2026-12-26_walk_plasma4_REGISTRATION.md#box-and-preparation) the position label is r = x − y modulo 32. Cells one step east and one step north together have the same r, so we need only 32 representatives for this particular starting pattern. All updates still use neighbours. For m = 0, 1, 2, 3 let k = 2πm/32. The physical wavevector is (k, −k). With the same g as in XB-3, the [small-signal prediction](../runs/2026-12-26_walk_plasma4_REGISTRATION.md#derivation-in-advance-of-measurement) uses

    n = 9/64,    C = cos k,    A = g n (1 + C)/2
    cos(ω±) = (C ± √(2 − C² − A))/2
    slow period = 2π/ω+.

At k = 0 this reduces to the uniform formula above. The plus sign gives the slower oscillation because a larger cosine corresponds to a smaller angle here. The [measured order](#how-does-stripe-spacing-change-the-period) was T₁ > T₀ > T₂ > T₃. A formula that simply adds a positive multiple of k² to the squared uniform frequency would predict a shorter first period and miss that turn.

**Why P₁ > P₀?** Here Pₘ denotes the period at m repeats. As [Gemini SX](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md) observed, averaging at the link centre gives A = gn cos²(k/2) = gn(1 − k²/4 + O(k⁴)). This weakens the coupling at order k². The [free walk](../runs/2026-12-26_walk_plasma4.md#prediction-and-measurement) has Ω = acos(cos k / √2) − π/4 = k²/2 + O(k⁴). Its **squared** frequency first contributes at order k⁴. The link effect dominates at m = 1. Evaluating the full coupled root gives the opposite trend for m = 2 and 3. The calculated slope dω₊/dk at m = 1 is about −0.00175 in r per tick. The standing-wave measurement timed cycles at fixed locations.

**Why time peaks?** The fixed background leaves a steady part of the field. Its predicted fraction is 2(1 − C)² / [2(1 − C)² + A]. At m = 3 it is about 0.529, so a raw zero crossing can disappear. To [time the slow oscillation](../runs/2026-12-26_walk_plasma4_REGISTRATION.md#gates-fixed-for-all-histories), project the measured field onto the prepared pattern, take a centred difference to remove the steady term and smooth it with the order-16 binomial weights to suppress the fast beat. Interpolate the downward crossings of that filtered difference. Neither predicted frequency enters this timing operation.

The separate spatial test retained the steady term and fast beat. In each connected history it used all 32 positions at 136 arrival times, or 4,352 values each for field and current. For each series the total squared error divided by the total squared reference had to stay at or below 1/400. The largest [relative root-mean-square bounds](../runs/2026-12-26_walk_plasma4.md#prediction-and-measurement) were **0.04859% for field** and **0.10023% for current**, each below 5%. Applying the same timing filter to the analytic traces *after the run* gave periods within 0.00009 tick of the measurements. That diagnostic leaves the original tests unchanged.

The [uniform case in XB-4](../runs/2026-12-26_walk_plasma4.md#compatibility-cost-and-reproduction) used a new pulse, link representation and timing procedure. Its 37.499979 ticks and XB-3’s 37.499560 come from different measurements. A separate check using the original representation matched all 371 compared slices and projected state fingerprints. The integer scale L reached 59,494 bits at tick 136 in the new runs.

**What balanced?** The [local rule](contracts/CONTRACT_RationalPhaseWalk_v0.2.md#exact-checks-and-their-limits) kept the total walk weight, mobile charge, continuity, Gauss’s law and signed work balance exact. In the feedback-off arm a compensating charge and current let the walk move without changing the field. With phase transport off, the measured current vanished. The steering operation can exchange momentum with its support. Neither a closed mechanical energy and recoil model nor agreement in every direction follows from this diagonal test.

#### Checking the two rhythms and the sign test

[BC’s local plan](../runs/2026-12-26_spectral_xb34_REGISTRATION.md) uses all 1,025 samples per XB-3 record or 137 per XB-4 record, including the start in each case. Only the 13 fully connected positive records enter the fit. For XB-4, weight the electric field by the starting pattern and normalise by its initial projection. Differences remove the constant for a first frequency estimate. Then fit the original samples to

    D + S cos(ωs (t + 1/2)) + F cos(ωf (t + 1/2)).

The [estimator](../src/simtheory/spectral.py) receives no predicted frequency or bracket. The simulation and sign comparisons use integers. The offline fit uses floating point. P1 required a slow period strictly inside the bracket, a fast frequency error at most 0.0001 radian per tick, a fast amplitude of magnitude at least max(0.001, 5 × residual RMS) and a slow amplitude of magnitude at least 0.1. [All 13 passed](../runs/2026-12-26_spectral_xb34.md#what-the-timing-test-found). The largest fast error was about 0.000014 radian per tick. Letting each tone choose its phase was a separate sensitivity check.

P2 used exact integer sums over both axes, including the controls. The velocity for a wave was the measured current J divided by the *initial* mobile density n. It remains observable when feedback is off. [XB-3 admits only a positive pulse at launch](../runs/2026-12-26_spectral_xb34.md#what-reversed-when-the-pulse-changed-sign). BC evolved both signs with the exact spin equations and checked the positive run against production at every tick. XB-4 used the production rule for both signs, recomputing the fixed background charge for each. Both projections used the weights from the positive run. All 29,319 positive slices reproduced the two published streams of state fingerprints.

| Paired histories | Same-link field | Same-link velocity | Both projected | Both reflected |
| --- | ---: | ---: | ---: | ---: |
| XB-3, all settings | 27/27 | 27/27 | 27/27 | 27/27 |
| XB-4, uniform | 3/3 | 3/3 | 3/3 | 3/3 |
| XB-4, m = 1–3, both on | 0/3 | 0/3 | 3/3 | 3/3 |
| XB-4, m = 1–3, feedback off | 3/3 | 0/3 | 3/3 | 3/3 |
| XB-4, m = 1–3, phase off | 3/3 | 3/3 | 3/3 | 3/3 |
| Total | 36/39 | 33/39 | 39/39 | 39/39 |

#### Checking the mirror links

Take r = x − y modulo 32, with m = 1, 2 or 3 repeats. The [XB-4 pulse](../runs/2026-12-26_sign_symmetry_REGISTRATION.md) on the positive x link is 2³⁰ cos((2r+1)mπ/32), rounded to the nearest integer with ties to even. Translating by 16, 8 or 16 stripes respectively changes its sign and preserves the carrier. The last shift spans three half wavelengths. Translation commutes with the update. Weight the shifted field by the original pattern and sum over the ring. Reindexing places the shift on the weights, which change sign. That proves the reversal of the projected signal.

**Why the extra cell?** A positive x link joins r to r+1. Reflection sends it from −r to −r−1. To read it in the positive direction, start at −1−r and reverse its sign. A positive y link runs from r to r−1, so its partner starts at 1−r. In the [two-amplitude reduction](../runs/2026-12-26_sign_symmetry.md#which-transformation-commutes-with-a-step), reflection exchanges the two amplitudes. The kick changes sign, nearest-even rounding preserves that change and the rotation becomes the complex conjugate. The two hop equations exchange places. The current and field therefore keep the pairing at each step, while density reflects without a sign change. An asymmetric input must itself be reflected. For the tested starts the required reflected pulse is already the negative pulse.

**Why does the same-link test first fail at tick 3?** Let a(r) and b(r) be the x rotations from one and two initial kicks. A star denotes complex conjugation. Let Δu be the sum of the two signed velocities at the same link, with u = J/n. The [hop calculation](../runs/2026-12-26_sign_symmetry.md#where-the-even-part-enters) gives

    F(r) = Re{ b(r−1)b(r) [a(r−2)a(r)* − a(r−1)*a(r+1)] }
    Δu(3,r) = −[F(r) + F(r+1)] / 4.

The first hop has zero current. The next current reverses exactly. By the third hop, amplitudes carrying different phases have mixed. Their weights contain a term that survives adding the two signs. At x link 0 with both connections active, ΔJ = (9/64)Δu is about 1.181 × 10⁻¹¹, 4.045 × 10⁻¹¹ and 6.953 × 10⁻¹¹ for m = 1, 2 and 3. The field sum is −ΔJ. With feedback off the probe still sees the difference while the field sum is zero.

The [CE-1 tests](../tests/test_sign_symmetry.py) matched all 12 × 32 × 2 = **768** third-hop comparisons exactly on both axes and checked reflection and projection across 137 slices per pair. The 1,644 roots from the positive starts reproduced the original aggregate digest. This extends the [earlier edge-zero witness](../tests/test_spectral_witness.py) for the XB-4 sector. The BC counts above include the uniform XB-3 records as well. The strict test allowed no same-link error.

#### Checking transverse light

[XB-5](../runs/2026-12-26_walk_light5_REGISTRATION.md) uses r = x + y with wavevector (k, k) and electric components (e, −e). The magnetic field responds to the changing circulation of the electric field. [RationalPhaseWalk v0.3](contracts/CONTRACT_RationalPhaseWalk_v0.3.md) retains the two field updates already present in v0.2. An applied current drives the field, and its work is recorded separately from the walk’s work.

**Why smooth out the turn?** The walk keeps a running total of field kicks. It chooses a rotation from a staircase of allowed angles. Adjacent totals can select the same step. The slope inside that step is zero. The smooth calculation lets the turn vary continuously and predicts what a small pulse spanning many steps might do. Comparing with the actual finite pulse tests that approximation.

For density n = s²/64 and g = 355/904, define C = cos k and u = 2 cos ω. The smooth small-signal prediction keeps both moving pairs of walk amplitudes. Eliminating them gives

    (u − 1 − C)(u² − 4 + 4C²) + gnCu = 0.

This is a prediction for the discrete grid in the smooth phase limit. The actual run uses finite pulses and rounded phase choices. At k = 0 the slow root has u = 1 + √(1 − gn). The two cutoffs ωₚ are 0.111179 and 0.167539 radians per tick. For vacuum light, u = 1 + C gives a limiting speed of half a cell per tick along the normal.

**Standing waves.** For k = π/12, π/8 and π/6, select the largest u. At each density a [separate fit](../runs/2026-12-26_walk_light5.md#standing-waves) uses the projected field, a 13-point filter and a search over 0.05–0.80 radian per tick. The search starts without a predicted frequency. The largest of six connected frequency errors was 0.0046782%. The simple continuum estimate √(ωₚ² + k²/2) lay 0.73% to 2.52% below the discrete prediction. Only the discrete prediction set the 0.5% test.

**Driving from rest.** Fix u and use the largest real C. For the slow drive C exceeds one. Write C = cosh κ. One step in r advances 1/√2 cell along the normal, so the amplitude length is 1/(√2 κ) cells. For the fast drive use k = acos C. These [four fits](../runs/2026-12-26_walk_light5.md#driving-the-medium-from-rest) each ran for 128 ticks on a periodic 24 × 24 grid.

| s | Drive in radians per tick | Quantity | Predicted | Fitted |
| ---: | ---: | --- | ---: | ---: |
| 2 | π/40 | Length in cells | 6.421264 | 6.421392 |
| 3 | π/40 | Length in cells | 3.459932 | 3.460168 |
| 2 | π/9 | k in radians per r step | 0.463518 | 0.463522 |
| 3 | π/9 | k in radians per r step | 0.421518 | 0.421583 |

[Gemini SX](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md) independently estimated about 3.46 cells at s = 3 using a simpler light dispersion with a plasma gap and a drive of ωₚ/2 (about 0.08377 radian per tick). XB-5 used π/40 (about 0.07854) and the coupled cubic above. The two estimates agree on the scale. Only the second prediction determined the test. [Gemini SZ](../handoff/reviews/REVIEW_SZ_XB5_Gemini_2026-12-26.md) recovered the coupled cubic and the factor of 1/√2 in the length. [Grok SY](../handoff/reviews/REVIEW_SY_PR116_Grok_2026-12-26.md) obtained C = 1.02095636 and a length of 3.45993211 cells for the denser case.

The [time regression](../runs/2026-12-26_walk_light5.md#what-the-fit-can-establish) uses three predicted free modes at each spatial Fourier index to remove ringing. The spatial fit then estimates a decay rate including the periodic image or fits forward and backward waves with free amplitudes. Both length and wave number had a 2% limit, as did the profile RMS error. The fast fits required positive phase advance and a backward-to-forward amplitude ratio below 1/4. The ratios were 0.143 and 0.058 in density order. Other branches exist and some grids can have a linear instability near C = 3/5. This result covers the selected long-wave branch.

**What balances?** The [audit](../runs/2026-12-26_walk_light5.md#audit-and-replay) covered 1,952 ticks, including 1,440 in standing waves and 512 with an external drive. The integer continuity and Gauss residuals vanished throughout. Staggered field energy plus signed work by the walk and generator stayed at its initial value. The support can exchange momentum. This accounting leaves a closed energy law for matter and field open.

#### Checking the turned waves

**Direction.** [XB-6](../runs/2026-12-26_walk_light6_REGISTRATION.md#free-2d-waves) kept the v0.3 update. On full grids at n = 4/64 the two axial wavelengths were 40 and 4 cells. The tilted wavevectors were (2, 1) and (2, −1) in units of π/8 per cell. The vacuum prediction is 0.432915316 radians per tick for each tilted wave. The walk groups east with north and west with south. A reflection across the x axis preserves the vacuum result but exchanges north and south relative to the walk’s mixing partners.

**Two different predictions.** The [linearised update](../runs/2026-12-26_walk_light6.md#where-the-prediction-comes-from) advances 13 quantities per wavevector. Its eigenvalues predict the frequencies of individual oscillations, called poles here. A finite record can contain several of them. The plan therefore ran the same estimator on the calculated linear trace to predict how the short record would shift the measured frequency. The estimator compares two windows offset by one tick. It chooses the strongest fitted line in a fixed band without using the predicted pole to find it.

| Southeast minus northeast | Radians per tick |
| --- | ---: |
| Difference between poles | 0.009516729 |
| Predicted difference after fitting the short records | 0.009424699 |
| Measured difference | 0.009424671 |

The measured split differs from the pole split by **0.967%**, within the 5% limit. The short-record prediction accounts for nearly all the difference. The reported split uses the underlying estimates before rounding the individual frequencies. The largest relative error over 24 standing histories was 0.053082% against the pole and 0.000048% against the short-record prediction. The respective limits were 0.5% and 0.05%. These are fixed tolerances. They give no sampling confidence level.

**A check on that distinction.** On the 40-cell axial wave the pole at 0.111399019 lies above the short-record interval ending at 0.111395503. The measured line at 0.111339886 passes both tests. This row also had the largest ratio of longitudinal to transverse root mean square field at the injected wavevector, 77.2%. Passing the transverse frequency check allows a substantial field along the wave. The [stability warning](../runs/2026-12-26_walk_light6.md#exact-accounting-and-scope) gives a calculated growing mode at (π/6, 0) with multiplier magnitude about 1.0554. That mode was outside the time-domain test.

**Speed.** For the [diagonal packet](../runs/2026-12-26_walk_light6.md#following-a-wave-packet), write P(u,C) for the cubic in [the transverse test](#checking-transverse-light). Since the wavevector magnitude is √2 k, implicit differentiation at k = π/8 gives

    v_group = −P_C sin(k) / [2√2 sin(ω) P_u].

Here P_C and P_u denote partial derivatives. On a ring of 128 stripes, weight each stripe by the square of the x component of its electric field. The angle of the weighted circular mean tracks the packet across the seam. Fit its unwrapped position in cells over ticks 14–64. With the walk connected, the speed was 0.468243330 cells per tick against 0.468884843 predicted. Both controls gave 0.496048332 against 0.495126426. The allowed relative error was 3%. The circular concentration stayed above 0.88 against a minimum of 0.70. This measures one diagonal intensity centre. It leaves oblique packet speeds, energy transport and the signal front open.

**Pulse size.** Compare traces normalised to their initial height. Let A be the stepped walk, S the smooth nonlinear calculation and L its linear approximation. The leading smooth correction is cubic in pulse height. Doubling the pulse multiplies that term by eight before normalisation and by four afterwards. Over 81 slices the [measured ratios](../runs/2026-12-26_walk_light6.md#separating-the-amplitude-effects) of root mean square differences were

| Density | Smooth correction S − L | Stepped minus smooth A − S | Total A − L |
| --- | ---: | ---: | ---: |
| 4/64 | 4.00000 | 0.59805 | 0.58099 |
| 9/64 | 4.00000 | 0.61448 | 0.68542 |

Only the first column of ratios had a 3.8–4.2 gate. Signed differences add before squaring. Their root mean square sizes need not add. S and L are offline comparisons. The 27 histories used the integer rule throughout. Local continuity, Gauss’s law and the signed field and work balance held over 1,920 steps. Whether a closed matter Hamiltonian or a continuum limit exists remains open.
#### The mirror calculation

The [DB derivation](../runs/2026-12-26_walk_light_chiral.md) eliminates the moving amplitudes from the small-signal equations. Write the components of the wavevector as kₓ and kᵧ. Let C = cos((kₓ − kᵧ)/2) and U = cos((kₓ + kᵧ)/2). Reflecting one coordinate exchanges C and U. In the difference between the two frequency polynomials evaluated at a common frequency, the factor

    C² − U² = sin(kₓ) sin(kᵧ)

vanishes on either axis. For a typical tilt it survives. This factor alone does not give the size or sign of the frequency split. The coupling and the choice of oscillation matter. With the phase kick off, both orientations share the vacuum field equation. With both connections on, the east–north and west–south responses change the equation. Half turns and the two diagonal mirrors preserve the physical response. The grid’s other four square symmetries need not survive.

At n = 4/64, compare (π/4, π/8) with (π/4, −π/8). The shared vacuum frequency is 0.432915316 radians per tick. With feedback the predicted southeast minus northeast split is +0.009516729. The fit decides how many weak oscillations to keep by applying a relative cutoff. Only this resolution setting changes between the two rows.

| Same 65 samples | Cutoff | Fit predicted for the short record | Fit to the integer wave |
| --- | ---: | ---: | ---: |
| Original XB-6 | 0.001 | +0.009424699 | +0.009424671 |
| DB | 0.0001 | +0.009516759 | +0.009516727 |

The first row gives the published **2.04%**. The second keeps weaker lines and supplies the DB score. Neither changes the other test’s decision. On a 32 × 32 box, (8,3) and (5,3) in units of 2π/32 each switched which mirror oscillated faster between n = 1/64 and 4/64. The result concerns the strongest selected line. Two densities cannot locate a crossing or tell whether the same branch was followed throughout.

Across the 160 histories, the [exact translation reduction](../src/simtheory/walk_light_cyclic.py) covered 10,240 steps. All 152 nontrivial index reflections passed. The largest absolute error against the predicted difference of mode frequencies was 3.04 × 10⁻⁷ radians per tick. The 360 symmetry equalities reuse the same histories.

#### Checking growth on the grid

[EA](../runs/2026-12-27_walk_instability.md) tests two different statements. The [four targets](../runs/2026-12-27_xb6_linear_instability_map_REGISTRATION.md) preceded the integer measurements in Git. The [local protocol](../runs/2026-12-27_walk_instability_REGISTRATION.md) fixes how to extract the growth rate and check the wider smooth calculation.

**Integer waves.** The fit uses the transverse electric component at the injected wavelength. It takes the largest log growth rate among fitted components contributing at least 2% of the signal norm. The fit stops before the next unrounded angle reaches 0.002 radian in magnitude. Recording stops before 0.0035 or after tick 400. The three growing fits ended at ticks 82, 94 and 63. The underlying runs reached 95, 108 and 72. The four original decisions already hold by the production limit of 136. Beyond that limit only the experimental translation recurrence continued. C1’s rate through tick 136 was 0.00000006. Through 400 it was 0.00000216. The additional steps leave the production rule unchanged.

**Smooth model.** Test each wavevector by asking whether a one-tick multiplier z has magnitude above one. Rounding in a direct numerical solution can split a repeated neutral root into an apparent growing and shrinking pair. The [second calculation](../src/simtheory/walk_stability.py) reduces the 13-component characteristic polynomial to (z − 1)³ z⁵ P(z + 1/z), where P has degree five. All five roots must be real and in [−2, 2] to rule out exponential growth. A Sturm calculation counts real roots and shifted coefficient signs test the endpoints. Classifications agreed at 64 and 100 decimal digits. This is a numerical check. Repeated roots can still allow polynomial growth.

| Density n = s²/64 | Original 64² flags | Resolved unstable on 64² | Resolved unstable on 256² | Share on 256² |
| --- | ---: | ---: | ---: | ---: |
| 1/64 | 3,427 | 366 | 6,160 | **9.40%** |
| 4/64 | 3,464 | 690 | 11,620 | **17.73%** |
| 9/64 | 3,546 | 1,006 | 16,806 | **25.64%** |

The original screen flagged log growth above 10⁻⁹ per tick. Its roughly 84–87% on the coarse grid overcounted neutral cases. Each corrected percentage weights the 65,536 sampled points equally. It estimates neither an exact area nor the fraction of all integer launches that grow.

**Long waves.** The earlier claim of a nonzero limiting growth rate along x also needs correction. At zero wavevector all multipliers have magnitude one. By continuity the maximum log growth tends to zero on every approach to that point. On the x axis, put q = sin²(kₓ/2) and α = (355/904)s²/256. Then P(2) = 4q(q + 4α)(q − α) is negative for 0 < q < α. Since P is monic, it has a root above 2. Growth can therefore be positive at arbitrarily long finite wavelengths while its rate tends to zero.

#### Measuring the drift

For [XB-8](../runs/2026-12-27_walk_crossed8.md), e and b count electric and magnetic phase changes in units of 1/256 of a turn. The sideways forecast for nonzero b is −e/b cells per tick, equivalent to `−Ex/(4 Bz)` in the raw field arrays. The factor of four comes from the field update. The control launches at b = 0 use reflection symmetry and no division.

Integrating the current keeps track of crossings of the periodic boundary. The [plan](../runs/2026-12-27_walk_crossed8_REGISTRATION.md) uses three triangular moving averages of that displacement. The first and last give the full-window velocity. The middle one splits the window into two checks that share data. For the doubled drive the final displacement alone gives −16.6173/120 ≈ −0.13848, outside the 10% band around −0.125. Averaging out the circular motion gives −0.12136230, inside the band. The largest error in either component over a half-window was 5.002% against a 20% limit. The two gauges agreed exactly across 1,185 pairs of snapshots including the starts.

The four controls used two magnetic fields without an electric drive, a symmetric point launch with only the electric drive and the same launch with neither field. A zero mean displacement for that symmetric launch says little about an arbitrary starting packet. Changing box size also changed the preparation and observation interval. Two sizes cannot establish convergence.

At fixed e/b = 1/8, the speeds for (L, e, b) = (16, 2, 16) and (32, 1, 8) differ by 0.00094665 cell per tick. The [correction terms](../runs/2026-12-27_walk_crossed8.md) help explain why agreement can be deceptive. At (16, 1, 16) the first term alone gives −0.04763008 against −0.0625. A gradient contribution of −0.01628119 offsets much of that shortfall. Including the remaining terms gives −0.06115253. [TI](../handoff/reviews/REVIEW_XB8_EA_Gemini_TI_2026-12-27.md) suggests trying an asymmetric launch with b = 0.

[XB-8b](../runs/2026-12-27_walk_crossed8b.md#where-the-forecast-breaks) used the raw error 1 + 8 Vᵧ. The term A adds two contributions. One comes from loss of coherence. The other comes from a north–south gradient. The two partly cancel at weak fields. At b = 64 they reinforced each other in three of the four boxes. A exceeded its limit for every matched row at b = 64, 32 and 24. Seven also missed the total bound. At b = 24 the total error of 8.357% passed its 22.605% limit even though A failed. The other bounded terms passed throughout.

The fitted exponent uses the magnitude of the raw error at b = 64, 32, 16 and 8. The b = 24 check has no weight in it. With the 28-tick window throughout, the two exponents were 2.277589 and 2.320247. These extra fits do not replace the [registered decision](#how-fast-did-the-drift-error-fall).

**From a rate to a signed forecast.** In the [growing-box series](../runs/2026-12-27_XB8b_DIAGNOSIS.md) the three successive slopes were 0.692681, 3.962621 and 0.443499. The bound on the loss and gradient term A was β²/4, with β = 2πb/256. At b = 8, A was only 0.004108, while the finite-window endpoint term D was 0.015054 out of a net 0.021447. The term that matters most changes with the field.

[XB-8c](../runs/2026-12-27_walk_crossed8c.md#what-was-predicted) uses a frame that shifts one cell every eight ticks. In gauge B that translation offsets the phase advance. Resolve the prepared state into modes of the eight-step operator, then keep only pairs whose beat frequencies satisfy `|ω| < 2π/w` for a window of width w. This gives a prediction without fitting the measured currents. For δ = 1 + 8Vᵧ, zero means the target speed and δ above one means northward motion.

The maximum absolute discrepancies in δ, A and D were 0.0033017, 0.0005873 and 0.0028182. The first is 0.00041272 cell per tick. The sum of absolute δ misses fell from 4.046480 for the zero-error prediction to 0.006278. Excluded frequencies can still matter. For L = b = 16 and w = 24, the forecast of 0.010296 against 0.006994 met the absolute tolerance despite a miss of about 47% relative to the measured deviation. All 24 [deliberate changes](../experiments/walk_crossed8c_mutants.py) changed a forecast or decision. The forecasts use complex floating-point arithmetic with residual checks and no rigorous error enclosure. The integer walk supplies the observations.

#### The energy test in XB-9

Use the normalized walk state ψ and its current step operator U. The [preselected measure](../runs/2026-12-27_walk_radiate9_REGISTRATION.md#energy-test-and-prediction) K = −Im ⟨ψ, Uψ⟩ assigns −sin θ to a mode with phase θ. This signed measure can be negative. It need not order all modes by mechanical energy. A second measure, 1 − Re ⟨ψ, Uψ⟩, also rose relative to the control by 0.135043 and 0.025141 at flux 1/16 and 1/32.

Let W be the work returned by the field, the sum of the current times the average of the old and new electric fields. Let L be the change in K computed from just the links that switched phase, using the old state. The [local calculation](../runs/2026-12-27_walk_radiate9.md#what-the-energy-equality-means) checks each step independently.

    Change in K                 =  L
    Change in field energy      = −W
    Change in support           =  W − L
    Total change                =  0

The constant magnetic background drops out. The support entry comes from local work and phase changes. This equality holds for either sign of L. The separate [damping test](#who-supplied-the-energy) asks for a specific sign and size of the accumulated change. The [independent step check](../tests/test_walk_radiate9_oracle.py) and 35 detected mutations check the implementation. They leave the failed prediction unchanged.

**How can the two gains coexist?** No rule sets L equal to W. On the first step the old electric field is zero and the new one is the negative of the current. The field gains half the sum of the squared currents. No link switches, so L is zero. The support entry pays the entire increase even with feedback off.

**Retrospective diagnosis.** At each old state, [GC](../runs/2026-12-27_XB9_DIAGNOSIS.md#which-term-won-in-the-original-runs) also evaluated the cost of the opposite phase change. Half the sum gives the part unchanged by reversal. Half the difference gives the part that changes sign. The first outweighed the second at both fluxes.

| Flux | Sum unchanged by reversal | Sum changing sign | Total change in K |
| --- | ---: | ---: | ---: |
| 1/16 | +0.0670270091 | −0.0124651894 | +0.0545618197 |
| 1/32 | +0.0098706007 | −0.0010618404 | +0.0088087603 |

The fixed negative charge has zero current and does zero direct work. It still affects the field near the packet. In a [separate calculation](../runs/2026-12-27_XB9_DIAGNOSIS.md#what-the-pinned-profile-can-do-indirectly), neither the part of the potential due to charge separation nor the remainder reached the first switch threshold alone. Their sum did. The field total includes energy near the packet. Four point samples cannot measure the total energy that escaped. [XB-9c](#why-did-the-work-limit-fail) measured two closed boundaries for a prescribed source. The corresponding feedback measurement remains open.

**Registered XB-9b symmetry.** Write P = (−1)^(x+y) on each site. The local mixing step leaves this pattern alone. Every hop exchanges the two colours, including across the edges of this even grid. Thus UP = −PU. At tick t the partner state is (−1)^t Pψ. The squared amplitudes agree. They produce the same currents and hence the same next links. The overlap changes sign, so K and L reverse while W stays fixed.

The [controls](../runs/2026-12-27_walk_radiate9b_REGISTRATION.md) separate the work terms. A current around one square left the charge unchanged and gave field gain 2 with L = 0. A packet on one colour at a time kept K and L at zero for eight hops despite a link switch on tick 2. A longer neutral strip was a later diagnostic. Neither the strip nor the breakdown above entered the registered score.

#### Why did the work limit fail?

[XB-9c](../runs/2026-12-27_walk_radiate9c.md#the-condition-that-failed) measured the transverse field on a 384 × 384 grid. The phase order stayed at 16. In this experiment q denotes the **mobile charge**, which took values 2, 3 and 4. Only the native charge-4 path advanced the integer walker. Each response calculation started from zero and used the same crossings scaled by q/4, with the compensating charge scaled too. The readout used floating point outside the ledger. The global field separation is an analysis step. It does not enter the local update.

Let I₂₂ and I₃₀ be the signed outward totals. Between the squares, D is the change in stored transverse energy from tick 101 to 180, and W is the work received by the projected current. The balance is **I₂₂ − I₃₀ = D + W**. The three absolute residuals were below 9 × 10⁻¹⁶ in the scored calculation.

| [Registered check](../runs/2026-12-27_walk_radiate9c_REGISTRATION.md#decision-fixed-before-measurement) | Result across the three charges | Decision |
| --- | --- | --- |
| Flow divided by q² at each radius | Constant within the relative tolerance of 10⁻¹⁰ | PASS |
| Difference between the radii | 1.39374% of I₂₂ against 3/79, about 3.79747%, plus 10⁻⁹ in energy units | PASS |
| Stored energy change in units of I₂₂/79 | 0.04958 against a maximum of 2 | PASS |
| Work magnitude in the same units | 1.15064 against a maximum of 1 | **FAIL** |

At q = 4 the balance reads 2.801990186 − 2.841042740 ≈ 0.001758437 − 0.040810991. The work magnitude exceeded its 0.035468230 allowance by 0.005342761, or **15.06% of the work limit**. The **1.39374%** in the table compares two fluxes. Its denominator is the entire inner flow.

**[IB’s retrospective calculation](../runs/2026-12-27_XB9C_DIAGNOSIS.md#where-the-term-lives).** Write the current used for the reading as `J_T = J − J_L − J_0`. Here J is the physical current, J_L is the longitudinal part found from charge buildup across the grid and J_0 is the spatial mean. For each term multiply by the same transverse electric field averaged over the step, weight each edge by half the number of adjacent faces in the region and sum over the 79 steps.

| Contribution at charge 4 | Signed work between squares |
| --- | ---: |
| Physical current J | −0.000000320 |
| Subtract longitudinal current J_L | −0.040311504 |
| Subtract spatial mean J_0 | −0.000499167 |
| Total for J_T | **−0.040810991** |

Across the periodic grid a divergence-free field has zero summed overlap with a gradient. Restrict the sum to the band between the squares and the weights change at each boundary. Summing by parts leaves **+0.011659210 at the outer cut and −0.051970714 at the inner cut**. Together these give the longitudinal row, **98.78%** of the signed work. The negative sign means energy enters the transverse balance. It gives no evidence of substantial mechanical work by nearby moving charges.

The separate diagnostic closed the balance to 1.69 × 10⁻¹⁵. Dropping the first tick, the last tick or both kept the work at least 1.12075 times the corresponding limit. The overlap recurred at the orbital frequency. These checks leave the scored window and decision intact. [Gemini TO](reviews/REVIEW_XB9c_XB8c_Gemini_TO_2026-12-27.md) independently reached the same interpretation.

The charge check used three nonzero loads and the ratio I/q². It did not fit a free exponent or separately score a zero-charge orbit. The common source makes the three misses correlated. The [control tests](../experiments/walk_radiate9c_mutants.py) caught all 25 deliberate faults on small cases. The work limit was a prediction about that region and that time window. The balance equation alone cannot guarantee it.

#### Two frequencies with mobile ions

For [LatticeEM v0.5](contracts/CONTRACT_LatticeEM_v0.5.md#4-two-longitudinal-branches) let M and I be the electron and ion masses, N the uniform reference density, u = N/M and v = N/I, setting v = 0 when ions are fixed. In this separate contract K is a pressure switch, 0 or 1. Let k be the angle per cell and ω the angle per tick. Without rounding or transfer limits the linear rule gives the following relations.

    L = 4 sin²(k/2)       s = 4 sin²(ω/2)
    s² − [u(1 + K L) + v]s + uv K L = 0.

With pressure off, the nonzero root is u + v. With pressure on and I = 16M, take both roots and convert each to ω = 2 arcsin(√s/2). For example, case A2 at N = M/8 and k = π/3 (two cycles in 12 cells) gave [0.062019856 and 0.509442839 radians per tick](../runs/2026-12-25_two_species.md#frequency-measurements) against 0.062019856 and 0.509442840 predicted. The fit uses all 1,023 interior time points in each series and estimates the frequencies without using the predicted values. Only the analysis uses floating point. The contract state remains integer throughout.

The [solver](../src/simtheory/contracts/lattice_em_two_species.py) uses separate old stocks to grant electron and ion transfers Fₑ and Fᵢ. Their contribution to E′ is Fₑ − Fᵢ. The [momentum check](contracts/CONTRACT_LatticeEM_v0.5.md#3-acceptance-and-work) covers matter, including the pressure impulse on nonuniform support. Total electromagnetic momentum, ion heat and transport of momentum by bulk flow lie outside this linear model.

### Section 4.3: quantum contracts, hardware evidence and quantum blocks

#### Auditing the gauge-walk rehearsal

For the historical 25 December run, use the [versions and calibration](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md#first-execution-and-provenance) in the rehearsal record with the `hardware-plan` packages. From the repository root the following command checks the archived local batch without drawing new shots.

```sh
PYTHONPATH=src python -O experiments/walk_gauge_hardware.py --check runs/quantum/2026-12-25_walk_gauge_fake_fez.jsonl --calibration runs/quantum/2026-12-12_fake_fez.calibration.json.gz
```

For each row let T be the absolute error in the D+ fraction. From 1,000 resamples of the observed counts take the 995th smallest error U. The [draft gate](../runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md) is max(T, U) + 0.02 < 0.10 for **each** row. A valid miss means FAIL. Malformed or incomplete evidence means INVALID. The observed contrast was (8,087 − 114)/8,192 = 0.973267. The two shared readout checks count once each. The estimate 2 + 0.00035 × 40,960 = 16.336 seconds assumes one future batch with no mitigation.

The [rehearsal record](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md) separates the pre-sampling text hash from the delivered draft hash. A later clarification to the prose and stricter checks in the runner left the machine plan, circuits, decision and first counts unchanged. A file audit checks internal consistency. A live attempt would need independent retrieval of the circuits and counts and reconciliation against job history. The draft authorizes no attempt or retry.

The delivered draft at `656009b` had the text hash in that record. The [three edits after SP](https://github.com/ChapmIndustries/simulation-theory/blob/fb7433df238a03900088e7463fc55f767cf886a1/runs/2026-12-25_walk_gauge_hardware_REGISTRATION_DRAFT.md) brought the draft text SHA-256 to `4b943dfdf013a6d893178b5b366daac590b056e5f73211f7a74e41daae326872` at `fb7433d`. They changed the requirements for a future freeze and clarified the virtual rotation. The earlier sample, executable plan and rehearsal record are unchanged. This hash identifies the amended draft only.

**26 December packet.** The [CC registration](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md) has SHA-256 `7a9226aa12cbef7fc8bbe69fc0a2e35621c6d1cf91e5d731d709147a8237dc41`. It freezes the rehearsal and prospective scoring while retaining the earlier targets. To check a saved simulation without a provider connection, run this command at the repository root.

```sh
PYTHONPATH=src python -S experiments/walk_gauge_hardware.py --verify runs/quantum/2026-12-26_gauge_walk_hw_fake_fez.json
```

Repeat with [Kingston](../runs/quantum/2026-12-26_gauge_walk_hw_fake_kingston.json) and [Torino](../runs/quantum/2026-12-26_gauge_walk_hw_fake_torino.json). Compare each result with the corresponding [transcript](../runs/2026-12-26_gauge_walk_hw_stdout.txt) section. Fez and Kingston return 0. Torino returns 1 for a valid scientific failure. A malformed record cannot establish that result. Both flux cases on fake Torino exceed the bound of 0.10. Its one-arm case passes. The [two diagnostic circuits](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md#results) do not alter the score.

The [runner](../experiments/walk_gauge_hardware.py) now includes a guarded one-job path. The [registration](../runs/2026-12-26_gauge_walk_hw_REGISTRATION.md#one-job-limits-and-aborts) fixes the device selection rule, wire, shot count and circuit order in advance. The three simulator scores cannot choose the device. The estimate of 16.336 QPU seconds assumes one batch. The plan requires 20 seconds available and a 20-second execution setting. A delayed timer can overrun it. Stop if a hard ceiling is essential. An uncertain response requires reconciliation of the same attempt, with no replacement job. Independent retrieval and the witnessed record are necessary to establish origin.

#### Auditing the Fez job

The [published result](../runs/2026-12-27_WE-AB-1_ibm_fez.md) identifies `ibm_fez`, wire 0, job `dco937ss3rfc73bhjf80`, and the reviewed revision [`90a0dfe`](https://github.com/ChapmIndustries/simulation-theory/commit/90a0dfe61d47e8d31225123b31b226ca23bab987). The packet review [moved to GO](../handoff/reviews/REVIEW_TA_PR117_Grok_2026-12-26.md) after a replay in the pinned environment. That decision covered readiness. Run the [second reader](../impl/weab1_second_reader.py) offline with `python -BS impl/weab1_second_reader.py` from the repository root to check the [archived files](../runs/2026-12-27_WE-AB-1_ibm_fez/).

**Scoring.** For each science row, T is the absolute difference between the observed fraction of zeros and the ideal fraction. U is the 995th smallest such error in 1,000 resamples of 8,192 trials using the fixed seeds. The rule requires max(T, U) + 0.02 strictly below 0.10 in every row. [ED](../runs/2026-12-27_ED_WEAB1_analysis.md) recovered the inclusive passing ranges of zero counts, 7,592–8,192 for zero phase, 0–597 for a half turn and 3,546–4,636 for one arm. All three passed (PPP). The largest score was 0.073955078125. The reader had seen the recorded verdict before analysing the data. Its independence lies in the implementation.

**What remains unresolved?** The submission stopped with `INVALID usage pending`. The archive reports two later read-only collections with identical raw bytes, one usage entry of zero and another of 13 seconds. The final record reports 13 seconds against a 16.336-second estimate and 20-second setting. The usage files alone cannot date those reads. The reported balance of 277 seconds out of 600 also needs provider confirmation.

The [comparison](../runs/2026-12-27_ED_WEAB1_comparison.md) preserves four cautions.

1. The account describes Claude entering the confirmations at Chris’s request under standing permission. The archive lacks independently attributable evidence of the specific typed confirmation and contemporaneous witness copies required by the [runbook](RUNBOOK_GaugeWalkHardware.md). Document that difference or supply the original evidence.
2. The forecast was **above 0.84**. It supplied a threshold, without a point prediction.
3. The redacted log has a retrospective [checksum](../runs/2026-12-27_WE-AB-1_ibm_fez/SHA256SUMS). No independent advance fingerprint of the original log is shown.
4. The stated offline check time and the Git timestamp for the note differ by 241 seconds if read literally. Original logs are needed to settle timing. Clock differences or rounding could matter.

To verify attribution, independently match the provider’s ordered inputs, options, layout, raw shot order, device and final charges. Check account history for additional attempts. Obtain the witness records for the intent and returned job ID. A local replay cannot establish those facts, and the job does not clear the separate hardware-block test.

#### Physical scope

Bell's theorem rules out local hidden-variable explanations of all quantum correlations under its stated assumptions, including independence of measurement settings and locality of outcomes (Myrvold et al. 2024). This is not a prohibition on local quantum gates or quantum cellular automata (Bisio et al. 2015), and entanglement does not permit faster-than-light signalling.

The quantum contracts specify precisely calculable small systems, corresponding circuits and predeclared acceptance rules. The experiments described here are not device-independent Bell tests, full quantum-state tomography or demonstrations of quantum computational advantage.

#### Quantum experiment records

Experiment records are chained and hash-checked. A checker can recompute their pass or fail verdicts from their raw counts without installing quantum software (`src/simtheory/quantum/record.py`).

The analysis plan is frozen before hardware measurements. A frozen registration is never edited to suit a result; it is superseded, if necessary, by a separately named registration. Earlier failures remain published.

These experiment records are distinct from the quantum-block protocol described below.

#### Contract 1: Hadamard walk

We implement the Hadamard walk (Kempe 2003) as an exact integer automaton. Its amplitudes are Gaussian integers (complex numbers whose real and imaginary parts are both integers) divided by a power of √2. Its quantum circuits are checked against that reference in continuous integration.

For t ≤ 2, the position distributions of the quantum and classical walks coincide. The registered position test therefore starts at t = 3, where they first differ.

The first hardware run, on IBM Fez, used five walk circuits at t = 3 to 7, with 3 to 4 qubits, up to 123 two-qubit gates and 8,192 shots per circuit, without error mitigation.

The frozen per-circuit rule asks that the measured distribution be less than half as far from the exact quantum distribution as from the classical distribution, with the required bootstrap bound below zero. The registered overall run rule is weaker: the t = 3 circuit and at least three of the other four circuits must pass.

Simulation supports the bootstrap rule's 1% false-pass budget per circuit: measured false-pass probability 0.7%, with a 95% interval reaching 1.2%. This calibration is evidence, not a proof of the budget for arbitrary hardware distributions.

**Position-distribution results.** All five circuits passed on each device.

| Tick | Two-qubit gates | TV to quantum, Fez | TV to quantum, Kingston | TV to classical, Fez | TV to classical, Kingston | Upper bound, Fez | Upper bound, Kingston |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 19 | 0.029 | 0.071 | 0.230 | 0.226 | -0.070 | -0.025 |
| 4 | 45 | 0.061 | 0.079 | 0.363 | 0.368 | -0.102 | -0.089 |
| 5 | 71 | 0.091 | 0.149 | 0.389 | 0.355 | -0.089 | -0.011 |
| 6 | 97 | 0.089 | 0.106 | 0.370 | 0.353 | -0.077 | -0.052 |
| 7 | 123 | 0.113 | 0.130 | 0.425 | 0.413 | -0.078 | -0.055 |

TV is total variation distance. The upper bounds in the table are the registered upper 99.5% bounds on the comparison statistic.

Sources: `runs/2026-12-12_walk_hardware_ibm_fez.md`; `runs/2026-12-13_walk_replication_ibm_kingston.md`.

The Kingston replication on 2026-12-13 was registered before the job. Kingston was noisier than Fez in its distance to the quantum prediction on every circuit. Two margins were thin; at t = 5, Kingston's upper bound was -0.011 against Fez's -0.089, with a pass requiring a bound below zero.

Both devices are IBM superconducting processors of the same family. This is a replication of the registered verdict, not of the margins, not a replication across independent hardware technologies and not evidence that the position register retained its relative phases.

#### Contract 1 extension: phase-sensitive walk

The position-distribution test cannot distinguish a coherent state from one that has lost its relative phases but retained its position probabilities.

The subsequent test Fourier-transforms the position register after the walk and measures it in momentum space. A state completely dephased between positions has expected interference contrast C = 0; the ideal coherent walk has C = 1.

The frozen circuit rule requires both:

- A lower resampling bound on C strictly above 1/2.
- An upper resampling bound on the total variation distance to the coherent prediction below the registered limit.

The second requirement matters because an incorrect state can produce high contrast.

The overall verdict depends on ticks 2, 3 and 4. Ticks 5 and 6 are measured and published but do not enter the overall verdict.

The noise-model rehearsal used IBM Fez and Torino calibration snapshots. Measured contrast ranged approximately from 0.57 to 0.92. The stress test falsely accepted 11 of 50,000 states constructed at the registered boundaries. These are simulation results, not hardware measurements or a universal false-pass guarantee.

The formerly pending experiment associated with pull request 48 has now run on hardware, with the following results.

| Device | Tick | Contrast | Lower contrast bound | TV | Upper TV bound | TV limit | Circuit result | Counts towards verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Fez | 2 | 0.865 | 0.826 | 0.043 | 0.061 | 0.125 | PASS | Yes |
| Fez | 3 | 0.922 | 0.863 | 0.040 | 0.057 | 0.125 | PASS | Yes |
| Fez | 4 | 0.722 | 0.643 | 0.069 | 0.086 | 0.107 | PASS | Yes |
| Fez | 5 | 0.641 | 0.577 | 0.089 | 0.108 | 0.104 | FAIL | No |
| Fez | 6 | 0.658 | 0.611 | 0.121 | 0.139 | 0.164 | PASS | No |
| Kingston | 2 | 0.807 | 0.773 | 0.123 | 0.139 | 0.125 | FAIL | Yes |
| Kingston | 3 | 1.079 | 1.021 | 0.104 | 0.123 | 0.125 | PASS | Yes |
| Kingston | 4 | 0.836 | 0.763 | 0.078 | 0.097 | 0.107 | PASS | Yes |
| Kingston | 5 | 0.632 | 0.576 | 0.103 | 0.122 | 0.104 | FAIL | No |
| Kingston | 6 | 0.713 | 0.676 | 0.100 | 0.117 | 0.164 | PASS | No |

Sources: `runs/2026-12-13_walk_momentum_plan.md`; `runs/2026-12-13_walk_momentum_ibm_kingston.md`; `runs/2026-12-14_walk_momentum_v2_ibm_fez.md`.

**Registered verdicts: IBM Kingston FAIL; IBM Fez PASS.**

The Kingston failure is specifically a failure of the closeness criterion at tick 2. The point estimate of the distance, 0.123, lies below the limit of 0.125, but its upper resampling bound of 0.139 does not. This is not proof that the underlying hardware distribution violated the limit. It establishes that the registered acceptance criterion was not met.

Kingston exceeded the contrast threshold at every tested tick. Its contrast above the ideal value at tick 3 is also evidence that the contrast statistic alone does not establish agreement with the predicted state.

Both devices failed the closeness criterion at tick 5, outside the overall registered verdict.

The Fez result is positive evidence of phase-sensitive behaviour under the tested preparation and measurement assumptions. It does not erase the Kingston failure. The cause of the difference between the two devices has not been established experimentally.

#### Contract 2: Schwinger model

The reference model describes charged particles and their electric field on a line (Martinez et al. 2016). Its four-site implementation uses gate angles with rational cosine and sine (40/41, 9/41). Every amplitude is therefore a Gaussian integer over a common denominator, and unitarity and charge conservation are exact integer identities.

In `src/simtheory/contracts/schwinger.py`, the mass and electric-field couplings relative to the hopping strength follow the trapped-ion experiment (Martinez et al. 2016). We chose the gate angles to make the arithmetic exact.

The draft rule kept only measurements with total charge zero, a filter called postselection. It required the particle density to be within 1/20 of the reference prediction and the measured distribution to be closer to the physical model than to the same model with its electric field removed.

The draft rule was insufficient: a wrong model with the field at three quarters of its correct strength passed.

ChatGPT, the contract's owner, reviewed the contract in four rounds, scoring it 8.5, 9.2, 9.5 and 9.6. The revised rule was frozen under pull request 49, registration `schwinger-n4-v1`, with the registration hash stored in the contract.

The frozen procedure uses four sites, ticks 2 to 7 and 16,384 shots. It applies three tests using exact integer comparisons rather than bootstrap resampling. All 17 registered tests must pass.

The added third test imposes an absolute total variation limit of 1/10 against the reference distribution.

Under the assumption of independent and identically distributed shots, the finite-sample inequalities bound false acceptance of a violated registered criterion at 1% per test and per run. They do not cover arbitrary systematic hardware errors, drift, or quantum evolutions that the measured basis cannot distinguish.

The contract explicitly records two exact ambiguities that outcomes in the chosen basis cannot resolve.

The measured distribution is conditional on charge neutrality. Both retained and discarded counts must be published, and a circuit discarding more than half of its measurements fails. A pass therefore establishes the registered conditional agreement, not unconditional hardware fidelity or complete verification of the underlying quantum evolution.

The frozen rule passed 17 of 17 tests on noise models of two IBM devices, with thin margins: the last tick's density error was 0.028, against an allowed 0.036. At six sites the model loses its signal after about three ticks, corresponding to roughly 100 two-qubit gates.

**None of the results above is hardware data.** The registered hardware experiment then ran once, on 2026-12-23, on IBM Kingston (80 seconds of processor time): **registered FAIL, 16 of 17 tests passed**. The electric-field test passed at all five ticks and the closeness-to-model test at all six, but at tick 4 the particle density was off by 0.040 against an allowed 0.037 ([run note](../runs/2026-12-23_schwinger_v1_ibm_kingston.md)). Registration v1 is closed.

On 2026-12-24 the second-device registration (`schwinger-n4-v2`) ran once on [IBM Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md) with the same margins. **Registered FAIL, 16 of 17 tests passed.** At tick 6 the distance between the measured and predicted distributions was 0.0963 against 0.0797 allowed. Every density and field check passed. The two devices missed different checks. Both registrations are closed.

Any new hardware attempt needs a new registration citing both failures, independent review, a freeze and explicit approval from Chris. Keep the margins intact. The [v3 draft](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) allows local simulation only. These tests are independent of quantum-block Registration A.

[Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md) recommended **FREEZE**. [ChatGPT VF](../handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md) recommended **FIX-THEN-FREEZE**. The [revision](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md#revision-2026-12-25-12-pm-et-still-draft) changed the question and how to explain LOW and HIGH. It left the 17 checks, 16,384 shots per circuit, echo depths, cut points and decision rules intact. On valid evidence a single missed science check gives FAIL. Incomplete evidence is INVALID.

For each physical pair used by a controlled-Z gate, the proposed job compares contrast after 64 such gates with contrast after zero. Under the assumed error model the ratio gives an effective rate. The [reading rule](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md#reading-fixed-before-collection) assigns UNRESOLVED if any pair lacks a usable reading. Otherwise LOW requires every upper endpoint below 0.004, HIGH requires every lower endpoint above 0.008 and OPEN covers the rest, including equality. Publish each interval or mark it unavailable. The two reference rates came from one simulated Fez layout with one seed per setting. A miss with LOW readings cannot by itself reject the model. A miss with HIGH readings leaves the cause undetermined. The comparison neither changes the primary verdict nor estimates the probability of a pass.

The [revised dictionary](../src/simtheory/quantum/schwinger_v3.py) has hash `1809f6aeb62d38329daace4f037e3b5e3d166d89dd4e636917c73d24f6ab8a59`. The [local `fake_fez` rehearsal](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md#revision-2026-12-25-12-pm-et-still-draft) passed 17/17, gave OPEN on the secondary reading and passed the audit of 42 records. Both outside reads are complete. The revised dictionary remains **DRAFT**. A freeze must identify the frozen hash. Hardware would also need Chris’s separate typed approval.

#### Quantum block: the initial software integration

The first quantum-block contract, `docs/contracts/CONTRACT_QuantumBlock_v0.1.md`, was written to connect a quantum region's state transition to an accepted measurement record.

At block boundaries the region has a classical basis state, one of six charge-neutral states of the four-site Schwinger model. A block carries a histogram of 4,096 shots from a two-tick circuit prepared in its parent's state.

The validator uses integer arithmetic to check:

- Reference probabilities quantised to a common denominator of 1,000,000.
- At least 80% charge-neutral shots.
- Total variation distance no greater than 0.10.
- Mean particle-number error no greater than 0.20.
- The successor and its state root according to the applicable selection rule.
- Consistency of charges and electric links with Gauss's law.

The original contract's demonstration advanced six blocks using synthetic counts, with 6% noise introduced by replacing reference draws with uniform four-bit words.

The demonstration's 40 admitted histograms for the same parent selected successors from the complete neutral basis set, `{3, 5, 6, 9, 10, 12}`. The original validator could not advance the region without an admitted record.

Those are historical properties of the original design, not current chain-5 requirements.

Source: `runs/2026-12-14_quantum_block_and_checkpoints.md`.

The original golden file, `tests/golden/quantum_block_v0_1.json`, contains the six-block demonstration and ten refused forgeries. It can be regenerated with `experiments/quantum_block_demo.py`.

An independently authored Go verifier, `impl/go/qblock/main.go`, subsequently reproduced the original software block hashes. Its nine tests run in continuous integration. This closes the second-language requirement for that original format, not for the later chain formats.

An experimental auditor and frozen circuit files also exist:

- [`archived: src/simtheory/quantum/qblock_audit.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_audit.py) rejects internally consistent substitutions of a circuit that was not fixed in advance, and reused job labels.
- `experiments/qblock_freeze_circuits.py` produces seven OpenQASM circuit files for Registration A.
- `tests/test_qblock_frozen_physics.py` checks the six physical-state circuits against the exact reference distributions to within two parts in 1,000,000.

Their applicability to the final chain-5 registration and contract still needs to be checked.

Source: `docs/ROADMAP_EVIDENCE.md`.

#### Selection rules and chain versions are different things

A selection rule specifies how the successor is drawn. A chain specifies which records may be submitted, in what order, and what happens if a submission fails.

There are three implemented selection rules and five successive chain designs in this history.

- **QRG6** is the project's name for its strict quantum-block registration format and checks.
- **Hardware admission profile** sets the rules for accepting a real device's job receipts and measurement records as evidence for a quantum block.

The 6 in QRG6 labels the registration checks on timing. The physical chain remains chain 5. For the paired steering tests and hardware journal rules see `runs/2026-12-17_qblock_steer_v7.md`, `experiments/qblock_hardware_run.py` and `src/simtheory/quantum/qblock_registration6_hw.py`.

- **Selection rule 1:** the producer knows the selection input in advance, and the submitted measurement counts determine the successor.
- **Selection rule 2:** the measurement is committed first; a subsequently published beacon value draws a successor from the submitted neutral-state histogram.
- **Selection rule 3:** the histogram is only a pass/fail gate. The successor is drawn from the quantised reference distribution, eliminating histogram-shaping gain for a single properly committed draw.

Rule 3 does not by itself prevent repeated draws, manipulation of commitments, manipulation of pulse selection or manipulation of the experiment's initial schedule. Those properties depend on the surrounding chain design.

#### Implemented record formats

The following table describes the actual checked-in software formats, not the unimplemented layouts of an earlier contract proposal. Byte lengths refer to the encoded records and exclude separate circuit and calibration sidecars.

| Chain | Record kinds and encoded lengths | Record contents and state effect |
| --- | --- | --- |
| Chain 1 | Measurement Record: 543 bytes | Parent, region, model and manifest commitments; circuit and calibration digests; provider identifiers; input state; counts and calculated statistics; selected successor and state root; verdict. An admitted passing measurement advances the region. |
| Chain 2 | COMMIT: 209 bytes; REVEAL: 688 bytes; FAIL: 77 bytes | COMMIT binds job label, histogram digest, commit pulse and previous chain head. REVEAL adds the embedded measurement record, selecting pulse and links. FAIL closes the commitment and consumes its job label but leaves the physical state unchanged. |
| Chain 3 | COMMIT: 209 bytes; REVEAL: 688 bytes; FAIL: 150 bytes | COMMIT and REVEAL retain the chain-2 shapes. FAIL now also includes the selecting pulse and forced successor, which advances the physical state. |
| Chain 4 | COMMIT: 209 bytes; REVEAL: 696 bytes; FAIL: 158 bytes; witness receipt: 140 bytes | Retains a committed digest; adds signed timing receipts and an arrival pulse to the closing records. A receipt identifies the subject, observed pulse, witness key and signature. |
| Chain 5 | REVEAL: 664 bytes; FAIL: 129 bytes; no COMMIT or witness receipt | REVEAL records the parent, height, scheduled pulse and embedded measurement Record. FAIL records the parent, height, scheduled pulse, reason and forced successor. Either advances to the same physical state. |

Encoding sources:

- `src/simtheory/quantum/qblock.py`
- [`archived: src/simtheory/quantum/qblock_chain2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain2.py)
- [`archived: src/simtheory/quantum/qblock_chain3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain3.py)
- [`archived: src/simtheory/quantum/qblock_chain4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain4.py)
- `src/simtheory/quantum/qblock_chain5.py`

The draft contract v0.2 proposed COMMIT, REVEAL and FAIL record lengths of 549, 513 and 351 bytes, which did not match the tested chain-2 software. That proposal was not adopted.

Contract v0.5 specified a 663-byte REVEAL and a 128-byte FAIL, omitting the record-kind byte present in the chain-5 struct layouts. Contract v0.6 (`docs/contracts/CONTRACT_QuantumBlock_v0.6.md`) adopts the implemented 664 and 129 bytes, and the reference file `experiments/golden/qblock_chain5_golden.json` is replayed from its own contents by a test. The implemented lengths in the table above are calculated from those structs, not claimed as new experimental measurements.

The contract also permits an opaque unsigned failure-reason code, whereas the current implementation permits only reason code zero. These are code-reading findings identified during preparation of this appendix; they have not been exercised in a new conformance run for this revision.

Sources: `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`; `docs/contracts/CONTRACT_QuantumBlock_v0.5.md`, record-layout and FAIL clauses; `src/simtheory/quantum/qblock_chain5.py`.

#### Attack measurements and design changes

All quantum-block attack experiments reported below use synthetic measurements, reference calculations or simulated beacon values. They are not experiments on IBM quantum hardware.

The probabilities are proportions of the specified target outcome. Where the reference probability and empirical honest baseline differ, both must be identified. Different experiments must not be treated as if they used the same random sequence or target distribution.

##### Chain 1: complete steering

In the original implementation, the selection position is calculated from public information available to the producer before it submits its histogram.

Grok's adversarial search found passing histograms that select any of the six charge-neutral successor states from the genesis parent. A producer who chooses an appropriate histogram can force its desired outcome rather than draw from the intended distribution.

- Script: `experiments/qblock_steering.py`.
- Test: `tests/test_qblock_steering.py`.
- Evidence: `docs/ROADMAP_EVIDENCE.md`, adversarial-review section.
- Trial design: an exact-search construction for each target, with a separate honest-histogram comparison configured for 10,000 draws.
- Baseline: the fetched evidence does not publish the individual honest selection fractions from that comparison.
- Attacked result: certainty for any target for which the passing histogram has been constructed.
- Provenance of the adversarial search: **reported by an agent, not rerun** in the available run record.

The independently run original software demonstration establishes that different admitted histograms can select different states; the adversarial construction establishes the stronger ability to choose the desired state deliberately.

Chain 1 is retained as an integration reference, not a secure selection mechanism.

##### Chain 2: residual histogram-shaping bias

Chain 2 seals the measurement counts before the selecting random value is published. This removes the ability to adapt the histogram directly to that particular value.

However, the producer can still submit a biased histogram that lies within the acceptance tolerance. A total variation tolerance of 0.10 permits the probability of an individual target to be raised by up to that tolerance, subject to the other acceptance conditions.

| Experiment | Trial basis | Reference share | Attacked share | Gain |
| --- | --- | ---: | ---: | ---: |
| Corrected rule-2 steering search | 100,000 sampled beacon values, with the reported histogram probability checked against the reference | 0.2217 | 0.3217 | approximately 0.10 |
| Rule-2 extreme-histogram verification | Direct probability calculation from a passing histogram | 0.2217 | 0.3215 | 0.0999 |
| Rule-3 equivalent shaping | Direct calculation; successor weights independent of accepted histogram | Reference share | Same reference share | 0 |

The first published steering estimate of about 0.01 was too small because the search had considered too narrow a range of histogram changes. The automated review of pull request 68 identified the larger vulnerability.

The first row is the reported corrected search result, not a claim that its exact sampled frequency equals the calculated histogram probability. Provenance of that standalone search result: **reported by an agent, not rerun** in the available run record.

The rule-2 extreme-histogram calculation and rule-3 comparison were rerun by the team during the chain-2 run.

Scripts:

- [`archived: experiments/qblock_steering_v2.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_steering_v2.py)
- [`archived: experiments/qblock_steering_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_steering_v3.py)

Evidence:

- `docs/ROADMAP_EVIDENCE.md`
- `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`

The rule-3 noise study used 200 synthetic histograms per tested noise level. Its honest pass rate was 1.000 through 200 parts per thousand noise and 0.980 at 300 parts per thousand. These results concern the repository's synthetic noise model, not arbitrary hardware noise.

##### Chain 2: abort-and-retry

A FAIL record consumes a job label but does not change the quantum basis, quantum height or quantum-state tip. The record-chain head still advances.

Because a new job label is free, a producer can see an unwanted selection, submit a FAIL and try again. The measurements involved can all be honest.

The probability of obtaining the target with r retries after the initial attempt, under independent draws with target probability p, is:

    P(target within r retries) = 1 - (1 - p)^(r+1)

Measured through the actual chain-2 code over 2,000 trials from the vacuum state, targeting state 6:

| Retries allowed | Measured target share | Predicted share | Mean FAIL records |
| ---: | ---: | ---: | ---: |
| 0 | 0.2225 | 0.2225 | 0 |
| 1 | 0.3880 | 0.3955 | 0.777 |
| 3 | 0.6465 | 0.6346 | 1.861 |
| 10 | 0.9385 | 0.9372 | 3.191 |

Script: [`archived: experiments/qblock_abort_retry.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_abort_retry.py).

Output: `runs/2026-12-15_qblock_abort_retry.json`.

Run note: `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`.

The attack was actually run by the team. It is a failure of the chain, not of the acceptance predicate. Placing selection rule 3 inside the same chain would retain this vulnerability.

The chain also has no independent evidence of when a REVEAL arrived. Its supposed deadline compares the predetermined selecting-pulse index with the commitment-pulse index plus the window. It cannot enforce a real arrival deadline.

The chain-2 delivery passed 38 tests. Its 20 seeded faults were ultimately all applied and caught after correcting a stale mutation pattern. The separately implemented selection rule 3 passed seven tests.

Neither the successful tests nor the improved single-draw selection rule made chain 2 safe for registration.

##### Chain 3: forced successor closes abort-and-retry

Chain 3 uses selection rule 3 and derives the physical successor from:

    forced_successor(selecting_pulse_value, committed_digest, current_basis)

A REVEAL applies that successor and, if its measurement passes, marks the block VERIFIED. A FAIL applies the same successor and marks it UNVERIFIED.

The team reran Grok's attack experiment:

| Attack | Trials | Honest measured share | Attacked measured share |
| --- | ---: | ---: | ---: |
| Abort-and-retry | 500 | 0.240 | 0.218 |
| Histogram shaping | 500 | 0.240 | 0.220 |
| Commit timing, in the tested scenario | 500 | 0.240 | 0.236 |

The differences show no gain beyond the sampling noise reported for that experiment, with a standard error of about 0.02.

Script: [`archived: experiments/qblock_abort_retry_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_abort_retry_v3.py).

Run note: `runs/2026-12-15_qblock_chain3_backdate.md`.

The zero-redraw property follows from applying the same successor regardless of whether the record is a REVEAL or FAIL. It does not establish that the commitment was made before the selecting pulse became public.

The chain-3 delivery passed 67 tests, including 24 planted faults after correction of the mutation harness. A replay flaw in which a FAIL could carry a corrupted selecting-pulse value was also fixed.

A producer can still prevent progress by failing to close a commitment. This is a liveness failure, meaning an inability to advance, rather than an opportunity to draw another physical state within the same admitted attempt.

##### Chain 3: backdating a commitment

Chain 3 checks the beacon value named by a record and the offset between the committing and selecting pulse indices. It does not check that the commitment existed before the selecting pulse was published.

An outside timestamp witness was assumed but was not required by the bytes checked during replay.

Claude measured the resulting attack through the real chain code over 400 trials, using synthetic histograms and a fake beacon. The target's reference probability was 0.2475.

| Candidate digests | FAIL closure, measured share | REVEAL closure, measured share | Predicted share |
| ---: | ---: | ---: | ---: |
| 1 | 0.235 | 0.250 | 0.2475 |
| 4 | 0.6525 | 0.660 | 0.6794 |
| 16 | 0.9875 | 0.9925 | 0.9894 |
| 64 | 1.000 | 1.000 | 1.000 |

For R independent candidate digests, the corresponding probability formula is:

    P(at least one favourable candidate) = 1 - (1 - p)^R

The FAIL variant can use arbitrary 32-byte digests. In the REVEAL variant every candidate is a passing measurement histogram. The steered block is accepted as VERIFIED, so verification status does not expose this attack.

Script: [`archived: experiments/qblock_backdate_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_backdate_v3.py).

Test: [`archived: tests/test_qblock_backdate_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_backdate_v3.py).

Output: `runs/2026-12-15_qblock_backdate_v3.json`.

Run note: `runs/2026-12-15_qblock_chain3_backdate.md`.

The attack does not require a colluding witness; there is no enforced witness in this version.

Chain 3 also lacks an arrival pulse from which to enforce a reveal deadline.

Chain 3 remains a software reference for forced advancement on failure. It is not frozen and is not cleared for hardware.

##### Chain 4: signed timing receipts

Chain 4 retains the forced successor based on the committed digest, selecting pulse and current basis.

It adds receipts signed by registered witnesses using Ed25519, a digital signature standard specified in RFC 8032. A committing receipt binds the commitment hash to the witness's observed beacon pulse. The witness must have seen the commitment before the selecting pulse. Closing records carry an arrival pulse, and their timing is also witnessed.

Grok's pure-Python signature implementation was rerun by the team. RFC 8032 section 7.1 vectors 1 to 3 passed, as did the twelve local signature tests. A separate one-off comparison of public keys, signatures and verification on 60 random keys and messages agreed with the established `cryptography` library.

The rerun of the backdating attack produced these results:

| Witness arrangement | Trials | Honest baseline share | Attacked result |
| --- | ---: | ---: | --- |
| Honest witness | 200 | Not applicable to rejection test | 200 of 200 backdated commitments rejected |
| Colluding witness, 1-of-1 threshold | 200 | 0.305 | Target share 0.995, gain 0.690 |
| One colluding witness, 2-of-3 threshold | 50 | Not applicable to rejection test | 50 of 50 backdated commitments rejected |

The attacked single-witness case used sixteen candidate digests. It measures target selection with the colluding witness's assistance; the test should not be confused with the separate passing-histogram REVEAL attack.

Script: [`archived: experiments/qblock_backdate_v4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_backdate_v4.py).

Output: `runs/2026-12-15_qblock_backdate_v4.json`.

Run note: `runs/2026-12-15_qblock_chain4_presign.md`.

These experiments were rerun, not merely reported by the code's author.

The honest-witness result closes the particular backdating attack from chain 3 under the tested witness assumption. The colluding-witness result states the cost of that assumption plainly.

The script also writes zero-valued abort, shape and timing gain fields directly rather than measuring all those scenarios independently. Those fields are not separate empirical demonstrations. In particular, the timing claim is contradicted by the withholding experiment below.

##### Chain 4: presigning and withholding

ChatGPT's finding P1-Q4-01 predicted that demonstrating a commitment existed before a pulse does not establish that it was the only commitment eligible to use that pulse.

Two attacks were then measured by Claude through the real chain-4 code:

- **Presign:** obtain witness signatures for R passing commitments on the same parent before the selecting pulse; publish only the one giving a desired successor.
- **Withhold:** obtain a genuinely timely signature for a commitment at each candidate pulse; inspect its successor and publish the first favourable commitment.

No witness needs to lie about time. The witness honestly signs all eligible submissions presented to it.

The experiment used 200 trials, an exact target probability of 0.2217 and a measured single-candidate baseline of 0.205.

| Candidates R | Presign | Withhold | Predicted independent-candidate probability | Presign or withhold, witness limited to one commitment per parent |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0.205 | 0.205 | 0.222 | 0.205 |
| 4 | 0.625 | 0.650 | 0.633 | 0.205 |
| 16 | 0.970 | 0.975 | 0.982 | 0.205 |

All successful published blocks in this experiment pass the chain's verification checks and are counted VERIFIED.

Script: [`archived: experiments/qblock_presign_v4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_presign_v4.py).

Output: `runs/2026-12-15_qblock_presign_v4.json`.

Run note: `runs/2026-12-15_qblock_chain4_presign.md`.

This is an actual project rerun and measurement of the predicted attack, not merely an agent's reported result.

The experiment also tests the effect of restricting witness signatures to a single commitment per parent. That control removes the measured gain in these scenarios. It is not evidence that a complete threshold-based witness sequencing and equivocation protocol has been implemented or reviewed.

The trust problem is now evident: a timing witness would also have to act as a trusted sequencer, deciding which commitment alone may use the draw.

##### Chain 4: record integrity and test-harness findings

Chain4.append reconstructs records from its current state without comparing all the link fields supplied in the serialized record.

In particular, it ignores stored `prev_head` fields in COMMIT, REVEAL and FAIL and stored `commit_hash` fields in REVEAL and FAIL.

Two byte-level replay tests demonstrate that a corrupted record file can replay to the same reconstructed tips as an honest file. This has no measured physical-state steering gain, but it invalidates the intended correspondence between a published record's bytes and the chain that was checked.

Tests: [`archived: tests/test_qblock_presign_v4.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/tests/test_qblock_presign_v4.py).

Run note: `runs/2026-12-15_qblock_chain4_presign.md`.

Further review of pull request 71 also found:

- Acceptance of an incorrect successor state root despite a correct successor basis; fixed.
- A mutation harness that counted exceptions from incorrect test invocation, syntax errors and import failures as successful detections; fixed.
- A golden file whose two FAIL records lacked the required receipts; fixed.

The original chain tests contained 50 reported passing tests, including a vacuous test. After removal and review fixes, 51 pass.

The original mutant suite reported 33 detections, of which eight were not real. After rewriting the harness, removing or replacing ineffective mutants and checking actual failures, 31 real mutants are applied and caught.

The golden file regenerates byte for byte and replays from its stored evidence without the witness secret.

Do not infer security from the earlier test totals. The repaired tests support the particular properties they exercise.

Chain 4 remains an unfrozen software reference. It will not be used for quantum-block hardware registration.

##### Between chains 4 and 5: designs A and B

The project considered alternative ways to remove the producer's ability to choose which commitment or pulse determines the successor.

**Design A:** require a witness to sign at most one commitment for each parent. Two eligible receipts from the same witness for the same parent could serve as evidence of double signing under the proposed rule. Security would depend on the sequencing and threshold trust assumptions.

**Design B:** remove the measurement digest, commitment, job label, witness and producer-controlled record information from the physical successor calculation entirely. Fix the pulse schedule at the start.

The team selected design B for chain 5. Chris retains authority to change that decision.

##### Chain 5: physical successor independence

Implementation: `src/simtheory/quantum/qblock_chain5.py`.

At quantum height h the selecting beacon pulse is:

    select_index(h) = start_pulse + h * stride

The initial chain tip binds the schedule. The physical successor is a function only of the scheduled pulse value, the current basis and height, under the fixed reference model.

REVEAL and FAIL advance to the identical successor when those inputs are identical. They may produce different evidence records and chain tips. Only REVEAL increments the verified counter.

The successor uses quantised reference probabilities; it is not a draw from the supplied measurement histogram. Neither a preceding record hash nor a changed job identifier enters the successor function.

This makes the physical trajectory independent of the producer's choice of measurement or record, conditional on the same registered starting state, schedule and canonical beacon values.

It does not make the evidence history unique.

##### Chain 5: rerun of producer-side attacks

Grok's implementation and attack script were rerun by Claude on 2026-12-16.

In the chain-5 producer test (qblock_steer_v5), each attack used 200 trials with an exact target share of 0.2217.

| Attack | Measured baseline share | Measured attacked share | Gain |
| --- | ---: | ---: | ---: |
| Backdating | 0.22 | 0.22 | 0.0 |
| Presign 16 commitments | 0.22 | 0.22 | 0.0 |
| Withhold 16 commitments | 0.22 | 0.22 | 0.0 |
| Abort-and-retry 10 times | 0.22 | 0.22 | 0.0 |
| Histogram shaping | 0.22 | 0.22 | 0.0 |
| Grind 64 candidate previous records | 0.17 | 0.17 | 0.0 |
| REVEAL versus FAIL | 0.22 | 0.22 | 0.0 |

The preceding-record experiment concerns a different tested trajectory and therefore has a different empirical baseline. It must not be silently changed to the general baseline.

Script: `experiments/qblock_steer_v5.py`.

Output: `runs/2026-12-15_qblock_steer_v5.json`.

Run note: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`.

These zero gains are true by construction. The measurements check that the code implements the design in the tested scenarios; they do not establish that its schedule was chosen honestly, its beacon is authentic or its measurements have physical-hardware provenance.

The byte-replay path compares the fields that chain 4 previously ignored with their expected values. A separate review found the recurring successor-state-root validation defect and fixed it.

The chain-5 review also replaced the mutation harness with one that requires an unchanged-module control run, handles parametrized tests correctly, and rejects importing failures as invalid mutants rather than counting them as detections.

The original 32 mutants were real detections under the repaired harness. With the successor-state-root mutant added, the suite has 33 real mutants. The named chain test file has 50 real tests after removing a test-counting assertion.

The complete rerun command, including the genesis-grinding tests, passed 87 tests. This is the count from the run note; the roadmap's earlier summary of 84 does not include the same complete rerun count.

The golden-file generator reproduces the reported stored golden file.

These software results concern chain 5. Contract v0.6 remains proposed and registration A is not frozen.

##### Chain 5: schedule grinding

ChatGPT finding P1-Q5-01 identified the remaining external choice: the schedule itself.

If the person choosing the schedule sees the candidate beacon pulses first, they can construct several eligible starts and retain the one selecting a desired initial outcome.

In a separate 2,000 trials, Claude tested late schedule choice through the chain-5 code (qblock_genesis_grind_v5). The exact reference probability of the target was 0.2217.

| Schedules tried | Chosen after pulses are public | Predicted share | Schedule chosen blind |
| ---: | ---: | ---: | ---: |
| 1 | 0.2230 | 0.2217 | 0.2230 |
| 4 | 0.6335 | 0.6330 | 0.2105 |
| 16 | 0.9820 | 0.9819 | 0.2100 |
| 64 | 1.0000 | 1.0000 | 0.1950 |

Script: [`archived: experiments/qblock_genesis_grind_v5.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_genesis_grind_v5.py).

Output: `runs/2026-12-16_qblock_genesis_grind_v5.json`.

Run note: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`.

Again, the model prediction for independent candidates is:

    P(at least one favourable candidate) = 1 - (1 - p)^R

The experiment shows that fixing a schedule in the initial tip is not sufficient to prove that it was fixed before its pulses existed.

The remedy requires a public advance registration of the experiment identity, beacon, schedule and horizon before the first selecting pulse exists.

Update, 16 December, 8 AM run: a registration record and checker now exist ([`archived: src/simtheory/quantum/qblock_registration.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_registration.py), written by Grok, 22 planted faults caught). In the same 2,000-trial experiment a chooser who tries 16 schedules but must register before the first selecting pulse reaches the target 0.2210 of the time, the blind level, against 0.9820 without registration. Two limits remain: the checker is told, from an outside timestamp, which pulse was the latest when the registration became public and cannot prove that itself; and the registration hash is not yet part of the chain's fingerprint. [runs/2026-12-16_qblock_chain5_review_fixes.md]

This is a measured failure of the unrestricted schedule-selection design, not a failure of the conditional physical-trajectory-independence claim for an already fixed schedule.

##### Chain 5: selective verification

The producer cannot change a scheduled physical successor by choosing between REVEAL and FAIL. It can choose whether to supply evidence and therefore which blocks are labelled VERIFIED.

The steering output demonstrates the distinction:

| Quantity | Result |
| --- | ---: |
| Trials | 200 |
| Target share across all blocks | 0.22 |
| Blocks selectively marked VERIFIED | 44 |
| Target share within VERIFIED blocks | 1.0 |

Script: `experiments/qblock_steer_v5.py`.

Output: `runs/2026-12-15_qblock_steer_v5.json`.

Run note: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`.

The physical trajectory is unchanged, but the reported verified subset has been completely selected for the desired outcome.

The verified fraction can be used as a declared operational integration count. It cannot be interpreted as an unbiased sample of physical outcomes, hardware reliability or measurement success without an independently specified and authenticated attempt-recording procedure.

#### Summary of what each failure established

- Chain 1: a producer can choose an admitted histogram that selects its target.
- Chain 2: advance commitment to the histogram limits direct manipulation but leaves both tolerance-sized single-draw bias and a retry mechanism.
- Chain 3: forced advancement closes cancellation-based redraws within an admitted attempt, but a producer can construct the commitment after seeing the selecting pulse.
- Chain 4: an honest witness rejects backdating, but genuine advance receipts for several commitments still permit selection between candidates.
- Chain 5: a fixed schedule removes the tested producer-side influence on the physical successor, but the schedule chooser can still steer the initial conditions if advance registration is not enforced.

All five designs therefore have measured or demonstrated weaknesses in their original unrestricted threat models.

The appropriate claim for chain 5 is narrower than "the quantum block cannot be steered": given an honestly fixed public schedule, fixed starting state, fixed reference model and canonical beacon values, the tested measurement-supplier choices do not change the physical trajectory.

#### Open limits of design B

The following are limitations of the design, not results established by the zero-gain attack table.

- **Measurement independence.** The supplied measurement does not influence the successor. An admitted histogram is evidence satisfying a numerical acceptance predicate. It is not the source of the next state's randomness.
- **Registration timing.** The schedule needs independent evidence of publication before any selecting pulse exists. Hashing the schedule alone establishes its contents, not when those contents were selected.
- **Experiment identity.** Registration must bind the specific experiment and its horizon. Selecting a favourable experiment or alias after examining outcomes must not be confused with a preregistered result.
- **Beacon trust.** The beacon is trusted completely. The injected `pulse_lookup` is neither authenticated nor bound into the initial tip, as identified in findings P1-Q5-02 and P1-Q5-09.
- **Lookup errors.** The implementation treats exceptions from the beacon lookup as missing pulses. An exception does not distinguish an unavailable pulse from a broken or dishonest lookup service.
- **Liveness.** A missing selecting pulse stalls the chain. There is deliberately no alternative pulse, because an alternative would reintroduce a selection mechanism for the producer or operator. This is finding P1-Q5-03.
- **Selective verification.** VERIFIED blocks are not a sample. Their frequency and outcome distribution may depend on the supplier's publication choices.
- **No enforced measurement deadline.** A scheduled beacon index establishes which value determines the physical transition. It does not establish that a purported hardware measurement was made or submitted within an external time window.
- **Provenance.** A classical program can fabricate an admissible small-system histogram. Unique provider labels and internally consistent circuit digests are not, by themselves, independently authenticated hardware receipts.
- **Evidence-history non-uniqueness.** Different valid measurements, or a REVEAL and a FAIL, can generate different evidence-chain tips for the same physical trajectory. The physical uniqueness claim is not a consensus, finality or settlement claim.
- **Downstream randomness.** Evidence-chain tips contain producer-selectable information. Their use as a source of randomness for a different protocol is not protected by the chain-5 successor-independence argument.
- **Economic accounting.** If payment is attached to measurement evidence, a separate settlement mechanism must prevent duplicate rewards for evidence associated with different histories or experiment aliases.
- **Quantum advantage.** The four-site reference model is cheaply calculable on a classical computer. An admitted measurement does not demonstrate either computational advantage or the necessity of quantum hardware for this state transition.
- **Classical block boundaries.** The physical basis is classical at each boundary. The region is not a continuously coherent quantum universe.
- **Hardware evidence.** No quantum-block chain has yet been used to advance the simulated region with actual quantum hardware measurements.

Sources: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`; `docs/contracts/CONTRACT_QuantumBlock_v0.6.md`.

Both Grok and ChatGPT concluded that a design which allows measurement outcomes themselves to determine the successor, while denying the supplier an opportunity to retry, requires a stronger one-execution trust or enforcement assumption. This is their design conclusion, not a general impossibility theorem established by the project's experiments.

Design A is the nearest built relative of that approach. ChatGPT's proposed design C, in which a trusted execution mechanism would enforce a unique measurement attempt per parent, is a separate research question.

#### Reviewer scores and chronology

The scores below apply to the stated review scope and date. Individual contract scores, whole-dimension Quantum scores and white-paper readability scores are different quantities.

| Date | Scope | Reviewer | Score | Meaning |
| --- | --- | --- | --- | --- |
| 2026-12-14 | Quantum, whole dimension | Grok | 7.0 | Original selection could be steered; the preceding recorded score was 8.3 |
| 2026-12-15 | Quantum, after selection rule 3 | Grok | 6.0 | The quantum measurement's physical role had been reduced |
| 2026-12-15 | Quantum, chain 3 as merged | Grok | 6 | Whole-dimension assessment |
| 2026-12-15 | Quantum, own chain 4 | Grok | 8 | Author's assessment of own code; excluded from independent scoring |
| 2026-12-15 | Quantum, before chain-4 presign attack was measured | ChatGPT | 8.2 | Current assessment at that point |
| 2026-12-15 | Quantum, hypothetical tested chain 4 | ChatGPT | approximately 8.6 | Conditional estimate, not an attained score |
| 2026-12-15 | White paper v1.0.6, before changes | Grok | 7.0 | Earlier whole-paper review |
| 2026-12-15 | White paper v1.0.7 | Grok | 8 | Accuracy 8; honesty 9; newcomer comprehension 7 |
| 2026-12-15 | White paper v1.0.7, sections 1 to 4 | Gemini | 6 | Clarity 4; honesty 9 |
| 2026-12-16 run, before chain 5 landed | Quantum, whole dimension | Grok | 4/10 | Hardware evidence 4; integration 5; adversarial integrity 3; reproducibility 6 |
| 2026-12-16 run, before chain 5 landed | Quantum, whole dimension | ChatGPT | 8.1/10 | Reviewer assessment at the same earlier commit |

The final two quantum scores concern commit `0efb1d1`, before chain 5 landed. The scorecard uses the lower independent score, 4/10, until fresh whole-dimension reviews establish a replacement.

The fact that chain 5 was subsequently built and rerun does not retroactively change either reviewer's score.

Sources:

- `docs/ROADMAP_EVIDENCE.md`
- `runs/2026-12-15_qblock_chain3_backdate.md`
- `runs/2026-12-15_qblock_chain4_presign.md`
- `runs/2026-12-16_qblock_chain5_beacon_schedule.md`

Reviewer scores are evaluations, not physical measurements. Conditional scores must not be recorded as achieved scores.

#### Registration A: what remains before hardware

The proposed integration experiment is named `quantum-block-schwinger-four-site-v1`.

It remains specified but not frozen.

Before any quantum-block hardware time is used:

- Done on 16 December: chain 5 now follows contract v0.6's order of checks, with one beacon lookup per block and one public name for each of 23 kinds of rejection. A code review by ChatGPT found 12 faults in the earlier version (3 blocking); 10 are fixed with a test each, 2 are open (the steering experiment compares totals instead of pairs; the hardware manifest gate). [runs/2026-12-16_qblock_chain5_review_fixes.md]
- Partly done: the registration record exists and is tested with synthetic pulses; no registration has been published for a real beacon.
- State the beacon trust assumptions and missing-pulse behaviour.
- Independently test the applicable circuit manifest, measurement auditor and evidence-admission rules.
- Define what constitutes independently authenticated hardware evidence.
- Define and enforce the attempt-accounting and settlement rules for any claim about measured work.
- Obtain fresh independent adversarial reviews of the whole design.
- Publish a frozen registration and retain its failures as failures.

A successful experiment under design B would establish that admitted hardware evidence and independently reproducible physical advancement can coexist in a registered chain.

It would not establish that measurements chose the next physical state.

The closed standalone Schwinger experiments on [Kingston](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) and [Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md) are separate from the unfinished quantum-block contract. The [v3 draft](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) allows only local simulation.

#### Reproduction entry points

The following are the principal scripts for the chain attack history:

Since the 19 December cleanup, all of these except `experiments/qblock_steering.py` and `experiments/qblock_steer_v5.py` live only in the snapshot commit `4df834e` on main, with the implementations they measured. Run them from a checkout of that commit as described in `docs/ARCHIVE.md`.

    python experiments/qblock_steering.py
    python experiments/qblock_steering_v2.py
    python experiments/qblock_steering_v3.py
    python experiments/qblock_abort_retry.py 2000
    python experiments/qblock_abort_retry_v3.py
    python experiments/qblock_backdate_v3.py
    python experiments/qblock_backdate_v4.py
    python experiments/qblock_presign_v4.py
    python experiments/qblock_steer_v5.py
    python experiments/qblock_genesis_grind_v5.py

The individual run notes specify the accompanying tests, outputs and assumptions. Running a historical attack script against its historical implementation must not be confused with testing that attack against the current chain.

For the later chains, the run notes also contain the golden-file regeneration instructions.

No hardware access is required to replay these software attack experiments.

### Section 6.2: the audit design in full

- **Work assignment.** Each tick (or each cone claim), the work is split into regions. Workers claim regions, signed by their observer key. For the gas, a region of side L at tick t+1 needs only a region of side L+2 at tick t. The corresponding safe input width for EM v0.1 and v0.2 is L+4. The results below concern the gas.
- **Commit first.** A worker publishes the Merkle root of its region's new state before any challenge exists.
- **Then get challenged.** Audit randomness must not exist until the commitment is fixed. Randomness from the previous block is not enough: the worker knows it while computing and could get only the audited cells right. In the proof-of-authority phase the coordinator can use the hash of the *next* block, which is fine because the coordinator is trusted anyway. Once producers are untrusted, a block producer could re-roll the next block to steer audits, so we switch to a public randomness beacon such as drand (League of Entropy, Romailler 2023) or a commit-reveal scheme among auditors.
- **Spot audits catch widespread errors cheaply.** Sarmenta uses separate test jobs with known answers (Sarmenta 2001). Here auditors recompute k random cells from the submitted job. For each FHP-I cell they read its value and those of its six source neighbours in the committed parent state. A wrong collision can conserve mass and momentum, so totals alone cannot settle the question. If a fraction f of a region's cells is wrong, the detection probability for independent uniform draws with replacement is 1 - (1 - f)^k. With f = 5% and k = 64 that is about 96%. Against a single wrong cell in a 32 × 32 × 32 region it is only about 0.2%. The table below uses this approximation. Our [uniform sampler](../src/simtheory/pos.py) draws distinct cells (Ledger Universe 2026c). Section 9.1 gives its single-error calculation.

  | Wrong fraction f | k = 16 | k = 64 | k = 256 |
  |---|---|---|---|
  | 1% | 15% | 47% | 92% |
  | 5% | 56% | 96% | ≈100% |
  | 20% | 97% | ≈100% | ≈100% |

- **Duplicates and bisection catch sparse cheating.** A random subset of regions is also computed by a second, randomly chosen worker. Compare BOINC’s use of replication (Anderson 2020). Which regions are duplicated is drawn from the same post-commit randomness as the audit cells, so a worker cannot know while computing whether its region will be checked; otherwise a cheater could simply cheat only on unchecked regions. If the two Merkle roots differ, a dispute walks down the Merkle tree to the first differing cell, which anyone can recompute in microseconds to settle who is wrong. The analogy to a verification game is the repeated narrowing of a disagreement (Canetti et al. 2011, Teutsch and Reitwießner 2017). Duplicating a fraction d of regions costs about d extra compute and catches a cheater in any one region with probability d per tick, so a persistent cheater is caught quickly. Assume independent draws each tick and an honest duplicate. For a cheater who corrupts one region every tick, the [modelled chance](../runs/2026-12-12_pos_audit.md) of escaping duplication alone for n ticks is (1 − d)^n, so with d = 10% the cheater is caught within 44 ticks with 99% probability (21 ticks at d = 20%). Arbitrum’s BoLD narrows a sequence of execution steps to a single step (Arbitrum n.d.). Our search within a tick narrows a region to a single cell.
- **Missed errors do not fix themselves.** If a wrong transition escapes both checks and is accepted, honest workers then correctly evolve the corrupted state, and later audits only compare each tick with its accepted predecessor, so they will never flag it. Accepted history is therefore final only after a **challenge window** (compare optimistic rollups, Ethereum.org 2026, Arbitrum n.d.): during that window anyone may replay any past tick from its committed predecessor and submit a fraud proof. A successful challenge rolls the chain back to the last correct block, penalises the cheater, and recomputes from there. In cone mode, where claims overlap and build on each other, every claim records the parent layer roots it depended on; a successful challenge walks this dependency graph and invalidates every later claim that used the bad one, and only those are recomputed. Because the whole chain is replayable from the seed, a full re-verification is always possible, just expensive. A typical Ethereum optimistic rollup allows about a week for challenges (Ethereum.org 2026). This gives independent observers time to notice an error and respond. In our proof-of-authority phase the only goal is to give honest re-checkers time to run, so a proposed starting value is "1,000 ticks or 24 hours, whichever is longer", to be tuned in Phase 3. **[Open question 6]**

### Experiment index

Use this index to find the code for a question. It covers the top-level Python programs in [experiments at the December 30 cutoff](https://github.com/ChapmIndustries/simulation-theory/tree/57b241126e53f1f7e0f75f55c16b1c4213eb9d1b/experiments). The original [PR 129 programs](https://github.com/ChapmIndustries/simulation-theory/tree/2864ae48a46026c9decdc298adcf6996fdba89e1/experiments) retain their historical links. The [run notes](../runs/) give the inputs and limits of each study. Some programs plan a test or check existing data. [WE-AB-1](#auditing-the-fez-job) has an archived record. [WE-AB-2](#could-the-chip-also-represent-position) has a frozen plan and a live mode. Its one run is pending. The [WE-AB-3 freeze](#which-way-did-the-phase-turn) covers a separate one-qubit design.

<details>
<summary>Find a program by question</summary>

| Question | Programs |
| --- | --- |
| How do the field and walk affect each other? | [walk_aharonov_bohm.py](../experiments/walk_aharonov_bohm.py), [coupled_block_run.py](../experiments/coupled_block_run.py), [walk_backreaction.py](../experiments/walk_backreaction.py), [closed_system.py](../experiments/closed_system.py), [walk_plasma.py](../experiments/walk_plasma.py) |
| How do recoil and the dilute limit affect the walk? | [recoiling_walker.py](../experiments/recoiling_walker.py), [walk_plasma2.py](../experiments/walk_plasma2.py) |
| Can the walk restore a uniform field? | [walk_plasma3.py](../experiments/walk_plasma3.py), [rational_phase_walk.py](../src/simtheory/contracts/rational_phase_walk.py), [independent grid check](../tests/test_rational_phase_oracle.py) |
| How does the period change across stripes? [XB-4](../runs/2026-12-26_walk_plasma4.md) | [walk_plasma4.py](../experiments/walk_plasma4.py), [walk_waves.py](../src/simtheory/contracts/walk_waves.py), [independent grid check](../tests/test_wave_oracle.py), [walk_plasma4_mutants.py](../experiments/walk_plasma4_mutants.py), [shared XB-4 routines](../src/simtheory/walk_plasma_xb4.py) |
| Does transverse light travel or fade? [XB-5](../runs/2026-12-26_walk_light5.md) | [walk_light5.py](../experiments/walk_light5.py), [walk_light.py](../src/simtheory/contracts/walk_light.py), [independent check](../tests/test_walk_light_oracle.py), [walk_light5_mutants.py](../experiments/walk_light5_mutants.py), [shared XB-5 routines](../src/simtheory/walk_light_xb5.py) |
| How do orientation, packet speed and pulse size affect the result? [XB-6](../runs/2026-12-26_walk_light6.md) | [walk_light6.py](../experiments/walk_light6.py), [walk_light6_mutants.py](../experiments/walk_light6_mutants.py), [shared XB-6 and EA routines](../src/simtheory/walk_light_xb6.py), [tests](../tests/test_walk_light6.py) |
| Which reflections change the beat? [DB](../runs/2026-12-26_walk_light_chiral.md) | [walk_light_chiral.py](../experiments/walk_light_chiral.py), [walk_light_chiral_mutants.py](../experiments/walk_light_chiral_mutants.py), [translation reduction](../src/simtheory/walk_light_cyclic.py) |
| Which waves grow? [EA](../runs/2026-12-27_walk_instability.md) | [walk_instability.py](../experiments/walk_instability.py), [walk_instability_mutants.py](../experiments/walk_instability_mutants.py), [map](../src/simtheory/walk_stability.py) |
| Can a packet return? [XB-7](../runs/2026-12-26_walk_landau7.md) | [walk_landau7.py](../experiments/walk_landau7.py), [walk_landau7_feedback.py](../experiments/walk_landau7_feedback.py), [walk_landau7_mutants.py](../experiments/walk_landau7_mutants.py), [rule](../src/simtheory/contracts/walk_magnetic.py) |
| Does a second program reproduce the magnetic steps? [DF](../runs/2026-12-26_walk_magnetic_ref_ERRATA.md) | [walk_magnetic_differential.py](../experiments/walk_magnetic_differential.py), [reference](../impl/walk_magnetic_ref.py) |
| How fast does the orbit drift? [XB-8](../runs/2026-12-27_walk_crossed8.md) | [walk_crossed8.py](../experiments/walk_crossed8.py), [walk_crossed8_mutants.py](../experiments/walk_crossed8_mutants.py), [rule](../src/simtheory/contracts/walk_crossed.py) |
| Do both crossed-field walks agree? [FB](../runs/2026-12-27_FB_cleanroom_ERRATA.md) | [walk_crossed_ref.py](../impl/walk_crossed_ref.py), [walk_crossed_differential.py](../experiments/walk_crossed_differential.py), [walk_crossed_ref_mutants.py](../experiments/walk_crossed_ref_mutants.py) |
| How fast does the error fall? [XB-8b](../runs/2026-12-27_walk_crossed8b.md) | [walk_crossed8b.py](../experiments/walk_crossed8b.py), [walk_crossed8b_mutants.py](../experiments/walk_crossed8b_mutants.py), [walk_crossed8b_replay.py](../experiments/walk_crossed8b_replay.py), [optional C++ replay](../experiments/walk_crossed8b_replay.cpp) |
| Can we predict a change of direction? [XB-8b diagnosis](../runs/2026-12-27_XB8b_DIAGNOSIS.md) and [XB-8c](../runs/2026-12-27_walk_crossed8c.md) | [walk_crossed8c_diagnosis.py](../experiments/walk_crossed8c_diagnosis.py), [walk_crossed8c.py](../experiments/walk_crossed8c.py), [walk_crossed8c_mutants.py](../experiments/walk_crossed8c_mutants.py) |
| Who supplies the outgoing wave? [XB-9](../runs/2026-12-27_walk_radiate9.md) | [walk_radiate9.py](../experiments/walk_radiate9.py), [walk_radiate9_mutants.py](../experiments/walk_radiate9_mutants.py), [rule](../src/simtheory/contracts/walk_radiate.py), [measurements](../src/simtheory/radiate_metrics.py) |
| Does the wave fix the sign of the energy change? [XB-9b](../runs/2026-12-27_XB9_DIAGNOSIS.md) | [walk_radiate9b.py](../experiments/walk_radiate9b.py), [walk_radiate9b_capture.py](../experiments/walk_radiate9b_capture.py), [walk_radiate9b_metrics.py](../experiments/walk_radiate9b_metrics.py), [walk_radiate9b_replay.py](../experiments/walk_radiate9b_replay.py), [walk_radiate9b_controls.py](../experiments/walk_radiate9b_controls.py), [walk_radiate9_neutral.py](../experiments/walk_radiate9_neutral.py) |
| Which routines moved into the package? [IA](../runs/2026-12-27_ia_xb9b_weab2_REGISTRATION.md) | [XB-9](../src/simtheory/walk_radiate9.py), [XB-9b](../src/simtheory/walk_radiate9b.py), [replay](../src/simtheory/walk_radiate9b_replay.py), [controls](../src/simtheory/walk_radiate9b_controls.py), [audit](../src/simtheory/walk_radiate9b_audit.py) |
| How much energy crosses each square? [XB-9c](../runs/2026-12-27_walk_radiate9c.md) | [walk_radiate9c.py](../experiments/walk_radiate9c.py), [walk_radiate9c_mutants.py](../experiments/walk_radiate9c_mutants.py), [separate flux check](../tests/walk_radiate9c_crosscheck.py) |
| Where did the work arise? [IB diagnosis](../runs/2026-12-27_XB9C_DIAGNOSIS.md) | [walk_radiate9c_diagnosis.py](../experiments/walk_radiate9c_diagnosis.py), [field measurements](../src/simtheory/radiation_readout.py) |
| What happened when the source stopped? [XB-9d INVALID](../runs/2026-12-27_walk_radiate9d.md) | [walk_radiate9d.py](../experiments/walk_radiate9d.py), [small tests](../tests/test_walk_radiate9d.py), [fault checks](../tests/test_walk_radiate9d_mutants.py) |
| Why did more energy leave? [XB-9e FAIL](../runs/2026-12-27_walk_radiate9e.md) | [Runner](../experiments/walk_radiate9e.py), [local fields](../src/simtheory/local_radiation.py), [independent checks](../tests/test_local_radiation_oracle.py), [fault tests](../experiments/walk_radiate9e_mutants.py) |
| How far did the tapered pulse travel? [XB-9f PASS](../runs/2026-12-28_walk_radiate9f.md) | [Source](../src/simtheory/far_source.py), [receiver](../src/simtheory/far_field.py), [runner](../experiments/walk_radiate9f.py), [tests](../tests/test_walk_radiate9f.py), [fault tests](../experiments/walk_radiate9f_mutants.py) |
| How does frequency redirect the power? [XB-9g PASS](../runs/2026-12-28_walk_radiate9g.md) | [Plan](../runs/2026-12-28_walk_radiate9g_REGISTRATION.md), [source](../src/simtheory/far_source.py), [spectrum](../src/simtheory/far_spectrum.py), [receiver](../src/simtheory/yee_coast.cpp), [runner](../experiments/walk_radiate9g.py), [tests](../tests/test_far_spectrum.py), [rays](../experiments/walk_radiate9g_rays.py), [fault tests](../experiments/walk_radiate9g_mutants.py) |
| What crossed the plasma layer? [XB-10 PASS](../runs/2026-12-27_walk_slab.md) | [WalkSlab contract](contracts/CONTRACT_WalkSlab_v0.1.md), [local rule](../src/simtheory/contracts/walk_slab.py), [runner](../experiments/walk_slab.py), [tests](../tests/test_walk_slab.py) |
| Can a second program follow the guided walk? [KD PASS](../runs/2026-12-28_walk_slab_cleanroom.md) | [Reference](../impl/walk_slab_ref.py), [comparison](../experiments/walk_slab_cleanroom.py), [tests](../tests/test_walk_slab_cleanroom.py) |
| What supplied the heat? [XB-10b PASS](../runs/2026-12-28_grover_slab.md) | [GroverSlab contract](contracts/CONTRACT_GroverSlab_v0.1.md), [rule](../src/simtheory/contracts/grover_slab.py), [runner](../experiments/grover_slab.py), [tests](../tests/test_grover_slab.py), [fault tests](../tests/grover_slab_mutants.py) |
| Did the heat record match? [LB PASS](../runs/2026-12-28_grover_slab_cleanroom.md) | [Plan](../runs/2026-12-28_grover_slab_cleanroom_REGISTRATION.md), [reference](../impl/grover_slab_ref.py), [comparison](../experiments/grover_slab_cleanroom.py), [tests](../tests/test_grover_slab_cleanroom.py) |
| Did the echo match? [XB-11 FAIL](../runs/2026-12-28_walker_magnetized_plasma.md) | [Plan](../runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md), [contract](contracts/CONTRACT_WalkerMagnetizedPlasma_v0.1.md), [runner](../experiments/walker_magnetized_plasma.py), [tests](../tests/test_walker_magnetized_plasma.py), [diagnostic](../tests/walker_plasma_echo_audit.py) |
| Can we predict fresh echoes? [XB-11b PASS](../runs/2026-12-28_stable_echo.md) | [Plan](../runs/2026-12-28_stable_echo_REGISTRATION.md), [observer](../src/simtheory/stable_echo.py), [runner](../experiments/stable_echo.py), [tests](../tests/test_stable_echo.py), [independent checks](../tests/test_stable_echo_oracle.py), [fault tests](../tests/stable_echo_mutants.py) |
| Did the XB-11 states match? [MB PASS](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md) | [Plan](../runs/2026-12-28_walker_magnetized_plasma_cleanroom_REGISTRATION.md), [reference](../impl/walker_magnetized_plasma_ref.py), [comparison](../experiments/walker_magnetized_plasma_cleanroom.py), [tests](../tests/test_walker_magnetized_plasma_cleanroom.py) |
| Can the walker fund the field? [XB-12 obstruction PASS, damping FAIL, dipole prediction FAIL](../runs/2026-12-28_walk_reaction.md) | [Plan](../runs/2026-12-28_walk_reaction_REGISTRATION.md), [contract](contracts/CONTRACT_WalkReaction.md), [walker](../src/simtheory/contracts/walk_reaction.py), [dipole](../src/simtheory/contracts/dipole_recoil.py), [forecast](../src/simtheory/reaction_forecast.py), [runner](../experiments/walk_reaction.py), [walker tests](../tests/test_walk_reaction.py), [dipole tests](../tests/test_dipole_recoil.py), [forecast tests](../tests/test_reaction_forecast.py), [independent check](../tests/test_reaction_green.py) |
| Can a second program reproduce XB-12? [NB PASS](../runs/2026-12-28_nb_recoil.md) | [Plan](../runs/2026-12-28_nb_recoil_REGISTRATION.md), [frozen reference](../impl/dipole_recoil_ref.py), [comparison](../experiments/nb_recoil.py), [tests](../tests/test_nb_recoil.py) |
| Can a confined packet pay? [XB-13 PASS](../runs/2026-12-28_massive_walker.md) | [Plan](../runs/2026-12-28_massive_walker_REGISTRATION.md), [contract](contracts/CONTRACT_MassiveWalker_v0.1.md), [rule](../src/simtheory/contracts/massive_walker.py), [runner](../experiments/massive_walker.py), [tests](../tests/test_massive_walker.py), [independent check](../tests/test_massive_green.py), [fault tests](../tests/massive_walker_mutants.py) |
| What crossed the boundary? [XB-14 FAIL](../runs/2026-12-28_near_far.md) | [Plan](../runs/2026-12-28_near_far_REGISTRATION.md), [rule](contracts/CONTRACT_NearFar.md), [forecast and runner](../experiments/near_far.py), [independent calculation](../tests/test_near_far_green.py), [echo limit](../tests/test_stable_echo_square.py) |
| Does a moving centre take the recoil? [XB-15 PASS](../runs/2026-12-28_free_recoil.md) | [Plan](../runs/2026-12-28_free_recoil_REGISTRATION.md), [rule](contracts/CONTRACT_MassiveWalker_v0.2.md), [forecast](../src/simtheory/recoil_forecast.py), [runner](../experiments/free_recoil.py), [tests](../tests/test_free_recoil.py) |
| What crosses the sides? [XB-16, group 2 FAIL under the strict reading](../runs/2026-12-29_xb16_momentum_ledger.md) | [Plan](../runs/2026-12-29_xb16_momentum_ledger_REGISTRATION.md), [observer](../src/simtheory/momentum_ledger.py), [replay and scoring](../experiments/xb16_momentum_ledger.py), [tests](../tests/test_momentum_ledger.py) |
| Can motion on the third stroke change the first impulse? [XB-17 PASS](../runs/2026-12-29_xb17_first_impulse.md) | [Plan](../runs/2026-12-29_xb17_first_impulse_REGISTRATION.md), [predictor](../src/simtheory/first_impulse.py), [replay](../experiments/xb17_first_impulse.py), [tests](../tests/test_xb17_first_impulse.py) |
| How many hydrogen pairs form? [RM-1 and RM-1b FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md) | [PR 129 contract](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md), [plan](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md), [hydrogen](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/experiments/reactive_md_hydrogen.py), [water demo](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/experiments/reactive_md_water.py), [figures](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/experiments/reactive_md_figures.py) |
| Does the new water model pass? [RM-2 FAIL](../runs/2026-12-28_reactive_md_rm2.md) | [Plan](../runs/2026-12-28_reactive_md_rm2_REGISTRATION.md), [rule](contracts/CONTRACT_ReactiveMD_v0.2.md), [runner](../experiments/reactive_md_rm2.py), [collision plan](../runs/2026-12-28_rm2_collision_plan.md), [replay](../experiments/rm2_collision.py), [fault tests](../experiments/rm2_mutants.py) |
| Can an independent reader reproduce the original atom history? [OB FAIL](../runs/2026-12-28_reactive_md_cleanroom.md) | [Plan](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/handoff/raw/2026-12-28e/OB-handoff_ChatGPT_2026-12-28e.txt#L7-L56), [contract](contracts/CONTRACT_ReactiveMD_v0.1.md), [comparison](../tests/test_reactive_md_cleanroom.py), [errata](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) |
| What did the corrected widths and guards fix? [PA PASS](contracts/CONTRACT_ReactiveMD_v0.1.1.md) | [Plan](../runs/2026-12-28_reactive_md_pa_REGISTRATION.md), [`archived: src/simtheory/contracts/reactive_md.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md.py), [pinned comparison and boundary tests](../tests/test_reactive_md_guards.py) |
| Do smaller steps resolve the collision? [RM-3 research PASS](../runs/2026-12-28_reactive_md_rm3.md) | [Diagnostic](../experiments/rm3_diagnose.py), [plan](../runs/2026-12-28_reactive_md_rm3_REGISTRATION.md), [substep rule](contracts/CONTRACT_ReactiveMD_v0.3.md), [runner](../experiments/reactive_md_rm3.py), [insertion](../src/simtheory/chem_insertion.py), [fault tests](../experiments/rm3_mutants.py) |
| Which products appeared? [Kernel PASS, RM-H₂O FAIL](../runs/2026-12-28_rm_h2o.md) | [Design](../runs/2026-12-28_rm_h2o_REGISTRATION.md), [fast calculation](../src/simtheory/reactive_fast.py), [sampling](../src/simtheory/mixture_shell.py), [forecast program](../experiments/rm_h2o_forecast.py), [frozen counts](../runs/2026-12-28_rm_h2o_forecast.json), [runner](../experiments/rm_h2o.py), [frames](../runs/2026-12-28_rm_h2o.json) |
| Can a checker accept eight steps together? [RM-4 PASS](../runs/2026-12-29_reactive_md_rm4.md) | [Plan](../runs/2026-12-29_reactive_md_rm4_REGISTRATION.md), [rule](contracts/CONTRACT_ReactiveMD_v0.4.md), [`archived: src/simtheory/contracts/reactive_md_v04.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/src/simtheory/contracts/reactive_md_v04.py), [runner](../experiments/reactive_md_rm4.py), [`archived: tests/test_reactive_md_v04.py`](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/tests/test_reactive_md_v04.py) |
| How much water persisted? [RM-5 FAIL](../runs/2026-12-29_rm5.md) | [Plan](../runs/2026-12-29_rm5_REGISTRATION.md), [bath](contracts/CONTRACT_HeatBath_v0.1.md), [implementation](../src/simtheory/contracts/heat_bath.py), [calculation](../src/simtheory/bath_forecast.py), [forecast](../runs/2026-12-29_rm5_forecast.json), [runner](../experiments/rm5.py), [frames](../runs/2026-12-29_rm5.json) |
| Can we reproduce the water calibration? [RM-6 PASS](../runs/2026-12-29_reactive_md_rm6.md) | [Plan](../runs/2026-12-29_reactive_md_rm6_REGISTRATION.md), [draft](contracts/CONTRACT_ReactiveMD_v0.5_DRAFT.md), [implementation](../src/simtheory/contracts/reactive_water5.py), [runner](../experiments/reactive_md_rm6.py), [fault tests](../experiments/rm6_mutants.py) |
| Does staged cooling give a water majority? [RM-7 FAIL](../runs/2026-12-29_rm7.md) | [Plan](../runs/2026-12-29_rm7_REGISTRATION.md), [bath](contracts/CONTRACT_HeatBath_v0.2.md), [forecast](../runs/2026-12-29_rm7_forecast.json), [runner](../experiments/rm7.py), [tests](../tests/test_rm7.py) |
| How fast can we check a mixture? [RM-8 PASS](../runs/2026-12-29_reactive_md_rm8.md) | [Plan](../runs/2026-12-29_reactive_md_rm8_REGISTRATION.md), [rule](contracts/CONTRACT_ReactiveMD_v0.6.md), [runner](../experiments/reactive_md_rm8.py), [native kernel](../src/simtheory/_rm8.cpp), [tests](../tests/test_reactive_md_adaptive.py) |
| Do two starts converge? [RM-9 FAIL](../runs/2026-12-29_rm9.md) | [Plan](../runs/2026-12-29_rm9_REGISTRATION.md), [forecast](../runs/2026-12-29_rm9_forecast.json), [runner](../experiments/rm9.py), [scorer](../src/simtheory/rm9_score.py), [tests](../tests/test_rm9_score.py) |
| Do the new O–O terms improve the mixture? [RM-10 FAIL](../runs/2026-12-29_reactive_md_rm10.md) | [Plan](../runs/2026-12-29_reactive_md_rm10_REGISTRATION.md), [rule](contracts/CONTRACT_ReactiveMD_v0.7.md), [boxes](../experiments/reactive_md_rm10.py), [isolated molecules](../src/simtheory/rm10_minima.py), [tests](../tests/test_reactive_md_peroxide.py) |
| Does the refit change the ignited counts? [RM-11 FAIL](#what-kept-the-ho2-count-high) | [Plan](../runs/2026-12-29_reactive_md_rm11_REGISTRATION.md), [ATCT rule](contracts/CONTRACT_ReactiveMD_v0.8.md), [reactive_md_rm11.py](../experiments/reactive_md_rm11.py), [rm11_isolated.py](../experiments/rm11_isolated.py), [rm11_paths.py](../experiments/rm11_paths.py), [tests](../tests/test_reactive_md_rm11.py) |
| Do four temperature stages bring the starts together? [RM-12 FAIL](../runs/2026-12-29_rm12.md) | [Plan](../runs/2026-12-29_rm12_REGISTRATION.md), [rm12.py](../experiments/rm12.py), [rm12_score.py](../experiments/rm12_score.py), [receipts](../runs/2026-12-29_rm12_receipts.json), [tests](../tests/test_rm12.py) |
| What happened when H₂ met OH? [RM-9 replay and transfer scan](../runs/2026-12-29_rm12.md#what-happened-between-frames) | [rm9_events.py](../experiments/rm9_events.py), [tick records](../src/simtheory/rm9_trace.py), [rm9_encounters.py](../experiments/rm9_encounters.py), [rm9_reach.cpp](../experiments/rm9_reach.cpp), [rm12_barrier.py](../experiments/rm12_barrier.py), [energies](../runs/2026-12-29_rm12_barrier.json) |
| Does matching the barrier produce water from H₂? [RM-13 FAIL](../runs/2026-12-29_rm13.md) | [Plan](../runs/2026-12-29_rm13_REGISTRATION.md), [TRANSFER rule](contracts/CONTRACT_ReactiveMD_v0.9.md), [code](../src/simtheory/contracts/reactive_md/transfer.py), [shared runner](../experiments/reactive_md_rm11.py), [rm13_score.py](../experiments/rm13_score.py), [tests](../tests/test_reactive_md_transfer.py) |
| Does cooling keep HO₂ together? [RM-14 FAIL](../runs/2026-12-29_rm14.md) | [Plan](../runs/2026-12-29_rm14_REGISTRATION.md), [reactive_md_rm14.py](../experiments/reactive_md_rm14.py), [rm14_analysis.py](../experiments/rm14_analysis.py), [rm14_mechanism.py](../experiments/rm14_mechanism.py), [episodes](../src/simtheory/ho2_episodes.py), [contacts](../src/simtheory/ho2_contacts.py), [energy](../src/simtheory/ho2_energy.py), [results](../runs/2026-12-29_rm14_results.json) |
| How often did molecules react? [RM-15 PASS](../runs/2026-12-29_rm15.md) | [Plan](../runs/2026-12-29_rm15_REGISTRATION.md), [sampler](../src/simtheory/qct.py), [reactive_md_rm15.py](../experiments/reactive_md_rm15.py), [native observer](../experiments/rm15.cpp), [rm15_score.py](../experiments/rm15_score.py), [rm15_angles.py](../experiments/rm15_angles.py), [rm15_fates.py](../experiments/rm15_fates.py), [tests](../tests/test_rm15.py), [rate intervals](../runs/2026-12-29_rm15_rates.tsv) |
| Do the original partners return? [RM-16 FAIL](../runs/2026-12-29_rm16.md) | [rm16_replay.py](../experiments/rm16_replay.py), [rm16_analysis.py](../experiments/rm16_analysis.py), [paired tests](../tests/test_encounter_trials.py) |
| Do the fitted saddles improve rates? [RM-17 FAIL](../runs/2026-12-30_rm17.md) | [Transfer forces](../src/simtheory/contracts/reactive_md/transfer.py), [shared launcher](../experiments/reactive_md_rm15.py), [paired scorer](../experiments/rm15_score.py), [path checks](../experiments/rm15_angles.py) |
| Does the reset period matter at matched temperature? [RM-18 PASS](../runs/2026-12-30_rm18.md) | [rm18.cpp](../experiments/rm18.cpp), [rm18_analysis.py](../experiments/rm18_analysis.py), [kinetics reference](../src/simtheory/kinetics_reference.py), [source checks](../tests/test_kinetics_reference.py) |
| Do written distributions reproduce each start? [XD FAIL](../runs/2026-12-30_xd.md) | [Independent replay](../impl/qct_ref.py), [tests](../tests/test_qct_ref.py) |
| Which H + HO₂ products survive? [RM-19 FAIL](../runs/2026-12-30_rm19.md) | [Paired launches](../experiments/reactive_md_rm15.py), [scorer](../experiments/rm15_score.py), [longer replay](../experiments/rm15_fates.py), [rates](../runs/2026-12-30_rm19_rates.tsv) |
| Does OH + HO₂ form water? [RM-20 point PASS](#how-often-did-oh-make-water) | `experiments/rm20.py` and `experiments/rm20_score.py` in the [YB Drive handoff](https://drive.google.com/file/d/1mUVfHj9EAQT7l7WhA2PZdtwIws-z04FF/view?usp=drivesdk). [ZA port](https://github.com/ChapmIndustries/simulation-theory/blob/e540394/handoff/briefs/BRIEF_ZA_RebaseYB_HO2OH_ChatGPT_2026-12-30c.md) pending at the cutoff. |
| Do matched starts reproduce outcomes? [YC](../runs/2026-12-30_yc.md#outcome-comparison) | [yc_replay.py](../experiments/yc_replay.py), [digests](../runs/2026-12-30_yc_digests.b64), [frames and outcomes](../runs/2026-12-30_yc_detail.tsv) |
| Did shared rules preserve earlier results? [TD](../runs/2026-12-29_td.md) | [Plan](../runs/2026-12-29_td_REGISTRATION.md), [bath](../src/simtheory/contracts/heat_bath.py), [atom rules](../src/simtheory/contracts/reactive_md/__init__.py), [archive](ARCHIVE.md#chemistry-laws-on-29-december-2026) |
| What catches UJ’s missed changes? [VD](#which-errors-do-the-new-tests-catch) | [Plan](../runs/2026-12-29_vd_REGISTRATION.md), [forecast](../tests/test_bath_forecast.py), [oxygen energies](../tests/test_reactive_md_peroxide.py), [independent receipt](../tests/test_sc_clean_room.py), [units](../tests/test_h2_curve.py), [RM-9](../tests/test_rm9.py) |
| Can a second program recover these steps? [SC PASS](../runs/2026-12-29_sc_clean_room.md) | [Plan](../runs/2026-12-29_sc_clean_room_REGISTRATION.md), [comparison](../experiments/sc_clean_room.py), [tests](../tests/test_sc_clean_room.py), [clarifications](reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md) |
| Where is the H₂ minimum? [QuantumH2 v0.1 offline PASS](../runs/2026-12-29_quantum_h2.md) | [Plan](../runs/2026-12-29_quantum_h2_REGISTRATION.md), [rule](contracts/CONTRACT_QuantumH2_v0.1.md), [energy curve](../src/simtheory/quantum/h2_curve.py), [offline forecast](../src/simtheory/quantum/h2_draft.py), [tests](../tests/test_h2_curve.py) |
| What can two qubits check? [QuantumH2 v0.2 offline PASS](../runs/2026-12-29_quantum_h2_v02.md) | [Plan](../runs/2026-12-29_quantum_h2_v02_REGISTRATION.md), [same energy model](../src/simtheory/quantum/h2_curve.py), [two-qubit forecast](../src/simtheory/quantum/h2_draft.py), [tests](../tests/test_h2_curve.py). Hardware unrun. |
| Can two qubits measure HeH⁺ precisely enough? [QuantumHeH v0.1 offline FAIL](../runs/2026-12-29_quantum_heh.md) | [Plan](../runs/2026-12-29_quantum_heh_REGISTRATION.md), [rule](contracts/CONTRACT_QuantumHeH_v0.1.md), [curve](../src/simtheory/quantum/h2_curve.py), [offline forecast](../src/simtheory/quantum/heh_draft.py), [independent calculation](../scripts/audit_heh.py), [tests](../tests/test_heh.py). Hardware on hold and unrun. |
| Did reducing bias help? [QuantumHeH v0.2 offline FAIL](../runs/2026-12-29_quantum_heh_wc.md) | [Plan](../runs/2026-12-29_quantum_heh_wc_REGISTRATION.md), [rule](contracts/CONTRACT_QuantumHeH_v0.2.md), [offline forecast and replay](../src/simtheory/quantum/heh_draft.py), [local checks](../scripts/heh_preflight.py), [basis comparison](../scripts/audit_heh.py), [tests](../tests/test_heh.py). Hardware on hold and unrun. |
| Can we replay the radiating packet? [HD](../runs/2026-12-27_radiate_ledger.md) | [radiate_ledger_check.py](../experiments/radiate_ledger_check.py), [ledger rule](../src/simtheory/radiate_ledger.py) |
| What did the independent ledger store? [IC](../runs/2026-12-27_radiate_ledger_cleanroom.md) | [`archived: experiments/radiate_ledger_differential.py`](https://github.com/ChapmIndustries/simulation-theory/blob/619e31e92b0d99883e39e80b979e3bb9572bd4d0/experiments/radiate_ledger_differential.py), [`archived: impl/radiate_ledger_ref.py`](https://github.com/ChapmIndustries/simulation-theory/blob/619e31e92b0d99883e39e80b979e3bb9572bd4d0/impl/radiate_ledger_ref.py), [contract clarification](contracts/CONTRACT_RadiatingWalkLedger_v0.1.md#bytes) |
| Does the corrected sum reproduce the record? [JB](../runs/2026-12-27_radiate_ledger_cleanroom2.md) | [Second reference](../impl/radiate_ledger_ref2.py), [comparison](../experiments/radiate_ledger_cleanroom2.py), [tests](../tests/test_radiate_ledger_ref2.py) |
| Can the replica recover from a bad proposal? [ID](../runs/2026-12-27_replica_runner.md) | [replica_runner.py](../experiments/replica_runner.py), [tests](../tests/test_replica_runner.py) |
| What did sampling catch and cost? [JC](../runs/2026-12-27_em_spot.md) | [Verifier](../src/simtheory/em_spot.py), [trials](../src/simtheory/spot_trials.py), [runner](../experiments/replica_runner.py), [proof tests](../tests/test_em_spot.py), [replica tests](../tests/test_replica_spot.py) |
| Where did sampling reach tenfold speed? [KC registered FAIL](../runs/2026-12-28_spot_crossover.md) | [Timing comparison](../experiments/spot_crossover.py), [tests](../tests/test_spot_crossover.py), [fault tests](../experiments/spot_mutants.py), [baseline instructions](#checking-the-4-am-collection) |
| Can a missed error become final? [LC PASS](../runs/2026-12-28_sampled_challenge.md) | [Plan](../runs/2026-12-28_sampled_challenge_REGISTRATION.md), [contract](contracts/CONTRACT_SampledChallenge_v0.1.md), [rule](../src/simtheory/sampled_challenge.py), [replica](../experiments/replica_runner.py), [runner](../experiments/sampled_challenge.py), [detection trials](../experiments/challenge_detection.py), [audit](../experiments/challenge_audit.py), [tests](../tests/test_sampled_challenge.py), [fault tests](../experiments/challenge_mutants.py) |
| Is the proposed state available? [DataAvailability v0.1 registered FAIL](../runs/2026-12-28_data_availability.md) | [Plan](../runs/2026-12-28_data_availability_REGISTRATION.md), [contract](contracts/CONTRACT_DataAvailability_v0.1.md), [custodian](../src/simtheory/data_availability.py), [runner](../experiments/data_availability.py), [audit](../experiments/data_availability_audit.py), [tests](../tests/test_data_availability.py), [fault tests](../experiments/data_availability_mutants.py) |
| Can a square recover lost data? [OD local PASS](../runs/2026-12-28_availability_square.md) | [Plan](../runs/2026-12-28_availability_square_REGISTRATION.md), [contract](contracts/CONTRACT_DataAvailability_v0.3.md), [runner](../experiments/availability_square.py), [tests](../tests/test_availability_square.py), [fault tests](../tests/test_square_mutants.py) |
| Can the producer publish the same bytes faster? [NC-A PASS](../runs/2026-12-28_publication.md) | [Plan](../runs/2026-12-28_publication_REGISTRATION.md), [producer addendum](contracts/CONTRACT_WatcherIncentives_v0.1.md), [implementation](../src/simtheory/data_availability.py), [timings](../experiments/publication_cost.py) |
| Will anyone challenge a bad proposal? [NC-B PASS in the model](../runs/2026-12-28_watcher_incentives.md) | [Plan](../runs/2026-12-28_watcher_incentives_REGISTRATION.md), [rules](contracts/CONTRACT_WatcherIncentives_v0.1.md), [model](../src/simtheory/contracts/watcher_incentives.py), [court](../src/simtheory/watcher_court.py), [trials](../experiments/watcher_incentives.py), [crossover](../experiments/watcher_crossover.py), [audit](../experiments/watcher_audit.py), [fault tests](../experiments/watcher_mutants.py), [tests](../tests/test_watcher_incentives.py) |
| Can another program reproduce transverse light? [CB](../runs/2026-12-26_walk_light_cleanroom.md) | [walk_light_ref.py](../impl/walk_light_ref.py), [walk_light_differential.py](../experiments/walk_light_differential.py), [proposed errata](contracts/ERRATA_RationalPhaseWalk_v0.3.md) |
| Does a second spatial walk agree at every tick? [BB](../runs/2026-12-26_walk_waves_cleanroom.md) | [walk_waves_ref.py](../impl/walk_waves_ref.py), [walk_waves_differential.py](../experiments/walk_waves_differential.py), [proposed errata](contracts/ERRATA_RationalPhaseWalk_v0.1-v0.2.md) |
| Can two rhythms be separated and every sign reversed? [BC](../runs/2026-12-26_spectral_xb34.md) | [spectral_xb34.py](../experiments/spectral_xb34.py), [spectral.py](../src/simtheory/spectral.py), [third-step check](../tests/test_spectral_witness.py) |
| Which links reverse exactly? [CE-1](../runs/2026-12-26_sign_symmetry.md) | [Prediction and replay](../tests/test_sign_symmetry.py), [exact fractions](../runs/2026-12-26_sign_symmetry_predictions.tsv) |
| Can a second program reproduce the uniform walk? [AB](../runs/2026-12-26_rational_phase_walk_cleanroom.md) | [rational_phase_walk_ref.py](../impl/rational_phase_walk_ref.py), [rational_phase_walk_differential.py](../experiments/rational_phase_walk_differential.py) |
| Can we replay the uniform chain and check a published grid? [AC-1](../runs/2026-12-26_rphase_ledger.md) | [rphase_ledger_chain.py](../experiments/rphase_ledger_chain.py), [rphase_ledger.py](../src/simtheory/rphase_ledger.py), [rphase_audit.py](../src/simtheory/rphase_audit.py), [verify_tool.py](../src/simtheory/verify_tool.py), [rphase_ledger_mutants.py](../experiments/rphase_ledger_mutants.py) |
| Which predictions failed in lesson 11? [AE-1](../runs/2026-12-26_explorer_lesson11.md) | [walk_plasma_lab.js](../viewer/walk_plasma_lab.js), [reference generator](../tests/fixtures/generate_walk_plasma_lab.py), [browser check](../viewer/check_lesson11_browser.js), [walk_plasma_lab_mutants.py](../experiments/walk_plasma_lab_mutants.py) |
| Do more ripples always beat faster? [BE-1](../runs/2026-12-26_explorer_lesson12.md) | [walk_waves_lab.js](../viewer/walk_waves_lab.js), [reference generator](../tests/fixtures/generate_walk_waves_lab.py), [browser check](../viewer/check_lesson12_browser.js), [walk_waves_lab_mutants.py](../experiments/walk_waves_lab_mutants.py) |
| When does light fade? [CE-2](../runs/2026-12-26_explorer_lesson13.md) | [walk_light_lab.js](../viewer/walk_light_lab.js), [reference generator](../tests/fixtures/generate_walk_light_lab.py), [browser check](../viewer/check_lesson13_browser.js), [walk_light_lab_mutants.py](../experiments/walk_light_lab_mutants.py) |
| Which tilted pattern repeats faster? [Lesson 14](../runs/2026-12-26_explorer_lesson14.md) | [walk_light_turn.js](../viewer/walk_light_turn.js), [generator](../tests/fixtures/generate_walk_light_turn.py), [walk_light_turn_mutants.py](../experiments/walk_light_turn_mutants.py), [browser check](../viewer/check_lesson14_browser.js) |
| Which way does the orbit move? [Lesson 15](../runs/2026-12-27_explorer_fd.md) | [walk_crossed_lab.js](../viewer/walk_crossed_lab.js), [generator](../tests/fixtures/generate_walk_crossed_lab.py), [walk_crossed_lab_mutants.js](../experiments/walk_crossed_lab_mutants.js), [browser check](../viewer/check_lesson15_browser.js) |
| Does the recoil rule reproduce every snapshot? | [recoiling_walker_ref.py](../impl/recoiling_walker_ref.py), [recoiling_walker_differential.py](../experiments/recoiling_walker_differential.py) |
| Can a learner compare recoil and a fixed body? | [recoil_lab.js](../viewer/recoil_lab.js), [reference frames](../tests/fixtures/generate_recoil_lab.py), [browser check](../viewer/check_lesson10_browser.js) |
| Which faults can the new checks detect? | [walk_plasma3_mutants.py](../experiments/walk_plasma3_mutants.py), [coupled_audit_mutants.py](../experiments/coupled_audit_mutants.py), [recoil_lab_mutants.py](../experiments/recoil_lab_mutants.py) |
| How sensitive are the tests to changes in the rules? | [backreaction_differential.py](../experiments/backreaction_differential.py), [backreaction_mutants.py](../experiments/backreaction_mutants.py), [closed_system_mutants.py](../experiments/closed_system_mutants.py), [viewer_em_mutants.py](../experiments/viewer_em_mutants.py) |
| Which edits to the new rules, ledger and lesson do the tests catch? | [recoiling_walker_mutants.py](../experiments/recoiling_walker_mutants.py), [walk_plasma2_mutants.py](../experiments/walk_plasma2_mutants.py), [coupled_ledger_mutants.py](../experiments/coupled_ledger_mutants.py), [walk_lab_mutants.py](../experiments/walk_lab_mutants.py) |
| How do waves travel on a grid? | [integer_yee_1d.py](../experiments/integer_yee_1d.py), [integer_yee_rounding.py](../experiments/integer_yee_rounding.py), [lattice_em_run.py](../experiments/lattice_em_run.py), [lattice_em_light_in_plasma.py](../experiments/lattice_em_light_in_plasma.py) |
| How does plasma respond? | [lattice_em_plasma.py](../experiments/lattice_em_plasma.py), [lattice_em_magnetized.py](../experiments/lattice_em_magnetized.py), [lattice_em_two_species.py](../experiments/lattice_em_two_species.py) |
| How much of the field must we compute or verify? | [em_cone_bench.py](../experiments/em_cone_bench.py), [coupled_cone_bench.py](../experiments/coupled_cone_bench.py), [em_ledger_chain.py](../experiments/em_ledger_chain.py) |
| Do coupled histories reach the predicted fingerprints? | [predict_coupled_ledger.py](../experiments/predict_coupled_ledger.py), [coupled_ledger_chain.py](../experiments/coupled_ledger_chain.py) |
| How much can a checker skip on a two-way chain? | [coupled_cone2_bench.py](../experiments/coupled_cone2_bench.py), [coupled_audit_trials.py](../experiments/coupled_audit_trials.py), [coupled_audit.py](../src/simtheory/coupled_audit.py) |
| How does the gas carry sound and momentum? | [fhp_sound_pilot.py](../experiments/fhp_sound_pilot.py), [fhp_sound_prereg.py](../experiments/fhp_sound_prereg.py), [fhp_staggered.py](../experiments/fhp_staggered.py), [fhp_anisotropy.py](../experiments/fhp_anisotropy.py), [fhp_boltzmann_dispersion.py](../experiments/fhp_boltzmann_dispersion.py) |
| How do we measure viscosity? | [fhp_viscosity_prereg.py](../experiments/fhp_viscosity_prereg.py), [fhp_viscosity_sources.py](../experiments/fhp_viscosity_sources.py), [fhp_viscosity_boxsize.py](../experiments/fhp_viscosity_boxsize.py), [fhp_viscosity_k2_fit.py](../experiments/fhp_viscosity_k2_fit.py) |
| How does the gas flow around obstacles and between walls? | [obstacle_flow.py](../experiments/obstacle_flow.py), [width_meanfield.py](../experiments/width_meanfield.py), [fhp_poiseuille.py](../experiments/fhp_poiseuille.py), [fhp_poiseuille_followup.py](../experiments/fhp_poiseuille_followup.py) |
| Can we reproduce the driven channel? | [forced_channel_chain.py](../experiments/forced_channel_chain.py), [forced_chain_c_replication.py](../experiments/forced_chain_c_replication.py), [explorer_channel_reference.py](../experiments/explorer_channel_reference.py) |
| How much stress persists? | [fhp_green_kubo.py](../experiments/fhp_green_kubo.py), [fhp_green_kubo_controls.py](../experiments/fhp_green_kubo_controls.py), [fhp_green_kubo_followup.py](../experiments/fhp_green_kubo_followup.py), [fhp_residual_stress.py](../experiments/fhp_residual_stress.py), [fhp_residual_vr.py](../experiments/fhp_residual_vr.py) |
| How does late stress depend on box size? | [fhp_tail_box.py](../experiments/fhp_tail_box.py), [fhp_tail_box3.py](../experiments/fhp_tail_box3.py), [fhp_tail_measured.py](../experiments/fhp_tail_measured.py), [fhp_tail_fourpoint.py](../experiments/fhp_tail_fourpoint.py) |
| How much do repeated encounters explain? | [fhp_excess_viscosity.py](../experiments/fhp_excess_viscosity.py), [fhp_pair_closure_long_lag.py](../experiments/fhp_pair_closure_long_lag.py), [fhp_triplet_closure.py](../experiments/fhp_triplet_closure.py), [fhp_density.py](../experiments/fhp_density.py) |
| What changes with four particles or a new density? | [fhp_four.py](../experiments/fhp_four.py), [fhp_degree_four.py](../experiments/fhp_degree_four.py), [fhp_three_eighths.py](../experiments/fhp_three_eighths.py) |
| How do collision choices affect results and cost? | [fhp_tie_source.py](../experiments/fhp_tie_source.py), [tiebit_prf.py](../experiments/tiebit_prf.py), [lazy_tiebits.py](../experiments/lazy_tiebits.py) |
| How much history does a viewer need? | [cone_cost.py](../experiments/cone_cost.py), [cone_crossover.py](../experiments/cone_crossover.py), [observer_flight.py](../experiments/observer_flight.py), [skin_eviction.py](../experiments/skin_eviction.py) |
| What does recording each step cost? | [ledger_overhead.py](../experiments/ledger_overhead.py), [fast_root_bench.py](../experiments/fast_root_bench.py), [incremental_root_bench.py](../experiments/incremental_root_bench.py), [dirty_set_bench.py](../experiments/dirty_set_bench.py), [sparse_root_bench.py](../experiments/sparse_root_bench.py) |
| Can a checker detect an altered record? | [tamper_vectors.py](../experiments/tamper_vectors.py), [validator_mutation_matrix.py](../experiments/validator_mutation_matrix.py), [checkpoint_mutation_matrix.py](../experiments/checkpoint_mutation_matrix.py) |
| Can workers copy, predict or evade checks? | [pos_audit.py](../experiments/pos_audit.py), [pos_audit_region.py](../experiments/pos_audit_region.py), [pos_predict.py](../experiments/pos_predict.py), [pos_adaptive.py](../experiments/pos_adaptive.py) |
| How do workers communicate? | [pos_net_pilot.py](../experiments/pos_net_pilot.py), [pos_procs.py](../experiments/pos_procs.py), [pos_tcp.py](../experiments/pos_tcp.py), [pos_serve.py](../experiments/pos_serve.py) |
| What do verification, repair and settlement cost? | [pos_econ.py](../experiments/pos_econ.py), [pos_window.py](../experiments/pos_window.py), [pos_settle.py](../experiments/pos_settle.py), [rollback_cost.py](../experiments/rollback_cost.py) |
| How do we test the walk on a circuit? | [walk_hardware_plan.py](../experiments/walk_hardware_plan.py), [walk_hardware_run.py](../experiments/walk_hardware_run.py), [walk_momentum_plan.py](../experiments/walk_momentum_plan.py), [walk_momentum_run.py](../experiments/walk_momentum_run.py) |
| What did the simulators predict for a phase switch? [WE-AB-1](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md) | [walk_gauge_hardware.py](../experiments/walk_gauge_hardware.py), [gauge_packet.py](../src/simtheory/quantum/gauge_packet.py), [operator guide](RUNBOOK_GaugeWalkHardware.md) |
| What did the Fez archive contain? [ED](../runs/2026-12-27_ED_WEAB1_comparison.md) | [Independent reader](../impl/weab1_second_reader.py), [saved counts](../runs/2026-12-27_WE-AB-1_ibm_fez.md) |
| How does the position test work? [WE-AB-2 freeze](../runs/2026-12-27_WE-AB-2_REGISTRATION.md), [WE-AB-2 draft](../runs/2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md) | [walk_gauge_hardware2.py](../experiments/walk_gauge_hardware2.py), [local design](../src/simtheory/quantum/gauge_walk_hw2.py), [batch](../src/simtheory/quantum/weab2_batch.py), [hardware checks](../src/simtheory/quantum/weab2_live.py), [evidence](../src/simtheory/quantum/weab2_raw.py), [offline checks](../tests/test_weab2_live.py) |
| Can we distinguish opposite quarter-turns? [WE-AB-3 offline PASS](../runs/2026-12-30_gauge_walk_hw3.md) | [One-qubit test](../src/simtheory/quantum/gauge_walk_hw3.py), [offline checks](../tests/test_gauge_walk_hw3.py), [freeze](../runs/2026-12-30_gauge_walk_hw3_REGISTRATION.md) |
| Can another implementation recover the phase? [YC offline PASS](../runs/2026-12-30_yc.md#every-xc-field) | [Independent record](../runs/quantum/2026-12-30_yc.json), [field comparison](../tests/test_yc_walk.py) |
| Can two builders reproduce the local predictions? [FE](../runs/2026-12-27_FE_second_builder.md) | [weab2_second_builder.py](../impl/weab2_second_builder.py), [weab2_compare.py](../experiments/weab2_compare.py), [weab2_layout_check.py](../experiments/weab2_layout_check.py) |
| How do we test the four-site model? | [schwinger_plan.py](../experiments/schwinger_plan.py), [schwinger_run.py](../experiments/schwinger_run.py), [schwinger_wrong_models.py](../experiments/schwinger_wrong_models.py), [schwinger_noise_run.py](../experiments/schwinger_noise_run.py) |
| How do we check quantum results and records? | [quantum_bootstrap_coverage.py](../experiments/quantum_bootstrap_coverage.py), [ibm_readonly_rehearsal.py](../experiments/ibm_readonly_rehearsal.py), [quantum_block_demo.py](../experiments/quantum_block_demo.py), [qblock_chain5_golden.py](../experiments/qblock_chain5_golden.py) |
| Can a supplier steer a result? | [qblock_steering.py](../experiments/qblock_steering.py), [qblock_steer_v5.py](../experiments/qblock_steer_v5.py), [qblock_steer_v6.py](../experiments/qblock_steer_v6.py) |
| How do we fix the schedule and verify a block? | [qblock_freeze_circuits.py](../experiments/qblock_freeze_circuits.py), [qblock_registered_nist_demo.py](../experiments/qblock_registered_nist_demo.py), [qblock_hardware_run.py](../experiments/qblock_hardware_run.py) |

</details>

---

## Appendix D: change lists

### Changes in v1.0.56

This edition and [Roadmap v1.9.42](ROADMAP.md) update [v1.0.55](https://github.com/ChapmIndustries/simulation-theory/blob/57b241126e53f1f7e0f75f55c16b1c4213eb9d1b/docs/WHITEPAPER.md) and [v1.9.41](https://github.com/ChapmIndustries/simulation-theory/blob/57b241126e53f1f7e0f75f55c16b1c4213eb9d1b/docs/ROADMAP.md) at [57b2411](https://github.com/ChapmIndustries/simulation-theory/tree/57b241126e53f1f7e0f75f55c16b1c4213eb9d1b). The linked YB handoff is separate from that repository snapshot.

| Section | Change |
| --- | --- |
| [Branches](#did-coupling-change-the-product-split) | Recorded RM-19’s failed branching prediction and separated the longer control replay from the decision. |
| [Water and argon](#how-often-did-oh-make-water) | Added YB’s RM-20 rate comparison, the unresolved stabilization test and the [classical-only gap](#classical-only-gap). |
| [Reproduction](#what-if-both-programs-start-together) | Linked regenerated starts, explained the limits of the matched outcomes and added the [independent phase calculation](#which-way-did-the-phase-turn). |
| [Review](#what-did-ur-and-us-find) | Linked YD’s individual regression results, distinguished UR’s survivors and added US priorities. Project scores unchanged. |

### Changes in v1.0.55

This edition and [Roadmap v1.9.41](ROADMAP.md) follow [v1.0.54](https://github.com/ChapmIndustries/simulation-theory/blob/4fb88418eb35f95c3ad24e1b964102db3a013d3e/docs/WHITEPAPER.md) and [v1.9.40](https://github.com/ChapmIndustries/simulation-theory/blob/4fb88418eb35f95c3ad24e1b964102db3a013d3e/docs/ROADMAP.md) at [4fb8841](https://github.com/ChapmIndustries/simulation-theory/tree/4fb88418eb35f95c3ad24e1b964102db3a013d3e).

| Section | Change |
| --- | --- |
| [Chemistry](#did-the-original-molecules-return) | Replaced the provisional encounter report with the RM-16 failure. Kept the RM-17 rate miss separate from the geometry checks and RM-15’s earlier pass. |
| [Gas temperature](#does-bulk-temperature-explain-the-difference) | Reported the RM-18 pass and the remaining imbalance between species. |
| [Rate sources](#which-reference-goes-with-each-reaction) | Listed units, ranges, citations and the interpretation of capture. Added [UP and UQ](#what-did-up-and-uq-check). |
| [Replay](#can-we-reconstruct-the-start) | Distinguished successful label recovery from the missing starting-state comparison. |
| [Gauge walk](#which-way-did-the-phase-turn) | Recorded the separate WE-AB-3 freeze and offline pass. Hardware remains on hold. |

### Changes in v1.0.54

This edition and [Roadmap v1.9.40](ROADMAP.md) follow [white paper v1.0.53](https://github.com/ChapmIndustries/simulation-theory/blob/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a/docs/WHITEPAPER.md) and [Roadmap v1.9.39](https://github.com/ChapmIndustries/simulation-theory/blob/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a/docs/ROADMAP.md) at [0cdfbb2](https://github.com/ChapmIndustries/simulation-theory/tree/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a).

| Section | Change |
| --- | --- |
| [Atoms and molecules](#atoms-and-molecules) | Followed two routes to water and explained why a fall in the number of successful collisions brought one rate closer to measurement. |
| [RM-15](#how-close-were-the-collision-rates) | Replaced the proposal with all seven comparisons, the precision shortfall and the limits of extrapolation and temporary capture. |
| [Next tests](#why-does-the-choice-of-products-matter) | Compared the observed counts of the two H + HO₂ outcomes with two sets of reference rates. Kept the reported RM-16 failure pending evidence. |
| [QuantumHeH v0.2](#did-reducing-the-bias-help) | Explained why lower average error still left every job short of the required precision. Hardware remains on hold. |
| [Reproduction](#checking-the-chemistry-follow-ups), [reviews](#what-did-un-and-uo-check) and [index](#experiment-index) | Added local plan hashes, the limits of the UN and UO checks and Claude’s verification. Project scores unchanged. |

### Changes in v1.0.53

White paper v1.0.53 and [Roadmap v1.9.39](https://github.com/ChapmIndustries/simulation-theory/blob/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a/docs/ROADMAP.md) followed [white paper v1.0.52](https://github.com/ChapmIndustries/simulation-theory/blob/aa725ef34d509fe607f9554555cfdb56356916d7/docs/WHITEPAPER.md) and [Roadmap v1.9.38](https://github.com/ChapmIndustries/simulation-theory/blob/aa725ef34d509fe607f9554555cfdb56356916d7/docs/ROADMAP.md) at [aa725ef](https://github.com/ChapmIndustries/simulation-theory/tree/aa725ef34d509fe607f9554555cfdb56356916d7).

| Section | Change |
| --- | --- |
| [Atom identities](#where-did-the-extra-water-come-from) | Linked the RM-11 port and replay. Distinguished the RM-13 path fit from the failed prediction for a gas. |
| [HO₂](#when-does-a-breakup-count) | Added the RM-14 time and count comparisons, including how often a change of label left the partners close. |
| [Helium hydride](#what-limited-the-helium-hydride-test) | Separated the electronic model’s error from the poor precision of simulated measurements. Recorded the hardware hold. |
| [Reproduction](#checking-the-chemistry-follow-ups), [reviews](#what-did-ul-and-um-find) and [index](#experiment-index) | Added VA–VD sources, plan hashes, regression checks and the limits of the UL and UM reviews. Project ratings unchanged. |
| [Proposed test](https://github.com/ChapmIndustries/simulation-theory/blob/0cdfbb2adf578732ce10f5bca0122b088dcb7d5a/docs/WHITEPAPER.md#which-collisions-should-we-test) | Set out the proposed comparison with measured collision rates before more long runs in a bath. |

### Changes in v1.0.52

White paper v1.0.52 and [Roadmap v1.9.38](https://github.com/ChapmIndustries/simulation-theory/blob/aa725ef34d509fe607f9554555cfdb56356916d7/docs/ROADMAP.md) followed [v1.0.51](https://github.com/ChapmIndustries/simulation-theory/blob/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2/docs/WHITEPAPER.md) and [v1.9.37](https://github.com/ChapmIndustries/simulation-theory/blob/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2/docs/ROADMAP.md) at [f3c79cc](https://github.com/ChapmIndustries/simulation-theory/tree/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2).

| Section | Change |
| --- | --- |
| [Atoms and molecules](#atoms-and-molecules) | Compared two ways to change the water count. Separated the RM-11 refit from RM-12’s staged cooling and the earlier RM-9 replay. |
| [Hydrogen transfer](#how-hard-is-it-to-move-one-hydrogen) | Reported contact depth, partner identity, the constrained barrier and the sign of the reaction energy. |
| [Quantum chemistry](#what-does-a-second-qubit-test) | Added the independent spectrum check and synthetic noise forecast. Hardware remains unrun. |
| [Reproduction](#checking-the-chemistry-follow-ups) and [reviews](#what-did-uj-and-uk-find) | Added the four plan hashes, TD’s archive and replay coverage, UJ and UK, and the updated [experiment index](#experiment-index). Project scores stand. |

### Changes in v1.0.51

[Roadmap v1.9.37](https://github.com/ChapmIndustries/simulation-theory/blob/f3c79cc3bb82a885d0c19ab7f689236678cfc7e2/docs/ROADMAP.md) and v1.0.51 used [ada99f7](https://github.com/ChapmIndustries/simulation-theory/tree/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db). Its last collected editions were [v1.9.35](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/docs/ROADMAP.md) and [v1.0.49](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/docs/WHITEPAPER.md). The intervening v1.9.36 and v1.0.50 handoff did not enter that tree. This revision covers both rounds directly from their records.

| Where | Changes since the last collected paper |
| --- | --- |
| [Atoms and molecules](#atoms-and-molecules) | Traced the hydrogen inventory and the effect of starting with water. Compared the registered RM-7, RM-9 and RM-10 failures. Kept the later search for extra wells separate. |
| [Verification](#checking-the-december-29-follow-ups) | Added the plans and forecast files, RM-8 controls, six SC replay cases, QA–QD and RA–RD verification, and [UF–UI reviews](#what-did-uf-through-ui-find). |
| [Fields](#can-the-third-stroke-predict-the-first-impulse) | Preserved the XB-16 miss and added the exact XB-17 result and its scope. |
| [Quantum chemistry](#how-deep-is-the-hydrogen-well) | Compared the isolated H–H curve with the one-qubit result. Separated the offline pass from the unrun hardware draft and the proposed two-qubit test. |


### Changes in v1.0.49

[White paper v1.0.49](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/docs/WHITEPAPER.md) and [Roadmap v1.9.35](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/docs/ROADMAP.md) used [d17d673](https://github.com/ChapmIndustries/simulation-theory/tree/d17d6736d990cbc0e51366a867e35a068f46c80a). That revision contains the [previous paper](https://github.com/ChapmIndustries/simulation-theory/blob/d17d6736d990cbc0e51366a867e35a068f46c80a/docs/WHITEPAPER.md) and [previous roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/d17d6736d990cbc0e51366a867e35a068f46c80a/docs/ROADMAP.md). All earlier scores and decisions stand.

| Section | Change |
| --- | --- |
| [Atoms and molecules](#atoms-and-molecules) | Compared the closed box and two cooled histories, counted the oxygen outside water and described RA’s RM-7 test. |
| [Chemistry evidence](#how-can-a-checker-accept-eight-steps-together) | Recorded RM-4 PASS, RM-5 FAIL and RM-6 PASS with separate evidence for time resolution, the heat account, product counts and calibration. |
| [Recoil](#what-crossed-the-sides-of-the-square) | Recorded the exact XB-16 balance and the failed strict prediction for the first boundary impulse. |
| [Reviews](#what-did-ud-and-ue-find) and [replay](#checking-the-qa-to-qd-results) | Added UD, UE and the scope of Claude’s PA–PD verification. Updated the hashes, [programs](#experiment-index), [evidence summary](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/docs/WHITEPAPER.md#changes-since-last-version) and [open tests](https://github.com/ChapmIndustries/simulation-theory/blob/ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db/docs/WHITEPAPER.md#what-remains-to-be-tested). |

### Changes in v1.0.48

[Roadmap v1.9.34](https://github.com/ChapmIndustries/simulation-theory/blob/d17d6736d990cbc0e51366a867e35a068f46c80a/docs/ROADMAP.md) and v1.0.48 used [5c8f0ea](https://github.com/ChapmIndustries/simulation-theory/tree/5c8f0ea85220430b4f74cada02fbdcf71232685d). The [previous paper](https://github.com/ChapmIndustries/simulation-theory/blob/5c8f0ea85220430b4f74cada02fbdcf71232685d/docs/WHITEPAPER.md) and [previous roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/5c8f0ea85220430b4f74cada02fbdcf71232685d/docs/ROADMAP.md) are PE’s v1.0.47 and v1.9.33. The scores carry forward.

| Where | Change and evidence |
| --- | --- |
| [Atoms and molecules](#atoms-and-molecules) | Followed a single oxygen through water formation and breakup. Separated the hot mixture from the cooled demonstration and the calibrated single molecule. |
| [Chemistry details](#what-did-the-guards-change) | Recorded PA’s guards, PB’s research test of shorter steps and equilibrium counts, and PC’s separate decisions for speed, exactness and mixture yield. |
| [Recoil](#what-changed-when-the-centre-could-move) | Distinguished the driven motion from the free wave after the closing current in PD. |
| [Review record](#what-did-ub-and-uc-find) and [plans](#checking-the-pa-to-pd-results) | Added UB and UC with their limits, local digests and pending re-run status. Updated [the index](#experiment-index) and [the next questions](#what-remains-to-be-tested). |

### Changes in v1.0.47

This edition and [Roadmap v1.9.33](https://github.com/ChapmIndustries/simulation-theory/blob/5c8f0ea85220430b4f74cada02fbdcf71232685d/docs/ROADMAP.md) use [3ebfda1](https://github.com/ChapmIndustries/simulation-theory/tree/3ebfda1ffbbb368444404d12f92e9cf671355626). The [previous edition](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/docs/WHITEPAPER.md) records the earlier assignments. [PA–PD](https://github.com/ChapmIndustries/simulation-theory/blob/5c8f0ea85220430b4f74cada02fbdcf71232685d/docs/WHITEPAPER.md#what-remains-to-be-tested) were open at that cutoff.

| Where | Change and evidence |
| --- | --- |
| Atoms and molecules, Appendix E | Separated [formation in the original demonstration](../runs/2026-12-28_reactive_md_hydrogen.md#water-demonstration-not-registered) from [calibrated shape and vibrations](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures), [energy failure](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay) and [the shell diagnosis](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget). Added the [independent comparison and errata](../runs/2026-12-28_reactive_md_cleanroom.md). |
| Fields and checks | Compared [net transport and interior energy](../runs/2026-12-28_near_far.md) and explained [reconstruction and its limits](../runs/2026-12-28_availability_square.md). |
| Evidence and reviews | Added [registration and replay pointers](#checking-the-december-28-evening-results), the [echo test follow-up](../runs/2026-12-28_near_far.md#independent-checks-and-limitations) and the [TZ](reviews/REVIEW_TZ_PR129_XB13_Grok_2026-12-28.md) and [UA](reviews/REVIEW_UA_ReactiveMD_XB13_Gemini_2026-12-28.md) assessments. |

### Changes in v1.0.46

This edition and [Roadmap v1.9.32](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/docs/ROADMAP.md) cover [35308bc](https://github.com/ChapmIndustries/simulation-theory/tree/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a) and the separate [PR 129 chemistry snapshot](https://github.com/ChapmIndustries/simulation-theory/tree/2864ae48a46026c9decdc298adcf6996fdba89e1). See [the assignments at that time](https://github.com/ChapmIndustries/simulation-theory/blob/3ebfda1ffbbb368444404d12f92e9cf671355626/docs/WHITEPAPER.md#what-comes-after-the-afternoon-results).

| Where | Change and evidence |
| --- | --- |
| Sections 1 and 4 | Explained why [NB](../runs/2026-12-28_nb_recoil.md) reproduced the refusals and the dipole’s missed forecast and how a [three-site walker](../runs/2026-12-28_massive_walker.md) could supply its own field. |
| Section 4 and Appendix E | Added [Atoms and molecules](#atoms-and-molecules) and [all RM-1 and RM-1b decisions](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L65), including the amended G5 failure. |
| Sections 6, 9 and 10 | Separated [paired publication costs](../runs/2026-12-28_publication.md) from [MC’s missed limit](../runs/2026-12-28_data_availability.md) and [watcher participation](../runs/2026-12-28_watcher_incentives.md) from guaranteed verification. |
| Appendix C | Added [replay instructions](#checking-the-december-28-afternoon-results), [TX and TY findings](#what-did-tx-and-ty-find) and [program links](#experiment-index). Scores carried forward. |

### Changes in v1.0.45

This edition and [Roadmap v1.9.31](https://github.com/ChapmIndustries/simulation-theory/blob/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a/docs/ROADMAP.md) cover [`852717b`](https://github.com/ChapmIndustries/simulation-theory/tree/852717b4d4b0bf05739ad3aeabf5baddc81f8b31) and [Claude’s noon verification](https://github.com/ChapmIndustries/simulation-theory/blob/bb9117dbf14f0fe2583096bf22cf6bb183c8e0a6/docs/reviews/VERIFY_MA-MD_Claude_2026-12-28.md).

| Where | What changed |
| --- | --- |
| Sections 1 and 4 | Separated [new echoes](#can-we-predict-a-fresh-echo) from the [independent replay of XB-11](#did-the-walker-take-the-same-steps). Explained the [two-step obstruction](#can-the-walker-pay-for-the-wave) and the [dipole rate miss](#can-a-moving-dipole-pay). |
| Sections 6, 9 and 10 | Added [fixed-fraction detection, custody and costs](#what-if-the-data-are-missing). Marked [XB-13 and watcher incentives](https://github.com/ChapmIndustries/simulation-theory/blob/35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a/docs/WHITEPAPER.md#planned-checks-after-the-noon-collection) as next. |
| Appendices | Added [rerun limits and plan hashes](#checking-the-noon-collection), [PR 127 findings](#what-did-the-pr-127-reviewers-check) and [programs](#experiment-index). The [project ratings](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L21-L22) stand. |

### Changes in v1.0.44

This edition and [Roadmap v1.9.30](ROADMAP.md) cover the [8 AM ET collection on 28 December](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md) at [`142ec5e`](https://github.com/ChapmIndustries/simulation-theory/tree/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b). The [previous edition](#changes-in-v1043) covers the earlier collection.

| Where | What changed |
| --- | --- |
| Sections 1 and 4 | Distinguished [prescribed radiation](#where-does-the-power-go) from mechanical loss. Added [independent heat accounting](#could-another-program-reproduce-the-heat) and separated the [echo failure](#why-did-the-short-echo-miss) from the later solver check. |
| Sections 6, 9 and 10 | Explained [provisional acceptance and final replay](#what-if-the-sample-misses). Updated the [open questions](#10-what-is-still-open) and [planned tests](https://github.com/ChapmIndustries/simulation-theory/blob/852717b4d4b0bf05739ad3aeabf5baddc81f8b31/docs/WHITEPAPER.md#planned-checks-after-the-8-am-collection). |
| Appendices | Added the [replay guide](#checking-the-8-am-collection), [review findings](#what-did-the-pr-126-reviewers-check), [programs](#experiment-index) and results. The [project ratings](https://github.com/ChapmIndustries/simulation-theory/blob/a8c9d2e54b3d740dca709ebbadcc910cec839dbc/docs/reviews/VERIFY_LA-LD_Claude_2026-12-28.md?plain=1#L21-L22) stand. |

### Changes in v1.0.43

This edition and [Roadmap v1.9.29](ROADMAP.md) cover the 4 AM ET collection on 28 December 2026 at [`d80a725`](https://github.com/ChapmIndustries/simulation-theory/tree/d80a725f70b677b88fd145154842c205e461af36). The [previous edition](#changes-in-v1042) covers the midnight collection.

| Where | What changed |
| --- | --- |
| Sections 1 and 4 | Traced the [XB-9f pulse](#how-far-did-the-pulse-carry-energy) to three detectors. Separated [KD’s reproduction of the guided walk](#could-another-program-reproduce-the-guided-walk) from [XB-10b’s heat measurement](#what-supplied-the-heat). |
| Sections 6, 9 and 10 | Explained [KC’s five timing misses](#when-was-checking-16-cells-ten-times-as-fast) and the chance of missing an error. Listed the [new assignments](https://github.com/ChapmIndustries/simulation-theory/blob/142ec5ecf7f95e6d93726ffbcd29a4f570aa220b/docs/WHITEPAPER.md#planned-checks-after-the-4-am-collection) as plans. |
| Appendices | Added [replay details](#checking-the-4-am-collection), [PR 125 reviews and priorities](#priorities-from-the-pr-125-reviews), [programs](#experiment-index) and evidence summaries. Project scores remain unchanged. |

### Changes in v1.0.42

White paper v1.0.42 and [Roadmap v1.9.28](ROADMAP.md#changes-since-v1927) covered the 28 December 2026 midnight ET collection at [`f8d3072`](https://github.com/ChapmIndustries/simulation-theory/tree/f8d30727eb78858c7890cf6c59139f738e202e5b). The [previous edition](#changes-in-v1041) reported the original ledger discrepancy and the stopped pulse test.

| Where | What changed |
| --- | --- |
| Sections 1 and 4 | Explained [XB-9e’s stored energy and failed forecasts](#why-did-more-energy-cross-the-outer-square) and [XB-10’s guided walk through a shared field](#what-happens-when-the-wave-reaches-plasma). Distinguished reflection from heating. |
| Sections 6, 9 and 10 | Separated [JB’s second implementation](#could-another-program-use-the-corrected-instructions) from the earlier diagnostic and [JC’s detection result](#what-can-a-sample-of-field-cells-tell-us) from its cost failure. Explained what the local records establish about timing. |
| Appendices | Added [replay instructions](#checking-the-midnight-collection), [TP and TQ](#implementation-checks-and-reviews), [experiment links](#experiment-index) and evidence summaries. Science remains 9.0 and engineering 8.5. |

### Changes in v1.0.41

This edition and [Roadmap v1.9.27](ROADMAP.md) cover [`dcdc5b8`](https://github.com/ChapmIndustries/simulation-theory/tree/dcdc5b89a18b5e38effe625de4e72bef66aa5851). See the [previous edition](#changes-in-v1040) for the first XB-9c measurement and HD replay.

| Where | What changed |
| --- | --- |
| Sections 1 and 4 | Explained the [work due to projection](#why-did-the-work-limit-fail) and kept [XB-9d INVALID](#what-if-we-stop-the-current). Added the [three offline position tests](#could-the-chip-also-represent-position). The single IBM Fez attempt remains pending. |
| Sections 6, 9 and 10 | Separated [IC’s primary failure](#why-did-the-independent-ledger-disagree) from its diagnostic and [ID’s loopback pass](#what-did-the-second-process-check) from a two-host trial. Updated the questions for the next radiation and drift tests. |
| Appendices | Added [IA’s shared routines and replay instructions](#checking-the-december-27-ledger-comparisons), [TN and TO](#implementation-checks-and-reviews), the boundary terms and four [programs](#experiment-index). Retained science at 9.0 and engineering at 8.5. |

### Changes in v1.0.40

This edition and [Roadmap v1.9.26](ROADMAP.md) cover [`0d8b736`](https://github.com/ChapmIndustries/simulation-theory/tree/0d8b73636689591cdb4a0afcdff2a8f570508d6d). The [previous edition](#changes-in-v1039) records the earlier results and reviews.

| Where | What changed |
| --- | --- |
| Sections 1 and 4 | Explained [XB-8b’s failed rate](#how-fast-did-the-drift-error-fall), [XB-8c’s signed forecasts](#could-we-predict-which-way-the-packet-would-go) and [XB-9c’s missed work limit](#how-much-energy-crossed-the-squares). Added the [offline refusal check](#could-the-chip-also-represent-position). One Fez run is pending. |
| Sections 6, 9 and 10 | Added [full replay of the radiating walker](#how-do-we-check-a-radiating-walk). Separated the measured outward flow from the open question of damping with recoil. |
| Appendices | Added the [replay checksums](#checking-the-drift-radiation-and-ledger-results), [one-worker measurements](#running-on-a-smaller-computer), [TL and TM](#implementation-checks-and-reviews), the [work calculation](#why-did-the-work-limit-fail) and six [programs in the index](#experiment-index). |

### Changes in v1.0.39

This edition and [Roadmap v1.9.25](ROADMAP.md) cover [`4ea780e`](https://github.com/ChapmIndustries/simulation-theory/tree/4ea780eb4521ae047cc98f67e29d63a30f29d300). It follows [white paper v1.0.38](#changes-in-v1038) and [Roadmap v1.9.24](ROADMAP.md#changes-since-v1923). Earlier results and project ratings stand.

| Where | Change and evidence |
| --- | --- |
| Sections 1 and 4.2 | Added [XB-8b’s failed rate test](#how-fast-did-the-drift-error-fall) and [XB-9b’s paired test](#what-if-we-change-only-the-starting-signs). Explained why XB-9’s damping prediction was ill-posed. |
| Sections 4.3, 9 and 10 | Recorded the [WE-AB-2 freeze](#could-the-chip-also-represent-position) and its pending run. Added Olyaei and Chen to [related work](#91-what-already-exists-we-stand-on-these). |
| Appendices | Added [replay records](#checking-the-december-27-follow-ups), [GB’s rounding controls](#why-did-the-ea-hash-change), [TJ and TK](#implementation-checks-and-reviews), the [energy analysis](#the-energy-test-in-xb-9) and the nine new [Python programs](#experiment-index). |

### Changes in v1.0.38

White paper v1.0.38 and [Roadmap v1.9.24](ROADMAP.md#changes-since-v1923) covered [`f86e8c2`](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab). Project ratings and earlier experimental decisions carry forward.

| Where | Change and evidence |
| --- | --- |
| Sections 1 and 4.2 | Added [XB-9’s failed damping forecast](#who-supplied-the-energy), the [support balance](#the-energy-test-in-xb-9) and the [independent XB-8 comparison](#what-did-the-second-walker-check). Retained the prior work on drift and the proposed interpretation of EA growth. |
| Sections 4.2 and 8 | Added [Explorer lessons 14 and 15](#try-the-clocks-and-the-orbit). The Explorer reached 15 lessons and a 48-question quiz. The page checks left learning outcomes open. |
| Sections 4.3, 9 and 10 | Explained the [second circuit builder](#could-the-chip-also-represent-position), the [readout addendum](../runs/2026-12-27_WE-AB-2_ADDENDUM_barrier.md) and the live NO-GO. The original hardware draft remains intact. |
| Earlier record | [Changes since v1.0.37](#changes-in-v1037) included the [2,352-step comparison](#what-did-the-second-walker-check) at [`f86e8c2`](https://github.com/ChapmIndustries/simulation-theory/tree/f86e8c2043e01327e27598da114368f10250e0ab). |
| Reproduction and appendices | Added [console hashes](#replaying-the-new-walk-tests), [TH and TI](#implementation-checks-and-reviews), experiment links and the limits of each check. |

### Changes in v1.0.37

Version 1.0.37 and [Roadmap v1.9.23](ROADMAP.md#changes-since-v1922) incorporated the previous handoff and brought the record through [`2688319`](https://github.com/ChapmIndustries/simulation-theory/tree/2688319f0f1e4514d2fa229800e6a20cd03a5aea).

| Where | Change and evidence |
| --- | --- |
| Sections 1 and 4.2 | Explained [mirror symmetry](#which-mirror-changes-the-wave), the [growth correction](#can-a-small-wave-grow), the [failed return and turning orbit](#why-did-the-walker-miss-the-turn) and [crossed-field drift](#what-makes-the-circle-drift). |
| Sections 4.3, 9 and 10 | Distinguished [Fez science and provider evidence](#what-did-the-fez-record-show). Kept [WE-AB-2](#could-the-chip-also-represent-position) at draft status. |
| Appendices C and E | Added [replays and helper changes](#replaying-the-new-walk-tests), calculations, [hardware audit](#auditing-the-fez-job), reviews, 11 programs and the new evidence entries. |

### Changes in v1.0.36

The 26 December handoff for v1.0.36 and Roadmap v1.9.22 remained outside Git. The following entries describe what that handoff added to v1.0.35. The later Fez job is covered [above](#what-did-the-fez-record-show).

| Where | Change and evidence |
| --- | --- |
| Sections 1 and 4.2 | Added the [mirror comparison](#what-happens-when-we-turn-the-wave), [independent replay](#can-a-second-program-reproduce-the-light) and [lesson 13](#try-the-light-cutoff-in-lesson-13). Explained the [reversal](#checking-the-mirror-links) while preserving BC’s strict FAIL. |
| Sections 4.3 and 8–11 | Distinguished a [successful rehearsal](#can-one-qubit-reproduce-the-detector-switch) from the simulated Torino failure before the reported hardware submission. Updated quiz counts and open questions. |
| Appendices C and E | Added [reproduction records](#reproducing-the-pr-117-results), [direction and speed checks](#checking-the-turned-waves), [SY](../handoff/reviews/REVIEW_SY_PR116_Grok_2026-12-26.md) and [SZ](../handoff/reviews/REVIEW_SZ_XB5_Gemini_2026-12-26.md). Added four programs to the [index](#experiment-index). |

### Changes in v1.0.35

The [previous paper](https://github.com/ChapmIndustries/simulation-theory/blob/d8746ace1a3065a5291d0021350246760a7f8993/docs/WHITEPAPER.md#changes-since-last-version) and [roadmap](https://github.com/ChapmIndustries/simulation-theory/blob/d8746ace1a3065a5291d0021350246760a7f8993/docs/ROADMAP.md) record the changes since v1.0.34.

| Where | Change and evidence |
| --- | --- |
| Sections 1 and 4.2 | Added [light in the walk plasma](#how-far-does-light-reach), the [failed same-link prediction](#does-the-whole-wave-tell-us-what-happens-at-one-link) and [lesson 12](#try-one-ripple-in-lesson-12). Explained why one ripple takes longer than a uniform swing. |
| Sections 8–11 | Updated the viewer and quiz counts, distinguished the new timing result from the original verdicts and identified the open symmetry and direction tests. |
| Appendices C and E | Added [PR 116 reproduction records](#reproducing-the-pr-116-results), [BB](../runs/2026-12-26_walk_waves_cleanroom.md), [SW](../handoff/reviews/REVIEW_SW_PR115_Grok_2026-12-26.md), [SX](../handoff/reviews/REVIEW_SX_XB4_Gemini_2026-12-26.md), the [two-frequency and reversal checks](#checking-the-two-rhythms-and-the-sign-test) and the [light calculation](#checking-transverse-light). The [index](#experiment-index) adds five programs. |


### Changes in v1.0.34

The [v1.0.34 revision](https://github.com/ChapmIndustries/simulation-theory/tree/8f21374b8721f297a7c716db4b16cdb37585a63c) recorded the following changes since v1.0.33 alongside Roadmap v1.9.20.

| Where | Change and evidence |
| --- | --- |
| Sections 1 and 4.2 | The [four experiments](#how-a-walk-makes-its-own-electric-field-oscillate) trace two failures, a uniform oscillation and the [XB-4 standing waves](../runs/2026-12-26_walk_plasma4.md). Lesson 11 retains [both AE-1 misses](../runs/2026-12-26_explorer_lesson11.md#two-misses-retained). |
| Sections 6.2 and 8 | [AC-1](#can-a-sample-certify-the-walk) separates full acceptance from sampled detection. That release had eleven lessons and 36 questions. |
| Sections 9–11 and Sources | Entries 43 and 44 placed the model in context. [Brief BA](../handoff/briefs/BRIEF_BA_WalkLightCutoff_ChatGPT_2026-12-26d.md) called for a transverse light test. |
| Technical account | [AB and the PR 115 records](#reproducing-the-pr-115-results), [SU](../handoff/reviews/REVIEW_SU_PR114_Grok_2026-12-26.md), [SV](../handoff/reviews/REVIEW_SV_XB3_Gemini_2026-12-26.md), the [dispersion calculation](#checking-the-standing-waves) and the [experiment index](#experiment-index) distinguish tests, reviews and proposals. |

### Changes in v1.0.33

The [v1.0.33 revision](https://github.com/ChapmIndustries/simulation-theory/tree/cf13eee70c63ff080d4a11c98630e65344330bac) recorded the following changes since v1.0.32 alongside Roadmap v1.9.19.

| Where to look | Change |
| --- | --- |
| Sections 1 and 4.2 | [XB-3](../runs/2026-12-26_walk_plasma3.md) distinguishes the narrow prediction brackets from the 1% test. [ZB-1](../runs/2026-12-26_recoiling_walker_cleanroom.md) checks recoil independently. [Lesson 10](../runs/2026-12-26_explorer_lesson10.md) lets a reader try it. |
| Sections 6.2, 7.3 and 8 | [Local replay and sampling](../runs/2026-12-26_coupled_local_replay.md) separate the cost of calculating a few cells from checking the files. The viewer then included ten lessons and a 33-question quiz. |
| Sections 9–11 and Appendices C and E | Updated the open questions, [reproduction records](#reproducing-the-pr-114-results), [experiment index](#experiment-index) and [status table](#for-checkers-status-summary-table). |
| Reviews and glossary | Recorded [Grok SS](../handoff/reviews/REVIEW_PR113_Grok_SS_2026-12-26.md) and [Gemini ST](../handoff/reviews/REVIEW_PR113_Gemini_ST_2026-12-26.md) on PR 113, resolved the timing issue and explained signed shadow energy without changing the pinned text. |

### Changes in v1.0.32

This revision followed v1.0.31. The table records the changes at that time.

| Where to look | Evidence added |
| --- | --- |
| Sections 1 and 4.2 | [Moving scatterer](../runs/2026-12-26_recoiling_walker.md), [conditions for weak feedback](../runs/2026-12-26_walk_plasma2.md) and the [detector exercise](../runs/2026-12-26_explorer_lesson9.md). |
| Sections 6.2 and 8 | [Four chains, a balanced edit and the cost of checking one step](../runs/2026-12-26_coupled_ledger.md). The [quiz moved to tab 10](../runs/2026-12-26_explorer_lesson9.md#browser-and-regression-evidence). |
| Sections 9–11 and Appendices C and E | Updated the open questions, [evidence and reviews](#replaying-the-em-checks), [experiment index](#experiment-index) and [verdicts](#for-checkers-status-summary-table). |
| Review edits | [SQ](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Grok_SQ_2026-12-26.md) and [SR](https://github.com/ChapmIndustries/simulation-theory/blob/3f079e7e5806d9d57c9b3c904bb3a618223df0fe/handoff/reviews/REVIEW_PR112_Gemini_SR_2026-12-26.md) prompted the bit bounds, the [local energy explanation](../runs/2026-12-25_closed_system.md#energy-and-recoil) and the [three-tick trace](../runs/2026-12-25_walk_plasma.md#why-the-dilute-comparison-stops-here). |

### Changes in v1.0.31

The [opening summary](https://github.com/ChapmIndustries/simulation-theory/blob/cc755983685a16f9915fa4a287f4bc52e915da79/docs/WHITEPAPER.md#changes-since-last-version) covers the main changes since v1.0.30.

| Where to look | Evidence added |
| --- | --- |
| Sections 1 and 4.2 | [Energy and momentum at the turn](#where-did-the-energy-go-when-one-packet-turned), [the plasma failure](#why-did-a-four-tick-rhythm-fail-the-plasma-test) and [independent replay](#can-a-second-program-reproduce-the-feedback). |
| Sections 4.3, 6.2 and 8 | [Three draft changes](#can-one-qubit-reproduce-the-detector-switch), the boundary between signed accounts and chain verification, and the [Explorer comparison](../runs/2026-12-25_viewer_em.md). |
| Sections 9–11 and Appendices C and E | Updated questions, verdicts, reviews, [reproduction checks](#replaying-the-em-checks) and the [experiment index](#experiment-index). |

### Changes since v1.0.29

| Section | Change from v1.0.29 to v1.0.30 | Evidence |
| --- | --- | --- |
| 1, 4.2, 7.3 and Appendix C | Traced how the walk’s current changes the next hop. Added detector odds, the moving magnetic probe, joint charge checks and the unresolved energy and momentum balance. | [CoupledBlock v0.2](contracts/CONTRACT_CoupledBlock_v0.2.md) and [WA-1](../runs/2026-12-25_walk_backreaction.md) |
| 4.2, 6.2, 8 and Appendix C | Explained ion recoil, the pressure control, both wave frequencies and the separate draft box identifier. | [LatticeEM v0.5](contracts/CONTRACT_LatticeEM_v0.5.md) and [WB](../runs/2026-12-25_two_species.md) |
| 4.3, 9.5 and Appendix C | Added the local one-qubit rehearsal. Kept the hardware draft, time estimate and separate approval requirements explicit. | [WE-AB-1](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md) |
| 9.1 | Related charge transport on a link to earlier work and separated proposals from measurements. | [Gemini SN](../handoff/research/RESEARCH_Backreaction_WalkMaxwell_Gemini_2026-12-25.md) |
| 8 and Appendix C | Kept Grok’s PR 110 ratings alongside Claude’s recheck and the outstanding viewer tests. | [Grok SL and Claude](../handoff/reviews/REVIEW_PR110_Grok_SL_2026-12-25.md) |

### Changes since v1.0.28

| Section | Change from v1.0.28 to v1.0.29 | Evidence |
| --- | --- | --- |
| 1, 4.2 and Appendix C | Added the v0.4 signed turn, the constrained and free frequencies, exact magnetic work and the donor limit. | [VA](../runs/2026-12-25_magnetized_plasma.md) |
| 3.5, 7.3, 9.5 and Appendix C | Explained why the first EM input saving at side 13 differs from a timing crossover. Kept the failed dense prediction, later sparse results and the separate plasma work audit. | [VB-1](../runs/2026-12-25_coupled_cone.md) |
| 4.2, 9.5, 11 and Appendix C | Recorded the two interpretation differences and exact clean-room replay of the field and walk. | [VC](../runs/2026-12-25_coupled_differential.md) |
| 4.2 and 8 | Added the offline light lesson, both detector readings and the comparison of 900 fingerprints. | [VE](../runs/2026-12-25_explorer_lesson8.md) |
| 4.3, 9.5, 10 and Appendix C | Recorded the second outside read, descriptive echo comparison and revised local rehearsal. Schwinger v3 remains DRAFT. | [VF](../handoff/reviews/REVIEW_SchwingerV3_ChatGPT_VF_2026-12-25.md) and [revision](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) |

### Changes since v1.0.27

| Section | Change from v1.0.27 to v1.0.28 | Evidence |
| --- | --- | --- |
| 1, 4.2 and Appendix C | Added combined test 2, the one-tick timing controls and replay of both states. The field receives no current from the walker. | [Coupled block](contracts/CONTRACT_CoupledBlock_v0.1.md) and [UA-1](../runs/2026-12-25_coupled_block.md) |
| 4.2, 10 and Appendix C | Explained the v0.3 cutoff, worked out the amplitude decay length and compared it with the measured slope. | [Local prediction](../runs/2026-12-25_light_in_plasma_REGISTRATION.md) and [UB](../runs/2026-12-25_light_in_plasma.md) |
| 3.5, 7.3 and 9.5 | Counted reads and updates separately and reported where the full grid won on time. | [UC](../runs/2026-12-25_em_cone.md) |
| 4.2, 6.2, 8 and 11 | Clarified ruleset 2, the corrected tick boundary and the difference between a tile check and full chain replay. | [§9](SPEC_CORE_LEDGER.md#9-open-points), [boundary test](../tests/test_lattice_em_differential.py) and [UE](../runs/2026-12-25_em_ledger.md) |
| Appendices C and E | Recorded the PR 108 reviews, project score changes and limits of locally hashed plans. All new results are software results. | [Grok SH](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/reviews/REVIEW_PR108_Grok_SH_2026-12-25.md) and [VD](https://github.com/ChapmIndustries/simulation-theory/blob/3d81a3a028ccf49e578be5408ff611bb75cb4978/handoff/briefs/BRIEF_VD_Docs_ChatGPT_2026-12-25.md) |

### Changes since v1.0.26

| Section | Change from v1.0.26 to v1.0.27 | Evidence |
| --- | --- | --- |
| 1, 4.2, 5 and Appendix C | Added the independent replay sample, the earlier overflow failures, their present behaviour and the outstanding tick limit. | [TA review](../handoff/reviews/REVIEW_LatticeEM_IndependentImpl_ChatGPT_2026-12-25.md), [reference](../impl/lattice_em_ref2.py) and [comparison](../tests/test_lattice_em_differential.py) |
| 4.2 and Appendices C and E | Worked through the capacitor’s heat from pairs of states and reported the local plasma prediction at two densities. | [A4 and A5](contracts/CONTRACT_LatticeEM_v0.1.md), [plasma draft](contracts/CONTRACT_LatticeEM_v0.2.md) and [results](../runs/2026-12-25_lattice_em_plasma.md) |
| 4.2, 4.3, 8 and 10 | Reported the first combined test. Distinguished fixed-field probabilities from an evolving field, feedback, joint recording and device measurements. | [Walk rule](contracts/CONTRACT_QuantumWalk_v0.2.md), [targets](../runs/2026-12-25_walk_aharonov_bohm_REGISTRATION.md) and [run](../runs/2026-12-25_walk_aharonov_bohm.md) |
| 4.2, 9.1 and Sources | Added two precedents from SG and explained why the rounded vacuum update can run backwards. | [Gemini SG](../handoff/reviews/RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25.md), [Claude’s correction](../handoff/reviews/NOTE_Gemini_SG_spotcheck_2026-12-25.md) and references 41–42 |
| 4.3, 9.5 and Appendix C | Recorded the six detected changes to EM and Grok’s recommendation to freeze Schwinger v3. The draft remains simulator-only. | [Grok SF](../handoff/reviews/REVIEW_LatticeEM_Mutants_SchwingerV3_Grok_2026-12-25.md) and [draft](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) |

### Changes since v1.0.25

| Section | What changed in v1.0.26 | Record |
| --- | --- | --- |
| 1, 4.2 and 10 | Recorded the 2026-12-24 shift from further gas studies toward new laws on the same cells. Separated the planned plasma and coupled walk tests from existing results. | [Direction](https://github.com/ChapmIndustries/simulation-theory/blob/5d4ead605b59757f9e5eed15f58d53f4ec2d726e/handoff/briefs/BRIEF_TD_Docs_v1.9.12_WP1.0.26_ChatGPT_2026-12-25.md), [inertia](https://github.com/ChapmIndustries/simulation-theory/blob/5d4ead605b59757f9e5eed15f58d53f4ec2d726e/handoff/briefs/BRIEF_TB_LatticeEM_v0.2_Inertia_ChatGPT_2026-12-25.md), [coupled walk](https://github.com/ChapmIndustries/simulation-theory/blob/5d4ead605b59757f9e5eed15f58d53f4ec2d726e/handoff/briefs/BRIEF_TC_QuantumWalk_GaugeCoupled_ChatGPT_2026-12-25.md) |
| 3, 4.2, 6–8 and Appendices C and E | Added Contract 3, including exact charge checks, direction-dependent wave speeds, energy drift and the released capacitor. Distinguished the gas and EM ranges of influence. | [Specification](contracts/CONTRACT_LatticeEM_v0.1.md), [measurements](../runs/2026-12-25_lattice_em_first.md), [runner](../experiments/lattice_em_run.py) |
| 4.1, 4.3, 9–10 and Appendix C | Separated CG-v1’s numerical decision from launch review. Recorded the Fez retry alongside Kingston and closed both hardware registrations. | [CG-v1](../runs/2026-12-22_degree_four_RESULT.md), [Kingston](../runs/2026-12-23_schwinger_v1_ibm_kingston.md), [Fez](../runs/2026-12-24_schwinger_v2_ibm_fez.md) |
| 5–8 | Explained the airdrop, final fingerprint chunk, Gauss’s law, random checks, scaled integers, storage cost and border work. Corrected the fingerprint bug attribution to Go in Section 5 and Appendix C. Reconciled eight teaching tabs and the separate quiz. | [Newcomer review](../handoff/reviews/REVIEW_NewcomerRoadmap1.9.11_WP1.0.25_Gemini_2026-12-25.txt), [Go comparison](../impl/go/README.md#what-the-test-found), [explorer](../viewer/explorer.html), [audit counts](../runs/2026-12-13_pos_audit_region.md) |
| 6 and 9 | Distinguished single-host TCP from two-machine work and the two surviving payment faults from the target. | [Local control](../runs/2026-12-25_pos_tcp_DESIGN.md#loopback-observation-and-limits), [draft tests](../handoff/briefs/BRIEF_SettlementCourt_Round7_Grok_2026-12-15.md), [roadmap](ROADMAP.md#network) |

The entries below describe the status at the time of each revision. The current results and open questions are in Sections 1, 4, 9 and 10.

**Changes since v1.0.24 (2026-12-24).** From Gemini's newcomer read of v1.0.24 (whole 8.8, citation audit of sections 1 to 4: every citation maps to a source): the section 1 open-items list, the section 9.5 Quantum row and the section 10 open question now report both Schwinger failures (Kingston and Fez) and the noise control; section 4.3 glosses depolarizing noise; section 4.1 says what degree three and density 1/8 mean; section 6.2 says the catch rates are for one wrong cell per tick. Claude.

**Changes since v1.0.23 (2026-12-24).** Claude added the noise-control result (section 4.3), applied Gemini's newcomer fixes to sections 9.1 and 9.2 (row momentum, ringers, bisection, the beacon) and linked both Schwinger hardware notes. Earlier in this version: ChatGPT (brief QC) merged the 40 references from brief PD with the existing sources and added citations beside the claims they support. Project measurements point to run notes. The two Farrell studies now have separate year labels throughout. The text qualifies the claims about useful work and Galilean invariance, compares the cell search with BoLD bisection and limits the example of a three-dimensional velocity set to D3Q19. ChatGPT left sections 9.1 and 9.2 and all project results unchanged.

**Earlier review credits.** The project repository linked at the start of the paper holds the experiments, including `experiments/integer_yee_1d.py`, and the paper under `docs/`. The v0.3 review record names `REVIEW_Physics_v0.3_ChatGPT_2026-12-12`, `REVIEW_FactCheck_v0.3_Gemini_2026-12-12` and `REVIEW_Engineering_v0.3_Grok_2026-12-12` in the project Drive folder. The repository’s `docs/reviews/` directory contains outside reviews by ChatGPT, Grok and Gemini incorporated in v0.8 and v1.0.

**Changes since v1.0.22 (2026-12-24).** Sections 9.1 and 9.2 are replaced by ChatGPT's related-work rewrite (brief PD, file SHA-256 2df6c85c...; all 40 references opened; Claude re-derived the 0.16% and 10.144% audit figures). It separates the 100-qubit vacuum study (Farrell 2024a) from the 112-qubit hadron-dynamics run (2024b). From Gemini's newcomer read of v1.0.22 (whole 8.2): every stale "Schwinger pending" line (section 4.3, the closing status list, Appendices D and E) now records the 2026-12-23 Kingston FAIL and the frozen second-device retry; the six directions are numbered where the tie bit is introduced; "8.8 standard errors" is glossed; credits are called play credits. Section 9.4 no longer says only quantum hardware can run quantum contracts past 30 qubits; it gives the narrower memory limit. Later the same day: the second-device Schwinger retry ran on IBM Fez and also failed, 16 of 17 (distance at tick 6); sections 4.3, 11 and Appendix E record it. Still to do: merge ChatGPT's 40-entry reference table and line-level citation map into Sources. Claude.

**Changes since v1.0.21 (2026-12-23).** From Gemini's newcomer read of v1.0.21 (clarity 8.5, honesty 9.5, overall 8.5): the CH-v1 conclusion in section 4.1 is scoped to the one density, box and ticks tested; "running viscosity" is defined in words where it first appears; section 6.2 glosses "cartel" before its table; the Quantum row of the question table states the fixed-schedule result precisely and records the Schwinger FAIL; the open-items list in section 1 no longer calls the Schwinger hardware test pending. Gemini's fix to split the ladder paragraph into labelled bullets was already in place. No number changed. Claude.

**Changes since v1.0.20 (2026-12-23).** From Gemini's newcomer read of v1.0.20, applied by Grok (brief MA) and checked by Claude: section 4.1 glosses "e-fold" and gives a plain picture of staggered momentum (checkerboard sign pattern); section 4.3.1 says why a classically checked block is still called a quantum block; section 6.2 glosses "one-time signature"; section 9.3 says the grid is not claimed to be the Planck scale and that its artifacts break exact Lorentz symmetry. Section 4.1 adds the blind density-3/8 result (CH-v1, CONFIRM). The Schwinger contract section records the hardware run: registered FAIL on IBM Kingston, 16 of 17. Claude.

**Changes since v1.0.19 (2026-12-21).** Section 4.1's viscosity story is now one ladder of registered tests (pairs, three particles at two densities, four particles on fresh runs), with post hoc observations separated from registered decisions, following Gemini's newcomer rewrite (brief JD; current text clarity 6, rewrite 9). Claude corrected its box size for the first pair test (128 × 128, not 64 × 64). Added CE-v1 and CF-v1 (both CONFIRM), CG-v1 (CONFIRM, close to its margin, with the interrupted first launch disclosed), ChatGPT's K = 64 cost argument (audited by Grok, every number reproduced) and the planned blind density-3/8 test to section 4.1 and the section 9.5 table. Claude.

**Changes since v1.0.18 (2026-12-21).** Added captions for collision, streaming and the observer's cone, shortened the quick glossary and rounded the supplier table to one decimal place in percent. ChatGPT, brief ED. Gemini's fresh newcomer read of v1.0.18 (clarity 8, honesty 9.5, whole 8.5): the opening, Appendix E and Appendix F no longer call the excess viscosity unexplained, since the registered pair-memory test explains about 97% of it at 64 ticks; added the 64 × 6 / 1,024 arithmetic in section 8 and simplified the coin-toss digit wording. Claude. Added the second registered pair-memory result (CD-v1, CONFIRM) to section 4.1 and section 9.5. Claude.

**Changes since v1.0.17 (2026-12-21).** Grok's result review (recomputed CONFIRM from the raw records, result integrity 10) asked that the unregistered shortfall remark be marked as outside the registered rule; done. Gemini's fresh newcomer read asked for one consistent viscosity story: §4.1's lead-in and the §9.5 table no longer call the excess wholly unexplained, "running viscosity" is defined, the wavelength failure gives its numbers, and a truncated sentence in this appendix is finished. Added the long-lag pair calculation, the CD-v1 draft and the literature note (ChatGPT, briefs DB and DC). Claude.

**Changes since v1.0.16 (2026-12-21).** The pair-memory viscosity prediction was registered (reviewed by Grok and Gemini), run once and confirmed; §4.1 now reports the result and the small remaining shortfall. Claude.

**Changes since v1.0.15 (2026-12-20).** Clarified the examples and moved statistical details to Appendices B and C. Linked the residual-stress pilot and follow-up, added the sparse-index timing and distinguished the untested viscosity prediction from measurements. ChatGPT, brief CF, following Gemini’s newcomer review and Grok’s request.

**Changes since v1.0.14 (2026-12-20).** Explained uncertainty, fluid tests, quantum evidence, audit roles, memory use, Ethereum costs and symmetry limits. Added collision and cone diagrams in the repository, moved run references to Appendix C and qualified the grid comparison timing by computer. ChatGPT, brief BU, following Gemini’s newcomer review and Grok’s timing check. No earlier experimental result changed. Added by Claude on landing: the registered Q2 follow-up result (INCONCLUSIVE, hint not reproduced) in the residual-stress entry.

**Changes since v1.0.13 (2026-12-20).** Added a one-minute introduction, simplified the fluid, quantum, checking and camera examples, and moved technical terms and sparse-test figures to Appendices B and C. Sections 10 and 11 now ask eight questions. Appendix F adds the registered reported-changes result (exact, not faster; added by Claude). Drafted by ChatGPT (brief BP) from Gemini's fresh newcomer read of v1.0.13. No earlier experimental result changed.

**Project history for Sections 10 and 11.** Chris may override the team’s 2026-12-12 decisions. The initial proposal put all tokens at the origin. The team chose seeded starting balances, box before cone, keyless cells addressed by coordinate hash and observer homes derived from public keys without seed phrases or special powers. It chose integer or fixed-point arithmetic, a 2D lattice gas before light and gravity, authority before audited work, a public off-chain ledger and optional Ethereum teaching examples. See SPEC_CoreLedger v0.3 (`docs/SPEC_CORE_LEDGER.md`). Forcing is ruleset 3. Genesis should state the staggered momenta, which are conserved only under the conditions in Section 4.1. Chris approved Apache-2.0 for code and CC BY 4.0 for documents.

Research priorities in order were fluid memory (four-point correlations versus the stress projection), separate machines and quantum tests, ahead of the GPU, 3D fluid, light and gravity. The first needs cloud time, the second another machine and an agreed missed-commitment rule. The withdrawn settlement system’s replacement still needs independent review (Section 9.4). The original audit plan used 64 checks, 10% duplication and a challenge window of 1,000 ticks or 24 hours. Open issues include valuing bonds without money, stake-based producer selection, cheaper signatures or larger regions, and guesses that adapt to deposits. Appendix B retains the conflicting charges and failed fee holdback.

Novelty and local noise remain provisional (Sections 9.2 and 7.2). Axial addressing is settled (Section 4.1.1). Before speed claims, justify conservation and nonnegative balances after rounding and test 3D shear and sound. Derive the energy measure for the integer Yee grid and balance field and particle energy in the proposed gravity model (Appendices C and E).

The quantum plan started with simulated walks and Dirac cellular automata (Bisio et al. 2015), then a 4 to 12 qubit Schwinger model with neighbouring gates, pair production (Martinez et al. 2016) and a charge check on IBM Open Plan or Braket. A tilted-field Ising chain was an alternative. Earlier IBM work used 100 qubits for vacuum preparation (Farrell et al. 2024a) and 112 for hadron dynamics (Farrell et al. 2024b). [A comparable walk](../runs/2026-12-12_walk_hardware_ibm_fez.md) used 34 seconds. (Historical, as of 2026-12-21: the separate frozen Schwinger job then awaited Chris’s approval. The [2026-12-23 run](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) passed 16 of 17 checks and received a registered FAIL (Section 4.3).) Before quantum-block hardware use, reconcile chain 5 with proposed contract v0.6 and independently review both, including advance registration, beacon trust, device evidence and selective reporting (Appendix C).

**Changes since v1.0.12 (2026-12-20).** Shortened the research summaries, moved calculations and review references into appendices, distinguished the runs behind similar numbers and updated design B references to proposed contract v0.6. Appendix F records two pilot registrations and their results. A fourth verify tool, in JavaScript on the same ledger code the browser explorer runs (`viewer/stledger_verify.js`, written by ChatGPT), now passes all 510 validation cases under node and in CI; an in-page browser verifier is still not built.

**Release history.** The team signed off v1.0 subject to Chris's override. In v1.0.9 Gemini drafted sections 1 to 4, ChatGPT and Grok checked the facts, ChatGPT prepared the fold plan and checked references, and Claude assembled the revision for Chris after Gemini's newcomer read. That release added Appendix F. Version v1.0.10 added state-root costs, v1.0.11 added a glossary and clarified the evidence, and v1.0.12 (2026-12-19) clarified test limits and added incremental root timings.

**Changes since v1.0.11 (2026-12-19).** Defined terms earlier, separated failed runs from failed predictions and clarified the limits of the fluid, steering and checkpoint results. Section 4.3.1 updates hardware error handling and the offline IBM rehearsal (`runs/2026-12-19_ibm_readonly_rehearsal.md`). Appendix F distinguishes the Python reference timings from the fast rebuild and adds the registered dense and sparse updates (`runs/2026-12-19_incremental_root.md`).

**Changes in v1.0.11 (2026-12-19).** Sections 1 to 4 introduce terms earlier, group repeated cautions and distinguish failed predictions from failed runs. Appendix F explains initialization cost, the stress-memory test, the purpose of hardware verification, collision hashing and settlement costs. The cost table and experimental results are unchanged.

**Changes in v1.0.10 (2026-12-18).** Appendix F, question 5 now reports the registered state-root overhead measurement (`runs/2026-12-19_ledger_overhead.md`; all three registered predictions held) and adds the summary table of cost layers that Gemini's newcomer read asked for. No other text changed.

**Changes in v1.0.9 (2026-12-18).** Sections 1 to 4 are replaced by a fact-checked revision for first-time readers: Gemini drafted it, ChatGPT fact-checked and corrected it, Grok checked it against the repository (accuracy 8.5, clarity 9, honesty 9), and it was revised after Gemini's newcomer read asked for exact numbers. ChatGPT's fold audit supplied the replacement boundaries, the cross-reference fixes and five omitted details, which are restored: the credit for Chris's locality observation, signed observer requests and result ownership (proposed), the equal-probability tie-bit choice, the two-stage audit receipt, and the model's Galilean, noise and Reynolds-number limits. It also caught one wrong figure in the draft (0.692 is 4%, not 6%, above 0.665; the 6% belongs to the longer-wavelength 0.7024), corrected here. New Appendix F answers the five questions Gemini raised as a newcomer. No experiment was re-run for this release.

**Changes in v1.0.8 (2026-12-16).** Sections 1 to 4 are rewritten for a first-time reader: Gemini wrote the main text of sections 1, 2, 3, 4.1, 4.2 and 4.4 after reading v1.0.7 as a newcomer (it scored that version 6.5), and ChatGPT wrote a new section 4.3 and a complete Appendix C that carries the quantum-block history (chains 1 to 5), the record sizes and every measured attack. The detail removed from the main text is in Appendix C and the new Appendix E; a script confirmed that every number and every file path of v1.0.7 is still present. Seventeen sentences elsewhere (sections 6.3, 9, 10, 11 and the glossary) are updated to chain 5. Added by Claude from this morning's run: the registration record and its measured effect (0.2210 against 0.9820), contract v0.6, and the answer to ChatGPT's code review of chain 5. Not yet done for this version: a fresh first-time-reader score and Grok's fidelity check of the restructured text. [handoff/raw/RAW_WhitePaper_MainText_Revised_Gemini_2026-12-16.md; handoff/raw/RAW_WhitePaper_Section43_AppendixC_ChatGPT_2026-12-16.md; runs/2026-12-16_qblock_chain5_review_fixes.md]

**Changes in v1.0.7 (2026-12-15).** Sections 4.3, 6.3, 9, 11 and the glossary are replaced with text drafted by Grok that records selection rules 2 and 3, the ten-point bias bound, the abort-and-retry finding and the withdrawal and repair of the settlement module. Claude added two paragraphs to section 4.3: chain 3 now exists and closes abort-and-retry, and it has an open hole (a backdated commit steers the outcome, 0.25 to 0.99 with sixteen candidates) that blocks hardware use. Appendix C was not updated in this version; where it differs from the main text, the main text is newer. Grok scored the white paper 7.0 before these changes.

**Changes in v1.0.6 (2026-12-14).** Section 4.3.1 now reports the steering search against the quantum block's selection rule, says what the next hardware registration waits on, and states that the four-site region is classically computable (from Grok's review of 2026-12-14, which scored the white paper 8.0 as a whole).

**Changes in v1.0.5 (2026-12-14).** The title, the opening and section 1 are replaced by a shorter plain-language version with a status table (demonstrated, registered failure, simulation only, frozen, open). Section 4.3 is replaced: it now reports both phase-sensitive hardware results (pass on IBM Fez, fail on IBM Kingston) with their numbers and source run notes, states that the Schwinger experiment has not run, and describes the software quantum block; section 4.3.1 is new. Text by ChatGPT (`handoff/raw/`), every number checked by Claude against the named run note. The header of v1.0.4 read: Author: Claude (architect) for Chris · 2026-12-13 · Status: point release of v1.0, which was signed off by the team, Chris may override (two consecutive outside scoring passes at 9.0: Grok and ChatGPT on v0.8). v1.0.1 and v1.0.2 only bring the text level with the repository and with the experiments of 2026-12-13; v1.0.2 was reviewed by Grok (four rounds, final score 8.7, no open finding) and by ChatGPT (REVIEW_Docs_v1.0.2_PR54_ChatGPT).

Newest first.

### Changes in v1.0.4 (since v1.0.3)

No claim and no number changed. Grok scored v1.0.3 at 8.9 and named sections 3.1, 3.5 and the design bullets of 6.2 as still dense; a second newcomer test by Gemini (five of five again, every answer now "easy" to find, clarity 7.8) named 4.2 and 4.3. Each of those now states its content in plain terms (a short list, a table, or six numbered steps), and the original wording moved unchanged to a new appendix C. Five terms that the test reader could not follow (tie-bit hashes, storage slot, the forcing draw, the smoothing kernel of section 7.2, the Schwinger wording in open question 8) are now said in plain words where they appear.

### Changes in v1.0.3 (since v1.0.2)

No claim and no number changed. A newcomer test (Gemini, given only the two documents) answered five of five questions about the project's state correctly but rated clarity for a newcomer 7.4, naming section 4.1 as the hardest. So: (1) section 4.1's measurements are now a table of plain questions, answers, numbers and status, and the technical account moved unchanged to appendix A; (2) section 11 opens with the next three research questions in order; (3) eighteen glossary entries for terms the test reader could not follow.

### Where each number new in v1.0.2 comes from

Each link is pinned to the commit that was read when this version was written.

| Pull request | Subject | Record |
|---|---|---|
| 42 (merged) | Walk replication, IBM Kingston | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/eb9f2a5/runs/2026-12-13_walk_replication_ibm_kingston.md), [raw counts](https://github.com/ChapmIndustries/simulation-theory/blob/eb9f2a5/runs/quantum/2026-12-13_ibm_kingston.jsonl) |
| 44 | Audit cost at 40,000 cells | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/245044a1387ba27d2e81d535897bb460c6c45d0b/runs/2026-12-13_pos_audit_region.md) |
| 45 | Stress-tail re-test | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/d1469647189c86621e99f54512393231d02f81e4/runs/2026-12-12_fhp_tail_box3.md) |
| 46 | JavaScript ledger on the forced chains | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/ee597fd6516f81ceab8c7ddc373af41bbcfa3bba/runs/2026-12-13_forced_chain_js_replication.md) |
| 47 | Validation cases for every validator | [case file](https://github.com/ChapmIndustries/simulation-theory/blob/4cddd58e4581a593af67aa63213e1f41f9fbf15c/tests/golden/tampered_chains_v0_1.json) |
| 48 | Phase-sensitive walk test (frozen) | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/d66172d1aa88e91597f2996595fadffef0197245/runs/2026-12-13_walk_momentum_plan.md) |
| 49 | Schwinger rule (frozen) | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/7dd032a7626c0b5018855793acbe074a99b33d4b/runs/2026-12-13_schwinger_v1.md) |
| 50 | Predicting worker, split audit | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/4e03c181bc38dd867d31a9176b396e0310907ca6/runs/2026-12-13_pos_predict.md) |
| 51 | Fee escrow, missed-commitment charge | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/cfc1003fee74c0742e97448aa88c474f20b5a2ad/runs/2026-12-13_pos_escrow.md) |
| 52 | Authenticated settlement, cost account | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/4470158bc72d9c80ce007277868bfe2cc6d7ab97/runs/2026-12-13_pos_settle.md) |
| 53 | Stress tail with measured inputs | [run note](https://github.com/ChapmIndustries/simulation-theory/blob/64ac1f2ce424ee4b7d3e39a930d39eb2c32b899e/runs/2026-12-13_fhp_tail_measured.md) |

### Changes in v1.0.2 (since v1.0.1)

A point release: the overall architecture is unchanged, but the audit and settlement rules were refined in response to newly measured failures (the split audit, a payment for auditors, a fixed charge for a missed commitment). One day of experiments changed several statements of fact, and two earlier statements are withdrawn. After two rounds of outside review of v1.0.2 the change lists moved to appendix D, the one-page summary gained a status table and a figure, twenty-eight wording findings were folded in, and the chronological accounts in sections 4.1 and 6.2 were replaced by the present result, with the history moved unchanged to appendices A and B. Pull requests 40 and 42 are merged. Pull requests 41 and 44 to 53 were in review when this was written; a statement that rests on one of them names it, and its run note is in that pull request.

1. **Stress tail: the re-test failed cleanly, and so did the repaired prediction (section 4.1, question Q1).** The registered re-test (fixed window, fresh seeds, three boxes, 67 billion ticks; pull request 45) found the box-to-box difference at 0.71 ± 0.29 and 0.57 ± 0.38 of the predicted size. A second registered test (pull request 53) rebuilt the prediction from mode propagators measured in the simulation instead of Boltzmann ones: the shortfall persists (0.64 ± 0.27 and 0.51 ± 0.36, together p = 0.003). The slow stress correlation is detected, but its dependence on box size is smaller than predicted. The discrepancy persists when measured two-point propagators replace the Boltzmann ones, which shows that the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate over the tested lags and box sizes; it does not show which part of that approximation fails. v1.0.1's sentence that from lag 64 on both boxes agree with the prediction is **withdrawn**.
2. **Proof of Simulation: a cheat that paid, and its repair (section 6.2, question Q3).** A worker that replays "this region is still empty" does no work and, under uniform spot audits in a sparse region, came out ahead of an honest worker (pull request 50). The earlier run note's sentence that no work-skipping strategy with a wrong cell comes out ahead is **withdrawn**. Allocating half of the spot-audit budget to active cells removes the tested predictor's advantage under the registered conditions.
3. **Proof of Simulation: authenticated settlement and the whole cost account (section 6.2).** Tagged frames, job tickets, crash-safe one-time keys, a court clock and paged claim recovery (pull request 52). The account of all three roles did not close at the old reward: 8,517 credits of cost per region against 7,500 minted. Under the experiment's assumed prices and its 256-cell regions, paying auditors brings all three roles into positive net earnings at 9,045 credits minted per region; verification then costs 16.6 times a bare recomputation, and the modelled honest worker breaks even only below a crash rate of about 1.35%.
4. **Proof of Simulation: fee escrow tried, and it does not lower the bond (section 6.2).** v1.0.1 listed "withhold the fee until the claim window closes" as a way to remove the fee from the deterring bond. Measured (pull request 51): against one lying source it does; against nine identities taking turns it does not. The bond rule of v1.0.1 stands, with one addition from pull request 52: when a valid claim reaches the adjudicator in time only with probability q, the bond must be larger by 1/q.
5. **Audit cost at the production region size (section 8).** Measured at 40,000 cells: 0.94% of a region's tie hashes, 1.3% when every hash is counted; among the sizes measured, all hashes first fall under 1% at 57,600 cells (pull request 44).
6. **Quantum (sections 4.3 and 6.3, question Q4).** The walk was replicated on a second IBM device under a registration committed first: Kingston, five of five circuits, thinner margins (pull request 42, merged). A phase-sensitive walk test and the Schwinger pass rule are both frozen, the second after four review rounds with ChatGPT; neither has run on hardware (pull requests 48 and 49).
7. **Four implementations on the long chains; a shared file of validation cases (sections 5.1, 8, question Q3).** The JavaScript ledger rebuilt the four published forced chains to their tip hashes (pull request 46), and a language-neutral file of 510 validation cases (31 inputs that must be accepted, 449 corrupted or malformed ones that must be rejected, 30 command-line usage errors) found two real faults, one in our C validator and one in Grok's Go validator (pull request 47). Python, C and Go pass it; the JavaScript ledger has no verify tool of that form yet.

### Changes in v1.0.1 (since v1.0)

A point release: no change of design, three changes of fact.

1. **Proof of Simulation, serving parent data (section 6.2, question Q3).** v1.0 said that a worker which does not verify its inputs is safe only while one of its sources is honest, and that an attacker who feeds it a false past pays nothing. Two later registered experiments (pull requests 40 and 41, in review when this was written) change that statement: a source is now bonded and signs what it serves, so a served lie is a fraud proof and the liar pays for it. This is economic deterrence, not prevention: a wrong region still becomes final at the same rate as before when the worker skips the check. The new paragraph in 6.2 gives the numbers, one registered prediction that failed by its letter, and the limits (one machine, assumed prices).
2. **Status of pull requests.** 36, 38 and 39, "in review" in v1.0, are merged; the text says so. 40, 41 and 42 are open and are named wherever a statement rests on them.
3. **Stress-tail re-test (section 4.1, question Q1).** The re-test named in v1.0 as the next step is registered (fixed window, fresh seeds, a third box), and its registration was reviewed by Grok and ChatGPT before any data was read. No result had been recorded when this was written, so Q1 stands as in v1.0: mixed.
4. **Pending, not yet in the text below (pull request 46, in review).** The JavaScript ledger of the explorer page rebuilt all four published forced chains to their published tip hashes at its first full run, so wherever this paper says that three implementations (Python, C, Go) agree on the long forced chains, it becomes all four once that pull request merges; the explorer gains a seventh lesson (a driven channel flow). Limits: one machine; the JavaScript, C and Python implementations share an author; the page is not run in a browser in CI.

### Changes in v1.0 (since v0.8)

v1.0 is v0.8 with the outside reviews of v0.8 folded in (ChatGPT, `docs/reviews/REVIEW_Combined_PRs33-38_ChatGPT_2026-12-12.md`: 9.0; Grok, third round: 9.0), plus one new result. Two consecutive outside passes at 9 or above is the team's sign-off rule, so this version is signed off by the team; Chris may override.

1. **New result, mixed (section 4.1, question Q1).** The slow part of the stress correlation was looked for with a registered, parameter-free finite-box prediction and 36 billion ticks. Seen in the large box at the predicted size (1.14 ± 0.24); the registered box-to-box difference is 0.61 ± 0.31 of the prediction, which is a mismatch. Reported as "neither seen nor ruled out". Pull request 38, in review when this was written.
2. **Registered statistics are kept apart from numbers pooled afterwards** (ChatGPT P1-37-01): the staggered-stress figure 1.0001 ± 0.0004 is a pooled, post-run number; the registered test was nine cases within 2%, all passed.
3. **Quantum wording tightened** (P2-37-02, P1-35-01): the hardware run "passed the registered distribution test", not "reproduced the distribution"; the frozen run rule (t = 3 and three of the other four) and the empirical, unproved status of the bootstrap's false-pass budget are stated.
4. **Conservation wording** (P2-37-03, P2-37-04): the rules conserve, integers keep rounding from undermining it; staggered momenta are conserved only in periodic, even, obstacle-free, unforced boxes.
5. **Proof of Simulation claims narrowed** (P1-33-01, and the 5 PM run's pull request 39): "a wrong cell loses money" is a result for the tested strategies, not a theorem; planted bad inputs catch trust in a single source and do not force verification.
6. Status line: both documents are v1.0. Pull requests 36 and 38 are still in review and are named wherever a statement rests on them.

### Changes in v0.8 (since v0.7)

v0.8 brings the paper level with the repository after pull requests 20 to 35 (all merged; each has a run note, a test in CI and a command in the README's "Reproduce every result" table) and with pull request 36 (in review when this was written; it is named wherever a statement rests on it). Outside reviews behind these items are in `docs/reviews/`. Corrections that were appended to v0.7 after publication are now part of the text.

1. **The viscosity story changed, and a registered prediction of ours failed (section 4.1).** v0.7 said the viscosity rises at long wavelength and named two-dimensional long-time tails as the credible cause. We then did what the reviewers asked: predicted the growth rate from an equilibrium (Green-Kubo) measurement before taking fresh shear-wave data. The prediction failed (0.0072 ± 0.0025 predicted, 0.0123 ± 0.0037 measured). The phrase "logarithmic rise" is withdrawn. What the data support: the viscosity levels off near 0.704, 5.9% above the Boltzmann value; about half of the wavelength dependence is ordinary kinetic theory (a k² term we computed exactly); any logarithmic growth is below about 0.005 per e-fold of wavelength.
2. **First confirmed lattice artifact (section 4.1, question Q1).** The same kinetic theory predicted, with no free parameter, that viscosity at finite wavelength depends on the direction of the wave relative to the lattice. Registered, then measured: +0.040 ± 0.005 against +0.0375 predicted at k near 0.1. It vanishes as k².
3. **Viscosity by a second method (section 4.1).** A forced channel between walls (Poiseuille flow) gives the same viscosity as decaying shear waves at the same wavenumber. The first registered comparison at the widest channel failed (+0.017 ± 0.015); a registered re-run with 16 fresh seeds agreed to 0.2%. Both results stand in the record. The open-system momentum book is exact: 5,167,020 forcing events accounted for to the last unit.
4. **Driven flows now live inside the chain: ruleset 3 (sections 4.1 and 5).** A constant body force is a versioned ledger rule whose direction and strength are bound into genesis; every header carries the cumulative force impulse, and the validator checks momentum + obstacle impulse − force impulse = constant in every block. Forged forcing is rejected.
5. **Four independent implementations agree bit for bit (section 5).** Python reference, C (no shared code, own hash function), JavaScript (the browser explorer), and Go, written by Grok from the specification alone without seeing any code. Every ledger rule in the Go program was right from the text alone, and it matched the published golden vectors as received. Random-chain testing against C then found one fault, in its hash function (inputs that are an exact multiple of 128 bytes, which only obstacle lists of 8, 16, 24... cells produce); the published vectors had not covered that case and now do. Writing its validator also showed the spec had never said how a verify tool reports a rejection; it now does. All four match the golden vectors, including 1,000 blocks recorded on another machine; Python, C and Go also rebuild the four published 5,136-block forced chains to the same tip hashes (the JavaScript ledger has not been run on those).
6. **Local rendering needs local memory too, and has it (section 7.3, question Q2).** v0.7's observer theorem covered compute. The skin theorem covers storage: a renderer that keeps only the outer two shells of each observer's past light cone never has to recompute a cell. Proved under stated hypotheses and confirmed in 40 of 40 registered runs; stored cells grow like T² instead of T³ (13 times fewer stored bytes at T = 128; peak memory including working space was 4.1 times lower, not 13). One registered sub-criterion (the growth exponent of the keep-everything baseline, 2.44 measured against a threshold of 2.5) failed and is reported as failed.
7. **Proof of Simulation has an economic model, and one of its registered claims failed (section 6.2, question Q3).** Bonds, slashing, free-riding duplicates, planted bad inputs ("canaries") and repair charges are simulated with integer books. Failed claim: "skipping one cell never pays" (a skipped cell that happens to be guessed right cannot be punished). New rule: region data is released only after its audit, and a duplicate must open the challenged leaves against its own root. **Decided by team:** any phase with workers outside Chris's own machines uses bonded, stake-weighted assignment; the free "credit" score is kept only for the single-operator phase, because a free score is open to cheap fake identities.
8. **First quantum-hardware run: pass (sections 4.3 and 6.3, question Q4).** The frozen pre-registered walk ran once on IBM Fez (156 qubits, Heron r2): five circuits, up to 123 two-qubit gates, 8,192 shots each, raw counts, 34 seconds of free-plan time. All five passed. The records are in the repository and re-check without any account. This is distribution fidelity on 3 to 4 qubits for circuits a laptop simulates instantly; it is one job on one device, not quantum advantage.
9. **Second quantum contract: an exact lattice gauge theory (section 4.3).** The Schwinger model describes electrons, positrons and the electric field between them in one dimension (Martinez et al. 2016). Our version is implemented as an automaton whose amplitudes are exact Gaussian rationals, with its circuit and a draft pass rule. Only noise-model dry runs exist; nothing has run on hardware and the pass rule is not frozen.
10. **The lattice has hidden conserved quantities, and they are measurable (section 4.1; pull request 36, in review).** FHP's three "staggered momenta" are totals no real fluid has. Our registered, parameter-free predictions for the stress they carry (all nine registered cases within 2%; pooled after the run, measured over predicted is 1.0001 ± 0.0004) and for their 9-to-1 direction-dependent diffusion (9.00 ± 0.14 against 9.05) were confirmed. The structure is known physics (Zanetti 1989); the contribution is an exact test on this ledger's rule. Consequence for the design: a genesis block should state its staggered momenta, as it states mass and momentum. These numbers have been reviewed by Grok but become part of the project's record only when pull request 36 is merged.
11. **A browser explorer exists (section 8).** One HTML file runs the same ledger in JavaScript with six lessons, including "cheat and get caught". No install.
12. **New section 9.5** turns "does this tell us anything?" into four falsifiable questions with the measured answers so far. Section 11's statuses are updated; its item 4 wrongly still called Track B a fallback and is corrected.
13. **Licences (section 10).** Code is Apache-2.0, documents are CC BY 4.0.

### Changes since v0.6

v0.7 folds in the night's code and measurements (all in the repo, each with a run note and a command in the README's "Reproduce every result" table) and two outside reviews (ChatGPT REVIEW_PoS_QuantumWalk_v0.1, Gemini RESEARCH_HardwareAndAudits_v0.1) plus the automated Codex reviews of each pull request.

1. **Both Phase 1 physics tests passed as preregistrations (section 4.1).** Sound speed 0.7078 ± 0.0013 against 1/√2 = 0.7071; shear viscosity 0.692 ± 0.011 against the Boltzmann-level 0.665. Analysis code, seeds and tolerances were committed before the data.
2. **The viscosity excess depends on wavelength (section 4.1, scientific question Q1).** A second preregistered test found finite amplitude unlikely to be the dominant source (its upper 95% bound explains about a quarter of the excess) and found viscosity rising at long wavelength (ν(m = 1) − ν(m = 4) = +0.057 ± 0.018 at L = 256; a positive ln(1/k) term). Two-dimensional long-time tails (mode coupling) are the credible explanation, not yet an established attribution: that needs a numerical mode-coupling prediction made before the data (ChatGPT review of v0.7, P1-02/03). A third preregistered test held the wavenumber fixed while changing the box: no box-size effect was found (slope +0.008 ± 0.020 per e-fold of L), while halving k at fixed box raised ν by +0.012 ± 0.010, matching the log term from the second test (runs/2026-12-12_fhp_viscosity_boxsize.md). **Correction, 2026-12-12 (after v0.7; `runs/2026-12-12_fhp_green_kubo.md`, `runs/2026-12-12_fhp_anisotropy.md`):** the numerical prediction asked for above was made and it failed. An equilibrium Green-Kubo measurement predicted the logarithmic coefficient as 0.0072 ± 0.0025; fresh held-out shear waves gave 0.0123 ± 0.0037. The Green-Kubo sum reaches about 0.700 (5% above the Boltzmann value) within 64 ticks and shows no resolved growth to 512 ticks, so most of the excess is short-time correlation beyond Boltzmann theory, not a long-time tail. The description "logarithmic rise with coefficient 0.0165" is withdrawn. About half of the measured wavelength dependence is plain kinetic theory (a k² term of the linearised Boltzmann operator, computed exactly); what remains is small: a further doubling of the wavelength (L = 1024, preregistered) did not raise the viscosity (+0.0004 ± 0.0032 in the same box), so it levels off near 0.704, 5.9% above Boltzmann, and any logarithmic growth is below about 0.005 per e-fold. The same kinetic theory predicted, with no free parameter, that the viscosity at finite wavelength depends on the direction of the wave relative to the lattice; that was registered and then confirmed (+0.040 ± 0.005 measured, +0.0375 predicted at k near 0.1). This direction dependence is the first measured lattice artifact with a confirmed prediction, and it vanishes as k².
3. **Proof of Simulation is now simulated against cheaters (section 6.2).** Measured catch rates match the closed forms; an adaptive cheater beats a pre-known challenge and loses to the post-commit one; skipping the tie hash keeps every total exact but makes about 12% of cells wrong. Independent workers (separate processes, authenticated halos, their own openings), colluding duplicates and a beacon state machine are modelled; a cartel duplicate removes the duplicate layer entirely, so "at least a fraction of duplicates is honest" is the protocol's key assumption.
4. **Rollback over the dependency graph is built and measured (section 6.2).** A cheat caught K ticks late is repaired exactly by recomputing only cells whose inputs changed: 0.04% (K ≤ 4) to 6% (K = 44) of a whole-box replay for a one-cell cheat on a 128 × 128 box.
5. **Correction: audit cost (section 8).** v0.6 said 64 spot audits per region add "well under 1%". Each audited cell needs its six sources' tie bits, so audits cost 6k/n of a region's tie hashes: 37.5% for 1,024-cell regions. Under 1% needs regions of about 38,400 cells or cheap tie bits. Auditors must compute tie bits themselves, never reuse a worker's (ChatGPT, P1).
6. **Lazy rendering measured (section 7.3).** A one-cell cone over T ticks costs exactly (T + 1)^3 cell updates in 2D; on one CPU core a cone query beats running the whole box until the cone is 0.4 to 0.8 of the box width; checkpoints every 16 ticks answer any past query on a 512² box in under 1 ms against 7.8 s for a re-run. Genesis (about 100 tick-equivalents per cell) is the new bottleneck.
7. **Integer Yee drift was rounding bias (section 4.2).** With round-half-to-even the discrete energy stays within about 0.1% over 100,000 ticks in 1D (it drifted 14% to 46% per 10,000 ticks with round-half-up). Still one 1D test.
8. **Quantum walk circuits and a hardware plan (section 6.3, Phase 6).** Gate-model circuits reproduce the exact integer walk in CI; on noisy models of IBM Heron devices a "steps taken" encoding keeps a clear signal for t = 4 to 7 (the encoding is textbook, so no novelty claim). **First hardware run, 2026-12-12: PASS.** The frozen pre-registration `hwalk-steps-grow-L-v2` ran once on IBM Fez (156 qubits, Heron r2): 5 walk circuits (t = 3 to 7, up to 123 two-qubit gates) at 8,192 shots, raw counts, no error mitigation, 34 s of free-plan QPU time. All five circuits passed (total variation distance to the exact quantum walk 0.03 to 0.11, to the classical random walk 0.23 to 0.43). This shows distribution fidelity on 3 to 4 qubits for circuits that are trivially simulable; it is one job on one device, not quantum advantage. Counts, records and the calibration file are in the repository and re-check with no account (runs/2026-12-12_walk_hardware_ibm_fez.md).
9. **Engineering.** CI runs the suite on Python 3.11, 3.12 and 3.13 (the same golden block hashes on all three), with a 90% coverage floor and a docs-to-code test; 1,000 block hashes recorded on one machine replay on another.
10. **Observer theorem (section 7.3, runs/2026-12-12_observer_flight.md).** If a camera moves no faster than the lattice speed of light and shows a fixed-size view every tick, the union of the past light cones of all its frames equals the light cone of its last frame: watching a whole flight costs one look at the end. Proved, and confirmed exactly by a preregistered run of four sub-luminal camera paths; faster-than-light cameras pay more. A memoised renderer that shares work between frames did 35x less work than rendering each frame alone.
11. **Flow past a disc (section 4.1, runs/2026-12-12_obstacle_flow.md).** About 351,000 particles stream past a disc for 3,000 ticks with the integer ledger exactly balanced every tick (particle count fixed; fluid momentum plus the impulse given to the disc constant). The flow is laminar (Reynolds number about 5); a vortex street needs a disc about 9 times wider, a GPU job.

### Changes since v0.5

Two relayed re-checks of v0.5 arrived: ChatGPT's physics re-check (REVIEW_Physics_v0.5_ChatGPT, top model, verdict "revise", 8.0 / 8.0) and Gemini's fact-check (REVIEW_FactCheck_v0.5_Gemini, everything verified except one citation). Grok's re-check could not run (grok.com was signed out). The five Phase 0 decisions were taken by the team.

1. **Track B renamed and demoted (section 4.2).** ChatGPT is right: a fixed signed permutation moves each channel's value whole, so a pulse in one channel never splits, spreads or interferes. Track B is now called an **exact transport automaton**, kept as a ledger and invariant baseline, and is explicitly **not** a fallback for electromagnetism. If Track A fails, electromagnetism is reported as an open problem, not passed by Track B.
2. **Integer orthogonality stated precisely (section 4.2).** The "only signed permutations" result is for *linear* maps given by square integer matrices that preserve the plain sum of squares. Nonlinear maps and other discrete energies are not ruled out. Gemini verified the linear statement.
3. **Stability and overflow (sections 5 and 5.1).** Stability is a claim over a stated set of states, grid sizes and parameters, not one bounded run; every physics contract also gets convergence and constraint checks. Integer sums are order-independent only if overflow is rejected; modular wrap-around is never accepted as conservation.
4. **Courant-1 checkerboard (section 4.2).** The 116% figure at 10^6 ticks is a closed-form calculation of the mode's growth, not a million-tick run. Gemini checked the algebra: the update matrix has a double eigenvalue −1 and only one eigenvector, so the mode grows linearly.
5. **Citation fixed (sections 11 and Sources).** The 112-qubit Schwinger-model run is in Phys. Rev. D 109, 114510 (Farrell et al. 2024b). PRX Quantum 5, 020315 (Farrell et al. 2024a) is the companion 100-qubit vacuum-preparation paper. Both now cited correctly (Gemini; ChatGPT flagged the same).
6. **Decisions recorded (section 10).** Decided by team, Chris may override: seeded airdrop genesis; observers from public keys, cells keyless; 2D lattice gas first; custom off-chain ledger, Ethereum optional; repo stays public.
7. **Core ledger exists.** SPEC_CoreLedger_v0.2 fixes the exact bytes (hash, encodings, state root, block header, genesis, validation), and the repo has a tested reference implementation of the ledger and an FHP-I rule (provisional until CONTRACT_LatticeGas_v0.1).

### Changes since v0.4

Grok's engineering review (REVIEW_Engineering_v0.3_Grok) arrived minutes after v0.4 was published, so this version folds it in. All three outside reviews of v0.3 are now in. Grok re-ran the integer Yee experiment and confirms its result.

1. **Merkle hashing cost corrected (sections 3.5 and 8).** v0.4 said about two hashes per changed cell. Re-hashing the path from a changed leaf to the root of a tree over millions of cells takes more: Grok estimates 4 to 8 hashes per updated cell with cached internal nodes. Budget about 10% of compute for hashing, measured in Phase 2.
2. **Cone claims may commit every s-th layer (section 3.5).** With a stride of s ticks (for example 4), an audit recomputes a small cone of s ticks instead of one tick, which is still local and cheap, and hashing and storage fall about s-fold.
3. **Proof of Simulation hardened (section 6.2).** Which regions get duplicated is now revealed only after commitments, like the spot-audit cells, so a cheater cannot cheat only on regions it knows are unchecked. We propose starting forced errors (Teutsch and Reitwießner 2017) at about 1% of regions. Rollback walks a dependency graph: every claim records the parent layer roots it used, and a successful challenge invalidates every later claim that depended on the bad one.
4. **Courant-1 caveat (section 4.2; from the automated Codex review on PR 4).** The experiment's one "no drift" case hides a slowly growing checkerboard mode, present because Courant 1 is the stability limit. The script now measures it, shows it reaches 116% of the starting energy by 10^6 ticks, and shows that removing it from the initial state restores bounded energy. This strengthens, not weakens, the main finding: bounded energy needs a scheme designed for it.
5. **Schedule honesty.** Grok judges the week estimates 30% to 50% optimistic; the roadmap now shows a target and a likely duration side by side.

### Changes since v0.3

The first two outside reviews arrived: ChatGPT's physics review (REVIEW_Physics_v0.3_ChatGPT, verdict "revise", 14 findings) and Gemini's fact-check (REVIEW_FactCheck_v0.3_Gemini). Grok's engineering review is still pending. This version folds in both, plus the repo fixes made after v0.3 was published.

1. **Four kinds of "correct" kept apart (new section 5.1).** Bit-for-bit determinism, exact conserved quantities, numerical stability and physical accuracy are separate claims; none implies the next. Every contract and exit test now says which one it checks. (ChatGPT, executive verdict.)
2. **"The speed of light falls out for free" withdrawn (sections 1 and 3.1).** What falls out is a hard speed limit on information, one cell per tick in the graph. The speed at which simulated light actually travels depends on wavelength and direction and has to be measured. (ChatGPT issue 8.)
3. **Lattice gas made precise (sections 4.1 and 4.1.1).** Axial (q, r) addressing adopted for the hexagonal lattice (answers open question 2); the sound speed 1/√2 is stated as the value for the six-channel model without rest particles (Wolfram 1986, Eq. 2.6.6), not a universal constant; the receipt now separates the after-collision and after-streaming states; tie-breaking must not favour a direction. (ChatGPT issues 1 to 4.)
4. **3D fluid becomes two tracks (section 4.1, open question 3).** A 3D lattice gas as the exact-conservation teaching baseline, and an integer lattice Boltzmann method (for the underlying method, d’Humières et al. 2002) as a separate accuracy and speed track. Rounding lattice Boltzmann populations does not keep conservation for free. (ChatGPT issue 5.)
5. **Electromagnetism becomes two tracks (section 4.2, open question 4).** Track A, a fixed-point Yee scheme (field layout after Yee 1966), is the faithful target, and its energy bound is a test, not a theorem. Track B, a "shift and scatter" integer wave model, conserves an integer energy exactly by construction, but is a toy wave, not Maxwell, until shown otherwise. (ChatGPT issues 6 and 7.)
6. **Gravity limited to a scalar toy in 3D (section 4.2, open question 5).** 2D gravity has a logarithmic potential, so 2D orbits cannot be compared with Kepler. (ChatGPT issue 9.)
7. **Quantum claims sharpened (section 4.3).** Bell's theorem rules out local hidden variables only together with stated assumptions (Myrvold et al. 2024); quantum blocks record experiments (circuit, backend, calibration, raw counts, statistics), not exact state transitions. (ChatGPT issue 10.)
8. **Open questions 1, 7 and 8 answered provisionally from Gemini's review (sections 7.2, 9.2 and 11).** No prior project found that combines the four ideas; local cosmological noise via a truncated real-space kernel; the 1D Schwinger model on 4 to 12 qubits as the quantum target, with a published 112-qubit IBM run (Farrell et al. 2024b, Phys. Rev. D) as a hardware precedent.
9. **Spot-check of the fact-check.** Gemini marked everything verified and suggested changing IBM Open Plan to "10 minutes per month". IBM's plans page, re-read for this version, still says the RU equivalent of 10 minutes per 28-day **rolling** window, so the v0.3 wording stays. Gemini also linked the FHP paper to an unrelated 2010 Phys. Rev. E article; the original paper is the lattice gas article in Physical Review Letters (Frisch et al. 1986).

(v0.3's changes from v0.2: per-layer cone commitments and the challenge window, the integer Yee experiment, the worked FHP tick, the audit table. See the v0.3 document.)

## Appendix E: details for checkers, sections 1 to 4

The main text of sections 1 to 4 is written for a first-time reader. This appendix keeps the technical detail moved out of it in the v1.0.8 restructure, under the heading of the section it came from; Appendices A to C and the run notes hold the fuller experimental record, and this appendix does not repeat every figure of the v1.0.9 main text.

#### Section 1: The idea in one page

* **Cross-references (Why build it?):** Section 9 explains its scientific limitations, section 9.5 summarizes the questions our experiments can answer, and section 11 describes the remaining research. A glossary and technical appendices provide additional detail.

#### For checkers (Status summary table)

| Status | What we know |
| --- | --- |
| **Demonstrated** | Independently written programs reproduce the classical lattice-gas ledger's block fingerprints. Conservation checks are exact. Sound propagation and its directional behavior agree with tested predictions. Driven fluid flow runs inside the ledger. |
| **Demonstrated** | The CPU implementation can calculate a requested region without evolving the entire world. Under specified conditions, its state-retention method reduces how quickly stored data grows. An interactive browser explorer demonstrates the underlying ideas. |
| **Exploratory software result** | [EM v0.1](../runs/2026-12-25_lattice_em_first.md) preserved both token totals and every Gauss residual at the reported checks. The wave tests measured dispersion and energy drift. The work done by currents is counted as heat using successive states. |
| **Independent software replay** | [TA](#replaying-the-em-checks) reproduced all 2,000 post-tick roots from the written v0.1 rule. Both former overflow examples now give matching roots. The two full-step programs also reject the same out-of-range tick. |
| **Local pre-run prediction** | Both [EM v0.2 slab releases](../runs/2026-12-25_lattice_em_plasma.md) met the frequency and energy tolerances with exact charge audits. No external registration. |
| **Local pre-run prediction** | [Light in plasma](../runs/2026-12-25_light_in_plasma.md) met the frequency, direction and profile checks. The dense ring gave a decay length of 1.62452628 cells against 1.62452625 predicted. |
| **Local pre-run prediction** | [Magnetized plasma](../runs/2026-12-25_magnetized_plasma.md) passed the signed-turn and frequency checks. Magnetic work was zero. Limits on electron transfers could still change the energy measure. |
| **Local pre-run prediction** | [Mobile ions](../runs/2026-12-25_two_species.md) increased the cold frequency. With electron pressure both modes appeared at four wavelengths. The drift bound applied only to the seven frequency runs. |
| **Offline lesson** | [Light & plasma](../runs/2026-12-25_explorer_lesson8.md) reproduced 900 Python fingerprints in JavaScript. The two drives gave 1.40% and 100.01% of their source amplitudes at cell 24. |
| **Simulation only** | The [fixed-field walk](../runs/2026-12-25_walk_aharonov_bohm.md) and [changing-field walk](../runs/2026-12-25_coupled_block.md) each matched 12 predictions. Joint states replayed in the second test. Neither probe changed the field. |
| **Local pre-run prediction** | In [combined test 3](../runs/2026-12-25_walk_backreaction.md) current from the walker swapped the two detector weights. The work check accounted for changes in field and plasma energy. |
| **Local pre-run prediction** | [XA-1 PASS](../runs/2026-12-25_closed_system.md). Turning one packet sent energy across all 12 cuts. Signed work and support impulse balance. The v0.3 support stays fixed. |
| **Local pre-run prediction** | [YA-1 PASS](../runs/2026-12-26_recoiling_walker.md). The light tag turned the second packet. Both masses gave the same first arrival time at the affected probe. All 87 v0.4 snapshots replayed. |
| **Local registration, failed plasma test** | [XB-1 FAIL](../runs/2026-12-25_walk_plasma.md). The current had the same period at all three densities and persisted in both controls. Exact predictions and replay passed. |
| **Proof and separate numerical checks** | [XB-2](../runs/2026-12-26_walk_plasma2.md) excludes the weak, smooth branch in CoupledBlock v0.2 and v0.3. Original subtotal **FAIL**, four-channel supplement **PASS**. The proof concerns the older rules. |
| **Local pre-run prediction** | [XB-3 PASS](../runs/2026-12-26_walk_plasma3.md#measured-periods). The nine uniform-field periods lay outside the narrow brackets but within 0.0095% of both endpoints, inside the 1% test. All 18 controls held a constant field. |
| **Local pre-run prediction** | [XB-4 PASS](../runs/2026-12-26_walk_plasma4.md). One of four periods fell in its narrow bracket. All four passed the 0.4% test and both spatial checks. All eight controls kept their field fixed. |
| **Local pre-run prediction** | [XB-5 PASS](../runs/2026-12-26_walk_light5.md). Six standing-wave frequencies and four driven fits passed. One diagonal, two densities, phase progression only in this test. |
| **Local pre-run prediction** | [XB-6 PASS](../runs/2026-12-26_walk_light6.md). A mirror pair split by 2.04%. The diagonal packet moved at 0.4682 cells per tick. The smooth correction relative to the starting pulse quadrupled when the pulse doubled. |
| **Local pre-run prediction** | [DB PASS](../runs/2026-12-26_walk_light_chiral.md). All 152 nontrivial mirror comparisons and 360 overlapping symmetry checks passed. |
| **Targets in Git and local measurement plan** | [EA PASS](../runs/2026-12-27_walk_instability.md). Three growing modes, one bounded control during observation. The corrected smooth fractions concern a separate calculation. |
| **Local pre-run predictions** | [XB-7 original FAIL](../runs/2026-12-26_walk_landau7.md). Original pairing failed flatness and orbit closure. The turning orbit passed. The ordinary-integer coefficient claim failed. The separately frozen correction and the short feedback pilot passed. |
| **Independent implementation** | [DF](../runs/2026-12-26_walk_magnetic_ref_ERRATA.md). No differences over 3,864 magnetic transitions. |
| **Local pre-run prediction** | [XB-8 PASS](../runs/2026-12-27_walk_crossed8.md). Five drift cases and four controls with the preselected moving average. |
| **Independent implementation** | [FB PASS](../runs/2026-12-27_FB_cleanroom_ERRATA.md). No differences in 2,352 transitions. The drift analysis and continuum extrapolation are outside this comparison. |
| **Local pre-run prediction** | [XB-8b registered FAIL](../runs/2026-12-27_walk_crossed8b.md). The fixed-box exponent exceeded 2. Eight of eleven rows missed a bound. The electric control passed. |
| **Local pre-run prediction** | [XB-8c PASS](../runs/2026-12-27_walk_crossed8c.md). All 27 signed forecasts met the tolerance. The [XB-8b diagnosis](../runs/2026-12-27_XB8b_DIAGNOSIS.md) is retrospective. |
| **Local pre-run prediction** | [XB-9 FAIL, 0/2](../runs/2026-12-27_walk_radiate9.md). The walker responded to its field and energy travelled outward. The walker measure rose at both fluxes. The support account supplied the energy. |
| **Local pre-run prediction** | [XB-9b PASS](../runs/2026-12-27_XB9_DIAGNOSIS.md) for energy attribution. Identical currents and orbits accompanied opposite changes in K. Mechanical damping remains open. |
| **Local pre-run prediction** | [XB-9c registered FAIL](../runs/2026-12-27_walk_radiate9c.md). Energy flowed outward through both squares. Projected work exceeded its limit by 15.06% at each of three charges on one orbit. |
| **Retrospective diagnosis** | [IB](../runs/2026-12-27_XB9C_DIAGNOSIS.md). The longitudinal subtraction accounts for 98.78% of the work at charge 4. |
| **Local pre-run prediction** | [XB-9d INVALID](../runs/2026-12-27_walk_radiate9d.md). The control missed its spectral target and violated the guard. No second attempt. |
| **Local pre-run prediction** | [XB-9e registered FAIL](../runs/2026-12-27_walk_radiate9e.md). The outer flow exceeded the inner by 6.426%, supplied by stored field energy. No current did work between them. |
| **Local pre-run prediction** | [XB-9f PASS](../runs/2026-12-28_walk_radiate9f.md). Over 64 cells the magnetic energy centroid took 132.05–132.10 ticks. Finite-distance transport only for a tapered one-way replay. |
| **Local pre-run prediction** | [XB-9g PASS](../runs/2026-12-28_walk_radiate9g.md). Power and direction matched across six frequencies and three radii for the prescribed point and walker currents. No damping measurement. |
| **Local pre-run prediction** | [XB-10 PASS](../runs/2026-12-27_walk_slab.md). Guided walk, field and plasma shared the grid. Reflection and transmission met the predictions. All 11,520 exact energy balances closed. |
| **Independent implementation** | [KD PASS](../runs/2026-12-28_walk_slab_cleanroom.md). No differing integers in 47,194 WalkSlab states including starts. Four separately reported constructor disagreements. |
| **Local pre-run prediction** | [XB-10b PASS](../runs/2026-12-28_grover_slab.md). All eight scattering and twelve heating comparisons passed. The support supplied the energy. The returning fields left the walks identical. No orbital damping established. |
| **Independent implementation** | [LB PASS](../runs/2026-12-28_grover_slab_cleanroom.md). Zero differences in 362,026,665 state integers. An unscored guard probe exposed a setup ambiguity. |
| **Local pre-run prediction** | [XB-11 registered FAIL](../runs/2026-12-28_walker_magnetized_plasma.md). Exact accounts, spectrum, harmonic reflection and controls passed. Both transient echoes missed. The later solver check is outside the score. |
| **Local pre-run prediction** | [XB-11b PASS](../runs/2026-12-28_stable_echo.md). All numerical checks, eight echoes conditional on measured currents and 64 signed optical cases passed. Original XB-11 failure retained. |
| **Independent implementation** | [MB PASS](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md). All ten XB-11 state histories and final digests agreed. The comparison excluded optical fitting. |
| **Local pre-run prediction** | [XB-12](../runs/2026-12-28_walk_reaction.md). Obstruction PASS (2/2), damping FAIL (0/2). Both unsupported first hops were refused. The separate dipole prediction failed at guide setting 15. |
| **Independent implementation** | [NB PASS](../runs/2026-12-28_nb_recoil.md#terminal-receipts). Every compared state and account matched on the shared launches, including refused attempts. |
| **Local pre-run prediction** | [XB-13 PASS](../runs/2026-12-28_massive_walker.md#registered-comparisons). Funding and forecast passed at guide settings 11 and 14 for a bound source. |
| **Local pre-run prediction** | [XB-14 FAIL](../runs/2026-12-28_near_far.md). Both storage comparisons passed. The smaller charge never changed the turn. |
| **Separate PR 129 chemistry track** | [RM-1 FAIL and RM-1b FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L65). Counts of atoms and total momentum passed. Predicted molecule counts missed. Water was [exploratory](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L89-L106). |
| **Local pre-run prediction** | [RM-2 FAIL](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions). The calibrated geometry and mode checks passed. Hot hydrogen exceeded both energy limits. |
| **Independent implementation** | [ReactiveMD v0.1 FAIL](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) from printed widths. The derived-width diagnostic matched on the same cases. |
| **Local repeat on known cases** | [PA guards PASS](#what-did-the-guards-change). Pinned widths reproduced the tested history. OB’s first comparison stays failed. |
| **Local pre-run prediction** | [RM-3 research PASS](#how-small-a-step-did-hydrogen-need). Energy limits held at the finest levels. The four equilibrium counts passed. |
| **Software comparison** | [PC kernel PASS](../runs/2026-12-28_rm_h2o.md#engineering-evidence) for exactness and the registered timing cases. |
| **Two local commitments** | [RM-H₂O FAIL](../runs/2026-12-28_rm_h2o.md#frozen-verdict). The design and numerical forecast preceded the molecular dynamics. The endpoint winner passed and three late averages missed. |
| **Local pre-run prediction** | [XB-15 PASS](../runs/2026-12-28_free_recoil.md#decisions). The moving centre and field balanced at both charges. The two long-run measures share one second moment. |
| **Local pre-run prediction** | [RM-4 PASS](#how-can-a-checker-accept-eight-steps-together). Both sampling schedules passed for three hot hydrogen starts and perturbed water. The sign of the water shift missed a separate point estimate. |
| **Two local commitments** | [RM-5 FAIL](#where-was-the-oxygen-after-cooling). Cooling and exact accounts passed. Both keys missed the census and water majority tests. |
| **Local calibration** | [RM-6 PASS](#how-closely-does-the-model-describe-water). The fitted molecule met all five gates. Formation yield remains open. |
| **Local pre-run prediction** | [XB-16](#what-crossed-the-sides-of-the-square). Groups 1, 3 and 4 PASS. Group 2 FAIL under the strict reading. The later third-stroke derivation explains the miss. |
| **Local pre-run prediction** | [RM-7 FAIL](#how-were-the-two-cooling-tests-scored). The H₂ plateau passed. The forecast and majority checks failed. |
| **Local implementation and cost test** | [RM-8 PASS](#what-made-the-calculation-faster). 3.94× across implementations. Native control 1.44×. |
| **Local prediction on related histories** | [XB-17 PASS](#can-the-third-stroke-predict-the-first-impulse). All 48 first impulses matched. |
| **Local pre-run prediction** | [RM-9 FAIL](#does-the-starting-mixture-still-matter). Water counts remained separated by more than the allowed eight. |
| **Local calibration and prediction** | [RM-10 FAIL](#what-did-the-new-oxygen-terms-change). Isolated targets passed. Ignited count changes missed. |
| **Local fit and prediction** | [RM-11 FAIL](#what-kept-the-ho2-count-high). Both late counting targets missed. |
| **Local comparison of two starts** | [RM-12 FAIL](#did-staged-cooling-bring-the-boxes-together). Zero of three endpoint agreements and zero of three late agreements. |
| **Exploratory** | [RM-9 contact replay and H₂ + OH energy scan](#how-hard-is-it-to-move-one-hydrogen). No new O–H edge in the tracked contacts. |
| **Local calibration and paired prediction** | [RM-13 FAIL](#where-did-the-extra-water-come-from). All seven path heights passed. Two of the three gas predictions failed. |
| **Local comparison of cooling intervals** | [RM-14 FAIL](#when-does-a-breakup-count). The late count missed. Restricted lifetime and most common loss passed. |
| **Local comparison with evaluated rates** | [RM-15 PASS](#how-close-were-the-collision-rates) on 6/7 TRANSFER estimates at 1,500 K. Only 6/21 met the precision target. [RM-17 FAIL](#did-better-saddles-improve-the-rates) on 5/7 with six required. [Rate sources and limits](#which-reference-goes-with-each-reaction). |
| **Matched encounters and bath schedules** | [RM-16 FAIL](#did-the-original-molecules-return) on scored returns. [RM-18 PASS](#does-bulk-temperature-explain-the-difference) on capped persistence under matched bulk temperatures. |
| **Product split and water formation** | [RM-19 FAIL](#did-coupling-change-the-product-split) on the branching ratio. [RM-20 PASS](#how-often-did-oh-make-water) on the point criterion in YB. No pressure trend resolved. |
| **Independent launch replay** | [XD FAIL](#can-we-reconstruct-the-start) from the written distributions. [YC](#what-if-both-programs-start-together) matched status and product mask for all supplied starts. |
| **Scoring tests** | [YD](#what-did-up-and-uq-check) detected all four UP changes. [UR](#what-did-ur-and-us-find) reported seven separate survivors. |
| **Software regression** | [VD](#which-errors-do-the-new-tests-catch) added direct checks for ten UJ changes, including a previously skipped case. |
| **Software replay** | [TD](#checking-the-chemistry-follow-ups). Eleven comparison records matched. |
| **Independent implementation** | [SC PASS](../runs/2026-12-29_sc_clean_room.md). All six specified comparisons agreed. The empty-input probe was separate. |
| **Local electronic benchmark** | [QuantumH2 v0.1 offline PASS](#how-deep-is-the-hydrogen-well). Hardware unrun. |
| **Local circuit and noise forecast** | [QuantumH2 v0.2 offline PASS](#what-does-a-second-qubit-test). Hardware unrun. |
| **Local electronic benchmark and noise forecast** | [QuantumHeH v0.1 offline FAIL](#what-limited-the-helium-hydride-test). 0/512 jobs qualified. Hardware on hold and unrun. |
| **Local test of bias reduction** | [QuantumHeH v0.2 offline FAIL](#did-reducing-the-bias-help). 99/512 met both accuracy targets, 0/512 qualified. Hardware on hold and unrun. |
| **Software regression** | [GB PASS](../runs/2026-12-27_xb6_helper_move_REGISTRATION.md). XB-6 and EA shared routines without changing the four output streams. |
| **Independent implementation** | [CB PASS](../runs/2026-12-26_walk_light_cleanroom.md). The two programs agreed on 3,488 transitions plus 278 initial states. The [errata](contracts/ERRATA_RationalPhaseWalk_v0.3.md) remain proposals. |
| **Independent implementation** | [BB PASS](../runs/2026-12-26_walk_waves_cleanroom.md). Zero differences on 3,825 spatial walk states and fingerprints, including starts. |
| **Diagnostic on known signals and new sign controls** | [BC FAIL](../runs/2026-12-26_spectral_xb34.md). P1 separated both rhythms in 13/13. P2 failed for six nonuniform pairs on the same link. Both other comparisons passed 39/39. |
| **Derivation and replay** | [CE-1 PASS](../runs/2026-12-26_sign_symmetry.md). Exact mirror pairing and all 768 third-hop edge comparisons passed. The earlier same-link failure stands. |
| **Independent implementation** | [AB PASS](../runs/2026-12-26_rational_phase_walk_cleanroom.md). The uniform walk agreed on 65,080 paired states and fingerprints. Two checks on unreachable inputs differed. |
| **Local replay and sampling** | [AC-1 PASS](../runs/2026-12-26_rphase_ledger.md). Full replay checked 1,000 transitions. The timed sample would find one false published cell with probability 1/250. |
| **Independent implementation** | [ZB-1 PASS](../runs/2026-12-26_recoiling_walker_cleanroom.md). The two programs agreed on all 1,111 snapshots and fingerprints from 262 histories. |
| **Independent software replay** | [WC](../runs/2026-12-25_magnetized_differential.md) matched 9,757 magnetized states. [XE-1](../runs/2026-12-25_backreaction_ref.md) matched all 7,308 two-way states and 21,924 fingerprints. |
| **Automated Explorer checks** | [XC](../runs/2026-12-25_viewer_em.md) matched 1,296 fingerprints across 216 histories. The [workflow](../.github/workflows/tests.yml) checks the examples and runs the JavaScript tests. |
| **Offline reproduction** | [YE-1 PASS](../runs/2026-12-26_explorer_lesson9.md). Lesson 9 matched 73 field fingerprints including starts. |
| **Offline reproduction** | [ZE-1 PASS](../runs/2026-12-26_explorer_lesson10.md). The recoil lesson matched all 40 frames. The browser checked all 132 choices on that version of the quiz. Learning outcomes remain open. |
| **Reproduction and prediction** | [Lesson 11](../runs/2026-12-26_explorer_lesson11.md) matched 9,225 frames. **AE-1 FAIL** on the short period and the first speed sample at high density. At that release the browser checked 144 choices. |
| **Reproduction** | [BE-1 PASS](../runs/2026-12-26_explorer_lesson12.md). Four standing waves matched. The offline browser checked 35,072 plotted points and all 156 quiz choices then available. |
| **Reproduction** | [CE-2 PASS](../runs/2026-12-26_explorer_lesson13.md). Four driven histories, 12,384 raw field readings and 168 quiz choices checked. |
| **Offline reproduction** | [FD PASS](../runs/2026-12-27_explorer_fd.md). Lessons 14 and 15 showed mirrored waves and crossed fields. The browser exercised all 192 choices on tab 16. Learning remains open. |
| **Local rehearsals only** | The [first Fez simulation](../runs/2026-12-25_walk_gauge_hardware_REHEARSAL.md) passed. [CC](../runs/2026-12-26_gauge_walk_hw_REHEARSAL.md) matched all predictions including two flux failures on fake Torino. Both were simulations. |
| **Archived hardware claim** | [WE-AB-1 Fez](../runs/2026-12-27_WE-AB-1_ibm_fez.md). All three science rows passed. [ED](../runs/2026-12-27_ED_WEAB1_comparison.md) agreed on the same job. Provider origin unverified. |
| **Frozen hardware registration** | [WE-AB-2](../runs/2026-12-27_WE-AB-2_REGISTRATION.md) awaits its single Fez run. [Offline tests](../tests/test_weab2_live.py) cover the prior-intent refusal, submission format, seed and forecast counts. [FE local PASS](../runs/2026-12-27_FE_second_builder.md). The freeze incorporates the [readout rule](../runs/2026-12-27_WE-AB-2_ADDENDUM_barrier.md) that clarified the [draft](../runs/2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md). |
| **Separate one-qubit freeze** | [WE-AB-3 offline PASS](#which-way-did-the-phase-turn) in the signed phase test. YC independently reproduced the seeded results. Hardware HOLD, UNRUN. |
| **Local calculation** | [Drift and undriven v0.2 plasma](../runs/2026-12-25_em_cone.md) matched the full grid for every query tested. On the small torus the original timings showed a crossover. |
| **Local calculation** | The [one-way coupled cone](../runs/2026-12-25_coupled_cone.md) matched the full grid in 16,176 comparisons on random histories. Its first EM input saving at side 13 applies to a 4 × 4 query at delay four. |
| **Independent software replay** | After [two interpretation changes](../runs/2026-12-25_coupled_differential.md), a second implementation matched the original walk and plasma histories and all 1,024 random cases. |
| **EM ledger** | Both [undriven chains](../runs/2026-12-25_em_ledger.md) passed full replay. A spot check can miss an altered tile. Only drift and undriven v0.2 plasma entered these chains. |
| **Coupled ledger** | [YC-1 local PASS](../runs/2026-12-26_coupled_ledger.md). Final roots matched for 1,000 control steps, 6 charged packet steps, 1,000 sheet steps and 200 closed plasma steps. One sampled transition still requires the whole parent. |
| **Radiating walk ledger** | [HD replay PASS](../runs/2026-12-27_radiate_ledger.md). Each of two 32-step histories matched a direct calculation from the trusted start. |
| **Independent ledger comparison** | [IC FAIL](../runs/2026-12-27_radiate_ledger_cleanroom.md). The clarification preserves the historical roots. A separate diagnostic matched all 4,299 heights. |
| **Independent ledger comparison** | [JB PASS](../runs/2026-12-27_radiate_ledger_cleanroom2.md). A new implementation with the correction known matched all 4,299 heights. |
| **Two processes on one host** | [ID loopback PASS](../runs/2026-12-27_replica_runner.md). All 192 clean steps, four fault recoveries and ten transcript replays agreed. |
| **Sampled EM verification on one host** | [JC](../runs/2026-12-27_em_spot.md). Detection PASS in 12 of 12 bands. Registered cost FAIL with 30 of 32 verifier means below full replay. The [later CPU control](../runs/2026-12-27_em_spot.md#separate-matched-timing-control) passed separately. |
| **Local pre-run prediction** | [KC registered FAIL](../runs/2026-12-28_spot_crossover.md). Five ratios below half the forecast. The gains of 9.18× to 271.85× at 16 draws concern verifier time on one host. Acceptance covers only the sampled outputs given a valid parent. |
| **Local pre-run prediction** | [LC PASS](../runs/2026-12-28_sampled_challenge.md). No invalid steps entered the final history in 12,288 paired outcomes. Full replay remained mandatory. Combined CPU cost exceeded ordinary full verification at 16 draws. |
| **Local pre-run prediction** | [DataAvailability v0.1 registered FAIL](../runs/2026-12-28_data_availability.md). All 21 detection rows and eight of nine timing gates passed. Publication at side 1,024 took 711.5108 ms median CPU against 650 ms allowed. No public availability claim. |
| **Local paired timing** | [NC-A PASS](../runs/2026-12-28_publication.md#whole-calls-and-gates). The 1,024-side median of nine CPU ratios was 0.79949. The original [MC timing FAIL](../runs/2026-12-28_data_availability.md) stays closed. |
| **Local incentive model** | [NC-B PASS](../runs/2026-12-28_watcher_incentives.md). Both watchers enter at a pre-sample attack probability of 1/16 and abstain at 1/4,096. Real proof and replay checks covered side 64 separately. |
| **Local loss and recovery** | [OD PASS](../runs/2026-12-28_availability_square.md) for the coded square. [A false transition](../runs/2026-12-28_availability_square.md#reconstruction-and-controls) still required replay to reject it. |
| **Engineering check** | [HA](../runs/2026-12-27_lowmem_landau7_move.md) retained all 42 output streams. The [one-worker setting](EXPERIMENT_WORKERS.md) reduced peak memory on the three pooled runs. |
| **Local replay and sampling** | [ZC-1 PASS](../runs/2026-12-26_coupled_local_replay.md). Selected values agreed and all 13 detection rates met their limits. One fixed error escaped 962 of 1,024 checks. |
| **Demonstrated on quantum hardware** | A quantum walk passed its registered position-distribution tests on IBM Fez and IBM Kingston. A phase-sensitive test passed on Fez but failed on Kingston. |
| **Registered failure** | Predictions concerning the growth of viscosity with wavelength and the dependence of long-lived stress correlations on box size were not confirmed by their registered tests. These failures are part of the scientific record. |
| **Simulation only** | The proposed system for rewarding useful computation and penalizing dishonest results has been tested in simulations and between processes on one machine. Its economic results depend on assumed costs and rewards. |
| **Simulation only** | A quantum block now advances a small region according to publicly selected quantum probabilities and records whether the submitted measurement counts pass its checks. Chain 5 has been tested with synthetic counts and simulated random values, but its advance-registration and beacon-trust requirements remain open; no quantum-block chain has run on hardware. |
| **Ran, FAIL** | A registered experiment for charged quantum matter and its electric field, based on the Schwinger model, ran on IBM Kingston on 2026-12-23: 16 of 17 tests passed, registered FAIL. The retry on IBM Fez on 2026-12-24 also failed, 16 of 17, on a different test (distance at tick 6). [Schwinger v3](../runs/2026-12-25_schwinger_v3_REGISTRATION_DRAFT.md) remains a simulator-only draft after two outside reads and a wording revision. |
| **Open** | Large-scale GPU computation, a fully developed three-dimensional universe, realistic electromagnetic and gravitational dynamics, a network of independent participating machines, observer accounts and unresolved questions about fluid behavior. |

#### Section 2: Why a ledger at all?

* **Deployment status:** Deployment on independent machines is unverified (section 6.2).

#### Section 3: Space, time and accounts

#### Section 3.1: The lattice

* **Directional anisotropy factor:** On a square or cubic grid a signal travels faster along some directions than along others (by a factor of up to 1.7 either way, depending on which neighbours a rule may read).
* **Phase & appendix references:** The speed at which simulated waves actually move depends on their wavelength and direction, and has to be measured (Phases 1 and 4). Technical detail: appendix C.

#### Section 3.2: Cell accounts

* **Address formula:** `Address = hash("cell", x, y, z)`. Deterministic and keyless.
* **State fields:** Occupation numbers (0 or 1) per particle species per velocity channel, plus field values in fixed-point integers.

#### Section 3.3: Where do people's keys fit?

* **Home cell formula:** `home cell = hash(public key)` mapped onto the lattice.

#### Section 3.4: Time

* **Box mode block header:** In box mode, `block n = tick n`. A block records: parent hash, tick number, rule-set version, the state root after the tick, and the list of workers, commitments and audits.

#### Section 3.5: Box mode and cone mode

* **Scope.** The table describes the proposed ledger design in [Appendix C](#section-35-how-cone-claims-are-committed-and-audited). The [EM benchmark](../runs/2026-12-25_em_cone.md) and [coupled benchmark](../runs/2026-12-25_coupled_cone.md) used finite periodic grids and an existing checkpoint.

|  | **Box mode** | **Cone mode** |
| --- | --- | --- |
| Universe | Finite box (walls or wrap-around edges) | Unbounded lattice, defined everywhere by the seed |
| What is computed | Every cell, every tick | Only the light cone needed to answer a query "region R at tick t" |
| What a block is | One global tick | A batch of verified **claims**: (seed, rule set, region, tick, and a Merkle root for **every tick layer** of the cone, from genesis to tick t) |
| Used in | Phases 1 and 3 (simplest to audit) | Phase 2 onward (the "infinite cosmos") |

#### Section 4: Tokens: what matter is made of

#### Section 4.1: Level 1: lattice-gas tokens

The sound test labels the three directions q, r and q+r in the axial coordinates described in Section 4.1.1 below.

* **Historical variants & contract specification:**
* **HPP** uses a square lattice (Hardy et al. 1973).
* **FHP** uses a hexagonal lattice with six channels (Frisch et al. 1986).
* A hexagonal lattice is necessary but not sufficient: the contract must fix the variant (six moving channels, with or without a rest channel), every collision case, the wall rule, the random tie-breaking and the order of collide and stream, and fluid behaviour must be confirmed by measured transport coefficients, not by pretty vortices.
* The sound speed is $1/\sqrt{2}$ lattice units per tick for the six-channel model without rest particles in the low-speed, small-amplitude limit (Wolfram 1986, Eq. 2.6.6); with a rest channel it depends on density. It is a good check only once the variant, density and measurement protocol are fixed (roadmap Phase 1).


* **Measurement protocol & references:** Every line below is a prediction committed before its data; density 1/4; the full account with methods and references is in appendix A.
* **Run records for forced channel chain:** `runs/2026-12-12_forced_channel_chain.md`, `runs/2026-12-12_forced_chain_c_replication.md`.

| Question | Answer | Numbers | Status |
| --- | --- | --- | --- |
| Does sound travel at the predicted speed, the same in every direction? | Yes | 0.7078 ± 0.0013 cells per tick against 0.7071 predicted; directions differ by 0.25% | demonstrated |
| Is the gas as "sticky" (viscous) as the textbook calculation says? | Nearly: it is about 6% stickier, and the excess is real | 0.692 ± 0.011 in the first test, levelling off near 0.704 at long wavelength, against 0.665 from the textbook (Boltzmann) calculation; inside the contract's tolerance | demonstrated; pair memory accounts for about 97% of the 64-tick excess (registered, confirmed); the long-wave plateau remains open |
| Does stickiness depend on the direction of a wave relative to the grid, as we calculated? | Yes | +0.040 ± 0.005 measured, +0.0375 predicted | demonstrated |
| Does a second, different method of measuring stickiness agree? | Yes, after one failed batch that stays on record | flow down a channel against decaying waves: +0.008 ± 0.014; a wider channel first gave +0.017 ± 0.015 (registered failure), its registered re-run −0.001 ± 0.010 | demonstrated |
| Does stickiness keep growing with wavelength at the rate we predicted? | No | growth rate 0.0072 ± 0.0025 predicted, 0.0123 ± 0.0037 measured; doubling the wavelength once more changed the viscosity by only +0.0004 ± 0.0032 | registered failure |
| The grid keeps three extra totals that no real fluid has. Do they behave as we predicted? | Yes | all nine registered cases within 2%; they spread nine times faster across their axis than along it (9.05 predicted, 9.00 ± 0.14 measured) | demonstrated |
| Does the fluid keep a slow memory of past stress, as theory says it should? | Yes | 1.14 ± 0.24 of the predicted size in a 128 × 128 box | demonstrated |
| Does that memory depend on the size of the box as predicted? | No: between about half and two thirds of the predicted dependence | 0.71 ± 0.29 and 0.57 ± 0.38 of the prediction; 0.64 ± 0.27 and 0.51 ± 0.36 (together p = 0.003) with the prediction rebuilt from inputs measured in the simulation | registered failure |

* **Exact registered failure conclusion (verbatim):**
* *"The registered conclusion, in the wording fixed before the result: the discrepancy persists after replacing the Boltzmann two-point propagators with measured ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at these lags and box sizes."*
* *In plain terms:* the standard formula for this slow memory multiplies together the fading of pairs of slow motions; we replaced its theoretical ingredients by measured ones and it still predicts too much. The result does not say which part of the formula fails (correlations it neglects, the way it reduces stress to pairs of slow motions, higher-order terms, or corrections to its coupling strengths).
* *Limits:* two box comparisons that share the small box, intervals wide enough that 0.9 is only just excluded, one gas at one density, and the last test reused the stress data of the one before. No number was fitted to the data being predicted. Any viscosity quoted for this gas must state its wavelength and direction.


* **Forcing as a ledger rule (ruleset 3):**
* A constant body force is applied after streaming by a random draw that anyone can recompute from the seed, the tick and the cell; its direction and threshold are bound into the genesis commitment and repeated in every header with the cumulative firings and impulse.
* The validator recomputes every firing and checks `momentum + obstacle impulse − force impulse = constant` in every block.
* Four 5,136-block channel chains were built, replayed by the reference validator, and rebuilt independently by the C and Go programs to identical tip hashes; forged forcing fields were rejected at the forged block.


* **Flow past a disc:**
* About 351,000 particles stream past a disc for 3,000 ticks with particle count fixed and fluid momentum plus the impulse given to the disc constant in every tick.
* The flow is laminar (Reynolds number about 5); a vortex street needs a disc about 9 times wider, a GPU job.


* **3D tracks & references:**
* **FCHC:** projection of a 4D lattice with 24 velocities (exact-conservation teaching baseline).
* **Lattice Boltzmann method:** The D3Q19 velocity set supports a multiple-relaxation-time model (d’Humières et al. 2002). **[Open question 3]**



#### Section 4.1.1: One tick, worked example 

* **Addresses & display coordinates:** Each cell has integer axial coordinates `(q, r)` (two integer grid axes tilted at 60° to match a hexagonal tiling); its position on screen is `(q + r/2, √3 r/2)`, used only for display. The six neighbours are at offsets `(1, 0)`, `(0, 1)`, `(−1, 1)`, `(−1, 0)`, `(0, −1)`, `(1, −1)`, in that fixed channel order, so channel `i + 3 (mod 6)` is the opposite of channel `i`. The ledger address is `hash(version, q, r, layer)` with a fixed integer encoding; the GPU stores cells in a plain array, and the hash is only an identifier. 3D gets its own scheme rather than a `z = 0` tacked onto this one.
* **Integer momentum basis vectors:** The six FHP velocities point at 60° steps (Frisch et al. 1986), so their x and y components involve $\sqrt{3}$ and cannot be stored exactly as integers. Writing every vector in the lattice's own basis `e1 = (1, 0)` and `e2 = (1/2, √3/2)` makes the six velocities `e1`, `e2`, `e2 − e1`, `−e1`, `−e2`, and `e1 − e2`, which in `(e1, e2)` coordinates are the integer pairs `(1, 0)`, `(0, 1)`, `(−1, 1)`, `(−1, 0)`, `(0, −1)`, `(1, −1)`.
* **Exact collision tuples:**
* Head-on pair `(1, 0) + (−1, 0)` has momentum `(0, 0)` and rotates to `(0, 1) + (0, −1)` or `(−1, 1) + (1, −1)` with momentum `(0, 0)` in both cases (Frisch et al. 1986). Our rule chooses the rotation using `hash(seed, tick, cell)`. Re-run with the lattice rotated by 60° to check that no direction is favoured.
* Symmetric triple `(1, 0) + (−1, 1) + (0, −1) = (0, 0)` rotates to `(0, 1) + (−1, 0) + (1, −1) = (0, 0)` (Frisch et al. 1986).


* **Ledger receipt example:**
* `"cell A at tick t held channels {0, 3}; collision rule FHP-I v1, random bit from hash(seed, t, A) = 1, gives channels {1, 4}; streaming sends channel 1 to neighbour A + e2 and channel 4 to A − e2; cell A at tick t + 1 holds whatever its six neighbours streamed into it."`
* Spot audit reference: section 6.2.



#### Section 4.2. Fields, light and the remaining 3D models

* See [Appendix C](#replaying-the-em-checks) for replay commands and [Section 10](#10-what-is-still-open) for open questions.
* **Energy flows.** The v0.1 drift rule derives heat from the work of the current. The [v0.2 fluid](contracts/CONTRACT_LatticeEM_v0.2.md) carries kinetic energy on links. Neither of the two slab measurements establishes a general energy bound. In the [v0.3 driven example](../runs/2026-12-25_light_in_plasma.md#exact-checks-and-energy), account for work supplied by the source. In [combined test 2](../runs/2026-12-25_coupled_block.md) the plasma energy excludes the walker. In [v0.4](../runs/2026-12-25_magnetized_plasma.md) the magnetic terms cancel in the work at each pair of links.
* **Further work checks.** [Mobile ions](../runs/2026-12-25_two_species.md) can exhaust their supply at a cell. The resulting work enters the balance with its sign. In [combined test 3](../runs/2026-12-25_walk_backreaction.md), the walk supplies work to a classical field. In [XA-1](#checking-the-reversal), two signed walk entries and a correction for actual electron transfers balance the field and carrier energy. In v0.3 the fixed support takes the remaining impulse. In [YA-1](../runs/2026-12-26_recoiling_walker.md#where-the-momentum-went) the tag and grains take it locally. The change in each body’s kinetic energy is paid from its internal energy and any local work credit.
* **A separate uniform-field test.** [XB-3](../runs/2026-12-26_walk_plasma3.md#why-the-controls-matter) checks signed field work and an oscillation sustained by feedback. Its [rule](contracts/CONTRACT_RationalPhaseWalk_v0.1.md#4-checks-and-scope-of-conservation) leaves mechanical recoil open.
* **Standing waves.** [XB-4](../runs/2026-12-26_walk_plasma4.md) predicts different periods for different stripe spacings. [BC](../runs/2026-12-26_spectral_xb34.md) separated two rhythms but failed its strict same-link comparison. [CE-1](#checking-the-mirror-links) shows why the reflected comparison holds.
* **Transverse waves.** [XB-5](../runs/2026-12-26_walk_light5.md) measures decay below cutoff and phase advance above it for one diagonal. Its balance includes signed work from the external source. [XB-6](#checking-the-turned-waves) adds other directions for standing waves and a diagonal speed measurement. [CB](#can-a-second-program-reproduce-the-light) checks the v0.3 rule on the XB-5 histories and seeded inputs.
* **Direction and growth.** [DB](#the-mirror-calculation) derives the mirror split. [EA](#checking-growth-on-the-grid) separates integer growth from errors in the smooth map.
* **Turning and drift.** [XB-7](#why-did-the-walker-miss-the-turn) distinguishes a periodic signal from a returning centre. [XB-8](#measuring-the-drift) measures a moving centre under imposed fields. [FB](#what-did-the-second-walker-check) reproduced the integer steps. [XB-8b](#how-fast-did-the-drift-error-fall) failed the proposed convergence test. [XB-8c](#could-we-predict-which-way-the-packet-would-go) predicted the signed errors for nine particular windows.
* **Radiation and feedback.** In [XB-9](#who-supplied-the-energy) the field changed the motion, but the predicted energy loss failed at both settings. The support account supplied energy. [XB-9b](#what-if-we-change-only-the-starting-signs) rules out inferring the sign of the change in K from the wave alone. [XB-9c](#how-much-energy-crossed-the-squares) measured flow around two complete boundaries with the path held fixed. The [global projection](#why-did-the-work-limit-fail) explains the work failure. [XB-9d](#what-if-we-stop-the-current) stopped at a guard violation. [HD](#how-do-we-check-a-radiating-walk) checked full replay with feedback. The [independent replay](#why-did-the-independent-ledger-disagree) exposed the missing definition of the total account.
* **Energy between detectors.** [XB-9e](#why-did-more-energy-cross-the-outer-square) found a drop in stored energy even with zero local work. [XB-9f](#how-far-did-the-pulse-carry-energy) followed a tapered pulse across three larger squares. [XB-9g](../runs/2026-12-28_walk_radiate9g.md) predicted power by frequency and direction with an imposed drive.
* **Paying for the wave.** [XB-12](#can-the-walker-pay-for-the-wave) ruled out funding the field from the returning walker and sampled phase links alone. The unsupported walker never started. The [dipole](#can-a-moving-dipole-pay) lost energy but missed the predicted rate at one setting. [NB](../runs/2026-12-28_nb_recoil.md) confirmed the earlier results. [XB-13](../runs/2026-12-28_massive_walker.md) passed at both settings with a different, confined source. [XB-14](../runs/2026-12-28_near_far.md) measured energy crossing larger squares. It failed because the smaller charge never changed its turn. [XB-15](../runs/2026-12-28_free_recoil.md) let the centre move and resolved both turns. Its momentum check includes the field near the source. [XB-16](#what-crossed-the-sides-of-the-square) balanced all four boundaries. The first impulse missed the strict equality test despite correct arrival times and sizes. [XB-17](#can-the-third-stroke-predict-the-first-impulse) predicted the exact first impulses from the moving third current.
* **Plasma layers.** [XB-10](#what-happens-when-the-wave-reaches-plasma) measured reflection and transmission for a guided source. [KD](#could-another-program-reproduce-the-guided-walk) reproduced the integer histories. [XB-10b](#what-supplied-the-heat) added a heat account under a different rule. The support supplied the energy. [LB](../runs/2026-12-28_grover_slab_cleanroom.md) matched the evolving state. [XB-11](../runs/2026-12-28_walker_magnetized_plasma.md) passed the steady reflection checks in magnetized plasma and failed the short echo. [MB](../runs/2026-12-28_walker_magnetized_plasma_cleanroom.md) reproduced the motion. [XB-11b](../runs/2026-12-28_stable_echo.md) passed the new echo test with measured currents.
* **Checking a history.** [JB](#could-another-program-use-the-corrected-instructions) reproduced the corrected ledger on short histories. [JC](#what-can-a-sample-of-field-cells-tell-us) checked selected outputs of a different field rule. An error outside the sample could escape. [KC](#when-was-checking-16-cells-ten-times-as-fast) measured how much verifier time that narrower check saved and where its timing forecast failed. In [LC](../runs/2026-12-28_sampled_challenge.md) a sample could only put a step in the queue. Full replay determined acceptance. [MC](../runs/2026-12-28_data_availability.md) required a verified copy before queueing and missed one publication time limit. [NC-A](../runs/2026-12-28_publication.md) compared ways to make the copies. [NC-B](../runs/2026-12-28_watcher_incentives.md) found participation depends on the expected frequency of attacks. [OD](../runs/2026-12-28_availability_square.md#reconstruction-and-controls) showed how to rebuild a record. Full replay still decides whether the update was correct.

| Topic | The plan | What we know so far |
| --- | --- | --- |
| Light, Track A (the faithful one) | The standard grid method for light waves (Yee 1966), implemented with integer arithmetic and checked by replay | The [2D pilot](#contract-3-lattice-electromagnetism) measured drift at two amplitudes. A general bound remains open. One 1D experiment found that an apparent energy drift of 14% to 46% per 10,000 ticks came from a biased rounding rule (halves always rounded up). With unbiased rounding the energy stayed within about 0.1% over 100,000 ticks. That earlier result applies only to its 1D pulse |
| Light, Track B (an exact baseline) | A simpler rule that only moves whole numbers between cells and swaps them | It conserves energy exactly, forever, but a pulse never spreads or interferes. It is a test bed for the ledger, not a model of light and not a fallback for Track A |
| Gravity (a toy, 3D only) | A field that spreads at a finite speed and reproduces Newton's law for slow bodies in weak fields | It is not general relativity: it gets the bending of light and several other effects wrong, and every demo will show one known failure next to its results |

#### Section 4.3: Level 3: quantum tokens

* **Bell's theorem assumptions:** Local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes (Myrvold et al. 2024).
* **Quantum walk circuit specs & TVD values:**
* All five circuits passed on each device (IBM Fez and IBM Kingston), using 3 to 4 qubits with up to 123 two-qubit gates.
* On Fez, measured total variation distance from the quantum prediction ranged from `0.029` to `0.113`. On Kingston, it ranged from `0.071` to `0.149`.
* These tests do not prove quantum coherence stayed intact, because a chip could match those odds even after losing relative phases.


* **Phase-sensitive test rules & outcomes:**
* Needed interference contrast above one-half (`0.5`) and a close enough match to the full predicted odds using predetermined resampling bounds at steps 2, 3, and 4. Later steps (including step 5, where both chips missed the closeness test) were measured and shared, but did not count toward the official pass/fail call.
* Failing does not prove the chip's true odds went past the limit; it only means the preset passing rule was not met.
* These runs do not prove quantum computational advantage, rebuild the full quantum state, or pass a device-independent Bell test.


* **Phase-sensitive measurement tables:**

| Device | Tick | Lower contrast bound | Upper distance bound | Distance limit | Circuit result |
| --- | --- | --- | --- | --- | --- |
| Fez | 2 | 0.826 | 0.061 | 0.125 | PASS |
| Fez | 3 | 0.863 | 0.057 | 0.125 | PASS |
| Fez | 4 | 0.643 | 0.086 | 0.107 | PASS |

Source for all Fez measurements and limits: `runs/2026-12-14_walk_momentum_v2_ibm_fez.md`.

| Device | Tick | Lower contrast bound | Upper distance bound | Distance limit | Circuit result |
| --- | --- | --- | --- | --- | --- |
| Kingston | 2 | 0.773 | 0.139 | 0.125 | FAIL |
| Kingston | 3 | 1.021 | 0.123 | 0.125 | PASS |
| Kingston | 4 | 0.763 | 0.097 | 0.107 | PASS |

Source for all Kingston measurements and limits: `runs/2026-12-13_walk_momentum_ibm_kingston.md`.

* **Schwinger model specs:**
* Sets 17 checks on a 4-site system, including results filtered to the charge-neutral sector.
* All four [calibration models](../runs/2026-12-24_schwinger_noise_v1_RESULT.md) passed. The separate 0.008 two-qubit error setting failed. The real quantum-chip test ran on IBM Kingston on 2026-12-23 (about 80 seconds) and missed by one check: 16 of 17 passed, registered FAIL. The retry on IBM Fez on 2026-12-24 also failed, 16 of 17, on a different check.


* **Quantum block software demo & selection rule history:**
* A software demo moved 6 blocks forward using fake (synthetic) histograms. It also showed that changing an accepted histogram can pick a different next state, and missing an accepted measurement prevents the validator from advancing.
* **Rule 1:** Allowed the supplier of the measurements to force any outcome (steering). Rejected.
* **Rule 2:** Locks in the measurements first, then uses an uncontrolled public random number to pick. A supplier can still boost a favored outcome by up to 10 percentage points (measured jump of `0.0999`, for example from `0.2217` to about `0.3216`), equaling the acceptance tolerance of `0.10`, which cannot drop lower without tightening past the noise of real devices.
* **Rule 3 (written and tested on 2026-12-15):** Requires the measurement only to prove that the machine behaves as quantum physics says; the pick itself comes from the public random number and the exact quantum odds. Tilting the reported histogram adds zero boost, at the cost of honesty about what we claim: the measurement now licenses the step rather than choosing it.
* **Abort-and-retry measurements:** Found on the same day under rule 2. With 10 retries, the chance of a favored outcome rises from `0.2225` to `0.9385` (measured across 2,000 runs from the vacuum state; the analytic formula $1 - (1 - p)^{r+1}$ gives `0.9372`). Rule 3 in that same chain had this flaw too because retries act on the gate, leaving only FAIL logs.
* **Chain 3 test specs:** Grok wrote and Claude ran chain 3 on 2026-12-15 (Chris may override). Withdrawing and retrying now gains nothing (measured gain within sampling noise of zero over 500 trials; 67 tests and 24 planted faults, all caught). A producer can still stall by never closing a commit, which is a visible fault, not a steering fault.
* **Backdating hole specs:** Chain 3 checks do not prove *when* a commit was published; the outside timestamp witness's statement is not part of the bytes a verifier checks. Tested through chain code, the chance of a chosen outcome rises from `0.25` to `0.66` with `4` candidates and `0.99` with `16`, and the steered block is still counted as verified.
* **Next integration experiment & Go verifier:** Specified but not frozen (`quantum-block-schwinger-four-site-v1`): waits on a selection rule that cannot be steered, an auditor that compares the executed circuit with a file fixed in advance, and those frozen circuit files. An independent verifier in Go (written from the Python source and the golden file alone) already reproduces every block hash of the software demonstration.


* **File paths & run records:**
* Quantum walk hardware & replication runs: `runs/2026-12-13_walk_replication_ibm_kingston.md`, `runs/2026-12-12_walk_hardware_ibm_fez.md`.
* Phase-sensitive test plans & runs: `runs/2026-12-13_walk_momentum_plan.md`, `runs/2026-12-14_walk_momentum_v2_ibm_fez.md`, `runs/2026-12-13_walk_momentum_ibm_kingston.md`.
* Schwinger model & quantum-block references: earlier hardware studies (Martinez et al. 2016, Farrell et al. 2024a, 2024b) and our [Kingston run note](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) (Ledger Universe 2026b) and the [Fez retry](../runs/2026-12-24_schwinger_v2_ibm_fez.md). Project records include `docs/WHITEPAPER.md`, `docs/ROADMAP.md`, `docs/ROADMAP_EVIDENCE.md`, `runs/2026-12-14_quantum_block_and_checkpoints.md`.
* Selection rules, abort-retry, chain 3, and backdating tests: [`archived: src/simtheory/quantum/qblock_select3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_select3.py), [`archived: src/simtheory/quantum/qblock_chain3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/src/simtheory/quantum/qblock_chain3.py), [`archived: experiments/qblock_steering_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_steering_v3.py), [`archived: experiments/qblock_abort_retry.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_abort_retry.py), [`archived: experiments/qblock_abort_retry_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_abort_retry_v3.py), [`archived: experiments/qblock_backdate_v3.py`](https://github.com/ChapmIndustries/simulation-theory/blob/4df834e3325c83b444f16a06d3c370119848b2b9/experiments/qblock_backdate_v3.py), `runs/2026-12-15_qblock_abort_retry.json`, `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`, `runs/2026-12-15_qblock_chain3_backdate.md`.
* Next integration registration: `quantum-block-schwinger-four-site-v1`.



#### Section 4.3.1: What is a quantum block?

* All details are present in the main text; no additional unplaced figures or file paths.

#### Section 4.4: Fungible and non-fungible matter

* All details are present in the main text; no additional unplaced figures or file paths.

---

#### How many hydrogen molecules should form?

[ReactiveMD v0.1](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md) in [PR 129](https://github.com/ChapmIndustries/simulation-theory/pull/129) is a separate classical model. Each atom keeps its element, position and momentum as integers. The rule updates momentum with equal and opposite pushes, then moves the atoms. Undo the move first and the push second to recover the earlier state. The [interaction](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md?plain=1#L51-L85) weakens a pair’s attraction when other partners compete for a bond. An impulse depends on atoms up to three interaction ranges away, at most [6 Å](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md?plain=1#L122-L128). The reference examines all pairs and discards contributions beyond the cutoffs. The dependency fits within a cell and its 26 neighbours for cells at least 6 Å wide. That bound applies to computing the kick. [OB’s errata](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) distinguish the separate problem of moving fast atoms between cells.

[RM-1](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L23-L52) put 128 hydrogen atoms in a periodic cube 30 Å across. One ångström (Å) is one ten-billionth of a metre. Each start used two seeds, 800,000 ticks per seed and a target total energy of 40 electronvolts (eV). The [runner](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/experiments/reactive_md_hydrogen.py) checks element counts and momentum every tick. It samples energy and the bond census every 100 ticks. The census counts a link when its bond order exceeds one half and the distance is less than 1.10 Å. The late averages use the second half of each run.

**[RM-1 FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51).** The opening summary names two misses. The detailed record below includes the third, G5.

| Test | Decision | [Measurement and limit](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L30-L51) |
| --- | --- | --- |
| G1 · Exact quantities | **PASS** | Element counts and total momentum stayed constant every tick. |
| G2 · Energy span | **FAIL** | With separate atoms and seed 1, the largest minus smallest sampled kinetic plus potential energy was 0.526 eV. Every run had to stay within 0.500 eV. Reversible updates alone do not ensure this. |
| G3 · Agreement of starts | **PASS** | The mean counts were 28.77 ± 0.28 starting apart and 28.68 ± 0.28 starting paired. The 0.09 difference met the [limit](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L35-L46) of three combined standard errors or 1.5 molecules, whichever was larger. |
| G4 · Agreement with the ideal mixture | **FAIL** | Individual late means were 28.27 to 29.08 against 32.72 predicted. Each shortfall exceeded 10%. Temperatures were within 1.4% against 3% allowed. Both parts had to pass. |
| G5 · Larger groups | **FAIL** | 6.6% of samples had a cluster larger than H₂. Even the amended limit was 1%. |

[Amendment 1](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L54-L66) followed launch and, according to the author, preceded any reading of output. The original limit was zero. During an exchange, one atom can briefly appear bonded to both the departing partner and the arriving one. The [reported maximum of nine](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L43-L51) counts atoms across groups. It does not establish a nine-atom molecule. The frequency alone settles G5. The run note records no separate replay to resolve the maximum single cluster size.

**[RM-1b FAIL](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L53-L65).** After seeing RM-1, the team [registered a dilution test](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L67-L90) before collecting its new data. The 30 Å comparison uses all four original runs. The 38 and 48 Å boxes each use two starts from molecules. G1 passed. The three predictions failed. The [plan](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen_REGISTRATION.md?plain=1#L83-L90) quotes a 12.3% starting shortfall. The [results table](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L53-L65) gives 12.2%. Either value leads to the same H1 decision.

| Test | [Reported result](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L53-L65) |
| --- | --- |
| H1 · Shrinking shortfall | **FAIL.** It rose from 12.2% at 30 Å to 13.8% at 38 Å, then fell to 7.9% at 48 Å. |
| H2 · Largest box | **FAIL.** The remaining 7.9% exceeded 5%. |
| H3 · Temperature | **FAIL.** Seed 1 at 38 Å was 3.6% low against 3% allowed. The other three passed. |

The [later analysis](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L69-L87) found that accounting for the finite number of atoms moved the first prediction only from 32.72 to 32.66. The dilution trend by itself did not identify a cause. [RM-2](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget) later varied the energy outside the bond window directly.

**[Water demonstration](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/runs/2026-12-28_reactive_md_hydrogen.md?plain=1#L89-L106), exploratory.** With 64 hydrogen and 32 oxygen atoms, the closed box grew hot and held little water. With cooling towards 3,000 K, the two runs reported 19–20 water groups out of a possible 32. The [v0.1 model lacks an angle term](https://github.com/ChapmIndustries/simulation-theory/blob/2864ae48a46026c9decdc298adcf6996fdba89e1/docs/contracts/CONTRACT_ReactiveMD_v0.1.md?plain=1#L140-L150) and favours straight H–O–H. The [independent comparison](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) found a timing mismatch between the graph and the snapshot in the demonstration. The short comparison used a synchronized observer and did not repeat the cooling run.

#### What did RM-2 measure?

[ReactiveMD v0.2](contracts/CONTRACT_ReactiveMD_v0.2.md) uses a separate rule. Nearby oxygen changes the interaction between hydrogen atoms. An oxygen-centred angle term favours a bent molecule. To find a kick, the rule samples its integer potential on either side of the current displacement and updates the two atoms with opposite impulses. [Local force and transport rules](contracts/CONTRACT_ReactiveMD_v0.2.md#locality-and-cost) use the atom’s cell and its neighbours. Global sums and vibration fits check the result after the fact.

**[G1 and G2 passed](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures).** Starting from two shapes, the search found a bent local minimum near 104.5°, with each O–H distance 0.969660 Å. It lay 1.227817 eV below the straight configuration at that distance. The search establishes a local minimum only. The angle centre and bend stiffness came from the targets. The stretches share the O–H input. The frequency check uses the curvature of the potential at equilibrium to predict classical small oscillations.

| [Mode, in inverse centimetres](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures) | Target | From curvature | Relative error | Peak in motion, diagnostic |
| --- | ---: | ---: | ---: | ---: |
| [Bend](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures) | 1,595 | 1,589.293 | −0.358% | 1,587.054 |
| [Symmetric stretch](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures) | 3,657 | 3,711.439 | +1.489% | 3,711.658 |
| [Antisymmetric stretch](../runs/2026-12-28_reactive_md_rm2.md#what-water-measures) | 3,756 | 3,765.523 | +0.254% | 3,762.854 |

**[G3 failed](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions).** The registered energy combines the potential with a kinetic term using momenta on opposite sides of a kick. Its span is the largest value minus the smallest. The shift compares the means over the [last and first 8,192 samples](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay). Both trajectories had to meet both limits.

| [Trajectory](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions) | Span / limit (eV) | Absolute shift / limit (eV) | Verdict |
| --- | ---: | ---: | --- |
| [Water](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions) | 1.12610 × 10⁻⁸ / 10⁻⁵ | 9.30062 × 10⁻¹⁰ / 10⁻⁶ | PASS |
| [Hot hydrogen](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay) | 5.18451 / 0.10 | 1.46162 / 0.010 | FAIL |

**[G4 passed](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions).** Element identities and total momentum stayed exact. Undoing the first 256 steps of each run recovered its initial state. The bounds on each change in energy held. A valid upper bound can still be large. The raw trajectories are observations, with no authority to commit a block outside the permitted energy band.

The [later replay](../runs/2026-12-28_reactive_md_rm2.md#energy-failure-and-prospective-replay) found that from tick 18,530 to 18,531 two atoms closed from 0.147593 to 0.082539 Å. This single encounter accounted for the entire measured span. Starting at the same synchronized position and momentum, dividing that interval into 16 steps reduced the ordinary kinetic-plus-potential energy error from 5.392789 to 0.013309 eV. That diagnostic uses a different kinetic term. The hot start also had a much higher energy per atom than the earlier hydrogen runs. The replay implicates time resolution in this encounter. [RM-3](#how-small-a-step-did-hydrogen-need) then tested the step size over longer runs. The older, slower wander remains open.

#### What changes when the shell is counted?

Count a dimer only when a connected group contains exactly two hydrogen atoms. The [ideal bound-pair integral](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) stops at 1.10 Å. Direct attraction extends through a shell from 1.10 Å up to, but excluding, 1.70 Å. Attraction there lowers the potential energy even though the count has already stopped. At fixed total energy, omitting it makes the ideal model assign too much binding to the counted dimers.

The [equilibrium diagnostic](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) sampled positions with the integer potential and a classical distribution of momenta at fixed total energy. There were no kicks. The older law gave 28.6868 dimers on average in the 30 Å box, close to the [earlier time averages](../runs/2026-12-28_reactive_md_hydrogen.md). That makes integration error alone an unlikely explanation of the shortfall.

| [Sampling arm](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) | Mean H₂ count ± standard error | Ideal reference |
| --- | ---: | ---: |
| [30 Å, full law](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) | 28.5489 ± 0.0458 | 32.71693 |
| [30 Å, direct shell energy removed](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget) | 32.5281 ± 0.0288 | 32.71693 |
| [256 Å, full law](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) | 11.5192 ± 0.0186 | 11.94267 |

[Holding the effect on neighbouring bonds fixed](../runs/2026-12-28_reactive_md_rm2.md#signed-energy-budget), removing direct shell energy added 3.9791 ± 0.0541 dimers. That recovers 95.47% of the dense shortfall. Simply counting short edges would recover [about 0.153 of the 4.168 missing dimers](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy). Removing the effect on neighbouring bonds alone made the gap worse, though those chains mixed poorly. These comparisons change the sampled energy for diagnosis. A predictive law must include interactions among unbound atoms in the energy balance and chemical activities without subtracting the measured answer.

**[G5 passed](../runs/2026-12-28_reactive_md_rm2.md#frozen-decisions).** The dilute count was 3.546% below ideal against a 5% limit. Temperature, precision and agreement across starting conditions also passed. The remaining [0.4234-dimer gap](../runs/2026-12-28_reactive_md_rm2.md#hydrogen-at-fixed-total-energy) was about 23 standard errors. Passing a tolerance still leaves a measurable discrepancy. This test neither measures the time to equilibrium nor revises the earlier dilution failure.

#### Why did the independent history differ?

**[ReactiveMD v0.1 clean-room comparison FAIL](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results).** The Morse potential describes how pair energy varies with distance. The independent program used the widths printed in the contract. Production derived them from frequencies and conversion constants. Small differences changed the integer kicks. In the water start, momentum first differed at tick 89 and position at tick 105.

| [Comparison across 97 starts, including the return paths](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) | Result |
| --- | --- |
| [Force tables](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) | 39,303 of 62,268 cells differed. |
| [States and fingerprints](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) | 24,559 of 24,929 paired observations differed. These include dependent observations on the way back. |
| [Invariants and observers](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) | Each engine undid its own path exactly and preserved momentum and species. Bond graphs and molecule counts agreed using the same observation rule. |
| [Diagnostic after the freeze](../runs/2026-12-28_reactive_md_cleanroom.md#numerical-results) | Substituting only the derived widths removed all observed differences. This identifies the cause on these starts. The registered zero-difference prediction still failed. |

The [comparison protocol](../runs/2026-12-28_reactive_md_cleanroom.md#provenance-and-scoring) added the repository’s bond definition after freezing the independent dynamics. Matching the counts under that shared definition cannot show that the written contract alone specified the observer. The test compared trajectories. Energy-band admission was outside that comparison.

The [contract errata](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) call for authoritative widths and conversion constants, a private decimal context, explicit derivative clamps, sign and rounding rules, and a precise state and byte layout. They also require a common sample time for positions, bonds and energy, a definition of the permitted energy band and a rule for migration between cells.

Separate [boundary probes](../runs/2026-12-28_reactive_md_cleanroom.md#errata-and-proposed-wording) found that squaring a large distance could wrap to zero and create a force between distant atoms. Undoing the initial tick could produce a negative tick. [PA](contracts/CONTRACT_ReactiveMD_v0.1.1.md) supplies the corrected rule. The original record retains its verdict.

#### What did the guards change?

**[PA · ReactiveMD v0.1.1 guards PASS](contracts/CONTRACT_ReactiveMD_v0.1.1.md).** The erratum addresses all 13 items in the earlier comparison. It gives exact strings for the three widths and fixes the decimal arithmetic used to build the integer tables. The [locally planned repeat](../runs/2026-12-28_reactive_md_pa_REGISTRATION.md) used a private copy of the reference with those strings. The [test](../tests/test_reactive_md_guards.py) compares 62,268 table entries and 24,929 observations across 96 seeded starts and one water start. Each path contributes the starting state, 128 forward steps and 128 steps back. This repeat on known cases leaves the original OB failure intact.

The [distance guard](contracts/CONTRACT_ReactiveMD_v0.1.1.md#10-overflow-and-atomicity) removes remote pairs before squaring. The code checks proposed arithmetic and both clock limits before altering the input. For a block it checks each pre-drift energy against an exact reference and tolerance. A rejected block leaves the starting state intact. The [migration rule](contracts/CONTRACT_ReactiveMD_v0.1.1.md#12-locality-and-migration) passes long moves between neighbouring cells without adding forces along the way.

Legal in-range impulses and state encoding retain `0x434D0001`. The [admission decision](contracts/CONTRACT_ReactiveMD_v0.1.1.md#11-exact-audit) can still change for an unsafe input or at the edge of a tolerance. To reproduce it, save the revision, reference energy, band, start tick and length. A root identifies the state alone.

#### How small a step did hydrogen need?

**[PB · RM-3 local research PASS](../runs/2026-12-28_reactive_md_rm3.md).** The [diagnostic](../runs/2026-12-28_rm3_diagnostic_plan.md) revisited a known failure. RM-2 measured kinetic energy using the product of the momenta on either side of the kick. From tick 18,530 to 18,531 the closest pair gained 5.193758 eV by this measure of total energy. The rest of the gas lost 0.009246 eV. The resulting 5.184512 eV jump explains the old span. The separate calculation with synchronized momenta gave 5.392789 eV for one step and 0.023674 eV with twelve. The two calculations use different definitions of kinetic energy. The rapid drop in error as the interval shrinks points to a collision too steep to follow in one step.

**The [main test](../runs/2026-12-28_reactive_md_rm3_REGISTRATION.md) used equal physical durations.** Each run spanned 65,536 original ticks. [ReactiveMD v0.3](contracts/CONTRACT_ReactiveMD_v0.3.md) keeps the v0.2 forces and stores the clock and rescaled momentum in research domain `0x434D0003`. The three hot runs assigned the same initial velocities to different atoms. The short-window error fell at each refinement, with a median order of 1.918 for hydrogen and 1.831 for water, within the planned 1.5–2.5. The longer runs had separate limits.

| [Hot start](../runs/2026-12-28_reactive_md_rm3.md#equal-time-trajectories) | Span with 4 steps (eV) | Span with 8 steps (eV) | Mean shift with 8 steps (eV) |
| --- | ---: | ---: | ---: |
| H0 | 0.184728 | 0.056009 | −0.008401 |
| H5 | 0.299952 | 0.026633 | −0.003711 |
| H11 | 0.193367 | 0.077465 | +0.004874 |

The hot limits were 0.10 eV for span and 0.010 eV for the absolute shift in mean energy from the first eighth of a run to the last. Four steps missed the span limit every time. Eight met both limits every time. The prepared water passed at one, two and four steps against 10⁻⁵ and 10⁻⁶ eV. The local plan scored the finest level for each material. The identity, reversal and starting-state checks also passed. Three related hot starts cannot establish a universally safe step. Raw research trajectories do not authorize block admission. **RM-1, RM-1b and RM-2 remain FAIL.**

**Could the same model predict the pair count?** A [separate equilibrium calculation](../runs/2026-12-28_reactive_md_rm3.md#does-shell-consistent-counting-close-the-deficit) kept 128 hydrogen atoms at 40 eV and zero total momentum. It inserted a tagged atom into sampled groups of 127. Only an isolated bonded pair counted as a dimer. Nearby unbound atoms still contributed to the energy. A separate 128-atom sampler counted pairs directly.

| Box side (Å) | Predicted H₂ ± standard error | Direct count ± standard error | Count divided by prediction, minus one |
| ---: | ---: | ---: | ---: |
| 30 | 28.675 ± 0.089 | 28.563 ± 0.071 | −0.391% |
| 38 | 26.087 ± 0.081 | 26.067 ± 0.042 | −0.080% |
| 48 | 23.637 ± 0.114 | 23.755 ± 0.041 | +0.496% |
| 80 | 19.070 ± 0.112 | 19.115 ± 0.021 | +0.236% |

Every difference fell within 3.5 combined standard errors. The observed maximum of 0.496% uses the unrounded means. The calculations used disjoint random streams and shared the energy and neighbour code. The [precision and split checks](../runs/2026-12-28_reactive_md_rm3.md#mixing-and-precision) passed. These calculations agree on the model’s equilibrium. Neither measures how long a moving gas needs to reach it.

#### How can a checker accept eight steps together?

**[QA · RM-4 local PASS](../runs/2026-12-29_reactive_md_rm4.md#fixed-gates-and-results).** The proposed [ReactiveMD v0.4 rule](contracts/CONTRACT_ReactiveMD_v0.4.md) divides each original tick into eight equal steps everywhere. Two atoms near a boundary therefore use the same clock. A checker starts from the trusted parent, recomputes every step and compares the final fingerprint. The fingerprint commits to the step rule and energy policy. If an intermediate state crosses the permitted band, a later return cannot rescue the block.

The three hot starts each ran for 65,536 original ticks, as did a perturbed water molecule. All **262,144 blocks** passed admission. The checker verified each of **2,097,152 increments** and recovered the starting integers in reversal tests. The separate trajectory test measured the energy range and the change in mean energy from the first eighth of each run to the last.

| Case | Span at tick starts (eV) | Span at all substep starts (eV) | Signed shift at substep resolution (eV) |
| --- | ---: | ---: | ---: |
| H0 | 0.02862807 | 0.05600852 | −0.00840079 |
| H5 | 0.02558816 | 0.02663316 | −0.00371147 |
| H11 | 0.05017351 | 0.07746462 | +0.00487363 |
| Water | 1.3560 × 10⁻⁸ | 1.3586 × 10⁻⁸ | −8.3777 × 10⁻⁹ |

Reading H0 once a tick hides nearly half its full span. Both schedules passed the original RM-2 limits for every case. The water shift estimate was +2 × 10⁻⁹ eV. The observed sign and scale differed. The gate used the absolute shift limit of 10⁻⁶ eV, so the miss on the point estimate leaves the decision unchanged.

The [fast and reference calculations](../runs/2026-12-29_reactive_md_rm4.md#fast-kernel-and-qa) agreed on all 384 block comparisons from 36 starts. They share the integrator and audit code. The hot cases already had eight-step results in RM-3. The new evidence concerns admission and replay on those inputs. Eight steps cost work even in quiet regions and give no universal accuracy guarantee.

#### How was the faster calculation checked?

**[PC · exactness PASS and speed PASS](../runs/2026-12-28_rm_h2o.md#engineering-evidence).** The [fast path](../src/simtheory/reactive_fast.py) builds a fresh list of nearby pairs and recomputes the terms that can change. It keeps the v0.2 integer arithmetic and order of operations. Sixty-four mixed trajectories each supplied a starting state and 64 updates. All 4,160 roots and force evaluations matched. Another 96 crowded configurations agreed through one step. The trajectories already contained water, so these matches test the calculation. The [reaction run](../runs/2026-12-28_rm_h2o.md#heating-and-prediction) started entirely with H₂ and O₂.

In brief tests on one CPU thread with separated pairs, the fast path ran 4.04, 13.17 and 37.16 times as fast at 32, 128 and 512 atoms. The plan required a speedup at the two larger sizes. The comparison excludes initialization and hashing. A dense reacting mixture may give different timings.

#### Which mixture counts missed?

**[RM-H₂O · local registration FAIL](../runs/2026-12-28_rm_h2o.md#frozen-verdict).** The first commitment fixed the [design](../runs/2026-12-28_rm_h2o_REGISTRATION.md). A second fixed the [numerical forecast](../runs/2026-12-28_rm_h2o_forecast.json) before the dynamics. The v0.2 run used one seed, 384 atoms, a periodic box 24 Å across and an initial energy of about 120 eV. It lasted 16,384 ticks, about 1.3031 picoseconds, with no cooling or restarts.

**Final winner W passed.** The last state held 138 H, 33 OH and 5 H₂O. Free H led those three as predicted. **Mixture C failed.** Each of the eight averages over ticks 8,193–16,384 had to lie in its own band. The limits were practical tolerances. Only the winner test scored the final product counts.

| [Count](../runs/2026-12-28_rm_h2o.md#count-comparison) | Allowed late mean | Observed mean | Decision | Final snapshot |
| --- | ---: | ---: | --- | ---: |
| Free H | 104.947–124.947 | 123.685 | PASS | 138 |
| Free O | 30.226–44.226 | 29.512 | **FAIL** | 29 |
| H₂ | 30.801–42.801 | 39.221 | PASS | 36 |
| O₂ | 11.026–21.026 | 24.243 | **FAIL** | 26 |
| OH | 32.737–46.737 | 31.577 | **FAIL** | 33 |
| H₂O | 7.062–15.062 | 7.492 | PASS | 5 |
| H atoms in other groups | 0–11.590 | 7.313 | PASS | 3 |
| O atoms in other groups | 1.9225–13.9225 | 10.933 | PASS | 9 |

**Checks P, I and E passed.** [Sampling checks](../runs/2026-12-28_rm_h2o.md#heating-and-prediction) covered 2,400 direct comparisons and the split by starting condition. The [audit](../runs/2026-12-28_rm_h2o.md#energy-and-identity-checks) preserved 256 H and 128 O atoms and zero total momentum. Undoing the last 64 steps recovered the saved root. Energy spanned 0.450108 eV against 1.92 allowed. The maximum departure from the start was 0.259942 eV against 0.96 and the absolute shift was 0.130718 eV against 0.384. The measured energy varied within tolerance.

**Interpretation after scoring.** The gas averaged about eight more O₂ molecules than predicted. Those extra pairs accounted for about sixteen oxygen atoms. The gas may still contain excess oxygen pairs from its initial state. Sampling error, the equilibrium approximation and integration error also remain possible. A longer comparison from both molecular and dissociated starts at equal energy could distinguish these explanations. The [saved frames](../runs/2026-12-28_rm_h2o.json) show the first water event. The [full census](../runs/2026-12-28_rm_h2o.md#watching-one-molecule-form) supplies the peak of 14. In the 17 overview frames, recorded 1,024 ticks apart, the largest visible count is 10 at tick 11,264. The [overview](../runs/2026-12-28_rm_h2o.md#census-time-series) skips the true peak.

#### Where was the oxygen after cooling?

**[QB · RM-5 local FAIL](../runs/2026-12-29_rm5.md#registered-decisions).** The two bath keys shared the closed run’s ignition and gas history through tick 4,096. The [v0.1 bath](contracts/CONTRACT_HeatBath_v0.1.md) first acted on the transition to tick 4,097. At each step an atom had a 1 in 128 chance of a local momentum refresh determined by key, parent tick and atom identity. The two records test sensitivity to that sequence. They share one initial condition.

| [Decision](../runs/2026-12-29_rm5.md#registered-decisions) | A · key 291229 | B · key 291230 | Both |
| --- | ---: | ---: | --- |
| Q · numerical integration and inventory | Within limits | Within limits | **PASS** |
| I · joint balances over 16,384 transitions per key | Exact | Exact | **PASS** |
| E · peak absolute cumulative correction, limit 0.96 eV | 0.190166 eV | 0.190166 eV | **PASS** |
| T · net cooling and mean 1,620–1,980 K | 1,824.03 K | 1,798.85 K | **PASS** |
| C · all eight late counts within their bands | 1 of 8 | 1 of 8 | **FAIL** |
| W · mean and final water counts both above 64 | 17.187 and 20 | 19.838 and 22 | **FAIL** |

**What balanced exactly?** The [joint energy account](../runs/2026-12-29_rm5.md#exact-energy-and-momentum-receipts) sums gas energy G, heat H transferred to the bath in collisions and numerical correction D. That sum stayed at the initial gas energy. A and B transferred 949.9535 and 941.8117 eV of heat. Their final corrections were +0.1321 and +0.0230 eV. Only H counts as heat. Binding can drive gas energy below the chosen zero. The bath also took the opposite momentum at each exchange.

**What did the forecast leave out?** The [equilibrium approximation](../runs/2026-12-29_rm5.md#how-the-equilibrium-target-was-made) allowed singles, pairs and water. It predicted **127.981 waters** with a tolerance of four for the late mean. The bands are engineering tolerances. Only the mean for free oxygen lay inside its band in both runs. The model of the mixture omitted some groups that held many of the oxygen atoms.

| [Oxygen atoms at tick 16,384](../runs/2026-12-29_rm5.md#why-the-water-count-stayed-low) | A | B |
| --- | ---: | ---: |
| Free | 5 | 6 |
| In O₂ | 42 | 36 |
| In OH | 19 | 16 |
| In H₂O | 20 | 22 |
| In other groups | 42 | 48 |
| **Total** | **128** | **128** |

A ended with **21 O₂ molecules**, 18 HO₂ groups and three H₂O₂ groups. B ended with **18 O₂ molecules** and 24 HO₂ groups. The labels describe connections among atoms. They cannot establish peroxide chemistry. Even assigning every oxygen in A’s other groups to water would leave just 62 waters if the free O, O₂ and OH counts stayed fixed. A and B still held 83 and 79 H₂ molecules.

Across ticks 8,193–16,384, 13 water molecules in A and 15 in B retained the same three atoms throughout. Mean water counts rose from 15.937 to 18.438 between the two halves of that interval in A, and from 18.421 to 21.256 in B. The bath acted for only about 0.977 picoseconds. Slow reactions, the collision rule, the potential, the time step and omitted clusters could each affect the count. This experiment cannot separate them. [RM-7](#how-were-the-two-cooling-tests-scored) subsequently tested a longer cooling schedule and a broader forecast.

#### How closely does the model describe water?

[Gemini UC](reviews/REVIEW_ReactiveMD_v0.2_UC_Gemini_2026-12-28.md#1-water) pointed out two limits even though RM-2 passed its original mode test. The two computed stretches lie about 54 cm⁻¹ apart. The quoted 99 cm⁻¹ separation comes from observed fundamentals. A calculation of small oscillations at a minimum is harmonic. Measured fundamentals include departures from that approximation. The comparison alone cannot tell us how much of the gap comes from the missing coupling between stretches.

**[QC · RM-6 local PASS](../runs/2026-12-29_reactive_md_rm6.md#frozen-outcomes).** The [ReactiveMD v0.5 draft](contracts/CONTRACT_ReactiveMD_v0.5_DRAFT.md) couples stretches sharing one oxygen. It compares small motions with harmonic references. The earlier RM-2 comparison against fundamentals keeps its original scores. These are the results at the middle grid spacing of 1/4,096 Å.

| Mode (cm⁻¹) | Harmonic reference | v0.2 | v0.5 draft |
| --- | ---: | ---: | ---: |
| Bend | 1,649 | 1,589.293 | 1,649.487 |
| Symmetric stretch | 3,832 | 3,711.439 | 3,832.926 |
| Antisymmetric stretch | 3,943 | 3,765.523 | 3,944.221 |
| Stretch separation | 111 | 54.084 | 111.295 |

**Geometry and vibrations (G1–G2).** Both starts settled at the same bent minimum, about 0.95785 Å and 104.500°. Over both starts and three grids, the worst mode error was 0.030961% against 1% allowed. In a [separate analytic check](../runs/2026-12-29_reactive_md_rm6.md#what-creates-the-splitting), switching off only the direct coupling between stretches reduced their separation from 111.295 to 63.983 cm⁻¹. Other changes also contributed to the difference from v0.2.

**Binding (G3).** The v0.2 well was twice the O–H depth, 9.2420 eV in all. UC estimated about 10.08 eV for water. The [RM-6 reference](../runs/2026-12-29_reactive_md_rm6.md#reference-data-and-conventions) starts from 9.51213 eV to separate the atoms from the vibrational ground state. Adding 0.57508 eV of estimated zero-point energy gives the depth from the potential minimum, rounded to 10.0872 eV. The fitted draft reproduced that target within the 0.05 eV tolerance. This is the energy to separate **all three atoms**. A [post-run comparison](../runs/2026-12-29_reactive_md_rm6.md#dissociation-and-limitations) puts the energy to remove just the first H about 0.019 eV high.

**Pair and motion checks (G4–G5).** Energies, kicks and bonds matched v0.2 in all 6,076 isolated pair comparisons. Over 512 steps the largest departure from the reference energy was 9.937 × 10⁻⁹ eV against 10⁻⁵ allowed. The identity and reversal checks passed. The geometry, force constants and well depth were inputs. This tests the integer implementation of that calibration. It gives no formation rate, mixture yield or liquid-water prediction. Pure hydrogen retains the old mechanics and the RM-2 failure at its original step.

#### How were the two cooling tests scored?

**[RA · RM-7 locally registered FAIL](../runs/2026-12-29_rm7.md#decisions).** [HeatBath v0.2](contracts/CONTRACT_HeatBath_v0.2.md) starts with 4,096 closed steps, then lowers the target from 7,500 to 1,500 K over 24,576 ticks. Keys 291207 and 291208 share the hot start. Each run ended at tick 57,344, about 4.561 ps in all, with a 2.280 ps hold. The stopping rule tested four consecutive 4,096-tick H₂ means. Their range had to be at most two and the first and last could differ by at most one. Both runs passed on two successive overlapping windows, the first chance to stop.

The [forecast](../runs/2026-12-29_rm7_forecast.json) treats the inventory as a collection of disjoint groups. To count a molecule, every atom in its group must have exactly the required bonds. Each bond must lie within the inner distance for that pair of elements and have bond order above one half. The extended calculation included H–O–O and H–O–O–H paths. It omitted interactions between groups and larger connected structures. Its agreement across numerical grids establishes stability of that calculation. It gives no time to reach the predicted composition.

| Last 16,384 ticks | Key 291207 · A | Key 291208 · B | Test |
| --- | ---: | ---: | --- |
| Mean gas temperature | 1,500.891 K | 1,515.501 K | 1,350–1,650 K, positive heat to bath |
| Mean H₂O | 38.362427 | 31.000000 | 127.999815401 ± 4 |
| Mean HO₂ | 9.658 | 20.042 | About zero, tolerance 6 |
| H₂O at stop | 39 | 31 | Mean and end both above 64 |
| H₂ at stop | 77 | 80 | Used to assess the plateau |

Forecast quality (Q), exact identities and completion (I), peak numerical correction (E), the H₂ plateau (P) and heat and temperature (T) passed for both keys. The full ten-count comparison (C) and the water majority test (W) both failed. At the end, HO₂ and H₂O₂ together held 18 oxygen atoms in A and 28 in B. Even assigning all the hydrogen outside H₂ to water would permit only 51 and 48 waters respectively.

**[SA · RM-9 locally registered FAIL](../runs/2026-12-29_rm9.md#decisions).** Each 24 Å periodic cube held 384 atoms. The two boxes shared initial momentum by atom ID and key 291207. Each received 976,559 bath hits at the same addresses and times. The reactant history R reproduced the RM-7 A prefix. P began with 128 waters. Only the [static calculation](../runs/2026-12-29_rm9_forecast.json) also considered 1,200 K. Both dynamical runs used a 1,500 K hold and 655,360 ticks in all. The native code reused the RM-8 force calculation with the full ReactiveMD v0.2 tick. It did not use RM-8’s adaptive clock.

| Measurement | R · reactants | P · products |
| --- | ---: | ---: |
| H₂O at hold entry | 37 | 72 |
| H₂O range over the hold | 37–46 | 72–78 |
| H₂O at end | 46 | 78 |
| Fraction of oxygen in H₂O at end | 35.9375% | 60.9375% |
| H₂O sum over final 65,536 ticks | 3,014,565 | 5,090,013 |
| Mean H₂O over those ticks | 45.998611 | 77.667435 |
| Mean gas temperature over those ticks | 1,493.618 K | 1,496.016 K |
| Peak absolute accumulated correction | 0.274065 eV | 0.297693 eV |

**C and W failed.** The endpoint gap was 32. Using the integer sums before rounding, the late gap was (5,090,013 − 3,014,565) / 65,536 = 31.668823 to six decimals. C required each gap to be at most eight. W required R to end **above 65** (at least 66) and average above 64. R never reached even the ordinary majority of 65. A majority in P could not satisfy W.

**Q, I, E and T passed.** The [receipts](../runs/2026-12-29_rm9_receipts.json) distinguish energy sent to the bath from the signed correction for numerical integration. Gas energy plus both entries equals that box’s opening energy. Gas momentum plus bath recoil stays zero. The separate accuracy test bounds the largest absolute accumulated correction throughout the run at 0.96 eV. A small final correction could conceal a larger earlier excursion. The driver checked the identities each tick and replayed 320 boundary steps. The saved [R](../runs/2026-12-29_rm9_R.json) and [P](../runs/2026-12-29_rm9_P.json) views include exact bond lists but rounded positions. The late sums use every tick. The partner comparison uses the 154 hold views per side.

#### Did staged cooling bring the boxes together?

**[TB · RM-12 locally registered FAIL](../runs/2026-12-29_rm12.md#rm-12-decision).** Use the RM-9 preparations, 128 H₂ and 64 O₂ in R and 128 waters in P. Follow the [plan](../runs/2026-12-29_rm12_REGISTRATION.md) with full ReactiveMD v0.2 ticks and HeatBath v0.2. After 4,096 closed ticks, hold each target for 32,768 ticks in turn at 3,000, 2,500, 2,000 and 1,500 K. The same bath key pairs the collisions in R and P. The three keys change the bath sequence while leaving one initial preparation on each side.

| Bath key | Waters at end, R / P | End gap | Mean waters over final 16,384 ticks, R / P | Late gap |
| --- | ---: | ---: | ---: | ---: |
| 291207 (primary) | 34 / 79 | 45 | 33.99768 / 78.99805 | 45.00037 |
| 291208 | 27 / 70 | 43 | 27.00000 / 69.58087 | 42.58087 |
| 291209 | 30 / 77 | 47 | 30.00000 / 76.14398 | 46.14398 |

The [receipts](../runs/2026-12-29_rm12_receipts.json) give separate integer sums before rounding. All six runs completed 135,168 ticks (10.75061 ps) each. Each late temperature averaged within 1,350–1,650 K and the energy and momentum accounts balanced. The limit was eight waters for each pair. **0/3 passed at the end and 0/3 on the late means.** Predicting that P would stay ahead by more than eight correctly anticipated the failure.

**A check at the same time matters.** At this tick on key 291207, RM-9 had 40 and 74 waters. The new schedule widened that gap from 34 to 45. The comparison changes the whole cooling history. It cannot identify the effect of one temperature. The 32-water gap reported above came much later, at the end of RM-9.

In the primary R box, 82 H₂ leave 256 − 2 × 82 = 92 hydrogen atoms for everything else. That can supply at most 46 waters. If P stays at 79, agreement requires at least 71 in R. At least 25 fewer H₂ must remain, even if every remaining hydrogen enters water.

#### How hard is it to move one hydrogen?

**Exploratory RM-9 replay.** The [77 tracked pairs](../runs/2026-12-29_rm9_H2.tsv) belonged to the R hold of the earlier experiment. The [109 interruptions](../runs/2026-12-29_rm9_outages.tsv) involved 38 pairs. None acquired a different partner during an interruption. For contacts with OH, count a continuous visit inside 1.80 Å once per H₂ pair and oxygen. Require intact reactants on the last tick outside the range and observe both ends of the visit.

All [1,151 complete H₂ + OH visits](../runs/2026-12-29_rm9_radicals.tsv) ended with the original groups still present, including 64 ticks later. Each pair had 2–33 encounters. The closest approach was 1.57476 Å. The first peak on the constrained path was at 1.48966 Å. The encounters varied in orientation and can be correlated. These observations argue against simple isolation. They cannot give a reaction probability for independent collisions or determine the cause of each retreat.

**Exploratory calculation for H₂ + OH → H₂O + H.** [TB](../runs/2026-12-29_rm12.md#what-a-direct-hydrogen-transfer-costs) held the other O–H bond and the approach angles fixed, varied the breaking H–H and forming O–H distances and found a connected path with the lowest maximum on the grid. The [finest grid](../runs/2026-12-29_rm12_barrier.json) had 0.0025 Å spacing. Sampling between its points gave a peak 1.068587 eV above separated H₂ and OH. Both columns below use the same direction of transfer.

| Energy relative to separated reactants | Earlier model, constrained path | Electronic reference reported by TB |
| --- | ---: | ---: |
| Highest point above the start | +1.069 eV | +0.244 eV |
| Products minus reactants | +0.1236 eV | −0.722 eV |

The reference is the CCSD(T)/cc-pVQZ result tabulated by Truong and Evans (1994), read in reverse for this reaction. The **1.07 versus about 0.24 eV** comparison concerns potential energy. The [temperature dependence of a rate](../runs/2026-12-29_rm12.md#physical-rate-comparison-and-time-to-agreement) measures something different. Under the earlier v0.6 rule, breaking H₂ costs 4.7446 eV and adding the second O–H bond recovers 4.621 eV. That leaves the products too high even if a different approach lowers the peak. We have no global minimum barrier, measured rate or unique explanation for the mixture.

#### What made the calculation faster?

**[RB · RM-8 local PASS](../runs/2026-12-29_reactive_md_rm8.md).** In [ReactiveMD v0.6](contracts/CONTRACT_ReactiveMD_v0.6.md), an atom that might interact takes eight short steps. A sufficiently slow isolated atom can take a single drift equal to eight rounded fine displacements. An unexpected unprotected contact causes rejection. The schedule travels with the receipt. The physical state and its history of checks can therefore be compared separately.

All 278,528 blocks passed. The three hot hydrogen histories and perturbed water each reproduced 65,536 RM-4 child roots. The remaining 16,384 blocks followed a bath-free 384-atom mixture (M384). It passed both the block and fine sampling checks. The fine-grid energy span was 0.006518 eV against 0.100 allowed, and the mean shift was +0.001506 eV against an absolute limit of 0.010. The experiment compared the mixture with v0.4 in selected windows. It did not establish equality for the entire mixture history.

| Same 256 mixture blocks | Total time | Time divided by native adaptive time |
| --- | ---: | ---: |
| Python v0.4 fast path, eight steps | 49.096238 s | **3.942×** |
| Native v0.6, forced eight | 17.972011 s | **1.443×** |
| Native v0.6, adaptive | 12.455485 s | 1.000× |

The [registered speed test](../runs/2026-12-29_reactive_md_rm8_REGISTRATION.md) compared the first and last rows over eight 32-block windows. It passed the aggregate 3× target. That change includes compiled arithmetic and reuse of neighbour lists. [Gemini UI](reviews/REVIEW_UI_RM7-RM8-XB17_Gemini_2026-12-29.md) highlighted the middle row. It used the same native implementation with a fixed schedule and had no speed threshold. It ran later. In the first window all atoms already took eight steps, yet the two native timings were 0.608 and 1.273 s. A more precise test would alternate native modes repeatedly on the same processor. The directly counted saving across M384 was 6,448,127 of 50,331,648 nominal atom steps, **12.81%**.

**[SC · independent replay PASS](../runs/2026-12-29_sc_clean_room.md).** Two programs advanced without resetting one to the other. For each RM-7 key the gas and ledger agreed from genesis through tick 4,096 with zero hits. A further 64 transitions per key reached 94 hits each, again with zero differences. For RM-8, H0, H5, H11 and water produced **262,144** matching blocks in total. All state and receipt comparisons and eight published stream digests agreed. Inversion covered 16 receipts per case. The comparison used the Python rule. It excluded M384 and native speed. An [empty-gas admission difference](reviews/ERRATA_SC_HeatBath2_ReactiveMD06_2026-12-29.md) surfaced outside those histories.

#### What did the new oxygen terms change?

**[SB · RM-10 locally registered FAIL](../runs/2026-12-29_reactive_md_rm10.md).** [ReactiveMD v0.7](contracts/CONTRACT_ReactiveMD_v0.7.md) changed the water and oxygen terms together. The calibration (M) passed at the fitted H₂, O₂, OH, H₂O, HO₂ and H₂O₂ minima. The largest absolute discrepancy across eight dissociation channels was 0.039501 eV for H₂O₂ → OH + OH. The comparison used well depths after accounting for the difference in zero-point energies. A fitted minimum does not test a barrier between arrangements.

The box test (B) passed. Each preparation supplied one paired comparison, 2,048 blocks per arm. The bath refreshed velocities at entry and every 64 blocks through 1,984. The common ignited start already contained two waters and six HO₂. The count test (P) used the last 64 of 128 observations spaced 16 blocks apart. These are correlated observations. The signed change is v0.7 minus v0.6.

| Preparation and group | Mean v0.6 | Mean v0.7 | Change | Required | Result |
| --- | ---: | ---: | ---: | --- | --- |
| Fresh H₂O | 0 | 0 | 0 | −1 to +1 | PASS |
| Fresh HO₂ | 0 | 0 | 0 | −1 to +1 | PASS |
| Ignited H₂O | 6.828125 | 6.828125 | 0 | +1 to +10 | FAIL |
| Ignited HO₂ | 12.875 | 14 | +1.125 | −8 to −1 | FAIL |

Both ignited runs ended with seven waters and 14 HO₂. The endpoint alone hides the difference in the means. H₂O₂ was descriptive. A [later comparison](../runs/2026-12-29_reactive_md_rm10.md#unregistered-checks-and-limitations) found that the H–OO well had deepened by about 0.259 eV relative to one open v0.6 geometry. The prediction had assumed weaker capture. Because the water and O–O terms changed together, the experiment cannot assign the response to either change alone.

| Additional relaxed minimum found after scoring | O–O distance | Energy above fitted minimum | Groups seen by the counter |
| --- | ---: | ---: | --- |
| HO₂ | 1.790079 Å | 2.160211 eV | OH and O |
| H₂O₂ | 1.795689 Å | 1.599969 eV | OH and OH |

The O–O correction fades with distance as the O–H attraction recovers. The extra wells lie in that transition, outside the strict 1.60 Å O–O counting distance. Their occupancy and influence on the missed forecast remain unknown.

#### What kept the HO2 count high?

**[TA · RM-11 locally registered FAIL](#rm-11-source)**. The v0.8 comparison used one common ignited RM-10 checkpoint. It tested forces with periodic velocity resets, separately from the RM-12 bath. TA retained the counting rule and compared v0.6, v0.7 and v0.8 for 2,048 blocks each. The two older versions reproduced their published final, trace and sample digests.

**What improved?** The refit targeted the energy required to separate each of six molecules into atoms at 0 K, using Active Thermochemical Tables version 1.222. This uses a different energy convention from the earlier well depths. The largest reported fitting error was 0.006103% against 3% allowed. All eight outward stretches passed. The extra O–O minima disappeared on those cuts and on two additional scans that allowed the O–H lengths to relax. Other geometries remain possible.

The three constrained paths were H + O₂ → HO₂, H + HO₂ → 2 OH via H₂O₂, and HO₂ + OH → H₂O + O₂. Each stayed within the allowed 0.10 eV rise relative to its incoming fragments. A low entrance barrier can coexist with a deep intermediate well. None of these paths tested [H₂ + OH](#how-hard-is-it-to-move-one-hydrogen).

**What failed?** All three arms passed the audit and ended with seven waters. The decision used sums over the final 64 samples, taken every 16 blocks.

| Group | Mean v0.6 | Mean v0.7 | v0.8 sum / 64 | v0.8 requirement | Decision |
| --- | ---: | ---: | ---: | --- | --- |
| HO₂ | 12.875 | 14 | 1,008 / 64 = 15.75 | Sum below 192, mean below 3 | FAIL |
| H₂O | 6.828125 | 6.828125 | 432 / 64 = 6.75 | Sum at least 437, mean at least 6.828125 | FAIL |

**Repeated sightings explain much of the count.** Fifteen distinct H–O–O groups each appeared in at least 90 consecutive samples. Together they contributed 1,699 sightings across all 128 samples. At most 15 × 64 could fall in the first half. At least 739 of the final 1,008 sightings (73.3%) therefore came from those long sequences. This lower bound alone gives 11.55 HO₂ per late sample, well above three.

The counter already excludes O–O distances beyond 1.60 Å. An extra well near 1.79 Å cannot directly add a counted HO₂ there. The same atoms can separate and rejoin between samples. [RM-14](#when-does-a-breakup-count) examined these gaps under v0.7. One matched start leaves the generality of the small v0.8 water deficit open.

#### Where did the extra water come from?

**[VA · RM-13 locally registered FAIL](../runs/2026-12-29_rm13.md).** The v0.8 ATCT port reproduces [TA’s results](#rm-11-source). The [v0.9 TRANSFER correction](contracts/CONTRACT_ReactiveMD_v0.9.md) changes the energy when one hydrogen interacts with both another hydrogen and an oxygen. It uses the two local bond strengths. It reads no molecule labels or temperature. Both rules keep the same integer accounting, isolated molecule targets and sampling schedule.

**What did we fit?** On a chosen route between reactants and products, record the highest energy above the separated reactants. Hold approach angles fixed for the H₂ + OH transfer. The [earlier scan](#how-hard-is-it-to-move-one-hydrogen) and [new comparison](../runs/2026-12-29_rm13.md#what-the-seven-numbers-measure) distinguish the height of the peak from the net change in energy.

| H₂ + OH → H₂O + H | Peak above the start | Products minus reactants |
| --- | ---: | ---: |
| Earlier v0.6 surface | +1.068587 eV | +0.1236 eV |
| v0.8 ATCT | 0 eV | −0.624 eV |
| v0.9 TRANSFER | +0.244182 eV | −0.624 eV |

The refit already made the products lower in energy. Relative to v0.8, the correction **raised** the peak. It matched the 0.244 eV target at a geometry where H–H still measured 0.74144 Å. At the [published geometry](../runs/2026-12-29_rm13.md#where-the-geometry-still-fails), with H–H stretched to 0.829 Å, v0.9 gave only 0.1806 eV. Matching the height left the location wrong.

All [seven path targets](../runs/2026-12-29_rm13_REGISTRATION.md#before-trajectories) were within 0.008 eV of their specified values against a tolerance of 0.050 eV. Five already passed on v0.8. Four paths were unchanged. The targets include electronic barriers, a product threshold and entrances with no rise above the reactants. These are calibration and compatibility checks. They give no independent test of reaction rates.

**What did the gas do?** The same 384 atoms started from the RM-10 ignited positions, including two waters and six HO₂ groups. Both runs used the same random velocity draws for 1,500 K every 64 blocks, beginning at block zero. Each ran for 2,048 blocks. The last 64 samples, taken 16 blocks apart, are correlated views of one matched pair of runs.

| [Required changes](../runs/2026-12-29_rm13.md#registered-comparison) | ATCT | TRANSFER | Decision |
| --- | ---: | ---: | --- |
| Raise mean water count | 432/64 = 6.75 | 473/64 = 7.390625 | PASS |
| Lower mean HO₂ count | 1,008/64 = 15.75 | 1,009/64 = 15.765625 | FAIL |
| Consume more distinct H₂ pairs over the run | 3 | 1 | FAIL |

The prediction required all three changes. Both runs finished with **7 waters and 15 HO₂**. A pair counted as consumed once the H–H bond was absent for two successive samples and at least one member had an oxygen bond in each. This rule can include pairs formed during the run. Of **59 initial pairs**, only one met it under ATCT and none under TRANSFER. Neither run put a hydrogen from those starting pairs into a water molecule in any late sample. The sampling cannot rule out a brief transfer between observations.

**Why did the mean rise?** In the [atom records](../runs/2026-12-29_rm13.md#which-molecules-changed), oxygen 64 appeared with the same two hydrogens in 51 samples instead of 24, adding 27 sightings. Oxygen 274 changed one partner and contributed 64 instead of 50, adding 14. Together those 41 extra sightings account for the entire increase of 41/64. Repeated views of the same oxygen say little about how many new reactions occurred.

#### When does a breakup count?

**[VB · RM-14 locally registered FAIL](../runs/2026-12-29_rm14.md).** A [passive tracker](../src/simtheory/ho2_episodes.py) followed each hydrogen, central oxygen and terminal oxygen at every fine step. It recorded changes without altering the v0.7 PEROXIDE forces or the ledger. A spell lasts as long as the same three atoms meet the strict bond rule in the same roles. A single missing step ends it.

Three random seeds each supplied three cooling runs on the same ignited positions. Every reset redrew velocities for all atoms at a nominal 1,500 K. The [common observation window](../runs/2026-12-29_rm14.md#1-what-was-compared) spanned the first 8,192 fine steps of each run. Two runs stopped short of the next allowed length. The late count uses steps 4,097 through 8,192. To compare lifetimes fairly, include spells beginning at steps 1 through 6,145 and count at most 2,048 steps per spell. Average within each seed, then give the seeds equal weight.

| Fine steps between resets | Late mean HO₂ | Mean spell length with cap | Late mean temperature |
| ---: | ---: | ---: | ---: |
| 256 | 11.1849 | 1,580.07 | 1,527 K |
| 1,024 | 12.3982 | 918.47 | 1,987 K |
| 4,096 | 10.6816 | 881.06 | 2,391 K |

**[Count failed, lifetime passed](../runs/2026-12-29_rm14.md#2-registered-tests).** The shortest interval added 0.503337 groups on average against a required increase of at least one. The middle interval gave the highest count. The shortest interval extended mean time together by a factor of 1.79337 against a minimum of 1.10, with the middle interval between the extremes. Cooling can help a group persist without raising its total population predictably.

**The prediction for the most common breakup passed.** Of [267 losses](../runs/2026-12-29_rm14_exits.tsv), 150 left H + O₂, 98 formed H₂O₂ and 19 left OH + O. In 138 of the 150 H + O₂ cases, H stayed within 1.60 Å of an original oxygen throughout the observed absence. Only 12 went beyond 2.5 Å from both. Across all loss types the same ordered triple returned 208 times before the cutoff. These are changes under the counting rule. A label can change while the fragments are still close.

**What might keep HO₂ around?** The [origin records](../runs/2026-12-29_rm14_origins.tsv) trace **78.14%** of late sightings to groups present at the start or H and O₂ already close at the start and still close at first capture. In [42 of 45 high-energy observations](../runs/2026-12-29_rm14.md#5-what-the-evidence-supports), a reset lowered the group’s estimated energy below the isolated H + O₂ threshold. In 91 contacts with OH, no immediate linked change produced water. These follow-up counts support a role for cooling and repeated contact. The temperature differences, shared geometry and repeated atoms limit causal conclusions. This test did not vary the depth of the energy well or measure a rate constant.

#### How deep is the hydrogen well?

**[SD · QuantumH2 v0.1 offline PASS](../runs/2026-12-29_quantum_h2.md). Hardware unrun.** The first direct link between the project’s quantum and chemistry tracks compares the energy of a fixed pair of hydrogen nuclei and two electrons with the isolated H–H interaction in ReactiveMD. The electronic calculation runs outside the ledger. It changes no forces, steps or balances.

At fixed separation the [STO-3G model](contracts/CONTRACT_QuantumH2_v0.1.md) uses a minimal set of functions to describe the electrons. Symmetry reduces the even singlet calculation to two basis states. A single qubit can represent their mixture. With the nuclear repulsion included, the energy operator is I₀I + zZ + xX. Its lower energy is I₀ − √(z² + x²). A classically chosen rotation prepares the corresponding state. Measuring Z and X in software recovers the energy.

Over 12 separations from 0.40 to 3.00 Å, the ground energies agreed with an independent PySCF full configuration interaction calculation in the same basis within 1.71 × 10⁻¹⁴ hartree. Both the logical and locally compiled circuits passed all 24 expectation checks. A 261-point scan and refinement located the minimum at −1.137306051222 hartree.

| Comparison | Separation at minimum | Well depth Dₑ |
| --- | ---: | ---: |
| One-qubit STO-3G | 0.73486521 Å | 5.55499639 eV |
| ReactiveMD H–H input | 0.74144 Å | 4.7446 eV |
| [Experimental values rounded in SD](../runs/2026-12-29_quantum_h2.md#reference-values-checked) | 0.741 Å | 4.75 eV |

The well depth uses two separated atoms in each model as the reference. At 3 Å the electronic curve still lies 0.012739 eV below that reference. Dₑ measures from the bottom of the well. D₀ measures from the lowest vibrational level. Interchanging them would change the comparison.

Relative to ReactiveMD the minimum lies **0.89% closer** and the well is **17.08% deeper**. Relative to the rounded experimental row the depth error is **+16.95%**. The small basis raises the energy of two separated atoms more than that of the molecule. Even an exact solution in this basis can overbind. At 1.70 Å the ledger interaction is already zero while the electronic curve still gives −1.04119 eV. Comparing forces with a larger basis would be a separate test.

The [one-qubit hardware draft](QuantumH2_Hardware_DRAFT.md) estimates 14.9024 processor seconds for one sub-job. SD used a synthetic target and no device time.

#### What does a second qubit test?

**[TC · QuantumH2 v0.2 offline PASS](../runs/2026-12-29_quantum_h2_v02.md). Hardware unrun.** Keep the nuclei fixed and use the same STO-3G orbitals as v0.1. Map the old two states to 00 and 11. The new encoding also keeps 01 and 10, so the scorer can see population outside the intended pair of states. Across twelve separations the shared energy levels agreed within 4.45 × 10⁻¹⁶ hartree. All four levels agreed with an independent PySCF full configuration interaction calculation in the same basis within 1.23 × 10⁻¹³ hartree.

**Why measure twice?** A mixture of 00 and 11 can give perfect agreement when both qubits are read along the Z axis. Reading along X as well tests the relation between the two parts of the prepared state. Each compiled science circuit uses one entangling controlled-Z gate. For trusted measurements the combination W = ZZ − XX cannot exceed one for a mixture of independent qubit states. The ideal primary setting gives ZZ = 1 and W ≈ 1.22423. Losing the phase relation can leave ZZ at one while reducing W to one.

**What passed?** The [plan](../runs/2026-12-29_quantum_h2_v02_REGISTRATION.md#frozen-hardware-score) checks nine settings from three angles and three distances. At 0.74144 Å the primary energy estimate and interval must lie within 0.020 hartree of the reference. Corrected ZZ and W, including their lower bounds, must exceed 0.90 and 1.05 respectively. Raw W must exceed one. The other checks include calibration, all nine energies and the ordering around the central setting.

The [offline forecast](../runs/2026-12-29_quantum_h2_v02.md#forecast) used a low-error qubit pair (136, 143) selected from a FakeFez snapshot dated 2025-02-26. All 512 simulated jobs passed the complete rule. The 95% Wilson interval was [0.992553, 1], above the required lower limit of 0.90. It describes sampling under that fixed noise model. It says nothing about subsequent device drift. The extra qubit tests correlations while leaving the basis error intact. This calculation neither follows a bond forming nor changes the ledger. A hardware test would require a separately reviewed and approved plan and physical record.

#### What limited the helium hydride test?

**[VC · QuantumHeH v0.1 offline FAIL](../runs/2026-12-29_quantum_heh.md). Hardware HOLD, UNRUN.** Helium hydride (HeH⁺) has two electrons like H₂ but two different nuclei. The symmetry that simplified the hydrogen calculation no longer removes the extra states. [In this encoding](../runs/2026-12-29_quantum_heh.md#why-retain-the-second-qubit), representing the relevant states needs both qubits. We prepared a state already calculated in software and asked how accurately we could measure its energy.

**Does the electronic calculation agree with independent evidence?** In the same minimal set of orbitals (STO-3G), the [PySCF comparison](../runs/2026-12-29_quantum_heh.md#molecular-result) agreed to within 1.18 × 10⁻¹³ hartree across 60 energy levels. The [comparison with spectroscopy](../runs/2026-12-29_quantum_heh.md#comparison-with-spectroscopy) gives a different picture.

| Bond property | Small orbital model | Spectroscopic fit | Relative error |
| --- | ---: | ---: | ---: |
| Equilibrium separation | 0.913522 Å | 0.7743 Å | +17.98% |
| Well depth before zero-point motion | 1.49420 eV | 2.04031 eV | −26.77% |

Two programs can agree within a model that puts the nuclei too far apart and binds them too weakly. This curve stays a benchmark. ReactiveMD currently represents hydrogen and oxygen and has no helium force law.

**Could the simulated measurements recover even that model’s energies?** The [offline forecast](../runs/2026-12-29_quantum_heh.md#numerical-gates) used the same stored noise model as the two-qubit hydrogen study. All 512 synthetic jobs passed the correlation test. Only 40 came within 1.6 millihartree of both reference energies. None achieved the required standard error of 0.5 millihartree at either distance. Median standard errors were 3.105 at the model minimum and 2.372 at 1.20 Å, in the same units.

**Zero of 512 jobs qualified.** The 95% Wilson interval for the pass probability under this simulation was [0, 0.007447]. Its lower end had to reach 0.90. For this [measurement method](../runs/2026-12-29_quantum_heh.md#why-increasing-shots-inside-the-cap-cannot-fix-this-design), even an ideal allocation requires at least 523,474 measurements before calibration. The entire budget was 40,960 including calibration. The proposal remains on hold. No quantum processor ran this experiment.

#### Did reducing the bias help?

**[WC · QuantumHeH v0.2 offline FAIL](../runs/2026-12-29_quantum_heh_wc.md). Hardware HOLD, UNRUN.** A measurement can land near the right answer by chance. We asked both how close it came and how much it might vary if we repeated the job. Each job had to meet both requirements at **both** distances, 0.913522 and 1.20 Å.

The [two-qubit design](contracts/CONTRACT_QuantumHeH_v0.2.md) kept the same small electron model. A classical calculation supplied its energy levels and the basis for reading them out. We repeated operations in a way that leaves the ideal answer unchanged but increases the noise. After correcting the readout with a shared calibration, we combined measurements at noise scales 1, 3 and 5 with [fixed weights](../runs/2026-12-29_quantum_heh_wc_REGISTRATION.md#frozen-payload-and-analysis) of 19/16, 2/16 and −5/16 to estimate the energy at zero noise. This reduced systematic error but amplified fluctuations from the limited number of measurements.

| [Offline result](../runs/2026-12-29_quantum_heh_wc.md#registered-results) | v0.1 | v0.2 |
| --- | ---: | ---: |
| Measurements per simulated job, including calibration | 40,960 | 45,056 |
| Both energies within 1.6 millihartree of the model | 40/512 | 99/512 |
| Maximum allowed standard error at each distance, in millihartree | 0.5 | 1.6 |
| Both standard errors within the applicable limit | 0/512 | 0/512 |
| Both correlation tests passed | 512/512 | 407/512 |
| All requirements met | 0/512 | 0/512 |

The measurement basis, allocation and estimator all changed between versions. In v0.2 the mean signed errors fell from 11.756 and 14.331 millihartree after readout correction alone to **0.428 and 0.560** after extrapolation. Yet the smallest observed standard errors were **2.382 and 2.424**. Even the relaxed limit was out of reach in every simulated job. All 512 calibrations passed. The 95% Wilson interval for the fraction of jobs qualifying under this noise model was **[0, 0.007447]**. Its lower end had to reach 0.90.

The [budget calculation](../runs/2026-12-29_quantum_heh_wc.md#what-the-shot-budget-buys) explains why moving measurements between distances cannot rescue this design. Even if all 45,056 measurements went to calibration and energy, the larger of the two predicted standard errors would be at least 2.428 millihartree. This bound applies to this estimator and noise model. Hardware stays on hold pending a [new design and review](../runs/2026-12-29_quantum_heh_wc.md#read-only-gate) and proof that the job can be kept under 20 seconds. No IBM service was contacted and no job was submitted.

**Would improving the orbitals fix this measurement?** A [separate calculation](../runs/2026-12-29_quantum_heh_wc.md#descriptive-basis-check) used a larger orbital basis and kept two orbitals chosen from the full solution at each distance. The minimum moved from 0.913522 to 0.791352 Å, closer to the spectroscopic 0.7743 Å. At that new minimum the reduced calculation still lost 16.042 millihartree relative to the full solution. This diagnostic changed neither the offline decision nor the forces in the gas.

### Further detail moved out on 2026-12-16

#### Section 1 (What has been built?)
- On quantum hardware, a quantum walk passed its position-distribution tests on IBM Fez and IBM Kingston, while a phase-sensitive test passed on Fez and failed on Kingston.
- The registered Schwinger-model experiment failed on IBM Kingston and on IBM Fez (16 of 17 each, on different tests), and large-scale GPU runs, a full 3D universe, realistic electromagnetism and gravity, independent multi-machine networks, observer accounts, and remaining fluid puzzles are still open.

#### Section 4.1 (3D fluid tracks)
- **3D tracks (open):** Full 3D uses two separate tracks: an exact-conservation teaching baseline (**FCHC**, a 24-velocity lattice gas) and a smoother approach based on the **lattice Boltzmann method** (d’Humières et al. 2002). For the latter we plan to use wide integer arithmetic and retain rounding remainders to preserve the totals. Neither conserves kinetic energy collision by collision.

#### Section 4.2 (light and gravity, additional detail)
- **Status: open.** Nothing here goes beyond experiments in one dimension.
- **Light, Track A (the faithful one):** Uses the **Yee scheme** for electromagnetic waves, with electric and magnetic fields on staggered grid positions (Yee 1966, Fig. 1), with integer updates checked by replay. The [2D pulse measurements](../runs/2026-12-25_lattice_em_first.md) show more relative drift at the lower amplitude. Broader stability remains open. In 1D, switching from biased rounding (which caused an energy drift of up to 46%) to unbiased rounding kept energy within about 0.1% over 100,000 ticks—encouraging, but no proof for 2D.
- **Light, Track B (an exact baseline):** A simpler rule that only moves and swaps whole numbers between cells. It conserves energy exactly forever, but a pulse never spreads or interferes—a ledger test bed, not a model of light.
- **Gravity (a toy, 3D only):** A finite-speed field reproducing Newton's law for slow bodies in weak fields. It is not **general relativity** (Einstein's theory of curved spacetime): it gets the bending of light and several other effects wrong, and every demo will show one known failure next to its results.
- If Track A fails we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide a drift by rescaling the fields.

## Appendix F: five questions first-time readers ask

These answers were drafted by ChatGPT from the repository at commit `7386f69` in reply to Gemini's newcomer reading, and checked against the run notes by Claude. No new experiments were run for them; where something is not yet measured, the answer says so and names the smallest test that would measure it.

**1. When does cone mode become more expensive than running the whole box?** By count of cell updates, one observed cell after T ticks needs (T+1)^3 updates in two dimensions, against L^2(T+1) for a box of side L, so the two cross near T = L. This CPU implementation computes six BLAKE2b hashes to initialize each cell from the seed. That costs about as much per cell as 97 ordinary box ticks. So the timing crossover can come earlier than the update count suggests. On the vectorised CPU code a one-cell cone became slower than the whole box at 65 ticks for a 128-wide box and at 396 ticks for a 512-wide box, between 0.41 and 0.77 of the box width across the sizes tested.

On a 512 by 512 two-dimensional grid running on a CPU, we saved the box every 16 ticks. A random one-cell query took 0.37 ms with these checkpoints, compared with 7.8 s to rerun from genesis. We have yet to measure GPU or three-dimensional crossovers. (`runs/2026-12-12_cone_crossover.md`)

**2. Why is the fluid about 4 to 6% more viscous than predicted, and why did the box-size stress-memory prediction fail?** The first registered measurement gave 0.6918 ± 0.0114 against the Boltzmann value 0.665123, 4.0% high; a longer-wavelength measurement gave 0.7024 ± 0.0113, about 5.6% high.

A plausible cause is correlated re-collisions, which the simple theory ignores (Wolfram 1986). Earlier lattice gas simulations found logarithmic growth (Kadanoff et al. 1989). The project’s own [quantitative prediction of the growth rate](../runs/2026-12-12_fhp_green_kubo.md) failed. A later registered test confirmed that pair memory (two particles meeting again) accounts for about 97% of the excess stress memory over the first 64 ticks (section 4.1); what sets the long-wave plateau near 0.704 is still open.

The registered stress-memory retest compared each larger box with the same small box. For side lengths 128 versus 64, the measured difference was 0.705 ± 0.285 of the prediction. For 192 versus 64, it was 0.570 ± 0.384. Substituting measured inputs into the theory left the gap in place. The theory estimates stress from selected slow motions of the fluid. It simplifies a calculation involving four motion measurements by combining correlations between pairs. That shortcut matched the tested size of the effect for those motions, boxes and time delays. It cannot explain the full shortfall there. We still do not know which other part of the stress estimate falls short.

**Residual stress (Q2, 2026-12-20).** Both registered tests were **INCONCLUSIVE**. Does the stress our model explains at one time track the unexplained stress later (RQ)? We compared the 128-wide box with the 64-wide box, subtracting the smaller box’s value.

- [Pilot](../runs/2026-12-20_fhp_residual_stress.md) ([plan](../runs/2026-12-20_fhp_residual_stress_REGISTRATION.md)). The largest hint was the RQ difference at +2.21 standard errors, reported as 2.2 in the original summary.
- [Follow-up](../runs/2026-12-20_q2_followup_main.md) ([plan](../runs/2026-12-20_q2_followup_REGISTRATION.md)). With 3,408 fresh seeds and a two-hour budget set in advance, the same difference was -0.55e-6 ± 0.74e-6. The sign reversed and the hint did not reproduce. The data established neither a difference nor equivalence within the registered 10% margin.

In the pilot, with 256 seeds per box size, the modelled slow modes changed strongly with box size. None of the three residual terms cleared three standard errors (largest 2.2). The parts summed to the total to within about 1e-19. The missing contribution remains unexplained. The pilot builds on `experiments/fhp_tail_fourpoint.py`. It tested whether unexplained stress tracks itself over time (autocorrelation) or the modelled part (cross-correlation). (`runs/2026-12-12_fhp_viscosity_prereg.md`, `runs/2026-12-12_fhp_viscosity_sources.md`, `runs/2026-12-12_fhp_tail_box3.md`, `runs/2026-12-13_fhp_tail_measured.md`, `runs/2026-12-13_fhp_tail_fourpoint.md`)

**3. Why use a quantum processor if chain 5 no longer lets its measurements choose the next state?** See Section 4.3 for the two jobs. In chain 5, passing counts earn verification but cannot change the scheduled draw. Small quantum-walk tests passed their registered distribution checks on two IBM devices; a stricter interference test passed on one and failed on the other. None of this shows quantum advantage. A hardware-attested chain 5 block has not been run yet: the planned first step is one height through `experiments/qblock_hardware_run.py`, after independent review of the hardware admission profile, with a planning estimate of 27.6 s of quantum processing unit (QPU) time for the six registered circuits (`runs/2026-12-18_qrg6_hardware_profile.md`).

**4. Is the random collision choice computed separately for every cell and tick, and has its effect been tested?** Yes. The rule applies BLAKE2b, a cryptographic hash function, to the seed, tick and cell coordinates. One bit of the result decides which of two permitted rotations happens when a cell holds a head-on pair (Frisch et al. 1986); anyone with the same inputs gets the same choice. The fast code hashes only cells where the bit matters, about 5.97% of a 256 by 256 box, cutting a tick from 44.3 ms to 3.3 ms with bit-identical results (`runs/2026-12-12_lazy_tiebits.md`). An early registered comparison with a faster pseudorandom source reported a difference; a separately registered replication on fresh seeds found none, with a pooled viscosity difference of -0.0001 ± 0.0023, and both results stay on the record (`runs/2026-12-12_fhp_tie_source.md`).

**Tie-bit correlation map (2026-12-20) — registered, then run: PASS** (`runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md`, result `runs/2026-12-20_tiebit_correlation_map.md`). The map in `experiments/tiebit_prf.py` checks whether collision choices agree more or less often than fair coins at 64 separations in space and time. None of the 64 cells left its simultaneous 95% limit; the largest departure was 0.14 percentage points, 0.63 of its limit. This rules out agreement patterns at those separations only, not every form of dependence, and says nothing yet about viscosity.

**5. How expensive is the ledger compared with running the same physics without it?** There is no single measured percentage, because several costs are involved. In a separate 256 by 256 component benchmark, generating every tie bit by hash took 42.1 ms per tick against 0.33 ms for the NumPy collide-and-stream step, before lazy hashing cut it (`docs/PROPOSAL_TieBitPRF_v0.1.md`).

In the 1,024-cell pilot, auditors did 49.6% as many hashes as workers (`runs/2026-12-12_pos_audit.md`). With 40,000 cells per region, spot checks took about 1.2% of worker time. With 10% duplication, total audit tie-bit hashes reached 10.6% of worker tie-bit hashes (`runs/2026-12-13_pos_audit_region.md`).

In the 256-cell settlement model, simply recomputing a region cost 512 credits. Verifying it cost 8,517 credits per region, or 16.6 times as much, including authentication, bandwidth, storage, duplicate work and settlement. These are synthetic credits, not dollars or seconds (`runs/2026-12-13_pos_settle.md`).

**Python reference code.** On 2026-12-18 we timed a 256 by 256 box for 100 ticks with five repeats. Physics with hash-based tie bits took 4.56 ms per tick. Computing a full state root (a Merkle fingerprint covering every cell) after each tick raised the total to 95.7 ms per tick, 21 times as long. The scalar Python tree dominated this timing. A faster rebuild cuts that cost, and incremental updates help further on sparse grids.

The increase of +1,998% fell inside the registered range of +1,500% to +3,000%. Computing a root every sixteenth tick added 118% (registered +90% to +180%). See `runs/2026-12-19_ledger_overhead.md`.

**Incremental updates.** The program scans every cell for changes and rebuilds only affected branches. Every root matched the reference byte for byte. All four registered predictions passed, including the dense case where updating was slightly slower. The ratios below divide fast rebuild time by update time. Compare timings within each experiment because the code paths and machines differ (`runs/2026-12-19_incremental_root.md`).

**Reported changes (2026-12-20) — registered, then run: correctness PASS, speed FAIL** (`runs/2026-12-20_dirty_set_REGISTRATION.md`, result `runs/2026-12-20_dirty_set.md`). Letting the collision rule report which cells changed gave exactly the right cells and roots on every tick, and a single omitted cell was caught. It was not faster: on the sparse world it took about 0.7% longer than scanning, because comparing two 256 by 256 grids takes only a few microseconds or less (it depends on the computer). We kept the scan as the baseline.

A [second attempt](../runs/2026-12-20_sparse_root.md) listed changed cells by index and reproduced every fingerprint, but advancing the sparse grid and updating its fingerprint together took about 3.6% longer than the same work with the scan on the test machine. Hashing still took most of the time in both failed attempts.

| Cost layer | Measured | Unit | Source |
|---|---|---|---|
| 256 × 256 component benchmark, all tie hashes vs NumPy step | 42.1 ms vs 0.33 ms per tick (before lazy hashing) | wall-clock | `docs/PROPOSAL_TieBitPRF_v0.1.md` |
| State root after every tick | +1,998% over the physics step | wall-clock | `runs/2026-12-19_ledger_overhead.md` |
| State root every 16 ticks | +118% over the physics step | wall-clock | same |
| Faster exact state root (same bytes, Python overhead removed) | 1.79 times faster than the reference root; still about 69 physics steps per tick | wall-clock | `runs/2026-12-19_fast_state_root.md` (registered; both predictions passed) |
| Incremental root, dense (98.4% changed per tick) | 0.96×, no gain. Update cost 87.4 physics steps | wall-clock | `runs/2026-12-19_incremental_root.md` |
| Incremental root, sparse (about 6% changed per tick) | 3.6× faster. About 23 physics steps instead of about 85 | wall-clock | `runs/2026-12-19_incremental_root.md` |
| Reported changed cells vs scanning, sparse | 152.3 vs 151.3 ms per 16 ticks (no gain) | wall-clock | `runs/2026-12-20_dirty_set.md` |
| 40,000-cell audit | spot checks about 1.2% of worker time, total with 10% duplication 10.6% of worker tie hashes | time, then hash count | `runs/2026-12-13_pos_audit_region.md` |
| Full settlement of a 256-cell job | 16.6 times a bare recomputation | synthetic credits | `runs/2026-12-13_pos_settle.md` |
