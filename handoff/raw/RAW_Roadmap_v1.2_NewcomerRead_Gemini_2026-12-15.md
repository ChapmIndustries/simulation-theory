I cannot open or write to Google Drive from here, so here is my full answer in this chat for Claude to save to Drive.

## PROOF OF READING

* **Last sentence of Part 1's section called What only Chris can do:** "The project must never purchase a paid IBM plan without Chris's explicit approval."
* **Last bullet of the block called Changes after the v1.1.1 baseline:** "Reviews of v1.1.1 on 2026-12-14: Grok 7.0 as a builder, Gemini 5.5 as a first-time reader (7.0 for the opening pages alone). The roadmap row of the scorecard is 6.0 until a fresh first-time reading of v1.2."
* **Very last line of the whole document:** "Should the test distinguish demonstration completion time from total participant time?"

---

## DELIVERABLE 1, SCORES

### Clarity for a newcomer: 5.5 / 10

Part 1 is noticeably easier to scan than a raw engineering dump, yet it still drops unexplained technical terms into plain-language sections and leaves key mechanics vague. A reader with school physics and no coding background gets the broad idea of a 2D grid gas, a ledger, and some quantum tests, but hits friction on terms like "light cones," "state fingerprint," "charged matter," and "Schwinger model," as well as cryptic status notes like "Repair works for whole boxes, but not for light cones." For example, Part 1 states: "We can also calculate just the part of the world that could affect an observer" and "The browser checker must also handle all 510 altered histories in the same way as the existing checkers." Without knowing what a "510 altered histories" suite is or how a "state fingerprint" works in practice, Part 1 feels like a summary written by insiders who tried to simplify their own jargon rather than a true newcomer guide.

### Internal consistency: 4.5 / 10

The document is candid about ambiguities, yet it contains real contradictions and mismatches between Part 1 and Part 2 as well as within the text itself. Here are the places where statements disagree or contradict each other:

1. **Part 1 vs. Part 2 on whether the repaired selection rule is tested and ready:**
* Part 1 says: "A repaired rule now exists as a tested program: the measurements are locked in first, and a public random number that nobody controls then makes the choice."
* Part 2 says: "This is code, not yet contract text: CONTRACT_QuantumBlock v0.2 is still to be written and reviewed, including how the commit time is proven." (And in `Selection that cannot be steered`, it notes a measured shift in attacker chance from 0.2217 to 0.2310 rather than eliminating steering.)


2. **Part 1 vs. Part 2 on the shared payment / settlement module ("five faults" vs. "5 of 24 seeded faults"):**
* Part 1 says: "A shared system for handling deposits, rewards and penalties has been drafted. An automated review found five faults in it, so it was taken back out of the main programs. A repaired draft fixes all five, but its own tests are still too thin to trust, and the running simulation does not use it yet."
* Part 2 says: "The automated review of pull request 67 found five faults in the round 3 `pos_contract` module (four serious, one moderate). All five were reproduced, and the module and its tests were removed from `src/` and `tests/`. Grok's round 5 module passes the five reproducing cases and the 40-seed stream test, but 10 of the 24 seeded faults are not caught by the tests it names..." And later under Phase 3 `Signed sources, settlement and missed-commitment rule`, Part 2 says: "Address the 5 of 24 seeded faults not caught by its tests."


3. **Part 1 vs. Part 2 on the quantum block's selection rule and independent checker as a prerequisite:**
* Part 1's `Milestone 3` paragraph says: "The quantum block now has an independent checker in a second programming language and a repaired selection rule in code. Writing that rule into the reviewed contract is the remaining prerequisite for a separate experiment that advances the ledger using quantum measurements."
* Part 2's `Separate immediate quantum-block work` says: "The inherited one-page summary also identifies the quantum-block selection-rule repair and independent verifier as immediate priorities. These belong to Registration A preparation under Phase 5. Registration A must remain unfrozen until its specified prerequisites are satisfied. The formal Milestone 3 above concerns `schwinger-n4-v1` and the Kingston phase-walk diagnosis."


4. **Part 1 vs. Part 2 on Phase 2's "moving observer" / light-cone status:**
* Part 1 (`The roadmap in one page`) says: "We can also calculate just the part of the world that could affect an observer." And `Phase 2` says: "This works for a flat world, including when the observer moves. We still need graphics-card programs, three-dimensional physics and stronger records of each calculated region."
* Part 2 (`Committed per-layer cone claims and observer accounts`) lists `Committed per-layer cone claims and observer accounts` as `Status: Not started` with remaining work: "Implement per-layer cone claims. Implement keypair observer accounts. Build the observer flight demonstration."


5. **Part 1 vs. Part 2 on whether the 1D wave rounding problem is "fixed" vs. "Not started":**
* Part 1 (`Phase 4`) says: "Test a simple wave travelling along a line. | Early tests found a rounding problem that has been fixed."
* Part 2 (`Phase 4` purpose and `1D integer Yee wave prototype`) says: "Only small 1D integer wave experiments have been tried. None of the phase's exit tests has begun." And under `1D integer Yee wave prototype`: "A 1D fixed-point Yee electromagnetic grid was tested. A rounding bias was identified and fixed. Remaining work: Extend the prototype to the full 2D Track A specification." Meanwhile, the `Phase 4` table in Part 1 still lists `Build and compare models of light` as not implemented, while `Test a simple wave travelling along a line` is marked fixed.


