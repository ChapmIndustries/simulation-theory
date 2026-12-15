PROOF OF READING: Named in prior roadmap: Track — 7.0 (Note: I cannot open or write to Google Drive from here, so here is the full answer in chat for Claude to save.)

## DELIVERABLE 1, SCORES

* **Clarity for a newcomer: 3/10.** As a reader with school physics and no coding or project background, I can grasp the basic idea of a grid simulation and spot-checking workers, but dense technical shorthand and abbreviations quickly pile up. Many table cells pack multiple engineering details, code references, and numbers into a single line without plain-English context.
* **Internal consistency: 4/10.** Several sections conflict in how they label readiness and success, such as calling a half-failed hardware test "Done" or giving a 9.0–9.5 score to systems that still lack core parts or real two-machine tests. Below are the contradictions found in the text, with exact quotes from both sides:
1. *2D physics status vs. unresolved stress test:*
* Quote A: `| Sound speed and shear viscosity measurements | Done | Sound speed 0.7078 ± 0.0013 vs. 0.7071 (0.25% spread); viscosity 0.692 ± 0.011 vs. 0.665 (levels near 0.704) | None for exit criteria |`
* Quote B: `| Slow stress-correlation finite-box scaling | Partly | Registered 36B-tick, 67B-tick (PR 45), measured-input (PR 53), and four-point (PR 60) tests ran; box-size discrepancy remains unresolved | Determine mechanism behind finite-box stress-tail shortfall |`


2. *Phase-sensitive quantum walk marked "Done" despite IBM Kingston failure:*
* Quote A: `| Phase-sensitive quantum walk test on hardware | Done | Frozen test (PR 48, merged) ran on hardware: PASSED on IBM Fez and FAILED on IBM Kingston | Analyze Kingston phase-coherence failure |`
* Quote B: `1. **Partly met:** Basic walk hwalk-steps-grow-L-v2 passed 5/5 circuits on IBM Fez and 5/5 on IBM Kingston (t = 3 and at least three of t = 4..7 required), and the frozen phase-sensitive momentum-readout test (PR 48) passed on IBM Fez (ticks 2, 3, 4 required) but failed on IBM Kingston.`


3. *High "Working simulator" score (9.5) vs. unbuilt GPU kernel and unrun 256 × 256 replay:*
* Quote A: `| Working simulator | 9.5 | Needs 256 × 256 replay on Chris's PC and RTX 5070 GPU engine |`
* Quote B: `| RTX 5070 GPU kernel and GPU-vs.-CPU check | Waiting on Chris | Python reference exists; library choice (CuPy, Numba-CUDA, or Taichi) and kernel not yet run on RTX 5070 | Grok library proposal, GPU kernel, and 1,000-tick RTX 5070 match test |`


4. *"Useful proof of work" scored 9.0 despite unfulfilled two-machine requirement:*
* Quote A: `| Useful proof of work | 9.0 | Simulated design only until Phase 3 Exit Test 8 runs on two separate machines with unified settlement |`
* Quote B: `8. **Not met:** Three OS processes ran on one machine (14/14 rows in PR 41/52; 600/600 attacked ticks; 150 recovered claims; 1.35% honest crash break-even; 16.6x cost ratio), which is not two physically separate machines with bonded, stake-weighted assignment.`




* **Honesty about what is unfinished: 7/10.** The roadmap openly lists what has not started, what failed or had thin margins, and what is waiting on Chris, including a clear Risks section. However, some table rows mark items as "Done" or "Partly" when key pieces—like a second physical machine, GPU code, or explaining a failed test—remain unfinished.
* **Usefulness as a plan for the next month: 6/10.** It gives concrete next steps, time estimates (such as ~10 minutes for a replay, ~80 seconds of quantum time, and ~30 to 90 minutes for a two-machine test), and three milestones. Still, it mixes short tasks with open-ended scientific puzzles and unbuilt specs, making a strict one-month schedule hard to judge from the page alone.

**Overall score: 4.5/10.** The single biggest reason it is not higher is that it is written in insider shorthand—full of unexplained abbreviations, code references, and dense status lines—that I could not hand to a stranger without apology.

---

## DELIVERABLE 2, THE TWENTY WORST SENTENCES OR TABLE CELLS

