SECTION 4.3

```
### 4.3 Level 3: quantum tokens

A quantum block is a page of the simulated universe's history that advances a small region according to quantum physics. It records whether measurements supplied by a quantum processor agree with the predicted behaviour of that region.

#### 4.3.1 What is a quantum block?

Imagine charged particles and their electric field inside a small region. Quantum physics predicts several possible outcomes when the region evolves, each with its own probability.

The problem is ensuring that nobody who supplies measurements can secretly change those probabilities. Even if every reported measurement looks reasonable, a supplier might choose which results to publish, cancel an unfavourable attempt, or arrange to try again.

We have built and tested five successive designs. All five exposed weaknesses, although the fifth moves the remaining opportunity to manipulate the outcome away from the measurement supplier.

| Design | What it closed | What broke it | Measured result |
| --- | --- | --- | --- |
| Chain 1 | Demonstrated that measurements could advance the simulation | A supplier could construct acceptable measurements to force any outcome | All six possible states could be selected |
| Chain 2 | Sealed the measurements before drawing a public random number | Changing the measurements could still tilt the odds; cancelling allowed another draw | Ten retries raised a favourite outcome's chance from 0.2225 to 0.9385 |
| Chain 3 | Made cancellation advance the same state as a successful submission | The supplier could pretend a submission had been sealed earlier than it really was | Sixteen candidates raised the measured chance from 0.250 to 0.9925 |
| Chain 4 | Required a digitally signed receipt proving when a submission was seen | A supplier could obtain several genuine receipts and publish only the favourable submission | Sixteen submissions raised the chance from 0.205 to 0.970 |
| Chain 5 | Removed every measurement-supplier-controlled input from the choice of state | Whoever chooses the schedule could choose it after the random numbers are known | Sixteen late-chosen schedules raised the chance from 0.2230 to 0.9820 |

Chain 5 uses a randomness beacon, an outside service that publishes numbered random values. A schedule fixed at the beginning specifies which value determines each block's next state. The state advances identically whether the measurements pass or fail; acceptable measurements instead earn the block the label VERIFIED. Every earlier tested attack on the physical successor gained exactly zero under this design's fixed-schedule assumptions.

There is a price. The measurement no longer influences the next state. The schedule must be registered publicly before its random values exist, the beacon must be trusted, and a missing scheduled value stops progress. A supplier can also report measurements only for outcomes it likes, so VERIFIED blocks are not a representative sample. The design remains under review and has not run on quantum hardware.

#### The quantum walk: does a quantum particle spread differently?

A quantum walker can follow possible paths that reinforce or cancel one another, unlike an ordinary random walker. Our registered tests of the resulting position distributions passed on IBM Fez and IBM Kingston.

Those measurements establish agreement with the predicted distribution, but cannot establish whether the quantum possibilities retained their ability to interfere.

#### The phase-sensitive test: does interference survive?

A separate test measures interference directly, by checking how the possible paths reinforce and cancel.

The registered experiment passed on IBM Fez and failed on IBM Kingston. Kingston showed interference, but its measured distribution did not satisfy the registered acceptance rule. This failure remains part of the record.

Neither experiment demonstrates that quantum computers are faster than classical computers at our calculations.

#### The Schwinger model: charged quantum matter

The Schwinger model describes charged particles interacting with their electric field along a line. Our experiment checks whether a quantum processor reproduces the predictions of a small version of this model.

The experiment's rules are frozen, meaning they cannot be changed to suit its results. Rehearsals using simulated hardware passed with thin margins. The real hardware experiment has not run.

#### From measuring quantum physics to advancing the simulator

Recording a successful experiment is not the same as using its result to advance a universe. The quantum block makes measurements part of the recorded evidence for a simulated step, but the current design deliberately separates the measurement from the choice of the next state.

Whether we can build a stronger design in which a genuine quantum measurement determines that state without permitting manipulation remains an open research question.

Details for checkers: Appendix C
```

APPENDIX C

