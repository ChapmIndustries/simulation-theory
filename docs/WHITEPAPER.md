# Ledger Universe: a verifiable, locally-computed universe simulation

**White paper v0.7** · Author: Claude (architect) for Chris · 2026-12-12 · Status: DRAFT for team review · Supersedes v0.6 · Code and experiments: https://github.com/ChapmIndustries/simulation-theory

*How to read this: section 1 is the one-page version. Sections 2 to 8 are the design. Section 9 is the honest part: what is new, what is not, and what this can and cannot tell us about our own universe. Section 11 lists the open questions. A short glossary is at the end. Statements marked **[Speculative]** are ideas we have not yet tested.*

---

## Changes since v0.6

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

## Changes since v0.5

Two relayed re-checks of v0.5 arrived: ChatGPT's physics re-check (REVIEW_Physics_v0.5_ChatGPT, top model, verdict "revise", 8.0 / 8.0) and Gemini's fact-check (REVIEW_FactCheck_v0.5_Gemini, everything verified except one citation). Grok's re-check could not run (grok.com was signed out). The five Phase 0 decisions were taken by the team.

1. **Track B renamed and demoted (section 4.2).** ChatGPT is right: a fixed signed permutation moves each channel's value whole, so a pulse in one channel never splits, spreads or interferes. Track B is now called an **exact transport automaton**, kept as a ledger and invariant baseline, and is explicitly **not** a fallback for electromagnetism. If Track A fails, electromagnetism is reported as an open problem, not passed by Track B.
2. **Integer orthogonality stated precisely (section 4.2).** The "only signed permutations" result is for *linear* maps given by square integer matrices that preserve the plain sum of squares. Nonlinear maps and other discrete energies are not ruled out. Gemini verified the linear statement.
3. **Stability and overflow (sections 5 and 5.1).** Stability is a claim over a stated set of states, grid sizes and parameters, not one bounded run; every physics contract also gets convergence and constraint checks. Integer sums are order-independent only if overflow is rejected; modular wrap-around is never accepted as conservation.
4. **Courant-1 checkerboard (section 4.2).** The 116% figure at 10^6 ticks is a closed-form calculation of the mode's growth, not a million-tick run. Gemini checked the algebra: the update matrix has a double eigenvalue −1 and only one eigenvector, so the mode grows linearly.
5. **Citation fixed (sections 11 and Sources).** The 112-qubit Schwinger-model run is Farrell et al., Phys. Rev. D 109, 114510 (2024); PRX Quantum 5, 020315 (2024) is the companion 100-qubit vacuum-preparation paper. Both now cited correctly (Gemini; ChatGPT flagged the same).
6. **Decisions recorded (section 10).** Decided by team, Chris may override: seeded airdrop genesis; observers from public keys, cells keyless; 2D lattice gas first; custom off-chain ledger, Ethereum optional; repo stays public.
7. **Core ledger exists.** SPEC_CoreLedger_v0.2 fixes the exact bytes (hash, encodings, state root, block header, genesis, validation), and the repo has a tested reference implementation of the ledger and an FHP-I rule (provisional until CONTRACT_LatticeGas_v0.1).

## Changes since v0.4

Grok's engineering review (REVIEW_Engineering_v0.3_Grok) arrived minutes after v0.4 was published, so this version folds it in. All three outside reviews of v0.3 are now in. Grok re-ran the integer Yee experiment and confirms its result.

1. **Merkle hashing cost corrected (sections 3.5 and 8).** v0.4 said about two hashes per changed cell. Re-hashing the path from a changed leaf to the root of a tree over millions of cells takes more: Grok estimates 4 to 8 hashes per updated cell with cached internal nodes. Budget about 10% of compute for hashing, measured in Phase 2.
2. **Cone claims may commit every s-th layer (section 3.5).** With a stride of s ticks (for example 4), an audit recomputes a small cone of s ticks instead of one tick, which is still local and cheap, and hashing and storage fall about s-fold.
3. **Proof of Simulation hardened (section 6.2).** Which regions get duplicated is now revealed only after commitments, like the spot-audit cells, so a cheater cannot cheat only on regions it knows are unchecked. Forced errors start at about 1% of regions. Rollback walks a dependency graph: every claim records the parent layer roots it used, and a successful challenge invalidates every later claim that depended on the bad one.
4. **Courant-1 caveat (section 4.2; from the automated Codex review on PR 4).** The experiment's one "no drift" case hides a slowly growing checkerboard mode, present because Courant 1 is the stability limit. The script now measures it, shows it reaches 116% of the starting energy by 10^6 ticks, and shows that removing it from the initial state restores bounded energy. This strengthens, not weakens, the main finding: bounded energy needs a scheme designed for it.
5. **Schedule honesty.** Grok judges the week estimates 30% to 50% optimistic; the roadmap now shows a target and a likely duration side by side.

## Changes since v0.3

The first two outside reviews arrived: ChatGPT's physics review (REVIEW_Physics_v0.3_ChatGPT, verdict "revise", 14 findings) and Gemini's fact-check (REVIEW_FactCheck_v0.3_Gemini). Grok's engineering review is still pending. This version folds in both, plus the repo fixes made after v0.3 was published.

