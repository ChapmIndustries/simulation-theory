# CONTRACT_Schwinger_v0.2 (Claude, 2026-12-13; registration v1 FROZEN)

Status: v0.1 was reviewed by Grok (`docs/reviews/REVIEW_Schwinger_PR34_Grok.md`) and by ChatGPT as contract owner (`docs/reviews/REVIEW_Schwinger_Contract_ChatGPT_2026-12-13.md`: physics 9.4, contract 8.5, freeze withheld on seven findings). v0.2 answers those findings. Sections 1 to 6 are v0.1 with wording fixes; section 7 is new; section 8 lists what changed and what is still open. After four review rounds (contract 8.5, 9.2, 9.5, 9.6) ChatGPT approved the freeze. The registration (`simtheory.quantum.schwinger_v1.PREREG`, id schwinger-n4-v1) was frozen in commit 531df19, which changes its status field and nothing else; BLAKE2b-256 of the frozen registration is `12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb`. No hardware data existed at that commit. Any change to the registration from here on is a new registration with a new id. Code: `src/simtheory/contracts/schwinger.py`, `src/simtheory/quantum/schwinger_circuit.py`, `src/simtheory/quantum/schwinger_v1.py`, `experiments/schwinger_run.py`, `experiments/schwinger_wrong_models.py`. Run note: `runs/2026-12-13_schwinger_v1.md`.

## 1. Purpose

Roadmap Phase 5 names two quantum contracts. The Hadamard walk (CONTRACT_QuantumWalk_v0.1) is a teaching step. The Schwinger model, quantum electrodynamics in one space dimension, is the first contract with a gauge field: matter hops on a line, and every hop that separates a positive from a negative charge stretches an electric field between them, which costs energy. It is the standard first target for gauge-theory simulation on quantum hardware. This contract fixes an exact classical reference for it, the circuit that hardware will run, and a draft of the statistical test.

At 4 sites the model is classically trivial (6 basis states in the neutral sector). Nothing here is a claim of quantum advantage. The purpose is a verifiable hardware record of a gauge theory, with the same standards as the ledger: exact reference, registered test, published whatever it shows.

## 2. State and rule

N staggered sites (N even), open ends, gauge field removed with Gauss's law, no background field. The field entering at the left end is zero, and in the neutral sector so is the field leaving at the right end. Gauss's law is built into this reduced description: the experiment can detect a shot that left the neutral sector (total charge not 0), but it does not measure a local violation of Gauss's law, and the electric field is not a separate degree of freedom here. Site n is one qubit; Z = +1 is bit 0, Z = −1 is bit 1. With s_n = (−1)^n:

- particle at site n: p_n = (1 + s_n z_n) / 2. The empty state ("vacuum") is bits 1, 0, 1, 0, ... from site 0.
- charge at site n: q_n = (z_n + s_n) / 2, so even sites carry +1 when occupied and odd sites −1.
- electric field on the link between n and n+1: L_n = q_0 + ... + q_n, an integer.
- P = Σ p_n (particle number), E = Σ L_n² over the N − 1 links (field energy).

The Hamiltonian being imitated is H = w Σ_bonds (XX + YY)/2 + m P + J E.

**The contract is a discrete automaton, not H.** One tick applies, in this order:

1. the hop gate exp(−i θ (XX + YY)/2) on bonds (0,1), (2,3), ...;
2. the same gate on bonds (1,2), (3,4), ...;
3. the diagonal phase exp(−i (μ P + κ E)).

**Exact arithmetic.** θ, μ and κ are integer multiples of one angle α whose cosine and sine are both rational: cos α = 40/41, sin α = 9/41 (a Pythagorean triple). Every gate then has entries in Q(i), so every amplitude is a Gaussian integer over one common integer denominator. The ledger stores those integers; nothing is rounded on any machine at any tick. Default multiples: θ = 2α, μ = α, κ = 2α, which is m/w = 1/2 and J/w = 1 exactly, with time step w·dt = 2α ≈ 0.4426. These are the parameters of the first trapped-ion experiment on this model, on four qubits (Martinez et al., Nature 534, 516 (2016), arXiv:1605.04570: "electric field energy J = w and particle mass m = 0.5w"; checked against the paper by Claude, 2026-12-12). Their spin Hamiltonian is the H above with sites numbered from 1, which swaps the roles of even and odd sites and changes nothing measurable. Their time evolution and ours are different discretisations of the same H, so the curves are not expected to coincide point for point.

