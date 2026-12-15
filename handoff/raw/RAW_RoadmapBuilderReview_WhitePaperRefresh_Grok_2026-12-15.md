FILE: handoff/whitepaper/section_4.3.md
```markdown
### 4.3 Level 3: quantum tokens

Ordinary particles in a classical simulation have definite states. Quantum particles behave differently: before measurement, their possible states can combine and interfere.

Bell's theorem establishes that local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes. A classical cellular automaton with ordinary local states therefore cannot reproduce all quantum phenomena under those assumptions.

This does not forbid local quantum update rules. Quantum entanglement also cannot be used to transmit information faster than light.

Our approach is to describe small quantum systems using precise mathematical contracts, execute their corresponding circuits on quantum hardware, and compare the measured results with predictions committed before the experiment.

#### The quantum walk: does a quantum particle spread differently?

An ordinary random walker moves by randomly choosing a direction. A quantum walker can follow multiple possible paths whose amplitudes interfere. This produces a different distribution of final positions.

We implemented a quantum walk whose predicted distribution can be calculated exactly, then tested whether measurements from a quantum processor were substantially closer to that prediction than to an ordinary random walk.

The registered position-distribution tests passed on IBM Fez and IBM Kingston. All five circuits passed on each device. [runs/2026-12-13_walk_replication_ibm_kingston.md]

The experiments used circuits ranging from three to four qubits and reaching 123 two-qubit gates. [runs/2026-12-12_walk_hardware_ibm_fez.md]

On Fez, the measured total variation distance from the quantum prediction ranged from 0.029 to 0.113. On Kingston, it ranged from 0.071 to 0.149. [runs/2026-12-13_walk_replication_ibm_kingston.md]

Total variation distance measures how different probability distributions are. Lower values indicate closer agreement.

These experiments demonstrate that the measured position distributions agree with the registered quantum predictions under the tested conditions. They do not establish that quantum coherence was retained, because a device could reproduce those distributions after losing the relative phases between positions.

#### The phase-sensitive test: does interference survive?

To investigate what the position measurements could not establish, we added a different measurement that is sensitive to the relative phases of the quantum walk.

The test measures an interference contrast. The ideal predicted contrast is one, whereas a state with no coherence between positions has expected contrast zero. [runs/2026-12-13_walk_momentum_plan.md]

The registered test required a contrast above one-half and sufficient closeness to the complete predicted distribution, assessed using predetermined resampling bounds. [runs/2026-12-13_walk_momentum_plan.md]

Both requirements had to pass at ticks two, three and four. Later ticks were measured and published but were not part of the overall verdict. [runs/2026-12-13_walk_momentum_plan.md]

The results were mixed.

| Device | Tick | Lower contrast bound | Upper distance bound | Distance limit | Circuit result |
| ------ | ---- | -------------------- | -------------------- | -------------- | -------------- |
| Fez    | 2    | 0.826                | 0.061                | 0.125          | PASS           |
| Fez    | 3    | 0.863                | 0.057                | 0.125          | PASS           |
| Fez    | 4    | 0.643                | 0.086                | 0.107          | PASS           |

Source for all Fez measurements and limits: [runs/2026-12-14_walk_momentum_v2_ibm_fez.md].

| Device   | Tick | Lower contrast bound | Upper distance bound | Distance limit | Circuit result |
| -------- | ---- | -------------------- | -------------------- | -------------- | -------------- |
| Kingston | 2    | 0.773                | 0.139                | 0.125          | FAIL           |
| Kingston | 3    | 1.021                | 0.123                | 0.125          | PASS           |
| Kingston | 4    | 0.763                | 0.097                | 0.107          | PASS           |

Source for all Kingston measurements and limits: [runs/2026-12-13_walk_momentum_ibm_kingston.md].

**The registered Fez experiment passed. The registered Kingston experiment failed.**

Kingston showed interference contrast, but the shortest registered circuit did not establish sufficient closeness to the full prediction. Its measured distance was 0.123, while its upper resampling bound was 0.139 against an allowed limit of 0.125. [runs/2026-12-13_walk_momentum_ibm_kingston.md]

The failure is not proof that the underlying device distribution exceeded the limit. It means that the registered acceptance criterion was not met.

Both devices also failed the closeness test at tick five, which was outside the registered verdict. [runs/2026-12-13_walk_momentum_ibm_kingston.md; runs/2026-12-14_walk_momentum_v2_ibm_fez.md]

The Fez pass is evidence of phase-sensitive behavior under the tested preparation and measurement assumptions. The Kingston failure remains part of the record. Together, the experiments establish a positive registered result on one of the two tested devices. [runs/2026-12-14_walk_momentum_v2_ibm_fez.md]

These measurements are not a device-independent Bell test, complete quantum-state reconstruction or a demonstration of quantum computational advantage. The circuits remain small enough for classical computers to simulate.

#### The Schwinger model: charged quantum matter

Our next quantum system describes charged particles interacting with an electric field along a line. It is based on a discrete version of the Schwinger model.

This is useful because it introduces a relationship between matter and its field: the electric field must remain consistent with the charge distribution. The contract uses exact rational arithmetic to calculate the ideal quantum evolution.

The hardware experiment is frozen after review. Its registered procedure contains seventeen tests on a four-site system, including statistics evaluated in the charge-neutral sector. [docs/WHITEPAPER.md; runs/2026-12-14_quantum_block_and_checkpoints.md]

Noise-model experiments have been performed, but the registered physical-hardware experiment has not yet run. Its outcome is therefore unknown. It is estimated to need about 80 seconds of machine time on IBM's free plan. [docs/ROADMAP.md; docs/ROADMAP_EVIDENCE.md]

A successful result would establish the specified agreement with the quantum model under the registered controls and assumptions. Agreement after selecting charge-neutral measurements must not be confused with unconditional fidelity across all measurements.

#### From measuring quantum physics to advancing the simulator

The quantum-walk experiments test hardware against mathematical predictions. Their records are important scientific evidence, but recording an experiment is different from using its result to advance a simulated universe.

A separate quantum-block contract now implements that connection.

It evolves a small charge-conserving region according to the discrete Schwinger model, checks a supplied measurement histogram and uses an admitted histogram to select the region's next physical state.

The software demonstration advanced a chain of six blocks using synthetic histograms. It also demonstrated that changing an admitted histogram can change the selected successor, and that the absence of an admitted measurement prevents advancement through the validator. [runs/2026-12-14_quantum_block_and_checkpoints.md]

No hardware measurement has yet advanced a region under this quantum-block contract.

Three successive selection rules have been written and tested for how a quantum measurement chooses (or licenses) the next state of a small region.

1. The first rule allowed the supplier of the measurements to force any outcome. It was rejected. [docs/ROADMAP.md]

2. The second rule seals the measurements first, then lets a public random number that nobody controls make the pick. It is better, but the supplier can still tilt the odds of a favourite outcome by up to ten percentage points (measured gain of 0.0999, for example from 0.2217 to about 0.3216). The remaining bias equals the acceptance tolerance of 0.10 and cannot be removed without tightening that tolerance below the noise of real devices. [experiments/qblock_steering_v3.py; docs/ROADMAP_EVIDENCE.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

3. The third rule (written and tested on 2026-12-15) requires the measurement only to prove that the machine behaves as quantum physics says; the pick itself comes from the public random number and the exact quantum odds. Tilting the reported histogram gains nothing. The price is honesty about what we claim: the measurement now licenses the step; it no longer chooses it. [src/simtheory/quantum/qblock_select3.py; experiments/qblock_steering_v3.py]

A further design flaw was found on the same day under the second rule: a supplier who dislikes a pick can withdraw the attempt (by recording a FAIL that leaves the state unchanged) and try again. With ten retries the chance of a favourite outcome rises from 0.2225 to 0.9385 (measured through the real chain code over 2,000 trials from the vacuum state; the analytic formula 1 - (1 - p)^(r+1) gives 0.9372). The same weakness would exist for rule 3 inside the same chain, because the retry acts on the gate. The attack is visible only as FAIL records. [experiments/qblock_abort_retry.py; runs/2026-12-15_qblock_abort_retry.json; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

The team has decided (Chris may override) that Registration A will use rule 3 inside a chain in which withdrawing gains nothing ("chain 3", not yet built). In that design the successor is a function of the committed digest, the selecting pulse and the current basis only; both a passing REVEAL and a FAIL apply the same successor (the latter marked unverified). A producer can still stall by never closing a commit, but that is a visible liveness fault, not a steering fault. No real quantum time will be spent on a quantum block until this is closed and reviewed. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

The next integration experiment (registration `quantum-block-schwinger-four-site-v1`) will test whether a physical quantum processor can supply an admitted histogram whose resulting state transition is independently reproducible. It is specified but not frozen: it waits on a selection rule that cannot be steered, an auditor that compares the executed circuit with a file fixed in advance, and those frozen circuit files. An independent verifier in a second language (Go, written from the Python source and the golden file alone) already reproduces every block hash of the software demonstration.

The longer-term goal is to investigate whether larger quantum regions provide useful computational capabilities that are difficult to obtain classically. That remains an open research question.

#### 4.3.1 What is a quantum block?

Imagine a small region of the simulated universe containing charged particles. Its current state tells us where those particles are and how its electric field is arranged.

A quantum processor can be asked to evolve that region according to a specified quantum law. Repeating the experiment produces a histogram showing how often each possible outcome was measured.

A quantum block contains that histogram and the information needed to check it. The validator compares the measured frequencies with the registered prediction, checks the acceptance rules and uses a deterministic selection procedure to choose the region's next state.

The selected state fixes the matter balances and electric field. Charge conservation is checked exactly.

Without an admitted measurement record, the canonical validator cannot advance the region. The measurement is therefore part of the simulation's operation rather than a note attached to its history.

The current implementation has demonstrated this process using synthetic measurements. Hardware-driven advancement has not yet been demonstrated.

There is an important limitation. A validator can establish that the record is internally consistent, satisfies the registered arithmetic and selects the claimed successor. It cannot establish from those bytes alone that a physical quantum processor generated the measurements.

A dishonest producer could fabricate an admissible histogram or influence which successor is selected under earlier rules. Under the third rule the histogram is only a pass/fail gate; the successor is drawn from the exact reference weights by the public beacon, so shaping a passing histogram gains exactly nothing. The abort-and-retry attack described above remains a separate problem that chain 3 is designed to close. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

The four-site region is also small enough to compute exactly on an ordinary computer, so a passing histogram is not evidence of a quantum computational advantage.

The quantum region is also classical at its block boundaries: its measured state is used to prepare the next operation. It is not a continuously coherent quantum universe.

| Number or claim | Source file |
| --- | --- |
| All five circuits passed on Fez and Kingston (position test) | runs/2026-12-13_walk_replication_ibm_kingston.md |
| TVD 0.029–0.113 (Fez), 0.071–0.149 (Kingston) | runs/2026-12-13_walk_replication_ibm_kingston.md |
| Fez phase-test PASS at ticks 2,3,4; Kingston FAIL at tick 2 | runs/2026-12-14_walk_momentum_v2_ibm_fez.md; runs/2026-12-13_walk_momentum_ibm_kingston.md |
| Kingston distance 0.123 vs limit 0.125 | runs/2026-12-13_walk_momentum_ibm_kingston.md |
| Seventeen registered Schwinger tests; ~80 s estimated | docs/ROADMAP.md; docs/ROADMAP_EVIDENCE.md |
| Rule-2 bias gain +0.0999 (example 0.2217 → ~0.3216); tolerance 0.10 | experiments/qblock_steering_v3.py; docs/ROADMAP_EVIDENCE.md |
| Abort-retry: 0.2225 → 0.9385 with 10 retries (2,000 trials) | runs/2026-12-15_qblock_abort_retry.json; experiments/qblock_abort_retry.py |
| Chain-3 decision and claim change | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
| Settlement court round 6: 48 tests, 34/36 faults caught (not in main src/) | runs/2026-12-15_qblock_chain2_select3_abort_retry.md; handoff/settlement_court/ |
```

