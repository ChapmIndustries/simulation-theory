# Ledger Universe: a verifiable, locally-computed universe simulation

**White paper v0.1** · Author: Claude (architect) for Chris · 2026-12-11 · Status: DRAFT for team review

*How to read this: section 1 is the one-page version. Sections 2 to 8 are the design. Section 9 is the honest part: what is new, what is not, and what this can and cannot tell us about our own universe. Section 10 lists the changes from SPEC\_CoreLedger\_v0.1.*

---

## 1\. The idea in one page

Chris's starting observation: our universe behaves a bit like a blockchain. Things are "rendered" locally, and news of distant events arrives late, at the speed of light, as if every place only ever reads its neighbours and the world advances one block at a time.

We take that literally and build it:

- **Space is a grid of wallets.** Every cell of a 3D lattice is an account with a fixed address. No one owns these accounts; they are system accounts, like contract accounts on Ethereum.  
- **Matter and energy are tokens.** A cell's balance says how many quanta of each kind it holds and which way they are moving. Because balances are integers, conservation of mass, energy and momentum can be exact, the way a blockchain never creates or loses a coin by rounding.  
- **Each block is one tick of time.** A block contains the new state of every cell that changed, plus a cryptographic fingerprint (a Merkle root) of the whole state.  
- **The laws of physics are contracts.** A contract is a pure function that reads one cell and its immediate neighbours at tick t and writes that cell's state at tick t+1. Nothing else.  
- **The speed of light falls out for free.** Since a contract can only see one cell away, no information can travel faster than one cell per tick. That is the light cone, and it is what lets us compute the universe piece by piece.  
- **The mining is the physics.** Instead of burning energy on hash puzzles, "miners" (Chris's RTX 5070, later other machines) compute regions of the next tick. Their work is checked cheaply by spot-recomputing random cells. The work is the simulation, so nothing is wasted.  
- **Quantum computers are welcome, not feared.** Classical computers can only simulate quantum entanglement with exponential effort. Quantum contracts are exactly where a quantum processor (via IBM Quantum or Amazon Braket) earns its place.  
- **No singularity. Start mid-chaos, and render lazily.** The universe begins as a random but reproducible "airdrop" generated from one seed. Because of the light cone, we never have to compute the whole thing: to know a region at tick t, we only compute the cone of cells that could have influenced it. Exploring farther out just means computing a bigger cone. The cosmos is effectively infinite, but we only pay for what we look at.

The goal is an **educational, verifiable universe**: anyone can download the chain, replay it, and check that every tick obeyed the laws, and anyone can contribute compute.

---

## 2\. Why a ledger at all?

Physics simulations do not need blockchains. So it is fair to ask what the ledger adds. Four real things:

1. **Verifiability.** Every tick has a state fingerprint. Anyone can replay from genesis and confirm the result, or check one region without trusting whoever computed it.  
2. **Distributed, untrusted compute.** A ledger with audit rules lets strangers' GPUs contribute work safely, because bad work gets caught.  
3. **Provenance.** Every experiment (seed, rule set, version) is permanently recorded, so results are reproducible.  
4. **A good teaching metaphor.** Accounts, balances, transactions and contracts are familiar to many people; mapping them to cells, particles, interactions and laws makes physics concepts concrete.

What the ledger does **not** add: any extra physical accuracy. Everything below is chosen so the ledger costs as little as possible.

---

## 3\. Space, time and accounts

### 3.1 The lattice

- A 3D grid of cells with integer coordinates (x, y, z). Spacing is one unit; one tick is one unit of time; the speed of light is c \= 1 cell per tick.  
- Prototypes use 2D first (easier to see and debug), then 3D.  
- Neighbourhoods: contracts may read the 6 face neighbours or all 26\. The choice matters: with 26 neighbours the light cone is a cube, not a sphere, so signals travel about 1.7 times farther per tick along diagonals. Real physics is the same in all directions. We handle this the way lattice physicists do, by choosing rules whose large-scale behaviour is direction-independent (for example hexagonal lattices in 2D, or carefully weighted velocity sets in 3D), and by measuring what is left.

### 3.2 Cell accounts

- Address \= hash("cell", x, y, z). Deterministic, keyless. Nobody can sign for a cell; only contracts change it. This is the answer to "how do space-time coordinates become wallets": they are **contract accounts**, not user wallets.  
- State \= a small fixed record, for example: occupation numbers per particle species per velocity channel, plus field values (electric, magnetic, gravitational potential) in fixed-point integers.

### 3.3 Where do people's keys fit? (the seed phrase vs public key question)

We recommend: **locations derive from public keys, never from seed phrases or private keys.** A seed phrase must never leave its owner, so nothing public may depend on it in a way others need to see.

People's keys become **observer accounts**:

- home cell \= hash(public key) mapped onto the lattice. Your observer "lives" there.  
- An observer can sign requests to "render" (compute) the region around their home cell, earn credit for verified work, and own the results of experiments they launched (a seed and rule set).

This gives Chris's intuition a concrete form: each observer sees the universe rendered locally around them, and information from elsewhere arrives only as their computed light cone grows.

### 3.4 Time

- Block n \= tick n. A block records: parent hash, tick number, rule-set version, the state root after the tick, and the list of workers and audits.  
- Cells that did not change are not rewritten (empty space is cheap).

---

## 4\. Tokens: what matter is made of

Recommendation: start with the simplest token physics that is known to produce real physics with **exact** conservation, then climb.

### 4.1 Level 1: lattice-gas tokens (fluid physics)

Lattice gas automata (HPP 1973, FHP 1986\) are almost exactly "tokens moving between neighbouring wallets": each cell holds 0 or 1 particle in each of a few velocity channels. Each tick has two steps, both pure and local:

1. **Collide:** inside a cell, particles swap channels by fixed rules that conserve particle count and momentum.  
2. **Stream:** each particle moves to the neighbour its channel points at.

Mass and momentum are conserved exactly as integers, yet the large-scale behaviour obeys the Navier-Stokes equations of fluid flow: vortices, waves, turbulence. This makes it the ideal first contract: it shows the whole concept working (tokens, contracts, conservation checks, emergent physics) with no floating-point at all.

### 4.2 Level 2: fields (light and gravity)

- **Electromagnetism:** the Yee finite-difference time-domain scheme updates electric and magnetic fields from neighbours only. It is local and standard, and light waves emerge travelling at a finite speed.  
- **Gravity:** Newton's gravity acts instantly at a distance, which breaks our locality rule. That is a feature: it forces us to model gravity as a field that propagates at c, which is closer to general relativity than Newton anyway. We validate against Newtonian N-body results at low speeds.  
- Charged and massive tokens source these fields; fields push tokens. Energy flows between the two must balance in the ledger.

### 4.3 Level 3: quantum tokens

Classical local rules cannot reproduce quantum entanglement (this is what Bell's theorem says, unless one accepts unusual loopholes). So quantum matter needs a different kind of contract: a **quantum cellular automaton**, where each cell holds qubits and each tick applies small local quantum gates to neighbouring cells. Quantum walks and "Dirac" quantum cellular automata are known to reproduce the Dirac equation (relativistic electrons) in the continuum limit. These rules map directly onto quantum circuits, which is the natural home for a quantum processor (section 6.3).

### 4.4 Fungible and non-fungible matter

- Fields and fluids are **fungible** balances per cell (like ERC-20 balances).  
- Optionally, individual tracer particles can be **non-fungible** (like NFTs) so learners can follow "one atom" through the simulation, with its full history on the ledger.

---

## 5\. Determinism: the rule that makes everything else work

Consensus requires that every honest machine computes the **bit-identical** next state. Floating-point arithmetic is not reliably identical across GPUs, CPUs and compilers. So:

- All on-ledger state is **integers or fixed-point integers**. Lattice gases are naturally integer. Fields use fixed-point with conservation-preserving update rules.  
- Randomness (for example in collisions or the initial airdrop) comes only from a seeded hash of (seed, tick, cell), so it is reproducible.  
- Every contract is versioned. A block names the rule-set version it used.

---

## 6\. Useful proof of work: "Proof of Simulation"

### 6.1 Why plain proof of work does not transfer directly

Bitcoin-style proof of work is a lottery: puzzles are hard to solve, trivial to check, and their difficulty can be tuned. Simulating the next tick is different in one key way: it is deterministic, so everyone gets the same answer and there is nothing to win by luck. Research on Proof-of-Useful-Work (section 9\) shows that naive "replace the hash puzzle with science" designs usually break one of the needed properties. So we separate two jobs that Bitcoin's proof of work does at once:

1. **Doing and checking the work** (useful).  
2. **Deciding who appends the block** (ordering and anti-spam).

### 6.2 The design

- **Work assignment.** Each tick, the lattice is split into regions. Workers claim regions (signed by their observer key). Because of the light cone, a region of side L at tick t+1 needs only a region of side L+2 at tick t, so workers are independent within a tick.  
- **Commitment.** A worker publishes the Merkle root of its region's new state.  
- **Audit.** Using unpredictable randomness from the previous block, auditors pick random cells and recompute just those cells (each costs a few operations, because it only needs its neighbours). A wrong region is caught with high probability after a few dozen checks. This is the same "cheap to verify by sampling" idea used by optimistic rollups and fraud proofs.  
- **Reward and penalty.** Verified work earns credit (a non-monetary reputation score in this project). Caught bad work forfeits credit and the region is reassigned.  
- **Block production.** In early phases, one coordinator node (Chris's PC) assembles blocks (proof of authority). Later, block producers can be chosen in proportion to verified-work credit, so influence is earned by useful work.

### 6.3 Quantum work

Quantum outputs are random samples, which makes verification harder. Our plan:

- At small sizes (up to roughly 30 qubits), a classical machine can simulate the circuit exactly and check the quantum processor's samples statistically.  
- At larger sizes we rely on cross-checks between independent quantum providers and known conserved quantities.  
- A 2025 paper from D-Wave ("Blockchain with proof of quantum work", arXiv 2503.14462) demonstrated a working blockchain whose proof of work is quantum sampling, verified statistically across four annealing processors. It shows the idea is not fantasy, and its verification method is a template for ours.

---

## 7\. Genesis: start mid-chaos and render lazily

### 7.1 Why not a singularity?

Putting every token in one cell at t \= 0 is a natural reading of the Big Bang, but on a lattice it fails in practice: one cell cannot hold infinite density, the "expansion" would just be a cube of tokens spreading at light speed, and real cosmology does not describe the singularity itself anyway. Real cosmological simulations start shortly after the Big Bang from a nearly uniform state with small random fluctuations, and let gravity grow structure.

### 7.2 The seeded airdrop

- Genesis is a single number, the **seed**, plus rule-set version and parameters (density, temperature, fluctuation spectrum).  
- The initial state of any cell is a pure function: state(x, y, z, t=0) \= Airdrop(seed, x, y, z). No one has to store the initial universe; it can be regenerated anywhere, any time.  
- The fluctuations can be uniform noise for early prototypes, then a cosmology-style random field (as used for N-body initial conditions) once gravity exists.

### 7.3 Lazy light-cone rendering (the "infinite cosmos")

Because of locality, the state of a region of radius R at tick t depends only on genesis within radius R \+ t. So:

- To see a 10-cell region at tick 100, we compute a cone that starts about 210 cells across at genesis and shrinks each tick, not the whole universe.  
- As an observer wants to see farther, or later, we grow the cone. Distant regions are not "real" in the ledger until something needs them. This is a literal version of "rendered locally, information arrives on a delay".  
- Cost honesty: in 3D the cone costs roughly (R \+ t)³ × t cell updates. That grows fast, so the GPU sets the practical horizon (section 8).  
- Gravity and EM fields extend this cone but do not break it, as long as they propagate at c.

---

## 8\. Technology and what the hardware can actually do

| Layer | Choice | Why |
| :---- | :---- | :---- |
| Reference ledger | Python, standard library, pytest | Easy for every agent to read and review |
| Fast engine | GPU kernels via CuPy, Numba-CUDA or Taichi on the RTX 5070 | Lattice updates are perfect GPU work; integer math is deterministic |
| State commitments | Merkle tree of cell states per block | Lets anyone verify a region without the whole universe |
| Chain | Custom ledger first. Optional: post state roots to a local Ethereum devnet (Anvil) | Running physics inside the EVM costs gas per operation; one 32×32×32 tick would cost far more than a block allows. Compute off-chain, commit on-chain, like rollups do |
| Quantum | Qiskit or Braket SDK simulators first (free, local). Then real hardware: IBM Quantum Open Plan (free, about 10 QPU minutes per 28 days) or Amazon Braket (about \$0.30 per task plus per-shot fees) | Small quantum-walk circuits fit comfortably in free tiers |
| Viewer | Web page that replays blocks and lets you "fly" an observer | The educational payoff |

**RTX 5070 back-of-envelope.** The card has 12 GB of fast memory. A 256 × 256 × 256 lattice (about 17 million cells) at 32 bytes per cell is about 0.5 GB, so it fits many times over. GPU lattice codes routinely reach billions of cell updates per second on cards of this class, so expect very roughly 50 to 200 ticks per second for that grid once the kernels are tuned. Hashing state for Merkle roots is the main extra cost; hashing only changed cells keeps it manageable. These are estimates to be replaced by Phase 2 benchmarks.

**Verification overhead.** Auditing 64 random cells per region per tick adds well under 1% extra compute.

---

## 9\. Honesty section

### 9.1 What already exists (we stand on these)

- **Space as computation:** Konrad Zuse, *Calculating Space* (1969); Fredkin's digital physics; Wolfram's cellular automata and the Wolfram Physics Project; 't Hooft's cellular automaton interpretation of quantum mechanics.  
- **Lattice physics that works:** lattice gas automata (HPP, FHP), lattice Boltzmann methods, FDTD electromagnetism, lattice QCD (the main way particle physicists compute the strong force).  
- **Quantum cellular automata and quantum walks**, including Dirac-equation QCAs, and small lattice gauge theory simulations already run on quantum hardware.  
- **Useful proof of work:** Primecoin (prime chains), Gridcoin (rewards BOINC science), Ofelimos, HEPchain and Gophy (proposals for high-energy physics), surveys of why it is hard (arXiv 2209.03865), and proof of quantum work (arXiv 2503.14462).  
- **Verifiable computation:** optimistic rollups and fraud proofs, and zero-knowledge virtual machines that prove a program ran correctly.

### 9.2 What is plausibly new here

The combination, aimed at education: a **public, replayable ledger whose accounts are the lattice cells**, whose block production is **paid for by computing physics**, whose genesis is a **seed that is lazily rendered along light cones**, and which treats **quantum hardware as a first-class miner** for quantum contracts. We have not found this exact combination, but Gemini should run a proper prior-work check before we claim it in public.

### 9.3 What this cannot tell us

- **It cannot prove our universe is a simulation or a blockchain.** It is a model that shows how locality and a finite update speed produce light-cone behaviour. That a model reproduces relativity-like effects shows those effects are consistent with a computational picture, not that the picture is true.  
- **Lattices fight some symmetries.** Our universe looks smooth and the same in every direction and for every moving observer (Lorentz invariance). A lattice breaks this at small scales, and experiments searching for such graininess have found none so far. Our simulation will show lattice artifacts; we will measure them rather than hide them, which is itself educational.  
- **Quantum on classical hardware does not scale.** Past a few dozen qubits, only quantum hardware can run quantum contracts, and today's hardware is noisy. Expect small, demonstrative quantum runs, not a quantum universe.  
- **Scale.** A GPU universe will be millions to billions of cells. The observable universe at the Planck scale would need around 10^185 cells. This is a teaching and research model, and it should say so.

### 9.4 Biggest risks

1. Scope creep into "simulate everything". Mitigation: every phase ends in a working demo.  
2. Non-determinism sneaking in through floating-point. Mitigation: integer state, cross-machine replay tests from day one.  
3. The proof-of-useful-work design being gameable. Mitigation: keep proof of authority until audits are tested against a deliberate cheater.  
4. AI agents producing confident but wrong physics. Mitigation: every contract ships with worked test cases, and Gemini fact-checks against sources.

---

## 10\. Decisions this paper proposes (changes from SPEC\_CoreLedger\_v0.1)

| Topic | SPEC v0.1 | Proposed now |
| :---- | :---- | :---- |
| Genesis | All tokens at (0,0,0) | Seeded random airdrop, lazy light-cone rendering |
| Cell address | hash(x, y, z) | Same, explicitly keyless contract accounts |
| User keys | Undecided | Observer accounts; home cell from public key; never seed phrases |
| Numbers | Floats implied | Integers / fixed-point only on the ledger |
| First physics | Free motion, then Newtonian gravity | Lattice gas (exact conservation, real fluid physics), then EM, then gravity as a field at speed c |
| Consensus | Not specified | Proof of authority now; Proof of Simulation (region work plus random audits) next |
| Solidity port | Phase 2 | Optional teaching extra: commit state roots to a devnet; physics stays off-chain |
| Quantum | Phase 4 on simulators | Same start; quantum walks / Dirac QCA, then small real runs on IBM Open Plan or Braket |

Next document: **SPEC\_CoreLedger\_v0.2**, which folds these decisions in once Chris agrees. Phases and timing: see SPEC\_Roadmap\_v0.1.

## Sources

- IBM Quantum plans overview (Open Plan, 10 minutes per 28 days): [https\://quantum.cloud.ibm.com/docs/guides/plans-overview](https://quantum.cloud.ibm.com/docs/guides/plans-overview)  
- Amazon Braket pricing: [https\://aws.amazon.com/braket/pricing/](https://aws.amazon.com/braket/pricing/)  
- Blockchain with proof of quantum work: [https\://arxiv.org/abs/2503.14462](https://arxiv.org/abs/2503.14462)  
- Challenges of Proof-of-Useful-Work: [https\://arxiv.org/abs/2209.03865](https://arxiv.org/abs/2209.03865)  
- HEPchain: [https\://arxiv.org/abs/2304.13507](https://arxiv.org/abs/2304.13507)  
- On replacing cryptopuzzles with useful computation: [https\://arxiv.org/abs/2404.15735](https://arxiv.org/abs/2404.15735)