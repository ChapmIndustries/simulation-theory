I cannot open or write to Google Drive from here; here is the complete deliverable in this chat for Claude to save to Drive.

---

# (A) MAIN TEXT (Sections 1 to 4)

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

# (B) Appendix E: Details for Checkers

### Section 1: The idea in one page

* **Cross-references (Why build it?):** Section 9 explains its scientific limitations, section 9.5 summarizes the questions our experiments can answer, and section 11 describes the remaining research. A glossary and technical appendices provide additional detail.

#### For checkers (Status summary table)

| Status | What we know |
| --- | --- |
| **Demonstrated** | Independently written programs reproduce the classical lattice-gas ledger's block fingerprints. Conservation checks are exact. Sound propagation and its directional behavior agree with tested predictions. Driven fluid flow runs inside the ledger. |
| **Demonstrated** | The CPU implementation can calculate a requested region without evolving the entire world. Under specified conditions, its state-retention method reduces how quickly stored data grows. An interactive browser explorer demonstrates the underlying ideas. |
| **Demonstrated on quantum hardware** | A quantum walk passed its registered position-distribution tests on IBM Fez and IBM Kingston. A phase-sensitive test passed on Fez but failed on Kingston. |
| **Registered failure** | Predictions concerning the growth of viscosity with wavelength and the dependence of long-lived stress correlations on box size were not confirmed by their registered tests. These failures are part of the scientific record. |
| **Simulation only** | The proposed system for rewarding useful computation and penalizing dishonest results has been tested in simulations and between processes on one machine. Its economic results depend on assumed costs and rewards. |
| **Simulation only** | A quantum block now uses measurement counts to advance a quantum region's state. The implementation has been exercised with synthetic counts, not measurements from a quantum processor. |
| **Frozen** | A registered experiment for charged quantum matter and its electric field, based on the Schwinger model, awaits hardware execution. |
| **Open** | Large-scale GPU computation, a fully developed three-dimensional universe, realistic electromagnetic and gravitational dynamics, a network of independent participating machines, observer accounts and unresolved questions about fluid behavior. |

### Section 2: Why a ledger at all?

* **Deployment status:** Deployment on independent machines is unverified (section 6.2).

### Section 3: Space, time and accounts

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

#### Section 3.5: Box mode and cone mode (new in v0.2)

* **Technical detail:** Appendix C.

|  | **Box mode** | **Cone mode** |
| --- | --- | --- |
| Universe | Finite box (walls or wrap-around edges) | Unbounded lattice, defined everywhere by the seed |
| What is computed | Every cell, every tick | Only the light cone needed to answer a query "region R at tick t" |
| What a block is | One global tick | A batch of verified **claims**: (seed, rule set, region, tick, and a Merkle root for **every tick layer** of the cone, from genesis to tick t) |
| Used in | Phases 1 and 3 (simplest to audit) | Phase 2 onward (the "infinite cosmos") |

### Section 4: Tokens: what matter is made of

#### Section 4.1: Level 1: lattice-gas tokens (fluid physics)

* **Historical variants & contract specification:**
* **HPP** (Hardy, Pomeau, de Pazzis, 1973) uses a square lattice.
* **FHP** (Frisch, Hasslacher, Pomeau, 1986) uses a hexagonal lattice with six channels.
* A hexagonal lattice is necessary but not sufficient: the contract must fix the variant (six moving channels, with or without a rest channel), every collision case, the wall rule, the random tie-breaking and the order of collide and stream, and fluid behaviour must be confirmed by measured transport coefficients, not by pretty vortices.
* The sound speed is $1/\sqrt{2}$ lattice units per tick for the six-channel model without rest particles in the low-speed, small-amplitude limit; with a rest channel it depends on density. It is a good check only once the variant, density and measurement protocol are fixed (roadmap Phase 1).


* **Measurement protocol & references:** Every line below is a prediction committed before its data; density 1/4; the full account with methods and references is in appendix A.
* **Run records for forced channel chain:** `runs/2026-12-12_forced_channel_chain.md`, `runs/2026-12-12_forced_chain_c_replication.md`.

| Question | Answer | Numbers | Status |
| --- | --- | --- | --- |
| Does sound travel at the predicted speed, the same in every direction? | Yes | 0.7078 ± 0.0013 cells per tick against 0.7071 predicted; directions differ by 0.25% | demonstrated |
| Is the gas as "sticky" (viscous) as the textbook calculation says? | Nearly: it is about 6% stickier, and the excess is real | 0.692 ± 0.011 in the first test, levelling off near 0.704 at long wavelength, against 0.665 from the textbook (Boltzmann) calculation; inside the contract's tolerance | demonstrated; the excess itself is unexplained (open) |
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
* **Lattice Boltzmann method:** D3Q19 or D3Q27 velocity sets; d'Humières et al. 2002 is the standard reference for the multiple-relaxation-time version. **[Open question 3]**