FILE: handoff/whitepaper/section_6.3.md
```markdown
### 6.3 Quantum work

Quantum outputs are random samples, which makes verification harder. Our plan:

- Our hardware runs (section 4.3: the walk on two devices, and the phase-sensitive test which passed on IBM Fez and failed on IBM Kingston) were checked against exact integer amplitudes. Up to about 30 qubits, a classical machine can simulate the circuit exactly (a 30-qubit state in single precision is 2^30 × 8 bytes ≈ 8.6 GB, which fits on the 5070) and check the quantum processor's samples statistically.

- Beyond what classical machines can simulate, we can only cross-check independent quantum providers and test known conserved quantities. That is weaker evidence, and we will label it as such.

- A 2025 paper ("Blockchain with proof of quantum work", arXiv 2503.14462, D-Wave) demonstrated a blockchain whose proof of work is quantum sampling, verified statistically across four annealing processors. It shows the idea is not fantasy, and its verification method is a template for ours.

The quantum-block selection rules and the abort-and-retry finding (section 4.3) further limit what a single measurement record can be allowed to decide. Under the adopted rule 3 the measurement licenses a step whose successor is drawn from the exact Born weights by a public beacon; it does not choose the successor. The chain-3 design (not yet built) closes the withdraw-and-retry attack so that a FAIL applies the same publicly determined successor marked unverified. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

| Number or claim | Source file |
| --- | --- |
| Phase-sensitive test: PASS Fez, FAIL Kingston | runs/2026-12-14_walk_momentum_v2_ibm_fez.md; runs/2026-12-13_walk_momentum_ibm_kingston.md |
| ~30 qubits classical limit; 8.6 GB | docs/WHITEPAPER.md (prior text, consistent with standard estimate) |
| Rule 3 and chain 3 | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
```

