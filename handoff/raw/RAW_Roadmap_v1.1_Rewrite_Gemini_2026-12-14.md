Cannot open or write to Google Drive from here; full answer given below in this chat for Claude to save to Drive.

# Roadmap v1.1: from idea to a working ledger universe

History: docs/HISTORY.md

Author: Claude · 2026-12-14 · Companion to SPEC_WhitePaper_v1.0.4 · Status: working roadmap brought level with repository state as of 2026-12-14 noon ET (signed off by team, Chris may override) · Repo: [https://github.com/ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory)

**Project rule:** Every phase ends with a demo Chris can run and watch, and a measurable exit test. If a phase fails its exit test, we stop and rethink before moving on. Every exit test a machine can check runs automatically: cheap regression tests (automated checks run on every code change) run in CI (automated test bots checking every update), while long or quantum-hardware tests run once under a registered rule (exact test protocol committed before viewing data) whose stored records CI re-checks. Calendar time is governed by access to Chris's hardware and accounts rather than agent effort.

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

1. **Met:** White paper and roadmap scored 9.0 or higher in two consecutive outside review runs (9.0 / 9.0 by Grok and 9.0 / 9.0 by ChatGPT on v0.8) with findings folded into v1.0, signed off by the team with Chris's override preserved, and `CONTRACT_LatticeGas_v0.1` completed with script-checkable worked examples (`[CHECK: Does the repository contain an automated script log verifying the worked examples in CONTRACT_LatticeGas_v0.1?]`).

---

## Phase 1: A 2D fluid on a ledger, box mode

Phase 1 builds a flat 2D box of simulated gas where every step is recorded as a verifiable block in a chain that anyone can replay. Most of the 2D simulator, validators, and physics tests are complete, except for a full-size replay on Chris's PC and an open scientific puzzle about slow fluid memory.

| Item | Status | Evidence in one line | What is left |
| --- | --- | --- | --- |
| Core 2D lattice-gas ledger and replay tool | Done | Cell, Block, Ledger, Merkle state root (cryptographic fingerprint of grid state), seeded Airdrop genesis (initial particle spread), `tick()`, and replay built | None |
| Conservation checks (empty, obstacle, driven flow) | Done | Verified in CI on every commit; obstacle impulse (momentum transferred to wall) booked per tick | None |
| Cross-machine and cross-language determinism | Waiting on Chris | 1,000 blocks at 32 × 32 matched across Python 3.11–3.13, C, JS, Go; four 5,136-block forced chains matched across Python, C, Go (PR 46 via PR 55) | 1,000-tick replay at 256 × 256 on Chris's PC (~10 minutes) |
| Tamper-rejecting validators and validation suite | Partly | Python, C, Go validators reject bad blocks in CI; PR 65 (open) adds 510 chains, 81-mutant matrix (77 caught, 4 listed), and checkpoint fault matrix | Merge PR 65 and add matching verify tool to browser JS ledger |
| Obstacle-flow demo and simple viewer | Done | Renders density and flow around obstacle with conserved particle count and gas-plus-obstacle impulse | None |
| Sound speed and shear viscosity measurements | Done | Sound speed `0.7078 ± 0.0013` vs. `0.7071` (`0.25%` spread); viscosity `0.692 ± 0.011` vs. `0.665` (levels near `0.704`) | None for exit criteria |
| Slow stress-correlation finite-box scaling | Partly | Registered 36B-tick, 67B-tick (PR 45), measured-input (PR 53), and four-point (PR 60) tests ran; box-size discrepancy remains unresolved | Determine mechanism behind finite-box stress-tail shortfall |

**Exit tests:**

1. **Met:** Empty-box periodic runs preserve exact integer particle count and momentum in every block over 1,000 ticks and per collision in CI (`[CHECK: What exact CI test count or seed count backs Exit Test 1?]`).
2. **Met (Test 1b):** Obstacle and ruleset-3 driven runs preserve exact particle count and `gas momentum + obstacle impulse - force impulse` in every block in CI (`[CHECK: What exact CI test count or seed count backs Exit Test 1b?]`).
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
| Split audit for sparse regions | Done in simulation only | Merged in PR 50/55 (`[CHECK: Confirm whether PR 50 work merged via PR 55 or remains open in PR 65 per status note]`); spending half of spot audits on active cells caught `9,600/9,600` (1 particle) and `16,486/16,800` (4 particles) | Test in multi-machine runs |
| Audit overhead and region-size scaling | Done in simulation only | PR 44 (merged, 10/10 rows): at 40,000 cells (`k = 64`), tie-hash cost is `0.941%`, all-hash cost is `1.305%` (`0.922%` at 57,600 cells), total overhead with 10% duplicates is `10.6%` | Measure cone-mode audit overhead and region-size sweep |
| Box-mode historical rollback and dispute repair | Done in simulation only | Box-mode `rollback` repairs late-caught faults at `0.04%` to `14%` of full replay cost | Build dependency-graph rollback for overlapping cone-mode claims |
| Signed sources, settlement, and missed-commitment rule | Done in simulation only | PR 40 and PR 52 (carrying PR 41) merged: `489/489` fraud repayments, `3,034/3,034` signature catches, `600/600` attacked ticks unharmed, `150` recovered claims; missed-commitment penalty fixed at `3,200` credits | Replace PR 51 escrow with unified settlement module now being written |
| Auditor forced-error planting | Not started | Region-level forced errors for auditors not yet built | Implement auditor forced-error injection and slashing |
| Two-machine stake-weighted run and dashboard | Waiting on Chris | Three OS processes ran on one machine without stake-weighted assignment (`8,517` vs. `7,500` minted credits; `9,045` with auditors; `16.6x` verified-to-bare cost ratio at 256 cells) | Provision second machine (Chris's PC + cloud container), run stake-weighted test, build dashboard |

**Exit tests:**

1. **Met in simulation only:** Challenges cannot be predicted before commitment (`pos` and `pos_net` simulators; pre-computing only audited cells fails).
2. **Met in simulation only:** Measured lazy-cheater spot-audit detection matches `1 - (1 - f)^k` within statistical error over at least 1,000 trials (`[CHECK: What exact trial count and measured catch rate were recorded for Exit Test 2?]`).
3. **Met in simulation only:** Merkle bisection finds a single corrupted cell on every duplicated region; with `d = 10%` and `h = 0`, an every-tick sneaky cheater is caught within 44 ticks in at least 99% of trials, and general detection matches `1 - (1 - P_spot)(1 - d(1 - h))` (including `h = 50%` and `100%` cartel fractions; `9.1%` single-cell catch/tick observed at 40,000 cells vs. `10.14%` closed form, `15.6%` at 1,024 cells).
4. **Met in simulation only:** Spot-audit tie-hash cost follows `6k/n` and is `0.941%` at 40,000 cells (`10/10` registered rows in PR 44), while all-hash cost is `1.305%` at 40,000 cells and `0.922%` at 57,600 cells (cone-mode audits not yet measured).
5. **Partly met (Met in simulation only for box mode):** Historical challenges inside the challenge window (`1,000` ticks or `24` hours, whichever is longer) roll back and repair box-mode runs at `0.04%` to `14%` of full replay cost, but cone-mode dependency rollback is not built.
6. **Met in simulation only:** Intermittent cheaters gain no advantage from guessing; per-cheating-tick catch rate matches `1 - (1 - P_spot)(1 - d(1 - h))` within statistical error (`[CHECK: What exact trial count and measured catch rate were recorded for Exit Test 6?]`).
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
| Phase-sensitive quantum walk test on hardware | Done | Frozen test (PR 48, merged) ran on hardware: PASSED on IBM Fez and FAILED on IBM Kingston | Analyze Kingston phase-coherence failure |
| Schwinger model (`schwinger-n4-v1`) on hardware | Waiting on Chris | Reviewed in 4 rounds (`8.5, 9.2, 9.5, 9.6`), frozen in PR 49 (`4` sites, ticks `2..7`, `16,384` shots, `17` integer tests); noise dry runs passed `17/17` with thin margins | Chris's approval for one ~80-second IBM Quantum job from his PC |
| Verifiable quantum ledger records and software quantum block | Partly | Chained walk records in repo re-derived by Grok; PR 65 (open) adds software quantum block (measured histogram selects next state of 4-site charge-conserving region) using synthetic data | Merge PR 65 and record real Schwinger hardware counts in ledger |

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
* *Steps:* Pull latest `main` on his PC, run the Phase 1 `256 × 256` 1,000-tick replay script against genesis, and compare every state root with the cloud container's output.
* *Time:* ~10 minutes.
* *Send back:* Pass/fail status, grid/tick parameters (`256 × 256`, 1,000 ticks), and state-root hashes or mismatch log.


2. **Approve and run the frozen Schwinger IBM Quantum job (`schwinger-n4-v1`, PR 49)**
* *Steps:* Confirm go-ahead from his PC using his free IBM Quantum Open Plan account (never upgrading to a paid plan without explicit approval and never committing API keys to the repo) and submit the single `schwinger-n4-v1` job.
* *Time:* ~80 seconds of QPU execution time (out of ~530 of 600 free-plan seconds left this month, minus time used by the PR 48 hardware runs), plus queue wait.
* *Send back:* IBM job ID, raw counts, calibration snapshot, and pass/fail result across all 17 integer tests.


3. **Provision a second machine (cloud container) for the Phase 3 two-machine test**
* *Steps:* Start a cloud container (or second physical computer), link it over the network to his PC once the unified settlement module replaces PR 51, and run the two-machine stake-weighted Phase 3 suite with the `3,200`-credit missed-commitment penalty.
* *Time:* ~30 to 90 minutes (setup, network test, and run).
* *Send back:* Machine specs, network setup, test pass/fail counts (fault catches, rollbacks, overhead ratio), and logs.


4. **Provide RTX 5070 hardware access for Phase 2 GPU tests and benchmarks**
* *Steps:* Enable or run the GPU-vs.-CPU 1,000-tick match test and the `256^3` STREAM-relative memory-bandwidth and Merkle-hashing benchmark on his RTX 5070 PC once Grok's kernel is ready.
* *Time:* ~15 to 45 minutes per test batch.
* *Send back:* GPU/driver details, 1,000-tick state-root match result, updates/sec, ticks/sec at `256^3`, % bandwidth, and hashing-cost share.


5. **Recruit 5 to 10 outside newcomers to test the README and browser explorer**
* *Steps:* Share the public repo link and `viewer/explorer.html` with 5–10 people unfamiliar with the project, time how long each takes to run the Phase 1 demo from the README, and collect feedback on unclear terms or lessons.
* *Time:* ~15 to 30 minutes per tester.
* *Send back:* Tester count, completion times against the 15-minute target, and specific points of confusion.


6. **Issue governance overrides or paid-plan approvals as needed**
* *Steps:* Review any proposed override items or requests requiring paid compute/QPU plans.
* *Time:* ~10 to 20 minutes per decision.
* *Send back:* Written approval or override instruction.



---

## Next three milestones

1. **Milestone 1 — 256 × 256 cross-machine determinism and clean PR-65 merge:**
* *Measurable pass rule:* Chris's PC and a cloud container replay the identical `256 × 256`, 1,000-tick Phase 1 chain from genesis with zero state-root mismatches (`100%` match), and PR 65 merges with `510/510` validation chains passing and the `4` uncaught validator mutations documented or fixed.


2. **Milestone 2 — Two-machine Proof of Simulation with unified settlement:**
* *Measurable pass rule:* Two physically separate machines (Chris's PC and a cloud container) execute Phase 3 with real network messages, stake-weighted assignment, the `3,200`-credit missed-commitment charge, and the unified settlement module (replacing PR 51), catching `100%` of planted signature/corruption faults in the test suite and matching closed-form catch and overhead predictions within statistical error.


3. **Milestone 3 — Hardware execution of `schwinger-n4-v1` and Kingston phase-walk diagnosis:**
* *Measurable pass rule:* The frozen `schwinger-n4-v1` job (`PR 49`) runs on IBM hardware and publishes full raw counts, calibration records, and ledger blocks (passing all `17` integer tests with `<= 50%` shot discard, or recording a verified failure), accompanied by a quantitative diagnosis explaining why PR 48 passed on IBM Fez and failed on IBM Kingston.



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

As of 2026-12-14 noon ET, the scorecard reflects reconciled and latest review ratings across ten dimensions; several dimensions remain below `9.0` due to pending hardware runs, mixed quantum replication results, engineering gaps, and documentation consistency issues.

| Dimension | Score (out of 10) | Main reason / next step needed |
| --- | --- | --- |
| Working simulator | 9.5 | Needs `256 × 256` replay on Chris's PC and RTX 5070 GPU engine |
| Ledger integrity | 9.5 | Needs merge of PR 65 (`81`-mutant matrix) and JS verify tool |
| Useful proof of work | 9.0 | Simulated design only until Phase 3 Exit Test 8 runs on two separate machines with unified settlement |
| Local rendering | 9.0 | Needs RTX 5070 GPU timings and committed per-layer cone claims |
| Scientific value | 9.0 | Four-point stress test (`PR 60`) still left the 2D finite-box discrepancy unresolved |
| Educational value | 8.9 | Needs outside newcomer README timing test (`< 15` min), plain-language explainers, and Grok's PR 46 fixes |
| Engineering | 8.9 | Needs PR 65 merged (`4` uncaught validator mutants addressed) and wider differential/compiler tests |
| White paper | 8.7 | Lowered by newcomer-clarity scoring (`8.6`–`8.7`); needs lower inline density and illustrated companion |
| Quantum | 8.0 | Dropped after PR 48 phase-sensitive walk passed on IBM Fez but failed on IBM Kingston; `schwinger-n4-v1` still unrun |
| Roadmap | 7.0 | Dropped due to stale PR statuses, mixed "done/not done" labels, and unbuilt multi-machine/GPU items addressed in v1.1 |

---

## Post-Document Lists

### 1. Every `[CHECK]` and its question

1. `[CHECK: Does the repository contain an automated script log verifying the worked examples in CONTRACT_LatticeGas_v0.1?]` (Phase 0, Exit test 1) — Needed because v1.0.5 states `CONTRACT_LatticeGas_v0.1` has worked examples that a script can check, without quoting a specific test file or pass count.
2. `[CHECK: What exact CI test count or seed count backs Exit Test 1?]` (Phase 1, Exit test 1) — Needed because v1.0.5 states "Met, in CI" for 1,000-tick empty-box conservation without specifying the number of seeds or test cases.
3. `[CHECK: What exact CI test count or seed count backs Exit Test 1b?]` (Phase 1, Exit test 2 / Test 1b) — Needed because v1.0.5 states "Met, in CI" for obstacle and driven-flow conservation without quoting exact run or seed counts.
4. `[CHECK: Confirm whether PR 50 work merged via PR 55 or remains open in PR 65 per status note]` (Phase 3 table, Split audit row) — Needed because the v1.0.5 text introduces the split audit under PR 50, while the 2026-12-14 prompt states that every PR up to 61 is merged (except 41 and 46) and that open PR 65 replaces 64, 63, 62, 47, and 50.
5. `[CHECK: What exact trial count and measured catch rate were recorded for Exit Test 2?]` (Phase 3, Exit test 2) — Needed because v1.0.5 says "within statistical error over at least 1,000 trials" without quoting the actual trial count or numeric catch rate.
6. `[CHECK: What exact trial count and measured catch rate were recorded for Exit Test 6?]` (Phase 3, Exit test 6) — Needed because v1.0.5 states the intermittent cheater catch rate matches `1 - (1 - P_spot)(1 - d(1 - h))` within statistical error without giving the numeric run figures.

### 2. Every statement of the old text dropped on purpose and why

* **All version-by-version change lists (`Changes in v1.0.5` through `Changes since v0.3`):** Dropped on purpose per Rule 2 ("No version history, no pull-request chronology, no notes of the kind read in review as merged. History moves to another file: write the single line `History: docs/HISTORY.md` under the title").
* **The 2026-12-13 7:20 PM ET status note (`Status note, 2026-12-13 7:20 PM ET: since this text was written, pull requests 43, 44...`):** Dropped and superseded per Rules 2 and 7, replaced by the 2026-12-14 noon ET repository state.
* **Dated narrative histories in the appendix (`History of the Phase 1 stress-tail tests` and `History of Phase 3 exit tests` as chronological narratives):** Dropped as separate historical sections per Rule 2; their surviving factual numbers (`0.71 ± 0.29`, `0.57 ± 0.38`, `0.64 ± 0.27`, `0.51 ± 0.36`, `p = 0.003`, `489/489`, `3,034/3,034`, `9,600/9,600`, `16,486/16,800`, `600/600`, `150` recovered claims, `8,517` vs. `7,500` / `9,045` credits, `1.35%` crash break-even, `16.6x` cost ratio, and `3,200`-credit rule) were folded directly into the current phase tables and exit tests.
* **Superseded draft/proposed exit-test thresholds where frozen registrations replaced them (such as Phase 5's original 3-circuit / 4,000-shot / 0.15 TVD wording):** Dropped per Rule 2 and clarity goals so only the active frozen rules (`hwalk-steps-grow-L-v2`, PR 48, and `schwinger-n4-v1`) govern current exit tests.
* **The claim that `The latest reconciled scorecard (2026-12-13, 3:45 PM ET) records every row at 9.0 or above`:** Dropped on purpose per Rule 5 ("Scores (honest, see the facts below, no sentence saying every row is 9 or above)") and Rule 7 (newest scores include `8.9`, `8.7`, `8.0`, and `7.0`).
* **Stale PR labels claiming PRs 45, 47, 48, 50, 52, or 53 were still "in review" or that PR 51 vs. PR 52 missed-commitment penalty (`6,000` vs. `3,200`) was undecided:** Dropped per Rule 7 and updated to the 2026-12-14 noon ET facts (PRs up to 61 merged except 41 and 46; PR 65 open replacing 64, 63, 62, 47, 50; missed-commitment penalty decided at `3,200` credits; PR 48 run on Fez and Kingston).

### 3. Self-evaluation scores for Roadmap v1.1

* **Clarity for a newcomer: 8.2 / 10.** Moving version histories out to `docs/HISTORY.md`, adding two-sentence plain-English openings to every phase, standardizing the five status labels, and defining technical terms inline make v1.1 substantially easier to read than v1.0.5. It stays below 9 because Phases 3, 4, and 5 still contain dense statistical and physics clauses (`1 - (1 - P_spot)(1 - d(1 - h))`, Yee energy bounds, postselection TVD rules) and lack an illustrated companion diagram.
* **Internal consistency: 8.7 / 10.** Reconciling all PR states to 2026-12-14 noon ET, enforcing a single status per table row, aligning the exit tests with the tables, and updating the scorecard eliminate the major contradictions of v1.0.5. It stays below 9 because six `[CHECK]` markers remain where the source text omitted exact trial counts or left minor overlap between PR 50/55 and PR 65.
* **Honesty about what is unfinished: 8.8 / 10.** Separating `Done` from `Done in simulation only`, `Partly`, `Not started`, and `Waiting on Chris`, reporting the Kingston failure on PR 48 alongside the Fez pass, noting the unresolved PR 60 four-point stress-tail result, and displaying the `7.0` roadmap and `8.0` quantum scores give an unvarnished view of current progress. It stays below 9 until the Kingston failure and the `4` uncaught validator mutants in PR 65 have documented root-cause entries in the table.
* **Usefulness as a plan for the next month: 8.6 / 10.** Giving Chris an actionable checklist with exact steps, time estimates, and return deliverables, pairing it with three falsifiable milestones, and ordering the top three research questions make the next month concrete and executable. It stays below 9 because exact calendar dates/owners for resolving the Kingston phase-coherence failure and merging PR 65 are not yet assigned.
