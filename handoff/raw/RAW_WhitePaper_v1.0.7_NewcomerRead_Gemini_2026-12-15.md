I cannot open or write to Google Drive from here; here is my full answer in this chat for Claude to save to Drive.

---

## (0) Proof of reading

* **Last glossary entry term:** **Settlement court:**
* **First sentence of section 4.3.1:** "Imagine a small region of the simulated universe containing charged particles."

---

## (1) Newcomer evaluation

* **Clarity:** 4/10. The plain-language boxes at the top of sections help, and section 4.3.1 is much easier than the main body of section 4.3, but section 4.3 still piles up jargon ("total variation distance", "interference contrast", "resampling bounds", "Schwinger model", "admitted histogram", "steering", "abort-and-retry", "backdate") without explaining several of them until later or not at all in the extract.
* **Honesty about limits:** 9/10. The text repeatedly states what has not run, what failed, what is synthetic, why current circuits are too small to prove quantum advantage, and why chain 3 is still not safe.
* **Do I understand what a quantum block is and why it is not yet safe?** I understand the rough shape—a step for a small quantum region where a measurement histogram is checked and a public random number helps pick the next state—and I see three safety problems (tilting odds up to 0.0999 under rule 2, retrying after FAIL up to 0.9385 with ten retries before chain 3, and publishing a commit after seeing the public random number, raising a 0.25 outcome to 0.66 with four candidates or 0.99 with sixteen), though some of the mechanics feel abstract without a concrete example.
* **Would I keep reading?** Probably yes, out of curiosity about the blockchain-plus-physics hook and the candid failures, though I would skim or skip dense paragraphs in section 4.3.
* **One whole score for the extract:** 6/10.
* **What would make it a 9:** Explain every technical term right when it first appears in plain words, give a concrete step-by-step walk-through of one quantum block and one attack before stacking rule numbers and attack names, and keep the tables and test IDs cleanly separated from the main explanation.

---

## (2) Section 4.3 paragraphs a newcomer cannot follow (with rewrites)

Below is every paragraph in section 4.3 (outside the two tables) that a newcomer with no physics, quantum, or blockchain background cannot comfortably follow, each followed by a plain-language rewrite of the same length or shorter that keeps every number.

### Paragraph: "Bell's theorem establishes that local hidden-variable theories cannot reproduce every quantum correlation under its stated assumptions, including independence of measurement settings and locality of outcomes. A classical cellular automaton with ordinary local states therefore cannot reproduce all quantum phenomena under those assumptions." (39 words)

* **Plain-language rewrite (37 words):** A famous proof called Bell's theorem shows no ordinary local rule can match all quantum links between measurements under basic assumptions. A simple grid with normal states cannot match all quantum effects either, even though each step only reaches nearby cells.

### Paragraph: "We implemented a quantum walk whose predicted distribution can be calculated exactly, then tested whether measurements from a quantum processor were substantially closer to that prediction than to an ordinary random walk." (32 words)

* **Plain-language rewrite (30 words):** We coded a quantum walk with an exact math prediction, then tested if real quantum-chip results matched that prediction better than a normal coin-flip random walk.

### Paragraph: "The experiments used circuits ranging from three to four qubits and reaching 123 two-qubit gates. [runs/2026-12-12_walk_hardware_ibm_fez.md]" (17 words)

* **Plain-language rewrite (17 words):** The tests used tiny quantum circuits of 3 to 4 qubits with up to 123 two-qubit operations.

### Paragraph: "On Fez, the measured total variation distance from the quantum prediction ranged from 0.029 to 0.113. On Kingston, it ranged from 0.071 to 0.149. [runs/2026-12-13_walk_replication_ibm_kingston.md]" (24 words)

* **Plain-language rewrite (24 words):** On Fez, the gap between measured and predicted odds was 0.029 to 0.113. On Kingston, the gap was 0.071 to 0.149.

### Paragraph: "These experiments demonstrate that the measured position distributions agree with the registered quantum predictions under the tested conditions. They do not establish that quantum coherence was retained, because a device could reproduce those distributions after losing the relative phases between positions." (41 words)

* **Plain-language rewrite (39 words):** These tests show the measured spot odds match the predicted quantum odds under the test rules. They do not prove quantum wave-like phase stayed intact, because a chip could match those odds even after losing phase relationships.

### Paragraph: "To investigate what the position measurements could not establish, we added a different measurement that is sensitive to the relative phases of the quantum walk." (25 words)

* **Plain-language rewrite (23 words):** To check what spot counts alone could not prove, we added a test that reacts to the wave phases of the quantum walk.