FILE: handoff/whitepaper/section_9.md
```markdown
## 9. Honesty section

*In plain words: what is borrowed, what may be new, what this project cannot show (it cannot show that we live in a simulation), where it could fail, and the four narrower questions it can answer, with the answers so far.*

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
3. The proof-of-useful-work design being gameable. Mitigation: keep proof of authority until audits and duplicate checks are tested against deliberate cheaters, including one that corrupts a single cell. The first settlement system had five faults and was withdrawn; a repaired draft (settlement court round 6) passes 48 named tests and catches 34 of 36 deliberately planted bugs, but remains outside the running system until an independent reviewer has tried to break it. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md; docs/ROADMAP.md]
4. AI agents producing confident but wrong physics. Mitigation: every contract ships with worked test cases, and Gemini fact-checks against sources.
5. Overclaiming. Mitigation: speculative statements are marked; demos state what they do not show (for example "this gravity is not general relativity"). Quantum-block claims are now limited to licensing a step whose successor is drawn from exact Born weights by a public beacon, after the abort-and-retry attack showed that earlier rules could be steered. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

### 9.5 What it can tell us: four questions with measurable answers

Building a simulation cannot show that we live in one (9.3). It can answer narrower questions that have right and wrong answers. Each prediction below was committed to the repository before its data, and failures are reported as failures.

| | Question | Answer so far | Still open |
|---|---|---|---|
| Q1 | What artifacts does a lattice leave in the physics, and can they be predicted? | Sound: speed 0.7078 ± 0.0013 against 0.7071, direction spread 0.25%. Viscosity: 5.9% above Boltzmann theory, levelling off; direction dependence predicted and confirmed (+0.040 ± 0.005 against +0.0375). Hidden conserved quantities carry stress exactly as predicted (pull request 36). Our predicted logarithmic growth rate **failed**. The slow stress correlation: the first registered test was mixed (detected in one box at 1.14 ± 0.24 of the predicted size, but the primary box-difference statistic at 0.61 ± 0.31, a mismatch; pull request 38). A fresh registered re-test confirmed the mismatch (0.71 ± 0.29 and 0.57 ± 0.38; pull request 45, a **registered failure**), and it persisted when the prediction was rebuilt from independently measured two-point propagators (0.64 ± 0.27 and 0.51 ± 0.36 on the re-test's stress data; the joint test rejects the prediction at p = 0.003; pull request 53). | No theory for the 5.9% excess. Whether connected four-point correlations, omitted contributions to the stress projection, or other approximations explain the finite-box discrepancy. No theory for the local transient. |
| Q2 | What does rendering only an observer's light cone really cost, against simulating everything? | Compute: exactly (T + 1)³ updates for one cell in 2D; cheaper than the whole box until the cone is 0.4 to 0.8 of the box width; a sub-luminal camera's whole history costs one cone. Memory: stored cells grow as T² with skin eviction, not T³ (peak memory 4.1 times lower at T = 128 in the prototype). | GPU timings; 3D; cheap rewinds; the cost of committing cone layers. |
| Q3 | How verifiable can a distributed physics computation be? | Determinism: four separately coded implementations (one of them, in Go, independently authored) with identical hashes on the golden vectors, three of them (Python, C, Go) over the 20,544 blocks of the published forced chains (the fourth, JavaScript, also does in pull request 46, in review). A shared file of 510 validation cases (valid chains, corrupted chains, malformed inputs, usage errors) found two specification-conformance faults at its first run, one in our C validator and one in Grok's Go validator, both fixed; Python, C and Go pass it and the JavaScript ledger has no verify tool of that form yet (pull request 47, in review). Cheating: measured catch rates match closed forms; a late-caught cheat is repaired at 0.04% to 14% of a full replay. Limits found: spot audits cost 6k/n, not "under 1%"; a duplicate in the cheater's cartel removes the duplicate layer; 78% of a stateless worker's cost is checking inputs, and skipping it is invisible without planted bad inputs; malice is priced, not prevented. Since v1.0 (pull request 40, merged; 41, in review): with bonded, signing sources a served lie is paid for by the liar, shown between three separate processes on one machine; a serving fee raises the bond needed to deter it; a wrong region still becomes final at the same rate when a worker skips its checks. Since v1.0.1 (pull requests 44, 50, 51, 52, in review): audit cost under 1% of tie hashes is real at 40,000 cells; a worker that replays "still empty" beat uniform audits in a sparse region until half the audit budget was aimed at active cells; fee escrow does not lower the required bond, which also grows by 1/q when claims are delivered only with probability q; with every role's cost in one account, at assumed prices and 256-cell regions, a verified region costs 16.6 times a bare recomputation and the rewards had to rise 20% for the account to close. All of this is **simulation only**. The first settlement system was withdrawn after five faults; the repaired draft passes 48 tests and catches 34 of 36 planted bugs but is not yet in the running system. | Everything on real, separate machines. Whether bonded stake can be made meaningful without real money. |
| Q4 | Where, in practice, does a classical computer stop being enough and a quantum one start to help? | Nowhere yet. Our hardware runs are 3 to 4 qubits, simulable instantly; they show that two of today's devices pass the registered distribution test for circuits of up to 123 two-qubit gates (IBM Fez: total variation distance 0.03 to 0.11 from the exact walk, against 0.23 to 0.43 from the classical one; IBM Kingston, a registered replication: five of five again, with thinner margins). That is distribution fidelity, not a test of phases. The phase-sensitive interference test passed on IBM Fez and failed on IBM Kingston. On noise models, the Schwinger circuit loses its signal near 100 two-qubit gates at six sites, and the frozen four-site rule passes with thin margins. So the present boundary is set by noise at a size far below where classical simulation becomes hard. Selection rule 2 allows up to 0.10 bias; rule 3 removes that bias by construction; the abort-and-retry attack raises a 0.2225 outcome to 0.9385 with ten retries. | The frozen Schwinger run; a device of a different technology; closing and reviewing chain 3 before any quantum-block hardware time. |

| Number or claim | Source file |
| --- | --- |
| Settlement 48 tests, 34/36 faults | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
| Phase test mixed result | runs/2026-12-14_walk_momentum_v2_ibm_fez.md; runs/2026-12-13_walk_momentum_ibm_kingston.md |
| Abort-retry 0.2225 to 0.9385 | runs/2026-12-15_qblock_abort_retry.json |
| Rule-2 0.10 bias | docs/ROADMAP_EVIDENCE.md; experiments/qblock_steering_v3.py |
| Prior Q1–Q3 numbers unchanged | docs/WHITEPAPER.md (v1.0.6 as checked) |
```