```
## Appendix C: technical detail moved out of the main text

This appendix is the checking layer of the white paper. It preserves the physical assumptions, numerical results, acceptance rules, implementation details and known failures that are not needed on a first reading.

The quantum-block results below distinguish experiments rerun by the project team from results supplied by reviewers, mathematical predictions, proposed contract requirements and physical-hardware measurements. They are not interchangeable forms of evidence.

### Section 3.1: neighbourhoods and the four speeds

- **Neighbourhoods and direction bias.** A rule may read the 6 face neighbours (von Neumann) or all 26 (Moore). With 26 neighbours a signal can step diagonally, so along a body diagonal it covers √3 ≈ 1.73 lattice units per tick, while along an axis it covers 1. With 6 neighbours the reverse happens: reaching the diagonal point (n, n, n) takes 3n ticks, so diagonal signals are slower (about 0.58 units per tick). Either way the raw lattice has a preferred direction, which real physics does not (it is isotropic). Lattice physicists fix this by choosing rules whose large-scale behaviour is isotropic, for example the hexagonal lattice in 2D (section 4.1) or weighted velocity sets in 3D. We will measure the remaining direction bias rather than assume it away.
- **Speed limit is not the speed of light.** Four different speeds must not be confused: the *graph cone* (the furthest a rule can reach, exactly one neighbour step per tick); the *model speed* c that a field rule is designed to have; the *phase* and *group* velocities that simulated waves actually have, which on a lattice depend on wavelength and direction; and the speed of a visible front, which depends on the threshold used to see it. Only the first is exact. The others are measured over at least 12 directions and several wavelengths in Phases 1 and 4. Lattice rotational symmetry at long wavelengths is not Lorentz invariance, and nothing in this project shows that a lattice underlies real spacetime.

### Section 3.5: how cone claims are committed and audited

A cone claim must commit to every intermediate layer of its cone, not just the final region. Without those intermediate commitments, an auditor checking one output cell would have no trusted inputs and would have to recompute that cell's whole backward cone to genesis, which is not cheap. With them, cone claims are checked like box-mode work (section 6): a spot audit recomputes a cell at tick s from the committed layer at tick s - 1, and a dispute first bisects over ticks to the first layer where two workers disagree, then over the Merkle tree to the first differing cell. Layer 0 needs no commitment, because anyone can regenerate it from the seed. Two claims about overlapping regions must also agree on the cells they share; a mismatch is a dispute, settled the same way. Committing every layer costs extra hashing, comparable per cell update to box mode (section 8 gives the budget). To cut that, a claim may commit only every s-th layer (for example s = 4) plus the final one: a spot audit then recomputes a cell from the committed layer s ticks earlier, which needs a cone of radius s (a few hundred cells in 3D for s = 4), still cheap and local, and a dispute bisects to an s-tick segment before descending the Merkle tree. The stride is tuned in Phase 2. A useful built-in test: a region computed through a cone must equal, bit for bit, the same region taken from a full box run that is large enough not to feel its walls.

### Section 4.2: electromagnetism and gravity

- **Electromagnetism, what we found.** The Yee scheme (1966) updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed. In exact arithmetic it conserves a slightly modified discrete energy, not the plain sum of squared fields. Fixed-point arithmetic is harder than v0.2 said. An integer leapfrog update can always be made bit-exactly reversible (as in integer molecular dynamics, Levesque and Verlet 1993), but reversible is not the same as energy-conserving: an invertible integer map can still grow the sum of squares. Our 1D experiment (experiments/integer_yee_1d.py in the repo) found no energy drift only at Courant number 1, the special time step where no rounding is needed (the simple energy still oscillates by about ±3%, and its trend is about 0.02% per 10,000 ticks over 30,000 ticks). Even that needs a caveat: Courant 1 is the stability limit, where the checkerboard (shortest-wavelength) mode grows linearly in amplitude. Our rounded starting pulse contained a tiny checkerboard component, invisible at 30,000 ticks (0.1% of the energy) but, by a closed-form calculation of the mode's growth (not a direct run), larger than the whole starting energy by 10^6 ticks; with that component removed first, the mode stays exactly zero and energy stays bounded. At Courant numbers 1/2 and 1/4, where rounding is needed, energy grew steadily, by 14% to 46% per 10,000 ticks, **but that drift turned out to come from the rounding rule, not from rounding as such**: the script rounded halves upward, a systematic bias. With unbiased round-half-to-even (experiments/integer_yee_rounding.py), the scheme's own discrete energy stayed within about 0.1% over 100,000 ticks at both Courant numbers, with a residual trend near 0.005% per 10,000 ticks. That is one 1D test with one pulse; it makes Track A more promising but proves nothing about 2D or about all initial data. In 2D and 3D the Yee scheme is only stable at Courant numbers up to 1/√2 and 1/√3, so rounding cannot be avoided there.
- **Electromagnetism, the plan: two tracks.** *Track A (the faithful target):* 2D Yee (TE mode) in 64-bit fixed point with 128-bit intermediate products, round-to-nearest-even, overflow rejected, Courant number 1/2 or 1/4, measuring both the plain energy and the scheme's own discrete energy against a 64-bit floating-point reference. Whether its energy stays bounded over 10^5 ticks is a **test, not a theorem**; it may fail. *Track B (an exact transport automaton, not a fallback):* a "shift and scatter" integer model in which each tick applies, inside every cell, a fixed swap-and-sign-flip of the cell's integer field channels, then moves each channel one cell along its direction. Both steps only rearrange numbers and flip signs, so the sum of squares of all channels is conserved **exactly, every tick, forever** (barring overflow), and the update is exactly reversible. The catch is severe: each channel's value moves whole, so a pulse never splits, spreads or interferes. Track B therefore cannot show wave behaviour (dispersion, interference, polarisation, divergence constraints) at all; it is a baseline for the ledger and its invariant checks, **not a model of light and not a fallback for Track A**. The trade-off is forced: among linear maps given by square integer matrices, the only ones that preserve the plain sum of squares exactly are such signed permutations (nonlinear maps and other discrete energies are not covered by this argument and remain open), so a rotation-like Yee update with rounding cannot preserve it exactly; exact rational schemes that do (Cayley-type updates) need a global solve and break locality. If Track A fails, we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide drift by rescaling or clipping the fields. **[Open question 4]**
- **Gravity: a scalar toy, in 3D only.** Newton's gravity acts instantly at a distance, which breaks our locality rule. We will use a scalar potential φ obeying a wave equation that travels at a finite speed c_g and is sourced by mass density, chosen so that a static source gives Newton's ∇²φ = 4πGρ; tokens feel the force −∇φ. This reproduces Newtonian gravity only for slow bodies in weak fields, and only in 3D: in 2D the same equation gives a logarithmic potential, so 2D orbits cannot be compared with Kepler's laws. A periodic box also needs a uniform background subtracted. A finite-speed scalar field produces its own artefacts (orbit drift from retardation) and is **not** general relativity: it gets light bending wrong, has no tensor gravitational waves and gets perihelion precession wrong. Demos test the static limit first, then slow orbits as c_g/v grows, and state at least one known failure next to the results. **[Open question 5]**

### Section 4.3: quantum contracts, hardware evidence and quantum blocks

#### Physical scope

Bell's theorem rules out local hidden-variable explanations of all quantum correlations under its stated assumptions, including independence of measurement settings and locality of outcomes. This is not a prohibition on local quantum gates or quantum cellular automata, and entanglement does not permit faster-than-light signalling.

The quantum contracts specify precisely calculable small systems, corresponding circuits and predeclared acceptance rules. The experiments described here are not device-independent Bell tests, full quantum-state tomography or demonstrations of quantum computational advantage.

#### Quantum experiment records

Experiment records are chained and hash-checked. A checker can recompute their pass or fail verdicts from their raw counts without installing quantum software (`src/simtheory/quantum/record.py`).

The analysis plan is frozen before hardware measurements. A frozen registration is never edited to suit a result; it is superseded, if necessary, by a separately named registration. Earlier failures remain published.

These experiment records are distinct from the quantum-block protocol described below.

#### Contract 1: Hadamard walk

The reference walk is an exact integer automaton: its amplitudes are Gaussian integers divided by a power of √2. Its quantum circuits are checked against that reference in continuous integration.

For t ≤ 2, the position distributions of the quantum and classical walks coincide. The registered position test therefore starts at t = 3, where they first differ.

The first hardware run, on IBM Fez, used five walk circuits at t = 3 to 7, with 3 to 4 qubits, up to 123 two-qubit gates and 8,192 shots per circuit, without error mitigation.

The frozen per-circuit rule asks that the measured distribution be less than half as far from the exact quantum distribution as from the classical distribution, with the required bootstrap bound below zero. The registered overall run rule is weaker: the t = 3 circuit and at least three of the other four circuits must pass.

Simulation supports the bootstrap rule's 1% false-pass budget per circuit: measured false-pass probability 0.7%, with a 95% interval reaching 1.2%. This calibration is evidence, not a proof of the budget for arbitrary hardware distributions.

**Position-distribution results.** All five circuits passed on each device.

| Tick | Two-qubit gates | TV to quantum, Fez | TV to quantum, Kingston | TV to classical, Fez | TV to classical, Kingston | Upper bound, Fez | Upper bound, Kingston |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 19 | 0.029 | 0.071 | 0.230 | 0.226 | -0.070 | -0.025 |
| 4 | 45 | 0.061 | 0.079 | 0.363 | 0.368 | -0.102 | -0.089 |
| 5 | 71 | 0.091 | 0.149 | 0.389 | 0.355 | -0.089 | -0.011 |
| 6 | 97 | 0.089 | 0.106 | 0.370 | 0.353 | -0.077 | -0.052 |
| 7 | 123 | 0.113 | 0.130 | 0.425 | 0.413 | -0.078 | -0.055 |

TV is total variation distance. The upper bounds in the table are the registered upper 99.5% bounds on the comparison statistic.

Sources: `runs/2026-12-12_walk_hardware_ibm_fez.md`; `runs/2026-12-13_walk_replication_ibm_kingston.md`.

The Kingston replication on 2026-12-13 was registered before the job. Kingston was noisier than Fez in its distance to the quantum prediction on every circuit. Two margins were thin; at t = 5, Kingston's upper bound was -0.011 against Fez's -0.089, with a pass requiring a bound below zero.

Both devices are IBM superconducting processors of the same family. This is a replication of the registered verdict, not of the margins, not a replication across independent hardware technologies and not evidence that the position register retained its relative phases.

#### Contract 1 extension: phase-sensitive walk

The position-distribution test cannot distinguish a coherent state from one that has lost its relative phases but retained its position probabilities.

The subsequent test Fourier-transforms the position register after the walk and measures it in momentum space. A state completely dephased between positions has expected interference contrast C = 0; the ideal coherent walk has C = 1.

The frozen circuit rule requires both:

- A lower resampling bound on C strictly above 1/2.
- An upper resampling bound on the total variation distance to the coherent prediction below the registered limit.

The second requirement matters because an incorrect state can produce high contrast.

The overall verdict depends on ticks 2, 3 and 4. Ticks 5 and 6 are measured and published but do not enter the overall verdict.

The noise-model rehearsal used IBM Fez and Torino calibration snapshots. Measured contrast ranged approximately from 0.57 to 0.92. The stress test falsely accepted 11 of 50,000 states constructed at the registered boundaries. These are simulation results, not hardware measurements or a universal false-pass guarantee.

The formerly pending experiment associated with pull request 48 has now run on hardware, with the following results.

| Device | Tick | Contrast | Lower contrast bound | TV | Upper TV bound | TV limit | Circuit result | Counts towards verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Fez | 2 | 0.865 | 0.826 | 0.043 | 0.061 | 0.125 | PASS | Yes |
| Fez | 3 | 0.922 | 0.863 | 0.040 | 0.057 | 0.125 | PASS | Yes |
| Fez | 4 | 0.722 | 0.643 | 0.069 | 0.086 | 0.107 | PASS | Yes |
| Fez | 5 | 0.641 | 0.577 | 0.089 | 0.108 | 0.104 | FAIL | No |
| Fez | 6 | 0.658 | 0.611 | 0.121 | 0.139 | 0.164 | PASS | No |
| Kingston | 2 | 0.807 | 0.773 | 0.123 | 0.139 | 0.125 | FAIL | Yes |
| Kingston | 3 | 1.079 | 1.021 | 0.104 | 0.123 | 0.125 | PASS | Yes |
| Kingston | 4 | 0.836 | 0.763 | 0.078 | 0.097 | 0.107 | PASS | Yes |
| Kingston | 5 | 0.632 | 0.576 | 0.103 | 0.122 | 0.104 | FAIL | No |
| Kingston | 6 | 0.713 | 0.676 | 0.100 | 0.117 | 0.164 | PASS | No |

Sources: `runs/2026-12-13_walk_momentum_plan.md`; `runs/2026-12-13_walk_momentum_ibm_kingston.md`; `runs/2026-12-14_walk_momentum_v2_ibm_fez.md`.

**Registered verdicts: IBM Kingston FAIL; IBM Fez PASS.**

The Kingston failure is specifically a failure of the closeness criterion at tick 2. The point estimate of the distance, 0.123, lies below the limit of 0.125, but its upper resampling bound of 0.139 does not. This is not proof that the underlying hardware distribution violated the limit. It establishes that the registered acceptance criterion was not met.

Kingston exceeded the contrast threshold at every tested tick. Its contrast above the ideal value at tick 3 is also evidence that the contrast statistic alone does not establish agreement with the predicted state.

Both devices failed the closeness criterion at tick 5, outside the overall registered verdict.

The Fez result is positive evidence of phase-sensitive behaviour under the tested preparation and measurement assumptions. It does not erase the Kingston failure. The cause of the difference between the two devices has not been established experimentally.

#### Contract 2: Schwinger model

The reference model describes charged particles and their electric field on a line. Its four-site implementation uses gate angles with rational cosine and sine (40/41, 9/41). Every amplitude is therefore a Gaussian integer over a common denominator, and unitarity and charge conservation are exact integer identities.

Implementation: `src/simtheory/contracts/schwinger.py`; parameters after Martinez et al. (2016).

The draft rule retained only shots with total charge zero. It required the particle density to be within 1/20 of the reference prediction and the measured distribution to be closer to the physical model than to the same model with its electric field removed.

The draft rule was insufficient: a wrong model with the field at three quarters of its correct strength passed.

ChatGPT, the contract's owner, reviewed the contract in four rounds, scoring it 8.5, 9.2, 9.5 and 9.6. The revised rule was frozen under pull request 49, registration `schwinger-n4-v1`, with the registration hash stored in the contract.

The frozen procedure uses four sites, ticks 2 to 7 and 16,384 shots. It applies three tests using exact integer comparisons rather than bootstrap resampling. All 17 registered tests must pass.

The added third test imposes an absolute total variation limit of 1/10 against the reference distribution.

Under the assumption of independent and identically distributed shots, the finite-sample inequalities bound false acceptance of a violated registered criterion at 1% per test and per run. They do not cover arbitrary systematic hardware errors, drift, or quantum evolutions that the measured basis cannot distinguish.

The contract explicitly records two exact ambiguities that outcomes in the chosen basis cannot resolve.

The measured distribution is conditional on charge neutrality. Both retained and discarded counts must be published, and a circuit discarding more than half of its measurements fails. A pass therefore establishes the registered conditional agreement, not unconditional hardware fidelity or complete verification of the underlying quantum evolution.

The frozen rule passed 17 of 17 tests on noise models of two IBM devices, with thin margins: the last tick's density error was 0.028, against an allowed 0.036. At six sites the model loses its signal after about three ticks, corresponding to roughly 100 two-qubit gates.

**None of these Schwinger-model results is hardware data.** The registered physical-hardware experiment remains unrun. Its estimated requirement is about 80 seconds of IBM quantum processor time.

This experiment is independent of quantum-block Registration A and may proceed with Chris's explicit approval even while quantum-block security work remains open.

#### Quantum block: the initial software integration

The first quantum-block contract, `docs/contracts/CONTRACT_QuantumBlock_v0.1.md`, was written to connect a quantum region's state transition to an accepted measurement record.

At block boundaries the region has a classical basis state, one of six charge-neutral states of the four-site Schwinger model. A block carries a histogram of 4,096 shots from a two-tick circuit prepared in its parent's state.

The validator uses integer arithmetic to check:

- Reference probabilities quantised to a common denominator of 1,000,000.
- At least 80% charge-neutral shots.
- Total variation distance no greater than 0.10.
- Mean particle-number error no greater than 0.20.
- The successor and its state root according to the applicable selection rule.
- Consistency of charges and electric links with Gauss's law.

The original contract's demonstration advanced six blocks using synthetic counts, with 6% noise introduced by replacing reference draws with uniform four-bit words.

The demonstration's 40 admitted histograms for the same parent selected successors from the complete neutral basis set, `{3, 5, 6, 9, 10, 12}`. The original validator could not advance the region without an admitted record.

Those are historical properties of the original design, not current chain-5 requirements.

Source: `runs/2026-12-14_quantum_block_and_checkpoints.md`.

The original golden file, `tests/golden/quantum_block_v0_1.json`, contains the six-block demonstration and ten refused forgeries. It can be regenerated with `experiments/quantum_block_demo.py`.

An independently authored Go verifier, `impl/go/qblock/main.go`, subsequently reproduced the original software block hashes. Its nine tests run in continuous integration. This closes the second-language requirement for that original format, not for the later chain formats.

An experimental auditor and frozen circuit files also exist:

- `src/simtheory/quantum/qblock_audit.py` rejects internally consistent substitutions of a circuit that was not fixed in advance, and reused job labels.
- `experiments/qblock_freeze_circuits.py` produces seven OpenQASM circuit files for Registration A.
- `tests/test_qblock_frozen_physics.py` checks the six physical-state circuits against the exact reference distributions to within two parts in 1,000,000.

Their applicability to the final chain-5 registration and contract still needs to be checked.

Source: `docs/ROADMAP_EVIDENCE.md`.

#### Selection rules and chain versions are different things

A selection rule specifies how the successor is drawn. A chain specifies which records may be submitted, in what order, and what happens if a submission fails.

There are three implemented selection rules and five successive chain designs in this history.

- **Selection rule 1:** the producer knows the selection input in advance, and the submitted measurement counts determine the successor.
- **Selection rule 2:** the measurement is committed first; a subsequently published beacon value draws a successor from the submitted neutral-state histogram.
- **Selection rule 3:** the histogram is only a pass/fail gate. The successor is drawn from the quantised reference distribution, eliminating histogram-shaping gain for a single properly committed draw.

Rule 3 does not by itself prevent repeated draws, manipulation of commitments, manipulation of pulse selection or manipulation of the experiment's initial schedule. Those properties depend on the surrounding chain design.

#### Implemented record formats

The following table describes the actual checked-in software formats, not the unimplemented layouts of an earlier contract proposal. Byte lengths refer to the encoded records and exclude separate circuit and calibration sidecars.

| Chain | Record kinds and encoded lengths | Record contents and state effect |
| --- | --- | --- |
| Chain 1 | Measurement Record: 543 bytes | Parent, region, model and manifest commitments; circuit and calibration digests; provider identifiers; input state; counts and calculated statistics; selected successor and state root; verdict. An admitted passing measurement advances the region. |
| Chain 2 | COMMIT: 209 bytes; REVEAL: 688 bytes; FAIL: 77 bytes | COMMIT binds job label, histogram digest, commit pulse and previous chain head. REVEAL adds the embedded measurement record, selecting pulse and links. FAIL closes the commitment and consumes its job label but leaves the physical state unchanged. |
| Chain 3 | COMMIT: 209 bytes; REVEAL: 688 bytes; FAIL: 150 bytes | COMMIT and REVEAL retain the chain-2 shapes. FAIL now also includes the selecting pulse and forced successor, which advances the physical state. |
| Chain 4 | COMMIT: 209 bytes; REVEAL: 696 bytes; FAIL: 158 bytes; witness receipt: 140 bytes | Retains a committed digest; adds signed timing receipts and an arrival pulse to the closing records. A receipt identifies the subject, observed pulse, witness key and signature. |
| Chain 5 | REVEAL: 664 bytes; FAIL: 129 bytes; no COMMIT or witness receipt | REVEAL records the parent, height, scheduled pulse and embedded measurement Record. FAIL records the parent, height, scheduled pulse, reason and forced successor. Either advances to the same physical state. |

Encoding sources:

- `src/simtheory/quantum/qblock.py`
- `src/simtheory/quantum/qblock_chain2.py`
- `src/simtheory/quantum/qblock_chain3.py`
- `src/simtheory/quantum/qblock_chain4.py`
- `src/simtheory/quantum/qblock_chain5.py`

The draft contract v0.2 proposed COMMIT, REVEAL and FAIL record lengths of 549, 513 and 351 bytes, which did not match the tested chain-2 software. That proposal was not adopted.

There is a further implementation-versus-contract discrepancy requiring resolution before a freeze. Proposed contract v0.5 specifies a 663-byte REVEAL and a 128-byte FAIL, omitting the extra record-kind byte present in the actual chain-5 struct layouts. The implemented lengths in the table above are calculated from those structs, not claimed as new experimental measurements.

The contract also permits an opaque unsigned failure-reason code, whereas the current implementation permits only reason code zero. These are code-reading findings identified during preparation of this appendix; they have not been exercised in a new conformance run for this revision.

Sources: `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`; `docs/contracts/CONTRACT_QuantumBlock_v0.5.md`, record-layout and FAIL clauses; `src/simtheory/quantum/qblock_chain5.py`.

#### Attack measurements and design changes

All quantum-block attack experiments reported below use synthetic measurements, reference calculations or simulated beacon values. They are not experiments on IBM quantum hardware.

The probabilities are proportions of the specified target outcome. Where the reference probability and empirical honest baseline differ, both must be identified. Different experiments must not be treated as if they used the same random sequence or target distribution.

##### Chain 1: complete steering

In the original implementation, the selection position is calculated from public information available to the producer before it submits its histogram.

Grok's adversarial search found passing histograms that select any of the six charge-neutral successor states from the genesis parent. A producer who chooses an appropriate histogram can force its desired outcome rather than draw from the intended distribution.

- Script: `experiments/qblock_steering.py`.
- Test: `tests/test_qblock_steering.py`.
- Evidence: `docs/ROADMAP_EVIDENCE.md`, adversarial-review section.
- Trial design: an exact-search construction for each target, with a separate honest-histogram comparison configured for 10,000 draws.
- Baseline: the fetched evidence does not publish the individual honest selection fractions from that comparison.
- Attacked result: certainty for any target for which the passing histogram has been constructed.
- Provenance of the adversarial search: **reported by an agent, not rerun** in the available run record.

The independently run original software demonstration establishes that different admitted histograms can select different states; the adversarial construction establishes the stronger ability to choose the desired state deliberately.

Chain 1 is retained as an integration reference, not a secure selection mechanism.

##### Chain 2: residual histogram-shaping bias

Chain 2 seals the measurement counts before the selecting random value is published. This removes the ability to adapt the histogram directly to that particular value.

However, the producer can still submit a biased histogram that lies within the acceptance tolerance. A total variation tolerance of 0.10 permits the probability of an individual target to be raised by up to that tolerance, subject to the other acceptance conditions.

| Experiment | Trial basis | Reference share | Attacked share | Gain |
| --- | --- | ---: | ---: | ---: |
| Corrected rule-2 steering search | 100,000 sampled beacon values, with the reported histogram probability checked against the reference | 0.2217 | 0.3217 | approximately 0.10 |
| Rule-2 extreme-histogram verification | Direct probability calculation from a passing histogram | 0.2217 | 0.3215 | 0.0999 |
| Rule-3 equivalent shaping | Direct calculation; successor weights independent of accepted histogram | Reference share | Same reference share | 0 |

The first published steering estimate of about 0.01 was too small because the search had considered too narrow a range of histogram changes. The automated review of pull request 68 identified the larger vulnerability.

The first row is the reported corrected search result, not a claim that its exact sampled frequency equals the calculated histogram probability. Provenance of that standalone search result: **reported by an agent, not rerun** in the available run record.

The rule-2 extreme-histogram calculation and rule-3 comparison were rerun by the team during the chain-2 run.

Scripts:

- `experiments/qblock_steering_v2.py`
- `experiments/qblock_steering_v3.py`

Evidence:

- `docs/ROADMAP_EVIDENCE.md`
- `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`

The rule-3 noise study used 200 synthetic histograms per tested noise level. Its honest pass rate was 1.000 through 200 parts per thousand noise and 0.980 at 300 parts per thousand. These results concern the repository's synthetic noise model, not arbitrary hardware noise.

##### Chain 2: abort-and-retry

A FAIL record consumes a job label but does not change the quantum basis, quantum height or quantum-state tip. The record-chain head still advances.

Because a new job label is free, a producer can see an unwanted selection, submit a FAIL and try again. The measurements involved can all be honest.

The probability of obtaining the target with r retries after the initial attempt, under independent draws with target probability p, is:

    P(target within r retries) = 1 - (1 - p)^(r+1)

Measured through the actual chain-2 code over 2,000 trials from the vacuum state, targeting state 6:

| Retries allowed | Measured target share | Predicted share | Mean FAIL records |
| ---: | ---: | ---: | ---: |
| 0 | 0.2225 | 0.2225 | 0 |
| 1 | 0.3880 | 0.3955 | 0.777 |
| 3 | 0.6465 | 0.6346 | 1.861 |
| 10 | 0.9385 | 0.9372 | 3.191 |

Script: `experiments/qblock_abort_retry.py`.

Output: `runs/2026-12-15_qblock_abort_retry.json`.

Run note: `runs/2026-12-15_qblock_chain2_select3_abort_retry.md`.

The attack was actually run by the team. It is a failure of the chain, not of the acceptance predicate. Placing selection rule 3 inside the same chain would retain this vulnerability.

The chain also has no independent evidence of when a REVEAL arrived. Its supposed deadline compares the predetermined selecting-pulse index with the commitment-pulse index plus the window. It cannot enforce a real arrival deadline.

The chain-2 delivery passed 38 tests. Its 20 seeded faults were ultimately all applied and caught after correcting a stale mutation pattern. The separately implemented selection rule 3 passed seven tests.

Neither the successful tests nor the improved single-draw selection rule made chain 2 safe for registration.

##### Chain 3: forced successor closes abort-and-retry

Chain 3 uses selection rule 3 and derives the physical successor from:

    forced_successor(selecting_pulse_value, committed_digest, current_basis)

A REVEAL applies that successor and, if its measurement passes, marks the block VERIFIED. A FAIL applies the same successor and marks it UNVERIFIED.

The team reran Grok's attack experiment:

| Attack | Trials | Honest measured share | Attacked measured share |
| --- | ---: | ---: | ---: |
| Abort-and-retry | 500 | 0.240 | 0.218 |
| Histogram shaping | 500 | 0.240 | 0.220 |
| Commit timing, in the tested scenario | 500 | 0.240 | 0.236 |

The differences show no gain beyond the sampling noise reported for that experiment, with a standard error of about 0.02.

Script: `experiments/qblock_abort_retry_v3.py`.

Run note: `runs/2026-12-15_qblock_chain3_backdate.md`.

The zero-redraw property follows from applying the same successor regardless of whether the record is a REVEAL or FAIL. It does not establish that the commitment was made before the selecting pulse became public.

The chain-3 delivery passed 67 tests, including 24 planted faults after correction of the mutation harness. A replay flaw in which a FAIL could carry a corrupted selecting-pulse value was also fixed.

A producer can still prevent progress by failing to close a commitment. This is a liveness failure, meaning an inability to advance, rather than an opportunity to draw another physical state within the same admitted attempt.

##### Chain 3: backdating a commitment

Chain 3 checks the beacon value named by a record and the offset between the committing and selecting pulse indices. It does not check that the commitment existed before the selecting pulse was published.

An outside timestamp witness was assumed but was not required by the bytes checked during replay.

Claude measured the resulting attack through the real chain code over 400 trials, using synthetic histograms and a fake beacon. The target's reference probability was 0.2475.

| Candidate digests | FAIL closure, measured share | REVEAL closure, measured share | Predicted share |
| ---: | ---: | ---: | ---: |
| 1 | 0.235 | 0.250 | 0.2475 |
| 4 | 0.6525 | 0.660 | 0.6794 |
| 16 | 0.9875 | 0.9925 | 0.9894 |
| 64 | 1.000 | 1.000 | 1.000 |

For R independent candidate digests, the corresponding probability formula is:

    P(at least one favourable candidate) = 1 - (1 - p)^R

The FAIL variant can use arbitrary 32-byte digests. In the REVEAL variant every candidate is a passing measurement histogram. The steered block is accepted as VERIFIED, so verification status does not expose this attack.

Script: `experiments/qblock_backdate_v3.py`.

Test: `tests/test_qblock_backdate_v3.py`.

Output: `runs/2026-12-15_qblock_backdate_v3.json`.

Run note: `runs/2026-12-15_qblock_chain3_backdate.md`.

The attack does not require a colluding witness; there is no enforced witness in this version.

Chain 3 also lacks an arrival pulse from which to enforce a reveal deadline.

Chain 3 remains a software reference for forced advancement on failure. It is not frozen and is not cleared for hardware.

##### Chain 4: signed timing receipts

Chain 4 retains the forced successor based on the committed digest, selecting pulse and current basis.

It adds receipts signed by registered witnesses using Ed25519. A committing receipt binds the commitment hash to the witness's observed beacon pulse. The witness must have seen the commitment before the selecting pulse. Closing records carry an arrival pulse, and their timing is also witnessed.

Grok's pure-Python signature implementation was rerun by the team. RFC 8032 section 7.1 vectors 1 to 3 passed, as did the twelve local signature tests. A separate one-off comparison of public keys, signatures and verification on 60 random keys and messages agreed with the established `cryptography` library.

The rerun of the backdating attack produced these results:

| Witness arrangement | Trials | Honest baseline share | Attacked result |
| --- | ---: | ---: | --- |
| Honest witness | 200 | Not applicable to rejection test | 200 of 200 backdated commitments rejected |
| Colluding witness, 1-of-1 threshold | 200 | 0.305 | Target share 0.995, gain 0.690 |
| One colluding witness, 2-of-3 threshold | 50 | Not applicable to rejection test | 50 of 50 backdated commitments rejected |

The attacked single-witness case used sixteen candidate digests. It measures target selection with the colluding witness's assistance; the test should not be confused with the separate passing-histogram REVEAL attack.

Script: `experiments/qblock_backdate_v4.py`.

Output: `runs/2026-12-15_qblock_backdate_v4.json`.

Run note: `runs/2026-12-15_qblock_chain4_presign.md`.

These experiments were rerun, not merely reported by the code's author.

The honest-witness result closes the particular backdating attack from chain 3 under the tested witness assumption. The colluding-witness result states the cost of that assumption plainly.

The script also writes zero-valued abort, shape and timing gain fields directly rather than measuring all those scenarios independently. Those fields are not separate empirical demonstrations. In particular, the timing claim is contradicted by the withholding experiment below.

##### Chain 4: presigning and withholding

ChatGPT's finding P1-Q4-01 predicted that demonstrating a commitment existed before a pulse does not establish that it was the only commitment eligible to use that pulse.

Two attacks were then measured by Claude through the real chain-4 code:

- **Presign:** obtain witness signatures for R passing commitments on the same parent before the selecting pulse; publish only the one giving a desired successor.
- **Withhold:** obtain a genuinely timely signature for a commitment at each candidate pulse; inspect its successor and publish the first favourable commitment.

No witness needs to lie about time. The witness honestly signs all eligible submissions presented to it.

The experiment used 200 trials, an exact target probability of 0.2217 and a measured single-candidate baseline of 0.205.

| Candidates R | Presign | Withhold | Predicted independent-candidate probability | Presign or withhold, witness limited to one commitment per parent |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0.205 | 0.205 | 0.222 | 0.205 |
| 4 | 0.625 | 0.650 | 0.633 | 0.205 |
| 16 | 0.970 | 0.975 | 0.982 | 0.205 |

All successful published blocks in this experiment pass the chain's verification checks and are counted VERIFIED.

Script: `experiments/qblock_presign_v4.py`.

Output: `runs/2026-12-15_qblock_presign_v4.json`.

Run note: `runs/2026-12-15_qblock_chain4_presign.md`.

This is an actual project rerun and measurement of the predicted attack, not merely an agent's reported result.

The experiment also tests the effect of restricting witness signatures to a single commitment per parent. That control removes the measured gain in these scenarios. It is not evidence that a complete threshold-based witness sequencing and equivocation protocol has been implemented or reviewed.

The trust problem is now evident: a timing witness would also have to act as a trusted sequencer, deciding which commitment alone may use the draw.

##### Chain 4: record integrity and test-harness findings

Chain4.append reconstructs records from its current state without comparing all the link fields supplied in the serialized record.

In particular, it ignores stored `prev_head` fields in COMMIT, REVEAL and FAIL and stored `commit_hash` fields in REVEAL and FAIL.

Two byte-level replay tests demonstrate that a corrupted record file can replay to the same reconstructed tips as an honest file. This has no measured physical-state steering gain, but it invalidates the intended correspondence between a published record's bytes and the chain that was checked.

Tests: `tests/test_qblock_presign_v4.py`.

Run note: `runs/2026-12-15_qblock_chain4_presign.md`.

Further review of pull request 71 also found:

- Acceptance of an incorrect successor state root despite a correct successor basis; fixed.
- A mutation harness that counted exceptions from incorrect test invocation, syntax errors and import failures as successful detections; fixed.
- A golden file whose two FAIL records lacked the required receipts; fixed.

The original chain tests contained 50 reported passing tests, including a vacuous test. After removal and review fixes, 51 pass.

The original mutant suite reported 33 detections, of which eight were not real. After rewriting the harness, removing or replacing ineffective mutants and checking actual failures, 31 real mutants are applied and caught.

The golden file regenerates byte for byte and replays from its stored evidence without the witness secret.

Do not infer security from the earlier test totals. The repaired tests support the particular properties they exercise.

Chain 4 remains an unfrozen software reference. It will not be used for quantum-block hardware registration.

##### Between chains 4 and 5: designs A and B

The project considered alternative ways to remove the producer's ability to choose which commitment or pulse determines the successor.

**Design A:** require a witness to sign at most one commitment for each parent. Two eligible receipts from the same witness for the same parent could serve as evidence of double signing under the proposed rule. Security would depend on the sequencing and threshold trust assumptions.

**Design B:** remove the measurement digest, commitment, job label, witness and producer-controlled record information from the physical successor calculation entirely. Fix the pulse schedule at the start.

The team selected design B for chain 5. Chris retains authority to change that decision.

##### Chain 5: physical successor independence

Implementation: `src/simtheory/quantum/qblock_chain5.py`.

At quantum height h the selecting beacon pulse is:

    select_index(h) = start_pulse + h * stride

The initial chain tip binds the schedule. The physical successor is a function only of the scheduled pulse value, the current basis and height, under the fixed reference model.

REVEAL and FAIL advance to the identical successor when those inputs are identical. They may produce different evidence records and chain tips. Only REVEAL increments the verified counter.

The successor uses quantised reference probabilities; it is not a draw from the supplied measurement histogram. Neither a preceding record hash nor a changed job identifier enters the successor function.

This makes the physical trajectory independent of the producer's choice of measurement or record, conditional on the same registered starting state, schedule and canonical beacon values.

It does not make the evidence history unique.

##### Chain 5: rerun of producer-side attacks

Grok's implementation and attack script were rerun by Claude on 2026-12-16.

The exact target share was 0.2217. Each attack used 200 trials.

| Attack | Measured baseline share | Measured attacked share | Gain |
| --- | ---: | ---: | ---: |
| Backdating | 0.22 | 0.22 | 0.0 |
| Presign 16 commitments | 0.22 | 0.22 | 0.0 |
| Withhold 16 commitments | 0.22 | 0.22 | 0.0 |
| Abort-and-retry 10 times | 0.22 | 0.22 | 0.0 |
| Histogram shaping | 0.22 | 0.22 | 0.0 |
| Grind 64 candidate previous records | 0.17 | 0.17 | 0.0 |
| REVEAL versus FAIL | 0.22 | 0.22 | 0.0 |

The preceding-record experiment concerns a different tested trajectory and therefore has a different empirical baseline. It must not be silently changed to the general baseline.

Script: `experiments/qblock_steer_v5.py`.

Output: `runs/2026-12-15_qblock_steer_v5.json`.

Run note: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`.