1. **Original:** `Every exit test a machine can check runs automatically: cheap regression tests (automated checks run on every code change) run in CI (automated test bots checking every update), while long or quantum-hardware tests run once under a registered rule (exact test protocol committed before viewing data) whose stored records CI re-checks.`
**Replacement:** Automated test bots check every code update using quick safety checks. Longer tests and quantum-computer runs follow a rule locked in before looking at the results. The test bots later re-check the saved records from those runs.
2. **Original:** `| Core 2D lattice-gas ledger and replay tool | Done | Cell, Block, Ledger, Merkle state root (cryptographic fingerprint of grid state), seeded Airdrop genesis (initial particle spread), tick(), and replay built | None |`
**Replacement:** This part is done with no remaining work. The code builds grid cells, blocks, a ledger, and a replay tool. It also includes a starting particle layout and a cryptographic fingerprint of the grid state called a Merkle state root.
3. **Original:** `| Cross-machine and cross-language determinism | Waiting on Chris | 1,000 blocks at 32 × 32 matched across Python 3.11–3.13, C, JS, Go; four 5,136-block forced chains matched across Python, C, Go (PR 46 via PR 55) | 1,000-tick replay at 256 × 256 on Chris's PC (~10 minutes) |`
**Replacement:** This step is waiting on Chris to run a 1,000-step replay on a 256 × 256 grid on his PC, which takes about 10 minutes. Earlier tests on a smaller 32 × 32 grid matched across 1,000 blocks in Python 3.11–3.13, C, JS, and Go. Four forced chains of 5,136 blocks also matched across Python, C, and Go in PR 46 via PR 55.
4. **Original:** `| Tamper-rejecting validators and validation suite | Partly | Python, C, Go validators reject bad blocks in CI; PR 64 (merged) holds 510 tampered chains and 64 broken validators (62 caught, 2 unreachable); PR 65 (open) grows that to 81 (77 caught, 4 listed as unreachable or equivalent) and adds a checkpoint fault matrix (7 of 9 caught, 2 redundant) | Merge PR 65 and add matching verify tool to browser JS ledger |`
**Replacement:** This part is partly done, and the team still needs to merge PR 65 and add a matching check tool to the browser JS ledger. Automated checks in Python, C, and Go already reject bad blocks. Merged work in PR 64 tested 510 tampered chains and 64 broken checkers, catching 62 with 2 unreachable. Open work in PR 65 expands that to 81 broken checkers (77 caught, 4 listed as unreachable or equivalent) and adds a 9-case checkpoint fault check (7 caught, 2 redundant).
5. **Original:** `| Sound speed and shear viscosity measurements | Done | Sound speed 0.7078 ± 0.0013 vs. 0.7071 (0.25% spread); viscosity 0.692 ± 0.011 vs. 0.665 (levels near 0.704) | None for exit criteria |`
**Replacement:** The required speed and thickness measurements are done, with nothing left for exit rules. Measured sound speed is 0.7078 ± 0.0013 versus the 0.7071 target, within a 0.25% spread. Measured shear viscosity (internal fluid friction) is 0.692 ± 0.011 versus 0.665, and levels off near 0.704.
6. **Original:** `| Slow stress-correlation finite-box scaling | Partly | Registered 36B-tick, 67B-tick (PR 45), measured-input (PR 53), and four-point (PR 60) tests ran; box-size discrepancy remains unresolved | Determine mechanism behind finite-box stress-tail shortfall |`
**Replacement:** This item is partly done, and the team still needs to find why slow stress memory drops short in finite boxes. Four registered tests already ran: 36B-tick and 67B-tick runs in PR 45, a measured-input test in PR 53, and a four-point test in PR 60. The mismatch across box sizes is still not explained.
7. **Original:** `2. **Met (Test 1b):** Obstacle and ruleset-3 driven runs preserve exact particle count and gas momentum + obstacle impulse - force impulse in every block in CI (tests/test_ledger.py: a 300-tick obstacle run; tests/test_forced_ledger.py: 25 tests of driven flow).`
**Replacement:** Exit Test 1b is met in automated checks. In `tests/test_ledger.py` (a 300-step obstacle run) and `tests/test_forced_ledger.py` (25 forced-flow tests), every block keeps the exact particle count. Each block also keeps gas momentum plus wall push minus applied force balanced.
8. **Original:** `7. **Met (Test 6):** Every physics claim beyond tests 3 and 4 was pre-registered before viewing data, with all failures published as registered failures (0.71 ± 0.29 and 0.57 ± 0.38 in PR 45; 0.64 ± 0.27 and 0.51 ± 0.36, p = 0.003 in PR 53; unresolved four-point test in PR 60).`
**Replacement:** Exit Test 6 is met because physics claims beyond tests 3 and 4 were locked in before looking at the data, and all failures were published. Those published results include 0.71 ± 0.29 and 0.57 ± 0.38 in PR 45. They also include 0.64 ± 0.27 and 0.51 ± 0.36 (p = 0.003) in PR 53, plus an unresolved four-point test in PR 60.
9. **Original:** `| 2D lazy light-cone engine and checkpoints | Done | NumPy cone engine with checkpoints built; cone equals full box bit-for-bit in 2D in CI; crossover at 0.4–0.8 box width | None in 2D |`
**Replacement:** The 2D lazy light-cone engine and save points are done with no 2D work left. Built with NumPy, it matches the full 2D grid bit-for-bit in automated tests. It becomes faster than computing the whole grid when the cone width reaches 0.4 to 0.8 of the box width.
10. **Original:** `| Moving-observer theorem and skin eviction | Done | Proved and confirmed in CI: observer cost equals one final cone; skin eviction (keeping outer two cone shells) passed 40/40 runs (T^1.89 bytes) | None in 2D |`
**Replacement:** The moving-observer rule and outer-shell saving are done for 2D with no remaining 2D work. Automated tests confirm that a moving observer's total work equals one final light cone. Keeping only the outer two boundary shells (skin eviction) passed 40 out of 40 runs and used T^1.89 bytes of data.
11. **Original:** `| RTX 5070 GPU kernel and GPU-vs.-CPU check | Waiting on Chris | Python reference exists; library choice (CuPy, Numba-CUDA, or Taichi) and kernel not yet run on RTX 5070 | Grok library proposal, GPU kernel, and 1,000-tick RTX 5070 match test |`
**Replacement:** The graphics-card program is waiting on Chris's RTX 5070 computer. The Python reference version already exists. What remains is Grok proposing a GPU library (CuPy, Numba-CUDA, or Taichi), writing the GPU code, and checking a 1,000-step match against the CPU.
12. **Original:** `| 3D fluid tracks (FCHC and fixed-point LBM) | Not started | Track 1 (integer FCHC, a 24-direction 3D lattice gas) and Track 2 (D3Q19/D3Q27 lattice Boltzmann) specified | PROPOSAL_3DRule from ChatGPT and Grok, implementation, and 3D physics tests |`
**Replacement:** The two 3D fluid options have not started yet. Track 1 uses whole numbers on a 24-direction 3D grid (FCHC), and Track 2 uses a 3D fluid-grid method called D3Q19/D3Q27 lattice Boltzmann. The team still needs `PROPOSAL_3DRule` from ChatGPT and Grok, the code itself, and 3D physics tests.
13. **Original:** `4. **Not met:** Published RTX 5070 benchmark (03_Simulation_Runs) reports cell updates/sec, ticks/sec at 256^3, and hashing cost against measured memory bandwidth, targeting at least 30% of bandwidth (~1 billion cell updates/sec; Grok expects 400–800 million initially; not started on GPU).`
**Replacement:** Exit Test 4 is not met because the RTX 5070 graphics-card benchmark (`03_Simulation_Runs`) has not run yet. It will measure grid updates per second, steps per second on a 256^3 grid, and hashing time relative to memory speed. The target is at least 30% of memory bandwidth (about 1 billion grid updates per second), though Grok expects 400 to 800 million at first.
14. **Original:** `3. **Met in simulation only:** Merkle bisection finds a single corrupted cell on every duplicated region; with d = 10% and h = 0, an every-tick sneaky cheater is caught within 44 ticks in at least 99% of trials, and general detection matches 1 - (1 - P_spot)(1 - d(1 - h)) (including h = 50% and 100% cartel fractions; 9.1% single-cell catch/tick observed at 40,000 cells vs. 10.14% closed form, 15.6% at 1,024 cells).`
**Replacement:** Exit Test 3 is met only in simulation, not across separate machines. Tree-based checking (Merkle bisection) finds one bad cell in every duplicated region. When 10% of regions are duplicated (d = 10%) and zero workers collude (h = 0), a worker cheating every step is caught within 44 steps in at least 99% of trials. Overall catch rates match the formula 1 - (1 - P_spot)(1 - d(1 - h)), including when 50% or 100% of workers collude, with 9.1% single-cell catch per step seen at 40,000 cells (versus 10.14% from the formula) and 15.6% at 1,024 cells.
15. **Original:** `7. **Partly met:** Workers skipping signature or single-source checks lose bond (489/489 fraud repayments; 3,034/3,034 signature catches; 9,600/9,600 and 16,486/16,800 split-audit catches; 23-tick break-even at 1/32 planting rate), and missed-commitment charge is decided at 3,200 credits, but two-source check skipping is uncaught and region-level forced errors for auditors are not built.`
**Replacement:** Exit Test 7 is only partly met. Workers who skip signature or single-source checks lose their deposit, with 489 of 489 fraud repayments, 3,034 of 3,034 signature catches, and 9,600 of 9,600 plus 16,486 of 16,800 split-audit catches (breaking even in 23 steps at a 1/32 planting rate). The missed-commitment penalty is set at 3,200 credits, but skipping two-source checks is not caught yet and forced errors for auditors are not built.
16. **Original:** `| 1D integer Yee wave prototype | Partly | 1D fixed-point Yee (integer-scaled electromagnetic grid) tested; rounding bias found and fixed | Extend to full 2D Track A specification |`
**Replacement:** The 1D whole-number wave test (1D fixed-point Yee) is partly done, and the next step is expanding it into the full 2D Track A design. Early testing found a rounding bias on the electromagnetic grid, and the team fixed it.
17. **Original:** `| CONTRACT_Electromagnetism (Tracks A and B) | Not started | Track A (2D TE Yee, 64-bit fixed point, 128-bit intermediates, Courant number 1/2 or 1/4) and Track B (exact shift-and-scatter) specified | Write contract specs (ChatGPT), implement both tracks, run 2-week Track A time-box |`
**Replacement:** Work on `CONTRACT_Electromagnetism` (Tracks A and B) has not started. Track A is a 2D electromagnetic grid using 64-bit fixed numbers, 128-bit middle calculations, and a step-size ratio (Courant number) of 1/2 or 1/4, while Track B uses exact shift-and-scatter steps. ChatGPT still needs to write the rules, followed by coding both tracks and running a two-week Track A test window.
18. **Original:** `3. **Not met:** Track A stop/go test on 64 × 64 and 256 × 256 periodic grids (>= 8 seeds, 100,000 ticks) keeps discrete Yee energy within 1% per window and upper 95% confidence bound of absolute slope below 0.1% per 10,000 ticks without overflow within a two-week time-box; Track B keeps sum of squares identical every tick (not started).`
**Replacement:** Exit Test 3 has not started. For Track A, a two-week test on 64 × 64 and 256 × 256 looping grids (at least 8 starting seeds, 100,000 steps) must keep wave energy within 1% per window and stay below a 0.1% drift slope per 10,000 steps without number overflow. For Track B, a squared-value sum must stay identical on every step.
19. **Original:** `| Schwinger model (schwinger-n4-v1) on hardware | Waiting on Chris | Reviewed in 4 rounds (8.5, 9.2, 9.5, 9.6), frozen in PR 49 (4 sites, ticks 2..7, 16,384 shots, 17 integer tests); noise dry runs passed 17/17 with thin margins | Chris's approval for one ~80-second IBM Quantum job from his PC |`
**Replacement:** The `schwinger-n4-v1` quantum test is waiting on Chris's approval to run one ~80-second job on an IBM quantum computer from his PC. It was reviewed four times (scoring 8.5, 9.2, 9.5, and 9.6) and locked in PR 49 across 4 sites, steps 2 to 7, 16,384 shots, and 17 integer checks. Simulated noise runs passed 17 out of 17 checks, but only by a narrow margin.
20. **Original:** `| Browser explorer (viewer/explorer.html) | Partly | Single-file explorer built with 6 lessons matching reference hashes in CI, plus 7th driven-flow lesson merged (PR 46 via PR 55) | Add tracer-particle following, rule-set comparison, observer flight, and Grok's PR 46 notes |`
**Replacement:** The browser explorer (`viewer/explorer.html`) is partly done. A single-file version exists with six lessons matching reference fingerprints in automated checks plus a seventh lesson on driven flow from PR 46 via PR 55. What is left is adding particle tracking, rule comparisons, moving-observer flight, and Grok's notes from PR 46.

