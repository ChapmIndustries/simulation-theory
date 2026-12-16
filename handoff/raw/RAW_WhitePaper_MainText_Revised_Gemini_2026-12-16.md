```markdown
# Ledger Universe: building a universe one rule at a time (sections 1 to 4)

## 1. The idea in one page

What would happen if we built a simulated universe using some of the principles behind a **blockchain** (a shared, tamper-evident record book where each new page links to the previous one by a cryptographic fingerprint)?

Chris's starting observation was that our universe behaves locally. Information takes time to travel, and distant events cannot instantly affect what happens here. A computer simulation can reproduce this feature by allowing each part of its world to interact only with its immediate surroundings.

Ledger Universe builds on that observation. Its purpose is to explore physics, teach how physical laws work, and investigate whether different computers can reliably share the work of running a simulation.

It is not a claim that our own universe is a computer simulation.

### How the universe works

**Space consists of accounts.** Imagine a grid covering the simulated world. Each cell has an address and holds information about the matter inside it, much like an account holds a balance. Nobody owns these accounts; they are parts of the simulated universe.

**Matter consists of balances.** A cell records how many particles it contains and which directions they are moving. For the **lattice-gas** rules we have implemented—fluid simulations where particles hop between grid cells—these are whole-number balances. The rules conserve mass and account exactly for changes in momentum, including momentum supplied by external forces.

**Physical laws are local rules.** At each step, a cell's new state is determined by nearby cells and the applicable physical law. Particles travel, collide, and exchange momentum according to those rules.

**Time advances in steps.** In the ordinary whole-grid simulation mode, a **block** (one recorded step of the simulation's history) captures a single step of the universe's evolution; in an on-demand regional mode, a block instead bundles verified claims covering a region's history. A **cryptographic fingerprint** (a short code computed from the data that changes if even one bit changes) commits to the resulting state, allowing another computer to check the calculation.

**Information has a speed limit.** Because each update only reaches neighboring cells, a distant event cannot immediately affect another part of the universe. This creates a **light cone**: the set of earlier events that could influence a particular place and time. This computational speed limit is separate from the measured travel speed of any simulated physical wave.

**The world can be computed on demand.** The initial universe is generated reproducibly from a **seed** (a starting number that generates the entire initial state). Instead of starting with a **singularity** (an infinitely dense starting point, as in standard Big Bang cosmology) or calculating every part of the world at every step, we can compute backward from a chosen observation and calculate only the narrowing triangle of earlier cells (the past light cone) that could have affected it.

**Computing the physics is the work.** Rather than spending computation on unrelated hash puzzles, participating computers—called **workers**—would calculate regions of the simulation. Their results can be checked by repeating selected calculations after the workers have locked in their answers. Rewards, penalties, communication, and verification all have costs, and dishonest results can sometimes escape detection.

**Quantum processors have a potential role.** Some quantum systems become increasingly difficult to simulate on ordinary computers as their size grows. We are building **quantum contracts**—automatic ledger rules that accept and check results from a quantum processor—so a quantum processor's measurements can contribute to the simulation. Our current experiments are small enough to check on ordinary computers, and no quantum computational advantage has been demonstrated.

*Figure: The grid is drawn square for simplicity. The implemented fluid model uses a hexagonal arrangement of neighboring cells.*

Details: Appendix E, section 1 (How the universe works)

### What has been built?

We distinguish between results **demonstrated** (tested on the stated system), experiments that failed their **registered** predictions (predictions and analysis rules committed in advance before the data existed, so they cannot be tuned afterward), **simulation-only** evidence (tested in a modeled environment, not on the real thing), **frozen** experiments awaiting execution (fixed test protocols that cannot be edited while results are pending), and **open** problems (not yet established or not built).

In plain words, independent programs already reproduce the classical fluid ledger's block fingerprints with exact conservation checks, sound speed and directional behavior match tested predictions, and driven fluid flow runs inside the ledger. The ordinary-processor implementation can also compute a requested region without evolving the entire world, reduces state-storage growth under specified conditions, and includes an interactive browser explorer. On real quantum processors, a basic quantum movement test passed its position-distribution checks on two machines, while a stricter wave-alignment test passed on one processor and failed on the other.

At the same time, two registered fluid predictions—about how fluid stickiness grows with wave spacing and how long-lived stress memory depends on box size—were not confirmed and remain part of the scientific record. The reward-and-penalty system has run only in simulations and between processes on one machine, and the quantum block has run only with synthetic counts rather than real quantum-processor measurements. A registered 1D model of charged quantum particles is frozen awaiting hardware execution, and large-scale graphics-processor runs, a full 3D universe, realistic electromagnetism and gravity, independent multi-machine networks, observer accounts, and remaining fluid puzzles are still open.

Details: Appendix E, section 1 (What has been built?)

### Why build it?

The immediate goal is an understandable, reproducible physics simulator. Anyone should be able to inspect its rules, repeat its experiments, and discover where its predictions succeed or fail.

The longer-term goal is a system in which independent computers can contribute useful simulation work without requiring everyone to trust their calculations.

The ledger does not make the simulated physics more accurate by itself. Its contribution is to make the calculations, their history, and the rules for checking them explicit.

The following sections describe how the simulation works. Section 9 explains its scientific limitations, section 9.5 summarizes the questions our experiments can answer, and section 11 describes the remaining research. A glossary and technical appendices provide additional detail.

Details: Appendix E, section 1 (Why build it?)

---

## 2. Why a ledger at all?

Physics simulations do not need blockchains. So it is fair to ask what the ledger adds. Four real things:

1. **Verifiability.** Every **tick** (one step of simulation time) has a state fingerprint. Anyone can replay from **genesis** (the initial starting state of the simulation) and confirm the result, or check one region without trusting whoever computed it.
2. **Distributed, untrusted compute.** A ledger with **audit** rules (checks that verify a worker's calculation) is intended to let untrusted machines contribute compute, with probabilistic detection, economic penalties, and repair. So far this is tested in simulation and between processes on one machine; deployment on independent machines is unverified (section 6.2).
3. **Provenance.** Every experiment (seed, rule set, version) is permanently recorded, so results are reproducible.
4. **A good teaching metaphor.** Accounts, balances, transactions, and **contracts** (rules the ledger runs automatically—here, laws of physics) are familiar to many people; mapping them to cells, particles, interactions, and laws makes physics concepts concrete.

What the ledger does **not** add: any extra physical accuracy. A plain simulation with checkpoints and **hashes** (short cryptographic fingerprints of data) would give items 1 and 3; the ledger framing matters mainly for items 2 and 4. Everything below is chosen so the ledger costs as little as possible.

Details: Appendix E, section 2

---

## 3. Space, time and accounts

*In plain words: space is a grid, every grid cell is an account, and time moves in steps. We can either advance the whole grid one step at a time (box mode) or work backwards from one observer and compute only what that observer could have seen (cone mode). Nothing in this section needs physics beyond "signals travel at most one cell per step".*

### 3.1 The lattice

- A **lattice** (a regular grid of points or cells) with integer coordinates. Spacing is one unit; one tick is one unit of time; the maximum signal speed is c = 1 cell per tick (nothing can travel faster than one grid cell per step).
- Prototypes use 2D first (easier to see and debug), then 3D.
- **A grid has preferred directions; real space does not.** On a square or cubic grid, a signal travels faster along some directions than along others. A hexagonal grid in 2D reduces that directional bias far more than a square grid so large-scale behavior looks the same in every direction, and we then measure whatever small directional bias remains instead of assuming it away.
- **The speed limit is not the speed of light.** Only one speed is exact here: nothing can travel more than one cell per tick. The speed at which simulated waves actually move is a different thing, depends on their **wavelength** (the distance between wave crests) and travel direction, and has to be measured. Nothing in this project shows that a lattice underlies real spacetime.

Details: Appendix E, section 3.1

### 3.2 Cell accounts

- Each cell has a deterministic, keyless address derived from its coordinates. Nobody can sign for a cell; only contracts change it. This answers "how do space-time coordinates become wallets": they are **contract accounts** (accounts controlled solely by automatic rules rather than a person's key), not user wallets.
- Each cell holds a small fixed record of particle counts (**occupation numbers**, meaning 0 or 1 particle moving along each allowed direction out of that cell) and field values stored as **fixed-point integers** (fractions stored as whole numbers with an agreed scale so every machine rounds identically).

Details: Appendix E, section 3.2

### 3.3 Where do people's keys fit? (seed phrase vs public key)

**Locations derive from public keys, never from seed phrases or private keys.** A **seed phrase** (the secret recovery words for a cryptographic key) or **private key** (the secret code used to sign actions) must never leave its owner, so nothing public may depend on a **public key's** secret counterpart. (A **public key** is the shareable identifier derived from a private key.)

People's keys become **observer accounts**:

- A user's **home cell** is derived from their public key mapped onto the lattice. Your observer "lives" there.
- An observer can sign requests to render (compute) the region around their home cell, earn credit for verified work, and own the results of experiments they launched (a seed and rule set).
- Anyone can generate keys until one lands where they like ("grinding"). That is harmless only if a home cell grants **no special power** over the cells near it. It must stay that way.

Details: Appendix E, section 3.3

### 3.4 Time

- In **box mode** (evolving the entire finite grid one step at a time), each block equals one tick. A block records the **parent hash** (the fingerprint of the immediately preceding block), tick number, rule-set version, the **state root** (one master fingerprint summarizing all cell states) after the tick, the list of workers, their **commitments** (fingerprints locked in before results are checked), and the outcomes of any audits performed on earlier blocks.
- Cells that did not change are not rewritten (empty space is cheap).

Details: Appendix E, section 3.4

### 3.5 Box mode and cone mode (new in v0.2)

The ledger has two ways to run, and they answer "what is a block?" differently:

- **Box mode:** The universe is a finite box (with walls or wrap-around edges), every cell is computed at every tick, and a block is one global tick (simplest to audit).
- **Cone mode:** The universe is an unbounded lattice defined everywhere by the seed, only the past light cone needed to answer a query for a target region at a given tick is computed, and a block is a batch of verified **claims** containing the seed, rule set, region, tick, and a **Merkle root** (a single short hash that fingerprints an entire layer of cells so any single cell can be proven with a short path of hashes) for **every tick layer** of the cone, from genesis to the target tick (the "infinite cosmos").

**How a cone claim is checked.** A worker that computes a cone publishes a fingerprint of every time layer on the way, not only of the final region. An auditor can then check any single cell from the layer just before it, exactly as in box mode, instead of recomputing the whole cone back to the start. To save hashing, a claim may fingerprint only every few layers. One built-in test runs on every code change in 2D: a region computed through a cone must equal, bit for bit, the same region taken from a full box run.

Details: Appendix E, section 3.5

---

## 4. Tokens: what matter is made of

*In plain words: what sits in a cell is a small set of whole numbers, and each level of physics is a rule for moving those numbers between neighbouring cells. Level 1 is a toy gas whose particles hop and collide; averaged over many cells it flows like a real fluid, and we measure how closely (sound speed, stickiness, slow correlations) against textbook theory. Where our own predictions failed, the section says so. Level 2 (light and gravity) is barely started. Level 3 (quantum) uses a real quantum computer for small demonstrations. A reader who only wants the outcome can read the bold status words and skip the numbers.*

Start with the simplest token physics that is known to produce real physics with **exact** conservation, then climb.

### 4.1 Level 1: lattice-gas tokens (fluid physics)

**Lattice gas automata** (grid models where discrete particles hop between neighbouring cells and collide by local rules) work like tokens moving between neighbouring wallets. Each cell holds 0 or 1 particle in each of its allowed movement directions (called **velocity channels**). Each tick has two pure, local steps:

1. **Collide:** inside a cell, particles swap velocity channels by fixed rules that conserve particle count and momentum.
2. **Stream:** each particle moves to the neighbour its velocity channel points at.

When you zoom out across millions of cells, these hopping particles behave like a continuous fluid—water or air—whose large-scale traits, such as sound speed and stickiness (**viscosity**), can be measured and compared against textbook equations.

Mass and momentum are conserved exactly as integers. We chose the **FHP** model (named after its creators Frisch, Hasslacher, and Pomeau) on a **hexagonal** lattice with six velocity channels rather than the earlier square-grid **HPP** model (Hardy, Pomeau, and de Pazzis). On a square grid, HPP breaks directional symmetry and creates artificial extra conserved quantities that distort how real fluids flow. FHP reproduces the standard equations of fluid motion (**Navier-Stokes equations**, which describe how fluids flow and push against surfaces) on a large scale, subject to known limits: slight departures from **Galilean invariance** (the principle that physics looks the same in any steadily moving viewpoint), statistical noise requiring averaging, and modest levels of swirling flow (measured by **Reynolds numbers**, a standard ratio comparing fluid momentum to stickiness).

Every finding below was a prediction committed in advance before its data existed (full numbers and protocols are in Appendix E):

#### What matched

- **Sound speed and direction (demonstrated):** Sound travels at the predicted speed (about 0.707 cells per tick) and behaves identically in every direction within a quarter of a percent.
- **Base stickiness/viscosity (demonstrated; excess open):** The gas is about 6% stickier than the textbook **Boltzmann calculation** (the standard theoretical method assuming colliding particles are uncorrelated), which sits inside the contract's tolerance, though why this simple exact-integer rule produces that 6% excess remains an open question.
- **Directional stickiness (demonstrated):** Stickiness depends on wave direction relative to the grid as calculated.
- **Cross-check by channel flow (demonstrated after one failed batch):** Measuring stickiness via flow down a channel agrees with decaying waves, after an initial wider-channel test failed its registered prediction and a registered re-run succeeded.
- **Extra lattice totals (demonstrated):** Even a hexagonal grid creates three harmless grid-artifact totals (**staggered momenta**, which alternate in sign from row to row), and unlike the damaging square-grid artifacts, these behaved as predicted across all registered tests.
- **Slow stress memory in a fixed box (demonstrated):** In a fixed box, the fluid keeps a slow memory of past stress—a **long-time tail** predicted by **mode-coupling theory** (estimating slow fluid memory from pairs of fading fluid motions)—matching the predicted size within statistical uncertainty.
- **Forcing as a ledger rule (demonstrated):** A steady **body force** (a push throughout the fluid, like gravity) is applied via reproducible random draws and verified by exact momentum conservation; forged forcing fields were rejected at the forged block.
- **Flow past a disc (demonstrated; turbulence open):** Smooth (**laminar**) flow past a disc keeps particle count and momentum plus obstacle impulse exact in every tick; a swirling **vortex street** requires a much wider disc on a graphics processor (GPU).

#### What failed

- **Growth of stickiness with wavelength (registered failure):** Stickiness did not keep growing with wavelength at the predicted rate; doubling the wavelength once more left viscosity nearly flat.
- **How slow stress memory depends on box size (registered failure):** That memory did not scale with box size as predicted, coming in between about half and two thirds of the prediction, even after rebuilding the prediction from inputs measured directly in the simulation.

#### What is still open

- **3D fluid tracks and turbulence (open):** Full 3D fluid simulation (using a 24-direction lattice gas or a smoother integer-rounded fluid method) and large-scale turbulent vortex streets on a GPU have not yet been built or verified.

Details: Appendix E, section 4.1

#### 4.1.1 One tick, worked example (new in v0.3)

Each hexagonal cell uses two integer grid coordinates and six fixed neighbour directions. Because 60° angles bring in square roots if measured with standard horizontal and vertical rulers, velocities are measured along two angled grid axes aligned with the hexagon's own edges, making every direction an exact pair of whole numbers so momentum conservation can be checked without rounding.

- **Collision:** When two particles meet head-on with zero total momentum, a seeded hash picks one of the two rotated outgoing pairs with equal probability, leaving particle count and momentum unchanged.
- **Ledger receipt:** For one cell, a block records its incoming particles, the deterministic random choice after collision, and the particles streamed in from its six neighbours at the next tick. Because a receipt separates the *after-collision* state from the *after-streaming* state, an auditor holding a cell and its six neighbours can recompute that cell in microseconds during a **spot audit** (recomputing a few randomly chosen cells to check a worker).

Details: Appendix E, section 4.1.1

### 4.2 Not built yet: 3D fluids, light, and gravity

**Status: open.** None of these tracks have been built into verified 2D or 3D ledger simulations yet. Full 3D fluid simulation is planned along two separate tracks: an exact-conservation teaching baseline (**FCHC**, a 24-velocity lattice gas) and a smoother **lattice Boltzmann method** track using wide integer arithmetic with conservative rounding leftovers (neither conserves kinetic energy collision by collision). Electromagnetism (light) has only been tested in one dimension—where switching from biased to unbiased whole-number rounding kept energy within about 0.1% over 100,000 ticks—while a simpler integer-swapping light test bed and a weak-field 3D Newtonian gravity toy remain unbuilt.

Details: Appendix E, section 4.2

### 4.3 Level 3: quantum tokens

SECTION 4.3 IS BEING REPLACED

### 4.4 Fungible and non-fungible matter

- Fields and fluids are **fungible** balances per cell (meaning identical units are interchangeable, like ordinary coins or standard digital tokens).
- Optionally, individual **tracer particles** (marked particles used to follow a path through a flow) can be **non-fungible** (individually tracked with a unique identity, like unique digital collectibles) so learners can follow "one atom" through the simulation. In a lattice gas, identical particles in a collision are interchangeable, so a tracer's path is a labelling convention we choose, not something physics fixes.

Details: Appendix E, section 4.4

```