#### Section 4.1.1: One tick, worked example (new in v0.3)

* **Addresses & display coordinates:** Each cell has integer axial coordinates `(q, r)` (two integer grid axes tilted at 60° to match a hexagonal tiling); its position on screen is `(q + r/2, √3 r/2)`, used only for display. The six neighbours are at offsets `(1, 0)`, `(0, 1)`, `(−1, 1)`, `(−1, 0)`, `(0, −1)`, `(1, −1)`, in that fixed channel order, so channel `i + 3 (mod 6)` is the opposite of channel `i`. The ledger address is `hash(version, q, r, layer)` with a fixed integer encoding; the GPU stores cells in a plain array, and the hash is only an identifier. 3D gets its own scheme rather than a `z = 0` tacked onto this one.
* **Integer momentum basis vectors:** The six FHP velocities point at 60° steps, so their x and y components involve $\sqrt{3}$ and cannot be stored exactly as integers. Writing every vector in the lattice's own basis `e1 = (1, 0)` and `e2 = (1/2, √3/2)` makes the six velocities `e1`, `e2`, `e2 − e1`, `−e1`, `−e2`, and `e1 − e2`, which in `(e1, e2)` coordinates are the integer pairs `(1, 0)`, `(0, 1)`, `(−1, 1)`, `(−1, 0)`, `(0, −1)`, `(1, −1)`.
* **Exact collision tuples:**
* Head-on pair `(1, 0) + (−1, 0)` has momentum `(0, 0)` and rotates to `(0, 1) + (0, −1)` or `(−1, 1) + (1, −1)` (both `(0, 0)`), chosen by `hash(seed, tick, cell)`. Re-run with the lattice rotated by 60° to check that no direction is favoured.
* Symmetric triple `(1, 0) + (−1, 1) + (0, −1) = (0, 0)` rotates to `(0, 1) + (−1, 0) + (1, −1) = (0, 0)`.


* **Ledger receipt example:**
* `"cell A at tick t held channels {0, 3}; collision rule FHP-I v1, random bit from hash(seed, t, A) = 1, gives channels {1, 4}; streaming sends channel 1 to neighbour A + e2 and channel 4 to A − e2; cell A at tick t + 1 holds whatever its six neighbours streamed into it."`
* Spot audit reference: section 6.2.



#### Section 4.2: Level 2: fields (light and gravity)

* **Technical detail:** Appendix C; **[Open questions 4 and 5]**.
* **Energy flows:** Charged and massive tokens source these fields; fields push tokens. Energy flows between the two must balance in the ledger.

| Topic | The plan | What we know so far |
| --- | --- | --- |
| Light, Track A (the faithful one) | The standard grid method for light waves (the Yee scheme, 1966), done in whole-number arithmetic so every machine agrees | Whether its energy stays bounded is a test we have not yet run in 2D; it may fail. One 1D experiment found that an apparent energy drift of 14% to 46% per 10,000 ticks came from a biased rounding rule (halves always rounded up). With unbiased rounding the energy stayed within about 0.1% over 100,000 ticks. That is one pulse in one dimension: encouraging, and no proof for 2D |
| Light, Track B (an exact baseline) | A simpler rule that only moves whole numbers between cells and swaps them | It conserves energy exactly, forever, but a pulse never spreads or interferes. It is a test bed for the ledger, not a model of light and not a fallback for Track A |
| Gravity (a toy, 3D only) | A field that spreads at a finite speed and reproduces Newton's law for slow bodies in weak fields | It is not general relativity: it gets the bending of light and several other effects wrong, and every demo will show one known failure next to its results |

#### Section 4.3: Level 3: quantum tokens

