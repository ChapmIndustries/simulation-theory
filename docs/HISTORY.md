# History: roadmap v1.0.5 and its change lists (frozen 2026-12-14)

This is the last long-form roadmap, kept for its version-by-version change lists and the dated accounts of each test. The current plan is `docs/ROADMAP.md` (v1.1.1). Nothing below is updated any more.

---

# Roadmap v1.0.5: from idea to a working ledger universe

Author: Claude · 2026-12-13 · Companion to SPEC_WhitePaper_v1.0.4 · Status: point release of v1.0 (signed off by team, Chris may override); brought level with the repository and the experiments of 2026-12-13; reviewed by Grok (final score 8.6, no open finding) and ChatGPT (9.4, approved), findings folded in (`docs/reviews/REVIEW_Docs_v1.0.2_PR54_Grok.md`, `docs/reviews/REVIEW_Docs_v1.0.2_PR54_ChatGPT_2026-12-13.md`) v1.0.3 changes no claim: each phase's exit tests now start with an at-a-glance table, long status lines are broken into dated steps, and the next three research questions are listed in order v1.0.4 moves the dated histories inside Phases 1 and 3 to the appendix v1.0.5 moves the full wording of the Phase 1 and Phase 3 exit tests to the appendix, leaving the at-a-glance tables in the phases, and updates which pull requests are merged · Supersedes v1.0.3 · Repo: https://github.com/ChapmIndustries/simulation-theory

*Status note, 2026-12-13 7:20 PM ET: since this text was written, pull requests 43, 44, 45, 48, 52, 53 and 55 have merged into main, and pull requests 41 and 46 were closed because their work reached main through pull requests 52 and 55. Where the text below says "in review" for one of these, read "merged". No result or number changed. Pull requests 47, 49, 50 and 51 were still open at that time.*