### Paragraph: "The test measures an interference contrast. The ideal predicted contrast is one, whereas a state with no coherence between positions has expected contrast zero. [runs/2026-12-13_walk_momentum_plan.md]" (29 words)

* **Plain-language rewrite (29 words):** The test measures how strongly wave paths interfere, from 0 for no wave phase link up to 1 for ideal interference.

### Paragraph: "The registered test required a contrast above one-half and sufficient closeness to the complete predicted distribution, assessed using predetermined resampling bounds. [runs/2026-12-13_walk_momentum_plan.md]" (25 words)

* **Plain-language rewrite (24 words):** To pass, the test needed interference above one-half and a close enough match to the full predicted odds using preset statistical error bounds.

### Paragraph: "Both requirements had to pass at ticks two, three and four. Later ticks were measured and published but were not part of the overall verdict. [runs/2026-12-13_walk_momentum_plan.md]" (26 words)

* **Plain-language rewrite (25 words):** Both rules had to pass at steps 2, 3, and 4. Later steps were measured and shared, but did not count toward the official pass/fail call.

### Paragraph: "Kingston showed interference contrast, but the shortest registered circuit did not establish sufficient closeness to the full prediction. Its measured distance was 0.123, while its upper resampling bound was 0.139 against an allowed limit of 0.125. [runs/2026-12-13_walk_momentum_ibm_kingston.md]" (37 words)

* **Plain-language rewrite (37 words):** Kingston showed wave interference, but its shortest test circuit missed the closeness bar: its distance was 0.123, with an upper error bound of 0.139 above the 0.125 limit.

### Paragraph: "The failure is not proof that the underlying device distribution exceeded the limit. It means that the registered acceptance criterion was not met." (22 words)

* **Plain-language rewrite (22 words):** Failing does not prove the chip's true odds went past the limit; it only means the preset passing rule was not met.

### Paragraph: "Both devices also failed the closeness test at tick five, which was outside the registered verdict. [runs/2026-12-13_walk_momentum_ibm_kingston.md; runs/2026-12-14_walk_momentum_v2_ibm_fez.md]" (21 words)

* **Plain-language rewrite (21 words):** Both chips also missed the closeness test at step 5, which sat outside the official pass/fail check.

### Paragraph: "The Fez pass is evidence of phase-sensitive behavior under the tested preparation and measurement assumptions. The Kingston failure remains part of the record. Together, the experiments establish a positive registered result on one of the two tested devices. [runs/2026-12-14_walk_momentum_v2_ibm_fez.md]" (41 words)

* **Plain-language rewrite (40 words):** Passing on Fez supports phase-sensitive behavior under the test setup and assumptions, while Kingston's failure stays on record. Together, one of the two chips passed the registered test.

### Paragraph: "These measurements are not a device-independent Bell test, complete quantum-state reconstruction or a demonstration of quantum computational advantage. The circuits remain small enough for classical computers to simulate." (29 words)

* **Plain-language rewrite (28 words):** These runs do not prove quantum advantage, rebuild the full quantum state, or pass a hardware-independent Bell test. Normal computers can still simulate circuits this small.

### Paragraph: "Our next quantum system describes charged particles interacting with an electric field along a line. It is based on a discrete version of the Schwinger model." (25 words)

* **Plain-language rewrite (25 words):** Next is a 1D line model of charged particles and their electric field, built from a step-by-step version of a physics model called the Schwinger model.

### Paragraph: "This is useful because it introduces a relationship between matter and its field: the electric field must remain consistent with the charge distribution. The contract uses exact rational arithmetic to calculate the ideal quantum evolution." (35 words)

* **Plain-language rewrite (34 words):** This matters because charges and electric fields must stay linked by the rules. The contract uses exact fractions to compute the ideal quantum step.

### Paragraph: "The hardware experiment is frozen after review. Its registered procedure contains seventeen tests on a four-site system, including statistics evaluated in the charge-neutral sector. [docs/WHITEPAPER.md; runs/2026-12-14_quantum_block_and_checkpoints.md]" (31 words)

* **Plain-language rewrite (31 words):** The hardware test plan is locked after review. It sets 17 checks on a 4-site system, including results filtered to zero total charge.

### Paragraph: "Noise-model experiments have been performed, but the registered physical-hardware experiment has not yet run. Its outcome is therefore unknown. It is estimated to need about 80 seconds of machine time on IBM's free plan. [docs/ROADMAP.md; docs/ROADMAP_EVIDENCE.md]" (35 words)