6. **Within Part 2: `Exit Test 5` vs. `Exit Test 7` storage scaling exponent (`T^1.89` vs. `T^2`):**
* Part 2 (`Phase 2` `Exit Test 7`) says: "Keeping only the outer two shells of an observer's past cone must cause zero recomputation and storage scaling of `T^2`."
* Right below that in the same `Exit Test 7`, it says: "Measured byte exponent: 1.89." (And earlier in `Moving-observer theorem and skin eviction`, it says "Measured storage scaling: `T^1.89` bytes.")


7. **Within Part 2: `Phase 1` `Exit Test 5` (`Met`) vs. `Tamper-rejecting validators and validation suite` (`Partly`) and `Milestone 1`:**
* Part 2 (`Phase 1` `Exit Test 5`) says: "Exit Test 5: Met ... The separate browser ledger verification tool remains outstanding."
* Part 2 (`Milestone 1`) says: "Add a verification tool to the browser JS ledger. It must handle all 510 tampered chains in the same way as the Python, C and Go validators." (Marking a test "Met" while a required verification tool is still outstanding creates tension with the "Partly met" status used elsewhere.)


8. **Within Part 2: `Phase 1` `Exit Test 6` (`Met`) vs. `Slow stress-correlation finite-box scaling` (`Partly`) and `Ran: failed` / `Ran: inconclusive`:**
* Part 2 (`Phase 1` `Exit Test 6`) says: "Exit Test 6: Met ... Registered failures must be published as failures. Published evidence includes: PR 45 ... PR 53 ... PR 60 ... This exit test measures scientific procedure and disclosure."
* Yet `Phase 1` `Purpose and present position` says: "The slow stress-correlation investigation is unresolved." And `Milestone 1` / `Next three research questions` treat the stress-correlation shortfall as an open failure/question, while `Exit Test 6` is labeled `Met` because the failure was published.


9. **Within Part 2: Roadmap score in `Changes after the v1.1.1 baseline` (`6.0`) vs. `Scores` table (`6.5`) and `Roadmap score provenance` (`6.5`, "No new review rating is asserted by v1.2"):**
* Part 2 (`Changes after the v1.1.1 baseline`) says: "The roadmap row of the scorecard is 6.0 until a fresh first-time reading of v1.2."
* Part 2 (`Scores` and `Roadmap score provenance`) says: "Roadmap | 6.5" and "The reconciled roadmap score is 6.5, between the technical and newcomer ratings. ... No new review rating is asserted by v1.2."


10. **Within Part 2: White paper version mismatch (`SPEC_WhitePaper_v1.0.4` vs. `v1.0.5`) and timestamp mismatch (`2026-12-14 2 PM ET` vs. `2026-12-14 9 PM ET` vs. `2026-12-15 2 AM ET`):**
* Part 2 (`Document identity and history`) says: "Companion document: `SPEC_WhitePaper_v1.0.4`." and "Repository-state baseline inherited from v1.1.1: 2026-12-14 2 PM ET."
* Part 2 (`White paper score provenance` and `Questions for Claude`) says: "Grok scored v1.0.5 as a whole at 8.0 on 2026-12-14." and "The document identifies its repository-state baseline as 2026-12-14 2 PM ET, but includes updates and ratings labelled 2026-12-14 9 PM ET."


11. **Within Part 2: GPU dependency on Phase 1 vs. Phase 2 / Phase 4 / Phase 5:**
* Part 2 (`Dependencies`) says: "Phase 2 | Phase 1 Python reference for bit-for-bit GPU checks." and "Phase 5 | Phase 1 ledger core only."
* Part 2 (`Risks` - `GPU throughput shortfall (Phase 2)`) says: "A shortfall would require re-estimating Phases 4 and 5."


12. **Within Part 2: Newcomer test timing target (`< 15 minutes`) vs. recruitment task (`approximately 15 to 30 minutes per tester`):**
* Part 2 (`Phase 6` `Exit Test 1`) says: "A person or fresh agent who has never seen the repository must run the Phase 1 demonstration from the README in under 15 minutes."
* Part 2 (`What only Chris can do: execution instructions` item 5) says: "Estimated time: Approximately 15 to 30 minutes per tester."



### Honesty about what is unfinished or failed: 8.0 / 10

This is one of the strongest parts of the document. It explicitly lists failures rather than hiding them, separates what works in simulation from what has run on two separate machines or real quantum hardware, and calls out steering attacks, unintegrated payment code, and GPU speed risks. For example, Part 1 states: "A harder quantum experiment passed on IBM Fez but failed on IBM Kingston." And Part 2 states: "The earlier local multi-process results are supporting evidence, not a substitute for this milestone." It drops slightly from a 9 or 10 only because some statuses ("Exit Test 5: Met" despite a missing browser checker; "a repaired rule now exists as a tested program" in Part 1 when Part 2 notes contract v0.2 is unwritten and attacker chance shifted from 0.2217 to 0.2310) sound slightly rosier than the underlying caveats.