The hop gate acts only inside the pair of states where the two sites differ: |01⟩ → cos θ |01⟩ − i sin θ |10⟩ and the mirror image, with cos 2α = 1519/1681 and sin 2α = 720/1681.

## 3. Exact invariants (kind (b) correctness)

1. **Unitarity as an integer identity:** Σ |stored|² = denominator² after every tick.
2. **Charge conservation:** no amplitude ever leaves the sector with the starting total charge (0 from the vacuum). On hardware a shot outside that sector is called neutral-sector leakage below.
3. **Exact reversibility:** every gate has a rational inverse; `unstep()` returns the previous integers exactly, for full ticks (not for a last tick made without its phase).
4. **The last diagonal is invisible:** dropping the final tick's diagonal phase changes no outcome probability in the Z basis. The hardware circuit drops it and saves (N − 1)(N − 2)/2 two-qubit rotations.
5. **The first tick cannot see the field:** after one tick (final diagonal dropped) the model and the field-free model (κ = 0) have identical distributions. The field shows from tick 2.

## 4. Worked examples

- 2 sites, 1 tick: density = sin²(2α) = (720/1681)² = 518400/2825761.
- 4 sites, vacuum = 0101 (binary, site 0 rightmost). A pair on bond (0,1) is 0110: P = 2, links (1, 0, 0), E = 1. Charges at the two ends, 1100: P = 2, links (1, 1, 1), E = 3. The field between separated charges is what the model is about.
- 4 sites, tick 1: density = 1928573193600/7984925229121 ≈ 0.241527 (denominator 41⁸).
- 4 sites, tick 5: BLAKE2b-256 of the canonical state is `3a55861adfb4943b05f0c2b297edbc3ec04445e0e07329feee9204fe8b8106a8` (golden value in `tests/test_schwinger.py`).

Particle density by tick (4 sites, exact, rounded here): 0.2415, 0.5003, 0.3581, 0.1965, 0.2653, 0.3779, 0.3507 for ticks 1 to 7. With the field switched off: 0.2415, 0.5758, 0.5236, 0.3355, 0.4647, 0.6918, 0.5241.

## 5. Physical fidelity (kind (d))

The automaton is not the continuous-time Hamiltonian. Measured against dense diagonalisation of H (largest density difference for w·t ≤ 3.1, 4 sites):

| cos α, sin α | w·dt | max error |
|---|---|---|
| 12/13, 5/13 | 0.790 | 0.251 |
| 40/41, 9/41 (default) | 0.443 | 0.083 |
| 180/181, 19/181 | 0.210 | 0.027 |
| 760/761, 39/761 | 0.103 | 0.011 |

The error of this one observable shrinks as the step shrinks over the four steps tried; that is a measured finite-step trend, not a proof of a convergence order, and the four rows do not sample the same physical times. Note that the default step's error (0.083) is larger than the hardware margin of section 7 (0.05): a pass is agreement with the automaton and says little about the continuous-time model. The default is a deliberate compromise: a finer step needs more ticks, hence more two-qubit gates, to reach the same physical time. Hardware is compared with the automaton (exact), never with H.

Not covered: the continuum limit, periodic boundaries, a background field (theta term), and any size beyond 6 sites.

## 6. Circuit

