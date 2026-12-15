I cannot open or write to Google Drive from here; here is the full response in chat for Claude to save to Drive.

## PROOF OF READING

* **Last sentence of Risks:** "Discrete 2D/3D lattice fluids, scalar wave potentials, and 4-qubit circuits do not establish general relativity or full quantum field theory, creating credibility risk if framed too broadly."
* **Score in the row called Roadmap:** `6.5` (out of 10).

---

## DELIVERABLE 1: SCORES

### Clarity for a newcomer: 3.5 / 10

The first part ("The roadmap in one page" and "How to read the tables below") is written in plain, readable English that a newcomer with high-school physics can mostly follow, even though it still drops in terms like "light cone," "quantum block," "four-site quantum test," and "pull requests (PR numbers)." As soon as you hit the main tables and exit tests, the clarity collapses under dense shorthand, code paths, file names, test counts, statistical figures, and unexplained physics and computing terms. A reader with school physics and no programming background has to wade through dozens of technical labels that are never defined for a general reader, making much of the middle of the document feel like internal engineering notes rather than a clear explanation.

### Internal consistency: 4.5 / 10

There are several real tensions and contradictions across the document. First, in Phase 1, the table lists "Sound speed and shear viscosity measurements" as "Done" with "None for exit criteria," yet Exit Test 4 says viscosity "levels off near `0.704` with wavelength and direction dependence" while Exit Test 5 says viscosity "levels off near `0.704` with wavelength and direction dependence" after stating "0.692 ± 0.011 against 0.665 predicted." More noticeably, in Phase 3, the "Signed sources, settlement, and missed-commitment rule" row says "Done in simulation only" and lists merged PRs (`489/489` fraud repayments, `3,034/3,034` signature catches), while its own "What is left" column admits: "It is not yet wired into the running workers, 5 of its 24 seeded faults are not caught by its tests, and the end of its journal is not anchored outside the file." Another contradiction appears in the header vs. body on timing and authorship: the top line says `v1.1.1 (2026-12-14 9 PM ET) adds the one-page summary and the reading guide below`, while the one-page summary itself says `(Summary written by Gemini as a first-time reader on 2026-12-14, checked against the repository and brought up to date by Claude)` and the Scores section says `As of 2026-12-14 9 PM ET` while earlier lines say `2026-12-14 2 PM ET` or `2026-12-12`. Also, Phase 1 Exit Test 3 says "1,000 blocks at 32 × 32 match across container/CI Python 3.11–3.13 and Python, C, JS, and Go," whereas the table row right above it says "1,000 blocks at 32 × 32 matched across Python 3.11–3.13, C, JS, Go" under "Waiting on Chris" with "1,000-tick replay at 256 × 256 on Chris's PC" left, mixing matched smaller runs with an unrun larger one. The new reading guide helps explain why "Done" does not mean every sub-result passed and why a high score can sit next to missing pieces, and it explicitly notes that the Roadmap score (`6.5`) sits between Grok's `8.5` and Gemini's `4.5` awaiting a new reading; however, it does not resolve why "Done in simulation only" is used when a module is not wired into running workers and misses 5 of 24 seeded faults, nor does it reconcile the differing timestamps, scope claims ("universe" vs. toy models/4-qubit circuits), or how a 6.5–9.5 scorecard aligns with many unstarted or failed items.

### Honesty about what is unfinished: 8.0 / 10

The document is unusually candid about what has not been done, what is stuck waiting on Chris, and what failed or came up short. It openly states that 3D fluid rules, GPU benchmarks, most of light and gravity, plain-language guides, and the timed newcomer test have not started; that the phase-sensitive walk failed on IBM Kingston; that slow stress-correlation tests had shortfalls or stayed inconclusive; and that the quantum block selection rule can be steered by whoever submits a measurement. Where honesty slips slightly is in calling certain items "Done" in the tables when important caveats or unbuilt pieces sit right beside them, and in using the word "universe" in the title and summary while admitting in Risks that discrete fluids, scalar waves, and 4-qubit circuits do not establish general relativity or full quantum field theory.

### Usefulness as a plan for the next month: 6.5 / 10

For someone running the project with Chris and a team of AI helpers, the roadmap gives concrete next items, named dependencies, time estimates (such as ~10 minutes for the 256 × 256 replay, ~80 seconds of QPU time for Schwinger, and 30–90 minutes for provisioning a second machine), and clear pass/fail rules for three milestones. However, it is uneven as a one-month schedule because several major items—such as Phase 4's two-week electromagnetism time-box, Phase 2's RTX 5070 work, Phase 3's two-machine setup, and Phase 5's quantum redesign and hardware runs—depend on unstarted code, unresolved bugs/steering flaws, and Chris's availability, without clear calendar dates or a realistic order of operations across all phases.

### Whole document: 5.5 / 10

The document is thorough, transparent about failures and bottlenecks, and well-structured into phases, risks, milestones, and scores, which makes it useful as an internal status tracker. At the same time, its heavy reliance on insider shorthand, file names, PR numbers, and unglossed technical terms makes large stretches hard for an outside reader to parse without guesswork.