### Usefulness as a plan for the next month: 6.5 / 10

For a builder or for Chris, the roadmap gives concrete milestones, estimated durations, and clear dependencies on Chris's PC, cloud container, RTX 5070, and free IBM Quantum quota. However, it reads more like a status audit and checklist than a sequenced monthly schedule with dates or effort estimates for the non-Chris coding tasks. For example, Part 1 lists: "1. Run the larger replay on his computer and return the results. Allow about 10 minutes." And Part 2 specifies: "About 450 of the month's 600 free seconds remained on 2026-12-14." That gives actionable hooks for the next month, but many prerequisite engineering tasks (writing `CONTRACT_QuantumBlock v0.2`, integrating the settlement module, building the GPU kernel) have no dates or estimates attached.

### The WHOLE document: 5.5 / 10

Even with Part 2 included, the document is an uneven hybrid: Part 1 is too thin and jargon-sprinkled to stand alone as a clear newcomer guide, while Part 2 is a dense technical ledger full of pull-request numbers, formulas, and internal questions that overwhelm a non-programmer. The earlier version scored 5.5 for the whole document, and v1.2 does not clearly surpass that bar for a reader like me because separating the text into two parts still leaves Part 1 under-explained and Part 2 opaque, while introducing contradictions between the two halves. For instance, Part 1 says "The browser checker must also handle all 510 altered histories in the same way as the existing checkers," while Part 2 buries the detail that PR 64 and PR 65 deal with tampered chains and broken validators across Python, C, Go, and JS.

### PART 1 ALONE read as if Part 2 did not exist: 5.5 / 10

Read on its own without Part 2, Part 1 is polite, structured, and honest about gaps, scoring roughly on par with the 7.0 opening-pages mark of the earlier version only in tone—not enough to earn a higher score overall because it leaves too many crucial terms and claims unexplained. A newcomer reading Part 1 alone sees "A quantum block can use artificial measurement data to choose what happens next in a small region" and "It must pass all 17 checks while discarding no more than 50% of measurements, or publish a verified failure" without any explanation of what a "quantum block," "17 checks," or "discarding ... measurements" means. Because Part 1 omits the glossary definitions for several terms it uses and leaves key trade-offs unexplained, it does not feel meaningfully clearer for a newcomer than the earlier opening pages.

---

## DELIVERABLE 2

### Terms or phrases in PART 1 not fully understood or poorly explained in the glossary

| Term or phrase | Sentence it appears in | What you think it means | How sure you are |
| --- | --- | --- | --- |
| ledger | "Each cell follows local rules of physics, and a ledger records the changes so that others can check them." | A tamper-evident log or record book of states and changes that others can verify. | High |
| replay | "The basic physics works, but the larger replay and the fluid-memory investigation remain unfinished." | Re-running a recorded history from the start to see if it produces the same result. | High |
| fluid memory | "The basic physics works, but the larger replay and the fluid-memory investigation remain unfinished." | Whether fluid motion keeps a lasting trace of earlier movement or forces over time. | Medium |
| past light cone / part of the world that could affect an observer | "We can also calculate just the part of the world that could affect an observer." | The earlier grid cells and events close enough in time/space to reach an observer at a given point. | Medium |
| quantum experiment / IBM Fez / IBM Kingston | "A basic quantum experiment passed on both IBM Fez and IBM Kingston." | Running quantum test circuits on two named IBM quantum computers. | Medium |
| browser explorer | "Our browser explorer has seven lessons that demonstrate parts of the project." | An interactive web page in a browser that lets users explore lessons and demos. | High |
| single machine / separate physical machines | "Our system for detecting cheating computers works on a single machine." | Running programs on one computer versus across distinct physical computers. | High |
| deposits, rewards and penalties | "A shared system for handling deposits, rewards and penalties has been drafted." | Putting up credits as collateral, earning rewards for valid work, and losing credits for bad work or missed promises. | Medium |
| quantum block | "A quantum block can use artificial measurement data to choose what happens next in a small region." | A ledger block where quantum measurement outcomes help decide the next state of part of the grid. | Low |
| artificial measurement data | "A quantum block can use artificial measurement data to choose what happens next in a small region." | Fake or simulated quantum measurement numbers rather than live results from a quantum machine. | High |
| public random number that nobody controls | "Under the first selection rule, the person supplying those measurements could influence the choice unfairly." | A publicly visible random value generated so no single party can rig the outcome. | Medium |
| graphics card / RTX 5070 | "We have not built the three-dimensional fluid simulation or tested our simulation on a graphics card." | Specialized computer hardware (specifically an RTX 5070) that runs many math operations in parallel. | High |
| light and gravity | "Most work on light and gravity remains ahead of us." | Simulated models of electromagnetic waves/light and a simplified gravity model in the grid world. | Medium |
| conservation of particles and momentum | "Check conservation of particles and momentum." | Keeping total particle count and total directional momentum unchanged across valid steps/collisions. | High |
| state fingerprint | "Every state fingerprint must match." | A compact summary code/hash computed from a grid state to check whether two states are identical. | Medium |
| 510 altered histories | "The browser checker must also handle all 510 altered histories in the same way as the existing checkers." | A test set of 510 modified/tampered histories used to verify that checkers reject bad records consistently. | Medium |
| missed commitment / 3,200 credits | "They must use the shared payment system and charge 3,200 credits for a missed commitment." | Failing to deliver promised work on time/as agreed, resulting in a 3,200-credit penalty. | Medium |
| Schwinger experiment | "Run the approved Schwinger experiment on IBM hardware and publish its measurements, machine settings and ledger records." | A quantum hardware test of a simplified model of charged particles interacting with an electric field. | Low |
| 17 checks / discarding no more than 50% of measurements | "It must pass all 17 checks while discarding no more than 50% of measurements, or publish a verified failure." | Passing 17 specific test conditions while throwing away at most half of the measured shots/data. | Low |
| quantum interference | "Test quantum interference more directly." | Quantum states overlapping so outcomes reinforce or cancel each other out, affecting measurement probabilities. | Medium |

