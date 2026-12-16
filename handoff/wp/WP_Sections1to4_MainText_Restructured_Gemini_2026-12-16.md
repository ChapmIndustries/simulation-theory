# Ledger Universe: building a universe one rule at a time (sections 1 to 4)

## 1. The idea in one page

What would happen if we built a simulated universe using some of the principles behind a **blockchain** (a shared, tamper-evident record book where each new page links to the previous one by a cryptographic fingerprint)?

Chris's starting observation was that our universe behaves locally. Information takes time to travel, and distant events cannot instantly affect what happens here. A computer simulation can reproduce this feature by allowing each part of its world to interact only with its immediate surroundings.

Ledger Universe builds on that observation. Its purpose is to explore physics, teach how physical laws work, and investigate whether different computers can reliably share the work of running a simulation.

It is not a claim that our own universe is a computer simulation.

### How the universe works

**Space consists of accounts.** Imagine a grid covering the simulated world. Each cell has an address and holds information about the matter inside it, much like an account holds a balance. Nobody owns these accounts; they are parts of the simulated universe.

**Matter consists of balances.** A cell records how many particles it contains and their directions of motion. For the **lattice-gas** rules we have implemented—fluid simulations where particles hop between grid cells—these are whole-number balances. The rules conserve mass and account exactly for changes in momentum, including momentum supplied by external forces.

**Physical laws are local rules.** At each step, a cell's new state is determined by nearby cells and the applicable physical law. Particles travel, collide and exchange momentum according to those rules.