* **Bell's theorem assumptions:** Local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes.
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
* Simulated noise runs have happened, but the real quantum-chip test has not run yet, so results are unknown. Estimated to take about 80 seconds of IBM free-plan time.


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
* Schwinger model & quantum-block references: `docs/WHITEPAPER.md`, `docs/ROADMAP.md`, `docs/ROADMAP_EVIDENCE.md`, `runs/2026-12-14_quantum_block_and_checkpoints.md`.
* Selection rules, abort-retry, chain 3, and backdating tests: `src/simtheory/quantum/qblock_select3.py`, `src/simtheory/quantum/qblock_chain3.py`, `experiments/qblock_steering_v3.py`, `experiments/qblock_abort_retry.py`, `experiments/qblock_abort_retry_v3.py`, `experiments/qblock_backdate_v3.py`, `runs/2026-12-15_qblock_abort_retry.json`, `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`, `runs/2026-12-15_qblock_chain3_backdate.md`.
* Next integration registration: `quantum-block-schwinger-four-site-v1`.



#### Section 4.3.1: What is a quantum block?

* All details are present in the main text; no additional unplaced figures or file paths.

#### Section 4.4: Fungible and non-fungible matter

* All details are present in the main text; no additional unplaced figures or file paths.

---

# (C) Glossary