* **Plain-language rewrite (34 words):** Simulated noise runs have happened, but the real quantum-chip test has not run yet, so results are unknown. It is estimated to take about 80 seconds of IBM free-plan time.

### Paragraph: "A successful result would establish the specified agreement with the quantum model under the registered controls and assumptions. Agreement after selecting charge-neutral measurements must not be confused with unconditional fidelity across all measurements." (33 words)

* **Plain-language rewrite (33 words):** Passing would show agreement with the model under the preset rules and assumptions. Matching after keeping only zero-charge runs is not the same as matching every possible measurement.

### Paragraph: "A separate quantum-block contract now implements that connection." (8 words)

* **Plain-language rewrite (8 words):** A separate quantum-block rule now makes that link.

### Paragraph: "It evolves a small charge-conserving region according to the discrete Schwinger model, checks a supplied measurement histogram and uses an admitted histogram to select the region's next physical state." (29 words)

* **Plain-language rewrite (29 words):** It steps a small total-charge-conserving zone using the discrete Schwinger model, checks a submitted count table (histogram), and uses an accepted count table to pick the zone's next state.

### Paragraph: "The software demonstration advanced a chain of six blocks using synthetic histograms. It also demonstrated that changing an admitted histogram can change the selected successor, and that the absence of an admitted measurement prevents advancement through the validator. [runs/2026-12-14_quantum_block_and_checkpoints.md]" (38 words)

* **Plain-language rewrite (38 words):** A software demo moved 6 blocks forward using fake count tables. It also showed a different accepted count table can pick a different next state, and missing an accepted count blocks the checker from advancing.

### Paragraph: "Three successive selection rules have been written and tested for how a quantum measurement chooses (or licenses) the next state of a small region." (24 words)

* **Plain-language rewrite (24 words):** Three rules in turn were written and tested for how a quantum count table picks—or approves—the next state of a small region.

### Paragraph: "2. The second rule seals the measurements first, then lets a public random number that nobody controls make the pick. It is better, but the supplier can still tilt the odds of a favourite outcome by up to ten percentage points (measured gain of 0.0999, for example from 0.2217 to about 0.3216). The remaining bias equals the acceptance tolerance of 0.10 and cannot be removed without tightening that tolerance below the noise of real devices. [experiments/qblock_steering_v3.py; docs/ROADMAP_EVIDENCE.md; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]" (80 words)

* **Plain-language rewrite (76 words):** 2. Rule 2 locks in the measurements first, then uses an uncontrolled public random number to pick. It helps, but a supplier can still boost a favored outcome by up to 10 percentage points (measured jump of 0.0999, e.g., 0.2217 to about 0.3216). That leftover tilt matches the 0.10 pass margin and cannot drop lower without tightening past real-device noise.

### Paragraph: "3. The third rule (written and tested on 2026-12-15) requires the measurement only to prove that the machine behaves as quantum physics says; the pick itself comes from the public random number and the exact quantum odds. Tilting the reported histogram gains nothing. The price is honesty about what we claim: the measurement now licenses the step; it no longer chooses it. [src/simtheory/quantum/qblock_select3.py; experiments/qblock_steering_v3.py]" (63 words)

* **Plain-language rewrite (62 words):** 3. Rule 3 (written and tested 2026-12-15) only asks the measurements to show quantum-like behavior; the public random number and exact quantum odds pick the next state. Tweaking the reported counts adds zero boost, at the cost that measurements only approve the step rather than choosing it.

### Paragraph: "A further design flaw was found on the same day under the second rule: a supplier who dislikes a pick can withdraw the attempt (by recording a FAIL that leaves the state unchanged) and try again. With ten retries the chance of a favourite outcome rises from 0.2225 to 0.9385 (measured through the real chain code over 2,000 trials from the vacuum state; the analytic formula 1 - (1 - p)^(r+1) gives 0.9372). The same weakness would exist for rule 3 inside the same chain, because the retry acts on the gate. The attack is visible only as FAIL records. [experiments/qblock_abort_retry.py; runs/2026-12-15_qblock_abort_retry.json; runs/2026-12-15_qblock_chain2_select3_abort_retry.md]" (104 words)

* **Plain-language rewrite (96 words):** Another flaw found that day under rule 2: if a supplier dislikes a pick, they can log a FAIL that keeps the old state and retry. With 10 retries, a favored outcome jumps from 0.2225 to 0.9385 (measured across 2,000 runs from empty space; formula 1 - (1 - p)^(r+1) gives 0.9372). Rule 3 in that same chain has this flaw too because retries hit the gate, leaving only FAIL logs.