**Rule for every phase:** it ends with a demo Chris can run and watch, and a measurable exit test. If a phase fails its exit test, we stop and rethink before moving on. Every exit test a machine can check is verified automatically (per Grok's review, that is all of them except Phase 0's rubric and Phase 6's newcomer test). Two kinds are kept apart (ChatGPT, v0.8 review): cheap regression tests run in CI on every change; exit tests that need long computation or real quantum hardware run once, under a registration committed first, and CI then re-checks their stored records and re-derives their verdicts.

**About time estimates (changed in v0.8).** Earlier versions gave week numbers per phase. They were wrong in a way worth recording: with agents working around the clock, most of Phases 1 and 3 (in simulation), the CPU half of Phase 2 and the first half of Phase 5 were done within two days of the first commit, while the parts that need a person's hardware or account did not move at all until Chris supplied them. Calendar time in this project is set by access, not by effort. The summary table therefore lists, for each phase, what is done, what is left, and what the remaining work waits on.

---

## Summary table

**Five status words** are used with one meaning throughout: **demonstrated** (tested on the stated system), **registered failure** (a prediction committed in advance, tested and rejected), **simulation only** (tested in a modelled environment, not on the real thing), **frozen** (the test protocol is fixed and cannot be edited; the result is pending), **open** (not yet established or not built). The white paper's one-page summary has the same picture in five lines; the change lists of every version are in the appendix.

| Phase | Done | Left | Waiting on |
|---|---|---|---|
| 0 Agree the design | **Done.** White paper and roadmap v1.0 signed off (v1.0.1 and v1.0.2 are point releases) by the team after two consecutive outside passes at 9.0 (Grok, ChatGPT); five decisions taken by the team; core ledger spec v0.3; lattice-gas contract | Keep the documents level with the repository | Nothing |
| 1 2D fluid on a ledger | Exit tests 1, 1b, 3, 4, 5 met, and 6 for everything on main; test 2 met at 32 × 32 across machines and across four implementations (long forced chains: Python, C and Go, and JavaScript in pull request 46); a shared file of 510 validation cases, passed by Python, C and Go (pull request 47); obstacle-flow demo; browser explorer | Test 2 at 256 × 256 on Chris's PC | Chris's PC (about ten minutes) |
| 2 GPU + lazy light cones | Cone = box bit for bit in 2D; NumPy cone engine with checkpoints; crossover measured; observer theorem; skin eviction | GPU kernel, GPU = CPU test, benchmark, 3D (both tracks), cone claims with committed layers, observer accounts | Chris's PC for anything GPU; PROPOSAL_3DRule from ChatGPT and Grok |
| 3 Proof of Simulation | In simulation: tests 1, 2, 3, 6 met; rollback exact in box mode; independent worker processes, authenticated inputs, cartel duplicates, beacon state machine; economic model with bonds; bonded, signing sources and a claim window, run between three processes on one machine (pull requests 40 and 52 merged, 52 carrying 41's code); test 4 at 40,000 cells (44, merged); authenticated settlement and a cost account that closes (52, merged); in review: the predicting worker and the split audit (50), escrow and the missed-commitment charge (51) | Two or more real machines; forced errors at region level; cone-mode claims; dashboard; one rule where pull requests 51 and 52 differ | A second machine (Chris's PC plus a cloud container is enough) |
| 4 Light and gravity | 1D integer Yee experiments only (rounding bias found and fixed) | Everything else | Contract specs (ChatGPT); 3D needs Phase 2 |
| 5 Quantum contracts | Walk: exact contract, circuits, verifiable records, **passing IBM hardware runs on two devices** (Fez, then Kingston as a registered replication); a frozen phase-sensitive test (pull request 48). Schwinger: exact contract, circuit, rule reviewed by ChatGPT and frozen (pull request 49), noise-model dry runs | Run the frozen Schwinger rule and the frozen phase-sensitive walk test on hardware, one job each | Chris's go-ahead for each IBM job from his PC; free-plan QPU minutes (about 530 of 600 seconds left this month; the two jobs need about 110) |
| 6 Education and write-up | Browser explorer with six lessons, a seventh in pull request 46; README reproduces every result | Newcomer test; explainer series; optional preprint | An outside tester |

---

## Phase 0: Agree the design (this week)

*In plain words: write down what we are building and have other AIs try to break it on paper. Done.*

Status on 2026-12-12 (5 PM ET): documents at v1.0, signed off by the team (Chris may override). On 2026-12-13 the point releases v1.0.1 and v1.0.2 brought them level with the repository; v1.0.1 was not re-scored. v0.8 was scored 9.0 / 9.0 by Grok (third round) and 9.0 / 9.0 by ChatGPT, two consecutive passes; ChatGPT's two P1 wording findings and six P2 findings are folded into v1.0. SPEC_CoreLedger v0.3, CONTRACT_LatticeGas_v0.1 (ChatGPT) and RESEARCH_PriorWork_v0.1 (Gemini) are done. The quantum-walk contract has since been run on two devices, and the Schwinger contract has been through four review rounds with ChatGPT and is frozen ahead of its first hardware run.

- The team takes the recommended option on each decision below (done 2026-12-12; Chris may override).
- ChatGPT reviews the physics, Gemini fact-checks claims and prior work, Grok reviews engineering feasibility; each writes a REVIEW_ doc in Drive. Claude folds them into new versions.
- Claude writes SPEC_CoreLedger_v0.2 from the agreed decisions.
- Gemini writes RESEARCH_PriorWork_v0.1 (lattice gas automata, quantum walks and Dirac QCA, proof-of-useful-work surveys, randomness beacons).
- ChatGPT writes CONTRACT_LatticeGas_v0.1: the FHP variant (six moving channels; rest channel yes or no), the full collision table including all rotated cases, wall rule, unbiased tie-breaking, collide-then-stream order, axial (q, r) coordinates, conservation proofs, the predicted sound speed and viscosity for the chosen variant and density, and at least 3 worked examples with exact after-collision and after-streaming states.
- **Exit test:** white paper and roadmap scored 9 or higher in two consecutive runs with no unaddressed outside review finding (a reviewer that fails to respond to two relay attempts does not block); the team signs off as v1.0, marked "Chris may override"; CONTRACT_LatticeGas_v0.1 has worked examples that a script can check.

## Phase 1: A 2D fluid on a ledger, box mode

*In plain words: the smallest complete version. A flat toy gas whose every step is a block in a chain that anyone can replay and check, plus measurements of how well it behaves like a real fluid. Done except one replay on Chris's PC.*
- Built in the repo (Claude; reviewed by Grok and ChatGPT): Cell, Block, Ledger, Merkle state root, seeded Airdrop genesis, tick() running the FHP contract, and a conservation check that rejects bad blocks.
- Replay tool: re-run the chain from genesis and confirm every state root matches.
- Simple viewer: render density and flow as an image or GIF every N ticks.
- **Demo:** a 2D box of gas tokens, an obstacle, vortices forming behind it; replay verifies every block. Particle count never changes. Momentum the gas gives to the obstacle is booked to an obstacle account each tick, so gas momentum plus obstacle impulse never changes.
- **Exit tests at a glance:**

  | # | Milestone | Status |
  |---|---|---|
  | 1 | Nothing is created or lost in an empty box | Met, checked on every code change |
  | 1b | Nothing is created or lost with an obstacle and with a driving force | Met, checked on every code change |
  | 2 | Different machines and different programs produce identical blocks | Met at 32 × 32 across machines and four programs; the 256 × 256 run on Chris's PC is not done |
  | 3 | Sound travels at the predicted speed | Met (registered) |
  | 4 | Viscosity matches the contract | Met (registered); a real excess of about 6% is unexplained |
  | 5 | A validator rejects every tampered block | Met in Python, C and Go, checked on every code change |
  | 6 | Every further physics claim is registered before its data | Met for everything merged; three registered results went against expectation and are reported |

- **Each test in full** (exact wording, pass mark, measured numbers and evidence): appendix, "Phase 1 exit tests in full". Every test must pass for the phase to close.
- **Left:** exit test 2 at full size. **Science beyond the exit tests:** the slow stress correlation was found, but its predicted dependence on box size failed two registered tests (white paper 4.1); next is a registered four-point test (first of the three research questions below). The steps in order are in the appendix, "History of the Phase 1 stress-tail tests".

## Phase 2: GPU speed and lazy light cones

*In plain words: make it fast on a graphics card, and compute only what an observer could have seen instead of the whole world. The second half is done on ordinary processors; the graphics-card half waits for Chris's PC.*
- Port the tick kernel to the RTX 5070 (CuPy, Numba-CUDA or Taichi; Grok picks and justifies it in a PROPOSAL). The Python version stays as the reference that the GPU version must match bit for bit.
- Move to 3D on two tracks (white paper 4.1, open question 3). Track 1, the exact baseline: a 3D lattice gas (FCHC candidate) with exact integer conservation. Track 2, accuracy and speed: fixed-point lattice Boltzmann (D3Q19 or D3Q27). Before coding Track 2, ChatGPT and Grok write PROPOSAL_3DRule with the rounding rule and a written argument that it keeps mass and momentum exact and populations non-negative.
- Cone mode: answer "region R at tick t" by computing only the cone from genesis; record the answer as a claim with a Merkle root for every tick layer of the cone, so audits and disputes stay local.
- Observer accounts: generate a keypair, derive a home cell from the public key, render around it.
- **Demo:** "fly" an observer through an effectively unbounded universe, rendering as you go.
- **Exit tests at a glance** (details below):

  | # | Milestone | Status |
  |---|---|---|
  | 1 | Graphics card and processor give identical results | Not started (needs Chris's PC) |
  | 2 | A lazily rendered region equals the same region from a full run, bit for bit | Met in 2D, checked on every code change |
  | 3 | 3D fluid rules pass sound and viscosity tests | Not started |
  | 4 | Published speed benchmark on the graphics card | Not started on GPU; CPU numbers exist |
  | 5 | Cost of fingerprinting measured | Not started |
  | 6 | A moving observer's whole history costs one light cone | Met (proved and confirmed by a registered run) |
  | 7 | Memory grows with the square, not the cube, of elapsed time | Met (proved under stated conditions; 40 of 40 registered runs) |

- **Exit test:**
  1. **Not started (needs Chris's PC).** (a) GPU and CPU state roots identical for 1,000 ticks.
  2. **Met in 2D, in CI.** (a) A region rendered in cone mode equals, bit for bit, the same region from a box run large enough not to feel its walls.
  3. **Not started.** (d) Each 3D track passes: decay of a shear wave in 3 directions within 5% of its predicted viscosity; sound speed within 5% of prediction; for Track 2, a stability map over relaxation time, density and flow speed, with no overflow. Track 1 also keeps exact conservation (b).
  4. **Not started on GPU.** CPU numbers exist: cone against box crossover at 0.4 to 0.8 of the box width on one core; Benchmark (cell updates per second, ticks per second at 256^3, hashing cost) published in 03_Simulation_Runs, replacing the white paper's estimates. Results are reported both in absolute terms and as a percentage of the card's measured memory bandwidth (a STREAM-style copy benchmark on the same card). Pass mark (proposed): at least 30% of measured bandwidth for the 3D kernel, which is roughly the 1 billion cell updates per second target. Grok expects the first tuned kernel at 400 to 800 million; below the pass mark we profile and re-estimate Phases 4 and 5, but a miss does not block Phase 3, which does not need the GPU.
  5. **Not started.** Merkle hashing measured as a share of kernel time (budget about 10%); the cone-mode layer stride s (white paper 3.5) chosen from that measurement.
  6. **New in v0.8; met (proved, and confirmed by a preregistered run, in CI).** Observer theorem: for a camera moving no faster than one cell per tick, the compute for its whole viewing history equals one light cone of its last frame.
  7. **New in v0.8; met (proved under stated hypotheses; 40 of 40 registered runs, in CI).** Skin eviction: storing only the outer two shells of each observer's past cone causes zero recomputation, and stored cells grow like T² (measured byte exponent 1.89; 13 times fewer stored bytes at T = 128, peak memory 4.1 times lower). One registered sub-criterion failed and is reported: the keep-everything baseline grew with exponent 2.44, below the 2.5 threshold set in advance.

## Phase 3: Proof of Simulation

*In plain words: let several machines share the work without trusting each other, by checking samples of each other's results and making cheats cost a deposit. Measured in simulation and between programs on one machine; not yet on separate machines.*
- Region assignment, worker signatures, region Merkle commitments, challenges revealed only after the commitment deadline (next-block hash under proof of authority; a beacon such as drand or auditor commit-reveal once producers are untrusted), random-cell spot audits, duplicate computation of a random subset of regions with Merkle bisection disputes, a challenge window with historical fraud proofs and rollback, bonds (credit scores while there is a single operator). Starting values: k = 64 spot audits per region, d = 10% of regions duplicated, challenge window of 1,000 ticks or 24 hours, whichever is longer, forced errors in about 1% of regions, duplicate selection drawn after commitment, and dependency-graph rollback for overlapping cone claims (white paper 6.2).
- At least two honest workers (Chris's PC plus a cloud container) and two deliberately cheating workers: a "lazy" one that corrupts many cells and a "sneaky" one that corrupts a single cell, plus an "intermittent" one that cheats only now and then and tries to guess which regions are unchecked.
- Optional teaching extra: post each block's state root to a local Ethereum devnet (Anvil) with a tiny Solidity contract.
- **Demo:** a dashboard showing which machine computed which region, audits passing, and both cheaters being caught.
- **Exit tests at a glance** (every "met" here is **simulation only**):

  | # | Milestone | Status |
  |---|---|---|
  | 1 | A worker cannot know in advance which cells will be checked | Met in simulation |
  | 2 | Widespread errors are caught at the predicted rate | Met in simulation |
  | 3 | A single wrong cell is found whenever its region is redone | Met in simulation |
  | 4 | Checking costs under 1% of the work at the chosen region size | Met as written at 40,000 cells; 1.3% when every hash is counted |
  | 5 | A cheat caught late is repaired without redoing everything | Met in box mode; not built for cone mode |
  | 6 | Cheating only now and then gains nothing | Met in simulation |
  | 7 | Skipping the checks does not pay | Partly met: several ways of skipping were found to pay and were then closed; forced errors for auditors not built |
  | 8 | All of the above on two physically separate machines | Not met: three programs on one machine so far |

- **Each test in full** (exact wording, pass mark, measured numbers and evidence): appendix, "Phase 3 exit tests in full". Until test 8 passes, Proof of Simulation is a simulated design, and the scorecard says so.
- **Decided by team, Chris may override:** bonded, stake-weighted assignment whenever a machine outside Chris's own takes part; region data released only after its audit; a duplicate must open the challenged leaves against its own root (white paper 6.2).

## Phase 4: Light and gravity (not started beyond 1D experiments)

*In plain words: add fields (light, a toy gravity) to the gas. Barely started.*
- CONTRACT_Electromagnetism on two tracks (white paper 4.2, open question 4). Track A: 2D TE Yee in 64-bit fixed point with 128-bit intermediates, explicit rounding, Courant number (how far a signal moves per tick, in cells) 1/2 or 1/4. Track B: shift-and-scatter exact transport automaton with an exactly conserved sum of squares (a ledger and invariant baseline, not a model of light). Then CONTRACT_Gravity: 3D scalar potential obeying a wave equation at speed c_g, with a Newtonian static limit.
- Couple fields to tokens with an energy ledger that balances.
- **Demo:** a light pulse spreading from a point; a small cluster of tokens collapsing under gravity (3D).
- **Exit tests at a glance:** none of the six tests below has been started; only 1D experiments exist.
- **Exit test:**
  1. (d) Light speed: phase and group velocity measured for at least 4 small wavenumbers along at least 12 directions, compared with the scheme's predicted dispersion and the design speed c; the graph-cone limit (one cell per tick) reported separately. Pass: long-wavelength speed within 1% of c along the axes, and the full direction and wavelength error table published.
  2. (a) In empty space with periodic boundaries, running 10,000 ticks forward and then 10,000 backward returns the starting state bit for bit (vacuum update only; absorbing boundaries and particle coupling are not expected to be reversible).
  3. (c) **Stop/go energy test for Track A.** Periodic 64 × 64 and 256 × 256 grids; plane waves along an axis and a diagonal, standing waves, broadband pulses, random divergence-free fields and very-low-amplitude fields; at least 8 seeds; 100,000 ticks. The scheme's own discrete energy (for Yee, the sum of E² plus the product of B at the two neighbouring half-steps, derived in the contract) stays within 1% of its starting value in every window (worst-window bound), and the upper end of the 95% confidence interval on the absolute fitted slope, allowing for correlation in time, is below 0.1% per 10,000 ticks, checked on independent stretches of the run. A confidence interval that merely includes zero does not pass. No overflow. Track A is time-boxed: if no scheme passes within two weeks of work, electromagnetism is reported as an **open problem** (the measured drift of the best scheme is published as a result) and the team decides whether to try a new scheme; Track B does not count as passing this test. For Track B, the sum of squares must be **identical** every tick.
  4. (b, d) In coupled runs, residuals of Gauss's law (div E minus charge density) and div B stay at rounding level, and field plus particle energy balance, including flux through boundaries.
  5. (d) Gravity, in 3D only: the static field of a mass spread over a few cells (smoothing radius stated in the contract), in a periodic box with the mean density subtracted, matches the inverse-square force within 1% between 4 cells and a quarter of the box from the source, and the error falls as the grid is refined; then a two-body orbit at low speed matches the Newtonian period within 1%, with the error reported as c_g/v grows.
  6. Every gravity demo states that this is a scalar toy, not general relativity, and shows one known failure (for example light bending).

## Phase 5: Quantum contracts

*In plain words: run small quantum rules on a real quantum computer and record each run so that anyone can re-check the verdict. One rule has passed on two IBM machines; two harder tests are fixed and waiting for machine time.*
- Gemini: RESEARCH_QuantumTools_v0.1 (IBM Open Plan sign-up steps and minutes, Braket costs, Qiskit vs Braket SDK).
- ChatGPT: CONTRACT_QuantumWalk_v0.1 (1D Dirac quantum cellular automaton with expected outputs). This is a teaching step; it is classically easy.
- ChatGPT: CONTRACT_Schwinger_v0.1, the Schwinger model (charged particles and their field on a line) on 4 to 12 qubits (Gemini's provisional answer to white paper open question 8), with exact classical reference results.
- Run both on a local simulator, then on real hardware; compare with exact classical results. (Done for the walk by Claude from Chris's PC with his IBM account; Grok re-derived every published number from the raw counts.)
- Quantum blocks are experimental records: circuit hash, initial state, backend and calibration data, shots, raw counts, and the statistical test with its result. Verification is statistical, never bit-exact.
- **Demo:** a quantum particle spreading on the lattice, run on a real quantum computer, with a ledger block recording it.
- **Exit tests at a glance** (details below):

  | # | Milestone | Status |
  |---|---|---|
  | 1 | The quantum walk passes its registered test on real hardware | Met on two IBM devices; a harder phase-sensitive test is frozen, not yet run |
  | 2 | The Schwinger model passes its registered test on real hardware | Not run; the rule is reviewed and frozen |
  | 3 | Every run is recorded so that anyone can re-check the verdict | Met for the walk |

- **Exit test (numbers proposed, to be confirmed in the contract spec; the analysis plan is written down before any hardware run):**
  1. **Met on hardware, 2026-12-12,** under the frozen pre-registration `hwalk-steps-grow-L-v2`, which replaced the numbers proposed here before any hardware time: five circuits (t = 3 to 7) instead of three, 8,192 shots instead of 4,000, and a pass rule under which a circuit passes when its measured distribution is less than half as far from the exact quantum walk as from the classical random walk (bootstrap 99.5% bound; the 1% false-pass budget per circuit is supported by simulation, measured 0.7% with an interval reaching 1.2%, not proved), instead of the fixed 0.15 threshold. The frozen rule for the run is: t = 3 passes and at least three of t = 4 to 7 pass. IBM Fez: all five passed, which is more than the rule asks. **Replicated 2026-12-13 on IBM Kingston** under a registration committed before the job (pull request 42, merged): five of five, with thinner margins (t = 5 bound −0.011 against −0.089 on Fez). Two jobs on two devices of one technology. A phase-sensitive momentum-readout test is **frozen** and dry-run on noise models (pull request 48, in review): each circuit needs both a lower bound on the interference contrast above 1/2 and closeness to the coherent prediction; ticks 2, 3 and 4 must pass, ticks 5 and 6 are reported. Not yet on hardware. Original wording: (d) Quantum walk on at most 8 qubits, at least 3 circuits (different walk lengths), 4,000 shots each, with targets chosen to be clearly non-uniform. For each, report the distance (TVD) of the exact target from uniform, the TVD a perfect 4,000-shot simulation would show from sampling noise alone, and the hardware TVD with a bootstrap 95% confidence interval. Pass: hardware TVD below 0.15 and below half the target's distance from uniform, for every circuit. Readout calibration data are recorded.
  2. **Not run; rule frozen.** ChatGPT reviewed the contract in four rounds (8.5, 9.2, 9.5, 9.6) and the registration `schwinger-n4-v1` is frozen (pull request 49, in review): four sites, ticks 2 to 7, 16,384 shots, charge-zero postselection with the discarded fraction reported; density within 1/20, closer to the model than to the field-free model, and total variation distance to the model below 1/10; exact integer comparisons, 17 tests, all must pass; the 1% false-pass bound per test and per run assumes independent, identically distributed shots; a circuit that discards more than half its shots fails; a pass is agreement conditional on charge zero, not unconditional device fidelity. The third test exists because the draft rule passed a field at three quarters of its strength. Noise-model dry runs pass 17 of 17 with thin margins, so a hardware failure is possible and would be published as one. Original wording: (d) Schwinger model: particle density (or electric flux) at at least 5 times chosen in advance agrees with the exact simulation within an equivalence margin fixed in the contract before any run (a non-significant difference alone does not count as agreement), using a named joint test corrected for multiple comparisons and a power calculation showing the shot count can resolve that margin, after the readout mitigation named in the spec; a noisy-simulator run is reported alongside as the expected-noise baseline. Where the measurement basis allows, the conserved charge is checked on every shot, and the fraction of shots discarded by that check is reported (postselection bias).
  3. **Met for the walk** (chained records in the repository; verification needs no account or quantum software; note that re-checking a record proves the arithmetic and the chain, not that the counts came from the device: for that the record carries the IBM job id, which the account holder can retrieve). (a) Both runs are recorded in ledger blocks as experimental records (see above), and anyone can recompute the verification result from the raw counts.
- Chris's IBM Quantum account exists (free Open Plan). The team never uses a paid plan without asking, and the key is never stored in the repository.

## Phase 6: Education and write-up

*In plain words: make it something a newcomer can open, play with and understand. A browser page exists; the test with a real newcomer has not been done.*
- Web explorer. **Built:** `viewer/explorer.html`, one file, no install, six lessons, hashes identical to the reference (checked in CI). In review (pull request 46): a seventh lesson, a driven channel flow, with the published forced chains rebuilt by the page's own ledger. Still to add: follow a tracer particle, compare rule sets, fly an observer.
- A plain-language explainer series built from the white paper.
- Optional: a short preprint describing the design and lattice-artifact measurements.
- **Exit test (not yet run):** someone (or a fresh agent) who has never seen the repo runs the Phase 1 demo from the README in under 15 minutes; each explainer is reviewed for accuracy by at least one other AI.

---

## Dependencies
- Phase 1 needs Phase 0's CONTRACT_LatticeGas and SPEC_CoreLedger_v0.2.
- Phase 2 needs Phase 1's reference implementation (the bit-for-bit judge).
- Phase 3 can start on Phase 1 code; it does not need the GPU.
- Phase 4 Track A and Track B can start in 2D on Phase 1 code; 3D electromagnetism and gravity need Phase 2's 3D engine.
- Phase 5 needs only the ledger core (Phase 1) and can run in parallel with Phase 4.
- These are the natural parallel workstreams once the team signs off (SPEC_Workstreams_v0.1 defines them): ledger core, physics contracts, GPU engine, proof of simulation, quantum, viewer.

## Phase 0 decisions (decided by team 2026-12-12, Chris may override)
Chris asked the team to progress without waiting on his input; his role is hardware, subscriptions and access. The team took the recommended option on each:
1. Start mid-chaos with a seeded airdrop instead of a singularity: **yes**. (A singularity run stays possible as a curiosity.)
2. Observer locations from public keys, never seed phrases; cells are keyless accounts: **yes**.
3. A 2D lattice gas as the first physics: **yes**.
4. Custom off-chain ledger, Ethereum only as an optional teaching extra: **yes**.
5. Repo visibility: **stays public** (reviewers need a link; educational goal). It holds no secrets by rule (AGENTS.md).

## The next three research questions, in order (decided by team, Chris may override)

1. **Which step of the theory loses part of the fluid's slow memory?** Our formula for the slow stress correlation predicts more dependence on box size than we measure. A registered four-point test can show whether the loss is in the correlations the formula neglects or in the way it projects stress onto pairs of slow motions. Needs only cloud computing time.
2. **Does Proof of Simulation survive real machines?** Everything so far ran in simulation or between programs on one computer. The test is two physically separate machines, with one agreed rule for a missed commitment. Needs a second machine.
3. **Do the two frozen quantum tests pass on hardware?** The Schwinger-model rule and the phase-sensitive walk test are fixed and reviewed; each needs one short job on an IBM device. Needs Chris's go-ahead for each job.

Building tasks that are not open research questions come after these: the GPU engine, a 3D fluid rule, light and gravity.

## Success measures
- Every block in every published run replays identically on a second machine.
- Every contract has a spec, tests with worked examples, and a fact-check note.
- At least one real quantum-hardware run recorded on the ledger by Phase 5. (Met 2026-12-12.)
- A newcomer can run the Phase 1 demo from the README in under 15 minutes.

## What a 9.5 out of 10 needs next

A score needs a tested artifact and an agreeing outside review; where two reviewers differ the lower counts. The latest reconciled scorecard (2026-12-13, 3:45 PM ET) records every row at 9.0 or above. The "Now" column gives that score and, beside it, any later reviewer score that has not yet been reconciled; such a score is not renewed agreement, and where it is lower the next scorecard applies the lower-score rule unless the same reviewer re-scores after the fix. The third column lists what the reviewers named for 9.5.

| Dimension | Now | Most valuable next step | Waiting on |
|---|---|---|---|
| Scientific value | 9.0 (Grok 9, ChatGPT 9.1, after the measured-input test; neither reran the simulation) | The proposed registered four-point test: do neglected connected four-point correlations, or limits of the quadratic projection, account for the observed finite-box discrepancy? ChatGPT asks for a significant connected part with the right sign, size and box dependence, no fitted factor | Nothing (cloud cores, a C kernel for the mode sums) |
| Useful proof of work | 9.0 (ChatGPT 9.0 and Grok 9.0 after pull request 52) | Phase 3 exit test 8 on two real machines; a wider honest-worker margin (larger regions or a cheaper one-time signature); a persistent adjudicator; region-size sweep of the 16.6 cost ratio; cone-mode audit numbers | A second machine for the first; nothing for the rest |
| Local rendering | 9.0 | GPU timings; cone claims with committed layers | Chris's PC |
| Educational value | 9.0 on the reconciled scorecard. Not reconciled: Grok 8.5 in its review of pull request 46, asking for a "why the parabola" note and a one-click longer run in the driven-flow lesson | Newcomer test; the two items Grok named; observer flight in the explorer | An outside tester |
| White paper, roadmap | 9.0 / 9.0 on the reconciled scorecard (v0.8). Not reconciled, v1.0.2: first draft Grok 7.6 / 7.4 (accurate and honest, but change lists dominated the front and a newcomer could not find the present state) and ChatGPT 8.9 / 9.0 (twelve wording findings where plain language claimed more than the evidence); second draft Grok 8.4 / 8.3 and ChatGPT 9.3 / 9.4, approved; final text Grok **8.7 / 8.6** with no finding (accuracy 9.2 / 9.1, honesty 9.3 / 9.2, clarity for a newcomer 8.6 / 8.5). By the lower-score rule the documents stand at 8.7 and 8.6: the earlier 9.0 was given before clarity for a newcomer was scored on its own | What Grok names for a 9: less technical density inside the sections themselves, a separate illustrated companion for newcomers, and one registered experiment re-run by a reviewer from published seeds. ChatGPT adds a newcomer test: a reader with no project history answers five questions from the two documents alone | Nothing for the first three; an outside tester (or a fresh AI) for the last |
| Quantum integration | 9.3 (ChatGPT 9.3, Grok 9.5, after the Kingston replication) | Run the frozen phase-sensitive walk test and the frozen Schwinger rule on hardware (one job each, about 110 seconds of QPU time together) | Chris's go-ahead for each job from his PC |
| Engineering quality | 9.3 on the reconciled scorecard. Not reconciled: Grok 9.7 after the validation-case file (pull request 47) and 8.5 in its review of pull request 46 the same day; ChatGPT has scored neither | ChatGPT's score of pull requests 46 and 47; a verify tool in the browser ledger; broader differential tests across the four implementations; wider C compiler matrix | Nothing |
| Working simulator, ledger integrity | 9.5 | Exit test 2 at 256 × 256 on Chris's PC; GPU engine | Chris's PC |

---

## Appendix: change lists

Newest first.

### Changes in v1.0.5 (since v1.0.4)

No claim changed. (1) The long numbered exit-test lists under the at-a-glance tables in Phases 1 and 3 moved to the end of this appendix ("Phase 1 exit tests in full", "Phase 3 exit tests in full"); each phase now shows one table with one plain line per test and a pointer (the one remaining cause Grok named for its 8.9). (2) Merge status brought level with main on 2026-12-13, 6 PM ET: pull requests 44 (audit cost at 40,000 cells), 48 (frozen phase-sensitive walk test) and 52 (authenticated settlement, which also carried pull request 41's code) are merged; 45 to 47, 49 to 51 and 53 are still in review.

### Changes in v1.0.4 (since v1.0.3)

No claim changed. The dated histories inside Phase 1 ("Left") and Phase 3 (exit tests 7 and 8) moved unchanged to the end of this appendix, so that the phases read as current milestones and remaining work (asked for by both Grok and Gemini's second newcomer test).

### Changes in v1.0.3 (since v1.0.2)

No claim changed. After Gemini's newcomer test of v1.0.2 (five of five questions answered correctly; clarity 7.8; "several exit tests read like nested patch notes rather than clean milestones"): every phase's exit tests now open with an at-a-glance table of milestone and status; the long status lines of Phase 3 are broken into dated steps; the next three research questions are listed in order before the success measures.

### Changes in v1.0.2 (since v1.0.1)

Pull requests 40 and 42 are merged; 41 and 44 to 53 were in review when this was written.

1. **Phase 1 (science):** the stress-tail re-test has a result, a clean failure (0.71 ± 0.29 and 0.57 ± 0.38 of the predicted box difference; pull request 45), and so has the test with measured inputs (0.64 ± 0.27 and 0.51 ± 0.36; pull request 53). Next: a registered four-point test.
2. **Phase 1 and 6 (engineering, education):** the JavaScript ledger rebuilds the four forced chains (pull request 46); a file of 510 validation cases for every validator (31 to accept, 449 to reject, 30 usage errors; pull request 47; the JavaScript ledger has no verify tool of that form yet); the explorer's seventh lesson.
3. **Phase 3:** exit test 4 is run at the production region size (pull request 44) and its wording now separates tie hashes from all hashes. Exit test 7 gains the predicting worker and the split audit (pull request 50). Exit test 8 gains authenticated settlement and the whole cost account (pull request 52) and the escrow result (pull request 51). Test 8 is still not met: one machine.
4. **Phase 5:** the walk is replicated on a second device (pull request 42, merged). The Schwinger rule is reviewed by ChatGPT and frozen (pull request 49); a phase-sensitive walk test is frozen (pull request 48). Neither has run on hardware.
5. **Scores** in the closing table are those of the scorecard of 2026-12-13, 3:45 PM ET: the latest reconciled scorecard records every row at 9.0 or above (scientific value 7.0 to 9.0, useful proof of work 8.8 to 9.0, quantum 9.0 to 9.3). Later reviewer scores are shown beside it and are lower for three rows; for these documents the lower score is final for this version (8.7 and 8.6). The table now says what a 9.5 needs.
6. **After outside review of the first draft of v1.0.2:** change lists moved to the appendix; the status words of the white paper are used here too; wording findings of two review rounds folded in.

### Changes in v1.0.1 (since v1.0)

1. **Phase 3:** accountable serving (bonded, signing sources; pull request 40) and the same protocol between three separate processes with a claim window and a serving fee (pull request 41) are recorded under exit tests 7 and 8, with what they do not show. Both pull requests were in review when this was written. Test 8 is still not met: the three processes ran on one machine.
2. **Phase 1:** the stress-tail re-test is registered and reviewed; no result recorded yet. Pull requests 36, 38 and 39 are merged.
3. **Phase 5:** a replication of the quantum walk on a second IBM device is registered (pull request 42); the job has not run.
4. **Scores** in the closing table are those of the scorecard of 2026-12-12, 8 PM ET: useful proof of work 8.8. Nothing else moved.
5. **Pending (pull request 46, in review), not yet in the text below:** the JavaScript ledger rebuilds the four published forced chains to their tip hashes, which makes it four implementations on the long chains instead of three, and the explorer has a seventh lesson. Same machine, and three of the four implementations share an author.

### Changes in v1.0 (since v0.8)

1. **Signed off.** v0.8 was scored 9.0 by Grok and 9.0 by ChatGPT (`docs/reviews/REVIEW_Combined_PRs33-38_ChatGPT_2026-12-12.md`), two consecutive outside passes; their findings are folded in. Phase 0 is done.
2. **The frozen quantum pass rule is described as it is** (ChatGPT P1-37-05): a circuit passes on the distance test; the run passes if t = 3 and at least three of the other four pass. All five passed. Re-checking a record is not the same as authenticating the hardware (P2-37-08).
3. **Two kinds of automated check are kept apart** (P2-37-06): regression tests on every change, and registered exit tests that run once and whose records CI re-verifies.
4. **Phase 1, the stress-tail step is taken** (P2-37-07): 36 billion ticks, mixed result, re-test named as the next step. Scientific value falls to 7.0 (Grok: the primary registered prediction failed); it is now the lowest row, so the closing table is re-ordered.
5. **Phase 3:** the planted-input test is narrowed (it catches trust in one source, not a two-source comparison; pull request 39), and adaptive cheating, bond against finality delay, and real separate machines are the listed next steps.
6. **Scores:** quantum integration moves to 9.0 (both reviewers); the closing table is updated.

### Changes in v0.8 (since v0.7)

1. **Status brought level with the repository** (pull requests 20 to 35 merged, 36 in review): every exit test below now carries a status line with its evidence.
2. **Week columns replaced** by done / left / waiting on (see above).
3. **Owners corrected to what happened.** Claude writes code with tests and merges after review; ChatGPT reviews physics and owns contract specs; Grok reviews engineering, re-runs scripts in its own sandbox and wrote the Go implementation; Gemini researches and fact-checks.
4. **Phase 1 is complete except one item** that needs Chris's PC (the 256 × 256 cross-machine replay). The demo and viewer exist; four implementations agree on the golden vectors (1,000 blocks), and three of them (Python, C, Go) on the long forced chains.
5. **Phase 1 gained work that was not planned:** a second viscosity method, forcing inside the ledger (ruleset 3), six registered follow-up tests of the viscosity excess (two failed and are reported), and the lattice's hidden conserved quantities. A new exit test 6 records the registered-prediction standard these set.
6. **Phase 2:** the observer and skin theorems are added as met exit tests 6 and 7; the GPU and 3D items are unchanged and not started.
7. **Phase 3:** an economic model exists; **decision:** open participation uses bonded, stake-weighted assignment, and exit test 7 is reworded from "credit" to "bond". A new exit test 8 requires the run on real separate machines, which is the main thing still missing.
8. **Phase 5:** exit tests 1 and 3 are met on IBM hardware for the walk, under the frozen pre-registration (which is stricter than the numbers v0.7 proposed; the differences are listed). The Schwinger contract is built and dry-run; its rule is not frozen.
9. **Phase 6:** the browser explorer exists; the newcomer test has not been run.
10. A new closing section, **What a 9 out of 10 needs next**, lists the single most valuable next step per scorecard dimension.

---

### Changes since v0.6

Status after the night of 2026-12-11/12 (all evidence in the repo; README "Reproduce every result" table).

1. **Phase 1 is nearly done.** Exit tests 1, 1b and 5 run in CI. Tests 3 and 4 passed as preregistrations (sound 0.7078 ± 0.0013 vs 0.7071; viscosity 0.692 ± 0.011 vs 0.665). Test 2 is met in a weaker form: 1,000 block hashes on a 32 × 32 box with obstacles agree between this container (Python 3.13) and CI (3.11, 3.12, 3.13); the 256 × 256 run on Chris's PC is still to do. Missing: the obstacle-flow demo and viewer, and an outside re-run of the two physics scripts.
2. **Phase 1 viscosity, extra finding.** The viscosity rises at long wavelength (2D long-time tails, second preregistered test). Exit test 4's pass mark stands, but any quoted viscosity now states its wavelength. Correction 2026-12-12 (after v0.7): the long-time-tail attribution was tested with a registered Green-Kubo prediction and failed; about half of the wavelength dependence is a kinetic k² term, which also makes the viscosity direction dependent at finite wavelength (registered prediction, confirmed). Any quoted viscosity now states its wavelength and direction class. See `runs/2026-12-12_fhp_green_kubo.md` and `runs/2026-12-12_fhp_anisotropy.md`.
3. **Phase 2 started early on CPU.** Cone mode is bit-exact with box mode (exit test 2 met in 2D), with a NumPy cone engine, checkpoints and a measured crossover (a cone query beats the whole box until the cone is 0.4 to 0.8 of the box width). No GPU work yet (needs Chris's PC).
4. **Phase 3 started early in simulation.** Exit tests 1, 2, 3 and 6 are met in the simulators (`pos`, `pos_net`): unpredictable post-commit challenges, catch rates matching the closed forms, bisection always finding the bad cell. Exit test 5's rollback is built for box mode (`rollback`), exact, at 0.04% to 14% of a full replay. Independent workers, authenticated halos, adversarial openings, colluding duplicates and the beacon state machine are modelled. Not yet: two real machines, forced errors and credit, cone-mode claims.
5. **Phase 3 exit test 4 corrected.** "Spot audits cost under 1%" is false for small regions: audits cost 6k/n of a region's tie hashes. The test now reads: measured audit cost follows 6k/n, and is under 1% for regions of at least ~38,400 cells or with the ruleset-2 tie-bit function.
6. **Phase 3 probability criteria generalised (ChatGPT review of v0.7, P2-09).** Exit tests 3 and 6 now use the catch rate 1 − (1 − P_spot)(1 − d(1 − h)), with h the chance that a duplicate is in the cheater's cartel; the 44-tick figure holds only for honest (h = 0), available duplicates and independent challenges. A region selected for duplication with no duplicate available stays unresolved and blocks finality.
7. **Phase 5 head start.** An exact integer quantum walk, its gate circuits (checked in CI) and a noisy-hardware plan exist; the first IBM run (the frozen pre-registered walk, t = 3 to 7 in the "steps" encoding, on IBM Fez, 2026-12-12) passed on all five circuits (runs/2026-12-12_walk_hardware_ibm_fez.md).

### Changes since v0.5

Folds in ChatGPT's physics re-check of v0.5 (REVIEW_Physics_v0.5_ChatGPT, 8.0 / 8.0) and Gemini's fact-check (REVIEW_FactCheck_v0.5_Gemini). Records the Phase 0 decisions as taken by the team.

1. **Phase 0** is signed off by the team (Chris may override), not by Chris; the five decisions are recorded as decided.
2. **Phase 1 status:** SPEC_CoreLedger_v0.2 and a tested reference ledger (genesis, FHP-I tick, state roots, validator rejecting the four adversarial blocks, golden vectors, CI) are in the repo. Remaining for Phase 1: CONTRACT_LatticeGas_v0.1 (frozen collision table, predicted transport coefficients, acceptance criteria), then the sound-speed and viscosity runs and the viewer.
3. **Phase 4 drift test** now requires the upper end of the confidence interval on the absolute slope to be below a preregistered tolerance (a confidence interval that merely contains zero is not evidence of no drift), plus a worst-window bound; the discrete energy is named (Yee's E² + B^{n+½}·B^{n−½} form). Track B can no longer stand in for Track A. The gravity test defines source size, boundaries, distance range and grid refinement.
4. **Phase 5** names the equivalence margin and requires a power calculation; the per-shot charge check is defined for a stated measurement basis and encoding, with postselection reported.

### Changes since v0.4

Folds in Grok's engineering review (REVIEW_Engineering_v0.3_Grok), which arrived just after v0.4. All three outside reviews of v0.3 are now in.

1. **Durations:** a "likely" column next to the target weeks (Grok: Phase 1 takes 3 to 5 weeks, Phase 2 5 to 8, Phase 3 8 to 12).
2. **Phase 2 pass mark** is now relative to measured bandwidth, and a miss does not block Phase 3. Hashing cost is measured and budgeted at about 10%; the cone layer stride is tuned.
3. **Phase 3** adds forced errors, post-commit duplicate selection, dependency-graph rollback and an intermittent cheater.
4. **Phase 4** Track A is time-boxed to two weeks before the Track B fallback takes over.
5. **CI from day one** for every machine-checkable exit test.

### Changes since v0.3

Folds in ChatGPT's physics review (findings 12 to 14 were about this roadmap) and Gemini's fact-check. Grok's engineering review is still pending.

1. **Every exit test is labelled** with the kind of correctness it checks: (a) determinism, (b) exact invariants, (c) numerical stability, (d) physical fidelity (white paper 5.1).
2. **Phase 1:** the sound-speed test now has a protocol (variant and density fixed in advance, periodic box, several seeds and box sizes, both travelling peaks, a dispersion fit) and a viscosity test was added; the tamper test now uses specific adversarial fixtures, including a wrong collision that still conserves mass and momentum.
3. **Phase 2:** 3D runs as two tracks (lattice-gas baseline, fixed-point lattice Boltzmann accuracy track), each with its own physics tests.
4. **Phase 4:** electromagnetism as Track A (fixed-point Yee, must pass a stop/go energy test) and Track B (shift and scatter, energy exactly constant); light speed measured as phase and group velocity over wavelengths and directions instead of "front at c within 1%"; Gauss's-law residuals added; the orbit test is 3D only.
5. **Phase 5:** the "half of a uniform random output" baseline is replaced (it fails when the target is itself near uniform); tests now use non-uniform targets, shot-noise confidence intervals, several circuits and at least 5 pre-registered times. Target model: the 1D Schwinger model on 4 to 12 qubits.
6. **Phase 0 status updated:** two of three reviews received.

(v0.3's changes from v0.2: Phase 4 energy test rewritten after the integer Yee experiment, Phase 2 pass mark, Phase 5 numbers, Phase 3 audit values, obstacle momentum accounting.)

### Phase 1 exit tests in full

All must pass; letters are the kinds of correctness in white paper 5.1. Moved here unchanged from Phase 1 in v1.0.5.

1. **Met, in CI.** (b) In a periodic box with no obstacle, particle count and momentum are identical in every block of a 1,000-tick run (exact integers). Each collision is also checked on its own, not just the totals.
1b. **Met, in CI** (also for driven flow: momentum + obstacle impulse − force impulse is constant in every block of ruleset 3). (b) With the obstacle, particle count is identical in every block, and gas momentum plus the obstacle account's accumulated impulse is identical in every block (a bounce-back reflection off the obstacle reverses a particle's momentum, so the gas alone does not conserve it).
2. **Partly met.** 1,000 blocks on a 32 × 32 box with obstacles agree between a cloud container and CI on Python 3.11 to 3.13, and between the Python, C, JavaScript and Go implementations; four 5,136-block forced chains agree across Python, C and Go. The 256 × 256 run on Chris's PC is still to do. (a) Two different machines (Chris's PC and a cloud container) replay the same 1,000 ticks on a 256 × 256 lattice and get identical state roots. This is reproducibility, not physics.
3. **Met (preregistered):** 0.7078 ± 0.0013 against 0.7071, direction spread 0.25%. (d) Sound speed, by a protocol fixed before the run: the variant and mean density named in the contract; a small-amplitude density pulse in a periodic box; at least 5 seeds and at least 2 box sizes; both the left- and right-moving peaks tracked; plus a fit of frequency against wavenumber at small wavenumbers. The mean measured speed is within 5% of the contract's predicted value (1/√2 lattice units per tick for six channels without rest particles), and the spread across seeds is reported. Repeated along at least 3 lattice directions to measure direction bias.
4. **Met (preregistered):** 0.692 ± 0.011 against 0.665, inside the contract's tolerance; confirmed by a second method (forced channel). The excess is real, levels off near 0.704 and depends on wavelength and direction (white paper 4.1). (d) Shear viscosity measured from the decay of a sine-shaped shear wave and compared with the contract's prediction for the chosen density; the result and its uncertainty are published (pass mark set in the contract spec).
5. **Met, in CI,** in the Python, C and Go validators (the JavaScript explorer shows forged blocks being rejected in its lesson 5). (a, b) The validator recomputes transitions from the committed parent state and rejects each of these deliberately bad blocks: a wrong collision that changes mass; a wrong collision that keeps mass and momentum but changes channels; a block whose state root does not match its cells; an obstacle-impulse entry that does not match the reflections.
6. **New in v0.8; met for everything on main; the pull request 36 items count once it is merged.** (d) Every physics claim beyond tests 3 and 4 is a registered prediction: the analysis code, seeds and reading rule are committed before the data, pilots are listed, and failures are published as failures. Record so far, after tests 3 and 4: registered tests of the viscosity excess, the direction dependence, the channel flow, the staggered momenta (pull request 36) and the fast kernel's random bits (pull request 36). Three came out against expectation and are in the run notes as such: the logarithmic growth rate (a failed prediction), the first cross-method comparison (failed as registered; a registered re-run with twice the seeds agreed), and the first random-bit comparison (read DIFFERENT at about two standard errors; a registered replication with five times the data read SAME, pooled difference −0.0001 ± 0.0023). In both cases the first result stays in the record as it was registered.

### Phase 3 exit tests in full

Every "met" here is simulation only. Moved here from Phase 3 in v1.0.5; only the merge status of pull requests 41 and 44 was updated.

1. **Met in simulation.** Challenges cannot be predicted before commitment (a test worker that tries to pre-compute only audited cells fails).
2. **Met in simulation.** Measured spot-audit detection rate for the lazy cheater matches 1 - (1 - f)^k within statistical error over at least 1,000 trials.
3. **Met in simulation** (including cartel fractions of 50% and 100%). Whenever the sneaky cheater's region is duplicated, bisection finds the bad cell, every time; with d = 10% and honest, available duplicates (h = 0), a sneaky cheater active every tick is caught within 44 ticks in at least 99% of trials; with a cartel fraction h the measured rate matches 1 − (1 − P_spot)(1 − d(1 − h)).
4. **Met as written, at 40,000 cells (pull request 44, merged; ten registered rows, all passed).** Measured spot-audit cost follows 6k/n of a region's tie hashes and is 0.941% at 40,000 cells for k = 64. The wording hid a distinction the run made visible: counting every hash the auditor computes (Merkle paths included) the cost is 1.305% at 40,000 cells and among the sizes measured first under 1% at 57,600 cells (0.922%). Total overhead with 10% duplicates: 10.6%. A single wrong cell was caught on 9.1% of ticks at this size (closed form 10.14%; 15.6% observed at 1,024 cells). Not yet measured: cone-mode audits. (Corrected in v0.7: v0.6 said under 1% outright.)
5. **Met in box mode (exact repair at 0.04% to 14% of a full replay); not built for cone-mode claims.** A bad transition planted so that it slips past audits is later caught by a historical challenge inside the challenge window, and the chain rolls back to the last correct block and recomputes; in cone mode, only claims that depended on the bad one are invalidated.
6. **Met in simulation.** The intermittent cheater gains no advantage from guessing: its detection rate per cheating tick matches 1 − (1 − P_spot)(1 − d(1 − h)) within statistical error.
7. **Partly met in the economic simulator** (planted bad inputs: a worker that trusts a single source and skips input checks is slashed at every planted one, and skipping stops paying once the bond exceeds the work saved divided by the planting rate, 23 ticks of honest work at one in 32; a worker that compares two sources is not caught this way, pull request 39). (Dated steps: appendix, "History of Phase 3 exit tests".)
8. **New in v0.8; a first step taken, not met.** Source, worker and adjudicator ran as three operating-system processes exchanging bytes over sockets on one machine (pull request 41, whose code reached main inside pull request 52: 14 of 14 registered rows, cut and slow connections, a killed worker's claim recovered from its journal, a claim window on the tick clock). The three-process runs are not two machines, and assignment in that run was not stake-weighted. The test: all of the above measured on at least two physically separate machines exchanging real messages, with bonded, stake-weighted assignment of regions and duplicates. Until this passes, Proof of Simulation is a simulated design, and the scorecard says so. (Dated steps: appendix, "History of Phase 3 exit tests".)

### History of the Phase 1 stress-tail tests

**Physics step taken in v1.0 (scientific value):** the registered stress-tail run (pull request 38; 36 billion ticks in two small boxes, finite-box prediction registered first, reviewers' controls added before the result was read). Result mixed: large box 1.14 ± 0.24 of the prediction (seen), box-to-box difference 0.61 ± 0.31 (mismatch), overall "neither seen nor ruled out". **Re-test (v1.0.2; pull request 45):** window fixed at lags 64 to 256, fresh seeds, a third box (L = 192), 67 billion ticks, registration reviewed by Grok and ChatGPT before any data was read. A clean failure: 0.71 ± 0.29 and 0.57 ± 0.38 of the predicted box difference, diagnostics passing. **Measured-input test (pull request 53):** the prediction rebuilt from propagators measured in the simulation, registered and reviewed before they were looked at: 0.64 ± 0.27 and 0.51 ± 0.36, p = 0.003. The statistically resolved shortfall persists after replacing the Boltzmann two-point propagators with measured ones (a **registered failure** of the retained quadratic, Gaussian approximation; it does not say which part fails). **Next:** a registered four-point test that examines whether neglected connected four-point correlations or limits of the quadratic slow-mode projection explain the shortfall; it is not guaranteed to identify the mechanism. It needs a C kernel for the low-wavenumber mode sums and no one's hands.

### History of Phase 3 exit tests

- Test 7. **Since v1.0.1 (pull request 40, merged; 41, in review):** sources of parent data are bonded and sign what they serve, so a served lie is a fraud proof and the liar repays the slashed worker (489 of 489 in the registered run); a planted response with a corrupted signature catches the worker that skips the signature check (3,034 of 3,034). This prices the lie and does not prevent it: a wrong region still becomes final at rate 1 − p when the worker skips the Merkle check.
- Test 7. **Since v1.0.2 (pull request 50, in review):** a worker that replays "still empty" instead of computing beat uniform audits in a sparse region (+349 credits per region and tick at a bond of 20,000; 70% of its wrong regions final); with half of the spot-audit budget spent on active cells it is caught 9,600 times of 9,600 with one particle and 16,486 of 16,800 with four. The split audit is the reference audit from here on. Region-level forced errors for auditors are not built. Reworded in v0.8: auditors and workers who miss forced errors or planted bad inputs lose **bond** (credit in the single-operator phase), and the measured catch rate is reported.
- Test 8. **Since v1.0.2 (pull requests 52 and 51, in review):** the same three processes with tagged frames, job tickets, crash-safe one-time keys, a court clock and paged claim recovery (600 of 600 attacked ticks unharmed; 150 undelivered claims recovered and paid once), and the first account of every role's cost: 8,517 credits per region against 7,500 minted, closing at 9,045 once auditors are paid; and, at the experiment's assumed prices and 256-cell regions, an honest-worker break-even crash rate of about 1.35% and a verified region at 16.6 times a bare recomputation. The deterring bond is (1 − p)(G + f)/(pq) when a valid claim is delivered in time with probability q. Fee escrow does not lower it (nine rotating identities keep every fee). Pull requests 51 and 52 still carry different rules for a missed commitment (6,000 against 3,200 credits); one must be chosen and tested. All of this is **simulation only**.