These zero gains are true by construction. The measurements check that the code implements the design in the tested scenarios; they do not establish that its schedule was chosen honestly, its beacon is authentic or its measurements have physical-hardware provenance.

The byte-replay path compares the fields that chain 4 previously ignored with their expected values. A separate review found the recurring successor-state-root validation defect and fixed it.

The chain-5 review also replaced the mutation harness with one that requires an unchanged-module control run, handles parametrized tests correctly, and rejects importing failures as invalid mutants rather than counting them as detections.

The original 32 mutants were real detections under the repaired harness. With the successor-state-root mutant added, the suite has 33 real mutants. The named chain test file has 50 real tests after removing a test-counting assertion.

The complete rerun command, including the genesis-grinding tests, passed 87 tests. This is the count from the run note; the roadmap's earlier summary of 84 does not include the same complete rerun count.

The golden-file generator reproduces the reported stored golden file.

These are software results. Contract v0.5 remains proposed and has not been frozen against the implementation.

##### Chain 5: schedule grinding

ChatGPT finding P1-Q5-01 identified the remaining external choice: the schedule itself.

If the person choosing the schedule sees the candidate beacon pulses first, they can construct several eligible starts and retain the one selecting a desired initial outcome.

Claude tested schedule grinding through the real chain-5 code in 2,000 trials. The exact reference probability of the target was 0.2217.

| Schedules tried | Chosen after pulses are public | Predicted share | Schedule chosen blind |
| ---: | ---: | ---: | ---: |
| 1 | 0.2230 | 0.2217 | 0.2230 |
| 4 | 0.6335 | 0.6330 | 0.2105 |
| 16 | 0.9820 | 0.9819 | 0.2100 |
| 64 | 1.0000 | 1.0000 | 0.1950 |

Script: `experiments/qblock_genesis_grind_v5.py`.