### Paragraph: "The team decided (Chris may override) that the next hardware registration will use rule 3 inside a chain in which withdrawing gains nothing. That chain ("chain 3") was written by Grok and run by Claude on 2026-12-15: the next state is a function of the committed digest, the selecting public random number and the current state only, and both a passing reveal and a recorded failure apply that same next state (the failure is marked unverified). Withdrawing and retrying now gains nothing (measured gain within sampling noise of zero over 500 trials; 67 tests and 24 planted faults, all caught). A producer can still stall by never closing a commit, which is a visible fault, not a steering fault. [src/simtheory/quantum/qblock_chain3.py; experiments/qblock_abort_retry_v3.py]" (123 words)

* **Plain-language rewrite (112 words):** The team chose (Chris may override) rule 3 in a chain where backing out gives no edge. Grok wrote and Claude ran "chain 3" on 2026-12-15: the next state comes only from the locked hash digest, public random number, and current state, and both passing and failing reveals apply that same next state (marking failures unverified). Retrying gives no gain (near zero over 500 runs; 67 tests and 24 planted bugs caught). A producer can still stall by leaving a commit open, which shows up as a visible fault, not steering.

### Paragraph: "Chain 3 is still not safe to run on hardware, and we say so plainly. Its checks do not prove *when* a commit was published. A producer who writes the commit after the selecting random number is already public can try many candidate measurements offline and keep the one that leads where they want. Claude measured this through the real chain code: the chance of a chosen outcome rises from 0.25 to 0.66 with four candidates and 0.99 with sixteen, and the steered block is still counted as verified. The design relied on an outside timestamp witness for this, but the witness's statement is not part of the bytes a verifier checks. The next version must carry a signed, checkable receipt of the commit time, and until it does no quantum processor time will be spent on a quantum block. [experiments/qblock_backdate_v3.py; runs/2026-12-15_qblock_chain3_backdate.md]" (141 words)

* **Plain-language rewrite (126 words):** Chain 3 is still unsafe for quantum hardware, as stated plainly. It cannot prove *when* a commit was posted. If a producer posts a commit after seeing the public random number, they can test many candidate measurements offline and keep one steering to their target. Claude measured this on the chain code: picking a chosen outcome jumps from 0.25 to 0.66 with 4 candidates and 0.99 with 16, while still counting as verified. An external time witness was meant to stop this, but its proof is not checked in the block data. The next version needs a signed, verifiable timestamp receipt before any quantum hardware runs on a quantum block.

### Paragraph: "The next integration experiment (registration `quantum-block-schwinger-four-site-v1`) will test whether a physical quantum processor can supply an admitted histogram whose resulting state transition is independently reproducible. It is specified but not frozen: it waits on a selection rule that cannot be steered, an auditor that compares the executed circuit with a file fixed in advance, and those frozen circuit files. An independent verifier in a second language (Go, written from the Python source and the golden file alone) already reproduces every block hash of the software demonstration." (84 words)

* **Plain-language rewrite (81 words):** The next test (`quantum-block-schwinger-four-site-v1`) will check if a real quantum chip can give an accepted count table whose next state another program can reproduce. It is written out but not locked yet, awaiting a non-steerable selection rule, a circuit-checking auditor, and locked circuit files. A separate Go checker built only from the Python code and golden test file already matches every block hash in the software demo.

### Paragraph: "The longer-term goal is to investigate whether larger quantum regions provide useful computational capabilities that are difficult to obtain classically. That remains an open research question." (24 words)

* **Plain-language rewrite (24 words):** Longer term, the project asks if bigger quantum regions can do useful computing that normal computers find hard—an open question.

### Paragraph: "A quantum block contains that histogram and the information needed to check it. The validator compares the measured frequencies with the registered prediction, checks the acceptance rules and uses a deterministic selection procedure to choose the region's next state." (37 words)

* **Plain-language rewrite (37 words):** A quantum block holds that count table and data to verify it. The checker compares measured counts to the preset prediction, checks pass rules, and uses a fixed rule to pick the next state.

### Paragraph: "Without an admitted measurement record, the canonical validator cannot advance the region. The measurement is therefore part of the simulation's operation rather than a note attached to its history." (29 words)

* **Plain-language rewrite (29 words):** Without an accepted measurement record, the main checker cannot move the region forward, making the measurement part of how the simulation runs rather than a side note.

### Paragraph: "A dishonest producer could fabricate an admissible histogram or influence which successor is selected under earlier rules. Under the third rule the histogram is only a pass/fail gate; the successor is drawn from the exact reference weights by a public beacon, so shaping a passing histogram gains exactly nothing. The abort-and-retry attack described above remains a separate problem that chain 3 is designed to close. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]" (70 words)