```markdown
# APPENDIX E ADDITIONS

## Section 1 (What has been built?)
- On quantum hardware, a quantum walk passed its position-distribution tests on IBM Fez and IBM Kingston, while a phase-sensitive test passed on Fez and failed on Kingston.
- A registered Schwinger-model experiment is frozen awaiting hardware execution, and large-scale GPU runs, a full 3D universe, realistic electromagnetism and gravity, independent multi-machine networks, observer accounts, and remaining fluid puzzles are still open.

## Section 4.1 (Level 1: lattice-gas tokens — 3D tracks)
- **3D tracks (open):** Full 3D uses two separate tracks: an exact-conservation teaching baseline (**FCHC**, a 24-velocity lattice gas) and a smoother **lattice Boltzmann method** track using wide integer arithmetic with conservative rounding leftovers. Neither conserves kinetic energy collision by collision.

## Section 4.2 (Level 2: fields — light and gravity)
- **Status: open.** Nothing here goes beyond experiments in one dimension.
- **Light, Track A (the faithful one):** Uses the standard grid method for electromagnetic waves (the **Yee scheme**, which updates electric and magnetic fields on staggered grid positions) in whole-number arithmetic so every machine agrees. Whether its energy stays bounded in 2D is not yet tested and may fail. In 1D, switching from biased rounding (which caused an energy drift of up to 46%) to unbiased rounding kept energy within about 0.1% over 100,000 ticks—encouraging, but no proof for 2D.
- **Light, Track B (an exact baseline):** A simpler rule that only moves and swaps whole numbers between cells. It conserves energy exactly forever, but a pulse never spreads or interferes—a ledger test bed, not a model of light.
- **Gravity (a toy, 3D only):** A finite-speed field reproducing Newton's law for slow bodies in weak fields. It is not **general relativity** (Einstein's theory of curved spacetime): it gets the bending of light and several other effects wrong, and every demo will show one known failure next to its results.
- If Track A fails we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide a drift by rescaling the fields.

```