### Twenty worst offenders in Part 2

1. `PR 46 via PR 55` / `PR 64` / `PR 65` / `PR 44` / `PR 40` / `PR 52` / `PR 41` / `PR 51` / `PR 48` / `PR 49` / `PR 60` / `PR 53` / `PR 45` / `PR 50` (raw pull-request numbers with no explanation of what a pull request is or what each number represents)
2. `handoff/settlement_court/` and `src/` and `tests/` and `impl/go/qblock/main.go` and `src/simtheory/quantum/qblock_select2.py` and `experiments/qblock_steering_v2.py` and `src/simtheory/quantum/qblock_audit.py` and `experiments/qblock_freeze_circuits.py` and `tests/test_qblock_frozen_physics.py` (raw repository paths, file names, and code languages like Go and Python with zero context)
3. `40-seed stream test` and `10 of the 24 seeded faults` (unexplained testing jargon)
4. `CONTRACT_QuantumBlock v0.2`, `SPEC_CoreLedger v0.3`, `CONTRACT_LatticeGas_v0.1`, `RESEARCH_PriorWork_v0.1`, `PROPOSAL_3DRule`, `CONTRACT_Electromagnetism`, `CONTRACT_Gravity`, `RESEARCH_QuantumTools_v0.1`, `CONTRACT_QuantumWalk_v0.1`, `CONTRACT_Schwinger_v0.1` (internal document codes and version numbers)
5. `seven OpenQASM 3 files of Registration A` and `simulated ... to within 2 parts in 1,000,000` (unexplained quantum circuit format and precision threshold)
6. `Seeded airdrop genesis` and `Keyless cell accounts` and `Off-chain ledger` (cryptocurrency/blockchain-style jargon with no explanation in the text or glossary)
7. `Merkle state root` and `Merkle bisection` and `Per-layer cone Merkle roots` and `tie-hash cost` / `All-hash cost` (cryptographic tree and hashing terms dropped in without explanation)
8. `36B-tick and 67B-tick tests` and `Four 5,136-block forced chains` and `ruleset-3 driven runs` and `25 tests of driven flow` (cryptic simulation shorthand and unexplained ruleset names)
9. `0.7078 ± 0.0013` vs. `0.7071`, or `1 / sqrt(2)` and `0.25% direction spread` and `0.692 ± 0.011` vs. `0.665` (dense measurement statistics without plain explanation of what is being measured or why the numbers matter)
10. `PR 45: 0.71 ± 0.29 and 0.57 ± 0.38`, `PR 53: 0.64 ± 0.27 and 0.51 ± 0.36; p = 0.003`, `PR 60: Unresolved four-point test` (raw numbers and `p = 0.003` with no explanation of what the numbers measure or what `p = 0.003` means)
11. `NumPy cone engine` and `Skin eviction` and `Measured storage scaling: T^1.89 bytes` and `cone-mode layer stride s` (library name, internal algorithm jargon, and math notation without plain explanation)
12. `CuPy, Numba-CUDA and Taichi` and `256^3 STREAM-relative benchmark` (GPU libraries and a memory-bandwidth benchmark name left unexplained)
13. `integer FCHC, a 24-direction 3D lattice gas` and `D3Q19/D3Q27 lattice Boltzmann` (obscure 3D simulation acronyms and models)
14. `1 - (1 - f)^k` and `1 - (1 - P_spot)(1 - d(1 - h))` and `cartel fractions h = 50% and 100%` and `6k/n` and `1/32 planting rate` (unexplained mathematical formulas and undefined variables like `f`, `k`, `P_spot`, `d`, `h`, `n`)
15. `2D TE Yee`, `64-bit fixed-point representation`, `128-bit intermediate calculations`, `Courant number 1/2 or 1/4`, and `Exact shift-and-scatter` (specialized electromagnetism and numerical computing jargon)
16. `Upper 95% confidence bound of absolute slope` and `Gauss's-law residual: div E - charge` and `Magnetic divergence residual: div B` and `TVD` (statistical and physics notation left unglossed)
17. `hwalk-steps-grow-L-v2`, `t = 3..7`, `Shots: 8,192`, `t = 5 bound comparison is -0.011 vs. -0.089` (experiment IDs, shot counts, and raw comparison numbers)
18. `schwinger-n4-v1`, `Charge-zero postselection`, `Density: Within 1/20`, `Model comparison: Closer to the model than to the field-free model`, `TVD: Below 1/10` (specialized quantum physics test criteria)
19. `three P1 and four P2 findings` and `six neutral states` and `golden file contains six synthetic blocks and no hardware receipt` (internal severity codes and testing terms)
20. `14/14 rows in PR 41/52`, `600/600 attacked ticks`, `150 recovered claims`, `1.35% honest crash break-even`, `16.6x cost ratio` (a wall of raw metrics with no plain summary of what succeeded or failed)