* **Plain-language rewrite (69 words):** A cheater could fake a passing count table or nudge the next state under older rules. Under rule 3, counts only pass or fail while a public random source picks the next state from exact target weights, so shaping a passing table adds no nudge. Retrying after failure is a separate issue chain 3 aims to fix.

### Paragraph: "The four-site region is also small enough to compute exactly on an ordinary computer, so a passing histogram is not evidence of a quantum computational advantage." (25 words)

* **Plain-language rewrite (25 words):** A 4-site region is small enough for a regular computer to solve exactly, so passing counts do not prove quantum speedup.

### Paragraph: "The quantum region is also classical at its block boundaries: its measured state is used to prepare the next operation. It is not a continuously coherent quantum universe." (28 words)

* **Plain-language rewrite (28 words):** At each block edge the quantum region is measured into a classical state to set up the next step, rather than staying a continuously coherent quantum world.

---

## (3) Terms used before they are explained (with first-appearance sentence)

* **Blockchain:** "What would happen if we built a simulated universe using some of the principles behind a blockchain?" (Section 1; glossary only defines *Account / wallet*, *Merkle root*, *Fraud proof / bisection*, *Bond*, *Optimistic rollup*, *One-time (hash) signature*, *Proof of authority*, *Cartel*, *Eclipse attack*, *EVM / gas*, *Loopback*, *Settlement court*.)
* **Light cone:** "This creates a light cone: the set of earlier events that could influence a particular place and time." (Section 1, first explained here; earlier in the *How to read this* intro, "cone mode" is mentioned without explaining light cones.)
* **Singularity:** "Instead of starting with a singularity or calculating every part of the world, we can calculate the region of the past light cone needed to answer an observation." (Section 1; never explained in the extract.)
* **Quantum contracts:** "We are building quantum contracts that allow a quantum processor's measurements to contribute to the simulation." (Section 1; *Contract* is defined in Section 3.2/Glossary as a rule the ledger runs automatically, not quantum contracts.)
* **State root:** "A block records: parent hash, tick number, rule-set version, the state root after the tick, and the list of workers, commitments and audits." (Section 3.4; *Merkle root* appears later in Section 3.5 and Glossary.)
* **Genesis:** "Anyone can replay from genesis and confirm the result, or check one region without trusting whoever computed it." (Section 2; used again in Section 3.5 and Section 4.1 without explanation.)
* **Hash / parent hash / Merkle root / digest / commitment:** "A cryptographic fingerprint commits to the resulting state, allowing another computer to check the calculation." (Section 1; *parent hash* appears in Section 3.4, *Merkle root* in Section 3.5, *digest* in Section 4.3, before the Glossary defines *Merkle root*.)
* **Boltzmann calculation / Boltzmann two-point propagators:** "0.692 ± 0.011 in the first test, levelling off near 0.704 at long wavelength, against 0.665 from the textbook (Boltzmann) calculation; inside the contract's tolerance" (Section 4.1 table, before *Boltzmann theory* and *Propagator* appear in the Glossary.)
* **Reynolds number:** "...and modest reachable Reynolds numbers." (Section 4.1, before *Reynolds number* appears in the Glossary.)
* **Total variation distance:** "On Fez, the measured total variation distance from the quantum prediction ranged from 0.029 to 0.113." (Section 4.3, explained two sentences later and in the Glossary.)
* **Interference contrast:** "The test measures an interference contrast." (Section 4.3; never defined in the extract.)
* **Resampling bounds:** "The registered test required a contrast above one-half and sufficient closeness to the complete predicted distribution, assessed using predetermined resampling bounds." (Section 4.3; never defined in the extract.)
* **Schwinger model:** "It is based on a discrete version of the Schwinger model." (Section 4.3, before *Schwinger model / Trotter step* appears in the Glossary.)
* **Histogram / synthetic histograms:** "It evolves a small charge-conserving region according to the discrete Schwinger model, checks a supplied measurement histogram and uses an admitted histogram to select the region's next physical state." (Section 4.3; never defined in the extract.)
* **Public beacon:** "...the successor is drawn from the exact reference weights by a public beacon, so shaping a passing histogram gains exactly nothing." (Section 4.3.1; never defined in the extract.)

---

## (4) Fact-checker review (physics and computer science)

### Quantum walks

