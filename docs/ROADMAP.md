# Roadmap v1.1.1: from idea to a working ledger universe

History: docs/HISTORY.md

Rewritten by Gemini from v1.0.5 (one status per item, history moved out), fact-checked and published by Claude · 2026-12-14 · v1.1.1 (2026-12-14 9 PM ET) adds the one-page summary and the reading guide below, and folds in the reviews of v1.1 by Grok (8.5) and by Gemini reading as a newcomer (4.5); the changes are listed at the end · Companion to SPEC_WhitePaper_v1.0.4 · Status: working roadmap brought level with repository state as of 2026-12-14 2 PM ET (signed off by team, Chris may override) · Repo: [https://github.com/ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory)

**Project rule:** Every phase ends with a demo Chris can run and watch, and a measurable exit test. If a phase fails its exit test, we stop and rethink before moving on. Every exit test a machine can check runs automatically: cheap regression tests (automated checks run on every code change) run in CI (automated test bots checking every update), while long or quantum-hardware tests run once under a registered rule (exact test protocol committed before viewing data) whose stored records CI re-checks. A registration that will use a material share of the remaining free quantum-processor time must pass an adversarial review of its acceptance rule and its selection function before it is frozen. Calendar time is governed by access to Chris's hardware and accounts rather than agent effort.

---

## The roadmap in one page

This project explores a simulated world on a grid where each cell acts like a ledger account and local rules drive the physics, with checks so that others can verify every step. (Summary written by Gemini as a first-time reader on 2026-12-14, checked against the repository and brought up to date by Claude.)

**What is finished.** The design documents and the core rules are written and signed off. The basic 2D gas simulation, the replay tool and the flow around an obstacle work, and the measured sound speed and fluid thickness (viscosity) match expectations. In two dimensions, computing only the past "light cone" of cells an observer can see, and keeping only its outer layers, works in tests. A basic quantum-walk test passed on two IBM quantum chips. A browser explorer has seven lessons.

**What is half finished.** The same history is reproduced bit for bit on small grids in four programming languages, but the larger 256 × 256 replay on Chris's PC is still to run. The rules that catch and fine cheating workers work in simulations on one computer; they have not run across two separate machines. A single settlement module that holds all the deposits and fines has been drafted, but an automated review found five real faults in it, so it is not in the code yet. A "quantum block", where a measurement on a quantum processor chooses the next state of a small region, works in software with made-up measurements only; its review found that whoever submits the measurement can steer the choice, so the rule is being redesigned before any hardware time is spent. One puzzle about slow fluid memory in 2D is unresolved.

**What has not started.** 3D fluid rules, graphics-card speed tests, and most of the light and gravity work. Plain-language guides, a timed test with real newcomers, and an optional research paper.

**What failed.** A harder quantum-walk test passed on one IBM chip (Fez) and failed on another (Kingston). Several tests of slow fluid memory, registered before the data was seen, came up short or stayed inconclusive. All of these are published as failures.

**The three next things.**

1. Run the 256 × 256 replay on Chris's PC.
2. Finish the settlement module, then run the cheat-checking system across two separate machines.
3. Fix the quantum block's selection rule, then run the planned four-site quantum test on IBM hardware and find out why the second chip failed the harder walk test.

**How to read the tables below.** The tables are the working record for people building the project, so they name pull requests (PR numbers), files and measured numbers. "Done" means the listed work was carried out and its result is recorded; it does not mean every result was a pass, and the evidence column says which were. "Ran: mixed result" means a test with a rule fixed in advance was run and passed in one place and failed in another. "Done in simulation only" means it works on one computer and has not been tried between separate machines. A score in the last table rates the evidence that exists today for that part of the project against what a finished project would have; the column beside it says what is still missing, so a high score and a list of missing pieces can stand side by side.

---

## Phase 0: Agree the design

Phase 0 writes down the rules of the simulated world and has independent reviewers try to break them on paper before building. The design documents, core ledger specification, lattice-gas contract, and prior-work review are complete and signed off.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| Design white paper and roadmap sign-off | Done | v0.8 scored 9.0/9.0 by Grok and 9.0/9.0 by ChatGPT; v1.0 signed off (Chris may override) | Keep documents aligned with repository state |
| Five foundational architecture decisions | Done | Seeded airdrop genesis, keyless cell accounts, 2D gas first, off-chain ledger, public repo decided 2026-12-12 | None (Chris may override) |
| Core ledger specification (`SPEC_CoreLedger`) | Done | `SPEC_CoreLedger` v0.3 completed and folded into repository | None |
| 2D lattice-gas contract (`CONTRACT_LatticeGas_v0.1`) | Done | Completed by ChatGPT with collision table, conservation proofs, sound/viscosity predictions, and worked examples | None |
| Prior-work research (`RESEARCH_PriorWork_v0.1`) | Done | Completed by Gemini covering lattice gases, quantum walks, proof-of-useful-work, and randomness beacons | None |

**Exit tests:**

1. **Met:** White paper and roadmap scored 9.0 or higher in two consecutive outside review runs (9.0 / 9.0 by Grok and 9.0 / 9.0 by ChatGPT on v0.8) with findings folded into v1.0, signed off by the team with Chris's override preserved, and `CONTRACT_LatticeGas_v0.1` completed with script-checkable worked examples (`tests/test_lattice_gas_contract.py` runs the worked seven-cell examples and the wall example in CI).

---

## Phase 1: A 2D fluid on a ledger, box mode

Phase 1 builds a flat 2D box of simulated gas where every step is recorded as a verifiable block in a chain that anyone can replay. Most of the 2D simulator, validators, and physics tests are complete, except for a full-size replay on Chris's PC and an open scientific puzzle about slow fluid memory.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| Core 2D lattice-gas ledger and replay tool | Done | Cell, Block, Ledger, Merkle state root (cryptographic fingerprint of grid state), seeded Airdrop genesis (initial particle spread), `tick()`, and replay built | None |
| Conservation checks (empty, obstacle, driven flow) | Done | Verified in CI on every commit; obstacle impulse (momentum transferred to wall) booked per tick | None |
| Cross-machine and cross-language determinism | Waiting on Chris | 1,000 blocks at 32 × 32 matched across Python 3.11–3.13, C, JS, Go; four 5,136-block forced chains matched across Python, C, Go (PR 46 via PR 55) | 1,000-tick replay at 256 × 256 on Chris's PC (~10 minutes) |
| Tamper-rejecting validators and validation suite | Partly | Python, C, Go validators reject bad blocks in CI; PR 64 (merged) holds 510 tampered chains and 64 broken validators (62 caught, 2 unreachable); PR 65 (merged 2026-12-14) grows that to 81 (77 caught, 4 listed as unreachable or equivalent) and adds a checkpoint fault matrix (7 of 9 caught, 2 redundant) | Add matching verify tool to browser JS ledger |
| Obstacle-flow demo and simple viewer | Done | Renders density and flow around obstacle with conserved particle count and gas-plus-obstacle impulse | None |
| Sound speed and shear viscosity measurements | Done | Sound speed `0.7078 ± 0.0013` vs. `0.7071` (`0.25%` spread); viscosity `0.692 ± 0.011` vs. `0.665` (levels near `0.704`) | None for exit criteria |
| Slow stress-correlation finite-box scaling | Partly | Registered 36B-tick, 67B-tick (PR 45), measured-input (PR 53), and four-point (PR 60) tests ran; box-size discrepancy remains unresolved | Determine mechanism behind finite-box stress-tail shortfall |

**Exit tests:**

1. **Met:** Empty-box periodic runs preserve exact integer particle count and momentum in every block over 1,000 ticks and per collision in CI (`tests/test_ledger.py`: every one of the 64 cell states per collision, and a 1,000-tick periodic box).
2. **Met (Test 1b):** Obstacle and ruleset-3 driven runs preserve exact particle count and `gas momentum + obstacle impulse - force impulse` in every block in CI (`tests/test_ledger.py`: a 300-tick obstacle run; `tests/test_forced_ledger.py`: 25 tests of driven flow).
3. **Partly met (Test 2):** 1,000 blocks at 32 × 32 match across container/CI Python 3.11–3.13 and Python, C, JS, and Go, and four 5,136-block forced chains match across Python, C, and Go, but the 256 × 256 1,000-tick replay on Chris's PC is not yet run.
4. **Met (Test 3):** Measured sound speed is `0.7078 ± 0.0013` lattice units per tick against `0.7071` predicted (`1 / sqrt(2)`), within the 5% pass mark with `0.25%` direction spread across at least 5 seeds, 2 box sizes, and 3 directions.
5. **Met (Test 4):** Measured shear viscosity is `0.692 ± 0.011` against `0.665` predicted (within contract tolerance; confirmed by forced channel; levels off near `0.704` with wavelength and direction dependence).
6. **Met (Test 5):** Python, C, and Go validators reject bad-mass, bad-channel, bad-state-root, and bad-impulse blocks in CI (and JS explorer lesson 5 demonstrates rejection).
7. **Met (Test 6):** Every physics claim beyond tests 3 and 4 was pre-registered before viewing data, with all failures published as registered failures (`0.71 ± 0.29` and `0.57 ± 0.38` in PR 45; `0.64 ± 0.27` and `0.51 ± 0.36`, `p = 0.003` in PR 53; unresolved four-point test in PR 60).

---

## Phase 2: GPU speed and lazy light cones

Phase 2 speeds up the simulation on a graphics card and computes only the past light cone (cells that could possibly affect what an observer sees) instead of the entire universe. The 2D lazy-cone math and memory proofs work on ordinary processors, while the graphics-card code and 3D fluid rules are not started yet.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| 2D lazy light-cone engine and checkpoints | Done | NumPy cone engine with checkpoints built; cone equals full box bit-for-bit in 2D in CI; crossover at `0.4`–`0.8` box width | None in 2D |
| Moving-observer theorem and skin eviction | Done | Proved and confirmed in CI: observer cost equals one final cone; skin eviction (keeping outer two cone shells) passed 40/40 runs (`T^1.89` bytes) | None in 2D |
| RTX 5070 GPU kernel and GPU-vs.-CPU check | Waiting on Chris | Python reference exists; library choice (CuPy, Numba-CUDA, or Taichi) and kernel not yet run on RTX 5070 | Grok library proposal, GPU kernel, and 1,000-tick RTX 5070 match test |
| GPU speed and fingerprinting benchmarks | Waiting on Chris | CPU single-core crossover (`0.4`–`0.8` width) measured; GPU benchmark and hashing share not yet run | RTX 5070 STREAM-relative benchmark (`256^3`) and Merkle hashing cost measurement |
| 3D fluid tracks (FCHC and fixed-point LBM) | Not started | Track 1 (integer FCHC, a 24-direction 3D lattice gas) and Track 2 (D3Q19/D3Q27 lattice Boltzmann) specified | `PROPOSAL_3DRule` from ChatGPT and Grok, implementation, and 3D physics tests |
| Committed per-layer cone claims and observer accounts | Not started | Keypair-derived home cell and per-layer cone Merkle roots specified | Implement per-layer cone claims, keypair observer accounts, and flight demo |

**Exit tests:**

1. **Not met:** GPU and CPU state roots match bit-for-bit for 1,000 ticks (not started; waiting on Chris's RTX 5070 PC).
2. **Met:** A region rendered in cone mode equals the same region from a large box run bit-for-bit in 2D in CI (not yet tested in 3D).
3. **Not met:** Both 3D tracks achieve shear-wave decay within 5% of predicted viscosity across 3 directions and sound speed within 5% of prediction, with Track 1 preserving exact conservation and Track 2 passing an overflow-free stability map (not started).
4. **Not met:** Published RTX 5070 benchmark (`03_Simulation_Runs`) reports cell updates/sec, ticks/sec at `256^3`, and hashing cost against measured memory bandwidth, targeting at least 30% of bandwidth (~1 billion cell updates/sec; Grok expects 400–800 million initially; not started on GPU).
5. **Not met:** Merkle hashing cost measured as a share of kernel time (budget ~10%) and used to set cone-mode layer stride `s` (not started).
6. **Met:** For an observer moving at most 1 cell/tick, whole-history compute equals one light cone of its final frame (proved and confirmed by a pre-registered run in CI).
7. **Met:** Skin eviction storing only the outer two shells of an observer's past cone causes zero recomputation and scales as `T^2` (`40` of `40` registered runs in CI; measured byte exponent `1.89`, `13x` fewer bytes at `T = 128`, `4.1x` lower peak memory; baseline grew at exponent `2.44` vs. `2.5` advance threshold).

---

## Phase 3: Proof of Simulation

Phase 3 lets untrusted computers share the simulation work by checking random samples, duplicating parts of the grid, and taking back deposits if anyone cheats. The protocol works in single-machine simulations and local multi-process tests, but it has not yet run across two separate physical machines.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| Post-commit challenges, spot audits, and bisection | Done in simulation only | Simulators (`pos`, `pos_net`) confirm unpredictable challenges, `1 - (1 - f)^k` lazy catch rate, and exact Merkle bisection (binary search over hash tree) | Validate across separate machines and cone mode |
| Split audit for sparse regions | Done in simulation only | Merged (the code of PR 50 reached main through PR 64); spending half of spot audits on active cells caught `9,600/9,600` (1 particle) and `16,486/16,800` (4 particles) | Test in multi-machine runs |
| Audit overhead and region-size scaling | Done in simulation only | PR 44 (merged, 10/10 rows): at 40,000 cells (`k = 64`), tie-hash cost is `0.941%`, all-hash cost is `1.305%` (`0.922%` at 57,600 cells), total overhead with 10% duplicates is `10.6%` | Measure cone-mode audit overhead and region-size sweep |
| Box-mode historical rollback and dispute repair | Done in simulation only | Box-mode `rollback` repairs late-caught faults at `0.04%` to `14%` of full replay cost | Build dependency-graph rollback for overlapping cone-mode claims |
| Signed sources, settlement, and missed-commitment rule | Done in simulation only | PR 40 and PR 52 (carrying PR 41) merged: `489/489` fraud repayments, `3,034/3,034` signature catches, `600/600` attacked ticks unharmed, `150` recovered claims; missed-commitment penalty fixed at `3,200` credits | Unified settlement module to replace PR 51 (closed 2026-12-14). Grok's third draft passed its own 30 tests and 40 random event streams, but the automated review of PR 67 found five faults, all reproduced: a torn journal tail swallows the next event, proving fraud on a quarantined source breaks conservation, a timely claim expires before it can be proved, a proven source is still paid its other held fees, and a late finalize locks a fee for good. The draft is kept under `handoff/settlement_court/` and is not in `src`; Grok has the five cases for its next draft |
| Auditor forced-error planting | Not started | Region-level forced errors for auditors not yet built | Implement auditor forced-error injection and slashing |
| Two-machine stake-weighted run and dashboard | Waiting on Chris | Three OS processes ran on one machine without stake-weighted assignment (`8,517` vs. `7,500` minted credits; `9,045` with auditors; `16.6x` verified-to-bare cost ratio at 256 cells) | Provision second machine (Chris's PC + cloud container), run stake-weighted test, build dashboard |

**Exit tests:**

1. **Met in simulation only:** Challenges cannot be predicted before commitment (`pos` and `pos_net` simulators; pre-computing only audited cells fails).
2. **Met in simulation only:** Measured lazy-cheater spot-audit detection matches `1 - (1 - f)^k` within statistical error over at least 1,000 trials (checked in CI by `tests/test_pos.py`; trial counts are in the Proof of Simulation run notes under `runs/`).
3. **Met in simulation only:** Merkle bisection finds a single corrupted cell on every duplicated region; with `d = 10%` and `h = 0`, an every-tick sneaky cheater is caught within 44 ticks in at least 99% of trials, and general detection matches `1 - (1 - P_spot)(1 - d(1 - h))` (including `h = 50%` and `100%` cartel fractions; `9.1%` single-cell catch/tick observed at 40,000 cells vs. `10.14%` closed form, `15.6%` at 1,024 cells).
4. **Met in simulation only:** Spot-audit tie-hash cost follows `6k/n` and is `0.941%` at 40,000 cells (`10/10` registered rows in PR 44), while all-hash cost is `1.305%` at 40,000 cells and `0.922%` at 57,600 cells (cone-mode audits not yet measured).
5. **Partly met (Met in simulation only for box mode):** Historical challenges inside the challenge window (`1,000` ticks or `24` hours, whichever is longer) roll back and repair box-mode runs at `0.04%` to `14%` of full replay cost, but cone-mode dependency rollback is not built.
6. **Met in simulation only:** Intermittent cheaters gain no advantage from guessing; per-cheating-tick catch rate matches `1 - (1 - P_spot)(1 - d(1 - h))` within statistical error (checked in CI by `tests/test_pos_adaptive.py`; trial counts are in the run notes under `runs/`).
7. **Partly met:** Workers skipping signature or single-source checks lose bond (`489/489` fraud repayments; `3,034/3,034` signature catches; `9,600/9,600` and `16,486/16,800` split-audit catches; `23`-tick break-even at `1/32` planting rate), and missed-commitment charge is decided at `3,200` credits, but two-source check skipping is uncaught and region-level forced errors for auditors are not built.
8. **Not met:** Three OS processes ran on one machine (`14/14` rows in PR 41/52; `600/600` attacked ticks; `150` recovered claims; `1.35%` honest crash break-even; `16.6x` cost ratio), which is not two physically separate machines with bonded, stake-weighted assignment.

---

## Phase 4: Light and gravity

Phase 4 adds electromagnetic waves (light) and a toy model of gravity to the simulated gas while keeping total energy balanced. Only small 1D integer wave experiments have been tried so far, and none of the phase's exit tests has begun.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| 1D integer Yee wave prototype | Partly | 1D fixed-point Yee (integer-scaled electromagnetic grid) tested; rounding bias found and fixed | Extend to full 2D Track A specification |
| `CONTRACT_Electromagnetism` (Tracks A and B) | Not started | Track A (2D TE Yee, 64-bit fixed point, 128-bit intermediates, Courant number `1/2` or `1/4`) and Track B (exact shift-and-scatter) specified | Write contract specs (ChatGPT), implement both tracks, run 2-week Track A time-box |
| 3D `CONTRACT_Gravity` | Not started | 3D scalar wave potential at speed `c_g` with Newtonian static limit specified | Write contract spec (ChatGPT), implement after Phase 2 3D engine is ready |
| Field-to-token energy coupling and demos | Not started | Coupled energy ledger, light-pulse demo, and 3D cluster-collapse demo specified | Implement coupling and demos; label gravity demo as scalar toy (not general relativity) |

**Exit tests:**

1. **Not met:** Phase and group velocity measured across at least 4 small wavenumbers (spatial frequencies) and 12 directions stay within 1% of design speed `c` along axes, with dispersion error table and 1-cell/tick graph-cone limit published (not started).
2. **Not met:** Periodic empty-space vacuum run of 10,000 ticks forward followed by 10,000 ticks backward returns the starting state bit-for-bit (not started).
3. **Not met:** Track A stop/go test on `64 × 64` and `256 × 256` periodic grids (`>= 8` seeds, `100,000` ticks) keeps discrete Yee energy within 1% per window and upper 95% confidence bound of absolute slope below `0.1%` per 10,000 ticks without overflow within a two-week time-box; Track B keeps sum of squares identical every tick (not started).
4. **Not met:** Coupled runs keep Gauss's-law (`div E - charge`) and `div B` residuals at rounding level and balance field-plus-particle energy including boundary flux (not started).
5. **Not met:** 3D static smoothed mass in a periodic box (mean density subtracted) matches inverse-square force within 1% from 4 cells to 1/4 box width with error shrinking under grid refinement, and low-speed two-body orbit matches Newtonian period within 1% (not started).
6. **Not met:** Every gravity demo explicitly states it is a scalar toy rather than general relativity and demonstrates one known failure such as light bending (not started).

---

## Phase 5: Quantum contracts

Phase 5 runs small quantum rules on real IBM quantum processors and saves raw counts in ledger blocks so anyone can verify the statistics. A basic quantum walk passed on two IBM chips, a harder phase-sensitive walk test passed on IBM Fez and failed on IBM Kingston, and the Schwinger physics test is waiting for hardware time.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| Quantum contracts and tools research | Done | `RESEARCH_QuantumTools_v0.1`, `CONTRACT_QuantumWalk_v0.1`, and `CONTRACT_Schwinger_v0.1` completed | None |
| Basic 1D quantum walk on IBM hardware | Done | `hwalk-steps-grow-L-v2` (`t = 3..7`, `8,192` shots) passed `5/5` on IBM Fez (2026-12-12) and `5/5` on IBM Kingston (2026-12-13, PR 42; `t = 5` bound `-0.011` vs. `-0.089`) | None |
| Phase-sensitive quantum walk test on hardware | Ran: mixed result | Frozen test (PR 48, merged) ran on hardware: PASSED on IBM Fez and FAILED on IBM Kingston | Analyze Kingston phase-coherence failure |
| Schwinger model (`schwinger-n4-v1`) on hardware | Waiting on Chris | Reviewed in 4 rounds (`8.5, 9.2, 9.5, 9.6`), frozen in PR 49 (`4` sites, ticks `2..7`, `16,384` shots, `17` integer tests); noise dry runs passed `17/17` with thin margins | Chris's approval for one ~80-second IBM Quantum job from his PC |
| Verifiable quantum ledger records and software quantum block | Partly | Chained walk records in repo re-derived by Grok; PR 65 (merged 2026-12-14) adds software quantum block (measured histogram selects next state of 4-site charge-conserving region) using synthetic data: the golden file holds six synthetic blocks and no hardware receipt. Grok's review (2026-12-14) confirmed three P1 and four P2 findings and showed by exact search that a producer can steer the successor: from the first block, any of the six neutral states can be selected by a histogram that still passes the acceptance rule (`experiments/qblock_steering.py`, `tests/test_qblock_steering.py`). The encoder now refuses booleans and digests that are not 32 bytes, and an exact-tie fixture is tested (`tests/test_qblock_strict.py`). An independent verifier in Go, written by ChatGPT from the Python source and the golden file alone (`impl/go/qblock/main.go`), reproduces all six block hashes and refuses all ten bad records in CI (`tests/test_go_qblock.py`) | Registration A (`quantum-block-schwinger-four-site-v1`) is specified but not frozen: it waits on a selection rule that cannot be steered (contract v0.2), an experimental auditor that rejects a self-consistent substitution of the executed circuit, and frozen circuit files. Then record real hardware counts in the ledger |

**Exit tests:**

1. **Partly met:** Basic walk `hwalk-steps-grow-L-v2` passed `5/5` circuits on IBM Fez and `5/5` on IBM Kingston (`t = 3` and at least three of `t = 4..7` required), and the frozen phase-sensitive momentum-readout test (PR 48) passed on IBM Fez (`ticks 2, 3, 4` required) but failed on IBM Kingston.
2. **Not met:** Frozen Schwinger registration `schwinger-n4-v1` (PR 49; `4` sites, ticks `2..7`, `16,384` shots, charge-zero postselection discarding at most 50% of shots, density within `1/20`, closer to model than field-free model, TVD below `1/10`, `17` exact integer tests) passed `17/17` in noise-model dry runs with thin margins and has not yet run on hardware.
3. **Met (for completed walk runs):** Walk hardware runs are stored in chained ledger blocks (circuit hash, initial state, backend/calibration, shots, raw counts, statistical test, and IBM job ID) so anyone can recompute verdicts without an account or quantum software.

---

## Phase 6: Education and write-up

Phase 6 turns the simulation into a browser explorer and plain-language guides that a newcomer can open and run in minutes. A seven-lesson browser explorer is built, while the timed newcomer test and plain-language explainer series still need to be completed.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| Browser explorer (`viewer/explorer.html`) | Partly | Single-file explorer built with 6 lessons matching reference hashes in CI, plus 7th driven-flow lesson merged (PR 46 via PR 55) | Add tracer-particle following, rule-set comparison, observer flight, and Grok's PR 46 notes |
| Plain-language explainer series | Not started | Planned from white paper; not yet written or AI-reviewed | Write plain-language explainers and have at least one other AI verify accuracy |
| Timed newcomer README reproducibility test | Waiting on Chris | README reproduction table exists, but outside newcomer test (< 15 minutes) has not been run | Recruit 5–10 outside newcomers (or fresh testers) to run Phase 1 demo from README |
| Optional preprint | Not started | Optional write-up of design and lattice-artifact measurements | Decide scope after Phase 1 four-point and Phase 3 two-machine results |

**Exit tests:**

1. **Not met:** Someone (or a fresh agent) who has never seen the repository runs the Phase 1 demo from the README in under 15 minutes, and every plain-language explainer is reviewed for accuracy by at least one other AI (not yet run).

---

## Dependencies and next three research questions

* **Dependencies:** Phase 1 depends on Phase 0's contracts. Phase 2 needs Phase 1's Python reference for bit-for-bit GPU checks. Phase 3 runs on Phase 1 code and does not require a GPU. Phase 4's 2D electromagnetism can start on Phase 1 code, while 3D electromagnetism and gravity wait on Phase 2's 3D engine. Phase 5 needs only Phase 1's ledger core.
* **Next three research questions (in priority order):**
1. **Why does the 2D fluid's slow stress correlation disagree with theory across box sizes?** After failed box-scaling tests (`PR 45`), a failed measured-input test (`PR 53`), and an inconclusive four-point test (`PR 60`), identify which neglected correlation or projection step causes the shortfall (requires cloud compute only).
2. **Does Proof of Simulation hold up across two physically separate machines?** Run the Phase 3 protocol between Chris's PC and a cloud container using the `3,200`-credit missed-commitment penalty and unified settlement module.
3. **Does the frozen 4-site Schwinger model pass on real quantum hardware?** Execute `schwinger-n4-v1` (`PR 49`, ~80 seconds of QPU time) on Chris's IBM Quantum account and publish the raw counts and pass/fail verdict.



---

## What only Chris can do

1. **Run the 256 × 256 Phase 1 cross-machine replay on his PC**
   - *Steps:* Pull latest `main` on his PC, run the Phase 1 `256 × 256` 1,000-tick replay script against genesis, and compare every state root with the cloud container's output.
   - *Time:* ~10 minutes.
   - *Send back:* Pass/fail status, grid/tick parameters (`256 × 256`, 1,000 ticks), and state-root hashes or mismatch log.


2. **Approve and run the frozen Schwinger IBM Quantum job (`schwinger-n4-v1`, PR 49)**
   - *Steps:* Confirm go-ahead from his PC using his free IBM Quantum Open Plan account (never upgrading to a paid plan without explicit approval and never committing API keys to the repo) and submit the single `schwinger-n4-v1` job.
   - *Time:* ~80 seconds of QPU execution time (about 450 of the month's 600 free seconds were left on 2026-12-14), plus queue wait.
   - *Send back:* IBM job ID, raw counts, calibration snapshot, and pass/fail result across all 17 integer tests.


3. **Provision a second machine (cloud container) for the Phase 3 two-machine test**
   - *Steps:* Start a cloud container (or second physical computer), link it over the network to his PC once the unified settlement module replaces PR 51, and run the two-machine stake-weighted Phase 3 suite with the `3,200`-credit missed-commitment penalty.
   - *Time:* ~30 to 90 minutes (setup, network test, and run).
   - *Send back:* Machine specs, network setup, test pass/fail counts (fault catches, rollbacks, overhead ratio), and logs.


4. **Provide RTX 5070 hardware access for Phase 2 GPU tests and benchmarks**
   - *Steps:* Enable or run the GPU-vs.-CPU 1,000-tick match test and the `256^3` STREAM-relative memory-bandwidth and Merkle-hashing benchmark on his RTX 5070 PC once Grok's kernel is ready.
   - *Time:* ~15 to 45 minutes per test batch.
   - *Send back:* GPU/driver details, 1,000-tick state-root match result, updates/sec, ticks/sec at `256^3`, % bandwidth, and hashing-cost share.


5. **Recruit 5 to 10 outside newcomers to test the README and browser explorer**
   - *Steps:* Share the public repo link and `viewer/explorer.html` with 5–10 people unfamiliar with the project, time how long each takes to run the Phase 1 demo from the README, and collect feedback on unclear terms or lessons.
   - *Time:* ~15 to 30 minutes per tester.
   - *Send back:* Tester count, completion times against the 15-minute target, and specific points of confusion.


6. **Issue governance overrides or paid-plan approvals as needed**
   - *Steps:* Review any proposed override items or requests requiring paid compute/QPU plans.
   - *Time:* ~10 to 20 minutes per decision.
   - *Send back:* Written approval or override instruction.



---

## Next three milestones

1. **Milestone 1 — 256 × 256 cross-machine determinism and a browser verify tool:**
   - *Measurable pass rule:* Chris's PC and a cloud container replay the identical `256 × 256`, 1,000-tick Phase 1 chain from genesis with zero state-root mismatches (`100%` match), and the browser JS ledger gains a verify tool that handles all 510 tampered chains the way the Python, C and Go validators do.


2. **Milestone 2 — Two-machine Proof of Simulation with unified settlement:**
   - *Measurable pass rule:* Two physically separate machines (Chris's PC and a cloud container) execute Phase 3 with real network messages, stake-weighted assignment, the `3,200`-credit missed-commitment charge, and the unified settlement module (replacing PR 51), catching `100%` of planted signature/corruption faults in the test suite and matching closed-form catch and overhead predictions within statistical error.


3. **Milestone 3 — Hardware execution of `schwinger-n4-v1` and Kingston phase-walk diagnosis:**
   - *Measurable pass rule:* The frozen `schwinger-n4-v1` job (`PR 49`) runs on IBM hardware and publishes full raw counts, calibration records, and ledger blocks (passing all `17` integer tests with `<= 50%` shot discard, or recording a verified failure), accompanied by a quantitative diagnosis explaining why PR 48 passed on IBM Fez and failed on IBM Kingston.



---

## Risks

* **Named in prior roadmap:**
* *Track A electromagnetic energy drift (Phase 4):* Fixed-point 2D Yee may fail the 100,000-tick energy-stability bound within its two-week time-box, leaving electromagnetism as an open problem.
* *Schwinger hardware noise margin (Phase 5):* Noise-model dry runs passed `17/17` with thin margins, so real hardware noise or `> 50%` charge-zero postselection discard could cause a hardware failure.
* *GPU throughput shortfall (Phase 2):* Initial tuned RTX 5070 kernels are expected at `400`–`800` million cell updates/sec, below the ~`1` billion (`30%` bandwidth) pass mark, which would require re-estimating Phases 4 and 5.
* *Sparse-region and protocol-gaming attacks (Phase 3):* Unchecked source skipping, rotating-identity fee capture, and two-source check skipping require strict cryptographic checks, stake weighting, and auditor forced errors.


* **Additional structural risks:**
* *Single-human bottleneck and correlated AI blind spots:* Chris is the sole human supplying hardware and accounts, and three of four implementations share an author, creating risk of stalled progress or shared model assumptions.
* *Single-machine to two-machine network realism gap:* Real network latency, clock skew, packet drops, and NAT/firewall issues between two physical machines can expose failure modes masked by local multi-process tests.
* *Economic parameter fragility:* Current credit figures (`7,500` minted vs. `8,517`–`9,045` cost, `16.6x` overhead ratio at 256 cells) depend on assumed prices and small region sizes rather than live adversarial markets.
* *Quantum calibration drift and postselection yield collapse:* Device-to-device differences already caused PR 48 to pass on IBM Fez and fail on IBM Kingston, showing high sensitivity to hardware calibration and noise.
* *Scope overreach between toy models and "universe" claims:* Discrete 2D/3D lattice fluids, scalar wave potentials, and 4-qubit circuits do not establish general relativity or full quantum field theory, creating credibility risk if framed too broadly.



---

## Scores

As of 2026-12-14 9 PM ET, the scorecard (`SCORECARD_2026-12-14_2100`) reflects reconciled and latest review ratings across ten dimensions; several dimensions remain below `9.0` due to pending hardware runs, mixed quantum replication results, engineering gaps, and documentation consistency issues.

| Dimension | Score (out of 10) | Main reason / next step needed |
| --- | --- | --- |
| Working simulator | 9.5 | Needs `256 × 256` replay on Chris's PC and RTX 5070 GPU engine |
| Ledger integrity | 9.5 | Needs the JS verify tool |
| Useful proof of work | 9.0 | Simulated design only until Phase 3 Exit Test 8 runs on two separate machines with unified settlement |
| Local rendering | 9.0 | Needs RTX 5070 GPU timings and committed per-layer cone claims |
| Scientific value | 9.0 | Four-point stress test (`PR 60`) still left the 2D finite-box discrepancy unresolved |
| Educational value | 8.9 | Needs outside newcomer README timing test (`< 15` min), plain-language explainers, and Grok's PR 46 fixes |
| Engineering | 8.9 | Needs wider differential and compiler tests and a direct test of the force-impulse overflow |
| White paper | 8.0 | Grok scored v1.0.5 as a whole at 8.0 on 2026-12-14 (clarity 8.5, consistency 7.5, honesty 9.0, match to repository 7.5); needs lower inline density, an illustrated companion and the older sections brought level with sections 1 and 4.3 |
| Quantum | 7.0 | Lowered from 8.3: Grok scored the whole dimension 7.0 on 2026-12-14 after showing the quantum block's selection can be steered. The second-language verifier arrived the same evening and passes in CI; the score waits for a reviewer. Still needs a selection rule that cannot be steered, an experimental auditor and frozen circuit files; a 9 also needs a registered hardware run that advances the ledger, and `schwinger-n4-v1` is still unrun |
| Roadmap | 6.5 | v1.1 was scored 8.5 by Grok as a technical reader and 4.5 by Gemini as a newcomer with school physics (clarity 3, consistency 4, honesty 7, usefulness 6: insider shorthand in the tables). The row sits between the two and will not rise until a newcomer reading reaches 8; v1.1.1 adds the one-page summary and the reading guide and awaits its own reading |

---

## Changes since v1.1

- Added "The roadmap in one page" and the guide to reading the tables, after Gemini's newcomer reading scored v1.1 at 4.5 for insider shorthand and found four places where a status or a score seemed to contradict the text beside it.
- The phase-sensitive walk row now says "Ran: mixed result" instead of "Done".
- The quantum block row records the steering attack, the stricter encoder and why Registration A is not frozen. The project rule now requires an adversarial review before a registration that spends scarce quantum-processor time is frozen (both from Grok's review).
- The settlement row records the draft settlement module and the five faults that keep it out of the code.
- Scores: quantum 8.3 to 7.0, white paper 8.7 to 8.0, roadmap 7.0 to 6.5, each on an outside review.