---

### (a) Number mapping table

*(Note: Numbers from Section 4.3 and 4.3.1 are excluded because that section was replaced with the single placeholder line as instructed; no file paths appeared in the input text.)*

| Number / Value | Original Location | New Location |
| --- | --- | --- |
| **1 to 4** (title) | Title | Main text: Title |
| **1** (one page / section 1) | Section 1 heading & ref | Main text: Section 1 heading & Appendix E refs |
| **3D** (full 3D universe) | Section 1 (*What has been built?*) | Main text: Section 1 (*What has been built?*) & Appendix E additions (Section 1) |
| **9, 9.5, 11** (later sections) | Section 1 (*Why build it?*) | Main text: Section 1 (*Why build it?*) |
| **2** (Section 2) | Section 2 heading & ref | Main text: Section 2 heading & Appendix E ref |
| **Four** (four real things) | Section 2 | Main text: Section 2 |
| **6.2** (section 6.2) | Section 2, item 2 | Main text: Section 2, item 2 |
| **1 and 3, 2 and 4** (item numbers) | Section 2 | Main text: Section 2 |
| **3** (Section 3) | Section 3 heading & ref | Main text: Section 3 heading & Appendix E ref |
| **3.1, c = 1, 2D, 3D** | Section 3.1 | Main text: Section 3.1 |
| **3.2, 0 or 1** | Section 3.2 | Main text: Section 3.2 |
| **3.3** | Section 3.3 | Main text: Section 3.3 |
| **3.4** | Section 3.4 | Main text: Section 3.4 |
| **3.5, v0.2, 2D** | Section 3.5 | Main text: Section 3.5 |
| **4** (Section 4) | Section 4 heading & ref | Main text: Section 4 heading & Appendix E ref |
| **Level 1, Level 2, Level 3** | Section 4 intro | Main text: Section 4 intro |
| **4.1, 0 or 1, 1. Collide, 2. Stream** | Section 4.1 | Main text: Section 4.1 |
| **0.707** (sound speed) | Section 4.1 (*What matched*) | Main text: Section 4.1 (*What matched*) |
| **6%** (stickiness excess) | Section 4.1 (*What matched*) | Main text: Section 4.1 (*What matched*) |
| **Three** (extra lattice totals) | Section 4.1 (*What matched*) | Main text: Section 4.1 (*What matched*) |
| **Half and two thirds** (box-size scaling) | Section 4.1 (*What failed*) | Main text: Section 4.1 (*What failed*) |
| **3D, 24-velocity** | Section 4.1 (*What is still open* / *3D tracks*) | Main text: Section 4.1 (*What is still open*), Section 4.2, & Appendix E additions (Section 4.1) |
| **4.1.1, v0.3, 60°** | Section 4.1.1 | Main text: Section 4.1.1 |
| **4.2** (Section 4.2) | Section 4.2 heading & ref | Main text: Section 4.2 heading & Appendix E ref |
| **1D / one dimension** | Section 4.2 | Main text: Section 4.2 & Appendix E additions (Section 4.2) |
| **2D** (Yee scheme in 2D) | Section 4.2 (*Light, Track A*) | Main text: Section 4.2 & Appendix E additions (Section 4.2) |
| **46%** (biased rounding drift) | Section 4.2 (*Light, Track A*) | Appendix E additions (Section 4.2) |
| **0.1%, 100,000 ticks** | Section 4.2 (*Light, Track A*) | Main text: Section 4.2 & Appendix E additions (Section 4.2) |
| **3D** (Gravity toy, 3D only) | Section 4.2 (*Gravity*) | Main text: Section 4.2 & Appendix E additions (Section 4.2) |
| **4.3** (Section 4.3) | Section 4.3 heading | Main text: Section 4.3 placeholder line |
| **4.4** (Section 4.4) | Section 4.4 heading & ref | Main text: Section 4.4 heading & Appendix E ref |

