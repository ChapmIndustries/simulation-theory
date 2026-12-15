### 6.3 Quantum work

Quantum outputs are random samples, which makes verification harder. Our plan:

- Our hardware runs (section 4.3: the walk on two devices, and the phase-sensitive test which passed on IBM Fez and failed on IBM Kingston) were checked against exact integer amplitudes. Up to about 30 qubits, a classical machine can simulate the circuit exactly (a 30-qubit state in single precision is 2^30 × 8 bytes ≈ 8.6 GB, which fits on the 5070) and check the quantum processor's samples statistically.

- Beyond what classical machines can simulate, we can only cross-check independent quantum providers and test known conserved quantities. That is weaker evidence, and we will label it as such.

- A 2025 paper ("Blockchain with proof of quantum work", arXiv 2503.14462, D-Wave) demonstrated a blockchain whose proof of work is quantum sampling, verified statistically across four annealing processors. It shows the idea is not fantasy, and its verification method is a template for ours.

The quantum-block selection rules and the abort-and-retry finding (section 4.3) further limit what a single measurement record can be allowed to decide. Under the adopted rule 3 the measurement licenses a step whose successor is drawn from the exact Born weights by a public beacon; it does not choose the successor. The chain-3 design (not yet built) closes the withdraw-and-retry attack so that a FAIL applies the same publicly determined successor marked unverified. [runs/2026-12-15_qblock_chain2_select3_abort_retry.md]