* **Claim / framing in extract:** Quantum walks on 3–4 qubits with up to 123 two-qubit gates on IBM Fez and IBM Kingston; position distributions vs. classical random walk; phase-sensitive contrast/closeness tests; small circuits classically simulable without quantum advantage.
* **Assessment:** The framing that 3–4 qubit circuits with up to 123 two-qubit gates are classically simulable and do not show quantum advantage is sound. However, the extract refers to "interference contrast" and "predetermined resampling bounds" without citing or specifying the exact statistical/phase observable or bootstrap/resampling test used, and claims a "lower contrast bound" of `1.021` on Kingston at tick 3—a contrast defined between 0 and 1 (or a probability/bound) exceeding `1.0` without explanation is a red flag that needs clarification/citation (e.g., whether a confidence interval upper/point estimate or unnormalized estimator exceeded 1).
* **Real published source:** Aharonov, Davidovich, and Zagury (1993), *"Quantum random walks"*, Physical Review A. (Also Kempe, 2003, *"Quantum random walks: An introductory overview"*, Contemporary Physics.)

### The Schwinger model

* **Claim / framing in extract:** Discrete version of the Schwinger model (charged quantum matter interacting with an electric field along a line, with Gauss-law-like charge/field consistency and charge-neutral sector) simulated on a four-site system via Trotter steps / exact rational arithmetic.
* **Assessment:** The physical description of the Schwinger model (1+1D quantum electrodynamics) and its lattice/Trotter discretization is reasonable at a high level, though "exact rational arithmetic to calculate the ideal quantum evolution" applies to small exact/algebraic or small-dimension representations rather than general large-scale unitary evolution, and needs a citation to lattice Schwinger model / digital quantum simulation literature.
* **Real published source:** Schwinger (1962), *"Gauge Invariance and Mass. II"*, Physical Review; Banks, Susskind, and Kogut (1976), *"Strong-coupling calculations of lattice gauge theories: (1+1)-dimensional exercises"*, Physical Review D.

### Lattice gases

* **Claim / framing in extract:** HPP (square lattice, non-isotropic, spurious invariants) and FHP (hexagonal lattice, six channels, sound speed `1/√2` without rest particles in low-speed/small-amplitude limit, density-dependent factor breaking Galilean invariance, viscosity anomalies/long-time tails), plus 3D FCHC (24 velocities from 4D) and lattice Boltzmann (D3Q19/D3Q27, d'Humières et al. 2002).
* **Assessment:** Mostly accurate and well-grounded in classic lattice-gas automata (LGA) literature: FHP sound speed in the low-Mach/small-amplitude limit without rest particles is indeed $c_s = 1/\sqrt{2}$ lattice units/tick (and the text explicitly notes that FHP breaks Galilean invariance via a density-dependent factor $g(\rho)$). However, the text states that FHP sound speed is `1/√2` *for the six-channel model without rest particles* while the table right below says "density 1/4" and the worked example in 4.1.1 mentions six channels without stating whether a rest particle is excluded in the tested contract—needs explicit citation and variant confirmation.
* **Real published source:** Frisch, Hasslacher, and Pomeau (1986), *"Lattice-Gas Automata for the Navier-Stokes Equation"*, Physical Review Letters; d'Humières, Ginzburg, Krafczyk, Lallemand, and Luo (2002), *"Multiple-relaxation-time lattice Boltzmann models in three dimensions"*, Philosophical Transactions of the Royal Society A. (UNSURE on exact FHP long-time tail mode-coupling discrepancy numbers cited in the extract without reading the project's run notes.)

### Total variation distance

* **Claim / framing in extract:** Total variation distance (TVD) ranges from 0 to 1, where 0 means identical probability distributions, used to compare measured vs. predicted distributions.
* **Assessment:** Accurate. For two discrete probability distributions $P$ and $Q$ over a countable sample space $\Omega$, $\delta(P, Q) = \frac{1}{2}\sum_{x \in \Omega} \vert{}P(x) - Q(x)\vert{} \in [0, 1]$, with $0$ when $P = Q$ and $1$ when they have disjoint support. Needs a standard probability/statistics citation.
* **Real published source:** Levin, Peres, and Wilmer (2008 / 2017), *"Markov Chains and Mixing Times"*, American Mathematical Society.

### Randomness beacons

* **Claim / framing in extract:** A public random number / public beacon that nobody controls is used to pick the next state or draw from exact quantum weights, and if revealed after a commit cannot be predicted in advance; without a timestamp receipt, a producer can backdate a commit after seeing the public random number.
* **Assessment:** Conceptually accurate for cryptographic randomness beacons (unpredictability, public verifiability, and bias/timing attacks when commits lack verifiable timestamps). Needs a standard randomness beacon citation.
* **Real published source:** Rabin (1983), *"Transaction by Byzantine Generals"*, Journal of the ACM (or Bonneau, Clark, and Goldfeder, 2015, *"On Bitcoin as a Public Randomness Beacon"*).