1. **Four kinds of "correct" kept apart (new section 5.1).** Bit-for-bit determinism, exact conserved quantities, numerical stability and physical accuracy are separate claims; none implies the next. Every contract and exit test now says which one it checks. (ChatGPT, executive verdict.)
2. **"The speed of light falls out for free" withdrawn (sections 1 and 3.1).** What falls out is a hard speed limit on information, one cell per tick in the graph. The speed at which simulated light actually travels depends on wavelength and direction and has to be measured. (ChatGPT issue 8.)
3. **Lattice gas made precise (sections 4.1 and 4.1.1).** Axial (q, r) addressing adopted for the hexagonal lattice (answers open question 2); the sound speed 1/√2 is stated as the value for the six-channel model without rest particles, not a universal constant; the receipt now separates the after-collision and after-streaming states; tie-breaking must not favour a direction. (ChatGPT issues 1 to 4.)
4. **3D fluid becomes two tracks (section 4.1, open question 3).** A 3D lattice gas as the exact-conservation teaching baseline, and an integer lattice Boltzmann method as a separate accuracy and speed track. Rounding lattice Boltzmann populations does not keep conservation for free. (ChatGPT issue 5.)
5. **Electromagnetism becomes two tracks (section 4.2, open question 4).** Track A, a fixed-point Yee scheme, is the faithful target, and its energy bound is a test, not a theorem. Track B, a "shift and scatter" integer wave model, conserves an integer energy exactly by construction, but is a toy wave, not Maxwell, until shown otherwise. (ChatGPT issues 6 and 7.)
6. **Gravity limited to a scalar toy in 3D (section 4.2, open question 5).** 2D gravity has a logarithmic potential, so 2D orbits cannot be compared with Kepler. (ChatGPT issue 9.)
7. **Quantum claims sharpened (section 4.3).** Bell's theorem rules out local hidden variables only together with stated assumptions; quantum blocks record experiments (circuit, backend, calibration, raw counts, statistics), not exact state transitions. (ChatGPT issue 10.)
8. **Open questions 1, 7 and 8 answered provisionally from Gemini's review (sections 7.2, 9.2 and 11).** No prior project found that combines the four ideas; local cosmological noise via a truncated real-space kernel; the 1D Schwinger model on 4 to 12 qubits as the quantum target, with a published 112-qubit IBM run (Farrell et al., PRX Quantum 2024) as evidence it fits IBM hardware.
9. **Spot-check of the fact-check.** Gemini marked everything verified and suggested changing IBM Open Plan to "10 minutes per month". IBM's plans page, re-read for this version, still says the RU equivalent of 10 minutes per 28-day **rolling** window, so the v0.3 wording stays. Gemini also linked the FHP paper to an unrelated 2010 Phys. Rev. E article; our citation is correct.

