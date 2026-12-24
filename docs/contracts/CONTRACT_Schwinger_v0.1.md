# CONTRACT_Schwinger_v0.1 (DRAFT, Claude, 2026-12-12)

Status: draft written by Claude so that the second quantum contract is ready before hardware access arrives. Reviewed by Grok (`docs/reviews/REVIEW_Schwinger_PR34_Grok.md`: no defect found in physics, exactness or verifier; its one P1, the error rate of the pass rule, is answered in section 7). The subsequent [contract review](../reviews/REVIEW_Schwinger_Contract_ChatGPT_2026-12-13.md) withheld the freeze. See [the archive](../ARCHIVE.md#schwinger-bootstrap-draft-pr-104-review) for replay and [the successor contract](CONTRACT_Schwinger_v0.2.md) for hardware. Code: `src/simtheory/contracts/schwinger.py`, circuit: `src/simtheory/quantum/schwinger_circuit.py`, records and draft pass rule: [`archived: src/simtheory/quantum/schwinger_record.py`](https://github.com/ChapmIndustries/simulation-theory/blob/0315e2546d1b20243378f26db353bfbd2b9b391d/src/simtheory/quantum/schwinger_record.py), tests: `tests/test_schwinger.py`, `tests/test_schwinger_circuit.py`, [`archived: tests/test_schwinger_record.py`](https://github.com/ChapmIndustries/simulation-theory/blob/0315e2546d1b20243378f26db353bfbd2b9b391d/tests/test_schwinger_record.py), plan and dry runs: `runs/2026-12-12_schwinger_plan.md`.

## 1. Purpose

Roadmap Phase 5 names two quantum contracts. The Hadamard walk (CONTRACT_QuantumWalk_v0.1) is a teaching step. The Schwinger model, quantum electrodynamics in one space dimension, is the first contract with a gauge field: matter hops on a line, and every hop that separates a positive from a negative charge stretches an electric field between them, which costs energy. It is the standard first target for gauge-theory simulation on quantum hardware. This contract fixes an exact classical reference for it, the circuit that hardware will run, and a draft of the statistical test.

At 4 sites the model is classically trivial (6 basis states in the neutral sector). Nothing here is a claim of quantum advantage. The purpose is a verifiable hardware record of a gauge theory, with the same standards as the ledger: exact reference, registered test, published whatever it shows.

## 2. State and rule

N staggered sites (N even), open ends, gauge field removed with Gauss's law, no background field. Site n is one qubit; Z = +1 is bit 0, Z = −1 is bit 1. With s_n = (−1)^n:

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
2. **Charge conservation:** no amplitude ever leaves the sector with the starting total charge (0 from the vacuum).
3. **Exact reversibility:** every gate has a rational inverse; `unstep()` returns the previous integers exactly.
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

The error shrinks as the step shrinks, a little faster than in proportion. The default is a deliberate compromise: a finer step needs more ticks, hence more two-qubit gates, to reach the same physical time. Hardware is compared with the automaton (exact), never with H.

Not covered: the continuum limit, periodic boundaries, a background field (theta term), and any size beyond 6 sites.

## 6. Circuit

X on even qubits prepares the vacuum. Per tick: `XXPlusYYGate(2θ)` on each bond (Qiskit's angle convention is half of ours), then RZ(2α c_n) and RZZ(2α c_kl) with the coefficients of μP + κE written as a polynomial in the z's (`diagonal_coefficients`; for 4 sites: c = 5/2, 1/2, 3/2, −1/2 and c_01 = 2, c_02 = 1, c_12 = 1). The statevector equals the exact amplitudes up to one global phase (checked in CI for 2, 4 and 6 sites).

## 7. Draft test for hardware (NOT frozen)

4 sites, ticks 2 to 7, 8192 shots each, raw counts. Shots whose total charge is not 0 are detected errors and are dropped; the dropped fraction is recorded and a circuit that drops more than half fails.

- **Test A, agreement:** the bootstrap upper bound (the largest of 1000 resamples) of |density(hardware) − density(exact)| is below 1/20. The margin is smaller than the smallest gap to the field-free model at any registered tick (0.076), so passing A at a tick also excludes the field-free model there.
- **Test B, the field:** the same kind of bound on S = TV(hardware, model) − ½ TV(hardware, field-free model) is below 0, at ticks 3 to 7.
- **Run rule:** every registered test passes. Published whatever it shows.

In the archived worktree the verdict is recomputed exactly by `schwinger_record.verify` with no quantum software. Hardware data under the draft is refused by both the runner and the verifier. Freezing needs: this contract reviewed, the open questions below answered, and a frozen pre-registration committed before any hardware time.

## 8. Open questions for reviewers

1. Is test A's margin (1/20) the right size, and is postselection on charge acceptable as the only mitigation?
2. Should the null model for test B be the field-free model, or something harder to beat (for example the model with the wrong coupling J/2)?
3. The bound is the largest of 1000 bootstrap resamples (expected false-pass rate 1/1001; measured at the boundary 0.117% pooled, 0.25% worst cell). Keep, or replace with an exact conservative bound?
4. Is the even-then-odd hop order the best use of gates, or should a symmetric order be used?
5. Citation still to be checked: Klco et al., Phys. Rev. A 98, 032331 (2018) for the first superconducting-device run.