FILE: handoff/whitepaper/section_11.md
```markdown
## 11. Open questions

### The next three research questions, in order (decided by team, Chris may override)

1. **Which step of the theory loses part of the fluid's slow memory?** Our formula for the slow stress correlation predicts more dependence on box size than we measure. A registered four-point test can show whether the loss is in the correlations the formula neglects or in the way it projects stress onto pairs of slow motions. Needs only cloud computing time.
2. **Does Proof of Simulation survive real machines?** Everything so far ran in simulation or between programs on one computer. The test is two physically separate machines, with one agreed rule for a missed commitment. Needs a second machine. The settlement court's repaired draft (48 tests, 34 of 36 planted bugs caught) must also survive an independent break-it review before it is integrated. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]
3. **Do the remaining frozen quantum tests pass on hardware, and is the quantum-block selection rule closed?** The Schwinger-model rule is fixed and reviewed; it needs one short job on an IBM device (about 80 seconds). The phase-sensitive walk test has already run: it passed on IBM Fez and failed on IBM Kingston. The abort-and-retry attack on selection rule 2 (0.2225 rising to 0.9385 with ten retries) must be closed by chain 3 (not yet built) and reviewed before any quantum-block hardware time. Needs Chris's go-ahead for the Schwinger job and the chain-3 review. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md; docs/ROADMAP.md]

Building tasks that are not open research questions come after these: the GPU engine, a 3D fluid rule, light and gravity.

### All open questions

Each has a suggested owner and its current status. "Provisional" means a reviewer proposed an answer that a later phase must confirm.

1. **Novelty.** *Provisional (Gemini):* no prior system combines cell-accounts, physics-as-mining, lazy light-cone genesis and quantum contracts (section 9.2). Gemini delivered RESEARCH_PriorWork_v0.1 (project Drive folder); it changed nothing in 9.2.
2. **Hexagonal addressing.** *Answered (ChatGPT):* axial (q, r) coordinates with a fixed channel order (section 4.1.1). Goes into CONTRACT_LatticeGas_v0.1.
3. **3D fluid rule.** *Provisional (ChatGPT):* two tracks, a 3D lattice gas (FCHC candidate) as the exact-conservation baseline and a fixed-point lattice Boltzmann method as the accuracy track. First deliverable: a written conservation and positivity argument for the integer lattice Boltzmann rounding rule, plus 3D shear-wave and sound tests, before any speed claim. (ChatGPT, then Grok prototype)
4. **Energy-stable fixed-point electromagnetism.** *Still open.* Track A (fixed-point Yee) must pass the Phase 4 test; Track B (shift and scatter) is an exact transport automaton and is not a fallback (section 4.2). No work since v0.7. Which discrete energy Track A should be measured with must be derived in the contract spec. (ChatGPT spec, Grok prototype; 1D experiment in the repo)
5. **Gravity model.** *Provisional (ChatGPT):* 3D scalar wave-equation potential with the Newtonian static limit, as a teaching toy, with its known failures stated (section 4.2). Open: the exact coupling that makes field and token energy balance.
6. **Audit parameters.** Starting values k = 64, d = 10%, window = 1,000 ticks or 24 hours; tested in Phase 3. Forced errors at about 1% of regions, duplicate selection revealed after commitment, dependency-graph rollback (Grok's review). Since v0.7: an economic model with bonds and planted bad inputs, and the decision to use bonded stake-weighted assignment outside the single-operator phase (section 6.2). Since v1.0: bonded, signing sources, a claim window on the tick clock and a serving fee (section 6.2; pull requests 40 and 41). Since v1.0.1: the split audit (half the spot-audit budget allocated to active cells) as reference audit, an audit payment so that the account closes, a fixed charge for a missed commitment, and fee escrow tried and found not to lower the bond (section 6.2; pull requests 50, 51, 52). Open: real separate machines, the source and worth of stake without real money, stake-weighted block production, one rule for the missed commitment where pull requests 51 and 52 differ, a wider margin for the honest worker (larger regions or a cheaper one-time signature), a predictor that adapts to the bond. The settlement system was withdrawn after five faults; its repaired draft remains outside the running system. (Claude design; Grok and ChatGPT review) [docs/ROADMAP.md]
7. **Local cosmological noise.** *Provisional (Gemini):* truncated real-space kernel, R_k ≈ 16 cells (section 7.2).
8. **Quantum target.** *Provisional (Gemini):* the Schwinger model (charged particles and their electric field on a line, see the glossary), 4 to 12 qubits, built from gates between neighbouring qubits only; it shows pair production and has a conserved charge that works as a built-in check. Alternative: a 1D Ising chain in tilted fields. IBM hardware has run Schwinger-model circuits on 100 qubits (vacuum preparation, Farrell et al., PRX Quantum 2024) and 112 qubits (hadron dynamics, Farrell et al., Phys. Rev. D 2024), so small versions fit its hardware. *Since v0.7:* the model is built exactly at four sites with a draft pass rule and noise-model dry runs (section 4.3); measured cost of the comparable walk job was 34 seconds of QPU time. *Since v1.0.1:* reviewed by ChatGPT in four rounds and frozen (section 4.3; pull request 49). *Since 2026-12-15:* selection rule 3 adopted for Registration A inside chain 3 (not built); abort-and-retry finding measured; no quantum-block hardware time until closed. Open: the hardware run of the frozen Schwinger rule, and the chain-3 review. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

| Number or claim | Source file |
| --- | --- |
| Settlement 48 tests, 34/36 | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
| Phase test mixed (Fez pass, Kingston fail) | runs/2026-12-14_walk_momentum_v2_ibm_fez.md; runs/2026-12-13_walk_momentum_ibm_kingston.md |
| Abort-retry 0.2225 to 0.9385 | runs/2026-12-15_qblock_abort_retry.json |
| ~80 s Schwinger estimate | docs/ROADMAP.md; docs/ROADMAP_EVIDENCE.md |
| Chain 3 decision | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
```

