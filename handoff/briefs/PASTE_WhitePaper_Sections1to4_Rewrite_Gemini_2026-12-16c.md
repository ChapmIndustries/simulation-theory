TASK FOR GEMINI: rewrite sections 1 to 4 of a white paper so a first-time reader scores it 9 out of 10.

Below are (A) the review a first-time reader wrote of these sections, with a list of sentences that lost them and replacements, and (B) the current text of sections 1 to 4.

Deliver, in this order:
1. The COMPLETE new text of sections 1 to 4 in ONE fenced markdown code block, starting with the line "## 1. The idea in one page" and ending with the last line of section 4. Apply every replacement in part 3 of (A). After section 1 add a short "How to read this paper" guide (under 120 words). Add one concrete worked example for "box mode versus cone mode" and one for "why a measurement can be gamed" (each under 120 words, everyday comparison first, then the project's own numbers).
2. HARD RULES: keep every number, every file path in backticks, every table row, every heading and every status word (works, failed, partly, open, not run) of (B). Do not add any new number, result or claim that is not in (B). Do not remove a stated limit or failure. Keep it about the same length (within 15 percent).
3. After the code block: a table of every sentence you changed (old, new, which item of (A) it answers), then a list of anything in (A) you could not apply and why.
4. Then ten quiz questions with answers on sections 1 to 4 for a newcomer, each answerable from the new text alone.


Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.


===== (A) FIRST-TIME READER REVIEW =====

I cannot open or write to Google Drive from here, so here is my full answer in this chat for Claude to save to Drive.

---

## 1. First-Time-Reader Scores (Out of 10)

* **Clarity:** **7.0 / 10** — The grid-and-wallet metaphor makes the basic setup easy to picture at first, and the plain-language summaries help, though dense technical terms and multi-part sentences still trip up a newcomer.
* **Honesty about what is and is not done:** **9.0 / 10** — It is remarkably upfront about what only ran in simulation, which tests failed, what is frozen, and what hasn't been built yet.
* **How much I want to keep reading:** **7.5 / 10** — The idea of a rule-bound universe with light cones, fluid experiments, and quantum checks is intriguing, even when the mechanics get abstract.
* **Overall score:** **7.5 / 10**

---

## 2. What Has Been Built, What Failed, and What Is Still Open

In plain terms, the team has built a working 2D fluid grid ("lattice gas") that tracks particles and checks conservation rules, a way to compute only the past "light cone" needed for a region, a browser explorer, and early quantum tests on IBM hardware (IBM Fez and IBM Kingston) plus a frozen Schwinger model experiment awaiting hardware runs.

Two pre-registered fluid predictions failed: viscosity did not keep rising as predicted when wavelength was doubled again, and slow stress memory scaled at roughly half to two-thirds of the predicted box-size behavior even after re-checking inputs. Several quantum contract designs (Chains 1 through 5) also showed ways outcomes or schedules could be manipulated.

Still open are 3D fluids, realistic electromagnetism and gravity, large GPU turbulence, multi-machine networks, observer accounts, and a way to let genuine quantum measurements drive the next state without manipulation.

---

## 3. Sentences and Terms That Lost Me (In Document Order)

1. **Quote:** "In the ordinary whole-grid simulation mode, a **block** (one recorded step of the simulation's history) captures a single step of the universe's evolution; in an on-demand regional mode, a block instead bundles verified claims covering a region's history."
* **Why it lost me:** It packs two different meanings of "block" into one sentence before I've really settled into how a single step works.
* **Replacement:** "In full-grid mode, a **block** (one recorded step of the simulation's history) saves a single step of the whole world; in on-demand region mode, a block instead groups together checked claims about one area's history."


2. **Quote:** "This computational speed limit is separate from the measured travel speed of any simulated physical wave."
* **Why it lost me:** If nothing can jump across cells faster than one step per tick, it's hard to see how a simulated wave's speed is a separate thing.
* **Replacement:** "This grid step limit is different from how fast a simulated wave—like a ripple or sound wave—actually moves across the grid, which depends on the wave and has to be measured."


3. **Quote:** "Instead of starting with a **singularity** (an infinitely dense starting point, as in standard Big Bang cosmology) or calculating every part of the world at every step, we can compute backward from a chosen observation and calculate only the narrowing triangle of earlier cells (the past light cone) that could have affected it."
* **Why it lost me:** "Singularity" sounds like a big cosmology detour right in the middle of explaining how the computer saves work by working backward.
* **Replacement:** "Instead of starting from one cramped point or updating every cell at every step, the program can start at one chosen event and work backward, computing only the narrowing triangle of earlier cells (the past light cone) that could have reached it."


4. **Quote:** "We are building **quantum contracts**—automatic ledger rules that accept and check results from a quantum processor—so measurements can provide checkable evidence for steps of the simulation, while we investigate whether those measurements can safely determine what happens next."
* **Why it lost me:** "Quantum contracts" sounds like legal/crypto jargon mixed with quantum hardware, and "checkable evidence" is vague without an example.
* **Replacement:** "We are building **quantum contracts**—automatic rules on the record that take results from a quantum computer and check them—so those measurements can be recorded as proof during a step while we test whether they can safely pick the next state."


5. **Quote:** "At the same time, two registered fluid predictions—about how fluid stickiness grows with wave spacing and how long-lived stress memory depends on box size—were not confirmed and remain part of the scientific record."
* **Why it lost me:** "Long-lived stress memory" sounds like a feeling or a mechanical strain rather than a fluid property, and "box size" appears abruptly.
* **Replacement:** "At the same time, two pre-committed fluid predictions—how fluid stickiness changes with wave spacing, and how lingering internal push (stress memory) changes with the size of the simulated box—did not match the results and stay on the record."


6. **Quote:** "A ledger with **audit** rules (checks that verify a worker's calculation) is intended to let untrusted machines contribute compute, with probabilistic detection, economic penalties, and repair."
* **Why it lost me:** "Probabilistic detection" and "repair" are compressed into a quick list without saying what gets repaired or what "probabilistic" means here.
* **Replacement:** "With **audit** rules (spot-checks that test a worker's math), outside computers could help run the simulation because cheaters have a chance of getting caught, losing rewards or paying penalties, and having bad work fixed."


7. **Quote:** "Each cell holds a small fixed record of particle counts (**occupation numbers**, meaning 0 or 1 particle moving along each allowed direction out of that cell) and field values stored as **fixed-point integers** (fractions stored as whole numbers with an agreed scale so every machine rounds identically)."
* **Why it lost me:** Storing "fractions... as whole numbers" sounds like a contradiction at first glance.
* **Replacement:** "Each cell keeps a small list of particle counts—recording 0 or 1 particle heading in each allowed direction out of the cell—plus field values saved as scaled whole numbers so every computer rounds them the same way."


8. **Quote:** "Anyone can generate keys until one lands where they like ("grinding")."
* **Why it lost me:** "Grinding" is gaming/crypto slang used without explanation right before "that is harmless."
* **Replacement:** "Anyone can keep generating new keys until one lands on a spot they want (called "grinding")."


9. **Quote:** "A cone claim is a batch of verified **claims** containing the seed, rule set, region, tick, and a **Merkle root** (a single short hash that fingerprints an entire layer of cells so any single cell can be proven with a short path of hashes) for **every tick layer** of the cone, from genesis to the target tick (the "infinite cosmos")."
* **Why it lost me:** The sentence has a nested definition inside a list of five items, making it hard to keep track of what a "claim" actually is.
* **Replacement:** "In cone mode, a block groups checked **claims** that list the seed, rule set, target area, step number, and a **Merkle root** (a compact summary fingerprint of a whole grid layer that lets you prove one cell's value without checking the whole layer) for each time step back to the start."


10. **Quote:** "FHP reproduces the standard equations of fluid motion (**Navier-Stokes equations**, which describe how fluids flow and push against surfaces) on a large scale, subject to known limits: slight departures from **Galilean invariance** (the principle that physics looks the same in any steadily moving viewpoint), statistical noise requiring averaging, and modest levels of swirling flow (measured by **Reynolds numbers**, a standard ratio comparing fluid momentum to stickiness)."
* **Why it lost me:** Four technical phrases arrive back-to-back in one long sentence, making it hard to see what actually happens to the fluid.
* **Replacement:** "On a large scale, FHP matches standard fluid flow equations—though with some limits: slight drift when changing steady viewpoints, random jitter that needs averaging out, and limits on how fast or swirly the flow can get."


11. **Quote:** "In a fixed box, the fluid keeps a slow memory of past stress—a **long-time tail** predicted by **mode-coupling theory** (estimating slow fluid memory from pairs of fading fluid motions)—matching the predicted size within statistical uncertainty."
* **Why it lost me:** "Pairs of fading fluid motions" is abstract without a concrete picture of what is fading or pairing.
* **Replacement:** "Inside a fixed box, the fluid holds onto a slow carryover of past internal push—a "long-time tail" that matches a theory built from pairs of fading flow patterns, within normal random variation."


12. **Quote:** "Because 60° angles bring in square roots if measured with standard horizontal and vertical rulers, velocities are measured along two angled grid axes aligned with the hexagon's own edges, making every direction an exact pair of whole numbers so momentum conservation can be checked without rounding."
* **Why it lost me:** Why square roots appear from 60-degree angles—or why that's a problem for checking momentum—isn't clear to me.
* **Replacement:** "Because 60-degree angles create messy square roots on a standard square grid, the simulation measures directions along two angled axes matching the hexagon's edges so every move uses clean whole numbers and exact momentum checks."


13. **Quote:** "Full 3D fluid simulation is planned along two separate tracks: an exact-conservation teaching baseline (**FCHC**, a 24-velocity lattice gas) and a smoother **lattice Boltzmann method** track using wide integer arithmetic with conservative rounding leftovers (neither conserves kinetic energy collision by collision)."
* **Why it lost me:** "Conservative rounding leftovers" sounds like an odd phrase, and I don't know what "kinetic energy" means in a hopping-particle grid.
* **Replacement:** "Two 3D fluid approaches are planned—a 24-direction hopping-particle model (**FCHC**) for teaching and a smoother **lattice Boltzmann** method that tracks leftover rounding amounts carefully—though neither keeps motion energy exact at every single collision."


14. **Quote:** "A quantum walker can follow possible paths that reinforce or cancel one another, unlike an ordinary random walker."
* **Why it lost me:** Saying paths "reinforce or cancel one another" like waves is neat, but I don't picture how a walker cancels its own path.
* **Replacement:** "Unlike an ordinary random walk where each step is a simple coin flip, a quantum walker's possibilities can add up or cancel each other out, changing where it is likely to be found."


15. **Quote:** "A tracer's path is a labelling convention we choose, not something physics fixes."
* **Why it lost me:** "Labelling convention" sounds dry and slightly mysterious compared to just following one particle.
* **Replacement:** "Tracking a tracer is just a label we attach to follow a path—the underlying physics treats identical particles as interchangeable."



---

## 4. Section 4.3 (Quantum) in Plain Words

### How I Would Explain It to a Friend

* **What a quantum block is:** Think of it as a page in the simulation's logbook for a small patch of quantum physics—like charged particles and their electric field. A quantum computer runs a small test for that patch, and the block records whether the results match what the physics predicts.
* **What `VERIFIED` means:** In the current setup (Chain 5), `VERIFIED` is like a passing inspection stamp on that block's quantum measurements—it means the reported numbers met the check rules and were tied to a pre-registered schedule. It does **not** mean the quantum computer proved a speedup or that the quantum results picked what happens next.
* **Why the measurement does not choose the next state:** In Chain 5, the next state comes from a pre-set schedule using a public randomness beacon, whether the quantum measurements pass or fail. The authors separated them because earlier versions (Chains 1 through 4) showed that if a party can pick, retry, cancel, or time submissions around random numbers or schedules, they can rig which outcome wins.

### What I Would Get Wrong

If I explained this off the cuff without double-checking, I would probably get three things wrong:

1. I might say `VERIFIED` means the quantum physics "worked" or proved a quantum advantage over regular computers—when in fact it only means the checkable measurement rule passed on a small test (and the quantum walk interference test even failed on IBM Kingston).
2. I might think the quantum computer's measurement is steering the universe's next step, when Chain 5 deliberately makes the next state follow a pre-registered schedule and outside randomness source instead.
3. I might assume the Schwinger model experiment has already run on real quantum hardware, when its rules are frozen and it has only been rehearsed on simulated hardware so far.

---

## 5. Three Changes That Would Raise My Score Most—and What a 9 Needs

### Top Three Changes

1. **Put a plain-English "how to read this" guide right after Section 1's summary**, explaining core terms (like hash/fingerprint, seed, ledger/contract, and light cone) with concrete analogies before using them in Section 3.
2. **Break up dense sentences and jargon clusters** (especially in Sections 3.5, 4.1, and 4.1.1) so each sentence makes one clear point and defines specialist terms in everyday words on first appearance.
3. **Add a tiny visual or concrete example for "box mode vs. cone mode" and "why a quantum measurement can be gamed,"** since those two ideas are central to why the ledger is designed the way it is.

### What a 9 / 10 Still Needs

To reach a **9 out of 10** for a non-technical first-time reader, the text would still need:

* Clearer transitions between "what the math/code does" and "what real physics does" so a reader never confuses a grid rule with a law of nature.
* Short, concrete examples showing what a failure actually looked like in practice (for instance, what "the measurement did not match the rule" means in plain terms) without forcing the reader to guess technical intent.
* Fewer back-to-back definitions and cross-references inside a single sentence so a first-time reader can keep momentum from start to finish.

---

## 6. Ten Quiz Questions and Answers (Sections 1–4)

1. **Q:** Does Ledger Universe claim that our real universe is a computer simulation?
**A:** No—Section 1 explicitly states it is not a claim that our universe is a simulation.
2. **Q:** In Section 3, what is the maximum speed limit (`c = 1`) on the grid?
**A:** Nothing can move or send a signal more than one grid cell per tick.
3. **Q:** Why does the 2D fluid model use a hexagonal grid instead of a square grid?
**A:** A hexagonal grid reduces directional bias much more than a square grid and avoids damaging square-grid artifacts (like HPP's extra conserved quantities and broken directional symmetry), though small directional effects are still measured rather than assumed away.
4. **Q:** What is the difference between a public key/seed phrase and a cell's address?
**A:** Cell addresses are keyless and controlled by automatic contract rules, whereas user keys belong to people's observer accounts—and locations derive only from public keys (never private keys or seed phrases) and grant no special power over neighboring cells.
5. **Q:** How does "cone mode" differ from "box mode"?
**A:** Box mode updates every cell in a finite grid at every tick, while cone mode works backward from a target region and tick on a seed-defined lattice, computing only the past light cone needed to answer the query.
6. **Q:** In Section 4.1's FHP lattice-gas fluid, what are the two steps per tick?
**A:** Collide (particles in a cell swap allowed velocity directions while conserving count and momentum) and stream (particles move to the neighboring cell their direction points to).
7. **Q:** Name one of the two fluid predictions that failed in the registered experiments.
**A:** Either that stickiness did not keep growing at the predicted rate when wavelength was doubled again, or that slow stress memory scaled at roughly half to two-thirds of the predicted box-size behavior even after re-checking inputs.
8. **Q:** What is the status of 3D fluids, realistic electromagnetism, and gravity in Section 4.2?
**A:** They are open / not yet built into verified 2D or 3D ledger simulations (with 3D fluid tracks planned via FCHC and lattice Boltzmann, 1D light tested for rounding/energy drift, and 3D weak-field Newtonian gravity still unbuilt).
9. **Q:** In Chain 5 of Section 4.3, what earns a quantum block the `VERIFIED` label, and what determines the next state?
**A:** Acceptable measurements tied to a pre-registered schedule earn the `VERIFIED` label, while the next state is determined by a fixed schedule using a randomness beacon rather than by the measurement itself.
10. **Q:** What is the difference between fungible and non-fungible matter in Section 4.4?
**A:** Fungible matter (like fluid/field balances) consists of interchangeable units, whereas non-fungible tracer particles are individually tracked labels chosen for observation rather than set by underlying physics.


===== (B) CURRENT SECTIONS 1 TO 4 =====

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

**Quantum processors have a potential role.** Some quantum systems become increasingly difficult to simulate on ordinary computers as their size grows. We are building **quantum contracts**—automatic ledger rules that accept and check results from a quantum processor—so measurements can provide checkable evidence for steps of the simulation, while we investigate whether those measurements can safely determine what happens next. Our current experiments are small enough to check on ordinary computers, and no quantum computational advantage has been demonstrated.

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

A quantum block is a page of the simulated universe's history that advances a small region according to quantum physics. It records whether measurements supplied by a quantum processor agree with the predicted behaviour of that region.

#### 4.3.1 What is a quantum block?

Imagine charged particles and their electric field inside a small region. Quantum physics predicts several possible outcomes when the region evolves, each with its own probability.

The problem is ensuring that nobody who supplies measurements can secretly change those probabilities. Even if every reported measurement looks reasonable, a supplier might choose which results to publish, cancel an unfavourable attempt, or arrange to try again.

We have built and tested five successive designs. All five exposed weaknesses, although the fifth moves the remaining opportunity to manipulate the outcome away from the measurement supplier.

| Design | What it closed | What broke it | Measured result |
| --- | --- | --- | --- |
| Chain 1 | Demonstrated that measurements could advance the simulation | A supplier could construct acceptable measurements to force any outcome | All six possible states could be selected |
| Chain 2 | Sealed the measurements before drawing a public random number | Changing the measurements could still tilt the odds; cancelling allowed another draw | Ten retries raised a favourite outcome's chance from 0.2225 to 0.9385 |
| Chain 3 | Made cancellation advance the same state as a successful submission | The supplier could pretend a submission had been sealed earlier than it really was | Sixteen candidates raised the measured chance from 0.250 to 0.9925 |
| Chain 4 | Required a digitally signed receipt proving when a submission was seen | A supplier could obtain several genuine receipts and publish only the favourable submission | Sixteen submissions raised the chance from 0.205 to 0.970 |
| Chain 5 | Removed every measurement-supplier-controlled input from the choice of state | Whoever chooses the schedule could choose it after the random numbers are known | Sixteen late-chosen schedules raised the chance from 0.2230 to 0.9820 |

Chain 5 uses a randomness beacon, an outside service that publishes numbered random values. A schedule fixed at the beginning specifies which value determines each block's next state. The state advances identically whether the measurements pass or fail; acceptable measurements instead earn the block the label VERIFIED. Every earlier tested attack on the physical successor gained exactly zero under this design's fixed-schedule assumptions.

There is a price. The measurement no longer influences the next state. The schedule must be registered publicly before its random values exist (a registration record now checks this, given an outside timestamp), the beacon must be trusted, and a missing scheduled value stops progress. A supplier can also report measurements only for outcomes it likes, so VERIFIED blocks are not a representative sample. The design remains under review and has not run on quantum hardware.

#### The quantum walk: does a quantum particle spread differently?

A quantum walker can follow possible paths that reinforce or cancel one another, unlike an ordinary random walker. Our registered tests of the resulting position distributions passed on IBM Fez and IBM Kingston.

Those measurements establish agreement with the predicted distribution, but cannot establish whether the quantum possibilities retained their ability to interfere.

#### The phase-sensitive test: does interference survive?

A separate test measures interference directly, by checking how the possible paths reinforce and cancel.

The registered experiment passed on IBM Fez and failed on IBM Kingston. Kingston showed interference, but its measured distribution did not satisfy the registered acceptance rule. This failure remains part of the record.

Neither experiment demonstrates that quantum computers are faster than classical computers at our calculations.

#### The Schwinger model: charged quantum matter

The Schwinger model describes charged particles interacting with their electric field along a line. Our experiment checks whether a quantum processor reproduces the predictions of a small version of this model.

The experiment's rules are frozen, meaning they cannot be changed to suit its results. Rehearsals using simulated hardware passed with thin margins. The real hardware experiment has not run.

#### From measuring quantum physics to advancing the simulator

Recording a successful experiment is not the same as using its result to advance a universe. The quantum block makes measurements part of the recorded evidence for a simulated step, but the current design deliberately separates the measurement from the choice of the next state.

Whether we can build a stronger design in which a genuine quantum measurement determines that state without permitting manipulation remains an open research question.

Details for checkers: Appendix C

### 4.4 Fungible and non-fungible matter

- Fields and fluids are **fungible** balances per cell (meaning identical units are interchangeable, like ordinary coins or standard digital tokens).
- Optionally, individual **tracer particles** (marked particles used to follow a path through a flow) can be **non-fungible** (individually tracked with a unique identity, like unique digital collectibles) so learners can follow "one atom" through the simulation. In a lattice gas, identical particles in a collision are interchangeable, so a tracer's path is a labelling convention we choose, not something physics fixes.

Details: Appendix E, section 4.4

