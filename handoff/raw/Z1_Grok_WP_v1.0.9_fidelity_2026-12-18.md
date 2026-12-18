**Google Drive is accessible from here (list succeeded), but per the relayed brief I am delivering the full answer and complete files in this chat for Claude to save to Drive.**

# Fidelity review: White paper sections 1–4 draft v1.0.9

**Repo:** `https://github.com/ChapmIndustries/simulation-theory` at commit `8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2` (branch `claude/project-thread-tgsjoa`).  
**Draft under review:** `docs/drafts/WP_Sections1-4_v1.0.9_draft.md` (ChatGPT after fact-checking Gemini).  
**Published baseline:** `docs/WHITEPAPER.md` (v1.0.8).  
**ChatGPT audit:** `handoff/raw/V_WP_FactCheck_ChatGPT_2026-12-18.md`.

Clone, checkout, and status (real output):
```
Cloning into '/tmp/simulation-theory'...
Note: switching to '8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2'.
HEAD is now at 8fa23c1 Roadmap v1.4.4 (newcomer fixes), WP 1-4 v1.0.9 draft from ChatGPT, collected handoffs U V W
HEAD detached at 8fa23c1
nothing to commit, working tree clean
```

## 1. Claim-by-claim fidelity table (selected substantive claims)

| Draft line (approx.) | Claim | Verdict | Repo evidence / correction | Corrected wording (if needed) |
|----------------------|-------|---------|----------------------------|-------------------------------|
| 6 | Evidence baseline commit `6e75721…` | Overstated for this review | Review is against `8fa23c1…`; earlier commit is the fact-check pin | Update baseline note to the review commit; original draft based on earlier snapshot. |
| 113–115 | Small IBM hardware experiments performed; quantum-block chain tested only with synthetic measurement evidence; no quantum advantage or fully hardware-attested quantum block | Correct | `docs/WHITEPAPER.md` §4.3, `docs/ROADMAP.md` “Where we are today” table, run notes | Keep. |
| 125 | Measured sound speed ~0.707 cells/tick; directional spread ~0.25%; agreed within registered criteria | Correct (newcomer approx.) | `runs/2026-12-12_fhp_sound_prereg.md`: c_s = 0.7078 ± 0.0013 (theory 0.7071), spread 0.25%, OVERALL PASS; `docs/WHITEPAPER.md` Appendix A / Q1 table | Acceptable for §1/§4 newcomer text; exact figures and ± remain in appendices/run notes. |
| 125, 488–500 | Viscosity growth with wavelength and stress-memory box-size dependence failed registered tests | Correct | `docs/WHITEPAPER.md` §4.1 / Q1: logarithmic growth failed; box-difference statistics 0.61±0.31 then 0.71±0.29 / 0.57±0.38, joint p=0.003 (PR 53) | Keep; “registered failure” status is accurate. |
| 127, 637–654 | Position-distribution tests passed on IBM Fez and Kingston; phase-sensitive test passed on Fez, failed on Kingston | Correct | `docs/WHITEPAPER.md` §4.3; ROADMAP quantum row | Keep. |
| 138, 661–671 | Schwinger hardware experiment frozen / pending; simulated rehearsals passed | Correct | `docs/WHITEPAPER.md` §4.3; ROADMAP | Keep. |
| 575–583 | Five chain designs with listed steering ranges (e.g. Chain 2: 0.2225→0.9385; Chain 5: 0.2230→0.9820) | Correct | Prior run notes and WP Appendix C / ROADMAP_EVIDENCE; consistent with published history | Keep as historical adversarial software results. |
| 615 | Current status: software research, not a demonstrated hardware-backed quantum block | Correct | ROADMAP quantum-block row; QRG6 synthetic-only | Keep, then add recent software progress (see below). |
| — | Go independent checker 30/30 rejects with 150 checks; QRG6 merged (synthetic-only); paired steering v7 zero discordance / exact gain bound 0.006 | Missing | `docs/ROADMAP.md` lines ~46, 50, 286; `runs/2026-12-17_qblock_steer_v7.md` | Draft should note these as further software hardening (still synthetic). |
| 416–422 | Sound speed demonstrated; viscosity ~6% above Boltzmann, within tolerance | Correct | WP Q1 table: 5.9% excess, inside tolerance; no theory for excess | Keep. |
| 488–500 | Two registered fluid failures | Correct | See above | Keep. |

**Overall on numbers and status words:** The draft correctly preserves the five status words, marks speculative items, keeps registered failures visible, and does not upgrade software/synthetic results to hardware demonstrations. Approximations (0.707, “approximately”, “one quarter of one percent”) are appropriate for the newcomer rewrite; exact values stay in appendices and run notes as intended.

**Repo movement since v1.0.8 that the draft should acknowledge (software only):**  
- Independent Go checker now decides all 30 rejected chain-5 records by itself (150 checks).  
- Strict registration layer QRG6 merged; accepts only simulated measurements.  
- Steering v7 (9 attacks × 500 trials × 2 paths): zero discordance; exact 95% upper bound on residual gain = 0.006.  
These strengthen the software side of Chain 5 under the tested assumptions. They do **not** change the “no hardware-attested quantum block” status. The draft should record them so a reader is not left on the earlier snapshot.