FILE: handoff/whitepaper/glossary.md
```markdown
## Glossary

- **Account / wallet:** an entry in the ledger with an address and a balance. Here, each lattice cell is one.
- **Contract:** a rule the ledger runs automatically. Here, a law of physics.
- **Merkle root:** one short hash that fingerprints a whole data set; changing any cell changes it, and you can prove one cell's value with a short path of hashes.
- **Light cone:** the set of places a signal could have reached by a given time.
- **Lattice gas / lattice Boltzmann:** fluid simulations in which particles (or averaged particle counts) hop between grid cells.
- **Fraud proof / bisection:** when two parties disagree on a long computation, they narrow the disagreement down step by step until one tiny step can be checked directly.
- **Viscosity:** how strongly a fluid resists shearing, its "stickiness". In a lattice gas it comes out of the collision rules and can be predicted and measured.
- **Mode coupling / long-time tail:** in a fluid, a disturbance does not die away at once; slow, large-scale motions keep a memory of it. Mode-coupling theory predicts the size of that memory. Our registered tests found less of it than the formula predicts.
- **Propagator:** how one slow motion of the fluid fades with time. An ingredient of the mode-coupling formula, which we first took from theory and then measured.
- **Registered (preregistered) test:** the prediction and the rule for judging it are committed to the repository before the data exist, so the result cannot be tuned afterwards. A registered failure is a prediction that lost such a test.
- **Spot audit / duplicate:** two ways to check a worker: recompute a few of its cells picked at random, or have a second worker redo the whole region.
- **Bond:** a deposit a worker or data source puts up and loses if caught cheating. Here always test tokens, never real money.
- **Optimistic rollup:** a blockchain technique that accepts results first and allows a period in which anyone can prove them wrong; our challenge window is the same idea.
- **One-time (hash) signature:** a signature built only from hashes, where each key may sign once. Simple and checkable by anyone, but large, which is why it dominates the measured costs.
- **Region, tick, halo:** a block of cells given to one worker; one step of time; the one-cell border of neighbouring cells a worker needs as input.
- **Total variation distance:** a number from 0 to 1 saying how different two lists of probabilities are; 0 means identical.
- **Navier-Stokes equations:** the standard equations of fluid flow. A lattice gas obeys them on average, with known flaws.
- **Galilean invariance:** the rule that physics looks the same from a steadily moving viewpoint. Simple lattice gases break it slightly.
- **Reynolds number:** a number saying how turbulent a flow can become; high values need large grids.
- **Boltzmann theory:** the textbook way to compute a gas's properties by assuming that colliding particles are uncorrelated. Our measured stickiness is about 6% above it.
- **Green-Kubo method:** measuring stickiness from the way random stress fluctuations fade in a gas at rest.
- **Wavelength / wavenumber (k):** the size of a ripple; wavenumber is 2π divided by wavelength, so small k means a long ripple.
- **Staggered momenta:** three extra totals conserved by this particular grid and collision rule, which alternate in sign from row to row. An artifact of the lattice.
- **Two-point / four-point correlation:** how the values of a quantity at two (or four) places or times vary together.
- **CI (continuous integration):** tests that run automatically on every change to the code.
- **Golden vectors:** stored inputs with their known correct outputs, used to check that every implementation agrees.
- **Fixed-point numbers:** fractions stored as whole numbers with an agreed scale, so every machine rounds identically.
- **Proof of authority:** a chain in which one trusted machine assembles the blocks. Our starting arrangement.
- **Cartel:** workers that secretly cooperate, so that one checking another proves nothing.
- **Eclipse attack:** feeding a worker false data from every source it listens to.
- **EVM / gas:** Ethereum's built-in computer and its price per operation; far too expensive to run physics on directly.
- **Loopback:** a network connection from a computer to itself; a test over loopback involves only one machine.
- **Postselection:** keeping only the measurement results that satisfy a condition (here, total charge zero) and reporting how many were discarded.
- **Schwinger model / Trotter step:** a small model of charged particles and their electric field on a line; a Trotter step is one tick of its evolution, built from a few quantum gates.
- **Qubit / quantum cellular automaton:** a quantum bit; a lattice of qubits updated by local quantum gates.
- **Selection rule (quantum block):** the procedure that turns an admitted measurement histogram into the next state of a small quantum region. Rule 1 allowed full steering; rule 2 allows up to 0.10 bias after a commit-then-reveal; rule 3 makes the histogram only a pass/fail gate and draws the successor from the exact Born weights by a public beacon. [docs/ROADMAP.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]
- **Abort-and-retry:** an attack in which a producer records a FAIL that leaves the quantum state unchanged and draws again. Measured to raise a 0.2225 outcome to 0.9385 with ten retries under rule 2. Closed by the chain-3 design in which a FAIL applies the same successor marked unverified. [experiments/qblock_abort_retry.py; runs/2026-12-15_qblock_abort_retry.json]
- **Settlement court:** the accounting module for deposits, rewards and fines. Withdrawn after five faults; repaired draft (round 6) passes 48 tests and catches 34 of 36 planted bugs but is not yet in the running system. [docs/ROADMAP.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

| Number or claim | Source file |
| --- | --- |
| 0.10 bias | docs/ROADMAP_EVIDENCE.md |
| 0.2225 to 0.9385 | runs/2026-12-15_qblock_abort_retry.json |
| 48 tests, 34/36 | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
```