---

## DELIVERABLE 3

1. **Why are you building a simulated grid world instead of studying the real universe directly?**
* **Answered?** Yes.
* **Quote:** "We want to discover how much physics we can reproduce this way, without pretending that our model explains the real universe."


2. **What does the ledger actually record?**
* **Answered?** Yes.
* **Quote:** "Each cell follows local rules of physics, and a ledger records the changes so that others can check them."


3. **Does the 2D gas simulation behave like a real gas in basic tests?**
* **Answered?** Yes.
* **Quote:** "The basic gas simulation works in two dimensions. It reproduces expected sound speeds and fluid viscosity. It shows how gas flows around an obstacle."


4. **Why hasn't the larger 2D replay been finished yet?**
* **Answered?** Yes.
* **Quote:** "Larger simulations still need testing on Chris's computer."


5. **Why was the first version of the shared payment/penalty system removed?**
* **Answered?** Yes.
* **Quote:** "An automated review found five faults in it, so it was taken back out of the main programs."


6. **Is the repaired payment/penalty system currently running in the simulation?**
* **Answered?** Yes.
* **Quote:** "A repaired draft fixes all five, but its own tests are still too thin to trust, and the running simulation does not use it yet."


7. **How does the repaired quantum selection rule stop someone from unfairly influencing the choice?**
* **Answered?** Yes.
* **Quote:** "A repaired rule now exists as a tested program: the measurements are locked in first, and a public random number that nobody controls then makes the choice."


8. **Has the 3D fluid simulation or graphics-card version started yet?**
* **Answered?** Yes.
* **Quote:** "We have not built the three-dimensional fluid simulation or tested our simulation on a graphics card."


9. **What happened with the harder quantum experiment on IBM Fez and IBM Kingston?**
* **Answered?** Yes.
* **Quote:** "A harder quantum experiment passed on IBM Fez but failed on IBM Kingston."


10. **Why did the fluid-memory experiments fail or come back inconclusive?**
* **Answered?** Yes.
* **Quote:** "We still do not understand why these measurements disagree with theory across different box sizes."


11. **What happens if a phase fails its exit tests?**
* **Answered?** Yes.
* **Quote:** "If a phase fails its exit tests, we stop and reconsider before moving beyond it."


12. **Who has the final say on changing agreed project decisions or spending money?**
* **Answered?** Yes.
* **Quote:** "The team has approved the initial design, but Chris can change those decisions." (And: "The project must never purchase a paid IBM plan without Chris's explicit approval.")


13. **How big is the grid in Milestone 1, and how many steps must be replayed?**
* **Answered?** Yes.
* **Quote:** "Chris's computer and a rented computer must independently replay the same 256 × 256 grid for 1,000 steps."


14. **How large is the penalty for a missed commitment in Milestone 2?**
* **Answered?** Yes.
* **Quote:** "They must use the shared payment system and charge 3,200 credits for a missed commitment."


15. **How much quantum computing time does the Schwinger experiment need?**
* **Answered?** Yes.
* **Quote:** "It needs about 80 seconds of quantum computing time, plus waiting time."


16. **How many newcomers does Chris need to recruit to test the explorer and instructions?**
* **Answered?** Yes.
* **Quote:** "5. Recruit 5 to 10 newcomers to try the explorer and instructions."


17. **What are the exact physics rules for the gas particles and collisions in the 2D grid?**
* **Answered?** NOT ANSWERED.


18. **How much does a single "credit" cost in real money or computing time?**
* **Answered?** NOT ANSWERED.


19. **What were the "five faults" found in the first draft of the shared payment system?**
* **Answered?** NOT ANSWERED.


20. **Why did the harder quantum experiment pass on IBM Fez and fail on IBM Kingston?**
* **Answered?** NOT ANSWERED.



---

## DELIVERABLE 4

Hey,

I just read a project roadmap called "Roadmap v1.2: From idea to a working ledger universe," and I wanted to share what it is actually about without any hype. The project is building a simulated world made of small cells on a grid. Each cell follows local rules of physics, and a ledger records the changes so other people or computers can check them. The stated goal is to see how much physics can be reproduced this way, without claiming the model explains the real universe.

