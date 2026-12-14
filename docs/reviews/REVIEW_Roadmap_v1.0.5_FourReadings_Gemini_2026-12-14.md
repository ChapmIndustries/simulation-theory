# Gemini reads roadmap v1.0.5 four ways: newcomer, project manager, funder, non-programmer (2026-12-14)

Saved by Claude from the chat https://gemini.google.com/app/80b1801651201627 (full roadmap text pasted in; the
proof-of-reading line matches the file: title, heading of the fourth section, last sentence).

## How it was used (Claude)

- **Scores: clarity for a newcomer 5.5, internal consistency 5.0, honesty about what is unfinished 6.5,
  usefulness as a plan for the next month 6.0.** The lowest scores any document of this project has had.
  ChatGPT scored the same text 9.2 from a partial static read. The roadmap row of the scorecard falls to 7.0.
- **The cause is real:** the text is five point releases layered on each other. A status note at the top says
  "where the text says in review, read merged", and the tables below still say in review; the scorecard
  paragraph says every row is 9.0 or above while its own table shows 8.7 and 8.6; phases are headed "Done
  except..." while listed sub-parts are open. Gemini quotes each contradiction (part 2 below).
- **What happens next:** the roadmap is rewritten from the current state as version 1.1 (one status per item,
  history moved to its own file), not patched again. Handed to Gemini and ChatGPT at the end of this run.
- Part 4 (what only Chris can do) and part 5's eight edits were read in the chat and are summarised here: run
  the 256 x 256 replay on his PC; approve the IBM jobs; a second machine for Proof of Simulation; the RTX 5070
  for the GPU kernel; 5 to 10 newcomer testers; decisions on paid plans. Eight edits: one authoritative status
  per pull request; split "simulation or partial" from "complete" in phase headers; make the scorecard
  paragraph match its table; lock the missed-commitment rule; say what cone mode has not built; remove stale
  "in review"; define terms at first use; give counts behind every "Met".

## The reply, verbatim, parts 1 to 3 and the start of part 4

Gemini said

Cannot open or write to Google Drive from here; full answer given below in this chat for Claude to save to Drive. — Title: # Roadmap v1.0.5: from idea to a working ledger universe — Fourth section heading: ## Phase 2: GPU speed and lazy light cones — Last complete sentence: All of this is **simulation only**.

PART 1: READ AS A NEWCOMER
For a bright 16-year-old

Term: point release of v1.0 — Section: Opening header block — Rewording: A small numbered update to version 1.0 that fixes text, status, or organization without changing the main design.

Term: pull requests (PR54, pull request 46, etc.) — Section: Opening header block / Status note — Rewording: Proposed bundles of code or text changes submitted to the shared project folder for review before being merged in. When a pull request is merged, its changes become part of the main project.

Term: CI — Section: Rule for every phase — Rewording: Automated test bots that run checks every time someone updates the code. They catch mistakes automatically without a human clicking every test.

Term: registered / preregistered / registration committed first — Section: Rule for every phase / Summary table / Phase 1 — Rewording: Writing down the exact rule, numbers, and test plan in advance before looking at the experiment results. That stops the team from moving the goalposts after seeing the numbers.

Term: Merkle state root / Merkle root / Merkle bisection — Section: Phase 1 / Phase 2 / Phase 3 — Rewording: A single cryptographic fingerprint summarizing a whole grid or history of states so anyone can check if one piece was altered. Bisection splits a disputed range in half repeatedly to pinpoint the exact bad step.

Term: Airdrop genesis — Section: Phase 1 — Rewording: Starting the simulation at tick zero by dropping an initial spread of gas particles across the grid instead of starting from a single point.

Term: vortices — Section: Phase 1 — Rewording: Swirling eddies or whirlpools in a fluid. Behind an obstacle in flowing gas, these swirls form and shed downstream.

Term: impulse — Section: Phase 1 — Rewording: The change in momentum caused by a force acting over time, such as gas particles bouncing off an obstacle and pushing it.

Term: lazy light cones / cone mode — Section: Phase 2 — Rewording: A shortcut that calculates only the cells whose past could possibly affect the region and time you are looking at. Anything outside that causal cone is skipped until needed.

Term: RTX 5070 / CuPy / Numba-CUDA / Taichi — Section: Phase 2 — Rewording: The RTX 5070 is a graphics card (GPU) with many parallel cores for fast math. CuPy, Numba-CUDA, and Taichi are Python tools that run array math on a graphics card.

Term: FCHC / D3Q19 / D3Q27 — Section: Phase 2 — Rewording: Names of 3D grid models for fluid simulation. FCHC is a 3D lattice-gas grid with 24 velocity directions, while D3Q19 and D3Q27 are lattice-Boltzmann velocity sets with 19 or 27 directions.

Term: Skin eviction — Section: Phase 2 — Rewording: Dropping older interior history that is no longer needed and keeping only the outer boundary layers ("skin") of past light cones. That keeps memory growth much smaller over long runs.

Term: beacon state machine / drand / commit-reveal — Section: Phase 3 — Rewording: A timed randomness system that posts unpredictable numbers only after workers lock in their work. drand is a public randomness network, and commit-reveal makes parties lock in a hidden value before revealing it.

Term: bonds / slashed / escrow — Section: Phase 3 — Rewording: A bond is money or credits locked up as a security deposit that can be forfeited ("slashed") if a worker cheats. Escrow holds funds or fees safely until conditions are met.

Term: Schwinger model / qubits — Section: Phase 5 — Rewording: The Schwinger model is a simplified 1D physics model of charged particles interacting with an electric field. Qubits are quantum bits used by a quantum computer.

For a retired engineer who has never used GitHub

Term: repository (repo) / main — Section: Opening header block / Status note — Rewording: A version-controlled project directory containing all source code, data logs, and documentation. main is the primary accepted branch of that codebase.

Term: SPEC_WhitePaper_v1.0.4 / SPEC_CoreLedger_v0.3 / CONTRACT_LatticeGas_v0.1 — Section: Opening header block / Phase 0 — Rewording: Project specification and contract documents defining exact data structures, rules, math tolerances, and acceptance criteria. Think of a "contract" here as a formal mathematical and algorithmic specification.

Term: proof of authority — Section: Phase 3 — Rewording: A consensus or block-production method where known, authorized nodes produce blocks rather than anonymous miners competing with hash power.