* **Account / wallet:** an entry in the ledger with an address and a balance. Here, each lattice cell is one.
* **Contract:** a rule the ledger runs automatically. Here, a law of physics.
* **Merkle root:** one short hash that fingerprints a whole data set; changing any cell changes it, and you can prove one cell's value with a short path of hashes.
* **Light cone:** the set of places a signal could have reached by a given time.
* **Lattice gas / lattice Boltzmann:** fluid simulations in which particles (or averaged particle counts) hop between grid cells.
* **Fraud proof / bisection:** when two parties disagree on a long computation, they narrow the disagreement down step by step until one tiny step can be checked directly.
* **Viscosity:** how strongly a fluid resists shearing, its "stickiness". In a lattice gas it comes out of the collision rules and can be predicted and measured.
* **Mode coupling / long-time tail:** in a fluid, a disturbance does not die away at once; slow, large-scale motions keep a memory of it. Mode-coupling theory predicts the size of that memory. Our registered tests found less of it than the formula predicts.
* **Propagator:** how one slow motion of the fluid fades with time. An ingredient of the mode-coupling formula, which we first took from theory and then measured.
* **Registered (preregistered) test:** the prediction and the rule for judging it are committed to the repository before the data exist, so the result cannot be tuned afterwards. A registered failure is a prediction that lost such a test.
* **Spot audit / duplicate:** two ways to check a worker: recompute a few of its cells picked at random, or have a second worker redo the whole region.
* **Bond:** a deposit a worker or data source puts up and loses if caught cheating. Here always test tokens, never real money.
* **Optimistic rollup:** a blockchain technique that accepts results first and allows a period in which anyone can prove them wrong; our challenge window is the same idea.
* **One-time (hash) signature:** a signature built only from hashes, where each key may sign once. Simple and checkable by anyone, but large, which is why it dominates the measured costs.
* **Region, tick, halo:** a block of cells given to one worker; one step of time; the one-cell border of neighbouring cells a worker needs as input.
* **Total variation distance:** a number from 0 to 1 saying how different two lists of probabilities are; 0 means identical.
* **Navier-Stokes equations:** the standard equations of fluid flow. A lattice gas obeys them on average, with known flaws.
* **Galilean invariance:** the rule that physics looks the same from a steadily moving viewpoint. Simple lattice gases break it slightly.
* **Reynolds number:** a number saying how turbulent a flow can become; high values need large grids.
* **Boltzmann theory:** the textbook way to compute a gas's properties by assuming that colliding particles are uncorrelated. Our measured stickiness is about 6% above it.
* **Green-Kubo method:** measuring stickiness from the way random stress fluctuations fade in a gas at rest.
* **Wavelength / wavenumber (k):** the size of a ripple; wavenumber is 2π divided by wavelength, so small k means a long ripple.
* **Staggered momenta:** three extra totals conserved by this particular grid and collision rule, which alternate in sign from row to row. An artifact of the lattice.
* **Two-point / four-point correlation:** how the values of a quantity at two (or four) places or times vary together.
* **CI (continuous integration):** tests that run automatically on every change to the code.
* **Golden vectors:** stored inputs with their known correct outputs, used to check that every implementation agrees.
* **Fixed-point numbers:** fractions stored as whole numbers with an agreed scale, so every machine rounds identically.
* **Proof of authority:** a chain in which one trusted machine assembles the blocks. Our starting arrangement.
* **Cartel:** workers that secretly cooperate, so that one checking another proves nothing.
* **Eclipse attack:** feeding a worker false data from every source it listens to.
* **EVM / gas:** Ethereum's built-in computer and its price per operation; far too expensive to run physics on directly.
* **Loopback:** a network connection from a computer to itself; a test over loopback involves only one machine.
* **Postselection / charge-neutral sector:** keeping only the measurement results that satisfy a condition (here, total charge zero—where positive and negative charges balance out like a balanced ledger sheet) and reporting how many were discarded.
* **Schwinger model / Trotter step:** a small model of charged particles and their electric field on a line; a Trotter step is one tick of its evolution, built from a few quantum gates.
* **Qubit / quantum cellular automaton:** a quantum bit; a lattice of qubits updated by local quantum gates.
* **Selection rule (quantum block):** the procedure that turns an admitted measurement histogram into the next state of a small quantum region. Rule 1 allowed full steering; rule 2 allows up to 0.10 bias after a commit-then-reveal; rule 3 makes the histogram only a pass/fail gate ("licensing the step" like a boarding ticket rather than choosing the destination) and draws the successor from the exact Born weights by a public beacon. [docs/ROADMAP.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]
* **Abort-and-retry:** an attack in which a producer records a FAIL that leaves the quantum state unchanged and draws again. Measured to raise a 0.2225 outcome to 0.9385 with ten retries under rule 2. Closed by the chain-3 design in which a FAIL applies the same successor marked unverified. [experiments/qblock_abort_retry.py; runs/2026-12-15_qblock_abort_retry.json]
* **Settlement court:** the accounting module for deposits, rewards and fines. Withdrawn after five faults; repaired draft (round 6) passes 48 tests and catches 34 of 36 planted bugs but is not yet in the running system. [docs/ROADMAP.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

---

# (D) Audit Table of Every Number in the Original Text

| Number / Value | Context in Original Text | Location Now |
| --- | --- | --- |
| `1` | Section 1; "one page"; "one bit"; "one machine" | Main text (Sec 1) |
| `two` | "two registered fluid predictions" | Main text (Sec 1) |
| `3D` | "full 3D universe" | Main text (Sec 1) |
| `9`, `9.5`, `11` | Section 9, section 9.5, section 11 cross-references | Main text (Sec 1) & Appendix E (Sec 1) |
| `2` | Section 2 | Main text (Sec 2) |
| `Four` | "Four real things" | Main text (Sec 2) |
| `1`, `3` | "items 1 and 3" | Main text (Sec 2) |
| `2`, `4` | "items 2 and 4" | Main text (Sec 2) |
| `6.2` | "section 6.2" | Main text (Sec 2) & Appendix E (Sec 2) |
| `3`, `3.1` | Section 3, Section 3.1 | Main text (Sec 3, 3.1) |
| `one`, `c = 1` | "one unit", "one tick", `c = 1 cell per tick` | Main text (Sec 3.1) |
| `2D`, `3D` | "2D first... then 3D", "hexagonal grid we use in 2D" | Main text (Sec 3.1) |
| `1.7` | "by a factor of up to 1.7 either way" | Appendix E (Sec 3.1) |
| `1`, `4` | "Phases 1 and 4" | Appendix E (Sec 3.1) |
| `3.2` | Section 3.2 | Main text (Sec 3.2) |
| `0`, `1` | "occupation numbers (... here 0 or 1)" | Main text (Sec 3.2) & Appendix E (Sec 3.2) |
| `3.3` | Section 3.3 | Main text (Sec 3.3) |
| `3.4` | Section 3.4 | Main text (Sec 3.4) |
| `n` | `block n = tick n` | Appendix E (Sec 3.4) |
| `3.5`, `v0.2` | Section 3.5, `(new in v0.2)` | Main text (Sec 3.5) |
| `two` | "two ways to run" | Main text (Sec 3.5) |
| `1`, `3` | "Phases 1 and 3" | Appendix E (Sec 3.5) |
| `2` | "Phase 2 onward" | Appendix E (Sec 3.5) |
| `2D` | "for 2D it runs on every code change" | Main text (Sec 3.5) |
| `4`, `4.1` | Section 4, Section 4.1 | Main text (Sec 4, 4.1) |
| `1`, `2`, `3` | "Level 1", "Level 2", "Level 3" | Main text (Sec 4, 4.1, 4.2, 4.3) |
| `0`, `1` | "0 or 1 particle" | Main text (Sec 4.1) |
| `1.`, `2.` | "1. Collide", "2. Stream" | Main text (Sec 4.1) |
| `1973` | "HPP (Hardy, Pomeau, de Pazzis, 1973)" | Appendix E (Sec 4.1) |
| `1986`, `six` | "FHP (Frisch, Hasslacher, Pomeau, 1986) uses a hexagonal lattice with six channels" | Main text (Sec 4.1) & Appendix E (Sec 4.1) |
| `1/√2` | "sound speed is 1/√2 lattice units per tick" | Appendix E (Sec 4.1) |
| `1` | "roadmap Phase 1" | Appendix E (Sec 4.1) |
| `1/4` | "density 1/4" | Appendix E (Sec 4.1) |
| `2026-12-12` | File dates in `runs/2026-12-12_...` | Appendix E (Sec 4.1) |
| `0.7078 ± 0.0013`, `0.7071`, `0.25%` | Sound speed & direction measurements | Main text (Sec 4.1: `0.707`, `quarter of a percent`) & Appendix E (Sec 4.1: exact) |
| `6%`, `0.692 ± 0.011`, `0.704`, `0.665` | Base viscosity measurements | Main text (Sec 4.1: `6%`) & Appendix E (Sec 4.1: exact) |
| `+0.040 ± 0.005`, `+0.0375` | Directional viscosity measurements | Appendix E (Sec 4.1) |
| `+0.008 ± 0.014`, `+0.017 ± 0.015`, `−0.001 ± 0.010` | Channel flow cross-check measurements | Appendix E (Sec 4.1) |
| `0.0072 ± 0.0025`, `0.0123 ± 0.0037`, `+0.0004 ± 0.0032` | Viscosity growth with wavelength | Appendix E (Sec 4.1) |
| `three`, `nine`, `2%`, `9.05`, `9.00 ± 0.14` | Extra lattice totals (staggered momenta) | Main text (Sec 4.1: `Three`) & Appendix E (Sec 4.1: exact) |
| `128 × 128`, `1.14 ± 0.24` | Slow stress memory in fixed box | Appendix E (Sec 4.1) |
| `0.71 ± 0.29`, `0.57 ± 0.38`, `0.64 ± 0.27`, `0.51 ± 0.36`, `p = 0.003`, `0.9` | Slow stress memory box-size scaling | Appendix E (Sec 4.1) |
| `3` | "ruleset 3" | Appendix E (Sec 4.1) |
| `Four`, `5,136` | "Four 5,136-block channel chains" | Appendix E (Sec 4.1) |
| `351,000`, `3,000`, `5`, `9` | "351,000 particles", "3,000 ticks", "Reynolds number about 5", "disc about 9 times wider" | Appendix E (Sec 4.1) |
| `two`, `3D`, `4D`, `24` | "two tracks", "3D", "4D lattice with 24 velocities" | Main text (Sec 4.1) & Appendix E (Sec 4.1) |
| `D3Q19`, `D3Q27`, `19`, `27`, `2002`, `3` | Lattice Boltzmann sets, d'Humières et al. 2002, Open question 3 | Appendix E (Sec 4.1) |
| `4.1.1`, `v0.3` | Section 4.1.1, `(new in v0.3)` | Main text (Sec 4.1.1) |
| `60°`, `1/2`, `√3/2`, `3` | Hexagonal angle `60°`, `r/2`, `√3 r/2` | Main text (Sec 4.1.1: `60°`) & Appendix E (Sec 4.1.1: exact) |
| `(1, 0)`, `(0, 1)`, `(−1, 1)`, `(−1, 0)`, `(0, −1)`, `(1, −1)` | Neighbour offsets & basis coordinates | Appendix E (Sec 4.1.1) |
| `i + 3 (mod 6)`, `6` | Opposite channel formula | Appendix E (Sec 4.1.1) |
| `z = 0` | "3D gets its own scheme rather than a z = 0 tacked onto this one" | Appendix E (Sec 4.1.1) |
| `(0, 0)`, `{0, 3}`, `{1, 4}`, `1`, `t`, `t + 1`, `six`, `seven`, `6.2` | Collision tuples, receipt states, 7 input cells, section 6.2 | Main text (Sec 4.1.1: `six`) & Appendix E (Sec 4.1.1: exact) |
| `4.2` | Section 4.2 | Main text (Sec 4.2) |
| `1966` | "Yee scheme, 1966" | Appendix E (Sec 4.2) |
| `2D`, `1D`, `14%`, `46%`, `10,000`, `0.1%`, `100,000` | Light Track A dimensions, drift %, and tick counts | Main text (Sec 4.2: `2D`, `1D`, `46%`, `0.1%`, `100,000`) & Appendix E (Sec 4.2: all) |
| `3D` | "Gravity (a toy, 3D only)" | Main text (Sec 4.2) & Appendix E (Sec 4.2) |
| `4`, `5` | `[Open questions 4 and 5]` | Appendix E (Sec 4.2) |
| `4.3` | Section 4.3 | Main text (Sec 4.3) |
| `10` | "10-sided die" | Main text (Sec 4.3) |
| `3` | "chain-3 design" | Main text (Sec 4.3) |
| `1.`–`6.`, `4` | Example 1 steps 1–6; "4-site region" | Main text (Sec 4.3) |
| `1.`–`4.`, `0.25`, `1`, `4`, `0.66`, `0.99`, `16` | Example 2 steps 1–4 and backdating probabilities | Main text (Sec 4.3) & Appendix E (Sec 4.3) |
| `five`, `3`, `4`, `123` | Quantum walk: 5 circuits, 3 to 4 qubits, 123 two-qubit gates | Main text (Sec 4.3: `3 to 4`) & Appendix E (Sec 4.3: all) |
| `0.029`, `0.113`, `0.071`, `0.149` | Fez and Kingston TVD ranges | Appendix E (Sec 4.3) |
| `1`, `0`, `one-half`, `2`, `3`, `4`, `5` | Contrast scale `1`/`0`, threshold `one-half`, ticks `2, 3, 4, 5` | Appendix E (Sec 4.3) |
| `0.123`, `0.139`, `0.125` | Kingston tick 2 distance & bounds | Appendix E (Sec 4.3) |
| `0.826`, `0.061`, `0.863`, `0.057`, `0.643`, `0.086`, `0.107` | Fez momentum table values | Appendix E (Sec 4.3) |
| `0.773`, `1.021`, `0.763`, `0.097` | Kingston momentum table values | Appendix E (Sec 4.3) |
| `1D`, `17`, `4`, `zero`, `80` | Schwinger model: 1D, 17 checks, 4-site, zero charge, 80 seconds | Main text (Sec 4.3: `1D`, `zero`) & Appendix E (Sec 4.3: all) |
| `6` | "moved 6 blocks forward" | Appendix E (Sec 4.3) |
| `1.`, `2.`, `3.`, `10`, `0.0999`, `0.2217`, `0.3216`, `0.10`, `2026-12-15` | Selection rules 1–3, Rule 2 bias `0.0999`, tolerance `0.10`, date | Appendix E (Sec 4.3) |
| `10`, `0.2225`, `0.9385`, `2,000`, `0.9372`, `500`, `67`, `24` | Abort-retry & Chain 3 test counts | Appendix E (Sec 4.3) |
| `2026-12-12` to `2026-12-15` | Dates in `runs/...` filenames | Appendix E (Sec 4.3) |
| `4.3.1`, `3`, `4` | Section 4.3.1, "rule 3", "chain 3", "4-site region" | Main text (Sec 4.3.1) |
| `4.4`, `20` | Section 4.4, "ERC-20 tokens" | Main text (Sec 4.4) |
| `0`, `1`, `2π`, `6%`, `0.10`, `0.2225`, `0.9385`, `3`, `2`, `5`, `6`, `48`, `34`, `36`, `2026-12-15` | Glossary numbers (TVD, wavenumber, Boltzmann, selection rule, abort-retry, settlement court) | Glossary (Part C) |

---

# (E) Self-Score as the Newcomer

* **Whole score:** **8/10**
* **What is still in the way of a 9:**
1. **Section 4.1 is still a long bullet list of 11 distinct fluid findings.** Even with the error bars moved to Appendix E, a first-time reader hits 11 consecutive bolded outcomes ("Sound speed...", "Base stickiness...", "Directional stickiness...", "Cross-check...", "Growth of stickiness...", "Extra lattice totals...", "Slow stress memory...", "How slow stress memory...", "Forcing...", "Flow past a disc...", "3D tracks...") before reaching the worked example. Grouping them into three short buckets (*What matched*, *What failed*, *What is still open*) would make Section 4.1 scan in half the time.
2. **Section 4.3 and Section 4.3.1 repeat each other.** Section 4.3 ("The quantum block in one minute" + Example 1 + the main bullets) already explains what a quantum block is, how it advances, and why synthetic histograms were used; Section 4.3.1 then restates the same explanation from scratch. Merging 4.3.1 into the opening of 4.3 would eliminate that double-read.
3. **A few terms still appear slightly before their glosses** (for example, `contracts` in Section 1 before Section 2, and `viscosity` in Section 1 before Section 4.1), and the main text still references "section 6.2" and "sections 9, 9.5, and 11" which are not included in this extract.