Right now, quite a bit works in smaller or early tests. A basic two-dimensional gas simulation works, reproduces expected sound speeds and fluid viscosity, and shows gas flowing around an obstacle. Different computer programs can reproduce the same small simulated world identically, and the team can calculate just the part of the world that could affect an observer. A basic quantum experiment passed on two IBM quantum machines, IBM Fez and IBM Kingston, and there is a browser explorer with seven lessons demonstrating parts of the project.

Other pieces only work partly or haven't started yet. Larger simulations still need testing on Chris's computer, and cheating-detection checks have only been tested on a single machine rather than separate physical computers. A draft system for deposits, rewards, and penalties had five faults found in an automated review and was pulled out of the main programs; a repaired draft exists, but its tests are still too thin and it isn't connected to the running simulation yet. Similarly, a repaired rule for using measurements plus an uncontrolled public random number to pick the next step in a small region exists in code, but its written rules still need finishing and review before real measurements are used. Three-dimensional fluid simulations, graphics-card testing, most work on light and gravity, plain-language guides, and an optional research paper have not started yet.

There have also been real failures and inconclusive results, which the project treats as part of the published record rather than hiding. A harder quantum experiment passed on IBM Fez but failed on IBM Kingston. Experiments on how long a fluid remembers earlier motion have produced failures or inconclusive results, and nobody yet knows why those measurements disagree with theory across different box sizes. Also, the project has a strict rule that if a phase fails its exit tests, work stops to reconsider before moving past it.

What happens next is spelled out in three milestones and a list of tasks only Chris can do. First, Chris's computer and a rented computer need to independently replay a 256 × 256 grid for 1,000 steps with matching state fingerprints, and a browser checker needs to handle 510 altered histories consistently. Second, separate computers need to share work using real messages, deposits, the shared payment system, and a 3,200-credit penalty for a missed commitment while catching planted signature or corruption faults. Third, an approved Schwinger quantum experiment needs to run on IBM hardware (taking about 80 seconds of quantum time plus wait time) and be published—whether it passes all 17 checks or fails—alongside an explanation of why the harder quantum walk passed on Fez and failed on Kingston. Chris also has to run tests on his computer and his RTX 5070 graphics card when ready, recruit 5 to 10 newcomers to try the explorer and instructions in under 15 minutes, and approve any changes to decisions or paid computing—with a strict rule never to buy a paid IBM plan without his explicit approval.

---

## DELIVERABLE 5

### Ten sentences in Part 1 to rewrite

1. **Original:** "We can also calculate just the part of the world that could affect an observer."
* **Rewrite:** "We can also calculate only the earlier grid cells and events that could reach and affect an observer, instead of updating the whole grid."


2. **Original:** "Our system for detecting cheating computers works on a single machine."
* **Rewrite:** "Our system for spotting dishonest workers works when tested on one computer, but it has not yet been tested across separate physical computers."


3. **Original:** "A shared system for handling deposits, rewards and penalties has been drafted."
* **Rewrite:** "We have drafted a shared accounting system where participants put up credits as a deposit, earn rewards for valid work, and lose credits for cheating or breaking promises."


4. **Original:** "A quantum block can use artificial measurement data to choose what happens next in a small region."
* **Rewrite:** "A special ledger block called a quantum block can use simulated measurement numbers—rather than live quantum results—to help pick the next state of a small part of the grid."


5. **Original:** "Under the first selection rule, the person supplying those measurements could influence the choice unfairly."
* **Rewrite:** "Under our first rule for picking the next state, whoever supplied the measurements could rig the outcome to get a result they wanted."


6. **Original:** "A repaired rule now exists as a tested program: the measurements are locked in first, and a public random number that nobody controls then makes the choice."
* **Rewrite:** "A newer rule in code fixes that by locking in the measurements first and letting an uncontrolled public random number pick the next state, though its written rules still need review before real measurements are used."


7. **Original:** "Experiments measuring how long a fluid remembers earlier motion have also produced failures or inconclusive results."
* **Rewrite:** "Tests checking how long a simulated fluid keeps a lasting trace of earlier motion—called fluid memory—have failed or come back inconclusive."


8. **Original:** "Each phase must produce a demonstration Chris can run and watch."
* **Rewrite:** "To finish a phase, the team must build a working demonstration that Chris can run and watch on his own computer."


9. **Original:** "Every state fingerprint must match."
* **Rewrite:** "Every compact summary code—called a state fingerprint—calculated from the grid's state must match between both machines."


10. **Original:** "The browser checker must also handle all 510 altered histories in the same way as the existing checkers."
* **Rewrite:** "The browser's checking tool must also reject or flag all 510 modified test histories the same way our existing checking programs do."



### Paragraph in Part 1 to delete

I would delete the single standalone sentence at the end of `How we decide when work is finished`:

> "Part 2 contains the detailed evidence, remaining work and review scores."

Why: Part 1 is labeled "The roadmap for everyone," and a reader who only wants the plain-language roadmap does not need an internal pointer to a separate technical evidence record that isn't even explained in Part 1.

---

## DELIVERABLE 6