Term: auditor commit-reveal — Section: Phase 3 — Rewording: A two-step protocol where an auditor commits a cryptographic hash of a challenge before seeing all responses, then reveals the inputs to prove fairness.

Term: Ethereum devnet (Anvil) / Solidity contract — Section: Phase 3 — Rewording: Anvil is a local simulated Ethereum test network running on one machine. A Solidity contract is a small program deployed on that chain to record state roots.

Term: 2D TE Yee in 64-bit fixed point with 128-bit intermediates — Section: Phase 4 — Rewording: A two-dimensional transverse-electric Yee electromagnetic grid solved using scaled integer arithmetic (fixed point) instead of floating point. Intermediate products use 128-bit precision before rounding back to 64 bits to limit rounding error.

Term: Courant number — Section: Phase 4 — Rewording: The dimensionless ratio c * dt / dx governing explicit wave time-stepping stability. In grid units per tick, 1/2 or 1/4 means a wave advances half or a quarter of a cell per step.

Term: shift-and-scatter exact transport automaton — Section: Phase 4 — Rewording: A discrete rule that moves values between neighboring cells and mixes them via an exact orthogonal or permutation step. Because the update is unitary or exact on integers, quadratic energy norms stay invariant.

Term: wavenumbers / dispersion / phase and group velocity — Section: Phase 4 — Rewording: Wavenumber is spatial frequency (2 * pi / wavelength), and dispersion is how wave frequency varies with wavenumber. Phase velocity tracks individual wave crests, while group velocity tracks the speed of a wave packet or energy envelope.

Term: Gauss's-law residuals (div E minus charge density and div B) — Section: Phase 4 — Rewording: Numerical departures from Maxwell's divergence equations on the discrete grid. Tracking them checks whether electric divergence matches charge and magnetic divergence stays zero.

Term: Dirac quantum cellular automaton — Section: Phase 5 — Rewording: A discrete-time, discrete-space quantum walk rule whose continuum limit matches the relativistic Dirac equation.

Term: shots / readout mitigation / charge-zero postselection — Section: Phase 5 — Rewording: Shots are repeated runs of a quantum circuit to build outcome counts. Readout mitigation corrects measurement errors using calibration data, and charge-zero postselection keeps only measurement outcomes with zero net charge.

Term: total variation distance (TVD) / bootstrap 99.5% bound — Section: Phase 5 — Rewording: TVD is half the sum of absolute differences between two probability distributions, measuring how far apart they are. A bootstrap bound estimates uncertainty by repeatedly resampling data rather than assuming a simple formula.

Term: Green-Kubo / slow stress correlation / finite-box discrepancy — Section: Phase 1 / History of the Phase 1 stress-tail tests — Rewording: Green-Kubo relates transport coefficients like viscosity to time integrals of equilibrium stress fluctuations. Here, measured stress correlations over time and box sizes differ from theoretical predictions.

Term: 16.6 cost ratio / 16.6 times a bare recomputation — Section: What a 9.5 out of 10 needs next / History of Phase 3 exit tests — Rewording: Computing a region with full verification, signatures, and protocol overhead costs 16.6 times as much as simply running the raw calculation once without verification.

PART 2: READ AS A PROJECT MANAGER
Phase-by-phase and exit-test audit

For each phase and exit test below, (a) = what done means from the text alone, (b) = whether it is done from the text alone, and (c) = what evidence the text gives.

Phase 0: Agree the design (this week)

(a) What done means: White paper and roadmap v1.0 signed off by the team after two consecutive outside passes at 9.0 or higher with no unaddressed outside review findings (non-responding reviewers after two relay attempts do not block), marked "Chris may override"; five team decisions taken; SPEC_CoreLedger v0.3, CONTRACT_LatticeGas_v0.1, and RESEARCH_PriorWork_v0.1 completed, with script-checkable worked examples in CONTRACT_LatticeGas_v0.1.

(b) Whether it is done: Yes — marked Done in the Summary table and Phase 0 header.

(c) Evidence given: v0.8 scored 9.0 / 9.0 by Grok (third round) and 9.0 / 9.0 by ChatGPT across two consecutive passes; ChatGPT's two P1 and six P2 wording findings folded into v1.0; SPEC_CoreLedger v0.3, CONTRACT_LatticeGas_v0.1, and RESEARCH_PriorWork_v0.1 stated as done; v1.0.1 and v1.0.2 point releases on 2026-12-13.

Phase 0 Exit Test:

(a) White paper and roadmap scored 9 or higher in two consecutive runs with no unaddressed outside review finding (after two relay attempts), team sign-off as v1.0 marked "Chris may override", and script-checkable worked examples in CONTRACT_LatticeGas_v0.1.

(b) Yes — treated as met when v1.0 was signed off.

(c) Two consecutive 9.0 scores on v0.8 from Grok and ChatGPT and completion of CONTRACT_LatticeGas_v0.1 (no specific pass metric or script output quoted for the worked-example check).

Phase 1: A 2D fluid on a ledger, box mode

(a) What done means: Cell, Block, Ledger, Merkle state root, seeded Airdrop genesis, tick() running FHP contract, conservation check rejecting bad blocks, replay tool, viewer, obstacle-flow vortex demo with conserved particle count and gas-plus-obstacle impulse, and all exit tests (1, 1b, 2, 3, 4, 5, 6) passing, including 256 × 256 cross-machine replay on Chris's PC.

(b) Whether it is done: No — Left: exit test 2 at 256 × 256 on Chris's PC (~10 minutes).

(c) Evidence given: Code, replay tool, viewer, and obstacle-flow demo built; 1,000 blocks at 32 × 32 matched across container (Python 3.13), CI (Python 3.11–3.13), and Python, C, JS, and Go; four 5,136-block forced chains matched across Python, C, and Go; 510 validation cases passed in Python, C, and Go (PR 47).

Phase 1 Exit Tests:

Test 1 (Empty-box conservation): (a) Exact integer particle count and momentum identical in every block of a 1,000-tick periodic run, plus per-collision checks. (b) Yes ("Met, checked on every code change" / "Met, in CI"). (c) Checked on every code change / in CI (no numeric run count or failure count quoted).

Test 1b (Obstacle and driving-force conservation): (a) Exact particle count identical in every block; gas momentum plus obstacle impulse identical in every block; for ruleset 3 driven flow, momentum + obstacle impulse - force impulse constant in every block. (b) Yes ("Met, checked on every code change" / "Met, in CI"). (c) Checked on every code change / in CI (no specific run log or numeric tolerance quoted).