FILE: handoff/whitepaper/appendix_c.md
```markdown
## Appendix C: technical detail moved out of the main text

The main text states each of these in plain terms. This is the original wording, unchanged, for readers who want the mechanics. (Updated 2026-12-15 for quantum-block findings.)

### Section 3.1: neighbourhoods and the four speeds

- **Neighbourhoods and direction bias.** A rule may read the 6 face neighbours (von Neumann) or all 26 (Moore). With 26 neighbours a signal can step diagonally, so along a body diagonal it covers √3 ≈ 1.73 lattice units per tick, while along an axis it covers 1. With 6 neighbours the reverse happens: reaching the diagonal point (n, n, n) takes 3n ticks, so diagonal signals are slower (about 0.58 units per tick). Either way the raw lattice has a preferred direction, which real physics does not (it is isotropic). Lattice physicists fix this by choosing rules whose large-scale behaviour is isotropic, for example the hexagonal lattice in 2D (section 4.1) or weighted velocity sets in 3D. We will measure the remaining direction bias rather than assume it away.
- **Speed limit is not the speed of light.** Four different speeds must not be confused: the *graph cone* (the furthest a rule can reach, exactly one neighbour step per tick); the *model speed* c that a field rule is designed to have; the *phase* and *group* velocities that simulated waves actually have, which on a lattice depend on wavelength and direction; and the speed of a visible front, which depends on the threshold used to see it. Only the first is exact. The others are measured over at least 12 directions and several wavelengths in Phases 1 and 4. Lattice rotational symmetry at long wavelengths is not Lorentz invariance, and nothing in this project shows that a lattice underlies real spacetime.

### Section 3.5: how cone claims are committed and audited

A cone claim must commit to every intermediate layer of its cone, not just the final region. Without those intermediate commitments, an auditor checking one output cell would have no trusted inputs and would have to recompute that cell's whole backward cone to genesis, which is not cheap. With them, cone claims are checked like box-mode work (section 6): a spot audit recomputes a cell at tick s from the committed layer at tick s - 1, and a dispute first bisects over ticks to the first layer where two workers disagree, then over the Merkle tree to the first differing cell. Layer 0 needs no commitment, because anyone can regenerate it from the seed. Two claims about overlapping regions must also agree on the cells they share; a mismatch is a dispute, settled the same way. Committing every layer costs extra hashing, comparable per cell update to box mode (section 8 gives the budget). To cut that, a claim may commit only every s-th layer (for example s = 4) plus the final one: a spot audit then recomputes a cell from the committed layer s ticks earlier, which needs a cone of radius s (a few hundred cells in 3D for s = 4), still cheap and local, and a dispute bisects to an s-tick segment before descending the Merkle tree. The stride is tuned in Phase 2. A useful built-in test: a region computed through a cone must equal, bit for bit, the same region taken from a full box run that is large enough not to feel its walls.

### Section 4.2: electromagnetism and gravity

- **Electromagnetism, what we found.** The Yee scheme (1966) updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed. In exact arithmetic it conserves a slightly modified discrete energy, not the plain sum of squared fields. Fixed-point arithmetic is harder than v0.2 said. An integer leapfrog update can always be made bit-exactly reversible (as in integer molecular dynamics, Levesque and Verlet 1993), but reversible is not the same as energy-conserving: an invertible integer map can still grow the sum of squares. Our 1D experiment (experiments/integer_yee_1d.py in the repo) found no energy drift only at Courant number 1, the special time step where no rounding is needed (the simple energy still oscillates by about ±3%, and its trend is about 0.02% per 10,000 ticks over 30,000 ticks). Even that needs a caveat: Courant 1 is the stability limit, where the checkerboard (shortest-wavelength) mode grows linearly in amplitude. Our rounded starting pulse contained a tiny checkerboard component, invisible at 30,000 ticks (0.1% of the energy) but, by a closed-form calculation of the mode's growth (not a direct run), larger than the whole starting energy by 10^6 ticks; with that component removed first, the mode stays exactly zero and energy stays bounded. At Courant numbers 1/2 and 1/4, where rounding is needed, energy grew steadily, by 14% to 46% per 10,000 ticks, **but that drift turned out to come from the rounding rule, not from rounding as such**: the script rounded halves upward, a systematic bias. With unbiased round-half-to-even (experiments/integer_yee_rounding.py), the scheme's own discrete energy stayed within about 0.1% over 100,000 ticks at both Courant numbers, with a residual trend near 0.005% per 10,000 ticks. That is one 1D test with one pulse; it makes Track A more promising but proves nothing about 2D or about all initial data. In 2D and 3D the Yee scheme is only stable at Courant numbers up to 1/√2 and 1/√3, so rounding cannot be avoided there.
- **Electromagnetism, the plan: two tracks.** *Track A (the faithful target):* 2D Yee (TE mode) in 64-bit fixed point with 128-bit intermediate products, round-to-nearest-even, overflow rejected, Courant number 1/2 or 1/4, measuring both the plain energy and the scheme's own discrete energy against a 64-bit floating-point reference. Whether its energy stays bounded over 10^5 ticks is a **test, not a theorem**; it may fail. *Track B (an exact transport automaton, not a fallback):* a "shift and scatter" integer model in which each tick applies, inside every cell, a fixed swap-and-sign-flip of the cell's integer field channels, then moves each channel one cell along its direction. Both steps only rearrange numbers and flip signs, so the sum of squares of all channels is conserved **exactly, every tick, forever** (barring overflow), and the update is exactly reversible. The catch is severe: each channel's value moves whole, so a pulse never splits, spreads or interferes. Track B therefore cannot show wave behaviour (dispersion, interference, polarisation, divergence constraints) at all; it is a baseline for the ledger and its invariant checks, **not a model of light and not a fallback for Track A**. The trade-off is forced: among linear maps given by square integer matrices, the only ones that preserve the plain sum of squares exactly are such signed permutations (nonlinear maps and other discrete energies are not covered by this argument and remain open), so a rotation-like Yee update with rounding cannot preserve it exactly; exact rational schemes that do (Cayley-type updates) need a global solve and break locality. If Track A fails, we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide drift by rescaling or clipping the fields. **[Open question 4]**
- **Gravity: a scalar toy, in 3D only.** Newton's gravity acts instantly at a distance, which breaks our locality rule. We will use a scalar potential φ obeying a wave equation that travels at a finite speed c_g and is sourced by mass density, chosen so that a static source gives Newton's ∇²φ = 4πGρ; tokens feel the force −∇φ. This reproduces Newtonian gravity only for slow bodies in weak fields, and only in 3D: in 2D the same equation gives a logarithmic potential, so 2D orbits cannot be compared with Kepler's laws. A periodic box also needs a uniform background subtracted. A finite-speed scalar field produces its own artefacts (orbit drift from retardation) and is **not** general relativity: it gets light bending wrong, has no tensor gravitational waves and gets perihelion precession wrong. Demos test the static limit first, then slow orbits as c_g/v grows, and state at least one known failure next to the results. **[Open question 5]**

### Section 4.3: the two quantum contracts

**Built and run.** Records are chained and hash-checked like blocks, and anyone can recompute the pass or fail from the raw counts with no quantum software (`src/simtheory/quantum/record.py`). The analysis plan is frozen in the code before any hardware time; a frozen plan is never edited, only superseded by a new named one.
- *Contract 1, Hadamard walk.* An exact integer automaton (amplitudes are Gaussian integers over a power of √2), gate circuits checked against it in CI, and one hardware run: IBM Fez, five circuits with t = 3 to 7 (up to 123 two-qubit gates), 8,192 shots, no error mitigation. Total variation distance to the exact quantum walk 0.03 to 0.11, to the classical random walk 0.23 to 0.43; all five pass the frozen per-circuit rule, which asks that the measured distribution be less than half as far from the quantum walk as from the classical one, with a bootstrap bound (the frozen rule for the run as a whole is weaker: t = 3 and at least three of the other four; the bootstrap bound's 1% false-pass budget per circuit is supported by simulation, measured 0.7% with a 95% interval reaching 1.2%, not proved) (`runs/2026-12-12_walk_hardware_ibm_fez.md`). For t ≤ 2 the quantum and classical walks have the same distribution, so the rule starts at t = 3, where they first differ. **Replicated on a second device** (IBM Kingston, 2026-12-13; registration committed before the job; `runs/2026-12-13_walk_replication_ibm_kingston.md`): the same frozen rule, five of five circuits pass. Kingston was noisier than Fez on every circuit and two margins are thin (at t = 5 the bound is −0.011 where a pass needs it below zero; Fez had −0.089), so this is a replication of the verdict, not of the margins. Both devices are IBM superconducting processors of the same family. The distribution test cannot see phases. A **phase-sensitive test** has now run on hardware: after the walk the position register is Fourier-transformed and read out as momentum, where a state with no coherence between positions gives exactly zero interference contrast. A circuit passes only if both hold: a lower bound on the contrast above 1/2, and closeness of the measured distribution to the coherent prediction (the second because a wrong state can show high contrast). The verdict rests on ticks 2, 3 and 4; ticks 5 and 6 are reported. **The registered Fez experiment passed. The registered Kingston experiment failed.** (See main-text tables and [runs/2026-12-14_walk_momentum_v2_ibm_fez.md; runs/2026-12-13_walk_momentum_ibm_kingston.md].)
- *Contract 2, Schwinger model.* Four sites, gate angles with rational cosine and sine (40/41, 9/41), so every amplitude is a Gaussian integer over a common denominator and unitarity and charge conservation are integer identities (`src/simtheory/contracts/schwinger.py`; parameters after Martinez et al. 2016). The first draft rule kept only shots with total charge zero and asked two things: is the particle density within 1/20 of exact, and is the output closer to the model than to the same model with the electric field removed. ChatGPT, the contract's owner, reviewed it in four rounds (contract score 8.5, 9.2, 9.5, 9.6) and the rule was then frozen (pull request 49, in review; registration `schwinger-n4-v1`, its hash in the contract): four sites, ticks 2 to 7, 16,384 shots, three tests with exact integer comparisons and no bootstrap; all 17 tests must pass. Under the assumption of independent, identically distributed shots, the finite-sample inequalities bound the chance of falsely accepting a violated registered criterion at 1% per test and per run. That does not cover arbitrary systematic hardware errors, drift, or quantum evolutions that cannot be told apart in the measured basis. What is tested is the distribution of outcomes conditional on measured total charge zero: kept and discarded counts are both published, and a circuit that discards more than half its shots fails. A pass would establish that conditional agreement, not unconditional device fidelity and not a full verification of the quantum evolution. The third test, an absolute limit of 1/10 on the distance to the model's distribution, was added because the draft rule **passed a wrong model**: a field at three quarters of its strength. The contract also states two exact ambiguities that counts in this basis cannot resolve. On noise models of two IBM devices the frozen rule passes 17 of 17 with thin margins (at the last tick the density error is 0.028 against 0.036 allowed), so a real device may fail it, and the result is published either way. Six sites lose the signal after about three ticks (roughly 100 two-qubit gates). **None of this is hardware data.** The quantum-block selection rules and abort-and-retry finding are described in the main text of section 4.3 and in [runs/2026-12-15_qblock_chain2_select3_abort_retry.md].

### Section 6.2: the audit design in full

(The remainder of the original Appendix C section 6.2 is unchanged. The settlement court withdrawal and repair are recorded in the main text of section 9.4 and in [runs/2026-12-15_qblock_chain2_select3_abort_retry.md; docs/ROADMAP.md]. The repaired draft is not yet integrated.)

| Number or claim | Source file |
| --- | --- |
| Phase-sensitive test results (Fez PASS, Kingston FAIL) | runs/2026-12-14_walk_momentum_v2_ibm_fez.md; runs/2026-12-13_walk_momentum_ibm_kingston.md |
| Schwinger 17 tests, noise-model margins | docs/WHITEPAPER.md (prior); docs/ROADMAP_EVIDENCE.md |
| Abort-retry and chain 3 | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
| Settlement 48 tests, 34/36 | runs/2026-12-15_qblock_chain2_select3_abort_retry.md |
```

