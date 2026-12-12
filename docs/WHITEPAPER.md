# Ledger Universe: a verifiable, locally-computed universe simulation

**White paper v0.3** · Author: Claude (architect) for Chris · 2026-12-12 · Status: DRAFT for team review · Supersedes v0.2

*How to read this: section 1 is the one-page version. Sections 2 to 8 are the design. Section 9 is the honest part: what is new, what is not, and what this can and cannot tell us about our own universe. Section 11 lists the open questions. A short glossary is at the end. Statements marked **[Speculative]** are ideas we have not yet tested.*

---

## Changes since v0.2

No outside review (ChatGPT, Gemini, Grok) has arrived yet, and Chris has not yet answered the five roadmap decisions. This pass fixes what an internal re-read and one small experiment found.

1. **Proof of Simulation, second review folded in (sections 3.5 and 6.2).** Cone claims now commit a Merkle root for every tick layer, so audits stay local. The v0.2 Drive text claimed that a missed error "spreads and is caught later"; that was wrong, because later audits only compare each tick with its accepted predecessor. Missed errors are now handled by a challenge window with historical fraud proofs and rollback. (From the automated review on PR 2.)
2. **Energy in fixed-point electromagnetism (sections 4.2 and 11).** v0.2 implied that making the update exactly reversible would stop energy drift. A small experiment in the repo (experiments/integer_yee_1d.py) shows it does not: every integer variant was bit-exactly reversible, but whenever rounding was needed, energy grew steadily, by 14% to 46% per 10,000 ticks. The experiment separates bounded oscillation from secular drift (a review on PR 3 caught that an earlier draft sampled too sparsely to tell them apart). Open question 4 is now stated correctly, and the roadmap's Phase 4 energy test changed to match.
3. **A worked example of one tick (new section 4.1.1).** It shows how FHP momentum can be stored and checked as exact integers on a hexagonal lattice, and what a tick looks like as a ledger receipt. This was the biggest gap for a non-expert reader.
4. **Audit numbers made concrete (section 6.2).** A table of detection rates, the expected time to catch a persistent sparse cheater, starting values for the challenge window, and citations for the verifier's dilemma (TrueBit) and interactive bisection (Arbitrum).
5. **Facts re-checked.** Ethereum's gas limit (60 million since November 2025, with 2026 plans to raise it further; the conclusion holds even at 200 million), and the wording of the Fermi Lorentz-violation limit.