Test 2 (Cross-machine and cross-implementation determinism): (a) Two different machines (Chris's PC and a cloud container) replay the same 1,000 ticks on a 256 × 256 lattice and get identical state roots. (b) No — partly met at 32 × 32; 256 × 256 on Chris's PC is not done. (c) 1,000 blocks at 32 × 32 matched across Python 3.11–3.13 and across Python, C, JS, and Go; four 5,136-block forced chains matched across Python, C, and Go.

Test 3 (Sound speed): (a) Fixed variant and density in periodic box, at least 5 seeds, at least 2 box sizes, left/right peaks tracked, small-wavenumber dispersion fit, mean speed within 5% of predicted 1 / sqrt(2) lattice units/tick across at least 3 directions with seed spread and direction bias reported. (b) Yes ("Met (registered)" / "Met (preregistered)"). (c) Measured 0.7078 ± 0.0013 vs. 0.7071 predicted, with direction spread 0.25%.

Test 4 (Viscosity): (a) Shear viscosity from sine-shaped shear-wave decay compared with contract prediction for chosen density, with result, uncertainty, wavelength, and direction class published (pass mark in contract spec). (b) Yes ("Met (registered)" / "Met (preregistered)"). (c) Measured 0.692 ± 0.011 vs. 0.665 predicted (within contract tolerance), confirmed by forced-channel method, leveling off near 0.704 with wavelength/direction dependence.

Test 5 (Tamper rejection): (a) Validator recomputes transitions from committed parent state and rejects bad blocks: wrong collision changing mass, wrong collision preserving mass/momentum but changing channels, mismatched state root, or mismatched obstacle impulse. (b) Yes ("Met, in CI" in Python, C, and Go; JS explorer lesson 5 shows forged-block rejection). (c) Tested in CI for Python, C, and Go, plus 510 validation cases in PR 47 (no specific pass/fail count given for the 510 cases in the summary).

Test 6 (Pre-registered physics claims): (a) Every physics claim beyond tests 3 and 4 commits analysis code, seeds, and reading rule before data, lists pilots, and publishes failures as failures. (b) Yes for everything merged ("Met for everything on main; the pull request 36 items count once it is merged"). (c) Registered tests listed for viscosity excess, direction dependence, channel flow, staggered momenta (PR 36), and fast-kernel random bits (PR 36), including three outcomes against expectation published as such.

Phase 2: GPU speed and lazy light cones

(a) What done means: RTX 5070 tick kernel matching Python reference bit-for-bit; 3D Track 1 (exact integer FCHC lattice gas) and Track 2 (fixed-point D3Q19/D3Q27 lattice Boltzmann with PROPOSAL_3DRule proof of exact mass/momentum and non-negative populations); cone-mode region queries with per-layer Merkle roots; keypair-derived observer accounts; unbounded-universe observer flight demo; all 7 exit tests passed.

(b) Whether it is done: No — 2D cone mode and observer/skin theorems are done on CPU, while GPU kernel, GPU-CPU test, benchmark, 3D tracks, cone claims with committed layers, and observer accounts remain.

(c) Evidence given: NumPy cone engine with checkpoints and crossover measured; cone-equals-box in 2D in CI; observer theorem and skin eviction proved and tested in CI (40/40 registered runs; exponent 1.89 vs. 2.44 baseline).

Phase 2 Exit Tests:

Test 1 (GPU = CPU): (a) GPU and CPU state roots identical for 1,000 ticks. (b) No — "Not started (needs Chris's PC)". (c) None (no GPU runs yet).

Test 2 (Cone = box): (a) A region rendered in cone mode equals, bit for bit, the same region from a box run large enough not to feel its walls. (b) Yes in 2D ("Met in 2D, in CI"). (c) Bit-for-bit equality in 2D checked in CI (no specific test count or grid size quoted).

Test 3 (3D fluid rules): (a) Each 3D track achieves shear-wave decay in 3 directions within 5% of predicted viscosity and sound speed within 5% of prediction; Track 2 provides a stability map over relaxation time, density, and flow speed with no overflow; Track 1 preserves exact conservation. (b) No — "Not started". (c) None.

Test 4 (GPU speed benchmark): (a) Published benchmark (03_Simulation_Runs) of cell updates/sec, ticks/sec at 256^3, and hashing cost in absolute terms and as % of STREAM-style measured card memory bandwidth; proposed pass mark at least 30% of measured bandwidth for 3D kernel (~1 billion cell updates/sec; miss profiles/re-estimates Phases 4–5 without blocking Phase 3). (b) No on GPU ("Not started on GPU; CPU numbers exist"). (c) CPU single-core cone-vs.-box crossover measured at 0.4 to 0.8 of box width; no GPU benchmark numbers yet.

Test 5 (Fingerprinting cost): (a) Merkle hashing measured as share of kernel time (budget ~10%) and cone-mode layer stride s chosen from that measurement. (b) No — "Not started". (c) None (only the ~10% budget and stride concept are stated).

Test 6 (Moving observer cost): (a) For a camera moving no faster than 1 cell/tick, compute for its whole viewing history equals one light cone of its last frame. (b) Yes ("New in v0.8; met (proved, and confirmed by a preregistered run, in CI)"). (c) Theorem proof and preregistered run confirmed in CI (no numeric run metrics quoted).

Test 7 (Skin eviction memory scaling): (a) Storing only outer two shells of each observer's past cone causes zero recomputation and grows as T^2. (b) Yes ("New in v0.8; met (proved under stated hypotheses; 40 of 40 registered runs, in CI)", noting keep-everything baseline grew at 2.44 vs. 2.5 advance threshold). (c) 40 of 40 registered runs in CI; byte exponent 1.89, 13x fewer stored bytes at T = 128, peak memory 4.1x lower.

Phase 3: Proof of Simulation

(a) What done means: Region assignment, worker signatures, region Merkle commitments, post-commitment challenges, k = 64 spot audits, d = 10% region duplication with Merkle bisection, challenge window (1,000 ticks or 24 hours, whichever is longer), bonds/credit, dependency-graph rollback for cone claims, dashboard demo, and all 8 exit tests met — including Test 8 on at least two physically separate machines with bonded stake-weighted assignment.

(b) Whether it is done: No — simulation only in part; Test 8 is not met (three processes ran on one machine, and assignment was not stake-weighted).

(c) Evidence given: Simulators (pos, pos_net), box-mode rollback (0.04%–14% of full replay), PR 40/41/44/50/51/52 simulation runs (e.g., 14/14 rows in PR 41 code inside PR 52; 600/600 attacked ticks unharmed; 150 undelivered claims recovered; 489/489 fraud repayments; 3,034/3,034 signature-check catches; 9,600/9,600 and 16,486/16,800 split-audit catches; 0.941% tie-hash / 1.305% all-hash audit cost at 40,000 cells).

Phase 3 Exit Tests:

Test 1 (Unpredictable challenges): (a) Challenges cannot be predicted before commitment (test worker pre-computing only audited cells fails). (b) Partly / simulation only ("Met in simulation"). (c) Simulation results in pos / pos_net (no specific trial count quoted).

Test 2 (Lazy cheater catch rate): (a) Measured spot-audit detection rate matches 1 - (1 - f)^k within statistical error over at least 1,000 trials. (b) Partly / simulation only ("Met in simulation"). (c) Simulation runs over at least 1,000 trials (exact numeric values not quoted in the exit-test block).

Test 3 (Sneaky cheater & bisection): (a) Bisection finds single bad cell every time a sneaky cheater's region is duplicated; with d = 10% and h = 0, active every-tick sneaky cheater caught within 44 ticks in at least 99% of trials; general rate matches 1 - (1 - P_spot)(1 - d(1 - h)). (b) Partly / simulation only ("Met in simulation"). (c) Simulation runs including h = 50% and 100% cartel fractions (no specific trial counts quoted).

Test 4 (Audit cost): (a) Measured spot-audit cost follows 6k/n of region tie hashes and is under 1% for regions of at least ~38,400 cells or ruleset-2 tie bits (with total/all-hash overhead reported). (b) Partly / simulation only ("Met as written, at 40,000 cells (pull request 44, merged; ten registered rows, all passed)", while cone-mode audits are not yet measured). (c) PR 44 ten registered rows passed: 0.941% tie-hash cost and 1.305% all-hash cost at 40,000 cells (k = 64), 0.922% all-hash at 57,600 cells, 10.6% total overhead with 10% duplicates, and 9.1% single-cell catch per tick at 40,000 cells (15.6% at 1,024 cells).

Test 5 (Late-cheat repair / rollback): (a) Historical challenge inside challenge window catches slipped bad transition, rolls back to last valid block and recomputes, and in cone mode invalidates only dependent claims. (b) Partly / simulation only ("Met in box mode ... not built for cone-mode claims"). (c) Box-mode rollback exact at 0.04% to 14% of full replay.

Test 6 (Intermittent cheater): (a) Intermittent cheater gains no advantage from guessing; per-cheating-tick detection matches 1 - (1 - P_spot)(1 - d(1 - h)) within statistical error. (b) Partly / simulation only ("Met in simulation"). (c) Simulation runs (no specific numeric figures quoted).

Test 7 (Skipping checks doesn't pay): (a) Auditors and workers missing forced errors or planted bad inputs lose bond/credit, with measured catch rate reported and skipping unprofitable once bond exceeds work saved divided by planting rate. (b) No / partly ("Partly met in the economic simulator"; two-source comparison not caught by PR 39; region-level forced errors for auditors not built; PR 51 and PR 52 differ on missed-commitment charge: 6,000 vs. 3,200 credits). (c) Economic simulator results (e.g., 23 ticks of honest work break-even at 1/32 planting rate; 489/489 fraud repayments; 3,034/3,034 signature catches; 9,600/9,600 and 16,486/16,800 split-audit catches).

Test 8 (Two physically separate machines): (a) All of the above measured on at least two physically separate machines exchanging real messages with bonded, stake-weighted assignment of regions and duplicates. (b) No ("New in v0.8; a first step taken, not met"). (c) Three processes on one machine (PR 41 code inside PR 52: 14/14 registered rows, 600/600 attacked ticks, 150 recovered claims, 8,517 vs. 7,500 credits / 9,045 with auditors, ~1.35% crash break-even, 16.6x cost ratio), without two machines or stake-weighted assignment.

Phase 4: Light and gravity (not started beyond 1D experiments)

(a) What done means: CONTRACT_Electromagnetism (Track A 2D TE Yee 64-bit fixed point with 128-bit intermediates, Courant 1/2 or 1/4; Track B shift-and-scatter exact transport) and 3D CONTRACT_Gravity (scalar wave potential at c_g with Newtonian static limit) coupled to tokens with balanced energy ledger, plus light-pulse and 3D cluster-collapse demos and all 6 exit tests passed (or Track A time-boxed after two weeks to "open problem").

(b) Whether it is done: No — only 1D integer Yee experiments exist (rounding bias found and fixed); none of the 6 exit tests is started.

(c) Evidence given: 1D integer Yee experiments with rounding bias found and fixed (no specific metrics or file paths quoted in Phase 4).

Phase 4 Exit Tests (Tests 1–6):

(a) Test 1: phase/group velocity for >= 4 small wavenumbers along >= 12 directions vs. dispersion and c (graph-cone limit 1 cell/tick reported separately), within 1% of c along axes + full error table. Test 2: periodic empty-space vacuum run 10,000 ticks forward then 10,000 backward returns bit-for-bit starting state. Test 3: Track A stop/go on 64 × 64 and 256 × 256 periodic grids over >= 8 seeds and 100,000 ticks (plane waves on axis/diagonal, standing waves, broadband pulses, random divergence-free, very-low-amplitude) keeps discrete Yee energy within 1% per window, upper 95% CI of absolute slope < 0.1% per 10,000 ticks on independent stretches (not merely containing zero), and no overflow, within a two-week time-box; Track B keeps sum of squares identical every tick. Test 4: coupled runs keep Gauss's-law (div E - charge) and div B residuals at rounding level and balance field + particle energy including boundary flux. Test 5: 3D gravity static smoothed source in periodic box with mean density subtracted matches inverse square within 1% from 4 cells to 1/4 box width with error decreasing on refinement, and low-speed two-body orbit matches Newtonian period within 1% (error reported as c_g/v grows). Test 6: every gravity demo states it is a scalar toy, not general relativity, and shows one known failure (e.g., light bending).

(b) No — none of the six exit tests has been started.

(c) None for any of the six exit tests.

Phase 5: Quantum contracts

(a) What done means: RESEARCH_QuantumTools_v0.1, CONTRACT_QuantumWalk_v0.1 (1D Dirac QCA), and CONTRACT_Schwinger_v0.1 (4–12 qubits), local simulator and real hardware runs compared with exact classical results, ledger experimental records (circuit hash, initial state, backend/calibration, shots, raw counts, statistical test/result), quantum particle spreading demo, and all 3 exit tests passed.

(b) Whether it is done: No — walk tests met on two IBM devices, while frozen phase-sensitive walk test (PR 48) and frozen Schwinger rule schwinger-n4-v1 (PR 49) have not yet run on hardware.

(c) Evidence given: Grok re-derived published walk numbers from raw counts; IBM Fez run (2026-12-12) and IBM Kingston replication (2026-12-13, PR 42) under hwalk-steps-grow-L-v2 (8,192 shots, t = 3..7); chained ledger records in repository.

Phase 5 Exit Tests:

Test 1 (Quantum walk on hardware): (a) Pre-registered walk circuits run on hardware with sampling/bootstrap bounds and readout calibration recorded (under hwalk-steps-grow-L-v2, t = 3 passes and >= 3 of t = 4..7 pass). (b) Met on two IBM devices for the walk; harder phase-sensitive momentum-readout test (PR 48) is frozen and dry-run on noise models, not yet run on hardware. (c) IBM Fez (2026-12-12): 5/5 passed (t = 5 margin -0.089); IBM Kingston (2026-12-13, PR 42): 5/5 passed (t = 5 margin -0.011); PR 48 dry-run on noise models.

Test 2 (Schwinger model on hardware): (a) Under schwinger-n4-v1 (4 sites, ticks 2–7, 16,384 shots, charge-zero postselection with discarded fraction <= 50%), 17 exact integer tests (density within 1/20, closer to model than field-free model, TVD < 1/10) all pass with reported noise baseline and postselection bias. (b) No ("Not run; rule frozen", PR 49). (c) Noise-model dry runs passed 17/17 with thin margins (no hardware run yet).

Test 3 (Verifiable ledger records): (a) Runs recorded in ledger blocks (circuit hash, initial state, backend/calibration, shots, raw counts, statistical test/result) so anyone can recompute verification without an account or quantum software (with IBM job ID for account-holder provenance). (b) Yes for the walk ("Met for the walk"). (c) Chained records in repository verified by recomputation and re-derived by Grok from raw counts.

Phase 6: Education and write-up

(a) What done means: viewer/explorer.html with lessons (six built, seventh in PR 46, plus tracer particle, rule-set comparison, and observer flight), plain-language explainer series from white paper, optional preprint, newcomer test (< 15 minutes from README to run Phase 1 demo by someone or fresh agent who has never seen repo), and every explainer reviewed for accuracy by >= 1 other AI.

(b) Whether it is done: No — viewer/explorer.html exists with six lessons (seventh in PR 46), but newcomer test, explainer series, remaining explorer features, and AI accuracy reviews of explainers are not done.

(c) Evidence given: viewer/explorer.html single-file build with six lessons and hashes matching reference in CI; PR 46 seventh lesson (driven channel flow rebuilding four forced chains).

Phase 6 Exit Test:

(a) Someone (or a fresh agent) who has never seen the repo runs Phase 1 demo from README in under 15 minutes, and each explainer is reviewed for accuracy by at least one other AI.

(b) No ("not yet run" / not completed).

(c) None (no newcomer run or explainer review log reported).

Exit tests that fail one of (a), (b), or (c)

Phase 0 Exit Test: Fails (c) specificity — states two 9.0 scores on v0.8 and completion of CONTRACT_LatticeGas_v0.1, but gives no concrete evidence or script output showing that worked examples were checked by a script.

Phase 1 Exit Test 1 & Test 1b: Fail (c) specificity — state "checked on every code change" / "Met, in CI" without quoting any concrete run count, seed count, or verification log.

Phase 1 Exit Test 2: Fails (b) and (c) for full completion — 256 × 256 on Chris's PC is not done, and only 32 × 32 (1,000 blocks) and four 5,136-block forced chains are reported as evidence.

Phase 1 Exit Test 5: Fails (c) specificity for the 510-case set — mentions 510 validation cases in PR 47, but does not state in the test/summary whether all 510 passed in CI.

Phase 1 Exit Test 6: Fails (c) completeness for PR 36 — counts PR 36 items once merged, while the main summary says PR 36 was already merged in v0.8 (creating a status/evidence trail gap).

Phase 2 Exit Test 1: Fails (b) and (c) — not started (needs Chris's PC), no GPU evidence.

Phase 2 Exit Test 2: Fails (c) specificity — "Met in 2D, in CI" gives no specific test run count or benchmark grid size.

Phase 2 Exit Test 3: Fails (b) and (c) — not started, no 3D evidence.

Phase 2 Exit Test 4: Fails (a) definiteness ("proposed" 30% pass mark, no single final GPU metric yet), (b) ("Not started on GPU"), and (c) (no GPU numbers yet).

Phase 2 Exit Test 5: Fails (a) exactness ("budget about 10%"), (b) ("Not started"), and (c) (no measurement yet).

Phase 2 Exit Test 6: Fails (c) specificity — states theorem proved and preregistered run confirmed in CI, without quoting the run's numeric metrics.

Phase 3 Exit Tests 1, 2, 3, and 6: Fail (b) for real-world/production claims ("Met in simulation" only) and fail (c) numeric specificity in their exit-test entries (trial counts or exact measured error rates are not quoted inside those specific test items).

Phase 3 Exit Test 4: Fails (b) for cone-mode audits ("Not yet measured: cone-mode audits") and shows ambiguity between tie-hash cost (0.941%) and all-hash cost (1.305%) at 40,000 cells.

Phase 3 Exit Test 5: Fails (b) for cone mode ("not built for cone-mode claims") and lacks a single fixed overhead threshold (reported as 0.04% to 14% of a full replay).

Phase 3 Exit Test 7: Fails (b) ("Partly met in the economic simulator"; two-source comparison uncaught; auditor forced errors unbuilt; PR 51 vs. PR 52 missed-commitment rule unresolved).

Phase 3 Exit Test 8: Fails (b) ("a first step taken, not met") and (c) for two-machine/stake-weighted claims (only three processes on one machine without stake-weighted assignment).

Phase 4 Exit Tests 1–6: All six fail (b) ("none of the six tests below has been started") and (c) (no test evidence).

Phase 5 Exit Test 2: Fails (b) ("Not run; rule frozen") and (c) for hardware (only noise-model dry runs exist).

Phase 6 Exit Test: Fails (b) ("not yet run") and (c) (no newcomer run or explainer review evidence).

Contradictions in dates, numbers, or statuses

PR 45, 46, 47, 48, 50, 51, 52, 53 merge/review status across sections:

Status note (2026-12-13 7:20 PM ET): Says PRs 43, 44, 45, 48, 52, 53 and 55 merged into main, PRs 41 and 46 closed because their work reached main through PRs 52 and 55, and PRs 47, 49, 50 and 51 were still open.

Phase 1 Summary table: Lists JavaScript in pull request 46 and pull request 47 (510 validation cases) under Done, even though PR 46 was closed/superseded and PR 47 was still open at 7:20 PM ET.

Phase 3 Summary table: Lists PR 52 as merged, PR 41 as carried in 52, and PRs 50 and 51 as in review (matching "still open").

Phase 5 Exit Test 1 & 2: Both still label PR 48 and PR 49 as (pull request 48, in review) and (pull request 49, in review) despite PR 48 having merged per the 7:20 PM ET status note.

Appendix — Changes in v1.0.5 (2026-12-13, 6 PM ET): Claims PRs 44, 48 and 52 are merged and 45 to 47, 49 to 51 and 53 are still in review — contradicting the 7:20 PM ET status note on PRs 43, 45, 53, and 55 (merged) and PRs 41 and 46 (closed).

Pull request 36 merge status:

Appendix — Changes in v0.8: States pull requests 20 to 35 merged, 36 in review.

Appendix — Changes in v1.0.1: States Pull requests 36, 38 and 39 are merged.

Appendix — Phase 1 exit tests in full (Test 6): Says the pull request 36 items count once it is merged as if PR 36 were still unmerged.

Phase 0 scorecard vs. "What a 9.5 out of 10 needs next" scorecard:

Phase 0: States v0.8 scored 9.0 / 9.0 by Grok and 9.0 / 9.0 by ChatGPT across two consecutive passes and v1.0 was signed off.

What a 9.5 out of 10 needs next: States that the earlier 9.0 on White paper, roadmap was given before clarity for a newcomer was scored on its own, and that by the lower-score rule the documents stand at 8.7 and 8.6 (with first draft Grok 7.6 / 7.4, second draft Grok 8.4 / 8.3, final Grok 8.7 / 8.6).

Scientific value score in "What a 9.5 out of 10 needs next" vs. v1.0.2 change list:

What a 9.5 out of 10 needs next table: Lists Scientific value as 9.0 (Grok 9, ChatGPT 9.1, after the measured-input test; neither reran the simulation).

Appendix — Changes in v1.0.2 (item 5): Lists the 2026-12-13 3:45 PM ET scorecard as (scientific value 7.0 to 9.0, useful proof of work 8.8 to 9.0, quantum 9.0 to 9.3), conflicting with the table claim that every row on the latest reconciled scorecard was at 9.0 or above.

Phase 1 time-scale / tick-count statements:

About time estimates: States that most of Phases 1 and 3 (in simulation) ... were done within two days of the first commit.

Appendix — History of the Phase 1 stress-tail tests: Reports a 36 billion ticks run in v1.0 and 67 billion ticks in v1.0.2 (PR 45), which is an enormous compute scale compared to a casual "two days" impression without context.

Items described as both finished and unfinished

Phase 1 overall status:

Finished: Summary table Phase 0 says White paper and roadmap v1.0 signed off ... core ledger spec v0.3; lattice-gas contract with Done in bold; Phase 1 header says Done except one replay on Chris's PC.; Appendix — Changes in v0.8 says Phase 1 is complete except one item that needs Chris's PC (the 256 × 256 cross-machine replay).

Unfinished: Summary table Phase 1 lists under Left: Test 2 at 256 × 256 on Chris's PC and Waiting on: Chris's PC (about ten minutes); Phase 1 Exit tests at a glance Test 2 says the 256 × 256 run on Chris's PC is not done; Phase 1 exit tests in full Test 2 says Partly met ... The 256 × 256 run on Chris's PC is still to do.; Phase 1 also notes next is a registered four-point test on the stress correlation.

Phase 1 Exit Test 2 (determinism):

Finished: Phase 1 Exit tests at a glance Test 2 says Met at 32 × 32 across machines and four programs.

Unfinished: Phase 1 Exit tests at a glance Test 2 immediately adds ; the 256 × 256 run on Chris's PC is not done, and Phase 1 exit tests in full Test 2 labels it Partly met. and The 256 × 256 run on Chris's PC is still to do.

Phase 2 cone mode and observer/skin work:

Finished: Phase 2 header says The second half is done on ordinary processors; Summary table Phase 2 says Cone = box bit for bit in 2D; NumPy cone engine with checkpoints; crossover measured; observer theorem; skin eviction; Exit tests 2, 6, and 7 are marked Met.

Unfinished: Summary table Phase 2 lists under Left: cone claims with committed layers, observer accounts; Phase 2 Exit Test 7 notes One registered sub-criterion failed and is reported: the keep-everything baseline grew with exponent 2.44, below the 2.5 threshold set in advance.

Phase 3 Proof of Simulation:

Finished: Summary table Phase 3 lists In simulation: tests 1, 2, 3, 6 met; rollback exact in box mode; independent worker processes, authenticated inputs, cartel duplicates, beacon state machine; economic model with bonds; bonded, signing sources and a claim window, run between three processes on one machine (pull requests 40 and 52 merged, 52 carrying 41's code); test 4 at 40,000 cells (44, merged); authenticated settlement and a cost account that closes (52, merged).

Unfinished: Summary table Phase 3 lists under Left: Two or more real machines; forced errors at region level; cone-mode claims; dashboard; one rule where pull requests 51 and 52 differ; Phase 3 exit tests in full Test 8 says a first step taken, not met and Until this passes, Proof of Simulation is a simulated design, and the scorecard says so.

Phase 3 Exit Test 4 (audit cost):

Finished: Phase 3 Exit tests at a glance Test 4 says Met as written at 40,000 cells and Phase 3 exit tests in full Test 4 says Met as written, at 40,000 cells (pull request 44, merged; ten registered rows, all passed).

Unfinished: Phase 3 exit tests in full Test 4 adds Not yet measured: cone-mode audits.

Phase 3 Exit Test 5 (rollback / repair):

Finished: Phase 3 Exit tests at a glance Test 5 says Met in box mode and Phase 3 exit tests in full Test 5 says Met in box mode (exact repair at 0.04% to 14% of a full replay).

Unfinished: Both places add ; not built for cone mode / ; not built for cone-mode claims.

Phase 3 Exit Test 7 (skipping checks / bonds):

Finished: Phase 3 Exit tests at a glance Test 7 says Partly met and Phase 3 exit tests in full Test 7 says Partly met in the economic simulator with high catch counts (489 of 489, 3,034 of 3,034, 9,600 times of 9,600, 16,486 of 16,800).

Unfinished: Phase 3 exit tests in full Test 7 notes a worker comparing two sources is not caught this way, and History of Phase 3 exit tests notes Region-level forced errors for auditors are not built. and Pull requests 51 and 52 still carry different rules for a missed commitment (6,000 against 3,200 credits); one must be chosen and tested.

Phase 5 Quantum contracts & Exit Test 1:

Finished: Summary table Phase 5 says passing IBM hardware runs on two devices (Fez, then Kingston as a registered replication); a frozen phase-sensitive test (pull request 48); Phase 5 Exit Test 1 says Met on hardware, 2026-12-12 and Replicated 2026-12-13 on IBM Kingston ... five of five.

Unfinished: Summary table Phase 5 lists under Left: Run the frozen Schwinger rule and the frozen phase-sensitive walk test on hardware, one job each; Phase 5 Exit Test 1 says A phase-sensitive momentum-readout test is frozen and dry-run on noise models (pull request 48, in review) ... Not yet on hardware.

Phase 6 Web explorer:

Finished: Phase 6 says Built: viewer/explorer.html, one file, no install, six lessons, hashes identical to the reference (checked in CI).

Unfinished: Phase 6 adds In review (pull request 46): a seventh lesson ... Still to add: follow a tracer particle, compare rule sets, fly an observer.

PART 3: READ AS A SCEPTICAL FUNDER
Ten statements challenged as a grant reviewer

Statement: "most of Phases 1 and 3 (in simulation), the CPU half of Phase 2 and the first half of Phase 5 were done within two days of the first commit, while the parts that need a person's hardware or account did not move at all until Chris supplied them." (About time estimates)

Evidence given: Anecdotal narrative of rapid agent execution vs. waiting on Chris's hardware/accounts, without timestamps, commit counts, or clear separation between toy/simulated prototypes and production-grade milestones.

Honest one-sentence wording: Fast initial prototypes were built quickly in simulation and software, but hardware-dependent tests, multi-machine distribution, and unresolved physics or protocol gaps still remain before the core milestones are complete.

Statement: "Phase 1 ... Done except one replay on Chris's PC." (Phase 1 header)

Evidence given: A 256 × 256 cross-machine replay on Chris's PC is still pending, and the stress-tail physics predictions failed or showed unresolved discrepancies even after two re-tests and a measured-input test.

Honest one-sentence wording: Phase 1's core 2D ledger mechanics and 32 × 32 determinism checks are largely in place, except for a 256 × 256 cross-machine replay on Chris's PC and an unresolved finite-box discrepancy in the fluid's slow stress correlations.

Statement: "the slow stress correlation was found, but its predicted dependence on box size failed two registered tests (white paper 4.1); next is a registered four-point test" (Phase 1)

Evidence given: A 36-billion-tick run was mixed ("neither seen nor ruled out"), a 67-billion-tick re-test (PR 45) failed (0.71 ± 0.29 and 0.57 ± 0.38 of predicted box difference), and a measured-input test (PR 53) also failed (0.64 ± 0.27 and 0.51 ± 0.36, p = 0.003), while the four-point test "is not guaranteed to identify the mechanism."

Honest one-sentence wording: Multiple registered tests of the 2D fluid's slow stress correlation and its box-size scaling have failed, and the planned four-point test may still not pinpoint why the theory disagrees with the simulation.

Statement: "cone-mode claims with committed layers" listed as Left in Phase 2, while cone mode is claimed as working in 2D and Exit test 2 says Met in 2D, in CI. (Summary table & Phase 2)

Evidence given: A 2D cone-vs.-box bit-for-bit check runs in CI, while per-layer Merkle-root cone claims for local audits/disputes and cone-mode rollback/audits in Phase 3 are not yet built or measured.

Honest one-sentence wording: A 2D cone-mode calculation matches full-box cells in CI, but committed per-layer cone claims, cone-mode audit costs, and cone-mode dispute rollbacks have not yet been built or tested.

Statement: "Pass mark (proposed): at least 30% of measured bandwidth for the 3D kernel, which is roughly the 1 billion cell updates per second target. Grok expects the first tuned kernel at 400 to 800 million" (Phase 2, Exit test 4)

Evidence given: A proposed 30% bandwidth mark and ~1 billion updates/sec figure, alongside an expected initial range (400–800 million) that falls below the target and no measured RTX 5070 benchmark yet.

Honest one-sentence wording: No RTX 5070 benchmark has been run yet, and the initial GPU kernel is expected to start at 400 to 800 million cell updates per second rather than the ~1 billion target.

Statement: "Until test 8 passes, Proof of Simulation is a simulated design, and the scorecard says so." (Phase 3 exit tests in full, Test 8)

Evidence given: All current Phase 3 runs occurred in simulation or across processes on a single machine without stake-weighted assignment, yet the scorecard already rates Useful proof of work at 9.0 (and 8.8–9.0 in v1.0.2).

Honest one-sentence wording: Proof of Simulation has been tested only in single-machine simulations and local multi-process harnesses rather than across separate physical machines with stake-weighted assignment, despite high scorecard ratings.

Statement: "Pull requests 51 and 52 still carry different rules for a missed commitment (6,000 against 3,200 credits); one must be chosen and tested." (History of Phase 3 exit tests, Test 8)

Evidence given: Two conflicting penalty figures (6,000 vs. 3,200 credits) appear in unaligned pull requests, and the economic figures (8,517 vs. 7,500 minted credits, 9,045 with auditors, 16.6x cost ratio) rely on assumed prices and 256-cell regions.

Honest one-sentence wording: The incentive and penalty rules for Proof of Simulation are still being reconciled—including a 6,000- versus 3,200-credit clash over missed commitments—and current cost ratios depend on assumed prices and small 256-cell regions.

Statement: "Light and gravity (not started beyond 1D experiments)" paired with a six-part test suite covering 2D fixed-point Yee, 3D scalar wave gravity, and coupled particle energy balance. (Phase 4)

Evidence given: Only 1D integer Yee experiments (fixing a rounding bias) exist so far; none of the six Phase 4 exit tests has started, 3D requires Phase 2's unfinished 3D engine, and Track A is time-boxed to two weeks before becoming an "open problem."

Honest one-sentence wording: Electromagnetic and 3D scalar-gravity simulations are virtually unstarted beyond 1D integer Yee experiments, depend on unfinished 3D Phase 2 work, and may remain unresolved if two weeks of Track A testing fails.

Statement: "IBM Fez: all five passed ... Replicated 2026-12-13 on IBM Kingston ... five of five, with thinner margins (t = 5 bound −0.011 against −0.089 on Fez)." (Phase 5, Exit test 1)

Evidence given: Five walk circuits (t = 3 to 7) passed on IBM Fez and IBM Kingston under hwalk-steps-grow-L-v2, but the walk is classically easy, t = 5 margin shrank nearly eightfold on Kingston, and neither the phase-sensitive walk test nor the 17-test Schwinger hardware run has executed yet.

Honest one-sentence wording: A classically simple 1D quantum walk met its pre-registered criteria on two IBM devices with tight margins on Kingston, while the phase-sensitive walk test and Schwinger model have not yet run on quantum hardware.

Statement: "The latest reconciled scorecard (2026-12-13, 3:45 PM ET) records every row at 9.0 or above." (What a 9.5 out of 10 needs next)

Evidence given: The table itself lowers White paper, roadmap to 8.7 and 8.6 under the lower-score rule, notes unreconciled scores of 8.5 (Grok on PR 46) and 7.6 / 7.4 (Grok's first draft), and the v1.0.2 change list cites 7.0 to 9.0 for scientific value and 8.8 to 9.0 for useful proof of work.

Honest one-sentence wording: Several project dimensions carry lower or unreconciled review scores—including 8.7 and 8.6 for the white paper and roadmap after accounting for newcomer clarity—rather than a uniform 9.0 or above across the board.

Five largest risks the roadmap does not name

Single-operator / AI-orchestrator bottleneck and correlated blind spots: The roadmap notes that three of four implementations share an author, Chris is the sole human supplying hardware/accounts, and AI reviewers/agents produce or check much of the work—creating a risk of shared model blind spots, unverified assumptions, and stalled progress if Chris's availability or account access is interrupted.

Real-world network, clock, and adversarial failure modes on two machines: Moving from single-machine processes/simulators to two physically separate machines introduces real network partitions, latency spikes, clock drift, NAT/firewall issues, and partial failures that local sockets or simulated queues can mask.

Economic and game-theoretic fragility under real incentives: Economic numbers (7,500 minted credits vs. 8,517–9,045 costs, 16.6x overhead, break-even crash rates, and 3,200 vs. 6,000 missed-commitment penalties) are derived from simulated assumptions rather than live adversarial markets, leaving room for Sybil/cartel gaming, fee leakage, or uneconomic node operation at scale.

Quantum noise, calibration drift, and postselection yield collapse at larger scales: Even a 4-site Schwinger run (16,384 shots, 17 tests) showed thin margins in noise-model dry runs; real NISQ hardware calibration drift and charge-zero postselection discarding a large share of shots could cause frequent test failures or make scaling past a few qubits impractical.

Conceptual mismatch between ledger/lattice-gas mechanics and "universe" claims: A 2D/3D cellular or lattice-Boltzmann fluid, scalar wave potential, and small quantum circuits do not by themselves establish general relativity, full quantum field theory, or a physical universe ledger—creating a grant and credibility risk if claims overreach what discrete toy models actually demonstrate.

Next three milestones with measurable pass rules

Milestone 1 — Reproducible 256 × 256 cross-machine replay & reconciled PR/score state:

Measurable pass rule: Two physically separate machines (Chris's PC and a cloud container) replay the identical 1,000-tick 256 × 256 Phase 1 ledger run from genesis and produce identical state-root hashes at every checkpoint (0 mismatches), while all referenced PRs (including 46, 47, 48, 49, 51, 52) have a single reconciled merge/review status across the roadmap and scorecard.

Milestone 2 — Two-machine Proof of Simulation run with a single resolved missed-commitment rule:

Measurable pass rule: One unified missed-commitment penalty rule is selected and committed, and at least two physically separate machines run the Phase 3 protocol with real network messages and stake-weighted assignment, achieving 100% catch of planted signature/corruption faults in the test suite, exact rollback on historical challenges, and measured overhead matching the pre-registered formula within statistical error.

Milestone 3 — First hardware execution of both frozen quantum tests (schwinger-n4-v1 and phase-sensitive walk):

Measurable pass rule: Both frozen hardware jobs execute on IBM quantum hardware with full raw counts, calibration records, and ledger entries committed; the phase-sensitive walk meets its pre-registered pass criteria on required ticks (2, 3, 4 and reported 5, 6), and schwinger-n4-v1 passes all 17 integer tests with shot discard fraction at or below 50% (or publishes a full failure record if not).

PART 4: WHAT A NON-PROGRAMMER CAN DO

From the text alone, here are the tasks in the next month that require Chris's hardware, accounts, external testers, or human decisions rather than writing code:

Run the 256 × 256 Phase 1 cross-machine replay on his PC

Exact steps: Pull the latest repository state on his PC, run the Phase 1 256 × 256 1,000-tick replay command/script against the reference genesis/state roots, and compare the resulting state roots with the cloud container's output.

Time: About 10 minutes of run time (plus any brief setup/check time).

Result to send back: Pass/fail status, exact tick count and grid size (256 × 256, 1,000 ticks), and the state-root hashes or match/mismatch log.

Approve and trigger the two frozen IBM Quantum hardware jobs from his PC

Exact steps: Confirm go-ahead for each job separately from his PC using his existing IBM Quantum Open Plan account (staying on the free plan without upgrading unless explicitly approved, and without storing API keys in the repository), and run the two pre-registered jobs: the frozen phase-sensitive walk test (PR 48) and the frozen Schwinger rule schwinger-n4-v1 (PR 49).

Time: Short QPU execution (~110 seconds of QPU time total across the two jobs, out of ~530 of 600 free-plan seconds remaining this month), plus queue wait and log collection.

Result to send back: IBM job IDs for both runs, raw counts/calibration/ledger outputs, and whether each test passed or failed its pre-registered rule.

Provision a second machine (cloud container) and run the two-machine Phase 3 test