X on even qubits prepares the vacuum. Per tick: `XXPlusYYGate(2θ)` on each bond (Qiskit's angle convention is half of ours), then RZ(2α c_n) and RZZ(2α c_kl) with the coefficients of μP + κE written as a polynomial in the z's (`diagonal_coefficients`; for 4 sites: c = 5/2, 1/2, 3/2, −1/2 and c_01 = 2, c_02 = 1, c_12 = 1). The statevector equals the exact amplitudes up to one global phase (checked in CI for 2, 4 and 6 sites).

## 7. Test for hardware: registration v1 (frozen)

`simtheory.quantum.schwinger_v1.PREREG` holds every number below. 4 sites, ticks 2 to 7, 16,384 shots per circuit, raw counts, one job of 18 circuits (6 science circuits, then an all-0 and an all-1 readout circuit on each one's physical qubits).

**What is estimated.** The distribution of Z-basis outcomes conditional on measured total charge 0. Other shots (neutral-sector leakage) are counted, published and dropped; a circuit that drops more than half fails. A pass is postselected agreement, not unconditional device fidelity. Raw and kept densities and distances are both in every record.

**Three tests per circuit**, on the K kept shots, q the contract's exact distribution, f the exact field-free one:

- **A, density:** |density − exact| < 1/20 − sqrt(L_A / 2K), with L_A = 4.606 ≥ ln 100 (Hoeffding's inequality).
- **B, the field** (ticks 3 to 7): S = TV(p, q) − ½ TV(p, f) < −(3/2) sqrt(L_B / 2K), with L_B = 8.733 ≥ ln 6200 (Weissman's bound on the L1 error of an empirical distribution over 6 outcomes; 62 = 2⁶ − 2).
- **C, distance:** TV(p, q) < 1/10 − sqrt(L_B / 2K).

Each inequality is squared and cleared of denominators, so the verdict is a comparison of integers: no floating point, no bootstrap, no random numbers. Each test passes wrongly with probability at most 1/100 if the shots are independent and identically distributed. **The run passes only if all 17 tests pass**; a false run-level pass needs the false test to pass, so its probability is also at most 1/100, with no division by 17. The guarantee is about shot noise only: not drift within the job, not correlated readout errors, not errors that conserve charge.

**What a pass claims, and what it cannot.** Agreement of the kept Z-basis distribution with the contract at six times, within the margins, and closer to the contract than to the same model without the electric field. It does not identify the unitary: reversing the signs of mass and field together, or moving the phase layer to the start of the tick, gives exactly the same Z-basis distributions from this start state. `experiments/schwinger_wrong_models.py` lists 30 cases (plus the contract as a control) at unlimited shots and at the registered shots. Rejected, each by an approximate shot-noise separation above 20 (a sensitivity diagnostic from a first-order estimate, not a significance level): no field, half field, 3/4 field, 5/4 field, double field, either sign alone, no mass, double mass, hopping at 1/2, 3/4 or 5/4 strength, reversed bond order, the continuous-time Hamiltonian, uniform noise, and each of four wrong fields with 30% readout decay on the worst single qubit. Also rejected: the contract mixed half and half with uniform noise (separation about 15). Passing by design: the contract mixed 3 to 1 with uniform noise (that is the noise allowance), and one-directional 1 to 0 readout decay equal on all qubits (it cannot change the kept distribution, because every neutral outcome has two 1s; this does not carry over to symmetric bit flips or correlated readout errors). Borderline: the right model read out with 30% decay on one qubit only, which the rule would probably fail; that is a device too noisy for the claim, not a wrong model let through. Test C exists because the draft's tests A and B passed a field at 3/4 strength at every tick.

**Circuit binding.** Each record carries the logical circuit as a list of gates with exact rational angles; `verify` regenerates the list from the contract and the tick, so a substituted circuit fails even if its hashes were recomputed. The texts of all 18 transpiled circuits (6 science, 12 readout) are stored; the physical qubits in a record are read from the measurement instructions of those texts, by the runner and again by the checker; the hashes, order and measurement mappings of the 18 circuits form a manifest that is written to disk before submission and whose hash is in every record.

**Two levels of checking, kept apart.** `schwinger_v1.accept` is pure Python and needs no quantum software: it verifies the chain, the registered gate lists, the measurement mappings, the manifest, the attempt log, and recomputes every statistic from the counts; it returns PASS, FAIL or INVALID. It cannot tell whether a stored transpiled text implements the registered gates. That is the **hardware audit**, `python experiments/schwinger_run.py --check <records>`: it simulates every stored circuit again (logical and transpiled against the contract's distribution, readout circuits against all zeros and all ones, tolerance 1e-9) and fails closed, so a text that does not parse or does not match makes the run INVALID. The runner performs the same audit before submission and after the result. A result counts only if both levels pass.

**Execution.** Device: operational IBM Heron revision 2 or newer with the fewest pending jobs at submission, among the devices the executing account and instance can reach, ties by name; if none, postpone. Software pinned: qiskit 2.6.3, qiskit-ibm-runtime 0.52.1. Transpiler optimisation level 3, seed 11, layout chosen by the transpiler. SamplerV2 with gate twirling, measurement twirling and dynamical decoupling off; no mitigation besides the charge postselection.

**Retries.** The script never cancels a job and waits for a queued or running job however long it takes. A network or retrieval error is never a reason to submit again: the same job id is fetched again, and if it cannot be resolved the script stops without submitting and resumes that job when started again. A new submission of the same 18 circuits is allowed only after the provider reports the earlier job as ERROR or CANCELLED, or as DONE with fewer than 18 results (kept on disk), and at most 3 submissions in total. The intent to submit is written to disk before the provider is called and the job id the moment it exists; if the script dies in between, the outcome is unknown and nothing is submitted again until a person has checked the provider's job list and edited the state file, which is reported in the run note. A result already on disk is finished without submitting anything. the raw counts are written before they are evaluated; a finished run is never overwritten or repeated. If the device's calibration has changed so that the manifest's circuits cannot be reproduced exactly, nothing is resubmitted. The first full result is the result and is published whatever it shows, with every attempted job id.

**Records.** A hardware run is valid only under a frozen registration, from a clean commit, with the registered software versions, with its calibration file, on the device the selection rule picks from the recorded list of eligible devices. None of this proves that a device produced the counts; that rests on the published job ids.

**Dry runs** (Aer noise models of two calibration snapshots, never to be read as hardware): both pass all 17 tests. Margins are not wide: at tick 7 on the worse snapshot the density error is 0.028 against an allowed 0.036 and the distance 0.047 against an allowed 0.081. A real device on a worse day can fail, and that result would be published.

## 8. Changes since v0.1, and what is open

1. Bootstrap bound replaced by exact finite-sample bounds; false-pass level 1/100 per test and per run (ChatGPT P1-SCHW-01).
2. Estimand stated as conditional; raw and kept numbers recorded; state-dependent leakage tried (P1-SCHW-02).
3. Logical circuit bound to the tick; transpiled circuit audited (P1-SCHW-03).
4. Strict hardware schema; calibration required (P1-SCHW-04).
5. Selection, compilation, runtime options, manifest and retries registered (P1-SCHW-05).
6. Claim narrowed; wrong-model table; test C added (P1-SCHW-06, P2-05).
7. One verdict that verifies first (P1-SCHW-07).
7a. After ChatGPT's second round (contract 9.2, science approved, four findings in the run script): the hardware audit fails closed (R2-01); the retry rule is a state machine that never resubmits on a network or retrieval error and resumes after a restart (R2-02); all 18 circuits and their measurement mappings are bound by a pre-submission manifest (R2-03); hardware output is mandatory, written before evaluation and never overwritten (R2-04); software versions pinned and field validation tightened (P2-R2-03). After the third round (contract 9.5, science fully approved, one blocker): a submission whose outcome is unknown blocks every later submission (R3-01); a result already on disk is finished on restart (P2-R3-01).
8. Shots 8,192 to 16,384 (power under the stricter rule; about 295,000 shots in the job, estimated near 80 seconds of the 564 seconds of QPU time left this month).
9. Wording: neutral-sector leakage; convergence; boundary fields (P2-03, P2-04). Earlier work on superconducting devices: Klco et al., Phys. Rev. A 98, 032331 (2018), cited as earlier work with no claim about who was first (P2-06).

Open: the hardware run itself, one job of about 80 seconds of QPU time, which needs Chris's yes. ChatGPT's operating conditions: one runner and one output path; after a submission of unknown outcome, positive confirmation from IBM before any other attempt. Later: a phase-sensitive circuit that separates the two degenerate models; a symmetric (second-order) tick as a separate contract.