Output: `runs/2026-12-16_qblock_genesis_grind_v5.json`.

Run note: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`.

Again, the model prediction for independent candidates is:

    P(at least one favourable candidate) = 1 - (1 - p)^R

The experiment shows that fixing a schedule in the initial tip is not sufficient to prove that it was fixed before its pulses existed.

The remedy requires a public advance registration of the experiment identity, beacon, schedule and horizon before the first selecting pulse exists.

A registration record and a checker rejecting chains without adequate pre-pulse registration evidence have not yet been built.

This is a measured failure of the unrestricted schedule-selection design, not a failure of the conditional physical-trajectory-independence claim for an already fixed schedule.

##### Chain 5: selective verification

The producer cannot change a scheduled physical successor by choosing between REVEAL and FAIL. It can choose whether to supply evidence and therefore which blocks are labelled VERIFIED.

The steering output demonstrates the distinction:

| Quantity | Result |
| --- | ---: |
| Trials | 200 |
| Target share across all blocks | 0.22 |
| Blocks selectively marked VERIFIED | 44 |
| Target share within VERIFIED blocks | 1.0 |

Script: `experiments/qblock_steer_v5.py`.

Output: `runs/2026-12-15_qblock_steer_v5.json`.

Run note: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`.

The physical trajectory is unchanged, but the reported verified subset has been completely selected for the desired outcome.

The verified fraction can be used as a declared operational integration count. It cannot be interpreted as an unbiased sample of physical outcomes, hardware reliability or measurement success without an independently specified and authenticated attempt-recording procedure.

#### Summary of what each failure established

- Chain 1: a producer can choose an admitted histogram that selects its target.
- Chain 2: advance commitment to the histogram limits direct manipulation but leaves both tolerance-sized single-draw bias and a retry mechanism.
- Chain 3: forced advancement closes cancellation-based redraws within an admitted attempt, but a producer can construct the commitment after seeing the selecting pulse.
- Chain 4: an honest witness rejects backdating, but genuine advance receipts for several commitments still permit selection between candidates.
- Chain 5: a fixed schedule removes the tested producer-side influence on the physical successor, but the schedule chooser can still steer the initial conditions if advance registration is not enforced.

All five designs therefore have measured or demonstrated weaknesses in their original unrestricted threat models.

The appropriate claim for chain 5 is narrower than "the quantum block cannot be steered": given an honestly fixed public schedule, fixed starting state, fixed reference model and canonical beacon values, the tested measurement-supplier choices do not change the physical trajectory.

#### Open limits of design B

The following are limitations of the design, not results established by the zero-gain attack table.

- **Measurement independence.** The supplied measurement does not influence the successor. An admitted histogram is evidence satisfying a numerical acceptance predicate. It is not the source of the next state's randomness.
- **Registration timing.** The schedule needs independent evidence of publication before any selecting pulse exists. Hashing the schedule alone establishes its contents, not when those contents were selected.
- **Experiment identity.** Registration must bind the specific experiment and its horizon. Selecting a favourable experiment or alias after examining outcomes must not be confused with a preregistered result.
- **Beacon trust.** The beacon is trusted completely. The injected `pulse_lookup` is neither authenticated nor bound into the initial tip, as identified in findings P1-Q5-02 and P1-Q5-09.
- **Lookup errors.** The implementation treats exceptions from the beacon lookup as missing pulses. An exception does not distinguish an unavailable pulse from a broken or dishonest lookup service.
- **Liveness.** A missing selecting pulse stalls the chain. There is deliberately no alternative pulse, because an alternative would reintroduce a selection mechanism for the producer or operator. This is finding P1-Q5-03.
- **Selective verification.** VERIFIED blocks are not a sample. Their frequency and outcome distribution may depend on the supplier's publication choices.
- **No enforced measurement deadline.** A scheduled beacon index establishes which value determines the physical transition. It does not establish that a purported hardware measurement was made or submitted within an external time window.
- **Provenance.** A classical program can fabricate an admissible small-system histogram. Unique provider labels and internally consistent circuit digests are not, by themselves, independently authenticated hardware receipts.
- **Evidence-history non-uniqueness.** Different valid measurements, or a REVEAL and a FAIL, can generate different evidence-chain tips for the same physical trajectory. The physical uniqueness claim is not a consensus, finality or settlement claim.
- **Downstream randomness.** Evidence-chain tips contain producer-selectable information. Their use as a source of randomness for a different protocol is not protected by the chain-5 successor-independence argument.
- **Economic accounting.** If payment is attached to measurement evidence, a separate settlement mechanism must prevent duplicate rewards for evidence associated with different histories or experiment aliases.
- **Quantum advantage.** The four-site reference model is cheaply calculable on a classical computer. An admitted measurement does not demonstrate either computational advantage or the necessity of quantum hardware for this state transition.
- **Classical block boundaries.** The physical basis is classical at each boundary. The region is not a continuously coherent quantum universe.
- **Hardware evidence.** No quantum-block chain has yet been used to advance the simulated region with actual quantum hardware measurements.

Sources: `runs/2026-12-16_qblock_chain5_beacon_schedule.md`; `docs/contracts/CONTRACT_QuantumBlock_v0.5.md`.

Both Grok and ChatGPT concluded that a design which allows measurement outcomes themselves to determine the successor, while denying the supplier an opportunity to retry, requires a stronger one-execution trust or enforcement assumption. This is their design conclusion, not a general impossibility theorem established by the project's experiments.

Design A is the nearest built relative of that approach. ChatGPT's proposed design C, in which a trusted execution mechanism would enforce a unique measurement attempt per parent, is a separate research question.

#### Reviewer scores and chronology

The scores below apply to the stated review scope and date. Individual contract scores, whole-dimension Quantum scores and white-paper readability scores are different quantities.

| Date | Scope | Reviewer | Score | Meaning |
| --- | --- | --- | --- | --- |
| 2026-12-14 | Quantum, whole dimension | Grok | 7.0 | Original selection could be steered; the preceding recorded score was 8.3 |
| 2026-12-15 | Quantum, after selection rule 3 | Grok | 6.0 | The quantum measurement's physical role had been reduced |
| 2026-12-15 | Quantum, chain 3 as merged | Grok | 6 | Whole-dimension assessment |
| 2026-12-15 | Quantum, own chain 4 | Grok | 8 | Author's assessment of own code; excluded from independent scoring |
| 2026-12-15 | Quantum, before chain-4 presign attack was measured | ChatGPT | 8.2 | Current assessment at that point |
| 2026-12-15 | Quantum, hypothetical tested chain 4 | ChatGPT | approximately 8.6 | Conditional estimate, not an attained score |
| 2026-12-15 | White paper v1.0.6, before changes | Grok | 7.0 | Earlier whole-paper review |
| 2026-12-15 | White paper v1.0.7 | Grok | 8 | Accuracy 8; honesty 9; newcomer comprehension 7 |
| 2026-12-15 | White paper v1.0.7, sections 1 to 4 | Gemini | 6 | Clarity 4; honesty 9 |
| 2026-12-16 run, before chain 5 landed | Quantum, whole dimension | Grok | 4/10 | Hardware evidence 4; integration 5; adversarial integrity 3; reproducibility 6 |
| 2026-12-16 run, before chain 5 landed | Quantum, whole dimension | ChatGPT | 8.1/10 | Reviewer assessment at the same earlier commit |

The final two quantum scores concern commit `0efb1d1`, before chain 5 landed. The scorecard uses the lower independent score, 4/10, until fresh whole-dimension reviews establish a replacement.

The fact that chain 5 was subsequently built and rerun does not retroactively change either reviewer's score.

Sources:

- `docs/ROADMAP_EVIDENCE.md`
- `runs/2026-12-15_qblock_chain3_backdate.md`
- `runs/2026-12-15_qblock_chain4_presign.md`
- `runs/2026-12-16_qblock_chain5_beacon_schedule.md`

Reviewer scores are evaluations, not physical measurements. Conditional scores must not be recorded as achieved scores.

#### Registration A: what remains before hardware

The proposed integration experiment is named `quantum-block-schwinger-four-site-v1`.

It remains specified but not frozen.

Before any quantum-block hardware time is used:

- Reconcile the proposed chain-5 contract and implementation, including the encoded layouts and permitted field values.
- Establish and verify an advance public registration for the beacon schedule.
- State the beacon trust assumptions and missing-pulse behaviour.
- Independently test the applicable circuit manifest, measurement auditor and evidence-admission rules.
- Define what constitutes independently authenticated hardware evidence.
- Define and enforce the attempt-accounting and settlement rules for any claim about measured work.
- Obtain fresh independent adversarial reviews of the whole design.
- Publish a frozen registration and retain its failures as failures.

A successful experiment under design B would establish that admitted hardware evidence and independently reproducible physical advancement can coexist in a registered chain.

It would not establish that measurements chose the next physical state.

The frozen standalone Schwinger-model hardware experiment remains separate and is not blocked by the unfinished quantum-block contract.

#### Reproduction entry points

The following are the principal scripts for the chain attack history:

    python experiments/qblock_steering.py
    python experiments/qblock_steering_v2.py
    python experiments/qblock_steering_v3.py
    python experiments/qblock_abort_retry.py 2000
    python experiments/qblock_abort_retry_v3.py
    python experiments/qblock_backdate_v3.py
    python experiments/qblock_backdate_v4.py
    python experiments/qblock_presign_v4.py
    python experiments/qblock_steer_v5.py
    python experiments/qblock_genesis_grind_v5.py

The individual run notes specify the accompanying tests, outputs and assumptions. Running a historical attack script against its historical implementation must not be confused with testing that attack against the current chain.

For the later chains, the run notes also contain the golden-file regeneration instructions.

No hardware access is required to replay these software attack experiments.

### Section 6.2: the audit design in full

- **Work assignment.** Each tick (or each cone claim), the work is split into regions. Workers claim regions, signed by their observer key. Because of the light cone, a region of side L at tick t+1 needs only a region of side L+2 at tick t, so workers are independent within a tick.
- **Commit first.** A worker publishes the Merkle root of its region's new state before any challenge exists.
- **Then get challenged.** Audit randomness must not exist until the commitment is fixed. Randomness from the previous block is not enough: the worker knows it while computing and could get only the audited cells right. In the proof-of-authority phase the coordinator can use the hash of the *next* block, which is fine because the coordinator is trusted anyway. Once producers are untrusted, a block producer could re-roll the next block to steer audits, so we switch to a public randomness beacon such as drand (the League of Entropy) or a commit-reveal scheme among auditors.
- **Spot audits catch widespread errors cheaply.** Auditors recompute k random cells from the committed parent state (checking only conserved totals is not enough: a wrong collision can conserve mass and momentum) (each needs only its neighbours). If a fraction f of a region's cells is wrong, the chance of catching it is 1 - (1 - f)^k. With f = 5% and k = 64 that is about 96%. Against a single wrong cell in a 32 × 32 × 32 region it is only about 0.2%.

  | Wrong fraction f | k = 16 | k = 64 | k = 256 |
  |---|---|---|---|
  | 1% | 15% | 47% | 92% |
  | 5% | 56% | 96% | ≈100% |
  | 20% | 97% | ≈100% | ≈100% |

- **Duplicates and bisection catch sparse cheating.** A random subset of regions is also computed by a second, randomly chosen worker. Which regions are duplicated is drawn from the same post-commit randomness as the audit cells, so a worker cannot know while computing whether its region will be checked; otherwise a cheater could simply cheat only on unchecked regions. If the two Merkle roots differ, a dispute walks down the Merkle tree to the first differing cell, which anyone can recompute in microseconds to settle who is wrong. This is how optimistic-rollup fraud proofs work. Duplicating a fraction d of regions costs about d extra compute and catches a cheater in any one region with probability d per tick, so a persistent cheater is caught quickly. For a cheater who corrupts one region every tick, the chance of escaping n ticks is (1 − d)^n, so with d = 10% the cheater is caught within 44 ticks with 99% probability (21 ticks at d = 20%). Interactive bisection of this kind is used in production by Arbitrum.
- **Missed errors do not fix themselves.** If a wrong transition escapes both checks and is accepted, honest workers then correctly evolve the corrupted state, and later audits only compare each tick with its accepted predecessor, so they will never flag it. Accepted history is therefore final only after a **challenge window** (as with optimistic rollups): during that window anyone may replay any past tick from its committed predecessor and submit a fraud proof. A successful challenge rolls the chain back to the last correct block, penalises the cheater, and recomputes from there. In cone mode, where claims overlap and build on each other, every claim records the parent layer roots it depended on; a successful challenge walks this dependency graph and invalidates every later claim that used the bad one, and only those are recomputed. Because the whole chain is replayable from the seed, a full re-verification is always possible, just expensive. Optimistic rollups on Ethereum use about a week, because they must allow time for strangers to notice and respond. In our proof-of-authority phase the only goal is to give honest re-checkers time to run, so a proposed starting value is "1,000 ticks or 24 hours, whichever is longer", to be tuned in Phase 3. **[Open question 6]**

---
```

NUMBER TABLE

```
NUMBER PROVENANCE TABLE

All repository paths below are pinned to commit
37d562091f8aeabf43600468570768f654d65759.

Each row below identifies the numbers covered, the source file and its
one-based line number, followed by the exact source line.

A row may cover several numbers belonging to the same source line.
Equivalent decimal formatting is intentional: for example, 0.970 and
0.97 denote the same reported share.

Document section numbers, chain numbers, contract versions, experiment
identifiers, finding identifiers and digits embedded in filenames are
identifiers rather than newly measured numerical quantities.

FILE KEY