* **Account:** A slot in the ledger that holds data or credits. Think of it like a bank account that tracks balances and records.
* **Automated test:** A check run automatically by software without a person inspecting every output by hand. Think of it like a spell-checker running every time you save a document.
* **Block:** A recorded batch of state updates linked to earlier records in the ledger. Think of it like a dated page added to a bound logbook.
* **Browser explorer:** An interactive web page that lets people view lessons and simulation demos in a browser. Think of it like an interactive museum exhibit you can click through online.
* **Cell:** One small square or unit location in the simulated grid world. Think of it like a single pixel on a screen or a single square on a checkerboard.
* **Charge:** An electrical property of simulated matter or particles in a model. Think of it like positive or negative electric charge on particles in school physics.
* **Checker:** A program that tests whether a recorded step or history follows the project's rules. Think of it like a referee checking whether a move breaks the rules of a game.
* **Commitment:** A locked-in promise or record of a result that cannot be changed afterward. Think of it like sealing your answer in an envelope before the result is revealed.
* **Conservation:** Keeping a total physical quantity—such as particle count or momentum—unchanged as a system evolves. Think of it like pouring the exact same cup of water between different glasses without spilling a drop.
* **Corruption fault:** An error or deliberate change introduced into data to test whether checks catch it. Think of it like a forged signature or altered number planted in an audit test.
* **Credit:** A unit used inside the project's accounting system to track simulated payments, deposits, and penalties. Think of it like arcade tokens used inside a game room rather than real cash.
* **Deposit:** Credits put up up-front as collateral to motivate honest behavior. Think of it like a security deposit on a rental apartment.
* **Exit test:** A specific, measurable pass/fail check required before a phase counts as finished. Think of it like a final road test required before getting a driver's license.
* **Field:** A physical quantity, such as an electric or gravitational value, defined across space. Think of it like a weather map showing temperature or wind speed at every point on a map.
* **Fluid memory:** How strongly a fluid's later motion or internal forces still reflect its earlier motion. Think of it like a heavy spinning wheel or a swirl in water taking time to forget how it was pushed.
* **Graphics card:** Specialized computer hardware built to do many simple math calculations at once. Think of it like a large crew of workers painting tiles side by side instead of one painter going one tile at a time.
* **Grid:** An orderly row-and-column arrangement of cells that forms the simulated space. Think of it like graph paper laid out over a tabletop.
* **IBM:** The technology company providing the quantum computers used in the project's quantum tests. Think of it like the airline or cloud provider whose machines you book time on to run a job.
* **Ledger:** A verifiable record of states, changes, and transactions that others can check. Think of it like a shared public scorebook that anyone can audit.
* **Light cone:** The region of earlier space and time whose events could travel fast enough to affect a given spot and moment. Think of it like ripples spreading outward on a pond from earlier drops that can reach a floating leaf right now.
* **Momentum:** Mass multiplied by velocity, including its direction. Think of it like how hard it is to stop a bowling ball rolling at a certain speed in a given direction.
* **Past light cone:** All earlier grid locations and events that could influence a chosen observation. Think of it like all the earlier car movements along a road that could have caused a traffic jam at a specific intersection and time.
* **Quantum block:** A ledger record that uses quantum measurement outcomes to help determine a state change. Think of it like a log entry whose next step is decided using results from a quantum device.
* **Quantum computer:** A type of computer that uses quantum states to process information in ways different from standard computers. Think of it like a specialized physics lab instrument rather than a normal laptop.
* **Quantum interference:** The way quantum possibilities combine so outcomes become more or less likely. Think of it like two waves on water overlapping to make a bigger wave in some spots and cancel out in others.
* **Quantum measurement:** Reading out a concrete result from a quantum system. Think of it like flipping a quantum coin and recording whether it lands on heads or tails.
* **Quantum walk:** A quantum version of a random walk, where a particle or state steps forward under quantum rules. Think of it like a walker taking steps along a line where quantum interference shapes where they are likely to be found.
* **Replay:** Re-running a recorded simulation from its starting state to check that the steps reproduce. Think of it like replaying a chess game from move one on a fresh board to verify every move.
* **Rounding:** Replacing an exact or high-precision number with a shorter number that fits available precision. Think of it like rounding `3.14159` to `3.14` on a calculator.
* **RTX 5070:** The specific model of graphics card on Chris's computer used for GPU tests. Think of it like naming the exact car model in someone's garage.
* **Schwinger model:** A simplified physics model of charged particles interacting with an electric field, tested here on quantum hardware. Think of it like a scaled-down practice track for studying how charges and electric fields interact.
* **Selection rule:** The rule that picks the next state from available information. Think of it like the tie-breaking or choice rule that decides which option wins next.
* **Signature:** A mathematical verification mark used to show who authorized a piece of data. Think of it like a tamper-evident wax seal or digital signature on an official document.
* **Simulation:** A computer program that models a system and steps it forward over time. Think of it like a flight simulator modeling how an airplane behaves in wind.
* **State:** A complete snapshot of what is happening in the simulated world at one moment. Think of it like a single photograph of a game board mid-match.
* **State fingerprint:** A compact summary code computed from a state to check if two states are identical. Think of it like a short digital fingerprint used to spot if a file changed.
* **Statistical uncertainty:** The margin of error expected when drawing conclusions from a finite number of measurements or trials. Think of it like the margin of error on an election poll.
* **Viscosity:** A fluid's resistance to sliding or flowing past itself. Think of it like honey having higher viscosity than water because honey resists flowing more strongly.