## Part A: Roadmap review (v1.3 at commit 812efd23)

Checked every factual statement and number in `docs/ROADMAP.md` against `docs/ROADMAP_EVIDENCE.md`, the run note `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`, and the repository at that commit. No unsupported or wrong numbers were found. Key matches:

- 510 deliberately altered histories: evidence confirms the validation suite of 510 tampered chains; Python, C and Go reject them; browser JS checker still outstanding.
- Phase-sensitive test: mixed result (Fez pass, Kingston fail) matches both the evidence and the white-paper tables already present.
- Selection-rule bias: “ten percentage points” matches the measured +0.0999 / tolerance 0.10.
- Abort-and-retry: 0.2225 → 0.9385 with ten retries matches the JSON and the run note exactly.
- Settlement court: 48 tests, 34 of 36 faults caught matches the run note and evidence header.
- Four implementations, 256×256×1,000-tick replay still outstanding, cone works in 2D on CPU, quantum walk passed both devices, Schwinger ~80 s and 17 checks: all match.

(2) The two files agree with each other and with the repository after the v1.3 corrections listed at the top of the evidence file. No remaining disagreements found.

(3) Four-week table assessment (current date 15 Dec 2026):

| By | Realistic? | Done-when testable? | Proposed replacement if needed |
|----|------------|---------------------|--------------------------------|
| 22 Dec quantum-block fix | Yes (AI team, code already partly written) | Yes (measured gain <1 pp + two reviewers) | Keep |
| 22 Dec settlement review | Yes | Yes (no credit loss/duplication or all fixed) | Keep |
| 29 Dec big replay (Chris) | Conditional on Chris’s schedule; 10 min is realistic once started | Yes (fingerprints equal every tick) | Keep; flag as Chris-gated |
| 29 Dec Schwinger approval (Chris) | Conditional; 80 s free-plan is realistic | Yes (17 checks or published failure) | Keep; flag as Chris-gated |
| 5 Jan Kingston diagnosis | Yes (analysis + optional registered follow-up) | Yes | Keep |
| 12 Jan two-machine PoS (Chris) | Conditional; 30–90 min realistic once machines available | Yes (every planted cheat caught, costs match) | Keep; flag as Chris-gated |
| 12 Jan newcomers (Chris) | Conditional on recruitment | Yes (<15 min to running demo) | Keep; flag as Chris-gated |

