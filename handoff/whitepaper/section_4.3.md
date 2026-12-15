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