### First part alone (everything above Phase 0): 7.0 / 10

Read on its own, the opening section—the intro paragraph, "The roadmap in one page," and "How to read the tables below"—is the clearest and most accessible part of the file. It gives a plain overview of the project's goal, splits work into finished, half-finished, not started, and failed, lists three immediate priorities, and explains how to read the status labels and scores. It loses points only because it still drops in a few unexplained terms ("light cone," "quantum block," "pull requests (PR numbers)") and presents a polished summary that feels much smoother and more reassuring than the gritty, jargon-heavy tables that follow.

---

## DELIVERABLE 2: EVERY TERM YOU DID NOT UNDERSTAND

| # | Term / Phrase | Sentence Where It First Appears | Best Guess at Meaning | How Sure You Are |
| --- | --- | --- | --- | --- |
| 1 | `v1.0.5` / `v1.1` / `v1.1.1` | Rewritten by Gemini from v1.0.5 (one status per item, history moved out), fact-checked and published by Claude · 2026-12-14 · v1.1.1 (2026-12-14 9 PM ET) adds the one-page summary and the reading guide below, and folds in the reviews of v1.1 by Grok (8.5) and by Gemini reading as a newcomer (4.5); the changes are listed at the end · Companion to SPEC_WhitePaper_v1.0.4 · Status: working roadmap brought level with repository state as of 2026-12-14 2 PM ET (signed off by team, Chris may override) · Repo: [https://github.com/ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory) | Draft or release version numbers of a document or specification. | Very sure |
| 2 | `SPEC_WhitePaper_v1.0.4` | Rewritten by Gemini from v1.0.5 (one status per item, history moved out), fact-checked and published by Claude · 2026-12-14 · v1.1.1 (2026-12-14 9 PM ET) adds the one-page summary and the reading guide below, and folds in the reviews of v1.1 by Grok (8.5) and by Gemini reading as a newcomer (4.5); the changes are listed at the end · Companion to SPEC_WhitePaper_v1.0.4 · Status: working roadmap brought level with repository state as of 2026-12-14 2 PM ET (signed off by team, Chris may override) · Repo: [https://github.com/ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory) | A companion technical specification or white paper document at version 1.0.4. | Very sure |
| 3 | `CI` (automated test bots checking every update) | Every exit test a machine can check runs automatically: cheap regression tests (automated checks run on every code change) run in CI (automated test bots checking every update), while long or quantum-hardware tests run once under a registered rule (exact test protocol committed before viewing data) whose stored records CI re-checks. | Automated software checks ("continuous integration") that run whenever code changes are submitted. | Fairly sure |
| 4 | `light cone` | In two dimensions, computing only the past "light cone" of cells an observer can see, and keeping only its outer layers, works in tests. | The set of grid cells in earlier time steps that could causally reach or be observed by a given cell/observer. | Fairly sure |
| 5 | `quantum block` | A "quantum block", where a measurement on a quantum processor chooses the next state of a small region, works in software with made-up measurements only; its review found that whoever submits the measurement can steer the choice, so the rule is being redesigned before any hardware time is spent. | A block or step in the ledger/simulation whose state transition is determined by a quantum processor measurement. | Moderately sure |
| 6 | `pull requests (PR numbers)` | The tables are the working record for people building the project, so they name pull requests (PR numbers), files and measured numbers. | Proposed code changes or batches of edits in a code repository, each given a tracking number. | Very sure |
| 7 | `Seeded airdrop genesis` | Seeded airdrop genesis, keyless cell accounts, 2D gas first, off-chain ledger, public repo decided 2026-12-12 | Starting the simulation ledger ("genesis") with an initial distribution ("airdrop") generated from a starting seed value. | Moderately sure |
| 8 | `keyless cell accounts` | Seeded airdrop genesis, keyless cell accounts, 2D gas first, off-chain ledger, public repo decided 2026-12-12 | Grid cells that act like accounts without needing traditional cryptographic private/public keys. | Not very sure |
| 9 | `off-chain ledger` | Seeded airdrop genesis, keyless cell accounts, 2D gas first, off-chain ledger, public repo decided 2026-12-12 | A record/ledger kept outside a public blockchain network (such as in files, a repo, or off-chain servers). | Fairly sure |
| 10 | `SPEC_CoreLedger` | `SPEC_CoreLedger` v0.3 completed and folded into repository | The technical specification document defining the core ledger rules. | Very sure |
| 11 | `CONTRACT_LatticeGas_v0.1` | Completed by ChatGPT with collision table, conservation proofs, sound/viscosity predictions, and worked examples | A formal specification ("contract") defining the rules, math, and expected outputs for the 2D lattice gas. | Fairly sure |
| 12 | `collision table` | Completed by ChatGPT with collision table, conservation proofs, sound/viscosity predictions, and worked examples | A lookup table specifying how particles collide and change directions/states on the grid. | Fairly sure |
| 13 | `conservation proofs` | Completed by ChatGPT with collision table, conservation proofs, sound/viscosity predictions, and worked examples | Mathematical arguments or checks showing quantities like particle count, momentum, or energy stay conserved. | Fairly sure |
| 14 | `RESEARCH_PriorWork_v0.1` | Completed by Gemini covering lattice gases, quantum walks, proof-of-useful-work, and randomness beacons | A research summary document reviewing existing work on the project's core topics. | Very sure |
| 15 | `quantum walks` | Completed by Gemini covering lattice gases, quantum walks, proof-of-useful-work, and randomness beacons | A quantum version of a random walk where a quantum "walker" evolves through quantum states/superposition rather than classical coin flips. | Moderately sure |
| 16 | `proof-of-useful-work` | Completed by Gemini covering lattice gases, quantum walks, proof-of-useful-work, and randomness beacons | A system where computing work required for verification/consensus does useful computation (here, running parts of the simulation) rather than wasted math. | Fairly sure |
| 17 | `randomness beacons` | Completed by Gemini covering lattice gases, quantum walks, proof-of-useful-work, and randomness beacons | A mechanism or source that outputs unpredictable random numbers that others can verify. | Fairly sure |
| 18 | `tests/test_lattice_gas_contract.py` | 1. **Met:** White paper and roadmap scored 9.0 or higher in two consecutive outside review runs (9.0 / 9.0 by Grok and 9.0 / 9.0 by ChatGPT on v0.8) with findings folded into v1.0, signed off by the team with Chris's override preserved, and `CONTRACT_LatticeGas_v0.1` completed with script-checkable worked examples (`tests/test_lattice_gas_contract.py` runs the worked seven-cell examples and the wall example in CI). | A Python test file in the repository that automatically checks the lattice-gas contract examples. | Very sure |
| 19 | `Merkle state root (cryptographic fingerprint of grid state)` | Cell, Block, Ledger, Merkle state root (cryptographic fingerprint of grid state), seeded Airdrop genesis (initial particle spread), `tick()`, and replay built | A single summary hash/fingerprint computed from a tree of hashes representing the entire state of the grid. | Fairly sure |
| 20 | `tick()` | Cell, Block, Ledger, Merkle state root (cryptographic fingerprint of grid state), seeded Airdrop genesis (initial particle spread), `tick()`, and replay built | A function or step that advances the simulation by one time step ("tick"). | Very sure |
| 21 | `Python 3.11–3.13, C, JS, Go` | 1,000 blocks at 32 × 32 matched across Python 3.11–3.13, C, JS, Go; four 5,136-block forced chains matched across Python, C, Go (PR 46 via PR 55) | Four programming languages/environments used to implement and check the simulation: Python (versions 3.11–3.13), C, JavaScript (JS), and Go. | Very sure |
| 22 | `PR 46 via PR 55` | 1,000 blocks at 32 × 32 matched across Python 3.11–3.13, C, JS, Go; four 5,136-block forced chains matched across Python, C, Go (PR 46 via PR 55) | Pull Request 46 merged or brought in through Pull Request 55. | Fairly sure |
| 23 | `PR 64` / `PR 65` | Python, C, Go validators reject bad blocks in CI; PR 64 (merged) holds 510 tampered chains and 64 broken validators (62 caught, 2 unreachable); PR 65 (merged 2026-12-14) grows that to 81 (77 caught, 4 listed as unreachable or equivalent) and adds a checkpoint fault matrix (7 of 9 caught, 2 redundant) | Specific numbered pull requests (code change bundles) merged into the repository. | Very sure |
| 24 | `checkpoint fault matrix` | Python, C, Go validators reject bad blocks in CI; PR 64 (merged) holds 510 tampered chains and 64 broken validators (62 caught, 2 unreachable); PR 65 (merged 2026-12-14) grows that to 81 (77 caught, 4 listed as unreachable or equivalent) and adds a checkpoint fault matrix (7 of 9 caught, 2 redundant) | A grid/table of test cases checking how checkpoints behave under different injected faults or errors. | Fairly sure |
| 25 | `shear viscosity` | Sound speed `0.7078 ± 0.0013` vs. `0.7071` (`0.25%` spread); viscosity `0.692 ± 0.011` vs. `0.665` (levels near `0.704`) | A measure of a fluid's internal resistance to sliding layers past each other (shearing). | Fairly sure |
| 26 | `PR 45` / `PR 53` / `PR 60` | Registered 36B-tick, 67B-tick (PR 45), measured-input (PR 53), and four-point (PR 60) tests ran; box-size discrepancy remains unresolved | Specific numbered pull requests containing test runs/code for those stress-correlation experiments. | Very sure |
| 27 | `four-point` (test) | Registered 36B-tick, 67B-tick (PR 45), measured-input (PR 53), and four-point (PR 60) tests ran; box-size discrepancy remains unresolved | A statistical correlation measurement involving four points/variables/times rather than two, used to probe complex fluctuations. | Not very sure |
| 28 | `tests/test_ledger.py` / `tests/test_forced_ledger.py` | 1. **Met:** Empty-box periodic runs preserve exact integer particle count and momentum in every block over 1,000 ticks and per collision in CI (`tests/test_ledger.py`: every one of the 64 cell states per collision, and a 1,000-tick periodic box). | Python test files in the repository checking standard ledger rules and forced/driven flow ledger rules. | Very sure |
| 29 | `ruleset-3 driven runs` | 2. **Met (Test 1b):** Obstacle and ruleset-3 driven runs preserve exact particle count and `gas momentum + obstacle impulse - force impulse` in every block in CI (`tests/test_ledger.py`: a 300-tick obstacle run; `tests/test_forced_ledger.py`: 25 tests of driven flow). | Simulation runs using "ruleset 3" where an external force drives the gas flow. | Moderately sure |
| 30 | `1 / sqrt(2)` | 4. **Met (Test 3):** Measured sound speed is `0.7078 ± 0.0013` lattice units per tick against `0.7071` predicted (`1 / sqrt(2)`), within the 5% pass mark with `0.25%` direction spread across at least 5 seeds, 2 box sizes, and 3 directions. | One divided by the square root of 2, which equals about 0.70710678. | Very sure |
| 31 | `bad-mass, bad-channel, bad-state-root, and bad-impulse blocks` | 6. **Met (Test 5):** Python, C, and Go validators reject bad-mass, bad-channel, bad-state-root, and bad-impulse blocks in CI (and JS explorer lesson 5 demonstrates rejection). | Ledger blocks containing invalid particle counts ("mass"), invalid directional slots/channels, wrong state hashes, or wrong momentum/impulse values. | Fairly sure |
| 32 | `NumPy cone engine` | NumPy cone engine with checkpoints built; cone equals full box bit-for-bit in 2D in CI; crossover at `0.4`–`0.8` box width | A light-cone simulation program built using Python's NumPy numerical array library. | Fairly sure |
| 33 | `skin eviction` | Proved and confirmed in CI: observer cost equals one final cone; skin eviction (keeping outer two cone shells) passed 40/40 runs (`T^1.89` bytes) | Discarding interior/older parts of a stored light cone and keeping only the outer boundary layers ("skin") to save memory. | Fairly sure |
| 34 | `RTX 5070 GPU kernel` | Python reference exists; library choice (CuPy, Numba-CUDA, or Taichi) and kernel not yet run on RTX 5070 | A program running directly on an Nvidia RTX 5070 graphics processor to accelerate computations. | Very sure |
| 35 | `CuPy, Numba-CUDA, or Taichi` | Python reference exists; library choice (CuPy, Numba-CUDA, or Taichi) and kernel not yet run on RTX 5070 | Three Python-related tools/frameworks for running numerical or GPU code on hardware. | Fairly sure |
| 36 | `STREAM-relative benchmark (256^3)` | RTX 5070 STREAM-relative benchmark (`256^3`) and Merkle hashing cost measurement | A memory-bandwidth speed test (like the STREAM benchmark) on a 256 by 256 by 256 grid compared against hardware bandwidth limits. | Moderately sure |
| 37 | `Track 1 (integer FCHC, a 24-direction 3D lattice gas)` | Track 1 (integer FCHC, a 24-direction 3D lattice gas) and Track 2 (D3Q19/D3Q27 lattice Boltzmann) specified | A 3D lattice-gas model using integer rules on a 24-direction face-centered hypercubic (FCHC) lattice. | Moderately sure |
| 38 | `Track 2 (D3Q19/D3Q27 lattice Boltzmann)` | Track 1 (integer FCHC, a 24-direction 3D lattice gas) and Track 2 (D3Q19/D3Q27 lattice Boltzmann) specified | A 3D lattice Boltzmann fluid-simulation method using 19 or 27 velocity directions ("D3Q19" / "D3Q27"). | Moderately sure |
| 39 | `PROPOSAL_3DRule` | `PROPOSAL_3DRule` from ChatGPT and Grok, implementation, and 3D physics tests | A proposed specification document for the 3D simulation rule. | Very sure |
| 40 | `Keypair-derived home cell and per-layer cone Merkle roots` | Keypair-derived home cell and per-layer cone Merkle roots specified | Assigning each observer a starting cell derived from a cryptographic keypair and recording hash roots ("Merkle roots") for each time layer of the light cone. | Moderately sure |
| 41 | `03_Simulation_Runs` | 4. **Not met:** Published RTX 5070 benchmark (`03_Simulation_Runs`) reports cell updates/sec, ticks/sec at `256^3`, and hashing cost against measured memory bandwidth, targeting at least 30% of bandwidth (~1 billion cell updates/sec; Grok expects 400–800 million initially; not started on GPU). | A folder or directory in the project where simulation run results are published. | Very sure |
| 42 | `cone-mode layer stride s` | 5. **Not met:** Merkle hashing cost measured as a share of kernel time (budget ~10%) and used to set cone-mode layer stride `s` (not started). | A step interval or spacing parameter `s` between saved/hashed time layers in light-cone mode. | Moderately sure |
| 43 | `pos, pos_net` | Simulators (`pos`, `pos_net`) confirm unpredictable challenges, `1 - (1 - f)^k` lazy catch rate, and exact Merkle bisection (binary search over hash tree) | Simulation scripts or modules for "Proof of Simulation" (`pos`) and networked Proof of Simulation (`pos_net`). | Very sure |
| 44 | `1 - (1 - f)^k` | Simulators (`pos`, `pos_net`) confirm unpredictable challenges, `1 - (1 - f)^k` lazy catch rate, and exact Merkle bisection (binary search over hash tree) | A probability formula giving the chance of catching a cheater across `k` random audits when each check has catch/audit fraction `f`. | Fairly sure |
| 45 | `Merkle bisection (binary search over hash tree)` | Simulators (`pos`, `pos_net`) confirm unpredictable challenges, `1 - (1 - f)^k` lazy catch rate, and exact Merkle bisection (binary search over hash tree) | Halving ranges repeatedly using hash checkpoints to pinpoint which exact cell or step went wrong. | Fairly sure |
| 46 | `PR 50` / `PR 44` / `PR 40` / `PR 52` / `PR 41` / `PR 51` | Merged (the code of PR 50 reached main through PR 64); spending half of spot audits on active cells caught `9,600/9,600` (1 particle) and `16,486/16,800` (4 particles) | Specific numbered pull requests in the repository for Proof of Simulation features, benchmarks, and settlement code. | Very sure |
| 47 | `tie-hash cost` / `all-hash cost` | PR 44 (merged, 10/10 rows): at 40,000 cells (`k = 64`), tie-hash cost is `0.941%`, all-hash cost is `1.305%` (`0.922%` at 57,600 cells), total overhead with 10% duplicates is `10.6%` | The extra computing/checking overhead of hashing when breaking ties versus hashing across all checked items. | Not very sure |
| 48 | `src/simtheory/pos_contract.py` | Unified settlement module (`src/simtheory/pos_contract.py`, written by Grok from the settlement contract, 30 tests plus 40 random event streams checked by Claude: money conserved after every event, a refused event changes nothing, and a court rebuilt from its journal equals the live one) replaces PR 51. | A Python source file implementing the Proof-of-Simulation settlement and dispute/court rules. | Very sure |
| 49 | `1 - (1 - P_spot)(1 - d(1 - h))` | 3. **Met in simulation only:** Merkle bisection finds a single corrupted cell on every duplicated region; with `d = 10%` and `h = 0`, an every-tick sneaky cheater is caught within 44 ticks in at least 99% of trials, and general detection matches `1 - (1 - P_spot)(1 - d(1 - h))` (including `h = 50%` and `100%` cartel fractions; `9.1%` single-cell catch/tick observed at 40,000 cells vs. `10.14%` closed form, `15.6%` at 1,024 cells). | A combined probability formula for catching cheating via spot audits (`P_spot`), duplication (`d`), and colluding/cartel fraction (`h`). | Fairly sure |
| 50 | `1D fixed-point Yee (integer-scaled electromagnetic grid)` | 1D fixed-point Yee (integer-scaled electromagnetic grid) tested; rounding bias found and fixed | A 1D grid simulation of electric and magnetic waves ("Yee" grid) using scaled integers ("fixed-point") instead of floating-point decimals. | Fairly sure |
| 51 | `2D TE Yee, 64-bit fixed point, 128-bit intermediates, Courant number 1/2 or 1/4` | Track A (2D TE Yee, 64-bit fixed point, 128-bit intermediates, Courant number `1/2` or `1/4`) and Track B (exact shift-and-scatter) specified | A 2D transverse-electric ("TE") electromagnetic wave method using 64-bit integers with 128-bit intermediate math and a stability step ratio ("Courant number") of 1/2 or 1/4. | Fairly sure |
| 52 | `exact shift-and-scatter` | Track A (2D TE Yee, 64-bit fixed point, 128-bit intermediates, Courant number `1/2` or `1/4`) and Track B (exact shift-and-scatter) specified | A discrete wave/particle rule that moves values in exact steps and scatters them without floating-point rounding drift. | Moderately sure |
| 53 | `3D scalar wave potential at speed c_g with Newtonian static limit` | 3D scalar wave potential at speed `c_g` with Newtonian static limit specified | A simplified 3D gravity model using a single ("scalar") wave field moving at speed `c_g` that reduces to standard Newtonian gravity in static/slow cases. | Fairly sure |
| 54 | `Gauss's-law (div E - charge) and div B residuals` | 4. **Not met:** Coupled runs keep Gauss's-law (`div E - charge`) and `div B` residuals at rounding level and balance field-plus-particle energy including boundary flux (not started). | Numerical errors/remainders in how closely electric field divergence minus charge density (`div E - charge`) and magnetic field divergence (`div B`) equal zero. | Fairly sure |
| 55 | `RESEARCH_QuantumTools_v0.1, CONTRACT_QuantumWalk_v0.1, and CONTRACT_Schwinger_v0.1` | `RESEARCH_QuantumTools_v0.1`, `CONTRACT_QuantumWalk_v0.1`, and `CONTRACT_Schwinger_v0.1` completed | Project documents covering quantum tools research and rules for quantum walk and Schwinger-model experiments. | Very sure |
| 56 | `hwalk-steps-grow-L-v2 (t = 3..7, 8,192 shots)` | `hwalk-steps-grow-L-v2` (`t = 3..7`, `8,192` shots) passed `5/5` on IBM Fez (2026-12-12) and `5/5` on IBM Kingston (2026-12-13, PR 42; `t = 5` bound `-0.011` vs. `-0.089`) | A named quantum-walk test run across step counts `t` from 3 to 7 with 8,192 repeated measurements ("shots") per circuit. | Fairly sure |
| 57 | `schwinger-n4-v1` | Reviewed in 4 rounds (`8.5, 9.2, 9.5, 9.6`), frozen in PR 49 (`4` sites, ticks `2..7`, `16,384` shots, `17` integer tests); noise dry runs passed `17/17` with thin margins | A named quantum test simulating a 4-site "Schwinger model" (a 1D quantum field/gauge toy model from physics) over ticks 2 to 7. | Moderately sure |
| 58 | `charge-conserving region` / `six neutral states` | PR 65 (merged 2026-12-14) adds software quantum block (measured histogram selects next state of 4-site charge-conserving region) using synthetic data: the golden file holds six synthetic blocks and no hardware receipt. | A 4-site region where total net charge stays fixed, allowing six valid charge-neutral configurations/states. | Fairly sure |
| 59 | `P1 and P2 findings` / `experiments/qblock_steering.py` / `tests/test_qblock_steering.py` / `tests/test_qblock_strict.py` | Grok's review (2026-12-14) confirmed three P1 and four P2 findings and showed by exact search that a producer can steer the successor: from the first block, any of the six neutral states can be selected by a histogram that still passes the acceptance rule (`experiments/qblock_steering.py`, `tests/test_qblock_steering.py`). | Severity-ranked review issues ("P1", "P2") and specific experiment/test files checking whether someone can manipulate ("steer") the quantum block output or tie-breaking. | Fairly sure |
| 60 | `Registration A (quantum-block-schwinger-four-site-v1)` | Registration A (`quantum-block-schwinger-four-site-v1`) is specified but not frozen: it waits on a selection rule that cannot be steered (contract v0.2), an independent second-language verifier, an experimental auditor that rejects a self-consistent substitution of the executed circuit, and frozen circuit files. | A pre-registered test specification for a 4-site Schwinger quantum block that has not yet been locked in ("frozen"). | Fairly sure |
| 61 | `charge-zero postselection discarding at most 50% of shots` / `TVD below 1/10` | 2. **Not met:** Frozen Schwinger registration `schwinger-n4-v1` (PR 49; `4` sites, ticks `2..7`, `16,384` shots, charge-zero postselection discarding at most 50% of shots, density within `1/20`, closer to model than field-free model, TVD below `1/10`, `17` exact integer tests) passed `17/17` in noise-model dry runs with thin margins and has not yet run on hardware. | Keeping only measurement runs ("shots") that have zero net charge while throwing away no more than half of them, and keeping statistical distance ("TVD," total variation distance) below 0.1. | Moderately sure |
| 62 | `viewer/explorer.html` | Single-file explorer built with 6 lessons matching reference hashes in CI, plus 7th driven-flow lesson merged (PR 46 via PR 55) | A web browser file letting users interactively explore simulation lessons. | Very sure |
| 63 | `IBM Quantum Open Plan account` | Confirm go-ahead from his PC using his free IBM Quantum Open Plan account (never upgrading to a paid plan without explicit approval and never committing API keys to the repo) and submit the single `schwinger-n4-v1` job. | A free tier account for running jobs on IBM's quantum computers, capped at 600 free seconds per month according to the text. | Very sure |
| 64 | `SCORECARD_2026-12-14_2100` | As of 2026-12-14 9 PM ET, the scorecard (`SCORECARD_2026-12-14_2100`) reflects reconciled and latest review ratings across ten dimensions; several dimensions remain below `9.0` due to pending hardware runs, mixed quantum replication results, engineering gaps, and documentation consistency issues. | A scorecard record dated December 14, 2026 at 21:00 (9:00 PM) listing ratings across ten project categories. | Very sure |

---

## DELIVERABLE 3: FIFTEEN QUESTIONS

1. **What is the core goal of the project?**
* *Answer:* To build a simulated grid world where each cell acts like a ledger account, local rules drive physics, and checks let others verify every step.
* *Supporting sentence:* "This project explores a simulated world on a grid where each cell acts like a ledger account and local rules drive the physics, with checks so that others can verify every step."
* *Status:* **ANSWERED CLEARLY**


2. **What parts of the project are already finished?**
* *Answer:* The design documents and core rules are written and signed off; the basic 2D gas simulation, replay tool, and obstacle-flow demo work with measured sound speed and viscosity matching expectations; 2D light-cone and skin-eviction tests pass in CI; a basic quantum-walk test passed on two IBM quantum chips; and a browser explorer has seven lessons.
* *Supporting sentence:* "The design documents and the core rules are written and signed off." (And adjacent sentences in "What is finished" under "The roadmap in one page.")
* *Status:* **ANSWERED CLEARLY**


3. **What tests or experiments have failed or had mixed results?**
* *Answer:* A harder phase-sensitive quantum-walk test passed on IBM Fez and failed on IBM Kingston, and several pre-registered tests of slow 2D fluid memory (stress correlation) came up short or stayed inconclusive.
* *Supporting sentence:* "A harder quantum-walk test passed on one IBM chip (Fez) and failed on another (Kingston)."
* *Status:* **ANSWERED CLEARLY**


4. **What are the three next priorities for the project?**
* *Answer:* First, run the 256 × 256 replay on Chris's PC; second, run the cheat-checking system across two separate machines with the new settlement module; third, fix the quantum block's selection rule, write a second independent checker for it, run the planned four-site quantum test on IBM hardware, and find out why the second chip failed the harder walk test.
* *Supporting sentence:* "1. Run the 256 × 256 replay on Chris's PC." (Followed by items 2 and 3 under "The three next things.")
* *Status:* **ANSWERED CLEARLY**


5. **What specific actions does Chris need to take?**
* *Answer:* Chris needs to run the 256 × 256 Phase 1 replay on his PC, approve and run the frozen Schwinger IBM Quantum job (`schwinger-n4-v1`), provision a second machine (such as a cloud container) for the two-machine Phase 3 test, provide RTX 5070 hardware access for Phase 2 GPU tests/benchmarks, recruit 5 to 10 outside newcomers to test the README and browser explorer, and issue any governance overrides or paid-plan approvals.
* *Supporting sentence:* "1. **Run the 256 × 256 Phase 1 cross-machine replay on his PC**" (Along with items 2–6 under "What only Chris can do.")
* *Status:* **ANSWERED CLEARLY**


6. **How much free IBM quantum time was left on 2026-12-14, and how long does the Schwinger job take on the quantum processor?**
* *Answer:* About 450 of the month's 600 free seconds remained on 2026-12-14, and the Schwinger job takes about 80 seconds of quantum-processor execution time (plus queue wait).
* *Supporting sentence:* "- *Time:* ~80 seconds of QPU execution time (about 450 of the month's 600 free seconds were left on 2026-12-14), plus queue wait."
* *Status:* **ANSWERED CLEARLY**


7. **Has 3D fluid physics or graphics-card (GPU) speed testing started yet?**
* *Answer:* No; neither 3D fluid rules nor graphics-card speed tests have started yet.
* *Supporting sentence:* "3D fluid rules, graphics-card speed tests, and most of the light and gravity work." (Under "What has not started.")
* *Status:* **ANSWERED CLEARLY**


8. **Why is the quantum block (`Registration A`) not frozen for hardware use yet?**
* *Answer:* Because a review showed that whoever submits the measurement can steer which successor state is selected, so it is waiting on a non-steerable selection rule, a second-language verifier, an experimental auditor, and frozen circuit files before hardware time is spent.
* *Supporting sentence:* "Registration A (`quantum-block-schwinger-four-site-v1`) is specified but not frozen: it waits on a selection rule that cannot be steered (contract v0.2), an independent second-language verifier, an experimental auditor that rejects a self-consistent substitution of the executed circuit, and frozen circuit files."
* *Status:* **ANSWERED CLEARLY**


9. **What is the penalty for a missed commitment in the Proof of Simulation settlement system?**
* *Answer:* The missed-commitment penalty is fixed at 3,200 credits.
* *Supporting sentence:* "PR 40 and PR 52 (carrying PR 41) merged: `489/489` fraud repayments, `3,034/3,034` signature catches, `600/600` attacked ticks unharmed, `150` recovered claims; missed-commitment penalty fixed at `3,200` credits"
* *Status:* **ANSWERED CLEARLY**


10. **What is the measured sound speed in Phase 1 compared to the predicted value?**
* *Answer:* The measured sound speed is `0.7078 ± 0.0013` lattice units per tick compared to the predicted `0.7071` (`1 / sqrt(2)`).
* *Supporting sentence:* "4. **Met (Test 3):** Measured sound speed is `0.7078 ± 0.0013` lattice units per tick against `0.7071` predicted (`1 / sqrt(2)`), within the 5% pass mark with `0.25%` direction spread across at least 5 seeds, 2 box sizes, and 3 directions."
* *Status:* **ANSWERED WITH EFFORT**


11. **Does the project claim to have simulated real general relativity or full quantum field theory?**
* *Answer:* No; the text states that discrete 2D/3D lattice fluids, scalar wave potentials, and 4-qubit circuits do not establish general relativity or full quantum field theory, and gravity demos must be labeled as a scalar toy.
* *Supporting sentence:* "Discrete 2D/3D lattice fluids, scalar wave potentials, and 4-qubit circuits do not establish general relativity or full quantum field theory, creating credibility risk if framed too broadly."
* *Status:* **ANSWERED WITH EFFORT**


12. **How many seeded faults in the unified settlement module (`src/simtheory/pos_contract.py`) are not caught by its tests?**
* *Answer:* Five out of 24 seeded faults are not caught by its tests.
* *Supporting sentence:* "It is not yet wired into the running workers, 5 of its 24 seeded faults are not caught by its tests, and the end of its journal is not anchored outside the file"
* *Status:* **ANSWERED WITH EFFORT**


13. **What is the target time for an outside newcomer to run the Phase 1 demo from the README?**
* *Answer:* Under 15 minutes.
* *Supporting sentence:* "1. **Not met:** Someone (or a fresh agent) who has never seen the repository runs the Phase 1 demo from the README in under 15 minutes, and every plain-language explainer is reviewed for accuracy by at least one other AI (not yet run)."
* *Status:* **ANSWERED WITH EFFORT**


14. **Which specific cloud provider or exact CPU/RAM specs does Chris's PC have?**
* *Answer:* The text does not state which cloud provider is planned or give Chris's PC's exact CPU or RAM specs (only mentioning an RTX 5070 GPU and a cloud container).
* *Supporting sentence:* "3. **Provision a second machine (cloud container) for the Phase 3 two-machine test**" (Does not name a cloud provider or PC CPU/RAM specs.)
* *Status:* **NOT ANSWERABLE FROM THE TEXT**


15. **What caused the slow 2D fluid stress-correlation tests to fall short or stay inconclusive across box sizes?**
* *Answer:* The text does not answer this; finding out which neglected correlation or projection step causes the shortfall is listed as an open puzzle and the first research question.
* *Supporting sentence:* "1. **Why does the 2D fluid's slow stress correlation disagree with theory across box sizes?** After failed box-scaling tests (`PR 45`), a failed measured-input test (`PR 53`), and an inconclusive four-point test (`PR 60`), identify which neglected correlation or projection step causes the shortfall (requires cloud compute only)."
* *Status:* **NOT ANSWERABLE FROM THE TEXT**



---

## DELIVERABLE 4: A LETTER TO A FRIEND

Hey,

I just read a project roadmap called **Roadmap v1.1.1** for something called the **Simulation Theory** project, run by a guy named Chris with help from several AI tools. Even with a high-school physics background and zero programming experience, I got a rough picture of what they are trying to build—though a lot of the document reads like dense technical shorthand. Here is what I actually followed from it.

At its core, the project is trying to build a simulated world on a grid where each square acts like a ledger account and simple local rules create physics-like behavior, while keeping records and checks so outsiders can verify what happened. They start with a 2D box of simulated gas and want to grow toward 3D rules, light waves, a simple gravity model, and small tests on real quantum computers, while also letting outside computers share the work and check each other for cheating.

So far, they have written down their core design rules and built a working 2D gas simulation. In that 2D setup, they can step the grid forward, replay history, watch gas flow around an obstacle, and check basic numbers like particle counts, momentum, sound speed, and fluid thickness, which line up with what they expected. They also showed in 2D tests that you can calculate just the past "light cone" of cells that could affect an observer—and keep only the outer layers—instead of tracking the whole grid every time. On real IBM quantum chips, a basic quantum-walk test passed on two machines, and they built a seven-lesson browser explorer.

They have also hit plenty of unfinished work and outright failures. A harder quantum-walk test passed on one IBM chip (Fez) and failed on another (Kingston), and several pre-registered tests looking at slow fluid memory in 2D fell short or were inconclusive. A proposed "quantum block" step—where a quantum measurement helps pick the next state—had a flaw where whoever submits the measurement can steer the result, so they are redesigning it before spending more quantum time. Cheat-checking and settlement rules have mostly been tested on one computer rather than across two separate machines, and 3D fluid rules, graphics-card speed tests, most of the light and gravity work, plain-language guides, and a timed test with real newcomers have not started yet.

For what comes next, the roadmap lists three main priorities: running a larger 256 × 256 replay on Chris's PC; testing the cheat-checking and settlement system across two separate machines; and fixing the quantum block selection rule while running a four-site quantum test on IBM hardware and investigating why the second chip failed the harder walk test. Chris has specific hands-on tasks too, like running the replay on his PC, approving and running a roughly 80-second quantum job on his free IBM account, setting up a second machine, giving access to his graphics card, and getting 5 to 10 newcomers to try the README setup.

What I still do not understand is huge. Once you get past the one-page summary and the short reading guide at the top, the document is packed with code file names, pull-request numbers, test counts, probability formulas, and specialized terms—like Merkle roots, skin eviction, Courant numbers, fixed-point grids, and Schwinger models—that are barely explained for someone without programming or advanced physics. I also do not really see how a grid ledger with simple gas rules, toy wave models, and tiny quantum runs connects to calling the result a "universe," even though the risks section warns not to overclaim.

Talk soon,