---

## DELIVERABLE 7

1. **What is the main goal of building this simulated grid world, according to Part 1?**
* A) To prove that the real universe is a computer simulation
* B) To discover how much physics can be reproduced without pretending the model explains the real universe
* C) To replace all physical experiments with 3D video games
* D) To build a commercial cryptocurrency exchange
* **Answer:** B
* **Explanation:** Part 1 states that the goal is to see how much physics can be reproduced while not pretending the model explains the real universe.


2. **Which of the following already works in two dimensions today?**
* A) Three-dimensional fluid simulation
* B) Graphics-card simulation on the RTX 5070
* C) Basic gas simulation reproducing sound speeds, fluid viscosity, and flow around an obstacle
* D) Full light and gravity models
* **Answer:** C
* **Explanation:** Part 1 lists the 2D gas simulation—including sound speeds, viscosity, and obstacle flow—under "What works today."


3. **Why did the first shared payment/penalty draft get pulled out of the main programs?**
* A) Chris canceled the project's budget
* B) An automated review found five faults in it
* C) It could not run on a two-dimensional grid
* D) IBM banned automated payments
* **Answer:** B
* **Explanation:** Part 1 notes that an automated review found five faults in the draft system, so it was removed from the main programs.


4. **How does the repaired quantum selection rule prevent unfair influence over the choice?**
* A) Measurements are locked in first, and an uncontrolled public random number then makes the choice
* B) Only Chris is allowed to supply measurements
* C) The simulation skips random numbers completely
* D) Measurements are deleted before any choice is made
* **Answer:** A
* **Explanation:** Part 1 explains that under the repaired rule, measurements are locked in first and an uncontrolled public random number picks the choice.


5. **Which of these has NOT started yet according to Part 1?**
* A) Seven lessons in the browser explorer
* B) A basic quantum experiment on IBM Fez and IBM Kingston
* C) Three-dimensional fluid simulation and graphics-card testing
* D) Two-dimensional gas simulation
* **Answer:** C
* **Explanation:** Part 1 explicitly places building the 3D fluid simulation and testing on a graphics card under "What has not started."


6. **What happened in the harder quantum experiment across IBM Fez and IBM Kingston?**
* A) Both machines passed every check
* B) Both machines failed completely
* C) IBM Fez passed, while IBM Kingston failed
* D) Neither machine ran the experiment
* **Answer:** C
* **Explanation:** Part 1 states that a harder quantum experiment passed on IBM Fez but failed on IBM Kingston.


7. **What does the project do if a phase fails its exit tests?**
* A) It ignores the failure and moves straight to the next phase
* B) It stops and reconsiders before moving beyond that phase
* C) It automatically buys more quantum computing time
* D) It deletes the ledger history
* **Answer:** B
* **Explanation:** Part 1 states that if a phase fails its exit tests, the team stops and reconsiders before moving on.


8. **What happens when an experiment has a failed result?**
* A) It is hidden so only successes are shown
* B) It counts as a completed experiment with a failed result and is part of the published scientific record
* C) It automatically marks the entire phase as complete
* D) It resets all previous phases to zero
* **Answer:** B
* **Explanation:** Part 1 notes that unsuccessful results are part of the published scientific record and that a completed experiment can have a failed result.


9. **What is required in Milestone 1 for the larger replay?**
* A) A 3D gravity model running on a phone
* B) Chris's computer and a rented computer independently replaying a 256 × 256 grid for 1,000 steps with matching state fingerprints
* C) Running 10,000 quantum shots on IBM Kingston
* D) Writing the optional research paper
* **Answer:** B
* **Explanation:** Milestone 1 requires Chris's computer and a rented computer to independently replay a 256 × 256 grid for 1,000 steps with every state fingerprint matching.


10. **What penalty is specified in Milestone 2 for a missed commitment?**
* A) 100 credits
* B) 510 credits
* C) 3,200 credits
* D) 80 seconds of computer time
* **Answer:** C
* **Explanation:** Milestone 2 specifies charging 3,200 credits for a missed commitment using the shared payment system.


11. **What must the Schwinger experiment do in Milestone 3?**
* A) Run on IBM hardware, publish measurements, machine settings, and ledger records, and pass all 17 checks while discarding no more than 50% of measurements (or publish a verified failure)
* B) Finish the 3D fluid simulation before starting
* C) Replace all classical computers with quantum computers
* D) Guarantee zero shot discards on every run
* **Answer:** A
* **Explanation:** Milestone 3 sets those exact execution, publication, and pass-or-verified-failure conditions for the Schwinger experiment.


12. **What strict rule applies to purchasing a paid IBM plan?**
* A) Any team member can buy one whenever a test is slow
* B) A paid plan is purchased automatically after Phase 3
* C) The project must never purchase a paid IBM plan without Chris's explicit approval
* D) Paid IBM plans are mandatory starting in Phase 1
* **Answer:** C
* **Explanation:** The section on what only Chris can do explicitly states that the project must never purchase a paid IBM plan without Chris's explicit approval.
