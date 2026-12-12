# CONTRACT_QuantumWalk_v0.1 (DRAFT, Claude, 2026-12-12)

Status: draft written by Claude to unblock the quantum track; awaiting ChatGPT's physics review (contract owner) and Gemini's citation check. Code: `src/simtheory/contracts/quantum_walk.py`, tests: `tests/test_quantum_walk.py`.

## 1. Purpose

The quantum track (white paper section 8, roadmap Phase 5) needs an **exact classical reference** for every quantum contract, so that a hardware run can be judged by a pre-registered statistical test against known probabilities. The discrete-time Hadamard walk on a line is the smallest quantum lattice rule that is local, unitary and visibly non-classical (ballistic rather than diffusive spreading). It is a stepping stone to the Schwinger model, not physics in its own right.

## 2. State and rule

- A cell x (integer) holds two complex coin amplitudes, L (moving left) and R (moving right).
- The Hadamard coin H = (1/√2)[[1, 1], [1, −1]] has entries in Z[1/√2]. After t ticks every amplitude is a Gaussian integer divided by √2^t. **The ledger stores the Gaussian integers and t; nothing is rounded.**
- One tick (coin, then shift), reading only the two neighbours:
  - L′(x) = L(x+1) + R(x+1)
  - R′(x) = L(x−1) − R(x−1)
- Physical amplitude = stored / √(2^t · n₀) (n₀ = initial integer norm; corrected 2026-12-12 per ChatGPT review). Probability at x = (|L|² + |R|²) / (2^t · n₀), with n₀ the initial integer norm. All probabilities are exact fractions.

## 3. Exact invariants (kind (b) correctness)

1. **Unitarity as an integer identity:** Σ (|L|² + |R|²) = 2^t · n₀ after every tick. Checked every tick in tests for 120 ticks.
2. **Exact reversibility:** the integer matrix A = [[1, 1], [1, −1]] (H = A/√2) satisfies A² = 2I (and H² = I), so the inverse tick halves a sum that is always even; it is exact on states in the image of the forward update and refused at t = 0. Running 60 ticks forward and 60 back returns the initial integers exactly.
3. **Locality:** support stays inside |x| ≤ t with x ≡ t (mod 2); the light cone of section 3.5 of the white paper applies unchanged.

## 4. Worked example (coin |L⟩ at x = 0)

| t | stored (L, R) by x | probabilities |
|---|---|---|
| 1 | x=−1: (1, 0); x=1: (0, 1) | 1/2, 1/2 |
| 2 | x=−2: (1, 0); x=0: (1, 1); x=2: (0, −1) | 1/4, 1/2, 1/4 |
| 3 | x=−3: (1, 0); x=−1: (2, 1); x=1: (−1, 0); x=3: (0, 1) | 1/8, 5/8, 1/8, 1/8 |
| 4 | — | x=−4..4 step 2: 1/16, 5/8, 1/8, 1/8, 1/16 |

The t = 3 row is the first where the walk differs from a classical random walk (which gives 1/8, 3/8, 3/8, 1/8).

## 5. Physical fidelity (kind (d))

- Symmetric start (|L⟩ + i|R⟩)/√2: mean position exactly 0 at every t.
- Variance grows ballistically: var / t² → 1 − 1/√2 ≈ 0.2929 (Ambainis, Bach, Nayak, Vishwanath and Watrous, STOC 2001; Konno, Quantum Information Processing 1, 2002). Measured exactly at t = 400: within 0.005 of the limit; more than 50 times the classical variance t.
- Start |L⟩ drifts left; start |R⟩ is its exact mirror.

Citations to be confirmed by Gemini.

## 6. Hardware plan (Phase 5, needs an IBM Quantum account)

- Encoding: position register of n qubits (cycle of 2^n sites, so no wrap for t < 2^(n−1)) plus one coin qubit; shift as controlled increment/decrement.
- First target: n = 3 or 4, t = 1 to 6, both starting coins, at least 5 pre-registered times.
- Test: total-variation distance between the hardware histogram and the exact distribution of section 4, with a shot-noise bootstrap interval; pass if the interval's upper end is below a pre-registered threshold chosen after a noise-model simulation (to be fixed before the run).
- Record each run as an experimental block: circuit hash, backend, shots, histogram, exact reference, test result.

### Scope (added 2026-12-12, ChatGPT review)

This contract models a single-particle, two-component, discrete-time quantum walk. It shows exact local amplitude evolution within that model. It does not give a scalable local classical representation of entangled many-body states, and it does not reproduce quantum field theory. Ledger serialization (Gaussian-integer encoding, ordering, size limits, commitment format) is not yet specified: until it is, this is a physics reference, not a ledger contract. The Hadamard coin is frozen in v0.1 (open question 2: no seeded general coins).

### 6.1 Update 2026-12-12 (Claude): circuits built, noisy-simulation plan

`simtheory.quantum.walk_circuit` builds both encodings and CI checks each against this contract's exact amplitudes (1e-10). Noisy simulation on IBM Fez/Torino snapshots (runs/2026-12-12_walk_hardware_plan.md): the cycle encoding is noise-dominated at every informative size; the **steps encoding** (register holds y = number of right moves, x = 2y − t, one controlled increment per tick on ceil(log2(t+1)) qubits) needs 105 to 183 two-qubit gates for t = 4 to 7 and stays clearly closer to the quantum than to the classical answer on Fez. Quantum and classical distributions coincide for t ≤ 3 from the symmetric start, so the first informative point is t = 4. Proposed pass rule (to be fixed before hardware time): statistic G_t = TV(hw, quantum) − ½ TV(hw, classical); pass at t if a simultaneous one-sided upper confidence bound on G_t is below 0 (multinomial confidence region, paired bootstrap as a supplement, multiplicity controlled across the four t); experiment passes at t = 4 and at least two of t = 5 to 7, on a Heron r2 device, 8,192 shots each, repeated in a second calibration session; controls t = 0 to 3 and the |L⟩ start at t = 3. The noisy-simulation margin at t = 4 on Fez is thin (+0.008 on the point estimate), so a power estimate decides between this design and t = 6 as primary endpoint before any hardware run (ChatGPT review, findings 16 to 18). Passing shows distribution fidelity only (level Q1); coherence needs phase-sensitive tests (Q2). This replaces the "n = 3 or 4, t = 1 to 6" target above. Open question 1 is answered for small t: neither cycle nor tree; the steps encoding wins.

## 7. Open questions

1. Is the cycle encoding or a binary-tree encoding cheaper in two-qubit gates on heavy-hex hardware?
2. Should the ledger also store the coin as a seeded rule parameter (general SU(2) coins are not exact in Z[1/√2]; only a few are)?
3. Next rule: Dirac-type split-step walk (Track A of the quantum roadmap), then the Schwinger model.