W       docs/WHITEPAPER.md
R       docs/ROADMAP.md
E       docs/ROADMAP_EVIDENCE.md
Q1      runs/2026-12-14_quantum_block_and_checkpoints.md
Q2      runs/2026-12-15_qblock_chain2_select3_abort_retry.md
Q3      runs/2026-12-15_qblock_chain3_backdate.md
Q4      runs/2026-12-15_qblock_chain4_presign.md
Q5      runs/2026-12-16_qblock_chain5_beacon_schedule.md
FEZ     runs/2026-12-12_walk_hardware_ibm_fez.md
KING    runs/2026-12-13_walk_replication_ibm_kingston.md
PLAN    runs/2026-12-13_walk_momentum_plan.md
KPHASE  runs/2026-12-13_walk_momentum_ibm_kingston.md
FPHASE  runs/2026-12-14_walk_momentum_v2_ibm_fez.md
S1      src/simtheory/quantum/qblock.py
S2      src/simtheory/quantum/qblock_chain2.py
S3      src/simtheory/quantum/qblock_chain3.py
S4      src/simtheory/quantum/qblock_chain4.py
S5      src/simtheory/quantum/qblock_chain5.py
V5      docs/contracts/CONTRACT_QuantumBlock_v0.5.md
A1      experiments/qblock_steering.py
A2      experiments/qblock_steering_v2.py
A3      experiments/qblock_steering_v3.py
B4      experiments/qblock_backdate_v4.py
J4      runs/2026-12-15_qblock_backdate_v4.json
J5      runs/2026-12-15_qblock_steer_v5.json


A. UNCHANGED APPENDIX C: LATTICE SPEEDS, CONE CLAIMS, FIELDS AND AUDITS

The following are the exact inherited lines. They are also retained
verbatim in the replacement Appendix C. No new measurement is claimed.

6; 26; √3; 1.73; 1; 3n; 0.58; 2D; 3D
W:620
- **Neighbourhoods and direction bias.** A rule may read the 6 face neighbours (von Neumann) or all 26 (Moore). With 26 neighbours a signal can step diagonally, so along a body diagonal it covers √3 ≈ 1.73 lattice units per tick, while along an axis it covers 1. With 6 neighbours the reverse happens: reaching the diagonal point (n, n, n) takes 3n ticks, so diagonal signals are slower (about 0.58 units per tick). Either way the raw lattice has a preferred direction, which real physics does not (it is isotropic). Lattice physicists fix this by choosing rules whose large-scale behaviour is isotropic, for example the hexagonal lattice in 2D (section 4.1) or weighted velocity sets in 3D. We will measure the remaining direction bias rather than assume it away.

Four speeds; 12 directions; Phases 1 and 4
W:621
- **Speed limit is not the speed of light.** Four different speeds must not be confused: the *graph cone* (the furthest a rule can reach, exactly one neighbour step per tick); the *model speed* c that a field rule is designed to have; the *phase* and *group* velocities that simulated waves actually have, which on a lattice depend on wavelength and direction; and the speed of a visible front, which depends on the threshold used to see it. Only the first is exact. The others are measured over at least 12 directions and several wavelengths in Phases 1 and 4. Lattice rotational symmetry at long wavelengths is not Lorentz invariance, and nothing in this project shows that a lattice underlies real spacetime.

s - 1; layer 0; s = 4; 3D; Phase 2
W:625
A cone claim must commit to every intermediate layer of its cone, not just the final region. Without those intermediate commitments, an auditor checking one output cell would have no trusted inputs and would have to recompute that cell's whole backward cone to genesis, which is not cheap. With them, cone claims are checked like box-mode work (section 6): a spot audit recomputes a cell at tick s from the committed layer at tick s - 1, and a dispute first bisects over ticks to the first layer where two workers disagree, then over the Merkle tree to the first differing cell. Layer 0 needs no commitment, because anyone can regenerate it from the seed. Two claims about overlapping regions must also agree on the cells they share; a mismatch is a dispute, settled the same way. Committing every layer costs extra hashing, comparable per cell update to box mode (section 8 gives the budget). To cut that, a claim may commit only every s-th layer (for example s = 4) plus the final one: a spot audit then recomputes a cell from the committed layer s ticks earlier, which needs a cone of radius s (a few hundred cells in 3D for s = 4), still cheap and local, and a dispute bisects to an s-tick segment before descending the Merkle tree. The stride is tuned in Phase 2. A useful built-in test: a region computed through a cone must equal, bit for bit, the same region taken from a full box run that is large enough not to feel its walls.

1966; v0.2; 1993; 1D; Courant 1; ±3%; 0.02%; 10,000;
30,000; 0.1%; 10^6; zero; 1/2; 1/4; 14%; 46%; 100,000;
0.005%; 2D; 3D; 1/√2; 1/√3
W:629
- **Electromagnetism, what we found.** The Yee scheme (1966) updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed. In exact arithmetic it conserves a slightly modified discrete energy, not the plain sum of squared fields. Fixed-point arithmetic is harder than v0.2 said. An integer leapfrog update can always be made bit-exactly reversible (as in integer molecular dynamics, Levesque and Verlet 1993), but reversible is not the same as energy-conserving: an invertible integer map can still grow the sum of squares. Our 1D experiment (experiments/integer_yee_1d.py in the repo) found no energy drift only at Courant number 1, the special time step where no rounding is needed (the simple energy still oscillates by about ±3%, and its trend is about 0.02% per 10,000 ticks over 30,000 ticks). Even that needs a caveat: Courant 1 is the stability limit, where the checkerboard (shortest-wavelength) mode grows linearly in amplitude. Our rounded starting pulse contained a tiny checkerboard component, invisible at 30,000 ticks (0.1% of the energy) but, by a closed-form calculation of the mode's growth (not a direct run), larger than the whole starting energy by 10^6 ticks; with that component removed first, the mode stays exactly zero and energy stays bounded. At Courant numbers 1/2 and 1/4, where rounding is needed, energy grew steadily, by 14% to 46% per 10,000 ticks, **but that drift turned out to come from the rounding rule, not from rounding as such**: the script rounded halves upward, a systematic bias. With unbiased round-half-to-even (experiments/integer_yee_rounding.py), the scheme's own discrete energy stayed within about 0.1% over 100,000 ticks at both Courant numbers, with a residual trend near 0.005% per 10,000 ticks. That is one 1D test with one pulse; it makes Track A more promising but proves nothing about 2D or about all initial data. In 2D and 3D the Yee scheme is only stable at Courant numbers up to 1/√2 and 1/√3, so rounding cannot be avoided there.

2D; 64-bit; 128-bit; 1/2; 1/4; 10^5; open question 4
W:630
- **Electromagnetism, the plan: two tracks.** *Track A (the faithful target):* 2D Yee (TE mode) in 64-bit fixed point with 128-bit intermediate products, round-to-nearest-even, overflow rejected, Courant number 1/2 or 1/4, measuring both the plain energy and the scheme's own discrete energy against a 64-bit floating-point reference. Whether its energy stays bounded over 10^5 ticks is a **test, not a theorem**; it may fail. *Track B (an exact transport automaton, not a fallback):* a "shift and scatter" integer model in which each tick applies, inside every cell, a fixed swap-and-sign-flip of the cell's integer field channels, then moves each channel one cell along its direction. Both steps only rearrange numbers and flip signs, so the sum of squares of all channels is conserved **exactly, every tick, forever** (barring overflow), and the update is exactly reversible. The catch is severe: each channel's value moves whole, so a pulse never splits, spreads or interferes. Track B therefore cannot show wave behaviour (dispersion, interference, polarisation, divergence constraints) at all; it is a baseline for the ledger and its invariant checks, **not a model of light and not a fallback for Track A**. The trade-off is forced: among linear maps given by square integer matrices, the only ones that preserve the plain sum of squares exactly are such signed permutations (nonlinear maps and other discrete energies are not covered by this argument and remain open), so a rotation-like Yee update with rounding cannot preserve it exactly; exact rational schemes that do (Cayley-type updates) need a global solve and break locality. If Track A fails, we raise precision or change the scheme, report electromagnetism as an open problem, and say so; we never hide drift by rescaling or clipping the fields. **[Open question 4]**

3D; 2D; ∇²; 4π; open question 5
W:631
- **Gravity: a scalar toy, in 3D only.** Newton's gravity acts instantly at a distance, which breaks our locality rule. We will use a scalar potential φ obeying a wave equation that travels at a finite speed c_g and is sourced by mass density, chosen so that a static source gives Newton's ∇²φ = 4πGρ; tokens feel the force −∇φ. This reproduces Newtonian gravity only for slow bodies in weak fields, and only in 3D: in 2D the same equation gives a logarithmic potential, so 2D orbits cannot be compared with Kepler's laws. A periodic box also needs a uniform background subtracted. A finite-speed scalar field produces its own artefacts (orbit drift from retardation) and is **not** general relativity: it gets light bending wrong, has no tensor gravitational waves and gets perihelion precession wrong. Demos test the static limit first, then slow orbits as c_g/v grows, and state at least one known failure next to the results. **[Open question 5]**

t+1; L+2
W:641
- **Work assignment.** Each tick (or each cone claim), the work is split into regions. Workers claim regions, signed by their observer key. Because of the light cone, a region of side L at tick t+1 needs only a region of side L+2 at tick t, so workers are independent within a tick.

1 - (1 - f)^k; 5%; 64; 96%; 32 × 32 × 32; 0.2%
W:644
- **Spot audits catch widespread errors cheaply.** Auditors recompute k random cells from the committed parent state (checking only conserved totals is not enough: a wrong collision can conserve mass and momentum) (each needs only its neighbours). If a fraction f of a region's cells is wrong, the chance of catching it is 1 - (1 - f)^k. With f = 5% and k = 64 that is about 96%. Against a single wrong cell in a 32 × 32 × 32 region it is only about 0.2%.

16; 64; 256
W:646
  | Wrong fraction f | k = 16 | k = 64 | k = 256 |

1%; 15%; 47%; 92%
W:648
  | 1% | 15% | 47% | 92% |

5%; 56%; 96%; ≈100%
W:649
  | 5% | 56% | 96% | ≈100% |

20%; 97%; ≈100%
W:650
  | 20% | 97% | ≈100% | ≈100% |

(1 − d)^n; 10%; 44; 99%; 21; 20%
W:652
- **Duplicates and bisection catch sparse cheating.** A random subset of regions is also computed by a second, randomly chosen worker. Which regions are duplicated is drawn from the same post-commit randomness as the audit cells, so a worker cannot know while computing whether its region will be checked; otherwise a cheater could simply cheat only on unchecked regions. If the two Merkle roots differ, a dispute walks down the Merkle tree to the first differing cell, which anyone can recompute in microseconds to settle who is wrong. This is how optimistic-rollup fraud proofs work. Duplicating a fraction d of regions costs about d extra compute and catches a cheater in any one region with probability d per tick, so a persistent cheater is caught quickly. For a cheater who corrupts one region every tick, the chance of escaping n ticks is (1 − d)^n, so with d = 10% the cheater is caught within 44 ticks with 99% probability (21 ticks at d = 20%). Interactive bisection of this kind is used in production by Arbitrum.

1,000 ticks; 24 hours; Phase 3; open question 6
W:653
- **Missed errors do not fix themselves.** If a wrong transition escapes both checks and is accepted, honest workers then correctly evolve the corrupted state, and later audits only compare each tick with its accepted predecessor, so they will never flag it. Accepted history is therefore final only after a **challenge window** (as with optimistic rollups): during that window anyone may replay any past tick from its committed predecessor and submit a fraud proof. A successful challenge rolls the chain back to the last correct block, penalises the cheater, and recomputes from there. In cone mode, where claims overlap and build on each other, every claim records the parent layer roots it depended on; a successful challenge walks this dependency graph and invalidates every later claim that used the bad one, and only those are recomputed. Because the whole chain is replayable from the seed, a full re-verification is always possible, just expensive. Optimistic rollups on Ethereum use about a week, because they must allow time for strangers to notice and respond. In our proof-of-authority phase the only goal is to give honest re-checkers time to run, so a proposed starting value is "1,000 ticks or 24 hours, whichever is longer", to be tuned in Phase 3. **[Open question 6]**


B. HADAMARD WALK AND PHASE-SENSITIVE HARDWARE EXPERIMENTS

3 to 4 qubits; 123 gates
W:195
The experiments used circuits ranging from three to four qubits and reaching 123 two-qubit gates. [runs/2026-12-12_walk_hardware_ibm_fez.md]