---

## DELIVERABLE 3, A ONE-PAGE VERSION

### The roadmap in one page

This project explores a simulated world on a grid where each cell acts like a ledger account and local rules drive the physics, with checks so others can verify the steps.

**What is finished:**
The initial design documents, core rules, and early research are complete and signed off. The basic 2D gas simulation, replay tool, and obstacle-flow view work, and measured sound speed and fluid thickness match expectations. In two dimensions, computing only a past "light cone" of cells and keeping only outer boundary layers works in tests. Basic 1D quantum-walk tests passed on two IBM quantum chips, and a browser explorer has seven lessons built.

**What is half finished:**
Cross-computer matching works on smaller grids and several languages, but a larger 256 × 256 replay on Chris's PC is still pending. Fraud-checking and penalty rules work in single-computer simulations, but have not been tested across two separate machines. A 1D wave test is partly done, the browser explorer needs more features, and one 2D fluid-memory puzzle remains unresolved.

**What has not started:**
3D fluid rules, graphics-card speed and memory tests, and most light and gravity features have not started. Plain-language guides, a timed newcomer test from the README, and an optional research paper are also unstarted.

**What failed:**
A harder quantum-walk test passed on one IBM chip (IBM Fez) but failed on another (IBM Kingston). Several pre-registered tests of slow fluid memory across box sizes also came up short or remained inconclusive.

**The three next things:**

1. Run the 256 × 256 replay on Chris's PC and finish merging pending tamper-check updates.
2. Run the cheat-checking system across two separate machines using the updated settlement and penalty rules.
3. Run the planned four-site quantum test on IBM hardware and figure out why the second quantum-walk chip failed.