### Commit-reveal schemes

* **Claim / framing in extract:** Committing to a digest/measurement first and revealing later prevents steering, unless the producer can withhold/abort-and-retry or backdate the commit after observing the public random number.
* **Assessment:** Accurate. Standard commit-reveal schemes bind the committer to a value before reveal, but do not by themselves prevent *abort/withholding* (choosing not to reveal or recording a failure when disliking the outcome) or *late/backdated commitment* unless tied to a verifiable ordering/timestamping mechanism or penalty-free/invariant state transition.
* **Real published source:** Blum (1982), *"Coin Flipping by Telephone"*, SIGACT News (or Goldreich, *"Foundations of Cryptography"*).

---

## (5) Contradictions within the extract

1. **Speed limit vs. speed of light / wave speed:**
* Quote A (Section 1): *"Information has a speed limit. Because each update only reaches neighboring cells, a distant event cannot immediately affect another part of the universe. This creates a light cone: the set of earlier events that could influence a particular place and time. This computational speed limit is separate from the measured propagation speed of any simulated physical wave."*
* Quote B (Section 3.1): *"The speed limit is not the speed of light. Only one speed is exact here: nothing can travel more than one cell per tick."* (While also calling the causal bound a "light cone" in Section 1 and Glossary.)


2. **What a block is (single tick vs. batch of cone claims):**
* Quote A (Section 1): *"In the ordinary simulation mode, a block records a step of the universe's evolution."*
* Quote B (Section 3.5 table): *"What a block is | [Box mode:] One global tick | [Cone mode:] A batch of verified **claims**: (seed, rule set, region, tick, and a Merkle root for **every tick layer** of the cone, from genesis to tick t)"*


3. **Whether a dishonest producer can influence/steer the next state under rule 3 vs. whether rule 3 is unsteerable:**
* Quote A (Section 4.3): *"3. The third rule (written and tested on 2026-12-15) requires the measurement only to prove that the machine behaves as quantum physics says; the pick itself comes from the public random number and the exact quantum odds. Tilting the reported histogram gains nothing."*
* Quote B (Section 4.3): *"Chain 3 is still not safe to run on hardware, and we say so plainly. Its checks do not prove *when* a commit was published. A producer who writes the commit after the selecting random number is already public can try many candidate measurements offline and keep the one that leads where they want. Claude measured this through the real chain code: the chance of a chosen outcome rises from 0.25 to 0.66 with four candidates and 0.99 with sixteen, and the steered block is still counted as verified."* (And Section 4.3.1 says *"shaping a passing histogram gains exactly nothing"*, yet the backdating section shows a producer can still steer the chosen outcome via candidate measurements.)


4. **Gravity in the "one page" overview vs. Level 2 table:**
* Quote A (Section 1): *"Open | Large-scale GPU computation, a fully developed three-dimensional universe, realistic electromagnetic and gravitational dynamics..."*
* Quote B (Section 4.2 table): *"Gravity (a toy, 3D only) | A field that spreads at a finite speed and reproduces Newton's law for slow bodies in weak fields | It is not general relativity: it gets the bending of light and several other effects wrong..."* (Section 1 lists gravitational dynamics as **Open**, while Section 4.2 presents a toy 3D gravity field with known relativistic errors.)



---

## (6) The quantum block in one minute

### The quantum block in one minute

Imagine a group of friends picking a movie by rolling a public 10-sided die at noon—nobody can rig the die.

In a **quantum block**, a small quantum region is ready to take its next step using quantum measurement counts. First, the producer makes a **commit**: they lock in a cryptographic fingerprint of their measurement results before the die is rolled. Next, a **public random number** (like that noon die roll) is published for everyone to see. Then comes the **reveal**: the producer shows the measurement data matching their earlier commit.

Why does **withdrawing no longer help**? In older versions, if a roll picked a movie a producer disliked, they could call "do-over" (recording a failure and keeping the old state) and try again. In the newer chain-3 design, backing out gives no advantage because the next state is set by the locked commit, public random number, and current state—even a recorded failure applies that same move (marked unverified).

What is the **backdating hole**? If a producer can post their commit *after* the public random number is already out, they can test many candidate results in secret until one lines up with the number they want, turning a fair draw into a rigged one until timestamp proofs are checked.

---

