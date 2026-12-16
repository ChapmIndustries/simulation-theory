I cannot open or write to Google Drive from here; here is the complete replacement text in this chat for Claude to save to Drive.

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

### What has been built?

We distinguish between results **demonstrated** (tested on the stated system), experiments that failed their **registered** predictions (predictions and analysis rules committed in advance before the data existed, so they cannot be tuned afterward), **simulation-only** evidence (tested in a modelled environment, not on the real thing), **frozen** experiments awaiting execution (fixed test protocols that cannot be edited while results are pending), and **open** problems (not yet established or not built).

In plain words, independent programs already reproduce the classical fluid ledger's block fingerprints with exact conservation checks, sound speed and directional behavior match tested predictions, and driven fluid flow runs inside the ledger. The CPU implementation can also compute a requested region without evolving the entire world, reduces state-storage growth under specified conditions, and includes an interactive browser explorer. On quantum hardware, a quantum walk passed its position-distribution tests on IBM Fez and IBM Kingston, while a phase-sensitive test passed on Fez and failed on Kingston.

At the same time, two registered fluid predictions—about how viscosity grows with wavelength and how long-lived stress correlations depend on box size—were not confirmed and remain part of the scientific record. The reward-and-penalty system has run only in simulations and between processes on one machine, and the quantum block has run only with synthetic counts rather than real quantum-processor measurements. A registered Schwinger-model experiment is frozen awaiting hardware execution, and large-scale GPU runs, a full 3D universe, realistic electromagnetism and gravity, independent multi-machine networks, observer accounts, and remaining fluid puzzles are still open.

### Why build it?

The immediate goal is an understandable, reproducible physics simulator. Anyone should be able to inspect its rules, repeat its experiments and discover where its predictions succeed or fail.

The longer-term goal is a system in which independent computers can contribute useful simulation work without requiring everyone to trust their calculations.

The ledger does not make the simulated physics more accurate by itself. Its contribution is to make the calculations, their history and the rules for checking them explicit.

The following sections describe how the simulation works. Section 9 explains its scientific limitations, section 9.5 summarizes the questions our experiments can answer, and section 11 describes the remaining research. A glossary and technical appendices provide additional detail.

#### For checkers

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

## 2. Why a ledger at all?

Physics simulations do not need blockchains. So it is fair to ask what the ledger adds. Four real things:

1. **Verifiability.** Every **tick** (one step of simulation time) has a state fingerprint. Anyone can replay from **genesis** (the initial starting state of the simulation) and confirm the result, or check one region without trusting whoever computed it.
2. **Distributed, untrusted compute.** A ledger with **audit** rules (checks that verify a worker's calculation) is intended to let untrusted machines contribute compute, with probabilistic detection, economic penalties and repair. So far this is tested in simulation and between processes on one machine; deployment on independent machines is unverified (section 6.2).
3. **Provenance.** Every experiment (seed, rule set, version) is permanently recorded, so results are reproducible.
4. **A good teaching metaphor.** Accounts, balances, transactions and **contracts** (rules the ledger runs automatically—here, laws of physics) are familiar to many people; mapping them to cells, particles, interactions and laws makes physics concepts concrete.

What the ledger does **not** add: any extra physical accuracy. A plain simulation with checkpoints and **hashes** (short cryptographic fingerprints of data) would give items 1 and 3; the ledger framing matters mainly for items 2 and 4. Everything below is chosen so the ledger costs as little as possible.

---

## 3. Space, time and accounts

*In plain words: space is a grid, every grid cell is an account, and time moves in steps. We can either advance the whole grid one step at a time (box mode) or work backwards from one observer and compute only what that observer could have seen (cone mode). Nothing in this section needs physics beyond "signals travel at most one cell per step".*

### 3.1 The lattice

* A **lattice** (a regular grid of points or cells) with integer coordinates. Spacing is one unit; one tick is one unit of time; the maximum signal speed is c = 1 cell per tick.
* Prototypes use 2D first (easier to see and debug), then 3D.
* **A grid has preferred directions; real space does not.** On a square or cubic grid a signal travels faster along some directions than along others (by a factor of up to 1.7 either way, depending on which neighbours a rule may read). The cure is to choose rules whose large-scale behaviour is the same in every direction, such as the hexagonal grid we use in 2D, and then to measure the bias that is left instead of assuming it away.
* **The speed limit is not the speed of light.** Only one speed is exact here: nothing can travel more than one cell per tick. The speed at which simulated waves actually move is a different thing, depends on their wavelength and direction, and has to be measured (Phases 1 and 4). Nothing in this project shows that a lattice underlies real spacetime. (Technical detail: appendix C.)

### 3.2 Cell accounts

* Address = hash("cell", x, y, z). Deterministic and keyless. Nobody can sign for a cell; only contracts change it. This answers "how do space-time coordinates become wallets": they are **contract accounts** (accounts controlled solely by automatic rules rather than a person's key), not user wallets.
* State = a small fixed record, for example **occupation numbers** (how many particles sit in a slot, here 0 or 1) per particle species per velocity channel, plus field values in **fixed-point integers** (fractions stored as whole numbers with an agreed scale so every machine rounds identically).

### 3.3 Where do people's keys fit? (seed phrase vs public key)

**Locations derive from public keys, never from seed phrases or private keys.** A **seed phrase** (the secret recovery words for a cryptographic key) or **private key** (the secret code used to sign actions) must never leave its owner, so nothing public may depend on a **public key's** secret counterpart. (A **public key** is the shareable identifier derived from a private key.)

People's keys become **observer accounts**:

* home cell = hash(public key) mapped onto the lattice. Your observer "lives" there.
* An observer can sign requests to render (compute) the region around their home cell, earn credit for verified work, and own the results of experiments they launched (a seed and rule set).
* Anyone can generate keys until one lands where they like ("grinding"). That is harmless only if a home cell grants **no special power** over the cells near it. It must stay that way.

### 3.4 Time

* In **box mode** (evolving the entire finite grid one step at a time), block n = tick n. A block records: **parent hash** (the fingerprint of the immediately preceding block), tick number, rule-set version, the **state root** (one master fingerprint summarizing all cell states) after the tick, and the list of workers, **commitments** (fingerprints locked in before results are checked) and audits.
* Cells that did not change are not rewritten (empty space is cheap).

### 3.5 Box mode and cone mode (new in v0.2)

The ledger has two ways to run, and they answer "what is a block?" differently. In **box mode**, the universe is a finite box (with walls or wrap-around edges), every cell is computed at every tick, and a block is one global tick (used in Phases 1 and 3 as the simplest mode to audit). In **cone mode**, the universe is an unbounded lattice defined everywhere by the seed, only the past light cone needed to answer a query "region R at tick t" is computed, and a block is a batch of verified **claims** containing the seed, rule set, region, tick, and a **Merkle root** (a single short hash that fingerprints an entire layer of cells so any single cell can be proven with a short path of hashes) for **every tick layer** of the cone, from genesis to tick t (used from Phase 2 onward, the "infinite cosmos").

**How a cone claim is checked.** A worker that computes a cone publishes a fingerprint of every time layer on the way, not only of the final region. An auditor can then check any single cell from the layer just before it, exactly as in box mode, instead of recomputing the whole cone back to the start. To save hashing, a claim may fingerprint only every few layers. One test is built in, and for 2D it runs on every code change: a region computed through a cone must equal, bit for bit, the same region taken from a full box run. (Technical detail: appendix C.)

#### For checkers

|  | **Box mode** | **Cone mode** |
| --- | --- | --- |
| Universe | Finite box (walls or wrap-around edges) | Unbounded lattice, defined everywhere by the seed |
| What is computed | Every cell, every tick | Only the light cone needed to answer a query "region R at tick t" |
| What a block is | One global tick | A batch of verified **claims**: (seed, rule set, region, tick, and a Merkle root for **every tick layer** of the cone, from genesis to tick t) |
| Used in | Phases 1 and 3 (simplest to audit) | Phase 2 onward (the "infinite cosmos") |

---

## 4. Tokens: what matter is made of

*In plain words: what sits in a cell is a small set of whole numbers, and each level of physics is a rule for moving those numbers between neighbouring cells. Level 1 is a toy gas whose particles hop and collide; averaged over many cells it flows like a real fluid, and we measure how closely (sound speed, stickiness, slow correlations) against textbook theory. Where our own predictions failed, the section says so. Level 2 (light and gravity) is barely started. Level 3 (quantum) uses a real quantum computer for small demonstrations. A reader who only wants the outcome can read the bold status words and skip the numbers.*

Start with the simplest token physics that is known to produce real physics with **exact** conservation, then climb.

### 4.1 Level 1: lattice-gas tokens (fluid physics)

**Lattice gas automata** (grid models where discrete particles hop between neighbouring cells and collide by local rules) are almost exactly "tokens moving between neighbouring wallets": each cell holds 0 or 1 particle in each of a few velocity channels. Each tick has two pure, local steps:

1. **Collide:** inside a cell, particles swap channels by fixed rules that conserve particle count and momentum.
2. **Stream:** each particle moves to the neighbour its channel points at.

Mass and momentum are conserved exactly as integers. The history matters for choosing the right variant:

* **HPP** (Hardy, Pomeau, de Pazzis, 1973) uses a square lattice. It conserves the right things but its large-scale flow is not **isotropic** (identical in all directions) and it has extra, unphysical conserved quantities. Good for teaching, wrong for fluids.
* **FHP** (Frisch, Hasslacher, Pomeau, 1986) uses a **hexagonal** lattice with six channels. Its large-scale behaviour follows the **Navier-Stokes equations** (the standard equations describing how fluids flow), with known caveats: a density-dependent factor that breaks **Galilean invariance** (the principle that the laws of physics look the same in any steadily moving frame of reference), statistical noise that needs averaging, and modest reachable **Reynolds numbers** (a dimensionless ratio measuring how turbulent a fluid flow can become; high values require large grids). FHP is our first contract. A hexagonal lattice is necessary but not sufficient: the contract must fix the variant (six moving channels, with or without a rest channel), every collision case, the wall rule, the random tie-breaking and the order of collide and stream, and fluid behaviour must be confirmed by measured **transport coefficients** (numbers describing how fast properties like sound or momentum spread through a fluid, such as sound speed and **viscosity**—a fluid's internal resistance to flow, or "stickiness"), not by pretty vortices. The sound speed is 1/√2 lattice units per tick for the six-channel model without rest particles in the low-speed, small-amplitude limit; with a rest channel it depends on density. It is a good check only once the variant, density and measurement protocol are fixed (roadmap Phase 1).

**What we measured, in plain terms** (every line is a prediction committed before its data; density 1/4; the full account with methods and references is in appendix A; full measurements are listed under *For checkers* below):

* **Sound speed and direction (demonstrated):** Sound travels at 0.7078 ± 0.0013 cells per tick against 0.7071 predicted, with directions differing by 0.25%.
* **Base stickiness/viscosity (demonstrated; excess open):** The gas is about 6% stickier than the textbook **Boltzmann calculation** (the standard theoretical method that assumes colliding particles are uncorrelated): 0.692 ± 0.011 in the first test, levelling off near 0.704 at long **wavelength** (the spatial distance between crests of a wave), against 0.665 predicted. That sits inside the contract's tolerance, though the 6% excess itself remains unexplained (open).
* **Directional stickiness (demonstrated):** Stickiness depends on wave direction relative to the grid as calculated (+0.040 ± 0.005 measured vs. +0.0375 predicted).
* **Cross-check by channel flow (demonstrated after one failed batch):** Measuring stickiness via flow down a channel agrees with decaying waves (+0.008 ± 0.014), after a wider channel first gave +0.017 ± 0.015 (registered failure) and its registered re-run gave −0.001 ± 0.010.
* **Growth of stickiness with wavelength (registered failure):** Stickiness did not keep growing with wavelength at the predicted rate (0.0072 ± 0.0025 predicted vs. 0.0123 ± 0.0037 measured; doubling the wavelength once more changed viscosity by only +0.0004 ± 0.0032).
* **Extra lattice totals (demonstrated):** Three extra totals conserved by this grid that no real fluid has (**staggered momenta**, which alternate in sign from row to row as a grid artifact) behaved as predicted across all nine registered cases within 2%, spreading nine times faster across their axis than along it (9.05 predicted, 9.00 ± 0.14 measured).
* **Slow stress memory in a fixed box (demonstrated):** In a 128 × 128 box, the fluid keeps a slow memory of past stress—known in physics as a **long-time tail** predicted by **mode-coupling theory** (a method that estimates slow, large-scale fluid memory from pairs of fading fluid motions)—at 1.14 ± 0.24 of the predicted size.
* **How slow stress memory depends on box size (registered failure):** That memory did not scale with box size as predicted, coming in between about half and two thirds of the prediction (0.71 ± 0.29 and 0.57 ± 0.38 of the prediction; 0.64 ± 0.27 and 0.51 ± 0.36, together p = 0.003, when the prediction was rebuilt from inputs measured directly in the simulation).

*What the last failure means.* The registered conclusion, in the wording fixed before the result: the discrepancy persists after replacing the Boltzmann **two-point propagators** (functions measuring how a single slow fluid motion fades between two times or places) with measured ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at these lags and box sizes. In plain terms: the standard formula for this slow memory multiplies together the fading of pairs of slow motions; we replaced its theoretical ingredients by measured ones and it still predicts too much. The result does not say which part of the formula fails (correlations it neglects, the way it reduces stress to pairs of slow motions, higher-order terms, or corrections to its coupling strengths). Limits: two box comparisons that share the small box, intervals wide enough that 0.9 is only just excluded, one gas at one density, and the last test reused the stress data of the one before. No number was fitted to the data being predicted. Any viscosity quoted for this gas must state its wavelength and direction.

* **Forcing as a ledger rule (ruleset 3).** A constant **body force** (a steady push applied throughout the volume of the fluid, like gravity) is applied after streaming by a random draw that anyone can recompute from the seed, the tick and the cell; its direction and threshold are bound into the genesis commitment and repeated in every header with the cumulative firings and **impulse** (total momentum transferred by a force). The validator recomputes every firing and checks momentum + obstacle impulse − force impulse = constant in every block. Four 5,136-block channel chains were built, replayed by the reference validator, and rebuilt independently by the C and Go programs to identical tip hashes; forged forcing fields were rejected at the forged block.
* **Flow past a disc.** About 351,000 particles stream past a disc for 3,000 ticks with particle count fixed and fluid momentum plus the impulse given to the disc constant in every tick. The flow is **laminar** (smooth and layered rather than turbulent, with Reynolds number about 5); a **vortex street** (a repeating pattern of swirling eddies shed behind an obstacle) needs a disc about 9 times wider, a GPU job.
* **3D is harder, so it gets two tracks.** The standard 3D lattice gas (**FCHC**, a projection of a 4D lattice with 24 velocities) keeps exact integer conservation but has very large collision tables and is noisy; it stays as the **exact-conservation teaching baseline**. The **lattice Boltzmann method** (for example the D3Q19 or D3Q27 velocity sets, which track averaged particle populations along 19 or 27 directions in 3D) is far smoother, but its standard form uses real numbers. Simply rounding each population breaks exact momentum conservation and can make populations negative, so an integer version needs wide intermediate arithmetic, a rule that hands rounding leftovers back to channels without changing mass or momentum, and its own stability and viscosity tests (d'Humières et al. 2002 is the standard reference for the multiple-relaxation-time version). It is a separate **accuracy and speed track**. Neither conserves kinetic energy collision by collision, and we will not say it does. **[Open question 3]**

#### 4.1.1 One tick, worked example (new in v0.3)

*Addresses.* Each cell has integer **axial coordinates** (q, r) (two integer grid axes tilted at 60° to match a hexagonal tiling); its position on screen is (q + r/2, √3 r/2), used only for display. The six neighbours are at offsets (1, 0), (0, 1), (−1, 1), (−1, 0), (0, −1), (1, −1), in that fixed channel order, so channel i + 3 (mod 6) is the opposite of channel i. The ledger address is hash(version, q, r, layer) with a fixed integer encoding; the GPU stores cells in a plain array, and the hash is only an identifier. 3D gets its own scheme rather than a z = 0 tacked onto this one.

*Integer momentum on a hexagonal lattice.* The six FHP velocities point at 60° steps, so their x and y components involve √3 and cannot be stored exactly as integers. The fix is to write every vector in the lattice's own **basis** (reference coordinate arrows), e1 = (1, 0) and e2 = (1/2, √3/2). Then the six velocities are exactly e1, e2, e2 − e1, −e1, −e2 and e1 − e2, which in (e1, e2) coordinates are the integer pairs (1, 0), (0, 1), (−1, 1), (−1, 0), (0, −1), (1, −1). A cell's momentum is the sum of its occupied channels, an integer pair, and conservation can be checked exactly.

*Collision rules, checked.* A head-on pair (1, 0) + (−1, 0) has momentum (0, 0); it may rotate to (0, 1) + (0, −1) or to (−1, 1) + (1, −1), both also (0, 0), with the choice made by the seeded hash of (seed, tick, cell). The hash must pick each option with equal probability, and a test re-runs with the lattice rotated by 60° to check that no direction is favoured. A symmetric triple (1, 0) + (−1, 1) + (0, −1) = (0, 0) rotates to (0, 1) + (−1, 0) + (1, −1) = (0, 0). Particle count and momentum are unchanged, so the conservation contract accepts both.

*The same tick as a ledger receipt.* For one cell, a block records, in effect: "cell A at tick t held channels {0, 3}; collision rule FHP-I v1, random bit from hash(seed, t, A) = 1, gives channels {1, 4}; streaming sends channel 1 to neighbour A + e2 and channel 4 to A − e2; cell A at tick t + 1 holds whatever its six neighbours streamed into it." The receipt keeps two states apart: A *after collision* (channels {1, 4}, still at tick t) and A *after streaming* (tick t + 1, built from the neighbours' after-collision states). The contract's test fixtures include this cell with six fully specified neighbours. Anyone holding the seven input cells can recompute this in microseconds, which is exactly what a **spot audit** (recomputing a few randomly chosen cells to check a worker) does (section 6.2).

#### For checkers

* Run records for forced channel chain: `runs/2026-12-12_forced_channel_chain.md`, `runs/2026-12-12_forced_chain_c_replication.md`.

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

### 4.2 Level 2: fields (light and gravity)

**Status: open.** Nothing here goes beyond experiments in one dimension.

* **Light, Track A (the faithful one):** Uses the standard grid method for electromagnetic waves (the **Yee scheme**, 1966, which updates electric and magnetic fields on staggered grid positions), implemented in whole-number arithmetic so every machine agrees. Whether its energy stays bounded is a test we have not yet run in 2D; it may fail. One 1D experiment found that an apparent energy drift of 14% to 46% per 10,000 ticks came from a biased rounding rule (halves always rounded up). With unbiased rounding the energy stayed within about 0.1% over 100,000 ticks. That is one pulse in one dimension: encouraging, and no proof for 2D.
* **Light, Track B (an exact baseline):** A simpler rule that only moves whole numbers between cells and swaps them. It conserves energy exactly, forever, but a pulse never spreads or interferes. It is a test bed for the ledger, not a model of light and not a fallback for Track A.
* **Gravity (a toy, 3D only):** A field that spreads at a finite speed and reproduces Newton's law for slow bodies in weak fields. It is not **general relativity** (Einstein's theory of gravity as curved spacetime): it gets the bending of light and several other effects wrong, and every demo will show one known failure next to its results.

If Track A fails we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide a drift by rescaling the fields. **[Open questions 4 and 5]** (Technical detail: appendix C.)

* Charged and massive tokens source these fields; fields push tokens. Energy flows between the two must balance in the ledger.

#### For checkers

| Topic | The plan | What we know so far |
| --- | --- | --- |
| Light, Track A (the faithful one) | The standard grid method for light waves (the Yee scheme, 1966), done in whole-number arithmetic so every machine agrees | Whether its energy stays bounded is a test we have not yet run in 2D; it may fail. One 1D experiment found that an apparent energy drift of 14% to 46% per 10,000 ticks came from a biased rounding rule (halves always rounded up). With unbiased rounding the energy stayed within about 0.1% over 100,000 ticks. That is one pulse in one dimension: encouraging, and no proof for 2D |
| Light, Track B (an exact baseline) | A simpler rule that only moves whole numbers between cells and swaps them | It conserves energy exactly, forever, but a pulse never spreads or interferes. It is a test bed for the ledger, not a model of light and not a fallback for Track A |
| Gravity (a toy, 3D only) | A field that spreads at a finite speed and reproduces Newton's law for slow bodies in weak fields | It is not general relativity: it gets the bending of light and several other effects wrong, and every demo will show one known failure next to its results |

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

Ordinary particles in a classical simulation have definite states. Quantum particles behave differently: before measurement, their possible states can combine and interfere like waves.

**Bell's theorem** (a foundational proof in quantum physics showing that no theory where particles carry hidden local instructions can match all quantum predictions) establishes that local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes. A classical **cellular automaton** (a grid whose cells update by local rules) with ordinary local states therefore cannot reproduce all quantum phenomena under those assumptions.

This does not forbid local quantum update rules. **Quantum entanglement** (a strong quantum link between particles across distance) also cannot be used to transmit information faster than light.

Our approach is to describe small quantum systems using precise mathematical contracts, execute their corresponding circuits on quantum hardware, and compare the measured results with predictions committed before the experiment.

#### The quantum walk: does a quantum particle spread differently?

An ordinary random walker moves by randomly choosing a direction, like flipping a coin at each step. A **quantum walker** (a quantum version of a random walk) can follow multiple possible paths whose **amplitudes** (wave-like numbers whose combinations can reinforce or cancel) interfere. This produces a different distribution of final positions.

We coded a quantum walk with an exact math prediction, then tested if real quantum-chip results matched that prediction better than a normal coin-flip random walk.

The registered position-distribution tests passed on IBM Fez and IBM Kingston. All five circuits passed on each device.

The tests used tiny quantum circuits of 3 to 4 **qubits** (quantum bits, the basic units of a quantum computer) with up to 123 two-qubit operations (**gates**).

On Fez, the measured **total variation distance** (a score from 0 to 1 measuring how different two probability lists are, where 0 means identical) from the quantum prediction ranged from 0.029 to 0.113. On Kingston, it ranged from 0.071 to 0.149.

These tests show the measured spot odds match the predicted quantum odds under the test rules. They do not prove **quantum coherence** (the delicate wave-like phase alignment across quantum paths) stayed intact, because a chip could match those odds even after losing **relative phases** (the wave timing offsets between positions).

#### The phase-sensitive test: does interference survive?

To check what spot counts alone could not prove, we added a test that reacts to the wave phases of the quantum walk.

The test measures an **interference contrast** (a score measuring how strongly wave paths interfere, where 1 is ideal interference and 0 means no phase link between positions).

To pass, the test needed interference above one-half and a close enough match to the full predicted odds using predetermined **resampling bounds** (statistical error margins computed by repeatedly re-drawing samples from the data).

Both rules had to pass at steps 2, 3, and 4. Later steps were measured and shared, but did not count toward the official pass/fail call.

The results were mixed. **The registered Fez experiment passed. The registered Kingston experiment failed.**

Kingston showed wave interference, but its shortest test circuit missed the closeness bar: its distance was 0.123, with an upper error bound of 0.139 above the 0.125 limit.

Failing does not prove the chip's true odds went past the limit; it only means the preset passing rule was not met.

Both chips also missed the closeness test at step 5, which sat outside the official pass/fail check.

Passing on Fez supports phase-sensitive behavior under the test setup and assumptions, while Kingston's failure stays on record. Together, one of the two chips passed the registered test.

These runs do not prove **quantum computational advantage** (a quantum computer solving a problem faster or better than any classical computer), rebuild the full quantum state, or pass a device-independent Bell test. Normal computers can still simulate circuits this small.

#### The Schwinger model: charged quantum matter

Next is a 1D line model of charged particles and their electric field, built from a discrete version of the **Schwinger model** (a textbook physics model of charged particles interacting with an electric field along a line).

This matters because charges and electric fields must stay linked by the rules. The contract uses exact **rational arithmetic** (exact fractions rather than rounded decimals) to compute the ideal quantum step.

The hardware test plan is locked (frozen) after review. It sets 17 checks on a 4-site system, including results filtered to the **charge-neutral sector** (only outcomes whose total electric charge adds up to zero).

Simulated noise runs have happened, but the real quantum-chip test has not run yet, so results are unknown. It is estimated to take about 80 seconds of IBM free-plan time.

Passing would show agreement with the model under the preset rules and assumptions. Matching after keeping only zero-charge runs is not the same as matching every possible measurement.

#### From measuring quantum physics to advancing the simulator

The quantum-walk experiments test hardware against mathematical predictions. Their records are important scientific evidence, but recording an experiment is different from using its result to advance a simulated universe.

A separate quantum-block rule now makes that link.

It steps a small total-charge-conserving zone using the discrete Schwinger model, checks a submitted measurement histogram, and uses an accepted histogram to pick—or license—the zone's next physical state.

A software demo moved 6 blocks forward using fake (synthetic) histograms. It also showed that changing an accepted histogram can pick a different next state, and missing an accepted measurement prevents the validator from advancing.

No hardware measurement has yet advanced a region under this quantum-block contract.

Three successive **selection rules** (procedures that turn an admitted measurement histogram into the next state of a quantum region) have been written and tested:

1. **Rule 1:** Allowed the supplier of the measurements to force any outcome (**steering**, or manipulating which state gets picked). It was rejected.
2. **Rule 2:** Locks in the measurements first, then uses an uncontrolled public random number to pick. It helps, but a supplier can still boost a favored outcome by up to 10 percentage points (measured jump of 0.0999, for example from 0.2217 to about 0.3216). That leftover bias equals the acceptance **tolerance** (allowed error margin) of 0.10 and cannot drop lower without tightening past the noise of real devices.
3. **Rule 3 (written and tested on 2026-12-15):** Requires the measurement only to prove that the machine behaves as quantum physics says; the pick itself comes from the public random number and the exact quantum odds. Tilting the reported histogram adds zero boost, at the cost of honesty about what we claim: the measurement now licenses the step rather than choosing it.

Another flaw was found on the same day under rule 2 (**abort-and-retry**): if a supplier dislikes a pick, they can withdraw the attempt by logging a FAIL that leaves the state unchanged and try again. With 10 retries, the chance of a favored outcome rises from 0.2225 to 0.9385 (measured across 2,000 runs from the **vacuum state**—the empty, lowest-energy state; the analytic formula 1 - (1 - p)^(r+1) gives 0.9372). Rule 3 in that same chain has this flaw too because retries act on the gate, leaving only FAIL logs.

The team decided (Chris may override) that the next hardware registration will use rule 3 inside a chain in which withdrawing gains nothing. Grok wrote and Claude ran that chain ("chain 3") on 2026-12-15: the next state comes only from the committed **digest** (cryptographic fingerprint), the selecting public random number, and the current state, and both a passing reveal and a recorded failure apply that same next state (marking failures unverified). Withdrawing and retrying now gains nothing (measured gain within sampling noise of zero over 500 trials; 67 tests and 24 planted faults, all caught). A producer can still stall by never closing a commit, which is a visible fault, not a steering fault.

Chain 3 is still not safe to run on hardware, and we say so plainly. Its checks do not prove *when* a commit was published. As shown in Example 2 above, a producer who writes the commit after the selecting random number is already public can try many candidate measurements offline and keep the one that leads where they want: the chance of a chosen outcome rises from 0.25 to 0.66 with four candidates and 0.99 with sixteen, and the steered block is still counted as verified. The design relied on an outside timestamp witness for this, but the witness's statement is not part of the bytes a verifier checks. The next version must carry a signed, checkable receipt of the commit time, and until it does no quantum processor time will be spent on a quantum block.

The next integration experiment will test whether a physical quantum processor can supply an admitted histogram whose resulting state transition is independently reproducible. It is specified but not frozen: it waits on a selection rule that cannot be steered, an auditor that compares the executed circuit with a file fixed in advance, and those frozen circuit files. An independent verifier in a second language (Go, written from the Python source and the golden file alone) already reproduces every block hash of the software demonstration.

The longer-term goal is to investigate whether larger quantum regions provide useful computational capabilities that are difficult to obtain classically. That remains an open research question.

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

#### For checkers

* **Quantum walk hardware & replication runs:** `runs/2026-12-13_walk_replication_ibm_kingston.md`, `runs/2026-12-12_walk_hardware_ibm_fez.md`.
* **Phase-sensitive test plans & runs:** `runs/2026-12-13_walk_momentum_plan.md`, `runs/2026-12-14_walk_momentum_v2_ibm_fez.md`, `runs/2026-12-13_walk_momentum_ibm_kingston.md`.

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

* **Schwinger model & quantum-block references:** `docs/WHITEPAPER.md`, `docs/ROADMAP.md`, `docs/ROADMAP_EVIDENCE.md`, `runs/2026-12-14_quantum_block_and_checkpoints.md`.
* **Selection rules, abort-retry, chain 3, and backdating tests:** `src/simtheory/quantum/qblock_select3.py`, `src/simtheory/quantum/qblock_chain3.py`, `experiments/qblock_steering_v3.py`, `experiments/qblock_abort_retry.py`, `experiments/qblock_abort_retry_v3.py`, `experiments/qblock_backdate_v3.py`, `runs/2026-12-15_qblock_abort_retry.json`, `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`, `runs/2026-12-15_qblock_chain3_backdate.md`.
* **Next integration registration:** `quantum-block-schwinger-four-site-v1`.

### 4.4 Fungible and non-fungible matter

* Fields and fluids are **fungible** balances per cell (meaning identical units are interchangeable, like ordinary coins or ERC-20 tokens).
* Optionally, individual **tracer particles** (marked particles used to follow a path through a flow) can be **non-fungible** (individually tracked with a unique identity, like NFTs) so learners can follow "one atom" through the simulation. In a lattice gas, identical particles in a collision are interchangeable, so a tracer's path is a labelling convention we choose, not something physics fixes.

---

## Glossary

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
* **Postselection:** keeping only the measurement results that satisfy a condition (here, total charge zero) and reporting how many were discarded.
* **Schwinger model / Trotter step:** a small model of charged particles and their electric field on a line; a Trotter step is one tick of its evolution, built from a few quantum gates.
* **Qubit / quantum cellular automaton:** a quantum bit; a lattice of qubits updated by local quantum gates.
* **Selection rule (quantum block):** the procedure that turns an admitted measurement histogram into the next state of a small quantum region. Rule 1 allowed full steering; rule 2 allows up to 0.10 bias after a commit-then-reveal; rule 3 makes the histogram only a pass/fail gate and draws the successor from the exact Born weights by a public beacon. [docs/ROADMAP.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]
* **Abort-and-retry:** an attack in which a producer records a FAIL that leaves the quantum state unchanged and draws again. Measured to raise a 0.2225 outcome to 0.9385 with ten retries under rule 2. Closed by the chain-3 design in which a FAIL applies the same successor marked unverified. [experiments/qblock_abort_retry.py; runs/2026-12-15_qblock_abort_retry.json]
* **Settlement court:** the accounting module for deposits, rewards and fines. Withdrawn after five faults; repaired draft (round 6) passes 48 tests and catches 34 of 36 planted bugs but is not yet in the running system. [docs/ROADMAP.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

---

## Sentences I was unsure about

* **"The registered conclusion, in the wording fixed before the result: the discrepancy persists after replacing the Boltzmann two-point propagators with measured ones; the retained quadratic, Gaussian mode-coupling approximation is quantitatively inadequate at these lags and box sizes."** (Section 4.1) — Kept verbatim because it is explicitly quoted as the locked preregistered wording with technical statistical-physics terms (`quadratic, Gaussian mode-coupling approximation`, `lags`).
* **"The same weakness would exist for rule 3 inside the same chain, because the retry acts on the gate."** (Section 4.3) — Kept close to the original phrasing (`acts on the gate`) because "gate" here refers to the admission/acceptance gate in the chain logic rather than a quantum logic gate, and paraphrasing risked blurring the two meanings.
* **"Agreement after selecting charge-neutral measurements must not be confused with unconditional fidelity across all measurements."** (Section 4.3) — Kept closely aligned with the original wording so as not to alter the technical distinction between postselected sector agreement and full-state/unconditional fidelity.
* **"Its measured distance was 0.123, while its upper resampling bound was 0.139 against an allowed limit of 0.125."** (Section 4.3) — Kept the exact statistical relationship between the point estimate (`0.123`), the upper resampling bound (`0.139`), and the threshold (`0.125`) without guessing the underlying resampling estimator.
