Google Drive is accessible for reading, but I will not write to it, as instructed. All deliverables will be provided in this chat for Claude to save.

# **Simulation Theory — White Paper Fact-Check**

**Repository:** `ChapmIndustries/simulation-theory`\
**Pinned commit:** `6e757213c946fc4cd5266770b65a17a6a826f279`\
**Review date:** December 17, 2026

The brief identifies two separate reviews: Gemini's rewrite of white paper sections 1–4 and its quantum-attestation research note.

An important distinction governs both reviews: **a mathematically valid design, a tested software implementation, a registered scientific result, and an independently verified hardware result are four different levels of evidence.** The corrected text must preserve those distinctions.

The research note also contains a significant timestamping issue: Sigstore's Rekor v1 integrated timestamp is not equivalent to an independently signed RFC 3161 timestamp. Sigstore explicitly documents that the Rekor v1 time originates from the log server's clock, while its newer timestamping approach relies on a separate timestamp authority.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://docs.sigstore.dev\&sz=32)

Sigstore+1



## **Part A — Fact-check of Gemini's white paper rewrite**

### **A1. Claim-by-claim audit**

The source of truth for the baseline text is [`docs/WHITEPAPER.md`, lines 13–249](https://github.com/ChapmIndustries/simulation-theory/blob/6e757213c946fc4cd5266770b65a17a6a826f279/docs/WHITEPAPER.md?utm_source=chatgpt.com#L13-L249). The following table covers the distinct substantive claims and numerical assertions in Gemini's proposed sections 1–4. Repeated explanations are consolidated.

Verdicts use **correct** when supported by the pinned paper, **wrong** when contradicted, and **unsupported** when the evidence does not establish the stated level of certainty.

| Gemini claim                                                                                            | Verdict                                                                              | Repository evidence / correction                                                                                                     |
| ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| The project is an educational ledger-based physics simulator, not proof that our universe is simulated. | Correct                                                                              | `docs/WHITEPAPER.md:13–24`                                                                                                           |
| Space is represented by cell accounts; matter by balances; physics by local rules.                      | Correct                                                                              | `docs/WHITEPAPER.md:25–34`                                                                                                           |
| FHP lattice-gas particle occupations are whole-number quantities.                                       | Correct                                                                              | `docs/WHITEPAPER.md:142–153`                                                                                                         |
| The implemented model conserves mass and accounts for applied momentum.                                 | Correct                                                                              | `docs/WHITEPAPER.md:142–173`; qualification: external forces can change system momentum.                                             |
| A block represents one global tick in box mode.                                                         | Correct                                                                              | `docs/WHITEPAPER.md:116–134`                                                                                                         |
| Cone-mode blocks group verified regional claims.                                                        | Correct as design                                                                    | `docs/WHITEPAPER.md:123–134`; avoid implying that a complete distributed cone-ledger network is deployed.                            |
| A seed reproducibly determines the initial state.                                                       | Correct                                                                              | `docs/WHITEPAPER.md:25–34`                                                                                                           |
| The past light cone bounds which cells can affect an observation.                                       | Correct                                                                              | `docs/WHITEPAPER.md:88–95,123–134`                                                                                                   |
| The computational propagation limit is distinct from measured wave speed.                               | Correct                                                                              | `docs/WHITEPAPER.md:88–95`                                                                                                           |
| Workers can contribute useful physics calculations, subject to audits.                                  | Correct as design                                                                    | `docs/WHITEPAPER.md:69–82`; deployment across independent machines remains unverified.                                               |
| Independent implementations reproduce classical ledger fingerprints.                                    | Correct as reported                                                                  | `docs/WHITEPAPER.md:39–47`; implementation-specific scope belongs in Appendix E.                                                     |
| A browser-based explorer exists.                                                                        | Correct                                                                              | `docs/WHITEPAPER.md:39–47`                                                                                                           |
| The system has demonstrated quantum computational advantage.                                            | Wrong if implied                                                                     | `docs/WHITEPAPER.md:192–243` explicitly disclaims quantum advantage. Gemini itself correctly disclaims it.                           |
| The quantum block has been demonstrated with real hardware counts.                                      | Wrong if implied                                                                     | `docs/WHITEPAPER.md:39–47,196–243`; quantum-block chain tests use synthetic evidence.                                                |
| The Schwinger hardware experiment is frozen and pending.                                                | Correct at pinned state                                                              | `docs/WHITEPAPER.md:229–243`                                                                                                         |
| Four benefits of the ledger: verification, distributed computation, provenance and teaching.            | Correct as design rationale                                                          | `docs/WHITEPAPER.md:69–82`                                                                                                           |
| Every experiment is permanently recorded.                                                               | Unsupported as an unconditional operational guarantee                                | `docs/WHITEPAPER.md:69–82`; repository commitments and experiment records exist, but universal permanent storage is not established. |
| A normal simulation with hashes can also provide reproducibility and verification.                      | Correct                                                                              | `docs/WHITEPAPER.md:69–82`                                                                                                           |
| The lattice uses integer coordinates and unit ticks.                                                    | Correct                                                                              | `docs/WHITEPAPER.md:88–95`                                                                                                           |
| Maximum propagation is one neighboring-cell step per tick.                                              | Correct for the specified local model                                                | `docs/WHITEPAPER.md:88–95`                                                                                                           |
| The project has established a physical speed of light equal to one cell per tick.                       | Wrong if interpreted physically                                                      | `docs/WHITEPAPER.md:88–95`; this is a computational bound, not a measurement of nature.                                              |
| Hexagonal geometry reduces low-order directional artifacts.                                             | Correct                                                                              | `docs/WHITEPAPER.md:88–95,142–153`                                                                                                   |
| Cell addresses are deterministic and keyless.                                                           | Correct as architecture                                                              | `docs/WHITEPAPER.md:97–102`                                                                                                          |
| Each velocity channel has occupancy 0 or 1.                                                             | Correct                                                                              | `docs/WHITEPAPER.md:97–102,142–146`                                                                                                  |
| Field values use scaled integers.                                                                       | Correct as specified representation                                                  | `docs/WHITEPAPER.md:97–102`                                                                                                          |
| Observer home cells derive from public keys.                                                            | Correct as proposed design                                                           | `docs/WHITEPAPER.md:104–114`; **not evidence that observer accounts are implemented.**                                               |
| Observer accounts already let users sign rendering requests and earn credit.                            | Unsupported as deployed functionality                                                | `docs/WHITEPAPER.md:39–47,104–114`; observer accounts are explicitly listed as open.                                                 |
| Key grinding must not grant authority over nearby cells.                                                | Correct as security requirement                                                      | `docs/WHITEPAPER.md:104–114`                                                                                                         |
| Box-mode blocks contain parent hashes, state roots and audit metadata.                                  | Correct as specification                                                             | `docs/WHITEPAPER.md:116–121`                                                                                                         |
| Cone mode uses a seed-defined unbounded lattice.                                                        | Correct as mathematical design                                                       | `docs/WHITEPAPER.md:123–134`                                                                                                         |
| Cone claims include Merkle commitments for their time layers.                                           | Correct as specified                                                                 | `docs/WHITEPAPER.md:123–134`; distinguish the protocol description from full production deployment.                                  |
| Cone and box results are bit-identical in the tested 2D implementation.                                 | Correct as reported                                                                  | `docs/WHITEPAPER.md:123–134`                                                                                                         |
| A cone can commit only selected layers to reduce hashing.                                               | Correct as an option                                                                 | `docs/WHITEPAPER.md:123–134`; auditing must account for skipped layers.                                                              |
| The model uses FHP rather than HPP.                                                                     | Correct                                                                              | `docs/WHITEPAPER.md:142–153`                                                                                                         |
| FHP has six directional channels on a hexagonal lattice.                                                | Correct                                                                              | `docs/WHITEPAPER.md:142–153`                                                                                                         |
| A tick consists of collision and streaming.                                                             | Correct                                                                              | `docs/WHITEPAPER.md:142–146`                                                                                                         |
| Collisions conserve particle number and momentum.                                                       | Correct                                                                              | `docs/WHITEPAPER.md:142–153`                                                                                                         |
| Large-scale FHP behavior approximates fluid dynamics.                                                   | Correct with limitations                                                             | `docs/WHITEPAPER.md:142–153`; do not imply exact Navier–Stokes behavior at every scale.                                              |
| Sound speed is approximately 0.707 cells/tick.                                                          | Correct as reported                                                                  | `docs/WHITEPAPER.md:154–155`; more precise value appears in section 9.5.                                                             |
| Directional spread is approximately 0.25%.                                                              | Correct as reported                                                                  | `docs/WHITEPAPER.md:154`; section 9.5 reports the underlying comparison.                                                             |
| Measured viscosity exceeds the Boltzmann estimate by approximately 6%.                                  | Correct as reported                                                                  | `docs/WHITEPAPER.md:155`; the explanation remains open.                                                                              |
| Direction-dependent viscosity matched the registered calculation.                                       | Correct as reported                                                                  | `docs/WHITEPAPER.md:156`                                                                                                             |
| Channel-flow viscosity agreed with shear-wave viscosity after a failed batch.                           | Correct as reported                                                                  | `docs/WHITEPAPER.md:157`                                                                                                             |
| Three staggered-momentum quantities were tested.                                                        | Correct as reported                                                                  | `docs/WHITEPAPER.md:158`                                                                                                             |
| Those lattice artifacts are harmless in every possible experiment.                                      | Unsupported                                                                          | `docs/WHITEPAPER.md:158`; the reported tests do not establish universal harmlessness.                                                |
| A fixed-box long-time stress tail was observed.                                                         | Correct as reported                                                                  | `docs/WHITEPAPER.md:159`                                                                                                             |
| The stress-memory theory is validated for box-size dependence.                                          | Wrong                                                                                | `docs/WHITEPAPER.md:165–166`; the registered box-size prediction failed.                                                             |
| Ledger forcing passed conservation and tampering checks.                                                | Correct as reported                                                                  | `docs/WHITEPAPER.md:160`                                                                                                             |
| Smooth flow past a disc was demonstrated.                                                               | Correct as reported                                                                  | `docs/WHITEPAPER.md:161`; turbulent vortex streets remain open.                                                                      |
| Predicted viscosity growth with wavelength failed.                                                      | Correct                                                                              | `docs/WHITEPAPER.md:165`                                                                                                             |
| Predicted box-size scaling of stress memory failed.                                                     | Correct                                                                              | `docs/WHITEPAPER.md:166`                                                                                                             |
| The discrepancy was roughly one-half to two-thirds of prediction.                                       | Correct as approximate summary                                                       | `docs/WHITEPAPER.md:166`; individual experimental uncertainties should remain in Appendix E.                                         |
| A 24-direction 3D lattice-gas approach is planned.                                                      | Correct as proposal                                                                  | `docs/WHITEPAPER.md:170,183–187`                                                                                                     |
| Full 3D fluid physics has been implemented and validated.                                               | Wrong                                                                                | `docs/WHITEPAPER.md:170,183–187`; explicitly open.                                                                                   |
| The hexagonal coordinate system permits exact integer movement and momentum accounting.                 | Correct                                                                              | `docs/WHITEPAPER.md:174–181`                                                                                                         |
| Two head-on particles can scatter into two rotated alternatives.                                        | Correct                                                                              | `docs/WHITEPAPER.md:174–181`                                                                                                         |
| Collision tie-breaking is reproducible from a seeded hash.                                              | Correct                                                                              | `docs/WHITEPAPER.md:174–181`                                                                                                         |
| A single-cell audit can be performed in microseconds.                                                   | Correct as a reported performance characterization, not a hardware-independent bound | `docs/WHITEPAPER.md:177–181`                                                                                                         |
| Electromagnetism has only a limited 1D numerical demonstration.                                         | Correct                                                                              | `docs/WHITEPAPER.md:183–187`                                                                                                         |
| The 1D rounding experiment maintained energy within about 0.1% over 100,000 ticks.                      | Correct as reported                                                                  | `docs/WHITEPAPER.md:183–187`                                                                                                         |
| Realistic gravity and electromagnetism are built into the ledger.                                       | Wrong                                                                                | `docs/WHITEPAPER.md:183–187`                                                                                                         |
| Five quantum-chain designs were tested.                                                                 | Correct as reported                                                                  | `docs/WHITEPAPER.md:196–213`                                                                                                         |
| Chain 1 allowed selection of all six possible successor states.                                         | Correct as reported                                                                  | `docs/WHITEPAPER.md:202–208`                                                                                                         |
| Chain 2: ten retries raised a target share from 0.2225 to 0.9385.                                       | Correct as reported                                                                  | `docs/WHITEPAPER.md:204`                                                                                                             |
| Chain 3: sixteen candidates raised the target share from 0.250 to 0.9925.                               | Correct as reported                                                                  | `docs/WHITEPAPER.md:205`                                                                                                             |
| Chain 4: sixteen submissions raised the target share from 0.205 to 0.970.                               | Correct as reported                                                                  | `docs/WHITEPAPER.md:206`                                                                                                             |
| Chain 5: sixteen late schedules raised the target share from 0.2230 to 0.9820.                          | Correct as reported                                                                  | `docs/WHITEPAPER.md:207`                                                                                                             |
| Chain 5 removes measurement-supplier influence under the fixed-schedule test.                           | Correct within tested assumptions                                                    | `docs/WHITEPAPER.md:209–213`                                                                                                         |
| Chain 5 eliminates every possible form of outcome manipulation.                                         | Wrong                                                                                | `docs/WHITEPAPER.md:207–213`; late schedule selection remains exploitable.                                                           |
| A `VERIFIED` label means the measurement determined the next physical state.                            | Wrong                                                                                | `docs/WHITEPAPER.md:209–213`; measurement evidence and state selection are separated.                                                |
| A `VERIFIED` sample is representative of all quantum outcomes.                                          | Wrong                                                                                | `docs/WHITEPAPER.md:211`; selective reporting remains possible.                                                                      |
| Strict registration depends on external time evidence.                                                  | Correct as qualified                                                                 | `docs/WHITEPAPER.md:211`; do not equate a self-reported timestamp with independently authenticated time.                             |
| The quantum walk passed position-distribution checks on Fez and Kingston.                               | Correct as reported                                                                  | `docs/WHITEPAPER.md:215–219`                                                                                                         |
| Position-distribution success proves phase coherence.                                                   | Wrong                                                                                | `docs/WHITEPAPER.md:215–223`; a separate interference-sensitive test is needed.                                                      |
| Interference test passed on Fez and failed on Kingston.                                                 | Correct as reported                                                                  | `docs/WHITEPAPER.md:221–227`                                                                                                         |
| Kingston showed no interference whatsoever.                                                             | Wrong                                                                                | `docs/WHITEPAPER.md:221–227`; the measured result failed the acceptance rule, which is different.                                    |
| The Schwinger model concerns charged matter and electric fields in 1D.                                  | Correct                                                                              | `docs/WHITEPAPER.md:229–233`                                                                                                         |
| Simulated-hardware rehearsals passed with thin margins.                                                 | Correct as reported                                                                  | `docs/WHITEPAPER.md:229–233`                                                                                                         |
| The real Schwinger hardware run was completed.                                                          | Wrong                                                                                | `docs/WHITEPAPER.md:229–233`; pending at the pinned revision.                                                                        |
| Quantum hardware measurements determine the current quantum-block successor.                            | Wrong                                                                                | `docs/WHITEPAPER.md:235–243`; the current design separates these roles.                                                              |
| Fungible fluid balances and optional individually labeled tracers are distinct concepts.                | Correct                                                                              | `docs/WHITEPAPER.md:244–249`                                                                                                         |
| A tracer has an intrinsic physical identity fixed by FHP collision rules.                               | Wrong                                                                                | `docs/WHITEPAPER.md:244–249`; its identity is an optional labeling convention.                                                       |

### **A2. Principal corrections**

Gemini's rewrite is generally faithful to the existing v1.0.8 white paper. The main risk is not fabricated numerical results; it is language that makes a **specified capability sound like an implemented capability**, or makes a **conditional experimental finding sound universal**.

The corrections that matter most are:

1. Make observer accounts explicitly proposed, not implemented.
2. Describe distributed auditing and cone-mode commitments without suggesting an operational multi-machine network.
3. Replace absolute language about permanent provenance with tamper-evident, retained records.
4. Keep the fixed-box stress-tail observation separate from the failed box-size scaling prediction.
5. Keep the quantum-chain numerical attacks labeled as software experiments using synthetic evidence.
6. Make the Chain 5 fixed-schedule assumption explicit whenever stating zero measured steering advantage.
7. Distinguish successful quantum distribution tests from successful interference tests.
8. Avoid implying that the frozen Schwinger experiment has already been executed on hardware.

The corrected draft follows.

## **Part B — Corrected white paper, sections 1–4**

FILE: docs/drafts/WP_Sections1-4_v1.0.9_draft.md

```

# Ledger Universe: Building a Universe One Rule at a Time

An educational physics simulator in which space is represented by accounts, matter by balances, and time by changes that other computers can verify.

**Draft:** White paper sections 1–4, v1.0.9  
**Evidence baseline:** Simulation Theory, commit `6e757213c946fc4cd5266770b65a17a6a826f279`  
**Status:** Fact-checked editorial draft; not an independently executed scientific replication.

## 1. The idea in one page

What would happen if we built a simulated universe using some of the ideas behind a blockchain?

A blockchain is a record book in which entries are linked using cryptographic fingerprints. Those fingerprints make unauthorized changes detectable.

Our project, Ledger Universe, uses a similar idea to make a small simulated world whose physical rules, calculations, and history can be examined.

The starting observation is simple: in our universe, information does not travel instantaneously. Distant events cannot immediately affect one another.

A computer simulation can reproduce this kind of locality by letting each part of its world interact only with nearby parts.

Ledger Universe explores what happens when we combine that local physics with a verifiable computational record.

**This project does not claim that our universe is a computer simulation.**

### How to read this paper

You do not need programming or advanced physics to understand the main ideas.

A few terms are useful:

- **Cell:** One location in the simulated world.
- **Account:** The record of what exists at that location.
- **Balance:** A numerical quantity stored in an account.
- **Tick:** One step of simulated time.
- **Block:** A recorded step or collection of verified claims about the simulation.
- **Seed:** A starting value that reproducibly determines an initial state.
- **Hash:** A cryptographic fingerprint of data.
- **Contract:** A rule governing how the simulated state may change.
- **Light cone:** The collection of earlier places and times that could influence a particular event.

Throughout the paper, we distinguish five statuses:

**Demonstrated:** Tested in the specified environment.

**Registered failure:** A prediction and its test were fixed in advance, and the result did not satisfy the prediction.

**Simulation-only:** Tested in software or a modeled environment, not demonstrated in the corresponding real-world deployment.

**Frozen:** The experimental procedure is fixed, but its result is pending.

**Open:** Not yet established or implemented.

A proposed possibility that has not been demonstrated is labeled **[Speculative]**.

### How the simulated universe works

**Space consists of accounts.**

Imagine a regular grid. Each cell has an address and contains information about the matter at that location.

These are not cryptocurrency wallets owned by people. They are records controlled by the simulation's rules.

**Matter consists of balances.**

In the implemented fluid model, each cell records whether particles are present in particular directions of motion.

Those records are integers, so the same rules can be replayed without disagreements caused by floating-point rounding.

**Physical laws are local rules.**

Particles move between neighboring cells and collide according to specified rules.

These rules determine what changes from one tick to the next.

**Time advances in steps.**

The simplest simulation updates a finite grid one tick at a time.

A cryptographic fingerprint commits to the calculated state, allowing another implementation to check the result.

A second approach computes only the region needed to answer a particular question.

**Information has a computational speed limit.**

If an update depends only on neighboring cells, an event cannot influence arbitrarily distant locations in one tick.

This produces a past light cone: the set of earlier locations that could affect an observation.

The maximum propagation distance permitted by the grid is not the same as the measured speed of a simulated sound wave.

**The world can be computed on demand.**

A reproducible seed defines the starting conditions.

Instead of updating every cell in an enormous world, a renderer can work backward from a requested observation and calculate the earlier cells that could have influenced it.

This can reduce work, but it does not make arbitrary long-duration calculations free.

**Computing physics can become useful work.**

In the proposed distributed system, workers calculate parts of the simulation.

Other participants can audit selected calculations, and an economic system can reward valid work or penalize detectable dishonesty.

The project has tested relevant mechanisms in simulations and between processes on one machine.

An independently deployed, adversarial, multi-machine network has not been demonstrated.

**Quantum processors may eventually contribute.**

Quantum computers can execute certain physical models, and their measurement distributions can be compared with theoretical predictions.

The project has performed small experiments on real IBM quantum hardware.

Its quantum-block chain, however, has been tested with synthetic measurement evidence. No quantum computational advantage or fully hardware-attested quantum block has been demonstrated.

### What has been built?

The classical part of the project includes an integer-based lattice-gas simulator, reproducible ledger records, independent implementations, fluid experiments, local forcing rules, and a browser explorer.

The project has also demonstrated that a requested region can be computed without evolving the entire simulated world.

Its fluid experiments include both successes and registered failures.

The measured sound speed and several directional properties agreed with predictions. Other predictions, including viscosity growth with wavelength and the dependence of long-time stress correlations on box size, failed their registered tests.

The quantum experiments include position-distribution tests that passed on two IBM processors and a more demanding interference-sensitive test that passed on one processor but failed on another.

The quantum-block software has undergone multiple adversarial redesigns. Its current design deliberately prevents supplied measurement counts from determining the next physical state.

The following remain open or pending:

- An independent distributed deployment.
- A complete 3D fluid simulation.
- Realistic electromagnetism and gravity.
- Large GPU-based fluid demonstrations.
- Implemented observer accounts.
- The frozen Schwinger hardware experiment.
- A quantum-block hardware run with independently auditable provenance.
- A secure mechanism by which genuine quantum measurements could determine the successor state.

### Why build it?

The immediate goal is a reproducible, understandable physics simulator.

A learner should be able to inspect the rules, change the starting conditions, repeat an experiment, and understand why the result succeeded or failed.

The longer-term goal is to investigate whether independent computers can perform useful physics calculations under a shared verification protocol.

The ledger does not make the physical model more accurate.

Its purpose is to make calculations, commitments, experimental history, and verification rules explicit.

The remaining sections explain the architecture, the scientific results, and the limitations.

Technical details and experimental evidence belong in the appendices.

---

## 2. Why a ledger at all?

A physics simulation does not need a blockchain.

A normal computer program can calculate particle motion, store checkpoints, and reproduce experiments.

So what might a ledger contribute?

### 2.1 Verifiability

A cryptographic hash summarizes a calculated state.

If the underlying state changes, the hash will ordinarily change too.

A second implementation can replay the calculation and compare its result with the recorded commitment.

A Merkle tree can also provide compact evidence about a selected part of a larger committed state.

These techniques do not require cryptocurrency.

### 2.2 Distributed computation

[Speculative — deployment goal]

If many computers are to help simulate the same universe, the system needs rules for deciding whose calculations to accept.

Workers could submit commitments to their results.

Auditors could then recalculate selected regions and compare the answers.

Dishonest work might be detected and penalized.

However, spot-checking is probabilistic. It does not guarantee that every incorrect calculation will be discovered.

The project has tested several auditing and settlement mechanisms, including attacks that exploit their assumptions.

These tests do not yet establish the security of an independently deployed network.

### 2.3 Provenance

A recorded experiment can identify its seed, rule set, implementation version, and resulting state.

That makes it easier to reproduce a result and detect later changes.

A retained, authenticated record provides evidence of what was committed.

It does not guarantee that every experiment was recorded, that all records will be stored forever, or that the original input was truthful.

### 2.4 Education

Accounts, balances, transactions, and contracts provide a familiar way to explain unfamiliar physics.

A cell is an account.

A particle occupation is a balance.

A movement or collision is a state transition.

A physical law is a rule that determines which transitions are permitted.

This is an analogy, not a claim that ordinary financial blockchains obey the same physical laws.

### 2.5 What the ledger does not do

The ledger does not automatically improve numerical accuracy.

It does not make dishonest computation impossible.

It does not make a classical computer capable of efficiently simulating every quantum system.

It does not prove that the physical universe is computational.

Its value is in explicit, reproducible rules and the possibility of sharing verifiable work.

---

## 3. Space, time and accounts

The basic picture is a grid of locations evolving in discrete steps.

There are two important ways to calculate its history.

**Box mode** advances a finite grid.

**Cone mode** calculates only the earlier region that could influence a requested observation.

### 3.1 The lattice

A lattice is a regular arrangement of cells.

The model uses integer coordinates and discrete ticks.

For its local update rule, the maximum influence propagates by one neighboring-cell step per tick.

We can call that computational limit c = 1 in lattice units.

This is a property of the model, not a measured value of the speed of light in nature.

The implemented fluid model uses a hexagonal arrangement of neighboring cells.

Why hexagons?

A square grid favors certain directions. That can create artificial effects when particles move or collide.

A hexagonal lattice has better low-order directional symmetry for the fluid model.

It does not possess perfect rotational symmetry at every scale.

Directional differences must still be measured.

### 3.2 Cell accounts

Each location has an address derived deterministically from its coordinates.

The cell is not controlled by a person's private key.

Its state changes only according to the simulation rules.

In the lattice-gas model, a cell has six directional particle channels.

Each channel is either occupied or empty.

Additional field quantities can be represented using scaled integers.

This permits exact integer bookkeeping for the implemented rules.

It does not mean that every possible physical quantity can be represented exactly with a finite integer.

### 3.3 Where do people's keys fit?

**Status: proposed observer-account design, not implemented functionality.**

A public key is an identifier that can be shared.

A private key is a secret used to authorize actions.

A seed phrase is a secret recovery mechanism.

The proposal is to derive an observer's home location from their public key, never from a private key or seed phrase.

An observer might eventually be able to request a view of a region, authorize experiments, or receive rewards for verified work.

Those capabilities should not be confused with the existing keyless cell-account implementation.

There is also a security consideration.

Someone can generate many public keys until one maps to a desirable location.

Therefore, an observer's location must not confer privileged control over nearby physical cells.

That remains a design requirement.

### 3.4 Time

In box mode, each global tick produces a new simulated state.

The ledger specification associates this transition with information such as:

- The previous block's fingerprint.
- The tick number.
- The rules used.
- The resulting state commitment.
- Relevant worker commitments and audit records.

A state commitment is not the same as storing a complete copy of every cell.

Unchanged information may be represented without rewriting it in full.

### 3.5 Box mode and cone mode

**Box mode**

Imagine a small simulated aquarium.

The program updates every cell at each tick.

This is straightforward to understand, replay, and audit.

The disadvantage is that the entire grid must be evolved, even if we only want to inspect one small area.

**Cone mode**

Now imagine asking what happened at one particular location after a thousand ticks.

Because information moves locally, only a bounded region of earlier events could have affected that location.

A cone renderer can calculate those earlier events rather than the entire universe.

The initial state is defined reproducibly from the seed.

The cone protocol specifies commitments to its time layers so selected calculations can be audited.

The implemented 2D calculations have been checked against corresponding full-box results for bit-exact agreement.

That does not establish a complete production network for publishing, storing, and independently auditing arbitrary cone claims.

**Worked example**

Suppose you want to know the temperature at one park bench at 5 PM.

Box mode resembles calculating the temperature everywhere in the city, minute by minute.

Cone mode resembles tracing only the earlier locations that could have affected that bench.

The second approach can save computation when the region of influence is much smaller than the entire world.

For sufficiently distant future observations, however, the past cone can become large.

Computational savings depend on the requested region, elapsed time, and implementation.

---

## 4. Tokens: what matter is made of

The project begins with a simple form of physics whose rules can be checked exactly.

It then investigates more complicated physical models.

These levels are not all equally developed.

The fluid model is implemented and experimentally tested.

Realistic light and gravity remain open.

Small quantum experiments have run on hardware, while the quantum-block protocol itself remains a software research system.

### 4.1 Level 1: lattice-gas tokens

Imagine a tiny particle traveling from one grid cell to another.

Each cell records which directions contain particles.

A tick has two steps.

**Collision:** Particles already in a cell change their directions according to local rules.

**Streaming:** The particles move to neighboring cells in their assigned directions.

The rules conserve particle number and momentum during ordinary collisions.

When external forces or obstacles act, their momentum transfers must be included in the accounting.

The implemented model is based on FHP, named after Frisch, Hasslacher, and Pomeau.

It uses a hexagonal lattice with six moving directions.

An earlier square-grid model, HPP, has undesirable directional artifacts and additional conserved quantities.

FHP provides a better starting point for approximating fluid behavior.

When many particles are averaged together, the model can reproduce aspects of continuous fluid motion.

It is still a discrete model with statistical noise, directional artifacts, and limitations.

#### What matched the predictions?

**Sound speed and direction — demonstrated**

The measured sound speed was approximately 0.707 cells per tick.

The directional spread was approximately one quarter of one percent in the reported experiment.

These results agreed with the relevant predictions within the registered acceptance criteria.

**Viscosity — demonstrated, with an unexplained excess**

Viscosity describes a fluid's resistance to flow.

The measured value was approximately 6% above the simple Boltzmann prediction.

This was within the experiment's allowed tolerance.

The origin of that excess remains unresolved.

**Directional viscosity — demonstrated**

The experiment found direction-dependent behavior consistent with the tested calculation.

This does not imply exact rotational symmetry.

**Channel flow — demonstrated after a failed test**

The project measured viscosity using flow through a channel and compared it with measurements from decaying waves.

An initial registered batch failed.

A subsequent registered run produced agreement within its specified criteria.

Both outcomes belong in the record.

**Staggered momentum — demonstrated within tested conditions**

The lattice has additional alternating conserved quantities.

Three such quantities were tested against predictions.

The results matched the registered tests.

This does not establish that those artifacts are harmless under every possible condition.

**Long-time stress memory — partially demonstrated**

Fluid correlations can decay slowly because large-scale motions retain information about earlier states.

The project observed a slow stress correlation in a fixed box.

Its amplitude was consistent with the tested prediction within statistical uncertainty.

However, the separate prediction for how that correlation changes with box size failed.

A successful fixed-box observation must not be presented as validation of the entire theory.

**Body forcing — demonstrated**

A reproducible local forcing rule applies momentum to the fluid.

The ledger checks the momentum accounting.

Tests also rejected manipulated forcing information.

**Flow around an obstacle — demonstrated for smooth flow**

The project tested flow past a disc-shaped obstacle and checked the relevant conservation accounting.

Large-scale turbulent vortex streets remain an open goal.

#### What failed?

**Viscosity growth with wavelength — registered failure**

The measured viscosity did not continue increasing at the predicted rate as the tested wavelength increased.

The prediction was not confirmed.

**Stress-memory dependence on box size — registered failure**

The observed box-size behavior was substantially below the theoretical prediction.

The discrepancy persisted when the prediction was rebuilt using independently measured simulation inputs.

This is an unresolved scientific result, not a successful validation.

#### What remains open?

Full 3D fluid simulations and large-scale GPU turbulence experiments have not yet been demonstrated in the verified ledger.

Proposed approaches include a 24-direction lattice-gas model and an integer-accounted lattice Boltzmann method.

### 4.1.1 One tick, worked example

Consider two particles approaching one another from opposite directions.

Their total momentum is zero.

A permitted collision redirects them into one of two alternative outgoing pairs.

A deterministic hash-based choice selects the alternative.

The particles then stream to neighboring cells.

Because the collision rules and random-choice mechanism are specified, another implementation can reproduce the transition.

An auditor can check the inputs, collision result, and relevant neighboring cells.

The essential idea is that the calculation can be repeated without trusting the worker who first performed it.

### 4.2 Not built yet: 3D fluids, light and gravity

**Status: open, with limited preliminary demonstrations.**

The project has not implemented a verified realistic 3D fluid, electromagnetic, or gravitational universe.

Two approaches to 3D fluid modeling are proposed:

- A 24-direction lattice-gas model.
- A lattice Boltzmann model using integer arithmetic and carefully accounted rounding.

Electromagnetism has a limited one-dimensional numerical experiment.

In the reported rounding test, energy remained within approximately 0.1% over 100,000 ticks.

That result is not evidence of a complete electromagnetic simulation.

A separate integer-based light model and a weak-field Newtonian gravity demonstration remain planned.

These models would be educational approximations, not demonstrations of general relativity or a complete theory of nature.

### 4.3 Level 3: quantum tokens

Quantum mechanics describes systems whose possible outcomes can interfere with one another.

The project investigates whether small quantum calculations can become verifiable parts of a simulated universe.

There are two separate questions.

First, can a quantum processor produce measurement distributions consistent with a registered physical model?

Second, can those measurements safely determine the next state of a shared ledger without giving the measurement supplier an opportunity to manipulate the outcome?

The first question has been tested on small real quantum processors.

The second remains unresolved.

#### 4.3.1 What is a quantum block?

Imagine a small region containing charged particles and an electric field.

Quantum theory assigns probabilities to the possible results of its evolution.

A quantum block records evidence about such a calculation and associates that evidence with a simulated step.

The challenge is preventing manipulation.

A supplier might generate many acceptable measurement sets, choose a favorable one, cancel an unfavorable attempt, or delay submission.

The project has tested five successive chain designs.

| Design | Tested weakness | Reported result |
|---|---|---|
| Chain 1 | A supplier could construct acceptable measurements that selected any of six states. | All six states selectable |
| Chain 2 | Measurement selection and retry behavior remained exploitable. | Ten retries: 0.2225 to 0.9385 |
| Chain 3 | A submission could falsely appear to have been registered earlier. | Sixteen candidates: 0.250 to 0.9925 |
| Chain 4 | Several genuine receipts could be obtained, with only the favorable one published. | Sixteen submissions: 0.205 to 0.970 |
| Chain 5 | A schedule could be selected after the relevant public randomness became known. | Sixteen schedules: 0.2230 to 0.9820 |

These are results of adversarial software experiments, not demonstrations of attacks against a live hardware-backed production chain.

**What changed in Chain 5?**

Chain 5 separates two decisions.

The next physical state is selected using the registered reference probabilities and public randomness.

The supplied quantum measurements are evaluated as evidence.

Under a fixed schedule, the tested measurement-supplier attacks produced no change in the physical successor distribution.

A block can be labeled `VERIFIED` when its submitted evidence passes the relevant checks.

That label does not mean the submitted measurements selected the successor state.

This removes the tested measurement-supplier steering mechanisms under the fixed-schedule assumptions.

It does not eliminate every possible attack.

The schedule must be fixed before the relevant randomness becomes known.

The beacon and its authentication must be handled correctly.

Missing beacon values require a defined protocol response.

Selective reporting can also make the set of verified blocks unrepresentative of all outcomes.

The strict registration layer is intended to enforce important ordering requirements, but its guarantees depend on authentic external time and randomness evidence.

**Current status: software research, not a demonstrated hardware-backed quantum block.**

#### Worked example: why retries matter

Imagine a game in which a player may secretly roll a die several times and publish only the roll they prefer.

The published roll might look perfectly ordinary.

The problem is not the roll itself. It is the hidden opportunity to choose among several outcomes.

The quantum-chain tests exposed analogous selection mechanisms.

Chain 5 addresses the tested measurement-selection problem by separating the physical successor from the submitted measurement evidence.

The remaining schedule-selection vulnerability illustrates why public randomness alone is not enough: the schedule for consuming that randomness must also be fixed in advance.

#### The quantum walk: does a quantum particle spread differently?

An ordinary random walker moves according to classical probabilities.

A quantum walker's possible paths can reinforce or cancel one another through interference.

The project ran registered position-distribution experiments on IBM Fez and IBM Kingston.

Both passed their reported position-distribution criteria.

This establishes agreement with the registered probability distributions under the tested conditions.

It does not independently establish that phase-sensitive interference survived.

#### The phase-sensitive test: does interference survive?

A separate experiment was designed to detect interference more directly.

The registered test passed on IBM Fez.

It failed on IBM Kingston.

Kingston's result was not equivalent to observing no interference at all. It failed the registered acceptance rule.

That distinction matters.

A failed acceptance test is a scientific result and must remain visible.

Neither experiment demonstrates quantum computational advantage.

#### The Schwinger model: charged quantum matter

The Schwinger model describes charged particles interacting with an electric field in one spatial dimension.

The project has a registered small-system experiment intended for real quantum hardware.

Its procedure is frozen.

Simulated-hardware rehearsals passed with narrow margins.

At the pinned repository state, the real hardware execution remains pending.

A simulated rehearsal cannot be reported as a successful hardware experiment.

#### From quantum evidence to quantum state selection

The current quantum-block design records quantum measurement evidence while selecting the physical successor independently.

This is a deliberate security compromise.

It protects against the tested measurement-supplier steering mechanisms under the specified assumptions, but the measurement itself no longer chooses what happens next.

**[Speculative]** A future design might allow genuine quantum measurements to determine the next physical state while retaining resistance to selective reporting, retries, and other manipulation.

That capability has not been demonstrated.

For the detailed attack history, registration requirements, and technical limitations, see Appendix C.

### 4.4 Fungible and non-fungible matter

A fungible quantity consists of interchangeable units.

In the fluid model, the occupation balances represent identical particles governed by the same rules.

An optional tracer particle would be different.

A tracer is a label attached to a particle or trajectory so a learner can follow its apparent movement through the simulation.

It might be assigned a unique identity, making it non-fungible as a software record.

However, identical physical particles are interchangeable in the underlying model.

The tracer's identity is a bookkeeping convention, not a new physical law.

---

**End of corrected sections 1–4.**

**Editorial scope:** This draft deliberately keeps the detailed experimental tables, numerical uncertainty definitions, attack reproductions, and implementation-level evidence in the existing appendices and run notes. It does not claim to replace them.

```

### **B1. Scores for the corrected text**

Accuracy

# **9.0/10**

Newcomer clarity

# **9.2/10**

Honesty

# **9.5/10**

These are editorial judgments, not experimentally calibrated scores. Accuracy is limited by reliance on the repository's recorded results rather than independent reruns of every experiment. Clarity benefits from keeping technical proof details in the appendices. Honesty is strongest where failed predictions and unimplemented capabilities are stated explicitly.

## **Part C — Gemini quantum-attestation research note**

**Document reviewed:** `RESEARCH_QuantumAttestation_v0.1_Gemini_2026-12-17`\
**Source:** Google Drive, `Simulation Theory – AI Collaboration / 04_Research_Notes`

### **C1. Certified quantum randomness**

The principal research paper is real: [Certified randomness using a trapped-ion quantum processor](https://arxiv.org/abs/2503.20498?utm_source=chatgpt.com).

Its abstract confirms a 56-qubit Quantinuum H2-1 demonstration, classical verification using approximately \\(1.1\times10^{18}\\) floating-point operations per second across multiple supercomputers, and 71,313 certified entropy bits under restricted-adversary assumptions.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

arxiv.org



| Numbered or quantitative claim                                                                    | Verdict                                                  | Source and qualification                                                                                                                                                                                         |
| ------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| March 2025 publication of the certified-randomness experiment                                     | Correct                                                  | [arXiv:2503.20498](https://arxiv.org/abs/2503.20498?utm_source=chatgpt.com), submitted March 26, 2025.                                                                                                           |
| Quantinuum H2, 56 qubits                                                                          | Correct                                                  | Same paper; specifically H2-1.                                                                                                                                                                                   |
| First experimental end-to-end certified randomness demonstration                                  | Unsupported as an unrestricted historical priority claim | The paper demonstrates certified randomness, but priority over every preceding protocol requires a narrower definition and literature comparison.                                                                |
| 1,993 batches and 60,952 circuits                                                                 | Unsupported by the material verified here                | The abstract does not establish these figures; the full paper's experimental accounting must be checked before reuse.                                                                                            |
| 984 successful batches and 30,010 samples                                                         | Unsupported by the material verified here                | Requires full-text table or supplementary evidence.                                                                                                                                                              |
| 64,652 seconds and 2.154 seconds per sample                                                       | Unsupported by the material verified here                | The arithmetic is consistent with 30,010 samples, but that does not independently verify either input.                                                                                                           |
| \\(Q\_{\min}=1,297\\) at soundness \\(10^{-6}\\)                                                  | Unsupported by the material verified here                | Requires the paper's precise theorem, assumptions, and experimental table.                                                                                                                                       |
| 71,313 certified entropy bits                                                                     | Correct with qualifications                              | [arXiv:2503.20498](https://arxiv.org/abs/2503.20498?utm_source=chatgpt.com); depends on restricted-adversary and additional assumptions.                                                                         |
| Classical verification used major supercomputing resources                                        | Correct                                                  | Same paper, abstract.                                                                                                                                                                                            |
| Classical verification sustained approximately 1.1 exaFLOP/s                                      | Correct                                                  | Same paper, abstract.                                                                                                                                                                                            |
| The protocol proves execution by a particular physical QPU serial number                          | Wrong                                                    | It certifies randomness under a computational security model, not device identity.                                                                                                                               |
| A laptop can cheaply reproduce the full experiment's classical verification                       | Wrong                                                    | The published experiment used substantial supercomputing resources.                                                                                                                                              |
| A 2025 follow-up demonstrated randomness amplification with approximately 276–280 two-qubit gates | Unsupported pending primary-paper verification           | [arXiv:2511.03686](https://arxiv.org/abs/2511.03686?utm_source=chatgpt.com) is the cited identifier; the specific gate counts and claimed experimental result were not independently established in this review. |

**Correction:** Do not treat certified randomness as equivalent to hardware provenance. The two establish different properties.

### **C2. Cloud quantum-provider attestation**

| Claim                                                                                   | Verdict                             | Source / qualification                                                                                                                                                |
| --------------------------------------------------------------------------------------- | ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AWS Braket assigns quantum task identifiers and stores task results in S3               | Correct                             | [AWS Braket Developer Guide](https://docs.aws.amazon.com/braket/latest/developerguide/braket-how-it-works.html?utm_source=chatgpt.com)                                |
| AWS provides CloudTrail-based API auditing                                              | Correct                             | [AWS Braket logging and monitoring](https://docs.aws.amazon.com/braket/latest/developerguide/security-logging-monitoring.html?utm_source=chatgpt.com)                 |
| CloudTrail is a public, independent proof that particular quantum measurements occurred | Wrong                               | CloudTrail is an AWS audit mechanism, not a public physical-execution certificate.                                                                                    |
| IonQ exposes job identifiers and lifecycle information                                  | Correct                             | [IonQ Jobs API](https://docs.ionq.com/api-reference/v0.3/jobs?utm_source=chatgpt.com)                                                                                 |
| IonQ publicly signs every measurement histogram for third-party verification            | Unsupported                         | The cited job API does not establish such a guarantee.                                                                                                                |
| Quantinuum provides authenticated job-management functionality                          | Correct                             | [Quantinuum documentation](https://docs.quantinuum.com/?utm_source=chatgpt.com)                                                                                       |
| Quantinuum provides universally verifiable hardware-rooted execution receipts           | Unsupported                         | No qualifying receipt specification was established.                                                                                                                  |
| IBM provides job identifiers and backend metadata                                       | Correct                             | [IBM Quantum documentation](https://quantum.cloud.ibm.com/docs/?utm_source=chatgpt.com)                                                                               |
| IBM publicly signs every QPU result with a hardware-rooted key                          | Unsupported                         | No qualifying public verification scheme was established.                                                                                                             |
| No major provider offers any hardware-rooted attestation capability whatsoever          | Unsupported as a universal negative | Public documentation can establish the absence of a documented general-purpose verification workflow, but not prove that no private or specialized capability exists. |
| Provider job IDs prove a job's physical execution to an unauthenticated third party     | Wrong                               | An identifier alone is not a signed measurement receipt.                                                                                                              |
| Hardware-like noise proves a result came from a physical QPU                            | Wrong                               | Noise characteristics can be simulated; this is a plausibility check, not cryptographic provenance.                                                                   |

The note's proposed phrase **“provider-attested via account audit logs” is too strong** unless the provider actually supplies a defined attestation artifact.

A safer description is:

> Provider-reported job metadata and measurement results, retained with authenticated account records; independently hardware-attested execution not established.

### **C3. NIST Randomness Beacon 2.0**

The primary reference is [NIST Interoperable Randomness Beacons](https://csrc.nist.gov/Projects/interoperable-randomness-beacons/beacon-20?utm_source=chatgpt.com).

| Claim                                                                      | Verdict     | Source / correction                                                                               |
| -------------------------------------------------------------------------- | ----------- | ------------------------------------------------------------------------------------------------- |
| Beacon 2.0 publishes 512-bit values                                        | Correct     | NIST Beacon 2.0 documentation.                                                                    |
| Nominal cadence is 60 seconds                                              | Correct     | Same source.                                                                                      |
| Pulses are indexed, timestamped, signed and chained                        | Correct     | Same source.                                                                                      |
| Beacon 2.0 is a finalized production standard                              | Wrong       | NIST labels it a beta implementation.                                                             |
| Public randomness should not be used as a secret key                       | Correct     | Explicit NIST warning.                                                                            |
| Certificates are obtained using a certificate identifier                   | Correct     | NIST documents `/certificate/<certificateIdentifier>`.                                            |
| Certificate rotation must be handled                                       | Correct     | NIST explicitly documents certificate identification issues.                                      |
| All pulses before 1996051 simply use the old certificate                   | Wrong       | NIST identifies an anomalous range in which the referenced certificate ID is incorrect.           |
| Pulses 1925734–1996050 have an incorrect certificate reference             | Correct     | NIST notice dated October 23, 2026.                                                               |
| The certificate integrated from pulse 1996051 verifies that affected range | Correct     | Same notice.                                                                                      |
| May 17, 2024, 6:30–10 PM ET was a maintenance warning                      | Correct     | NIST notice.                                                                                      |
| An actual outage of that exact duration was confirmed                      | Unsupported | The notice says pulses *may* be unavailable; it is not proof of the duration of an actual outage. |
| All delayed pulses are guaranteed to arrive within a fixed grace period    | Unsupported | No such guarantee is established.                                                                 |

The certificate issue is especially important. A verifier that blindly trusts the certificate ID embedded in every pulse could reject valid historical pulses or handle them incorrectly. NIST's published notice must be incorporated into any historical verification policy.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://csrc.nist.gov\&sz=32)

CSRC



### **C4. drand, OpenTimestamps and Sigstore**

| Claim                                                                                         | Verdict                            | Source / correction                                                                                  |
| --------------------------------------------------------------------------------------------- | ---------------------------------- | ---------------------------------------------------------------------------------------------------- |
| drand uses distributed, publicly verifiable randomness                                        | Correct                            | [drand documentation](https://docs.drand.love/docs/overview/?utm_source=chatgpt.com)                 |
| drand uses threshold cryptography                                                             | Correct                            | [drand cryptography](https://docs.drand.love/docs/cryptography/?utm_source=chatgpt.com)              |
| No single participant can generate the beacon output under the threshold security assumptions | Correct with qualifications        | Requires a secure threshold configuration and uncompromised assumptions.                             |
| drand is unconditionally immune to withholding and bias                                       | Wrong                              | Availability, participant corruption and protocol assumptions remain relevant.                       |
| Every drand chain uses identical signature-message construction                               | Wrong                              | Chain modes and protocol versions must be distinguished.                                             |
| Verifiers should pin chain identity and public verification material                          | Correct                            | drand protocol documentation.                                                                        |
| OpenTimestamps supports Bitcoin-anchored timestamp proofs                                     | Correct                            | [OpenTimestamps](https://opentimestamps.org/?utm_source=chatgpt.com)                                 |
| Public OpenTimestamps calendars can be used without payment or registration                   | Correct                            | Same source.                                                                                         |
| A freshly generated `.ots` file is necessarily already Bitcoin-confirmed                      | Wrong                              | A pending calendar attestation may require upgrading before a Bitcoin-backed proof is available.     |
| A completed Bitcoin-backed proof can be independently checked                                 | Correct                            | Same source.                                                                                         |
| An OpenTimestamps proof guarantees the exact creation time of a document                      | Wrong                              | It establishes an existence-before bound, not the moment the document was authored.                  |
| Bitcoin confirmation is guaranteed within 1–2 hours                                           | Wrong                              | Neither mining intervals nor batching/finality are deterministic deadlines.                          |
| Rekor v1 integrated time comes from its server clock                                          | Correct                            | [Sigstore timestamps](https://docs.sigstore.dev/cosign/verifying/timestamps/?utm_source=chatgpt.com) |
| Rekor v1 integrated time is immutable because it is part of the Merkle leaf                   | Wrong                              | Sigstore explicitly states that it is not part of that leaf.                                         |
| Rekor v2 relies on RFC 3161 signed timestamps                                                 | Correct                            | Same source.                                                                                         |
| An RFC 3161 timestamp can provide independently verifiable signed time                        | Correct with trust assumptions     | Requires verification of the TSA signature, certificate chain and trust policy.                      |
| Sigstore guarantees sub-second inclusion and proof availability                               | Unsupported                        | No universal timing guarantee is established.                                                        |
| Rekor plus TSA gives zero ambiguity about clock drift                                         | Wrong                              | The verifier still relies on the TSA's clock and security assumptions.                               |
| A two-hour preregistration margin guarantees Bitcoin confirmation                             | Wrong                              | Two hours is a policy choice, not a Bitcoin consensus guarantee.                                     |
| Sigstore and OpenTimestamps can be combined                                                   | Correct as a proposed architecture | Each proof must be independently validated against the relevant deadline.                            |

Sigstore's current documentation distinguishes Rekor v1, Rekor v2, and signed timestamps rather than treating them as interchangeable.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://docs.sigstore.dev\&sz=32)

Sigstore+1



OpenTimestamps likewise distinguishes creating a timestamp request from obtaining a completed Bitcoin-backed attestation.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://opentimestamps.org\&sz=32)

opentimestamps.org



### **C5. Missing-pulse and multi-beacon recommendations**

These are proposed protocol designs, not established facts about NIST or drand.

| Proposal                                                                 | Verdict                                   | Correction                                                                                                            |
| ------------------------------------------------------------------------ | ----------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Select the first future pulse after an unavailable target                | Correct as a possible deterministic rule  | Define timeout, search order, authentication and whether the replacement pulse can be influenced by the operator.     |
| Combine NIST and drand outputs using SHA-256                             | Correct as a proposed construction        | Specify canonical encodings, domain separation and security assumptions.                                              |
| Combining two beacons is automatically unpredictable if either is honest | Unsupported as an unconditional statement | The timing of both inputs, withholding options and adaptive selection must be considered.                             |
| Mark degraded single-beacon operation                                    | Correct as an engineering proposal        | Must be preregistered and cannot silently change the security claim.                                                  |
| Emit a no-quantum-update state when required randomness is missing       | Correct as a possible safety policy       | Must define how the physical state advances and how a later quantum step is scheduled.                                |
| Missing-pulse rules alone prevent cherry-picking                         | Wrong                                     | An operator may still influence availability, timing, publication or schedule selection unless these are constrained. |

### **C6. Citation integrity**

Two references singled out in the brief deserve special attention.

| Citation                                                | Verdict                                                 | Required action                                                                                                                   |
| ------------------------------------------------------- | ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `silent.engineer`                                       | Unsupported / not verified                              | No exact article URL or relevant primary-source passage was established. Do not use it to support a security guarantee.           |
| `navigatorbuilds/elara-mesh` / “Elara Verify Reference” | Unsupported / not verified                              | Do not cite it as authoritative drand verification documentation without a resolvable source and inspection of its actual claims. |
| “Frontier Model Weight Security, 2026”                  | Unsupported as evidence for drand outages               | Replace with drand's own security model.                                                                                          |
| “RNG FLOW Whitepaper”                                   | Unsupported as the primary drand protocol specification | Prefer official drand documentation.                                                                                              |
| “Ethereum Beaconrunner”                                 | Insufficient as a protocol authority                    | Prefer Ethereum consensus specifications.                                                                                         |
| “NIST SciDay Presentation”                              | Secondary source                                        | Prefer the NIST Beacon 2.0 project and specification.                                                                             |

**Important limitation:** The research note contains descriptive citation names rather than complete URLs for several references. I did not establish that the `silent.engineer` and `navigatorbuilds/elara-mesh` references resolve to the claimed content. They should be treated as unverified, not declared definitively nonexistent.

## **Part D — Recommended disposition**

**White paper rewrite**

Ready for editorial review

The corrected sections are suitable as a candidate v1.0.9 draft, subject to final repository-level verification and normal project approval.

**Quantum-attestation research note**

Revision required

Retain it as a research draft, but do not promote its timestamp guarantees, provider-attestation assertions, or unverified numerical details into a binding contract.

The most consequential finding is that **three separate guarantees must not be collapsed into one**:

- **Preregistration:** Evidence that a specific protocol commitment existed before the relevant random values became available.
- **Beacon authentication:** Evidence that the chosen randomness was produced under the specified beacon protocol.
- **Quantum provenance:** Evidence that reported measurements genuinely originated from the claimed quantum hardware.

The first two can be addressed using cryptographic commitments, authenticated randomness and appropriately verified timestamps. The third remains a separate and harder problem.

For Simulation Theory's Chain 5, getting the first two right does not itself establish the third. Nor does it eliminate the documented selective-reporting problem. That distinction should remain explicit in the white paper and every hardware-run contract.

**Execution disclosure:** I read the pinned white paper and Gemini rewrite through the GitHub connector and read the research note through Google Drive. I did not modify the repository, save to Drive, or execute the scientific experiments. The audit checks repository-reported claims and selected primary external sources; it is not an independent reproduction of every run or a completed full-text verification of every external paper's supplementary numerical tables.