(4) Builder scores (out of 10):

- Accuracy: 9
- Consistency: 8
- Usefulness as a plan: 7
- Whole roadmap (both files): 8

What a 9 needs: explicit “Chris-gated” flags next to those rows, a one-line exit-test status table, and a fresh first-time-reader score after the plain-language pass.

First-time reader score (plain page alone): 7 (terms explained, failures listed, dates present; still dense for a complete newcomer). Scorecard row = lower of the two = 7.

## Part C: White-paper scores

As it stands (v1.0.6): 7.0. The main text already records the mixed phase-test result, but sections 4.3 (quantum-block claim), 6.3, 9.5 Q4, 11, the Glossary and Appendix C still treat the phase test as unrun and omit selection rules 2/3, the 0.10 bound, the abort-and-retry numbers and the chain-3 decision; the settlement withdrawal/repair is also missing from the honesty and open-question sections.

With the replacements above: 8.5. Every stale claim is brought level with the 15 Dec run note and evidence file; numbers are sourced; style matches the existing plain voice.

Five changes that would most raise it further:

1. Add a one-sentence “Status as of 2026-12-15” box at the top of sections 4.3 and 6.3 pointing at the run note.
2. Move the chain-3 claim (“measurement licenses, does not choose”) into the one-page summary (section 1) so a first-time reader sees the honesty limit immediately.
3. Give the settlement-court withdrawal its own short paragraph in section 6.2 rather than only in the risks list.
4. Add the two new glossary entries to the main-text first mention of “quantum block” so the plain page does not require the glossary.
5. Freeze a short “what we will not claim” bullet under Q4 that explicitly rules out quantum-computational advantage and continuous coherence.

All numbers above were taken from the named files at commit 812efd23; nothing was invented. Unverified items are marked as such in the tables.