## (7) Multiple-choice quiz on section 4.3

1. **In the quantum walk tests, what did passing the position-distribution tests on IBM Fez and IBM Kingston show?**
* A) Quantum computational advantage over all classical computers
* B) That measured position distributions matched the registered quantum predictions under the tested conditions
* C) A device-independent Bell test violation
* D) Complete quantum-state reconstruction of the walker
* **Answer:** B
* **Explanation:** The position tests showed agreement with the quantum predictions on those devices, while explicitly not proving coherence retention, Bell nonlocality, or quantum advantage.


2. **Why did the position-distribution tests alone not prove that quantum coherence was retained?**
* A) Because qubits cannot hold relative phases
* B) Because a device can match those position distributions even after losing relative phases between positions
* C) Because classical computers cannot compute position distributions
* D) Because the circuits used zero two-qubit gates
* **Answer:** B
* **Explanation:** Losing phase relationships between positions can still leave position probabilities matching the quantum prediction.


3. **At which ticks were both requirements of the registered phase-sensitive test judged for the overall verdict?**
* A) Ticks 1, 2, and 3
* B) Ticks 2, 3, and 4
* C) Ticks 3, 4, and 5
* D) Only tick 5
* **Answer:** B
* **Explanation:** Both criteria had to pass at ticks two, three, and four, whereas tick five sat outside the registered verdict.


4. **Why did the registered phase-sensitive experiment on IBM Kingston fail?**
* A) It showed zero interference contrast at every tick
* B) Its shortest registered circuit did not establish sufficient closeness to the full prediction against the 0.125 limit
* C) It used 500 qubits and timed out
* D) It lacked a public random beacon
* **Answer:** B
* **Explanation:** Kingston showed interference contrast, but its closeness metric (0.123 with an upper resampling bound of 0.139) did not meet the 0.125 acceptance limit.


5. **What does the discrete Schwinger model system in section 4.3 represent?**
* A) A 3D gravitational black-hole merger
* B) Charged particles interacting with an electric field along a line
* C) Classical fluid flow past a cylinder
* D) A 100-qubit fault-tolerant error-corrected memory
* **Answer:** B
* **Explanation:** The Schwinger model in this section models charged particles and their electric field on a 1D line with charge-field consistency.


6. **What is the current status of the registered 17-test four-site Schwinger model hardware experiment?**
* A) It has already passed on IBM Fez
* B) It is frozen after review and has not yet run on physical quantum hardware
* C) It was cancelled due to a steering bug
* D) It already proved quantum computational advantage
* **Answer:** B
* **Explanation:** The procedure is frozen after review with noise-model runs completed, but physical hardware execution has not yet occurred (estimated at about 80 seconds on IBM's free plan).


7. **Under the third selection rule (`qblock_select3.py`), what role does the measurement histogram play?**
* A) It directly forces any chosen successor state
* B) It acts as a pass/fail gate while the public random number and exact quantum odds select the next state
* C) It replaces the public random number completely
* D) It disables charge conservation checks
* **Answer:** B
* **Explanation:** Under rule 3, the histogram only checks whether quantum-like behavior passes, while the public random number and exact quantum weights pick the successor.


8. **Under rule 2, how much did ten abort-and-retry attempts raise a 0.2225 outcome probability in the measured chain test?**
* A) From 0.2225 to 0.2250
* B) From 0.2225 to 0.9385
* C) From 0.2225 to 0.5000
* D) From 0.2225 to 0.0999
* **Answer:** B
* **Explanation:** Recording a FAIL to keep the state unchanged and retrying ten times raised the measured probability from 0.2225 to 0.9385 (0.9372 analytically).


9. **Why is chain 3 still not considered safe to run on quantum hardware?**
* A) Because it uses floating-point numbers instead of rational numbers
* B) Because its checks do not prove when a commit was published, allowing offline candidate search after a public random number appears
* C) Because it cannot run on a single computer
* D) Because it only works for 100-site grids
* **Answer:** B
* **Explanation:** Without a signed, verifiable timestamp receipt in the checked bytes, a producer can postdate/backdate a commit after seeing the public random number and pick favorable candidates.


10. **What happens at block boundaries in a quantum block region?**
* A) The region stays in continuous coherent superposition across all blocks forever
* B) The measured state prepares the next operation classically rather than forming a continuously coherent quantum universe
* C) Every particle is deleted after one tick
* D) The validator skips all conservation checks
* **Answer:** B
* **Explanation:** Measurements are used at block boundaries to prepare the next step, so the region is classical at those boundaries rather than continuously coherent.