**Time advances in steps.** In the ordinary simulation mode, a **block** (one recorded step of the simulation's history) captures a step of the universe's evolution. A **cryptographic fingerprint** (a short code computed from the data that changes if even one bit changes) commits to the resulting state, allowing another computer to check the calculation.

**Information has a speed limit.** Because each update only reaches neighboring cells, a distant event cannot immediately affect another part of the universe. This creates a **light cone**: the set of earlier events that could influence a particular place and time. This computational speed limit is separate from the measured propagation speed of any simulated physical wave.

**The world can be computed on demand.** The initial universe is generated reproducibly from a **seed** (a starting number that generates the entire initial state). Instead of starting with a **singularity** (an infinitely dense starting point, as in standard Big Bang cosmology) or calculating every part of the world, we can calculate only the region of the past light cone needed to answer an observation.

**Computing the physics is the work.** Rather than spending computation on unrelated hash puzzles, participating computers would calculate regions of the simulation. Their results can be checked by repeating selected calculations after the workers have committed to their answers. Rewards, penalties, communication and verification all have costs, and dishonest results can sometimes escape detection.

**Quantum processors have a potential role.** Some quantum systems become increasingly difficult to simulate classically as their size grows. We are building **quantum contracts**—automatic ledger rules that accept and check results from a quantum processor—so a quantum processor's measurements can contribute to the simulation. Our current experiments are small enough to check classically, and no quantum computational advantage has been demonstrated.

*Figure: The grid is drawn square for simplicity. The implemented fluid model uses a hexagonal arrangement of neighboring cells.*

Details: Appendix E, section 1 (How the universe works)

### What has been built?

We distinguish between results **demonstrated** (tested on the stated system), experiments that failed their **registered** predictions (predictions and analysis rules committed in advance before the data existed, so they cannot be tuned afterward), **simulation-only** evidence (tested in a modelled environment, not on the real thing), **frozen** experiments awaiting execution (fixed test protocols that cannot be edited while results are pending), and **open** problems (not yet established or not built).

In plain words, independent programs already reproduce the classical fluid ledger's block fingerprints with exact conservation checks, sound speed and directional behavior match tested predictions, and driven fluid flow runs inside the ledger. The CPU implementation can also compute a requested region without evolving the entire world, reduces state-storage growth under specified conditions, and includes an interactive browser explorer. On quantum hardware, a quantum walk passed its position-distribution tests on IBM Fez and IBM Kingston, while a phase-sensitive test passed on Fez and failed on Kingston.

At the same time, two registered fluid predictions—about how viscosity grows with wavelength and how long-lived stress correlations depend on box size—were not confirmed and remain part of the scientific record. The reward-and-penalty system has run only in simulations and between processes on one machine, and the quantum block has run only with synthetic counts rather than real quantum-processor measurements. A registered Schwinger-model experiment is frozen awaiting hardware execution, and large-scale GPU runs, a full 3D universe, realistic electromagnetism and gravity, independent multi-machine networks, observer accounts, and remaining fluid puzzles are still open.

Details: Appendix E, section 1 (What has been built?)

### Why build it?

The immediate goal is an understandable, reproducible physics simulator. Anyone should be able to inspect its rules, repeat its experiments and discover where its predictions succeed or fail.

The longer-term goal is a system in which independent computers can contribute useful simulation work without requiring everyone to trust their calculations.

The ledger does not make the simulated physics more accurate by itself. Its contribution is to make the calculations, their history and the rules for checking them explicit.

The following sections describe how the simulation works. Section 9 explains its scientific limitations, section 9.5 summarizes the questions our experiments can answer, and section 11 describes the remaining research. A glossary and technical appendices provide additional detail.

Details: Appendix E, section 1 (Why build it?)

---

## 2. Why a ledger at all?

Physics simulations do not need blockchains. So it is fair to ask what the ledger adds. Four real things:

1. **Verifiability.** Every **tick** (one step of simulation time) has a state fingerprint. Anyone can replay from **genesis** (the initial starting state of the simulation) and confirm the result, or check one region without trusting whoever computed it.
2. **Distributed, untrusted compute.** A ledger with **audit** rules (checks that verify a worker's calculation) is intended to let untrusted machines contribute compute, with probabilistic detection, economic penalties and repair. So far this is tested in simulation and between processes on one machine; deployment on independent machines is unverified (section 6.2).
3. **Provenance.** Every experiment (seed, rule set, version) is permanently recorded, so results are reproducible.
4. **A good teaching metaphor.** Accounts, balances, transactions and **contracts** (rules the ledger runs automatically—here, laws of physics) are familiar to many people; mapping them to cells, particles, interactions and laws makes physics concepts concrete.

What the ledger does **not** add: any extra physical accuracy. A plain simulation with checkpoints and **hashes** (short cryptographic fingerprints of data) would give items 1 and 3; the ledger framing matters mainly for items 2 and 4. Everything below is chosen so the ledger costs as little as possible.

Details: Appendix E, section 2

---

## 3. Space, time and accounts

*In plain words: space is a grid, every grid cell is an account, and time moves in steps. We can either advance the whole grid one step at a time (box mode) or work backwards from one observer and compute only what that observer could have seen (cone mode). Nothing in this section needs physics beyond "signals travel at most one cell per step".*

### 3.1 The lattice

* A **lattice** (a regular grid of points or cells) with integer coordinates. Spacing is one unit; one tick is one unit of time; the maximum signal speed is c = 1 cell per tick (nothing can travel faster than one grid cell per step).
* Prototypes use 2D first (easier to see and debug), then 3D.
* **A grid has preferred directions; real space does not.** On a square or cubic grid a signal travels faster along some directions than along others. The cure is to choose rules whose large-scale behaviour is the same in every direction, such as the hexagonal grid we use in 2D, and then to measure the bias that is left instead of assuming it away.
* **The speed limit is not the speed of light.** Only one speed is exact here: nothing can travel more than one cell per tick. The speed at which simulated waves actually move is a different thing, depends on their wavelength and direction, and has to be measured. Nothing in this project shows that a lattice underlies real spacetime.

Details: Appendix E, section 3.1

### 3.2 Cell accounts

* Each cell has a deterministic, keyless address derived from its coordinates. Nobody can sign for a cell; only contracts change it. This answers "how do space-time coordinates become wallets": they are **contract accounts** (accounts controlled solely by automatic rules rather than a person's key), not user wallets.
* Each cell holds a small fixed record of particle counts (**occupation numbers**, meaning 0 or 1 particle in each velocity slot) and field values stored as **fixed-point integers** (fractions stored as whole numbers with an agreed scale so every machine rounds identically).

Details: Appendix E, section 3.2

### 3.3 Where do people's keys fit? (seed phrase vs public key)

**Locations derive from public keys, never from seed phrases or private keys.** A **seed phrase** (the secret recovery words for a cryptographic key) or **private key** (the secret code used to sign actions) must never leave its owner, so nothing public may depend on a **public key's** secret counterpart. (A **public key** is the shareable identifier derived from a private key.)

People's keys become **observer accounts**:

* A user's **home cell** is derived from their public key mapped onto the lattice. Your observer "lives" there.
* An observer can sign requests to render (compute) the region around their home cell, earn credit for verified work, and own the results of experiments they launched (a seed and rule set).
* Anyone can generate keys until one lands where they like ("grinding"). That is harmless only if a home cell grants **no special power** over the cells near it. It must stay that way.

Details: Appendix E, section 3.3

### 3.4 Time

* In **box mode** (evolving the entire finite grid one step at a time), each block equals one tick. A block records the **parent hash** (the fingerprint of the immediately preceding block), tick number, rule-set version, the **state root** (one master fingerprint summarizing all cell states) after the tick, and the list of workers, **commitments** (fingerprints locked in before results are checked) and audits.
* Cells that did not change are not rewritten (empty space is cheap).

Details: Appendix E, section 3.4

### 3.5 Box mode and cone mode (new in v0.2)

The ledger has two ways to run, and they answer "what is a block?" differently:

* **Box mode:** The universe is a finite box (with walls or wrap-around edges), every cell is computed at every tick, and a block is one global tick (simplest to audit).
* **Cone mode:** The universe is an unbounded lattice defined everywhere by the seed, only the past light cone needed to answer a query for a target region at a given tick is computed, and a block is a batch of verified **claims** containing the seed, rule set, region, tick, and a **Merkle root** (a single short hash that fingerprints an entire layer of cells so any single cell can be proven with a short path of hashes) for **every tick layer** of the cone, from genesis to the target tick (the "infinite cosmos").

**How a cone claim is checked.** A worker that computes a cone publishes a fingerprint of every time layer on the way, not only of the final region. An auditor can then check any single cell from the layer just before it, exactly as in box mode, instead of recomputing the whole cone back to the start. To save hashing, a claim may fingerprint only every few layers. One built-in test runs on every code change in 2D: a region computed through a cone must equal, bit for bit, the same region taken from a full box run.

Details: Appendix E, section 3.5

---

## 4. Tokens: what matter is made of

*In plain words: what sits in a cell is a small set of whole numbers, and each level of physics is a rule for moving those numbers between neighbouring cells. Level 1 is a toy gas whose particles hop and collide; averaged over many cells it flows like a real fluid, and we measure how closely (sound speed, stickiness, slow correlations) against textbook theory. Where our own predictions failed, the section says so. Level 2 (light and gravity) is barely started. Level 3 (quantum) uses a real quantum computer for small demonstrations. A reader who only wants the outcome can read the bold status words and skip the numbers.*

Start with the simplest token physics that is known to produce real physics with **exact** conservation, then climb.

### 4.1 Level 1: lattice-gas tokens (fluid physics)

**Lattice gas automata** (grid models where discrete particles hop between neighbouring cells and collide by local rules) are almost exactly "tokens moving between neighbouring wallets": each cell holds 0 or 1 particle in each of a few velocity channels. Each tick has two pure, local steps:

1. **Collide:** inside a cell, particles swap channels by fixed rules that conserve particle count and momentum.
2. **Stream:** each particle moves to the neighbour its channel points at.

Mass and momentum are conserved exactly as integers. We chose the **FHP** model on a **hexagonal** lattice with six channels (rather than the earlier square-grid **HPP** model, which breaks directional symmetry and introduces unphysical extra conserved totals). FHP reproduces standard fluid flow equations (**Navier-Stokes equations**) on a large scale, subject to known limits: slight departures from **Galilean invariance** (the principle that physics looks the same in any steadily moving viewpoint), statistical noise requiring averaging, and modest turbulence levels (**Reynolds numbers**).

**What we measured, in plain terms** (every line is a prediction committed before its data; full numbers and protocols are in Appendix E):

* **Sound speed and direction (demonstrated):** Sound travels at the predicted speed (about 0.707 cells per tick) and behaves identically in every direction within a quarter of a percent.
* **Base stickiness/viscosity (demonstrated; excess open):** The gas is about 6% stickier than the textbook **Boltzmann calculation** (the standard theoretical method assuming colliding particles are uncorrelated). That sits inside the contract's tolerance, though the 6% excess itself remains unexplained (open).
* **Directional stickiness (demonstrated):** Stickiness depends on wave direction relative to the grid as calculated.
* **Cross-check by channel flow (demonstrated after one failed batch):** Measuring stickiness via flow down a channel agrees with decaying waves, after an initial wider-channel test failed its registered prediction and a registered re-run succeeded.
* **Growth of stickiness with wavelength (registered failure):** Stickiness did not keep growing with **wavelength** (the distance between wave crests) at the predicted rate; doubling the wavelength once more left viscosity nearly flat.
* **Extra lattice totals (demonstrated):** Three extra grid-artifact totals conserved by this lattice (**staggered momenta**, which alternate in sign from row to row) behaved as predicted across all registered tests.
* **Slow stress memory in a fixed box (demonstrated):** In a fixed box, the fluid keeps a slow memory of past stress—a **long-time tail** predicted by **mode-coupling theory** (estimating slow fluid memory from pairs of fading fluid motions)—matching the predicted size within statistical uncertainty.
* **How slow stress memory depends on box size (registered failure):** That memory did not scale with box size as predicted, coming in between about half and two thirds of the prediction, even after rebuilding the prediction from inputs measured directly in the simulation.
* **Forcing as a ledger rule (demonstrated):** A steady **body force** (a push throughout the fluid, like gravity) is applied via reproducible random draws and verified by exact momentum conservation; forged forcing fields were rejected at the forged block.
* **Flow past a disc (demonstrated; turbulence open):** Smooth (**laminar**) flow past a disc keeps particle count and momentum plus obstacle impulse exact in every tick; a swirling **vortex street** requires a much wider disc on a GPU.
* **3D tracks (open):** Full 3D uses two separate tracks: an exact-conservation teaching baseline (**FCHC**, a 24-velocity lattice gas) and a smoother **lattice Boltzmann method** track using wide integer arithmetic with conservative rounding leftovers. Neither conserves kinetic energy collision by collision.

Details: Appendix E, section 4.1

#### 4.1.1 One tick, worked example (new in v0.3)

Each hexagonal cell uses two integer grid coordinates and six fixed neighbour directions. Because 60° angles bring in square roots, velocities are written in the hexagonal grid's own reference arrows so every direction is an exact pair of whole numbers, allowing momentum conservation to be checked without rounding.

* **Collision:** When two particles meet head-on with zero total momentum, a seeded hash picks one of the two rotated outgoing pairs with equal probability, leaving particle count and momentum unchanged.
* **Ledger receipt:** For one cell, a block records its incoming particles, the deterministic random choice after collision, and the particles streamed in from its six neighbours at the next tick. Because a receipt separates the *after-collision* state from the *after-streaming* state, an auditor holding a cell and its six neighbours can recompute that cell in microseconds during a **spot audit** (recomputing a few randomly chosen cells to check a worker).

Details: Appendix E, section 4.1.1

### 4.2 Level 2: fields (light and gravity)

**Status: open.** Nothing here goes beyond experiments in one dimension.

* **Light, Track A (the faithful one):** Uses the standard grid method for electromagnetic waves (the **Yee scheme**, which updates electric and magnetic fields on staggered grid positions) in whole-number arithmetic so every machine agrees. Whether its energy stays bounded in 2D is not yet tested and may fail. In 1D, switching from biased rounding (which caused an energy drift of up to 46%) to unbiased rounding kept energy within about 0.1% over 100,000 ticks—encouraging, but no proof for 2D.
* **Light, Track B (an exact baseline):** A simpler rule that only moves and swaps whole numbers between cells. It conserves energy exactly forever, but a pulse never spreads or interferes—a ledger test bed, not a model of light.
* **Gravity (a toy, 3D only):** A finite-speed field reproducing Newton's law for slow bodies in weak fields. It is not **general relativity** (Einstein's theory of curved spacetime): it gets the bending of light and several other effects wrong, and every demo will show one known failure next to its results.

If Track A fails we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide a drift by rescaling the fields.

Details: Appendix E, section 4.2

### 4.3 Level 3: quantum tokens

#### The quantum block in one minute

Imagine a group of friends picking a movie by rolling a public 10-sided die at noon—nobody can rig the die.

In a **quantum block**, a small quantum region is ready to take its next step using quantum measurement counts. First, the producer makes a **commit**: they lock in a cryptographic fingerprint of their measurement results before the die is rolled. Next, a **public random number** (like that noon die roll) is published for everyone to see. Then comes the **reveal**: the producer shows the measurement data matching their earlier commit.

Why does **withdrawing no longer help**? In older versions, if a roll picked a movie a producer disliked, they could call "do-over" (recording a failure and keeping the old state) and try again. In the newer chain-3 design, backing out gives no advantage because the next state is set by the locked commit, public random number, and current state—even a recorded failure applies that same move (marked unverified).

What is the **backdating hole**? If a producer can post their commit *after* the public random number is already out, they can test many candidate results in secret until one lines up with the number they want, turning a fair draw into a rigged one until timestamp proofs are checked.

---

#### Two worked examples before the rules

**Example 1: One quantum block, step by step (no physics required).**

1. **Prepare:** Start with a small 4-site region in a known classical state—which sites hold charged particles and how the electric field is arranged between them. Load a fixed quantum circuit that evolves that state for one step.
2. **Measure:** Run the circuit repeatedly on a quantum processor (or simulator) to collect bitstring outcomes. Group those counts into a **histogram** (a bar-chart table counting how many times each outcome appeared).
3. **Commit:** Before seeing any random draw, hash the histogram into a short cryptographic digest and publish that commitment so the producer cannot swap in different counts later.
4. **Draw a public random number:** Wait for a **public beacon** (an external, unpredictable public random number source that nobody controls) to publish a fresh random value.
5. **Reveal and check:** Reveal the histogram. The validator checks that it matches the committed digest, matches the expected quantum probabilities within tolerance, and conserves total charge.
6. **Advance and write to the ledger:** Using the exact mathematical quantum weights and the public random number, the validator selects one specific classical outcome as the region's next state, writes the block (current state, commitment, beacon value, revealed histogram, and chosen next state) to the ledger, and uses that classical state to prepare the next block.

**Example 2: The backdated-commit attack, step by step.**
Suppose a dishonest producer wants a specific outcome whose fair probability is 0.25 (1 in 4). If the block format checks the commit digest and the beacon value, but does not verify *when* the commit was published inside the checked bytes:

1. The producer waits until the public random number is already published.
2. Knowing the public random number in advance, the producer generates several different candidate measurement histograms offline that still pass the tolerance check.
3. For each candidate, the producer computes which next state the selection rule will pick when paired with that already-known public random number, then publishes the commit for whichever candidate lands on the desired target.
4. Tested through the real chain code, the probability of landing on the chosen outcome rises from **0.25** (1 candidate) to **0.66** with **4** candidates and **0.99** with **16** candidates—and the steered block is still marked as verified.

---

Ordinary particles in a classical simulation have definite states. Quantum particles behave differently: before measurement, their possible states can combine and interfere like waves. **Bell's theorem** shows that classical local hidden-variable rules cannot reproduce all quantum correlations, though local quantum update rules are allowed and **quantum entanglement** cannot send signals faster than light.

* **Quantum walk (demonstrated on position; mixed on phase):** A **quantum walker** explores multiple paths whose wave-like **amplitudes** interfere. Registered position-distribution tests passed on both IBM Fez and IBM Kingston. A stricter phase-sensitive test checking **interference contrast** (wave alignment across paths) passed on IBM Fez and **failed on IBM Kingston** (which missed its closeness threshold on the shortest circuit). Neither run proves **quantum computational advantage**, since classical computers can easily simulate 3 to 4 **qubits**.
* **Schwinger model (frozen awaiting hardware):** A 1D line model of charged quantum particles and their electric field, computed with exact fractions. The hardware test plan is locked (frozen) and filters results to the **charge-neutral sector**—meaning we keep only runs where positive and negative charges balance out to zero, like checking a balanced ledger sheet where every +1 charge has a matching −1 charge. Matching after keeping only zero-charge runs is not the same as matching every possible measurement.
* **Advancing the simulator with quantum blocks (simulation only; not yet safe for hardware):** A quantum-block rule now steps a small zone forward using a submitted histogram. In software, it has run using synthetic (fake) histograms, but **no hardware measurement has yet advanced a region**. To prevent a supplier from rigging which outcome gets picked (**steering**), the latest rule makes the measurement **license the step rather than choose it**—like showing a valid ticket to board a train whose destination is already picked by a public lottery, rather than letting the passenger steer the train: the measurement histogram only proves the machine obeyed quantum rules (pass/fail), while the public random number and exact mathematical weights choose the next state.
* **Why chain 3 is still not safe for hardware:** While chain 3 closes the **abort-and-retry** loophole (where a supplier logs a failure to get a do-over), its checked bytes still do not verify *when* a commit was published. Until a signed, checkable timestamp receipt is built into the block bytes to close the backdating hole shown in Example 2, **no quantum processor time will be spent on a quantum block**.

Details: Appendix E, section 4.3

#### 4.3.1 What is a quantum block?

Imagine a small region of the simulated universe containing charged particles. Its current state tells us where those particles are and how its electric field is arranged.

A quantum processor can be asked to evolve that region according to a specified quantum law. Repeating the experiment produces a histogram showing how often each possible outcome was measured.

A quantum block holds that count table and data to verify it. The checker compares measured counts to the preset prediction, checks pass rules, and uses a fixed rule to pick the next state.

The selected state fixes the matter balances and electric field. Charge conservation is checked exactly.

Without an accepted measurement record, the main checker cannot move the region forward, making the measurement part of how the simulation runs rather than a side note.

The current implementation has demonstrated this process using synthetic measurements. Hardware-driven advancement has not yet been demonstrated.

There is an important limitation. A validator can establish that the record is internally consistent, satisfies the registered arithmetic and selects the claimed successor. It cannot establish from those bytes alone that a physical quantum processor generated the measurements.

A cheater could fake a passing count table or nudge the next state under older rules. Under rule 3, counts only pass or fail while a public random source picks the next state from exact target weights, so shaping a passing table adds no nudge. Retrying after failure is a separate issue chain 3 aims to fix.

A 4-site region is small enough for a regular computer to solve exactly, so passing counts do not prove quantum speedup.

At each block edge the quantum region is measured into a classical state to set up the next step, rather than staying a continuously coherent quantum world.

Details: Appendix E, section 4.3.1

### 4.4 Fungible and non-fungible matter

* Fields and fluids are **fungible** balances per cell (meaning identical units are interchangeable, like ordinary coins or ERC-20 tokens).
* Optionally, individual **tracer particles** (marked particles used to follow a path through a flow) can be **non-fungible** (individually tracked with a unique identity, like NFTs) so learners can follow "one atom" through the simulation. In a lattice gas, identical particles in a collision are interchangeable, so a tracer's path is a labelling convention we choose, not something physics fixes.

Details: Appendix E, section 4.4

---