√2; t = 3 to 7; 123; 8,192; 1%; 0.7%; 95%; 1.2%;
t ≤ 2; 2026-12-13; -0.011; -0.089; PR 48; 1/2;
ticks 2 to 6; 0.57 to 0.92; 11 of 50,000
W:636
- *Contract 1, Hadamard walk.* An exact integer automaton (amplitudes are Gaussian integers over a power of √2), gate circuits checked against it in CI, and one hardware run: IBM Fez, five circuits with t = 3 to 7 (up to 123 two-qubit gates), 8,192 shots, no error mitigation. Total variation distance to the exact quantum walk 0.03 to 0.11, to the classical random walk 0.23 to 0.43; all five pass the frozen per-circuit rule, which asks that the measured distribution be less than half as far from the quantum walk as from the classical one, with a bootstrap bound (the frozen rule for the run as a whole is weaker: t = 3 and at least three of the other four; the bootstrap bound's 1% false-pass budget per circuit is supported by simulation, measured 0.7% with a 95% interval reaching 1.2%, not proved) (`runs/2026-12-12_walk_hardware_ibm_fez.md`). For t ≤ 2 the quantum and classical walks have the same distribution, so the rule starts at t = 3, where they first differ. **Replicated on a second device** (IBM Kingston, 2026-12-13; registration committed before the job; `runs/2026-12-13_walk_replication_ibm_kingston.md`): the same frozen rule, five of five circuits pass. Kingston was noisier than Fez on every circuit and two margins are thin (at t = 5 the bound is −0.011 where a pass needs it below zero; Fez had −0.089), so this is a replication of the verdict, not of the margins. Both devices are IBM superconducting processors of the same family. The distribution test cannot see phases. A **phase-sensitive test** is therefore frozen (pull request 48, in review): after the walk the position register is Fourier-transformed and read out as momentum, where a state with no coherence between positions gives exactly zero interference contrast. A circuit passes only if both hold: a lower bound on the contrast above 1/2, and closeness of the measured distribution to the coherent prediction (the second because a wrong state can show high contrast). The verdict rests on ticks 2, 3 and 4; ticks 5 and 6 are reported. On noise models of two devices the contrast is 0.57 to 0.92; in a stress test the rule wrongly passed 11 of 50,000 states built to sit on its boundary. **It has not run on hardware.**

NOTE: the last sentence of W:636 is obsolete; it is quoted above solely
as the exact source line for its still-valid numbers.

99.5%
KING:29
| t | 2q gates | TV to quantum (Fez / Kingston) | TV to classical (Fez / Kingston) | S (Fez / Kingston) | upper 99.5% (Fez / Kingston) | Kingston verdict |

Position-distribution numerical rows:

KING:31
| 3 | 19 | 0.029 / 0.071 | 0.230 / 0.226 | -0.086 / -0.042 | -0.070 / -0.025 | PASS |

KING:32
| 4 | 45 | 0.061 / 0.079 | 0.363 / 0.368 | -0.121 / -0.105 | -0.102 / -0.089 | PASS |

KING:33
| 5 | 71 | 0.091 / 0.149 | 0.389 / 0.355 | -0.104 / -0.028 | -0.089 / -0.011 | PASS |

KING:34
| 6 | 97 | 0.089 / 0.106 | 0.370 / 0.353 | -0.096 / -0.070 | -0.077 / -0.052 | PASS |

KING:35
| 7 | 123 | 0.113 / 0.130 | 0.425 / 0.413 | -0.099 / -0.077 | -0.078 / -0.055 | PASS |

Ideal contrast 1; dephased contrast 0

PLAN:34
- **Statistic**: interference contrast C = ⟨p − d, q − d⟩ / ⟨q − d, q − d⟩. C = 1 for the ideal walk.

PLAN:35
  For any state with no coherence between positions, whatever its coin does, the expected C is exactly 0

Registered threshold 1/2 and verdict ticks:

PLAN:38
- **Rule (frozen)**: 8192 shots per circuit, t = 2, 3, 4, 5, 6. A circuit passes if both hold over 1000

PLAN:39
  deterministic resamples: (contrast) the smallest C is above 1/2; (closeness) the largest total-variation

PLAN:40
  distance to the prediction is below half the distance between the prediction and the rival. The run passes

PLAN:41
  if t = 2, 3 and 4 pass. Ticks 5 and 6 are measured and published with the same tests but do not enter the

11 of 50,000:
PLAN:82
The rule wrongly passed 11 of 50,000 boundary states (0.02%); worst single row 4 of 2,000. The contrast test

Fez hardware phase numerical rows:

FPHASE:34
| 2 | 14 | 0.865 (0.826) | PASS | 0.043 (0.061) | 0.125 | PASS | yes |

FPHASE:35
| 3 | 21 | 0.922 (0.863) | PASS | 0.040 (0.057) | 0.125 | PASS | yes |

FPHASE:36
| 4 | 53 | 0.722 (0.643) | PASS | 0.069 (0.086) | 0.107 | PASS | yes |

FPHASE:37
| 5 | 79 | 0.641 (0.577) | PASS | 0.089 (0.108) | 0.104 | **fail** | no |

FPHASE:38
| 6 | 105 | 0.658 (0.611) | PASS | 0.121 (0.139) | 0.164 | PASS | no |

Kingston hardware phase numerical rows:

KPHASE:20
| 2 | 14 | 69, 68, 67 | 0.807 (0.773) | PASS | 0.123 (0.139) | 0.125 | **fail** | yes |

KPHASE:21
| 3 | 21 | 69, 68, 67 | 1.079 (1.021) | PASS | 0.104 (0.123) | 0.125 | PASS | yes |

KPHASE:22
| 4 | 53 | 57, 67, 68, 66 | 0.836 (0.763) | PASS | 0.078 (0.097) | 0.107 | PASS | yes |

KPHASE:23
| 5 | 79 | 136, 123, 122, 124 | 0.632 (0.576) | PASS | 0.103 (0.122) | 0.104 | fail | no |

KPHASE:24
| 6 | 105 | 142, 143, 144, 136 | 0.713 (0.676) | PASS | 0.100 (0.117) | 0.164 | PASS | no |


C. SCHWINGER MODEL

Four sites; 40/41; 9/41; 2016; 1/20; four review rounds;
8.5; 9.2; 9.5; 9.6; PR 49; ticks 2 to 7; 16,384; three tests;
17; 1%; 1/10; three quarters; two ambiguities; 17 of 17;
0.028; 0.036; six sites; three ticks; 100 gates
W:637
- *Contract 2, Schwinger model.* Four sites, gate angles with rational cosine and sine (40/41, 9/41), so every amplitude is a Gaussian integer over a common denominator and unitarity and charge conservation are integer identities (`src/simtheory/contracts/schwinger.py`; parameters after Martinez et al. 2016). The first draft rule kept only shots with total charge zero and asked two things: is the particle density within 1/20 of exact, and is the output closer to the model than to the same model with the electric field removed. ChatGPT, the contract's owner, reviewed it in four rounds (contract score 8.5, 9.2, 9.5, 9.6) and the rule was then frozen (pull request 49, in review; registration `schwinger-n4-v1`, its hash in the contract): four sites, ticks 2 to 7, 16,384 shots, three tests with exact integer comparisons and no bootstrap; all 17 tests must pass. Under the assumption of independent, identically distributed shots, the finite-sample inequalities bound the chance of falsely accepting a violated registered criterion at 1% per test and per run. That does not cover arbitrary systematic hardware errors, drift, or quantum evolutions that cannot be told apart in the measured basis. What is tested is the distribution of outcomes conditional on measured total charge zero: kept and discarded counts are both published, and a circuit that discards more than half its shots fails. A pass would establish that conditional agreement, not unconditional device fidelity and not a full verification of the quantum evolution. The third test, an absolute limit of 1/10 on the distance to the model's distribution, was added because the draft rule **passed a wrong model**: a field at three quarters of its strength. The contract also states two exact ambiguities that counts in this basis cannot resolve. On noise models of two IBM devices the frozen rule passes 17 of 17 with thin margins (at the last tick the density error is 0.028 against 0.036 allowed), so a real device may fail it, and the result is published either way. Six sites lose the signal after about three ticks (roughly 100 two-qubit gates). **None of this is hardware data.**

80 seconds
W:251
Noise-model experiments have been performed, but the registered physical-hardware experiment has not yet run. Its outcome is therefore unknown. It is estimated to need about 80 seconds of machine time on IBM's free plan. [docs/ROADMAP.md; docs/ROADMAP_EVIDENCE.md]


D. ORIGINAL QUANTUM BLOCK AND INTEGRATION SUPPORT

Four sites; six neutral states; 4,096 shots; two ticks;
1,000,000; 80%; 0.10; 0.20; 543 bytes

Q1:8
**Contract.** `docs/contracts/CONTRACT_QuantumBlock_v0.1.md` (ChatGPT, this morning). A four-site Schwinger region

Q1:9
is classical at block boundaries: one of six charge-neutral states. A block carries the measured histogram (4096

Q1:10
shots) of the two-tick circuit started from the parent state. A validator recomputes, with integers only: the exact

Q1:11
reference distribution quantised to a denominator of 1,000,000; the acceptance rule (at least 80% of shots neutral,

Q1:12
total variation distance at most 0.10, mean particle number within 0.20); and the successor state, which is the

Q1:13
neutral state found at a hash-derived position in the cumulative histogram. Charges and electric links follow from

Q1:14
the state by Gauss's law. A 543-byte record binds all of it.

Six blocks; ten forged records

Q1:18
`experiments/quantum_block_demo.py` and the golden file `tests/golden/quantum_block_v0_1.json` (six blocks, ten

Q1:19
forged records that must be refused) for a second implementation.

6% noise; four-bit words

Q1:24
**Every histogram here is synthetic**: hash-derived draws from the reference distribution with 6% of shots replaced

Q1:25
by uniform four-bit words, a stand-in for a device. This is NOT a hardware result.

40 histograms; neutral basis identifiers 3, 5, 6, 9, 10, 12

Q1:36
Q16: 40 admitted histograms for the same parent select successors [3, 5, 6, 9, 10, 12]

No advancement without a record; original zero height
Q1:37
Q17: with no record the region stays at state 5, height 0; there is no other way to advance it

Nine Go tests

E:37
- Second-language verifier. `impl/go/qblock/main.go` (written by ChatGPT, built unchanged, 9 tests, run in CI) closes that open item.

Seven circuit files; six physics circuits; two parts per 1,000,000

E:40
- Frozen circuits. `experiments/qblock_freeze_circuits.py` writes the seven OpenQASM 3 files of Registration A under `experiments/frozen_circuits_regA/` with their digests. `tests/test_qblock_frozen_physics.py` (written by Claude) confirms that each of the six physics circuits, simulated exactly, gives the contract's reference distribution to within 2 parts in 1,000,000.

Six targets; complete original steering

E:1147
- Starting from the first block, a producer can select any of the six neutral states using a histogram that passes the acceptance rule.


E. RECORD FORMATS AND CONTRACT DISCREPANCIES

543 bytes
S1:32
RECORD_LENGTH = 543

Chain 2: 209, 688, 77 bytes;
unadopted proposal: 549, 513, 351 bytes

Q2:40
ChatGPT's draft `CONTRACT_QuantumBlock_v0.2` (16,000 words, kept in `handoff/raw/`) keeps rule 2 with a stated bias budget and specifies record lengths of 549, 513 and 351 bytes; the tested code uses 209 (COMMIT), 688 (REVEAL) and 77 (FAIL). A shorter v0.3 that follows the decision above and the tested layouts has been requested.

Chain 3: 209, 688, 150 bytes

S3:46
assert _COMMIT.size == 4 + 4 + 1 + 64 + 32 + 8 + 64 + 32

S3:47
assert _REVEAL.size == 4 + 4 + 1 + 32 + 543 + 8 + 64 + 32

S3:48
assert _FAIL.size == 150

DERIVATION: COMMIT = 209 and REVEAL = 688 by summing the
source assertions. Chain-3 FAIL length is explicitly asserted.

Chain 4: 209, 696, 158, 140 bytes

S4:41
_COMMIT = struct.Struct("<4sIB64s32sQ64s32s")

S4:43
_REVEAL = struct.Struct("<4sIB32s543sQ64sQ32s")

S4:45
_FAIL = struct.Struct("<4sIB32sIQ64sBQ32s")

S4:49
assert _RECEIPT.size == 4 + 32 + 8 + 32 + 64

DERIVATION:
COMMIT = 209, same encoded shape as chain 3.
REVEAL = 688 + 8 = 696 bytes, added arrival-pulse field.
FAIL = 150 + 8 = 158 bytes, added arrival-pulse field.
Receipt = 4 + 32 + 8 + 32 + 64 = 140 bytes.
These are encoding calculations, not experimental measurements.

Chain 5: 664, 129 bytes

S5:34
_REVEAL = struct.Struct("<4sIB32sQQ64s543s")

S5:36
_FAIL = struct.Struct("<4sIB32sQQ64sII")

S5:38
assert _REVEAL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 543

S5:39
assert _FAIL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 4 + 4

DERIVATION: evaluating the respective source assertions gives
664 and 129 bytes.

Contract discrepancy: 663 and 128 bytes

V5:193
    <4sI32sQQ64s543s

V5:207
2.6.4. The total REVEAL record length is analytically 663 bytes.

V5:223
    <4sI32sQQ64sII

V5:238
2.7.4. The total FAIL record length is analytically 128 bytes.

Reason code zero in implementation

S5:31
REASON_ORDINARY = 0

S5:280
            raise Reject(R_REASON, "reason code must be 0")

Contrasting proposed contract requirement

V5:246
2.7.7. reason_code is producer-supplied opaque uint32 metadata in the core protocol. No individual reason code establishes that an asserted external event occurred.


F. CHAIN 1 AND CHAIN 2 ATTACKS

Six exact-search targets; 4,096-shot histograms

A1:4
For the genesis parent (basis 5, height 1) finds, for each of the six neutral

A1:5
states, a 4096-shot histogram that passes the acceptance rule and selects that

10,000 honest histograms

A1:10
Then draws 10_000 honest histograms with random.Random(20261214) from the

A1:11
reference weights and reports selection fractions and acceptance fraction.

A1:116
    N = 10000

100,000 beacon values; reference 0.2217; attacked share 0.3217;
gain 0.10; original underestimated gain 0.01; PR 68

E:38
- Selection that cannot be steered. `src/simtheory/quantum/qblock_select2.py` (written by Grok) makes the producer commit to the histogram before a public beacon value picks the successor. `experiments/qblock_steering_v2.py` measures what an attacker can still do over 100,000 beacon values: the chance of a chosen target can be raised by up to 0.10 (for example from 0.2217 to 0.3217), against certainty under the first rule. The first figure published here, a gain of about 0.01, was wrong: the search had been too narrow, and the automated review of pull request 68 found the larger gain. The remaining bias comes from the tolerance of the acceptance rule and has to be dealt with in the contract. A commit that is never revealed must be recorded as a failed block that uses up the job label. This is code, not yet contract text: CONTRACT_QuantumBlock v0.2 is still to be written and reviewed, including how the commit time is proven.

38 tests; 20 seeded faults

Q2:7
| `src/simtheory/quantum/qblock_chain2.py`, `tests/test_qblock_chain2.py`, `tests/test_qblock_chain2_mutants.py`, `experiments/qblock_chain2_golden.py` | Grok | ruff and mypy clean; 38 tests and 20 seeded faults pass; golden file regenerated twice, sha256 99e0234b...aca924 both times, equal to the value Grok reported |

Seven tests; gain 0.0999; 0.3215; 0.2217; gain 0;
pass rate 1.000; 200 per mille; 0.980 at 300 per mille

Q2:8
| `src/simtheory/quantum/qblock_select3.py`, `tests/test_qblock_select3.py`, `experiments/qblock_steering_v3.py` | Grok | 7 tests pass; rule 2 gain +0.0999 (share 0.3215 against 0.2217), rule 3 gain 0 by construction; honest pass rate 1.000 up to noise 200 per mille, 0.980 at 300 |

200 trials per noise level

A3:39
def noise_study(basis: int = 5, noises: tuple[int, ...] = (0, 60, 100, 150, 200, 300),

A3:40
                 n: int = 200) -> dict[int, float]:

2,000 trials; target state 6

Q2:15
Measured through the real chain code (`python experiments/qblock_abort_retry.py 2000`, output in `runs/2026-12-15_qblock_abort_retry.json`), one block from the vacuum state, target state 6:

Abort-and-retry formula and numerical rows:

Q2:17
| Retries allowed | Share of target | 1 - (1 - p)^(r+1) | Mean FAIL records |

Q2:19
| 0 | 0.2225 | 0.2225 | 0 |

Q2:20
| 1 | 0.3880 | 0.3955 | 0.777 |

Q2:21
| 3 | 0.6465 | 0.6346 | 1.861 |

Q2:22
| 10 | 0.9385 | 0.9372 | 3.191 |

0.10 acceptance tolerance

Q2:36
The claim made for the quantum block changes accordingly: a verified measurement licenses the step; it does not choose it. The reason is a bound, not a preference: when the reported histogram chooses the successor, the producer's per-block bias equals the acceptance tolerance (0.10 here), and the tolerance cannot go below device noise.

Corrected detection of all 20 mutations

Q2:48
- The chain 2 fault harness counted a fault whose pattern was no longer in the source as caught. One of the 20 (`m19`) was in that state, so only 19 had really been applied. The pattern is corrected, the exact-once check now runs outside the exception handler, and all 20 are applied and caught.


G. CHAIN 3

Date 2026-12-15

Q3:1
# Quantum block: chain 3 collected and run, and the backdated-commit finding (2026-12-15, 2 PM ET run)

67 tests; 24 planted faults

Q3:7
| `src/simtheory/quantum/qblock_chain3.py`, `tests/test_qblock_chain3.py`, `tests/test_qblock_chain3_mutants.py`, `experiments/qblock_chain3_golden.py` | Grok | ruff and mypy clean after formatting; 67 tests pass, including 24 planted faults, each applied exactly once to a temporary copy and each caught; the golden file reproduces Grok's hash (5a6e3a60...) |

500 trials; 0.240; 0.218; 0.220; 0.236; standard error approximately 0.02

Q3:8
| `experiments/qblock_abort_retry_v3.py` | Grok | 500 trials: honest share 0.240; abort-and-retry 0.218, histogram shaping 0.220, commit timing 0.236. No gain beyond sampling noise (one standard error is about 0.02) |

400 trials

Q3:17
A producer who names an old pulse therefore already knows the selecting pulse, can try many digests offline, and keeps the one that maps to the target. Measured through `Chain3.append_commit`, `append_fail` and `append_reveal` (400 trials, target = the most likely honest outcome, synthetic histograms, fake beacon):

32-byte digest; candidate-probability formula

Q3:19
| Digests tried | Closed with FAIL (any 32 bytes as digest) | Closed with REVEAL (each candidate a passing histogram) | 1 - (1 - p)^r |

Backdating table and main-text numbers:

Q3:21
| 1 | 0.235 | 0.250 | 0.2475 |

Q3:22
| 4 | 0.6525 | 0.660 | 0.6794 |

Q3:23
| 16 | 0.9875 | 0.9925 | 0.9894 |

Q3:24
| 64 | 1.000 | 1.000 | 1.000 |

Corrected 24 mutants

Q3:34
- The fault harness counted a fault whose pattern no longer matched the source as caught. Two of the 24 (m04, m22) had gone stale when the file was reformatted, and a third (m03) was an `assert False` at import that proved nothing. The harness now fails on a stale pattern, and the three are replaced by real wrong behaviours. All 24 are applied and caught.


H. CHAIN 4

Date 15 December 2026

Q4:1
# Quantum chain 4 collected and run; two new holes measured (15 December 2026, 8 PM run)

RFC 8032 section 7.1; vectors 1 to 3; 12 tests; 60 random comparisons

Q4:9
| `src/simtheory/quantum/ed25519.py` (pure Python, no dependency) | RFC 8032 section 7.1 vectors 1 to 3 pass in a test written here (`tests/test_ed25519.py`, 12 tests); 60 random keys and messages agree with the `cryptography` library on public key, signature and verification (one-off check, not in CI) |

50 and 51 tests

Q4:11
| `tests/test_qblock_chain4.py` | 50 passed as received (one, `test_at_least_fifty`, was `assert True`; removed). 51 pass after the review fixes below |

33 initially reported mutant detections; eight false; 31 actual

Q4:12
| `tests/test_qblock_chain4_mutants.py` | 33 passed as received, but see the review below: 8 of those kills were not real. 31 real mutants pass after the harness was rewritten |

200 of 200; 1-of-1; 0.995; 2-of-3; 50 of 50

Q4:14
| `experiments/qblock_backdate_v4.py` | honest witness: 200 of 200 backdated commits rejected; one colluding witness under a 1-of-1 rule: share 0.995; 2-of-3 rule: 50 of 50 rejected |

Sixteen candidate digests

B4:140
    collude_hits = sum(1 for t in range(trials) if colluding_m1(t, target, 16) == target)

Honest baseline 0.305

J4:15
  "honest_share": 0.305,

Gain 0.690

J4:9
    "gain": 0.69,

Attacked share 0.995

J4:11
    "share": 0.995

The literal zero gain fields in the script:

B4:163
        "abort_retry_gain": 0.0,

B4:164
        "histogram_shaping_gain": 0.0,

B4:165
        "commit_timing_gain": 0.0,

Presign and withholding: 0.2217 exact target share; 200 trials

Q4:27
Share of trials in which the wanted state (exact share 0.2217) is reached, 200 trials, every block passing Chain4's own checks and counted VERIFIED (`runs/2026-12-15_qblock_presign_v4.json`):

Probability formula

Q4:29
| Candidates | presign | withhold | bound 1 - (1 - p)^R | witness that signs one commit per parent (both attacks) |

Presign and withholding table and main-text numbers:

Q4:31
| 1 | 0.205 | 0.205 | 0.222 | 0.205 |

Q4:32
| 4 | 0.625 | 0.650 | 0.633 | 0.205 |

Q4:33
| 16 | 0.970 | 0.975 | 0.982 | 0.205 |

Two byte-replay tests

Q4:39
`Chain4.append` rebuilds each record from the chain's own state and never compares the `prev_head` stored in a COMMIT, REVEAL or FAIL, or the `commit_hash` stored in a REVEAL or FAIL, with what it computed. A file whose records carry wrong link fields replays to the same tips as the honest file (`tests/test_qblock_presign_v4.py`, two tests). No steering gain, but two different byte files stand for one chain, so a published file's hash does not pin its content. Same class as the FAIL-record finding the automated review made on chain 3.

PR 71; three findings

Q4:41
## Automated review of pull request 71 (three findings, all real, all fixed in this pull request)

Two FAIL closures lacking receipts

Q4:45
3. **The golden file could not be replayed from its own bytes**: the two FAIL blocks lacked their receipts. They are now stored, and `test_golden_file_replays_from_its_own_bytes_without_the_witness_secret` replays all four blocks through `Chain4.append`.


I. CHAIN 5

Date 2026-12-16; proposed v0.5 contract

Q5:3
Date: 2026-12-16 (Eastern Time). Code by Grok (handoff/raw/RAW_QBlockChain5_Part1..3_Grok_2026-12-16.md), rerun and reviewed by Claude. Contract: docs/contracts/CONTRACT_QuantumBlock_v0.5.md (ChatGPT, PROPOSED, not frozen). Adversarial review: handoff/raw/RAW_DesignB_Review_ContractV05_ChatGPT_2026-12-16.md.

Selecting-pulse equation and physical successor inputs

Q5:7
`src/simtheory/quantum/qblock_chain5.py`. The selecting pulse of height h is `start_pulse + h * stride`, fixed when the chain starts and bound into the first tip. The successor is a function of that pulse value, the current basis and the height. No digest, job label, commit or witness enters it. REVEAL and FAIL at one height give the same basis; a REVEAL only raises the verified counter.

87 tests

Q5:13
| `pytest tests/test_qblock_chain5.py tests/test_qblock_chain5_mutants.py tests/test_qblock_genesis_grind_v5.py` | 87 passed |

Seven attacks; 16 presign; 16 withhold; 10 retries;
64 predecessor candidates; gain 0.0; 200 trials

Q5:14
| `python experiments/qblock_steer_v5.py` | seven attacks (backdate, presign 16, withhold 16, abort and retry 10, histogram shaping, grind previous 64, reveal versus fail), each gain exactly 0.0 over 200 trials; output in `runs/2026-12-15_qblock_steer_v5.json` |

32 original genuine mutants; 33 after the review

Q5:23
2. Grok's mutant runner again counted an unimportable mutant and any exception as a kill and had no control run. Replaced with the chain 4 runner (control run on the unchanged module, real pytest arguments). All 32 of Grok's mutants are real kills under it; 33 with m33.

50 real tests

Q5:24
3. Removed `test_at_least_forty_five` (a test that counts tests). The file has 50 real tests.

Earlier roadmap count 84, retained only to identify the discrepancy

R:149
We reran chain 5 on 16 December. Its 84 tests pass, and every earlier cheat (backdating, several commitments, withholding, cancel-and-retry, shaping the measurement) now gains exactly nothing. On review we found and fixed one unchecked field.

NOTE: use Q5:13 for the complete rerun's 87-test count.
The reason for the difference between the two stated totals is
not separately established by the fetched run note.

Rerun output: exact share 0.2217

J5:40
  "exact_share": 0.2217,

Abort-and-retry numerical row

J5:3
    "abort_retry_10": {

J5:4
      "attacked_share": 0.22,

J5:5
      "baseline_share": 0.22,

J5:6
      "gain": 0.0

Backdating numerical row

J5:8
    "backdate": {

J5:9
      "attacked_share": 0.22,

J5:10
      "baseline_share": 0.22,

J5:11
      "gain": 0.0

Previous-record grinding numerical row

J5:13
    "grind_previous_64": {

J5:14
      "attacked_share": 0.17,

J5:15
      "baseline_share": 0.17,

J5:16
      "gain": 0.0

Histogram shaping numerical row

J5:18
    "histogram_shaping": {

J5:19
      "attacked_share": 0.22,

J5:20
      "baseline_share": 0.22,

J5:21
      "gain": 0.0

Presign numerical row

J5:23
    "presign_16": {

J5:24
      "attacked_share": 0.22,

J5:25
      "baseline_share": 0.22,

J5:26
      "gain": 0.0

REVEAL versus FAIL numerical row

J5:28
    "reveal_vs_fail": {

J5:29
      "attacked_share": 0.22,

J5:30
      "baseline_share": 0.22,

J5:31
      "gain": 0.0

Withholding numerical row

J5:33
    "withhold_16": {

J5:34
      "attacked_share": 0.22,

J5:35
      "baseline_share": 0.22,

J5:36
      "gain": 0.0

Schedule grinding: 2,000 trials; exact target share 0.2217

Q5:28
Whoever chooses `start_pulse` and `stride` after the candidate pulses are public can try R schedules and keep one whose first block is the target. 2,000 trials on the real chain code, target share exactly 0.2217:

Schedule-grinding numerical rows and main-text numbers

Q5:32
| 1 | 0.2230 | 0.2217 | 0.2230 |

Q5:33
| 4 | 0.6335 | 0.6330 | 0.2105 |

Q5:34
| 16 | 0.9820 | 0.9819 | 0.2100 |

Q5:35
| 64 | 1.0000 | 1.0000 | 0.1950 |

Selective verification: all-block share 0.22; 44 VERIFIED;
VERIFIED share 1.0

J5:42
    "all_blocks_target_share": 0.22,

J5:43
    "verified_blocks": 44,

J5:44
    "verified_target_share": 1.0,

200 trials

J5:48
  "trials": 200

Equivalent summary in run note: 100 percent; 0.22

Q5:44
- Selective verification: revealing only liked outcomes makes the VERIFIED subset 100 percent target while all blocks stay at the baseline (0.22). VERIFIED blocks are not a sample.


J. REVIEWER SCORES AND DATES

8.3; 7.0

E:1684
The dimension was lowered from 8.3 to 7.0.

7.0; 2026-12-14

E:1686
Grok rated the whole quantum dimension 7.0 on 2026-12-14 after demonstrating that the quantum block's selection could be steered.

6.0; previous 7.0

E:11
- Decided by team, Chris may override: Registration A will use selection rule 3 inside chain 3. The claim changes from "the measurement chooses the successor" to "a verified measurement licenses the step; the successor is drawn from the exact Born weights by a public beacon". Reason: any rule in which the reported histogram chooses the successor has a per-block bias equal to the acceptance tolerance (0.10 here), and the tolerance cannot be tightened below device noise. Grok's whole-dimension Quantum score after rule 3 is 6.0 (was 7.0); ChatGPT preferred keeping rule 2 with a stated bias budget (its 16,000-word draft contract is in `handoff/raw/RAW_ContractQuantumBlock_v0.2_Reply2_ChatGPT_2026-12-15.md` and is not adopted: its record layouts of 549, 513 and 351 bytes do not match the tested code's 209, 688 and 77).

15 December; Grok 6 and own-code 8

Q4:64
| Quantum | Grok | 6 (chain 3 as merged), 8 (its own chain 4, does not count) | `handoff/raw/RAW_QBlockChain4_Grok_2026-12-15.md` |

ChatGPT 8.2; conditional 8.6

Q4:65
| Quantum | ChatGPT | 8.2 now, about 8.6 after a tested chain 4 | given before hole 1 was measured |

White paper v1.0.6: 7.0

Q3:47
- White paper (Grok): 7.0 as it stood (v1.0.6). Its replacement text for sections 4.3, 6.3, 9, 11 and the glossary is folded into v1.0.7 with the chain 3 result and this finding added. Its Appendix C text was a partial file and was not applied.

White paper v1.0.7: whole 8; accuracy 8; honesty 9; newcomer 7

Q4:66
| White paper v1.0.7 | Grok | 8 (accuracy 8, honesty 9, first-time reader 7) | `handoff/raw/RAW_PhaseNoteCheck_WhitePaperReview_Grok_2026-12-15.md` |

White paper v1.0.7: sections 1 to 4;
whole 6; clarity 4; honesty 9

Q4:67
| White paper v1.0.7, sections 1 to 4 | Gemini, as a newcomer | 6 (clarity 4, honesty 9) | `handoff/raw/RAW_WhitePaper_v1.0.7_NewcomerRead_Gemini_2026-12-15.md` |

Commit 0efb1d1; scope before chain 5

Q5:47
## Reviewer scores for the whole Quantum dimension (both at commit 0efb1d1, before chain 5 landed)

Grok 4/10; hardware evidence 4; integration 5;
adversarial integrity 3; reproducibility 6; ChatGPT 8.1/10

Q5:49
Grok 4/10 (hardware evidence 4, ledger integration 5, adversarial integrity 3, reproducibility 6). ChatGPT 8.1/10. Scorecard row uses the lower.


K. ANALYTICAL AND PRESENTATION QUALIFICATIONS

The probability expressions in the replacement appendix use the
same independent-candidate formula given in Q2:17, Q3:19 and
Q4:29, with R replacing r where R counts total candidates instead
of additional retries.

Record lengths calculated from struct declarations are marked as
analytical derivations. They are not newly measured quantities.

The chain-1 honest baseline is explicitly left unspecified because
no numerical honest-baseline result was found in the retrieved
evidence. A trial count in a script is not proof that the trial was
rerun by the project team.

Dates in the review table refer to the dated source run collecting
the score where that is the available dating evidence.

The first-time-reader and technical-checker scores outside the
requested blocks are new editorial judgements, not historical
repository results.
```

STALE

```
The OLD text below is quoted from WHITEPAPER.md v1.0.7 at the pinned commit.

For table entries, replace the specified cell text or sentences rather than
rewriting unrelated cells. Historical descriptions in Appendix D should
remain historical descriptions, not be retroactively edited.


## Section 1: How the universe works

OLD:
We are building quantum contracts that allow a quantum processor's measurements to contribute to the simulation.

NEW:
We are building quantum contracts that let measurements provide checkable evidence for steps of the simulation, while investigating whether those measurements can safely determine what happens next.


## Section 1: What has been built? (status table, quantum-block row)

OLD:
A quantum block now uses measurement counts to advance a quantum region's state.

NEW:
A quantum block now advances a small region according to publicly selected quantum probabilities and records whether the submitted measurement counts pass its checks.

OLD:
The implementation has been exercised with synthetic counts, not measurements from a quantum processor.

NEW:
Chain 5 has been tested with synthetic counts and simulated random values, but its advance-registration and beacon-trust requirements remain open; no quantum-block chain has run on hardware.


## Section 6.3: Quantum work

OLD:
The quantum-block selection rules and the abort-and-retry finding (section 4.3) further limit what a single measurement record can be allowed to decide.

NEW:
The quantum-block selection rules and successive attacks on chains 1 to 5 (section 4.3 and Appendix C) establish why a measurement record cannot presently be allowed to choose a region's next physical state.

OLD:
Under the adopted rule 3 the measurement licenses a step whose successor is drawn from the exact Born weights by a public beacon; it does not choose the successor.

NEW:
Under chain 5, the proposed beacon-schedule design, the successor is drawn from the quantised reference quantum probabilities using the current state, height and scheduled public random value; the measurement determines only whether the step is marked verified.

OLD:
The chain-3 design (not yet built) closes the withdraw-and-retry attack so that a FAIL applies the same publicly determined successor marked unverified. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

NEW:
Chain 3 closed cancellation-based redraws but accepted backdated commitments; chain 4 rejected backdating with honest witnesses but admitted selection between genuinely witnessed commitments; chain 5 removes those producer-controlled selection inputs, although a schedule chosen after its pulses are public can still be manipulated. No quantum-block hardware time is authorised until chain 5, advance registration and the proposed contract have been reviewed. [runs/2026-12-15_qblock_chain3_backdate.md; runs/2026-12-15_qblock_chain4_presign.md; runs/2026-12-16_qblock_chain5_beacon_schedule.md]


## Section 9.2: What is plausibly new here

The following clarification distinguishes the proposed project goal from
the role currently demonstrated by quantum hardware.

OLD:
The combination, aimed at education: a **public, replayable ledger whose accounts are the lattice cells**, whose block production is **paid for by computing physics**, whose genesis is a **seed that can be lazily rendered along light cones**, and which treats **quantum hardware as a first-class miner** for quantum contracts.

NEW:
The proposed combination, aimed at education: a **public, replayable ledger whose accounts are the lattice cells**, whose block production is **paid for by computing physics**, whose genesis is a **seed that can be lazily rendered along light cones**, and which investigates **a role for quantum hardware in supplying evidence for quantum contracts**. The present quantum-block implementation advances the physical state independently of its measurement evidence, and quantum mining remains a research goal rather than a demonstrated capability.


## Section 9.4: Biggest risks

OLD:
Quantum-block claims are now limited to licensing a step whose successor is drawn from exact Born weights by a public beacon, after the abort-and-retry attack showed that earlier rules could be steered. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

NEW:
Quantum-block claims are limited to a physically reproducible step whose successor is drawn from the registered reference quantum probabilities independently of the supplied measurements. Every tested producer-side steering mechanism gains nothing in chain 5 under a fixed schedule, but late schedule selection can still steer the outcome, the beacon is trusted, and selectively verified blocks cannot be treated as a representative sample. [runs/2026-12-16_qblock_chain5_beacon_schedule.md]


## Section 9.5: What it can tell us

The distinction between registered scientific measurements and
adversarial software experiments needs to be explicit.

OLD:
Each prediction below was committed to the repository before its data, and failures are reported as failures.

NEW:
The predictions described as registered experiments were committed to the repository before their data, and their failures are reported as failures. The table also includes engineering demonstrations and adversarial software tests, which are identified separately and are not all registered physics experiments.


### Q4: Answer so far

OLD:
Selection rule 2 allows up to 0.10 bias; rule 3 removes that bias by construction; the abort-and-retry attack raises a 0.2225 outcome to 0.9385 with ten retries.

NEW:
The quantum-block software has exposed vulnerabilities across five successive designs. Chain 5 removes the tested producer-side influence on the physical successor under a fixed schedule, but choosing the schedule after its public random values exist can raise a target's measured share from 0.2230 to 0.9820 with sixteen candidate schedules. The measurement now labels the step as verified or unverified rather than choosing its outcome. These are synthetic software results, not hardware evidence. [runs/2026-12-16_qblock_chain5_beacon_schedule.md]


### Q4: Still open

OLD:
The frozen Schwinger run; a device of a different technology; closing and reviewing chain 3 before any quantum-block hardware time.

NEW:
The frozen standalone Schwinger run; replication on a device of a different technology; advance registration of the quantum-block schedule; reconciliation and independent review of chain 5 and contract v0.5; authentic hardware evidence; and a separately researched design in which a quantum measurement can influence the successor without permitting manipulation.


## Section 10: Decisions this paper proposes

Quantum row, decided column. The final clause is stale as a description
of the implemented quantum-block mechanism.

OLD:
Same start; quantum walks / Dirac QCA, then the 1D Schwinger model on 4 to 12 qubits on IBM Open Plan or Braket; quantum blocks are experimental records

NEW:
Same start; quantum walks / Dirac QCA, then the 1D Schwinger model on 4 to 12 qubits on IBM Open Plan or Braket; quantum experiment records remain separate from quantum blocks, which now implement publicly selected physical advancement with verified or unverified measurement evidence. The quantum-block contract remains proposed, not frozen.


## Section 11: The next three research questions

Question 3, replace the stale chain-history sentence:

OLD:
The abort-and-retry attack on selection rule 2 (0.2225 rising to 0.9385 with ten retries) is closed by chain 3 (built and run on 2026-12-15), but chain 3 has its own open hole, the backdated commit of section 4.3, which must be closed with a checkable time receipt and reviewed before any quantum-block hardware time.

NEW:
Chain 3 closed abort-and-retry, chain 4 closed backdating under an honest-witness assumption, and chain 5 removes the tested measurement-supplier inputs that allowed the physical successor to be steered. The remaining measured schedule-grinding attack requires advance public registration; beacon trust, selective verification, hardware provenance and agreement between the implementation and contract must also be addressed before any quantum-block hardware time.


At the end of that numbered item, replace the obsolete source list:

OLD:
[runs/2026-12-15_qblock_chain2_select3_abort_retry.md; docs/ROADMAP.md]

NEW:
[runs/2026-12-15_qblock_chain2_select3_abort_retry.md; runs/2026-12-15_qblock_chain3_backdate.md; runs/2026-12-15_qblock_chain4_presign.md; runs/2026-12-16_qblock_chain5_beacon_schedule.md; docs/ROADMAP.md]

The preceding sentence requiring Chris's go-ahead for the separate
Schwinger job remains valid and is retained.


## Section 11: All open questions

Open question 8, Quantum target:

OLD:
*Since 2026-12-15:* selection rule 3 adopted for Registration A inside chain 3 (not built); abort-and-retry finding measured; no quantum-block hardware time until closed.

NEW:
*Since 2026-12-15:* selection rule 3 was implemented inside chain 3, which closed abort-and-retry but accepted backdated commitments. Chain 4 added signed timing receipts but was broken by presigning and withholding. Chain 5, rerun on 2026-12-16, removes those tested producer-side selection inputs by fixing a public beacon schedule and excluding measurements from the physical successor calculation.

OLD:
Open: the hardware run of the frozen Schwinger rule, and the chain-3 review. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

NEW:
Open: the separate hardware run of the frozen Schwinger rule; advance registration of the quantum-block schedule; authentication and trust assumptions for the beacon and hardware evidence; selective-verification limits; reconciliation and independent adversarial review of chain 5 against proposed contract v0.5; and the research question of whether a genuine quantum measurement can safely determine the successor without allowing retries. [runs/2026-12-16_qblock_chain5_beacon_schedule.md; docs/ROADMAP.md]


## Glossary: Selection rule

OLD:
- **Selection rule (quantum block):** the procedure that turns an admitted measurement histogram into the next state of a small quantum region.

NEW:
- **Selection rule (quantum block):** the procedure that chooses the next state of a small quantum region. In the current beacon-schedule design, the accepted measurement supplies evidence for a step but does not select its outcome.

OLD:
Rule 1 allowed full steering; rule 2 allows up to 0.10 bias after a commit-then-reveal; rule 3 makes the histogram only a pass/fail gate and draws the successor from the exact Born weights by a public beacon. [docs/ROADMAP.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]

NEW:
Rule 1 allowed full steering; rule 2 retained bias within the acceptance tolerance; rule 3 removed histogram-shaping bias for an appropriately committed single draw. Chain 5 also removes the tested producer-controlled commitment and pulse-selection inputs by drawing from the reference probabilities using a fixed public beacon schedule. [docs/ROADMAP.md; runs/2026-12-16_qblock_chain5_beacon_schedule.md]


## Glossary: Abort-and-retry

The original attack definition and its measured size are historical facts
and remain correct. The closing sentence needs the later qualification.

OLD:
Closed by the chain-3 design in which a FAIL applies the same successor marked unverified. [experiments/qblock_abort_retry.py; runs/2026-12-15_qblock_abort_retry.json]

NEW:
Cancellation-based redraws were closed in chain 3 by making REVEAL and FAIL apply the same successor. Later designs exposed other ways to choose between commitments or schedules; chain 5 removes the tested producer-side redraw mechanisms but must still enforce advance registration of its schedule. [experiments/qblock_abort_retry.py; runs/2026-12-15_qblock_abort_retry.json; runs/2026-12-16_qblock_chain5_beacon_schedule.md]


## Glossary additions needed by the new design

These are new terms, not replacements for existing sentences.

- **Randomness beacon / pulse:** an outside service publishing random values; a pulse is one numbered publication from that service.
- **Beacon schedule:** the rule specifying in advance which numbered pulse determines each quantum block's physical successor.
- **Schedule grinding:** choosing among candidate beacon schedules after their values are known, to obtain a desired outcome.
- **Presigning / withholding:** obtaining several genuinely eligible commitments, or delaying which commitment is published, so that only a favourable one enters the accepted chain.
- **VERIFIED / UNVERIFIED (quantum block):** labels recording whether an admitted step contains passing measurement evidence. Under chain 5 the physical successor is the same under either label. VERIFIED does not independently establish hardware provenance, timely measurement or representative sampling.


## Release metadata

Do not change the historical v1.0.7 entry in Appendix D. Its description of
the state of the project when that version was released remains historical
evidence.

The document header and a new Appendix D change entry should be updated
when the team assigns the version number and publication date of the
next release. This contribution does not itself declare a new release
approved or frozen.
```

## **White-paper assessment after integration**

First-time reader

# **7.5/10**

Previously 6.0/10

Technical checker

# **8.5/10**

Provisional editorial assessment

**What a 9 requires for a first-time reader:**

- Apply the same two-layer structure to the remaining dense sections, particularly Proof of Simulation and section 9.5.
- Add a visual explanation of how a quantum block advances, including why successful and unsuccessful measurements lead to the same physical successor.
- Conduct a timed comprehension test with real newcomers rather than relying exclusively on AI evaluations.

**What a 9 requires for a technical checker:**

- Reconcile chain 5 with contract v0.5 at the byte level.
- Distinguish mathematical guarantees, empirical measurements, software tests and trust assumptions consistently throughout the paper.
- Generate and verify numerical provenance automatically against pinned source files.
- Obtain a fresh independent technical editorial review following integration.

A technical white paper can earn a 9 while reporting unfinished research and failed experiments. It cannot earn a 9 by concealing them.

### **Two additional findings requiring Claude's attention**

| Finding                  | Proposed contract                  | Implementation                     |
| ------------------------ | ---------------------------------- | ---------------------------------- |
| Record encoding mismatch | REVEAL: 663 bytes; FAIL: 128 bytes | REVEAL: 664 bytes; FAIL: 129 bytes |
| Failure-reason mismatch  | Permits an opaque unsigned integer | Permits only reason code zero      |

Both need reconciliation before contract v0.5 is frozen.

**Delivery qualifications:** I retrieved the files through the GitHub connector at the specified commit after direct raw-URL retrieval failed. I also consulted the relevant pinned implementation files and published numerical outputs for the record formats and attack baselines. I did not independently execute the attack scripts or machine-validate the number table during this review. The two additional findings are based on source inspection. No files were written to Google Drive or committed to the repository.