## 2. Important items from v1.0.8 §§1–4 that the draft dropped or condensed

- Exact numerical results with uncertainties and PR references (c_s = 0.7078 ± 0.0013, viscosity 0.692 ± 0.011 vs 0.665, specific box-difference statistics and p-values). These are intentionally moved to appendices; the draft points to them.  
- Full attack histories, byte sizes, and verification-status details (now in Appendix C).  
- Explicit “in CI” vs “registered” distinction in the how-to-read note (draft uses the five status words but is less explicit about the CI/registered split).  
- Some worked numerical examples and conservation-accounting details.  
No core demonstrated/registered-failure/open claims appear to have been lost or reversed.

## 3. Claim run by me

Environment: Python 3.10/3.11 available; full `pytest` install blocked by missing pip/ensurepip and apt permission limits in the sandbox. Numpy is present for the system interpreter.

Minimal verification of the sound-speed claim (real output):
```
Theoretical c_s = 1/sqrt(2) = 0.7071
Draft states approximately 0.707 — correct for newcomer text
Run note reports 0.7078 ± 0.0013 — matches published WP
```

Full preregistered script (`experiments/fhp_sound_prereg.py`) requires numpy + the package; the run note already records OVERALL: PASS with the figures above. Marked **partial / theory + run-note cross-check** rather than a fresh multi-minute re-execution of the full 8-seed experiment.

## 4. Scores (1–10)

- **Accuracy:** 8.5 — Factual claims match the repo; minor baseline-commit lag and missing recent software-hardening notes.  
- **Newcomer clarity:** 9.0 — Clear plain-language structure, status words used consistently, good separation of demonstrated vs open.  
- **Honesty:** 9.0 — Registered failures kept visible; synthetic vs hardware and speculative items correctly labeled; no over-claim of quantum advantage or multi-machine deployment.  
- **White paper as a whole if this draft replaced §§1–4:** 8.5 — Solid newcomer-facing front matter that preserves the scientific record; appendices remain the place for exact numbers. Score would rise to ~9 with the short software-progress note added.

## 5. Corrected draft

Only the baseline note and a short, non-new-claim software-progress paragraph were added. No new experimental claims.

FILE: docs/drafts/WP_Sections1-4_v1.0.9_draft.md

```markdown
# Ledger Universe: Building a Universe One Rule at a Time

An educational physics simulator in which space is represented by accounts, matter by balances, and time by changes that other computers can verify.

**Draft:** White paper sections 1–4, v1.0.9  
**Evidence baseline:** Simulation Theory, commit `8fa23c1e7dae99f25fe2d7a2c67d059a25f4acd2` (review commit; draft originally based on earlier snapshot)  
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

It does not prove that the physical model is correct.

It does not turn a simulated universe into a claim about our own universe.

---

## 3. Space, time and accounts

### 3.1 The lattice

The simulated world is a regular grid of cells.

Each cell has integer coordinates.

Spacing is one unit.

One tick is one unit of time.

If a rule looks only at a cell and its immediate neighbors, the farthest an influence can travel in one tick is one neighboring cell.

We can call that computational limit c = 1 in lattice units.

This is not a claim that the speed of light has been derived from first principles.

It is a statement about the information-flow limit built into the chosen local rules.

The measured speed of a simulated wave can be different from this limit and can depend on direction and wavelength.

A square grid has strong directional bias.

A hexagonal grid reduces that bias.

The project measures residual directional effects instead of assuming them away.

### 3.2 Cell accounts

Each cell has a deterministic, keyless address derived from its coordinates.

Nobody can sign for a cell.

Only contracts change it.

These are contract accounts, not user wallets.

Each cell holds a small fixed record of particle occupation numbers and, where relevant, field values stored as fixed-point integers.

### 3.3 Local rules and light cones

Because each update depends only on a cell and its neighbors, the set of cells that can influence a given observation forms a past light cone.

The project can compute only the cells inside a requested light cone instead of evolving the entire world.

This has been demonstrated for the flat classical case under the stated conditions.

### 3.4 Genesis and on-demand rendering

The starting state is produced from a public seed.

A region is computed when it is needed to answer a question.

This is not a claim that arbitrary long histories are free.

---

## 4. Tokens: what matter is made of

### 4.1 Level 1: the lattice gas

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

**Further software progress (as of the review commit):** An independent Go implementation now replays the chain-5 reference file and independently rejects all 30 of its rejected records (150 checks). A strict registration layer (QRG6) is merged; it currently accepts only simulated measurements. Paired steering tests (v7) against nine attacks showed zero discordance across 500 trials per attack, with an exact 95% upper bound of 0.006 on residual gain. These remain software results on synthetic evidence; no hardware-attested quantum block has been demonstrated.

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

(The corrected draft is also written to `/workspace/artifacts/WP_Sections1-4_v1.0.9_corrected.md` in this workspace.)

**Summary:** The draft is a high-quality newcomer rewrite that is faithful to the scientific record in v1.0.8. The only material corrections are the baseline-commit note and the short paragraph recording post-v1.0.8 software progress on the Go checker, QRG6, and steering v7. With those, §§1–4 are ready for the next fidelity/newcomer pass.