(v0.3's changes from v0.2: per-layer cone commitments and the challenge window, the integer Yee experiment, the worked FHP tick, the audit table. See the v0.3 document.)

---

## 1. The idea in one page

Chris's starting observation: our universe behaves a bit like a blockchain. Things are "rendered" locally, and news of distant events arrives late, at the speed of light, as if every place only ever reads its neighbours and the world advances one block at a time.

We take that literally and build it:

- **Space is a grid of wallets.** Every cell of a lattice is an account with a fixed address. No one owns these accounts; they are system accounts, like contract accounts on Ethereum.
- **Matter and energy are tokens.** A cell's balance says how many quanta of each kind it holds and which way they are moving. Because balances are integers, conservation of mass and momentum can be exact, the way a blockchain never creates or loses a coin by rounding.
- **Each block is one tick of time** (in "box mode"; section 3.5 explains the lazy "cone mode"). A block contains the new state of every cell that changed, plus a cryptographic fingerprint (a Merkle root) of the whole state.
- **The laws of physics are contracts.** A contract is a pure function that reads one cell and its immediate neighbours at tick t and writes that cell's state at tick t+1. Nothing else.
- **A speed limit falls out for free.** Since a contract can only see one cell away, no information can travel faster than one cell per tick. That gives a light cone, and it is what lets us compute the universe piece by piece. (How fast simulated light actually moves is a separate question that we measure; see section 3.1.)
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
- **Speed limit is not the speed of light.** Four different speeds must not be confused: the *graph cone* (the furthest a rule can reach, exactly one neighbour step per tick); the *model speed* c that a field rule is designed to have; the *phase* and *group* velocities that simulated waves actually have, which on a lattice depend on wavelength and direction; and the speed of a visible front, which depends on the threshold used to see it. Only the first is exact. The others are measured over at least 12 directions and several wavelengths in Phases 1 and 4. Lattice rotational symmetry at long wavelengths is not Lorentz invariance, and nothing in this project shows that a lattice underlies real spacetime.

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

A cone claim must commit to every intermediate layer of its cone, not just the final region. Without those intermediate commitments, an auditor checking one output cell would have no trusted inputs and would have to recompute that cell's whole backward cone to genesis, which is not cheap. With them, cone claims are checked like box-mode work (section 6): a spot audit recomputes a cell at tick s from the committed layer at tick s - 1, and a dispute first bisects over ticks to the first layer where two workers disagree, then over the Merkle tree to the first differing cell. Layer 0 needs no commitment, because anyone can regenerate it from the seed. Two claims about overlapping regions must also agree on the cells they share; a mismatch is a dispute, settled the same way. Committing every layer costs extra hashing, comparable per cell update to box mode (section 8 gives the budget). To cut that, a claim may commit only every s-th layer (for example s = 4) plus the final one: a spot audit then recomputes a cell from the committed layer s ticks earlier, which needs a cone of radius s (a few hundred cells in 3D for s = 4), still cheap and local, and a dispute bisects to an s-tick segment before descending the Merkle tree. The stride is tuned in Phase 2. A useful built-in test: a region computed through a cone must equal, bit for bit, the same region taken from a full box run that is large enough not to feel its walls.

---

## 4. Tokens: what matter is made of

Start with the simplest token physics that is known to produce real physics with **exact** conservation, then climb.

### 4.1 Level 1: lattice-gas tokens (fluid physics)
Lattice gas automata are almost exactly "tokens moving between neighbouring wallets": each cell holds 0 or 1 particle in each of a few velocity channels. Each tick has two pure, local steps:
1. **Collide:** inside a cell, particles swap channels by fixed rules that conserve particle count and momentum.
2. **Stream:** each particle moves to the neighbour its channel points at.

Mass and momentum are conserved exactly as integers. The history matters for choosing the right variant:
- **HPP** (Hardy, Pomeau, de Pazzis, 1973) uses a square lattice. It conserves the right things but its large-scale flow is not isotropic and it has extra, unphysical conserved quantities. Good for teaching, wrong for fluids.
- **FHP** (Frisch, Hasslacher, Pomeau, 1986) uses a **hexagonal** lattice with six channels. Its large-scale behaviour follows the Navier-Stokes equations, with known caveats: a density-dependent factor that breaks Galilean invariance, statistical noise that needs averaging, and modest reachable Reynolds numbers. FHP is our first contract. A hexagonal lattice is necessary but not sufficient: the contract must fix the variant (six moving channels, with or without a rest channel), every collision case, the wall rule, the random tie-breaking and the order of collide and stream, and fluid behaviour must be confirmed by measured transport coefficients (sound speed, viscosity), not by pretty vortices. The sound speed is 1/√2 lattice units per tick for the six-channel model without rest particles in the low-speed, small-amplitude limit; with a rest channel it depends on density. It is a good check only once the variant, density and measurement protocol are fixed (roadmap Phase 1). **Measured (v0.7, preregistered):** c_s = 0.7078 ± 0.0013 and ν = 0.692 ± 0.011 at density 1/4, both passing the contract's tolerances. The 4% viscosity excess over the Boltzmann value turned out to be wavelength-dependent: viscosity rises at long wavelength. The credible explanation is the two-dimensional long-time-tail effect, predicted at leading order by mode-coupling theory and measured in lattice gases by Kadanoff, McNamara and Zanetti (Phys. Rev. A 40, 4527, 1989), whose theory matched only after FHP's extra staggered-momentum invariants were included. Until we test a numerical prediction made in advance, this is an explanation, not a demonstration. Either way, quoting a 2D lattice viscosity needs a stated wavelength.
- **3D is harder, so it gets two tracks.** The standard 3D lattice gas (FCHC, a projection of a 4D lattice with 24 velocities) keeps exact integer conservation but has very large collision tables and is noisy; it stays as the **exact-conservation teaching baseline**. The lattice Boltzmann method (for example the D3Q19 or D3Q27 velocity sets) tracks averaged populations and is far smoother, but its standard form uses real numbers. Simply rounding each population breaks exact momentum conservation and can make populations negative, so an integer version needs wide intermediate arithmetic, a rule that hands rounding leftovers back to channels without changing mass or momentum, and its own stability and viscosity tests (d'Humières et al. 2002 is the standard reference for the multiple-relaxation-time version). It is a separate **accuracy and speed track**. Neither conserves kinetic energy collision by collision, and we will not say it does. **[Open question 3]**

#### 4.1.1 One tick, worked example (new in v0.3)

*Addresses.* Each cell has integer axial coordinates (q, r); its position on screen is (q + r/2, √3 r/2), used only for display. The six neighbours are at offsets (1, 0), (0, 1), (−1, 1), (−1, 0), (0, −1), (1, −1), in that fixed channel order, so channel i + 3 (mod 6) is the opposite of channel i. The ledger address is hash(version, q, r, layer) with a fixed integer encoding; the GPU stores cells in a plain array, and the hash is only an identifier. 3D gets its own scheme rather than a z = 0 tacked onto this one.

*Integer momentum on a hexagonal lattice.* The six FHP velocities point at 60° steps, so their x and y components involve √3 and cannot be stored exactly as integers. The fix is to write every vector in the lattice's own basis, e1 = (1, 0) and e2 = (1/2, √3/2). Then the six velocities are exactly e1, e2, e2 − e1, −e1, −e2 and e1 − e2, which in (e1, e2) coordinates are the integer pairs (1, 0), (0, 1), (−1, 1), (−1, 0), (0, −1), (1, −1). A cell's momentum is the sum of its occupied channels, an integer pair, and conservation can be checked exactly.

*Collision rules, checked.* A head-on pair (1, 0) + (−1, 0) has momentum (0, 0); it may rotate to (0, 1) + (0, −1) or to (−1, 1) + (1, −1), both also (0, 0), with the choice made by the seeded hash of (seed, tick, cell). The hash must pick each option with equal probability, and a test re-runs with the lattice rotated by 60° to check that no direction is favoured. A symmetric triple (1, 0) + (−1, 1) + (0, −1) = (0, 0) rotates to (0, 1) + (−1, 0) + (1, −1) = (0, 0). Particle count and momentum are unchanged, so the conservation contract accepts both.

*The same tick as a ledger receipt.* For one cell, a block records, in effect: "cell A at tick t held channels {0, 3}; collision rule FHP-I v1, random bit from hash(seed, t, A) = 1, gives channels {1, 4}; streaming sends channel 1 to neighbour A + e2 and channel 4 to A − e2; cell A at tick t + 1 holds whatever its six neighbours streamed into it." The receipt keeps two states apart: A *after collision* (channels {1, 4}, still at tick t) and A *after streaming* (tick t + 1, built from the neighbours' after-collision states). The contract's test fixtures include this cell with six fully specified neighbours. Anyone holding the seven input cells can recompute this in microseconds, which is exactly what a spot audit does (section 6.2).

### 4.2 Level 2: fields (light and gravity)
- **Electromagnetism, what we found.** The Yee scheme (1966) updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed. In exact arithmetic it conserves a slightly modified discrete energy, not the plain sum of squared fields. Fixed-point arithmetic is harder than v0.2 said. An integer leapfrog update can always be made bit-exactly reversible (as in integer molecular dynamics, Levesque and Verlet 1993), but reversible is not the same as energy-conserving: an invertible integer map can still grow the sum of squares. Our 1D experiment (experiments/integer_yee_1d.py in the repo) found no energy drift only at Courant number 1, the special time step where no rounding is needed (the simple energy still oscillates by about ±3%, and its trend is about 0.02% per 10,000 ticks over 30,000 ticks). Even that needs a caveat: Courant 1 is the stability limit, where the checkerboard (shortest-wavelength) mode grows linearly in amplitude. Our rounded starting pulse contained a tiny checkerboard component, invisible at 30,000 ticks (0.1% of the energy) but, by a closed-form calculation of the mode's growth (not a direct run), larger than the whole starting energy by 10^6 ticks; with that component removed first, the mode stays exactly zero and energy stays bounded. At Courant numbers 1/2 and 1/4, where rounding is needed, energy grew steadily, by 14% to 46% per 10,000 ticks, **but that drift turned out to come from the rounding rule, not from rounding as such**: the script rounded halves upward, a systematic bias. With unbiased round-half-to-even (experiments/integer_yee_rounding.py), the scheme's own discrete energy stayed within about 0.1% over 100,000 ticks at both Courant numbers, with a residual trend near 0.005% per 10,000 ticks. That is one 1D test with one pulse; it makes Track A more promising but proves nothing about 2D or about all initial data. In 2D and 3D the Yee scheme is only stable at Courant numbers up to 1/√2 and 1/√3, so rounding cannot be avoided there.
- **Electromagnetism, the plan: two tracks.** *Track A (the faithful target):* 2D Yee (TE mode) in 64-bit fixed point with 128-bit intermediate products, round-to-nearest-even, overflow rejected, Courant number 1/2 or 1/4, measuring both the plain energy and the scheme's own discrete energy against a 64-bit floating-point reference. Whether its energy stays bounded over 10^5 ticks is a **test, not a theorem**; it may fail. *Track B (an exact transport automaton, not a fallback):* a "shift and scatter" integer model in which each tick applies, inside every cell, a fixed swap-and-sign-flip of the cell's integer field channels, then moves each channel one cell along its direction. Both steps only rearrange numbers and flip signs, so the sum of squares of all channels is conserved **exactly, every tick, forever** (barring overflow), and the update is exactly reversible. The catch is severe: each channel's value moves whole, so a pulse never splits, spreads or interferes. Track B therefore cannot show wave behaviour (dispersion, interference, polarisation, divergence constraints) at all; it is a baseline for the ledger and its invariant checks, **not a model of light and not a fallback for Track A**. The trade-off is forced: among linear maps given by square integer matrices, the only ones that preserve the plain sum of squares exactly are such signed permutations (nonlinear maps and other discrete energies are not covered by this argument and remain open), so a rotation-like Yee update with rounding cannot preserve it exactly; exact rational schemes that do (Cayley-type updates) need a global solve and break locality. If Track A fails, we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide drift by rescaling or clipping the fields. **[Open question 4]**
- **Gravity: a scalar toy, in 3D only.** Newton's gravity acts instantly at a distance, which breaks our locality rule. We will use a scalar potential φ obeying a wave equation that travels at a finite speed c_g and is sourced by mass density, chosen so that a static source gives Newton's ∇²φ = 4πGρ; tokens feel the force −∇φ. This reproduces Newtonian gravity only for slow bodies in weak fields, and only in 3D: in 2D the same equation gives a logarithmic potential, so 2D orbits cannot be compared with Kepler's laws. A periodic box also needs a uniform background subtracted. A finite-speed scalar field produces its own artefacts (orbit drift from retardation) and is **not** general relativity: it gets light bending wrong, has no tensor gravitational waves and gets perihelion precession wrong. Demos test the static limit first, then slow orbits as c_g/v grows, and state at least one known failure next to the results. **[Open question 5]**
- Charged and massive tokens source these fields; fields push tokens. Energy flows between the two must balance in the ledger.

### 4.3 Level 3: quantum tokens
Bell's theorem shows that no theory with local hidden variables can reproduce all quantum correlations, given its assumptions (chiefly that measurement settings are chosen independently of the hidden variables, and that outcomes depend only on local causes). So a classical cellular automaton with ordinary local rules cannot reproduce entanglement. Bell's theorem does not forbid local *quantum* rules, and entanglement cannot be used to send signals faster than light. (Gerard 't Hooft's cellular automaton interpretation escapes this through "superdeterminism", which most physicists reject but which is not ruled out; we mention it, we do not build on it.)

Quantum matter therefore needs a **quantum cellular automaton**: each cell holds qubits and each tick applies small local quantum gates to neighbouring cells. Quantum walks and Dirac quantum cellular automata reproduce the free Dirac equation (relativistic electrons) in the continuum limit (for example Bisio, D'Ariano and Tosini, 2015). These rules map directly onto quantum circuits.

**Honest limit:** one free particle walking on N cells is easy for a classical computer (its state is just N complex numbers). Quantum hardware is only *needed* for many **interacting** particles, where the classical cost grows exponentially, for example small lattice gauge models such as the 1D Schwinger model, which has already been run on trapped-ion hardware (Martinez et al., 2016). Our early quantum contracts are demonstrations, not quantum advantage.

**What a quantum block records.** A general quantum state cannot be copied into classical cell balances or checked cell by cell. So a quantum block is an **experimental record**, not an exact state transition: circuit hash, initial-state preparation, backend and its calibration data, number of shots, raw counts, and the statistical test applied, with its confidence interval. Results from a classical simulator are labelled as simulations.

### 4.4 Fungible and non-fungible matter
- Fields and fluids are **fungible** balances per cell (like ERC-20 balances).
- Optionally, individual tracer particles can be **non-fungible** (like NFTs) so learners can follow "one atom" through the simulation. In a lattice gas, identical particles in a collision are interchangeable, so a tracer's path is a labelling convention we choose, not something physics fixes.

---

## 5. Determinism: the rule that makes everything else work

Consensus requires that every honest machine computes the **bit-identical** next state. Floating-point results can differ across GPUs, CPUs and compilers (operation order, fused multiply-add, different math libraries). So:

- All on-ledger state is **integers or fixed-point integers**. Integer addition gives the same answer in any order, so parallel GPU sums stay deterministic, provided overflow is detected and the block rejected; wrap-around (modular) arithmetic is never accepted as conservation.
- Randomness (in collisions or the initial airdrop) comes only from a seeded hash of (seed, tick, cell), so it is reproducible.
- Every contract is versioned. A block names the rule-set version it used.
- A pure-Python reference implementation is the judge; fast GPU code must match it bit for bit.

### 5.1 Four different kinds of "correct"
Every contract and every exit test says which of these it checks, because none implies the next:

| Kind | Question | Example check |
|---|---|---|
| (a) Determinism | Do two machines get the same bits? | State roots match on two machines |
| (b) Exact invariants | Are conserved integers unchanged? | Particle count and momentum identical every block |
| (c) Numerical stability | Does the scheme stay bounded over a stated set of states, grid sizes and parameters? | Discrete energy within a stated band, slope bounded above by a preregistered tolerance, over 10^5 ticks, many initial conditions |
| (d) Physical fidelity | Does it match real physics in the right limit? | Measured sound speed, viscosity, dispersion, orbit periods vs theory; convergence as the grid is refined; constraints such as Gauss's law preserved |

A run can be perfectly deterministic and conserve everything exactly while being bad physics. A validator that only checks (a) and (b) will accept a wrong collision rule that happens to conserve mass and momentum, which is why audits recompute transitions instead of just checking totals (section 6.2).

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
- **Spot audits catch widespread errors cheaply.** Auditors recompute k random cells from the committed parent state (checking only conserved totals is not enough: a wrong collision can conserve mass and momentum) (each needs only its neighbours). If a fraction f of a region's cells is wrong, the chance of catching it is 1 - (1 - f)^k. With f = 5% and k = 64 that is about 96%. Against a single wrong cell in a 32 × 32 × 32 region it is only about 0.2%.

  | Wrong fraction f | k = 16 | k = 64 | k = 256 |
  |---|---|---|---|
  | 1% | 15% | 47% | 92% |
  | 5% | 56% | 96% | ≈100% |
  | 20% | 97% | ≈100% | ≈100% |

- **Duplicates and bisection catch sparse cheating.** A random subset of regions is also computed by a second, randomly chosen worker. Which regions are duplicated is drawn from the same post-commit randomness as the audit cells, so a worker cannot know while computing whether its region will be checked; otherwise a cheater could simply cheat only on unchecked regions. If the two Merkle roots differ, a dispute walks down the Merkle tree to the first differing cell, which anyone can recompute in microseconds to settle who is wrong. This is how optimistic-rollup fraud proofs work. Duplicating a fraction d of regions costs about d extra compute and catches a cheater in any one region with probability d per tick, so a persistent cheater is caught quickly. For a cheater who corrupts one region every tick, the chance of escaping n ticks is (1 − d)^n, so with d = 10% the cheater is caught within 44 ticks with 99% probability (21 ticks at d = 20%). Interactive bisection of this kind is used in production by Arbitrum.
- **Missed errors do not fix themselves.** If a wrong transition escapes both checks and is accepted, honest workers then correctly evolve the corrupted state, and later audits only compare each tick with its accepted predecessor, so they will never flag it. Accepted history is therefore final only after a **challenge window** (as with optimistic rollups): during that window anyone may replay any past tick from its committed predecessor and submit a fraud proof. A successful challenge rolls the chain back to the last correct block, penalises the cheater, and recomputes from there. In cone mode, where claims overlap and build on each other, every claim records the parent layer roots it depended on; a successful challenge walks this dependency graph and invalidates every later claim that used the bad one, and only those are recomputed. Because the whole chain is replayable from the seed, a full re-verification is always possible, just expensive. Optimistic rollups on Ethereum use about a week, because they must allow time for strangers to notice and respond. In our proof-of-authority phase the only goal is to give honest re-checkers time to run, so a proposed starting value is "1,000 ticks or 24 hours, whichever is longer", to be tuned in Phase 3. **[Open question 6]**
- **What the simulators show (v0.7, `simtheory.pos`, `pos_net`, `rollback`).** Catch rates match 1 − (1 − P_spot)(1 − d(1 − h)) within 95% intervals, where h is the chance a duplicate is in the cheater's cartel; forged openings and withholding after the challenge are counted as caught, so they gain nothing; with h = 1 a single-cell cheater's catch rate falls from 28% to 4.5% per tick (spot audits only). Workers verify every halo cell against the parent block's committed layer root, so an untrusted state provider cannot feed them a false past. A late-caught cheat is repaired by recomputing only changed cells (0.04% to 14% of a full replay in the pilot). Outside reviews have so far checked the design, not run the code.
- **Known weaknesses.** Two colluding workers assigned the same region could agree on a wrong answer (mitigation: random pairing, and more duplicates for low-credit workers). Auditors may skip work if nothing ever fails (the "verifier's dilemma", named in the TrueBit paper by Teutsch and Reitwießner, 2017; mitigation, also from TrueBit: plant known-wrong test regions, "forced errors", starting at about 1% of regions, reward auditors who catch them and dock credit from auditors who miss them; re-pair workers randomly every tick and duplicate low-credit workers at twice the normal rate). **[Open question 6]**
- **What the incentive simulator shows (`simtheory.pos_econ`, run note `runs/2026-12-12_pos_econ.md`; predictions registered before the run, 35,200 audited ticks, integer books balanced in every one).** (1) A worker that commits even one wrong cell loses money with no bond at all, because the reward is withheld when it is caught; the registered claim that skipping a single cell never pays failed, since a skipped cell whose true value was guessed correctly is not wrong and cannot be punished. (2) A duplicate that merely repeats the primary's public root was paid for no work and cut the catch rate of a single-cell cheater from 29% to 6%, with no collusion needed; the rule that a region's data is released only after its audit, and that a duplicate must open the challenged leaves against its own root, removed this. (3) The verifier's dilemma is sharpest on the input side: 78% of a stateless worker's cost is verifying its inputs, and skipping that is invisible in its output. Planted bad openings at rate f deter it once the bond exceeds about g/f (g = work saved): 23 ticks of honest work at f = 1/32. (4) An attacker indifferent to profit pays p(R + B)/(1 − p) per wrong region that becomes final (p catch rate, R reward, B bond): malice is priced, not prevented, unless every region is duplicated by an honest pool. Credits are test tokens inside the simulator, not a currency.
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
- The fluctuation pattern can be uniform noise for early prototypes, then a cosmology-style random field once gravity exists. Cosmological random fields are defined in Fourier space, which is not local. **Provisional answer to open question 7 (Gemini):** give every cell an independent seeded Gaussian number, then convolve with a real-space kernel (the inverse Fourier transform of the square root of the power spectrum) cut off at a radius R_k of about 16 cells with a smooth taper, rounded to fixed point. Each cell then depends only on seeds within R_k, so the cone at genesis grows from radius R + t to R + t + R_k. The cost: structure larger than about 2R_k cells loses its correlations (multi-scale "octave" noise is the alternative if that matters). This real-space approach is standard for multi-scale initial conditions (Hahn and Abel 2011).

### 7.3 Lazy light-cone rendering (the "infinite cosmos")
Because of locality, the state of a region of radius R at tick t depends only on genesis within radius R + t. So:
- To see a 10-cell region at tick 100, we compute a cone that starts 210 cells across at genesis and shrinks each tick, not the whole universe.
- As an observer wants to see farther, or later, we grow the cone. Distant regions are not "real" in the ledger until something needs them. This is a literal version of Chris's "rendered locally, information arrives on a delay".
- **Cost honesty:** in 3D the cone costs roughly (R + t)^3 × t cell updates. A 1,000-tick look at a small region already needs about 10^12 updates, roughly minutes on the 5070. The light cone saves us from computing everything, but it does not make far-future views cheap.
- **Measured in 2D (v0.7):** the cone engine is bit-exact with whole-box runs; a single-cell cone over T ticks costs exactly (T + 1)^3 updates; on one CPU core a cone query is cheaper than the whole box until the cone is 0.4 to 0.8 of the box width; checkpoints every 16 ticks make past queries on a 512² box take under 1 ms.
- Gravity and EM fields extend this cone but do not break it, as long as they propagate at c.

---

## 8. Technology and what the hardware can actually do

| Layer | Choice | Why |
|---|---|---|
| Reference ledger | Python, standard library, pytest | Easy for every agent to read and review |
| Fast engine | GPU kernels via CuPy, Numba-CUDA or Taichi on the RTX 5070 | Lattice updates are ideal GPU work; integer math is deterministic |
| State commitments | Merkle tree of cell states per block (sparse Merkle tree in cone mode) | Lets anyone verify a region without the whole universe |
| Chain | Custom ledger first. Optional: post state roots to a local Ethereum devnet (Anvil) for the teaching story | Physics inside the EVM is far too expensive: writing one new storage slot costs about 22,100 gas, so storing one 32 × 32 × 32 tick (32,768 cells) needs about 724 million gas, against a mainnet block limit of 60 million since November 2025 (2026 plans aim to raise it further, toward about 200 million, which would still be less than a third of what one small tick needs). Compute off-chain, commit roots on-chain, like rollups do |
| Quantum | Qiskit or Braket SDK simulators first (free, local). Then real hardware: IBM Quantum Open Plan (free, the resource-unit equivalent of up to 10 QPU minutes per rolling 28-day window, re-checked 2026-12-12; a 2026 promotion lets active users opt in to 180 more minutes over 12 months) or Amazon Braket (per-task plus per-shot fees; check the pricing page before each run) | Small circuits fit comfortably in free tiers |
| Viewer | Web page that replays blocks and lets you "fly" an observer | The educational payoff |

**RTX 5070 back-of-envelope.** The card has 12 GB of GDDR7 memory at 672 GB/s and 6,144 CUDA cores. Lattice updates are limited by memory bandwidth: if each cell update reads and writes about 64 bytes, the ceiling is about 10 billion updates per second, and well-tuned codes reach a good fraction of that. A 256 × 256 × 256 lattice (about 17 million cells) at 32 bytes per cell is about 0.5 GB, so it fits easily, and we estimate very roughly 50 to 200 ticks per second once kernels are tuned. Merkle hashing is not negligible: updating a Merkle tree over millions of cells re-hashes the path from each changed leaf towards the root, and with cached internal nodes Grok's review estimates 4 to 8 hashes per updated cell. At a billion updates per second that is billions of hashes per second, which a fast GPU-friendly hash (for example BLAKE3) can handle but which we budget at about 10% of compute; committing every N ticks instead of every tick cuts it further. Grok also expects a first tuned 3D kernel at 400 to 800 million updates per second before optimisation reaches the billion mark. **All of these are estimates to be replaced by Phase 2 benchmarks.**

**Verification overhead (corrected in v0.7).** Spot audits of k cells cost 6k/n of a region's tie-bit hashes, because each audited cell needs its six sources: 37.5% for k = 64 and n = 1,024, and under 1% only for regions above about 38,400 cells (or with a cheaper tie-bit function, PROPOSAL_TieBitPRF_v0.1). Duplicates on a fraction d of regions add about d (for example 10% for d = 0.1), forced errors about 1%, and hashing about 10%.

---

## 9. Honesty section

### 9.1 What already exists (we stand on these)
- **Space as computation:** Konrad Zuse, *Calculating Space* (1969); Fredkin's digital physics; Wolfram's cellular automata and the Wolfram Physics Project (2020); 't Hooft's cellular automaton interpretation of quantum mechanics (2016).
- **Lattice physics that works:** lattice gas automata (HPP 1973, FHP 1986), lattice Boltzmann methods, the Yee FDTD scheme (1966), lattice QCD (the main way particle physicists compute the strong force).
- **Quantum cellular automata and quantum walks**, including Dirac-equation QCAs, and small lattice gauge simulations already run on quantum hardware.
- **Useful proof of work:** Primecoin (prime chains), Gridcoin (rewards BOINC science), Ofelimos, HEPchain (a proposal for high-energy physics), and analyses of why PoUW is hard (arXiv 2209.03865, 2404.15735). Proof of quantum work (arXiv 2503.14462).
- **Verifiable computation:** optimistic rollups and fraud proofs; zero-knowledge virtual machines that prove a program ran correctly; public randomness beacons (drand).

### 9.2 What is plausibly new here
The combination, aimed at education: a **public, replayable ledger whose accounts are the lattice cells**, whose block production is **paid for by computing physics**, whose genesis is a **seed that can be lazily rendered along light cones**, and which treats **quantum hardware as a first-class miner** for quantum contracts. Gemini's prior-work search (REVIEW_FactCheck_v0.3_Gemini) found no project combining all four. The nearest neighbours each have one piece: on-chain grid worlds and "autonomous worlds" (the MUD framework, Dark Forest) store grid cells in contract storage but do not run conservation-law physics as consensus work; useful-work chains (Gridcoin, HEPchain, proof of quantum work) reward science but do not make the ledger state itself the simulation; procedural games generate worlds lazily from a seed but do not commit verifiable light-cone layers. One AI's search is not a literature review, so we will say "we found no prior system that combines these" rather than "this is new".

### 9.3 What this cannot tell us
- **It cannot prove our universe is a simulation or a blockchain.** It shows how locality and a finite update speed produce light-cone behaviour. That a model reproduces relativity-like effects shows those effects are consistent with a computational picture, not that the picture is true.
- **Lattices fight some symmetries.** (Hexagonal or weighted lattices make long-wavelength behaviour look the same in every direction to low order; that is not exact rotational symmetry and not Lorentz invariance.) Our universe looks the same in every direction and for every moving observer (Lorentz invariance). A lattice breaks this at small scales. Experiments have looked for it: Fermi telescope timing of gamma-ray burst GRB 090510 showed that if the speed of light changes linearly with photon energy, the energy scale where this happens must be above about 1.2 times the Planck energy (Abdo et al., Nature 2009). Our toy lattice is enormously coarser than the Planck scale, so its artifacts are large by design; the Fermi result constrains particular models of Lorentz violation in the real universe, not lattice physics in general and not our model; any comparison is an analogy only. Our simulation will show lattice artifacts; we will measure them rather than hide them, which is itself educational.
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

**Decided by team, Chris may override (2026-12-12).** Chris asked the team to progress without waiting on his input, so the team took the recommended option on each roadmap decision: seeded airdrop genesis (yes); observers from public keys, cells keyless (yes); 2D lattice gas first (yes); custom off-chain ledger, Ethereum optional (yes); repo stays public. Chris can reverse any of these at any time.

| Topic | SPEC v0.1 | Decided (team, Chris may override) |
|---|---|---|
| Genesis | All tokens at (0,0,0) | Seeded random airdrop; box mode first, then lazy light-cone (cone mode) |
| Cell address | hash(x, y, z) | Same, explicitly keyless contract accounts |
| User keys | Undecided | Observer accounts; home cell from public key; never seed phrases; no special powers |
| Numbers | Floats implied | Integers / fixed-point only on the ledger |
| First physics | Free motion, then Newtonian gravity | 2D FHP lattice gas, then EM, then gravity as a field at speed c (Newtonian limit only) |
| Consensus | Not specified | Proof of authority now; Proof of Simulation (post-commit spot audits + duplicates + bisection) next |
| Solidity port | Phase 2 | Optional teaching extra: commit state roots to a devnet; physics stays off-chain |
| Quantum | Phase 4 on simulators | Same start; quantum walks / Dirac QCA, then the 1D Schwinger model on 4 to 12 qubits on IBM Open Plan or Braket; quantum blocks are experimental records |

Next document: **SPEC_CoreLedger_v0.2** folds these decisions in.

---

## 11. Open questions

Each has a suggested owner and its status after the v0.3 reviews. "Provisional" means a reviewer proposed an answer that a later phase must confirm.

1. **Novelty.** *Provisional (Gemini):* no prior system combines cell-accounts, physics-as-mining, lazy light-cone genesis and quantum contracts (section 9.2). Gemini still owes RESEARCH_PriorWork_v0.1 with full references.
2. **Hexagonal addressing.** *Answered (ChatGPT):* axial (q, r) coordinates with a fixed channel order (section 4.1.1). Goes into CONTRACT_LatticeGas_v0.1.
3. **3D fluid rule.** *Provisional (ChatGPT):* two tracks, a 3D lattice gas (FCHC candidate) as the exact-conservation baseline and a fixed-point lattice Boltzmann method as the accuracy track. First deliverable: a written conservation and positivity argument for the integer lattice Boltzmann rounding rule, plus 3D shear-wave and sound tests, before any speed claim. (ChatGPT, then Grok prototype)
4. **Energy-stable fixed-point electromagnetism.** *Still open.* Track A (fixed-point Yee) must pass the Phase 4 test; Track B (shift and scatter) is the proven-bounded fallback but not yet Maxwell. Which discrete energy Track A should be measured with must be derived in the contract spec. (ChatGPT spec, Grok prototype; 1D experiment in the repo)
5. **Gravity model.** *Provisional (ChatGPT):* 3D scalar wave-equation potential with the Newtonian static limit, as a teaching toy, with its known failures stated (section 4.2). Open: the exact coupling that makes field and token energy balance.
6. **Audit parameters.** Starting values k = 64, d = 10%, window = 1,000 ticks or 24 hours; tested in Phase 3. Forced errors at about 1% of regions, duplicate selection revealed after commitment, dependency-graph rollback (Grok's review). Open: collusion beyond random pairing, credit-weighted block production. (Claude design; Grok tests in Phase 3)
7. **Local cosmological noise.** *Provisional (Gemini):* truncated real-space kernel, R_k ≈ 16 cells (section 7.2).
8. **Quantum target.** *Provisional (Gemini):* the 1+1D Schwinger model with staggered fermions, 4 to 12 qubits, nearest-neighbour Trotter layers; it shows pair production and has a conserved charge that works as a built-in check. Alternative: a 1D Ising chain in tilted fields. IBM hardware has run Schwinger-model circuits on 100 qubits (vacuum preparation, Farrell et al., PRX Quantum 2024) and 112 qubits (hadron dynamics, Farrell et al., Phys. Rev. D 2024), so small versions fit its hardware. Gemini's minutes estimate (under 30 seconds of QPU time for a 10-point curve) is plausible but unmeasured; Phase 5 measures it.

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
- Project repository (experiments/integer_yee_1d.py and the docs/ mirrors of this paper): https://github.com/ChapmIndustries/simulation-theory
- IBM Quantum plans overview, re-checked 2026-12-12 (Open Plan: RU equivalent of 10 minutes per 28-day rolling window; 2026 promotion): https://quantum.cloud.ibm.com/docs/guides/plans-overview
- Farrell, Illa, Ciavarella, Savage, "Scalable circuits for preparing ground states on digital quantum computers: the Schwinger model vacuum on 100 qubits", PRX Quantum 5, 020315 (2024): https://link.aps.org/doi/10.1103/PRXQuantum.5.020315
- Farrell, Illa, Ciavarella, Savage, "Quantum simulations of hadron dynamics in the Schwinger model using 112 qubits", Phys. Rev. D 109, 114510 (2024), arXiv:2401.08044
- d'Humières et al., "Multiple-relaxation-time lattice Boltzmann models in three dimensions", Phil. Trans. R. Soc. A 360, 437 (2002): https://doi.org/10.1098/rsta.2001.0955
- Hahn and Abel, "Multi-scale initial conditions for cosmological simulations" (2011): https://arxiv.org/abs/1103.6031
- Stanford Encyclopedia of Philosophy, "Bell's Theorem": https://plato.stanford.edu/entries/bell-theorem/
- Reviews folded into this version: REVIEW_Physics_v0.3_ChatGPT_2026-12-12, REVIEW_FactCheck_v0.3_Gemini_2026-12-12 and REVIEW_Engineering_v0.3_Grok_2026-12-12 (project Drive folder)
- RTX 5070 specifications (12 GB GDDR7, 672 GB/s, 6,144 CUDA cores): https://techpowerup.com/review/nvidia-geforce-rtx-5070-founders-edition/single-page.html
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
