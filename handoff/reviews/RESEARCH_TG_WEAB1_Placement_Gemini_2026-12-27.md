# RESEARCH TG: placement of WE-AB-1 and next hardware tests (Gemini, Ultra), saved by Claude

Chat: https://gemini.google.com/app/57ddc278c53883f5. Input Doc INPUT_GeminiTG_WEAB1_2026-12-27. Citations below are Gemini's; Claude has NOT re-checked them (one, arXiv:2508.08734v3, has an odd "published July 31, 2026" date).

## 1. Prior hardware (as reported)
- Superconducting: diamond-lattice flat-band walks with hopping phase 0 vs pi and AB caging on IBM hardware (arXiv:2508.08734v3); Martinez, Chiu, Smitham, Houck, flat-band localization in superconducting circuits (Sci. Adv. 9, eadj7195; arXiv:2303.02170).
- Photonic: 2D discrete-time photonic walk under synthetic magnetic field (Nat. Commun. 14, 6283, 2023).
- Theory/blueprints, not hardware: Boada et al. arXiv:1503.07172; Pang et al. arXiv:2412.03043; Marcos et al. PRL 111, 110504 (arXiv:1306.1674); Di Molfetta and Debbasch arXiv:1409.2122; Cedzich et al. arXiv:1808.10850; Perrin, Fuchs, Mosseri PRB 105, 235404.
- Trapped ions: no DTQW + gauge-field hardware paper confirmed (unverified).

## 2. Honest placement
Physics novelty: none. Compiled, WE-AB-1 is a one-qubit Mach-Zehnder/Ramsey interferometer (H, Z phase, H). Prior work already realises multi-site lattices with real spatial superposition. What it adds: end-to-end traceability from a frozen integer gauge-walk contract to raw QPU counts (pinned QASM digests, registered bands, offline replay), and a single-qubit error floor on ibm_fez (readout asymmetry all0 71 flips vs all1 238) that separates future multi-qubit failures from single-qubit error. Not evidence of entanglement, many-qubit coherence, hardware gauge locality or advantage.

## 3. Ranked next tests (~40 QPU s, Heron)
1. Uncompiled 2-site / 1-plaquette position+coin walk with AB caging: 3 qubits, 8-14 CZ, depth 25-40, ~18-25 s. Exposes loss of coherence between position qubits; destructive interference at the forbidden exit at f=pi.
2. Gauge link as a qubit (flux in superposition): 3-4 qubits, 6-12 CZ, depth 18-32, ~15-22 s. Link in |+> should erase contrast via which-path dephasing (complementarity).
3. 4-site multi-step DTQW with readout-asymmetry control: 4 qubits, 16-28 CZ, depth 45-75, ~25-35 s. Cumulative CZ error and |1>->|0> readout bias vs the ballistic two-peak pattern.
Gate counts are estimates, not transpiled outputs. Suggests a repeat on a second Heron (ibm_kingston).

## 4. Unverified
WE-AB-1 provider origin; trapped-ion citation; ibm_kingston calibration; section 3 gate counts.