---

### (b) Anything I could not place

* Nothing from Sections 1, 2, 3, 4 (intro), 4.1, 4.1.1, 4.2, or 4.4 was left unplaced; every removed detail, number, and technical term was moved into `APPENDIX E ADDITIONS` under its source subsection heading. (Section 4.3 and 4.3.1 were intentionally excluded per your instruction.)

---

### (c) First-time-reader score for the new version and what still stops a 9

* **New first-time-reader score: 8.2 / 10** (up from 6.5 / 10, assuming Section 4.3 comes back at the same clarity level).
* **What still stops it from reaching a 9.0:**
1. **Unexplained physics mechanisms inside the 4.1 bullet list:** Even with plain-English parentheticals and shorter two-sentence bullets, terms like *staggered momenta*, *mode-coupling theory*, and *obstacle impulse* still ask a non-physicist to take complex fluid dynamics on faith without knowing why those quantities exist or why they matter.
2. **The 6% viscosity excess mystery:** Saying that an exact integer rule produces a 6% stickiness excess over the Boltzmann calculation—and that this remains an "open question"—still feels slightly puzzling to a newcomer who was just told the rules are completely transparent and deterministic. One plain phrase explaining that *the math approximation (Boltzmann) assumes particles forget past collisions, whereas grid particles briefly remember them* would make that immediately intuitive.
3. **Forward references to unprovided sections (9, 9.5, 11, 6.2):** While you told me not to mark down mentions of Appendix E or later sections, a true first-time reader hitting "Section 9 explains... section 9.5 summarizes... section 11 describes" in Section 1 still experiences a brief roadmap speed bump.