(v0.2's changes from v0.1: the audit redesign, box and cone modes, tightened physics claims, quantum honesty, cited numbers, open questions and glossary. See the v0.2 document.)

---

## 1. The idea in one page

Chris's starting observation: our universe behaves a bit like a blockchain. Things are "rendered" locally, and news of distant events arrives late, at the speed of light, as if every place only ever reads its neighbours and the world advances one block at a time.

We take that literally and build it:

- **Space is a grid of wallets.** Every cell of a lattice is an account with a fixed address. No one owns these accounts; they are system accounts, like contract accounts on Ethereum.
- **Matter and energy are tokens.** A cell's balance says how many quanta of each kind it holds and which way they are moving. Because balances are integers, conservation of mass and momentum can be exact, the way a blockchain never creates or loses a coin by rounding.
- **Each block is one tick of time** (in "box mode"; section 3.5 explains the lazy "cone mode"). A block contains the new state of every cell that changed, plus a cryptographic fingerprint (a Merkle root) of the whole state.
- **The laws of physics are contracts.** A contract is a pure function that reads one cell and its immediate neighbours at tick t and writes that cell's state at tick t+1. Nothing else.
- **The speed of light falls out for free.** Since a contract can only see one cell away, no information can travel faster than one cell per tick. That is the light cone, and it is what lets us compute the universe piece by piece.
- **The mining is the physics.** Instead of burning energy on hash puzzles, "miners" (Chris's RTX 5070, later other machines) compute regions of the next tick. Their work is checked by recomputing random cells after they commit, and by having a second miner redo random regions. The work is the simulation, so almost nothing is wasted.
- **Quantum computers are welcome, not feared.** Classical computers need exponential effort to simulate many interacting quantum particles. Quantum contracts for such systems are where a quantum processor (via IBM Quantum or Amazon Braket) earns its place. Small demos will still be checkable classically.
- **No singularity. Start mid-chaos, and render lazily.** The universe begins as a random but reproducible "airdrop" generated from one seed. Because of the light cone, we never have to compute the whole thing: to know a region at tick t, we only compute the cone of cells that could have influenced it.

The goal is an **educational, verifiable universe**: anyone can download the chain, replay it, and check that every tick obeyed the laws, and anyone can contribute compute.

---

## 2. Why a ledger at all?

Physics simulations do not need blockchains. So it is fair to ask what the ledger adds. Four real things:

1. **Verifiability.** Every tick has a state fingerprint. Anyone can replay from genesis and confirm the result, or check one region without trusting whoever computed it.
2. **Distributed, untrusted compute.** A ledger with audit rules lets strangers' GPUs contribute work safely, because bad work gets caught.
3. **Provenance.** Every experiment (seed, rule set, version) is permanently recorded, so results are reproducible.
4. **A good teaching metaphor.** Accounts, balances, transactions and contracts are familiar to many people; mapping them to cells, particles, interactions and laws makes physics concepts concrete.

What the ledger does **not** add: any extra physical accuracy. A plain simulation with checkpoints and hashes would give items 1 and 3; the ledger framing matters mainly for items 2 and 4. Everything below is chosen so the ledger costs as little as possible.

---

## 3. Space, time and accounts

### 3.1 The lattice
- A grid of cells with integer coordinates. Spacing is one unit; one tick is one unit of time; the maximum signal speed is c = 1 cell per tick.
- Prototypes use 2D first (easier to see and debug), then 3D.
- **Neighbourhoods and direction bias.** A rule may read the 6 face neighbours (von Neumann) or all 26 (Moore). With 26 neighbours a signal can step diagonally, so along a body diagonal it covers √3 ≈ 1.73 lattice units per tick, while along an axis it covers 1. With 6 neighbours the reverse happens: reaching the diagonal point (n, n, n) takes 3n ticks, so diagonal signals are slower (about 0.58 units per tick). Either way the raw lattice has a preferred direction, which real physics does not (it is isotropic). Lattice physicists fix this by choosing rules whose large-scale behaviour is isotropic, for example the hexagonal lattice in 2D (section 4.1) or weighted velocity sets in 3D. We will measure the remaining direction bias rather than assume it away.

### 3.2 Cell accounts
- Address = hash("cell", x, y, z). Deterministic and keyless. Nobody can sign for a cell; only contracts change it. This answers "how do space-time coordinates become wallets": they are **contract accounts**, not user wallets.
- State = a small fixed record, for example occupation numbers per particle species per velocity channel, plus field values in fixed-point integers.

### 3.3 Where do people's keys fit? (seed phrase vs public key)
**Locations derive from public keys, never from seed phrases or private keys.** A seed phrase must never leave its owner, so nothing public may depend on it.

People's keys become **observer accounts**:
- home cell = hash(public key) mapped onto the lattice. Your observer "lives" there.
- An observer can sign requests to render (compute) the region around their home cell, earn credit for verified work, and own the results of experiments they launched (a seed and rule set).
- Anyone can generate keys until one lands where they like ("grinding"). That is harmless only if a home cell grants **no special power** over the cells near it. It must stay that way.

### 3.4 Time
- In box mode, block n = tick n. A block records: parent hash, tick number, rule-set version, the state root after the tick, and the list of workers, commitments and audits.
- Cells that did not change are not rewritten (empty space is cheap).

### 3.5 Box mode and cone mode (new in v0.2)
The ledger has two ways to run, and they answer "what is a block?" differently.

| | **Box mode** | **Cone mode** |
|---|---|---|
| Universe | Finite box (walls or wrap-around edges) | Unbounded lattice, defined everywhere by the seed |
| What is computed | Every cell, every tick | Only the light cone needed to answer a query "region R at tick t" |
| What a block is | One global tick | A batch of verified **claims**: (seed, rule set, region, tick, and a Merkle root for **every tick layer** of the cone, from genesis to tick t) |
| Used in | Phases 1 and 3 (simplest to audit) | Phase 2 onward (the "infinite cosmos") |

A cone claim must commit to every intermediate layer of its cone, not just the final region. Without those intermediate commitments, an auditor checking one output cell would have no trusted inputs and would have to recompute that cell's whole backward cone to genesis, which is not cheap. With them, cone claims are checked like box-mode work (section 6): a spot audit recomputes a cell at tick s from the committed layer at tick s - 1, and a dispute first bisects over ticks to the first layer where two workers disagree, then over the Merkle tree to the first differing cell. Layer 0 needs no commitment, because anyone can regenerate it from the seed. Two claims about overlapping regions must also agree on the cells they share; a mismatch is a dispute, settled the same way. Committing every layer costs extra hashing, roughly the same per cell update as box mode. A useful built-in test: a region computed through a cone must equal, bit for bit, the same region taken from a full box run that is large enough not to feel its walls.

---

## 4. Tokens: what matter is made of

Start with the simplest token physics that is known to produce real physics with **exact** conservation, then climb.

### 4.1 Level 1: lattice-gas tokens (fluid physics)
Lattice gas automata are almost exactly "tokens moving between neighbouring wallets": each cell holds 0 or 1 particle in each of a few velocity channels. Each tick has two pure, local steps:
1. **Collide:** inside a cell, particles swap channels by fixed rules that conserve particle count and momentum.
2. **Stream:** each particle moves to the neighbour its channel points at.

Mass and momentum are conserved exactly as integers. The history matters for choosing the right variant:
- **HPP** (Hardy, Pomeau, de Pazzis, 1973) uses a square lattice. It conserves the right things but its large-scale flow is not isotropic and it has extra, unphysical conserved quantities. Good for teaching, wrong for fluids.
- **FHP** (Frisch, Hasslacher, Pomeau, 1986) uses a **hexagonal** lattice with six channels. Its large-scale behaviour follows the Navier-Stokes equations, with known caveats: a density-dependent factor that breaks Galilean invariance, statistical noise that needs averaging, and modest reachable Reynolds numbers. FHP is our first contract. Its sound speed (1/√2 lattice units per tick for the basic model) gives a clean, measurable check.
- **3D is harder.** The standard 3D lattice gas (FCHC, a projection of a 4D lattice with 24 velocities) has very large collision tables and is noisy. For 3D we expect to switch to an integer variant of the lattice Boltzmann method, which tracks averaged populations instead of single particles. **[Open question 3]** whether an integer lattice Boltzmann scheme can keep exact conservation and stay stable.

#### 4.1.1 One tick, worked example (new in v0.3)

*Integer momentum on a hexagonal lattice.* The six FHP velocities point at 60° steps, so their x and y components involve √3 and cannot be stored exactly as integers. The fix is to write every vector in the lattice's own basis, e1 = (1, 0) and e2 = (1/2, √3/2). Then the six velocities are exactly e1, e2, e2 − e1, −e1, −e2 and e1 − e2, which in (e1, e2) coordinates are the integer pairs (1, 0), (0, 1), (−1, 1), (−1, 0), (0, −1), (1, −1). A cell's momentum is the sum of its occupied channels, an integer pair, and conservation can be checked exactly.

*Collision rules, checked.* A head-on pair (1, 0) + (−1, 0) has momentum (0, 0); it may rotate to (0, 1) + (0, −1) or to (−1, 1) + (1, −1), both also (0, 0), with the choice made by the seeded hash of (seed, tick, cell). A symmetric triple (1, 0) + (−1, 1) + (0, −1) = (0, 0) rotates to (0, 1) + (−1, 0) + (1, −1) = (0, 0). Particle count and momentum are unchanged, so the conservation contract accepts both.

*The same tick as a ledger receipt.* For one cell, a block records, in effect: "cell A at tick t held channels {0, 3}; collision rule FHP-I v1, random bit from hash(seed, t, A) = 1, gives channels {1, 4}; streaming sends channel 1 to neighbour A + e2 and channel 4 to A − e2; cell A at tick t + 1 holds whatever its six neighbours streamed into it." Anyone holding the seven input cells can recompute this in microseconds, which is exactly what a spot audit does (section 6.2).

### 4.2 Level 2: fields (light and gravity)
- **Electromagnetism:** the Yee scheme (1966) updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed. In exact arithmetic it conserves a slightly modified discrete energy. Fixed-point arithmetic is harder than v0.2 said. An integer leapfrog update can always be made bit-exactly reversible (as in integer molecular dynamics, Levesque and Verlet 1993), but reversible is not the same as energy-conserving. Our 1D experiment (experiments/integer_yee_1d.py) found no energy drift only at Courant number 1, the special time step where no rounding is needed (the simple energy still oscillates by about ±3%, because the scheme conserves a slightly different discrete energy, but its trend is about 0.02% per 10,000 ticks). At Courant numbers 1/2 and 1/4, where rounding is needed, energy grew steadily, by 14% to 46% per 10,000 ticks. In 2D and 3D the Yee scheme is only stable at Courant numbers up to 1/√2 and 1/√3, so rounding cannot be avoided there. **[Open question 4]**
- **Gravity:** Newton's gravity acts instantly at a distance, which breaks our locality rule. We will model gravity as a field that obeys a wave equation and propagates at c. This reproduces Newtonian gravity for slow bodies. It is **not** general relativity: a single scalar field of this kind gets light bending wrong, for example. We say so in every demo and validate only in the slow, weak-field regime.
- Charged and massive tokens source these fields; fields push tokens. Energy flows between the two must balance in the ledger.

### 4.3 Level 3: quantum tokens
Bell's theorem shows that no theory with local hidden variables can reproduce all quantum correlations. So a classical cellular automaton with ordinary local rules cannot reproduce entanglement. (Gerard 't Hooft's cellular automaton interpretation escapes this through "superdeterminism", which most physicists reject but which is not ruled out; we mention it, we do not build on it.)

Quantum matter therefore needs a **quantum cellular automaton**: each cell holds qubits and each tick applies small local quantum gates to neighbouring cells. Quantum walks and Dirac quantum cellular automata reproduce the free Dirac equation (relativistic electrons) in the continuum limit (for example Bisio, D'Ariano and Tosini, 2015). These rules map directly onto quantum circuits.

**Honest limit:** one free particle walking on N cells is easy for a classical computer (its state is just N complex numbers). Quantum hardware is only *needed* for many **interacting** particles, where the classical cost grows exponentially, for example small lattice gauge models such as the 1D Schwinger model, which has already been run on trapped-ion hardware (Martinez et al., 2016). Our early quantum contracts are demonstrations, not quantum advantage.

### 4.4 Fungible and non-fungible matter
- Fields and fluids are **fungible** balances per cell (like ERC-20 balances).
- Optionally, individual tracer particles can be **non-fungible** (like NFTs) so learners can follow "one atom" through the simulation. In a lattice gas, identical particles in a collision are interchangeable, so a tracer's path is a labelling convention we choose, not something physics fixes.

---

## 5. Determinism: the rule that makes everything else work

Consensus requires that every honest machine computes the **bit-identical** next state. Floating-point results can differ across GPUs, CPUs and compilers (operation order, fused multiply-add, different math libraries). So:

- All on-ledger state is **integers or fixed-point integers**. Integer addition gives the same answer in any order, so parallel GPU sums stay deterministic.
- Randomness (in collisions or the initial airdrop) comes only from a seeded hash of (seed, tick, cell), so it is reproducible.
- Every contract is versioned. A block names the rule-set version it used.
- A pure-Python reference implementation is the judge; fast GPU code must match it bit for bit.

---

## 6. Useful proof of work: "Proof of Simulation"

### 6.1 Why plain PoW does not transfer directly
Bitcoin-style proof of work is a lottery: puzzles are hard to solve, trivial to check, and their difficulty can be tuned. Simulating the next tick is different: it is deterministic, so everyone gets the same answer and there is nothing to win by luck, and checking it naively costs as much as doing it. The Proof-of-Useful-Work literature (section 9) shows that naive "replace the hash puzzle with science" designs usually break one of the needed properties. So we separate two jobs that Bitcoin's PoW does at once:

1. **Doing and checking the work** (useful).
2. **Deciding who appends the block** (ordering and anti-spam).

### 6.2 The design
- **Work assignment.** Each tick (or each cone claim), the work is split into regions. Workers claim regions, signed by their observer key. Because of the light cone, a region of side L at tick t+1 needs only a region of side L+2 at tick t, so workers are independent within a tick.
- **Commit first.** A worker publishes the Merkle root of its region's new state before any challenge exists.
- **Then get challenged.** Audit randomness must not exist until the commitment is fixed. Randomness from the previous block is not enough: the worker knows it while computing and could get only the audited cells right. In the proof-of-authority phase the coordinator can use the hash of the *next* block, which is fine because the coordinator is trusted anyway. Once producers are untrusted, a block producer could re-roll the next block to steer audits, so we switch to a public randomness beacon such as drand (the League of Entropy) or a commit-reveal scheme among auditors.
- **Spot audits catch widespread errors cheaply.** Auditors recompute k random cells (each needs only its neighbours). If a fraction f of a region's cells is wrong, the chance of catching it is 1 - (1 - f)^k. With f = 5% and k = 64 that is about 96%. Against a single wrong cell in a 32 × 32 × 32 region it is only about 0.2%.

  | Wrong fraction f | k = 16 | k = 64 | k = 256 |
  |---|---|---|---|
  | 1% | 15% | 47% | 92% |
  | 5% | 56% | 96% | ≈100% |
  | 20% | 97% | ≈100% | ≈100% |

- **Duplicates and bisection catch sparse cheating.** A random subset of regions is also computed by a second, randomly chosen worker. If the two Merkle roots differ, a dispute walks down the Merkle tree to the first differing cell, which anyone can recompute in microseconds to settle who is wrong. This is how optimistic-rollup fraud proofs work. Duplicating a fraction d of regions costs about d extra compute and catches a cheater in any one region with probability d per tick, so a persistent cheater is caught quickly. For a cheater who corrupts one region every tick, the chance of escaping n ticks is (1 − d)^n, so with d = 10% the cheater is caught within 44 ticks with 99% probability (21 ticks at d = 20%). Interactive bisection of this kind is used in production by Arbitrum.
- **Missed errors do not fix themselves.** If a wrong transition escapes both checks and is accepted, honest workers then correctly evolve the corrupted state, and later audits only compare each tick with its accepted predecessor, so they will never flag it. Accepted history is therefore final only after a **challenge window** (as with optimistic rollups): during that window anyone may replay any past tick from its committed predecessor and submit a fraud proof. A successful challenge rolls the chain back to the last correct block, penalises the cheater, and recomputes from there. Because the whole chain is replayable from the seed, a full re-verification is always possible, just expensive. Optimistic rollups on Ethereum use about a week, because they must allow time for strangers to notice and respond. In our proof-of-authority phase the only goal is to give honest re-checkers time to run, so a proposed starting value is "1,000 ticks or 24 hours, whichever is longer", to be tuned in Phase 3. **[Open question 6]**
- **Known weaknesses.** Two colluding workers assigned the same region could agree on a wrong answer (mitigation: random pairing, and more duplicates for low-credit workers). Auditors may skip work if nothing ever fails (the "verifier's dilemma", named in the TrueBit paper by Teutsch and Reitwießner, 2017; mitigation, also from TrueBit: occasionally plant known-wrong test regions, "forced errors", and reward auditors who catch them). **[Open question 6]**
- **Reward and penalty.** Verified work earns credit (a non-monetary reputation score in this project). Caught bad work forfeits credit and the region is reassigned.
- **Block production.** In early phases, one coordinator node (Chris's PC) assembles blocks (proof of authority). Later, block producers may be chosen in proportion to verified-work credit. **[Speculative]** That later design inherits the usual problems of credit-weighted selection (Sybil identities, grinding) and needs its own review before it is built.

### 6.3 Quantum work
Quantum outputs are random samples, which makes verification harder. Our plan:
- Up to about 30 qubits, a classical machine can simulate the circuit exactly (a 30-qubit state in single precision is 2^30 × 8 bytes ≈ 8.6 GB, which fits on the 5070) and check the quantum processor's samples statistically.
- Beyond what classical machines can simulate, we can only cross-check independent quantum providers and test known conserved quantities. That is weaker evidence, and we will label it as such.
- A 2025 paper ("Blockchain with proof of quantum work", arXiv 2503.14462, D-Wave) demonstrated a blockchain whose proof of work is quantum sampling, verified statistically across four annealing processors. It shows the idea is not fantasy, and its verification method is a template for ours.

---

## 7. Genesis: start mid-chaos and render lazily

### 7.1 Why not a singularity?
Putting every token in one cell at t = 0 is a natural reading of the Big Bang, but on a lattice it fails in practice: one cell cannot hold unlimited density, the expansion would just be a cube of tokens spreading at light speed, and real cosmology does not describe the singularity itself anyway. Real cosmological simulations start shortly after the Big Bang from a nearly uniform state with small random fluctuations, and let gravity grow structure. (We can still run a singularity start as a curiosity.)

### 7.2 The seeded airdrop
- Genesis is a single number, the **seed**, plus rule-set version and parameters (density, temperature, fluctuation spectrum).
- The initial state of any cell is a pure function: state(x, y, z, t=0) = Airdrop(seed, x, y, z). Nobody has to store the initial universe; it can be regenerated anywhere.
- The fluctuation pattern can be uniform noise for early prototypes, then a cosmology-style random field once gravity exists. **[Open question 7]** Cosmological random fields are defined in Fourier space, which is not local; generating them cell by cell from a seed needs a local approximation.

### 7.3 Lazy light-cone rendering (the "infinite cosmos")
Because of locality, the state of a region of radius R at tick t depends only on genesis within radius R + t. So:
- To see a 10-cell region at tick 100, we compute a cone that starts 210 cells across at genesis and shrinks each tick, not the whole universe.
- As an observer wants to see farther, or later, we grow the cone. Distant regions are not "real" in the ledger until something needs them. This is a literal version of Chris's "rendered locally, information arrives on a delay".
- **Cost honesty:** in 3D the cone costs roughly (R + t)^3 × t cell updates. A 1,000-tick look at a small region already needs about 10^12 updates, roughly minutes on the 5070. The light cone saves us from computing everything, but it does not make far-future views cheap.
- Gravity and EM fields extend this cone but do not break it, as long as they propagate at c.

---

## 8. Technology and what the hardware can actually do

| Layer | Choice | Why |
|---|---|---|
| Reference ledger | Python, standard library, pytest | Easy for every agent to read and review |
| Fast engine | GPU kernels via CuPy, Numba-CUDA or Taichi on the RTX 5070 | Lattice updates are ideal GPU work; integer math is deterministic |
| State commitments | Merkle tree of cell states per block (sparse Merkle tree in cone mode) | Lets anyone verify a region without the whole universe |
| Chain | Custom ledger first. Optional: post state roots to a local Ethereum devnet (Anvil) for the teaching story | Physics inside the EVM is far too expensive: writing one new storage slot costs about 22,100 gas, so storing one 32 × 32 × 32 tick (32,768 cells) needs about 724 million gas, against a mainnet block limit of 60 million since November 2025 (2026 plans aim to raise it further, toward about 200 million, which would still be less than a third of what one small tick needs). Compute off-chain, commit roots on-chain, like rollups do |
| Quantum | Qiskit or Braket SDK simulators first (free, local). Then real hardware: IBM Quantum Open Plan (free, up to 10 QPU minutes per rolling 28 days; a 2026 promotion lets active users opt in to 180 more minutes over 12 months) or Amazon Braket (per-task plus per-shot fees; check the pricing page before each run) | Small circuits fit comfortably in free tiers |
| Viewer | Web page that replays blocks and lets you "fly" an observer | The educational payoff |

**RTX 5070 back-of-envelope.** The card has 12 GB of GDDR7 memory at 672 GB/s and 6,144 CUDA cores. Lattice updates are limited by memory bandwidth: if each cell update reads and writes about 64 bytes, the ceiling is about 10 billion updates per second, and well-tuned codes reach a good fraction of that. A 256 × 256 × 256 lattice (about 17 million cells) at 32 bytes per cell is about 0.5 GB, so it fits easily, and we estimate very roughly 50 to 200 ticks per second once kernels are tuned. Merkle hashing adds about two hashes per changed cell per committed tick; committing every N ticks instead of every tick cuts this further. **All of these are estimates to be replaced by Phase 2 benchmarks.**

**Verification overhead.** Spot audits of 64 cells per region add well under 1% extra compute. Duplicates on a fraction d of regions add about d (for example 10% for d = 0.1).

---

## 9. Honesty section

### 9.1 What already exists (we stand on these)
- **Space as computation:** Konrad Zuse, *Calculating Space* (1969); Fredkin's digital physics; Wolfram's cellular automata and the Wolfram Physics Project (2020); 't Hooft's cellular automaton interpretation of quantum mechanics (2016).
- **Lattice physics that works:** lattice gas automata (HPP 1973, FHP 1986), lattice Boltzmann methods, the Yee FDTD scheme (1966), lattice QCD (the main way particle physicists compute the strong force).
- **Quantum cellular automata and quantum walks**, including Dirac-equation QCAs, and small lattice gauge simulations already run on quantum hardware.
- **Useful proof of work:** Primecoin (prime chains), Gridcoin (rewards BOINC science), Ofelimos, HEPchain (a proposal for high-energy physics), and analyses of why PoUW is hard (arXiv 2209.03865, 2404.15735). Proof of quantum work (arXiv 2503.14462).
- **Verifiable computation:** optimistic rollups and fraud proofs; zero-knowledge virtual machines that prove a program ran correctly; public randomness beacons (drand).

### 9.2 What is plausibly new here
The combination, aimed at education: a **public, replayable ledger whose accounts are the lattice cells**, whose block production is **paid for by computing physics**, whose genesis is a **seed that can be lazily rendered along light cones**, and which treats **quantum hardware as a first-class miner** for quantum contracts. We have not found this exact combination, but the prior-work check by Gemini is still pending, so we do not claim novelty in public yet.

### 9.3 What this cannot tell us
- **It cannot prove our universe is a simulation or a blockchain.** It shows how locality and a finite update speed produce light-cone behaviour. That a model reproduces relativity-like effects shows those effects are consistent with a computational picture, not that the picture is true.
- **Lattices fight some symmetries.** Our universe looks the same in every direction and for every moving observer (Lorentz invariance). A lattice breaks this at small scales. Experiments have looked for it: Fermi telescope timing of gamma-ray burst GRB 090510 showed that if the speed of light changes linearly with photon energy, the energy scale where this happens must be above about 1.2 times the Planck energy (Abdo et al., Nature 2009). Our toy lattice is enormously coarser than the Planck scale, so its artifacts are large by design; the Fermi result constrains the real universe, not our model. Our simulation will show lattice artifacts; we will measure them rather than hide them, which is itself educational.
- **Quantum on classical hardware does not scale.** Past about 30 interacting qubits, only quantum hardware can run quantum contracts exactly, and today's hardware is noisy. Expect small, demonstrative quantum runs, not a quantum universe.
- **Scale.** A GPU universe will be millions to billions of cells. The observable universe (about 3.6 × 10^80 cubic metres) divided into Planck-length cells (1.6 × 10^-35 m on a side) would need roughly 10^185 cells. This is a teaching and research toy, and it should say so.

### 9.4 Biggest risks
1. Scope creep into "simulate everything". Mitigation: every phase ends in a working demo with a measurable exit test.
2. Non-determinism sneaking in through floating-point. Mitigation: integer state, cross-machine replay tests from day one.
3. The proof-of-useful-work design being gameable. Mitigation: keep proof of authority until audits and duplicate checks are tested against deliberate cheaters, including one that corrupts a single cell.
4. AI agents producing confident but wrong physics. Mitigation: every contract ships with worked test cases, and Gemini fact-checks against sources.
5. Overclaiming. Mitigation: speculative statements are marked; demos state what they do not show (for example "this gravity is not general relativity").

---

## 10. Decisions this paper proposes (changes from SPEC_CoreLedger_v0.1)

Awaiting Chris's answers (roadmap, "Decisions needed").

| Topic | SPEC v0.1 | Proposed now |
|---|---|---|
| Genesis | All tokens at (0,0,0) | Seeded random airdrop; box mode first, then lazy light-cone (cone mode) |
| Cell address | hash(x, y, z) | Same, explicitly keyless contract accounts |
| User keys | Undecided | Observer accounts; home cell from public key; never seed phrases; no special powers |
| Numbers | Floats implied | Integers / fixed-point only on the ledger |
| First physics | Free motion, then Newtonian gravity | 2D FHP lattice gas, then EM, then gravity as a field at speed c (Newtonian limit only) |
| Consensus | Not specified | Proof of authority now; Proof of Simulation (post-commit spot audits + duplicates + bisection) next |
| Solidity port | Phase 2 | Optional teaching extra: commit state roots to a devnet; physics stays off-chain |
| Quantum | Phase 4 on simulators | Same start; quantum walks / Dirac QCA, then a small interacting model on IBM Open Plan or Braket |

Next document: **SPEC_CoreLedger_v0.2** folds these decisions in, once Chris agrees.

---

## 11. Open questions (new in v0.2)

Each has a suggested owner. Answers go into the next version.

1. **Novelty.** Does any project already combine cell-accounts, physics-as-mining and lazy light-cone genesis? (Gemini, RESEARCH_PriorWork)
2. **Hexagonal addressing.** FHP needs a hexagonal 2D lattice; what coordinate scheme keeps addresses simple and neighbours cheap? (ChatGPT, CONTRACT_LatticeGas)
3. **3D fluid rule.** Integer lattice Boltzmann vs a 3D lattice gas: which keeps exact conservation, stability and acceptable noise? (ChatGPT, then Grok prototype)
4. **Energy-stable fixed-point electromagnetism.** Exact reversibility is easy; bounded energy is not. Which 2D/3D fixed-point update (for example, rounding schemes that preserve a discrete energy exactly, or a symplectic integer map) keeps energy free of secular drift over 10^5 ticks, and which discrete energy should the test measure? 1D experiment in experiments/integer_yee_1d.py. (ChatGPT, Grok prototype)
5. **Gravity model.** Which local wave-equation gravity gives the best slow-motion accuracy, and how do we show where it departs from general relativity? (ChatGPT, Gemini fact-check)
6. **Audit parameters.** What spot-audit count k and duplicate fraction d give a target detection rate at acceptable cost, how do we handle collusion and lazy auditors, and how long must the challenge window be before history is final? (Claude, tested by Grok in Phase 3) Starting values in v0.3: k = 64, d = 10%, window = 1,000 ticks or 24 hours.
7. **Local cosmological noise.** How to generate realistic initial fluctuations cell by cell from a seed. (Gemini)
8. **Quantum target.** Which small interacting model (for example the 1D Schwinger model) fits IBM Open Plan minutes and still says something real? (Gemini, ChatGPT)

---

## Glossary

- **Account / wallet:** an entry in the ledger with an address and a balance. Here, each lattice cell is one.
- **Contract:** a rule the ledger runs automatically. Here, a law of physics.
- **Merkle root:** one short hash that fingerprints a whole data set; changing any cell changes it, and you can prove one cell's value with a short path of hashes.
- **Light cone:** the set of places a signal could have reached by a given time.
- **Lattice gas / lattice Boltzmann:** fluid simulations in which particles (or averaged particle counts) hop between grid cells.
- **Fraud proof / bisection:** when two parties disagree on a long computation, they narrow the disagreement down step by step until one tiny step can be checked directly.
- **Qubit / quantum cellular automaton:** a quantum bit; a lattice of qubits updated by local quantum gates.

## Sources
- RTX 5070 specifications (12 GB GDDR7, 672 GB/s, 6,144 CUDA cores): https://techpowerup.com/review/nvidia-geforce-rtx-5070-founders-edition/single-page.html
- IBM Quantum plans overview (Open Plan, 10 minutes per 28 days; 2026 promotion): https://quantum.cloud.ibm.com/docs/guides/plans-overview
- Amazon Braket pricing: https://aws.amazon.com/braket/pricing/
- Ethereum block gas limit raised to 60M (Nov 2025): https://www.theblock.co/post/380687/ethereum-block-gas-limit-fusaka
- Ethereum storage gas (SSTORE 20,000 + 2,100 cold access, EIP-2929): https://eips.ethereum.org/EIPS/eip-2929
- Abdo et al., "A limit on the variation of the speed of light arising from quantum gravity effects", Nature 462, 331 (2009): https://www.doi.org/10.1038/NATURE08574
- drand / League of Entropy randomness beacon: https://drand.love/blog/2023/10/16/quicknet-is-live
- Blockchain with proof of quantum work: https://arxiv.org/abs/2503.14462
- Challenges of Proof-of-Useful-Work: https://arxiv.org/abs/2209.03865
- On replacing cryptopuzzles with useful computation: https://arxiv.org/abs/2404.15735
- HEPchain: https://arxiv.org/abs/2304.13507
- Teutsch and Reitwießner, "A scalable verification solution for blockchains" (TrueBit, 2017; verifier's dilemma, forced errors): https://arxiv.org/abs/1908.04756
- Arbitrum BoLD (interactive bisection, challenge period): https://docs.arbitrum.io/bold/bold-gentle-introduction
- Levesque and Verlet, "Molecular dynamics and time reversibility", J. Stat. Phys. 72, 519 (1993): https://link.springer.com/article/10.1007/BF01048022
- Ethereum 2026 gas-limit plans: https://cointelegraph.com/news/ethereum-2026-glamsterdam-hegota-fork-scaling
- Frisch, Hasslacher, Pomeau, "Lattice-gas automata for the Navier-Stokes equation", Phys. Rev. Lett. 56, 1505 (1986)
- Hardy, Pomeau, de Pazzis, J. Math. Phys. 14, 1746 (1973)
- Yee, IEEE Trans. Antennas Propag. 14, 302 (1966)
- Bisio, D'Ariano, Tosini, "Quantum field as a quantum cellular automaton: the Dirac free evolution in one dimension", Annals of Physics 354, 244 (2015)
- Martinez et al., "Real-time dynamics of lattice gauge theories with a few-qubit quantum computer", Nature 534, 516 (2016)
