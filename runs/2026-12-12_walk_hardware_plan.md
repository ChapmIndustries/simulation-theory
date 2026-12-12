# Hadamard walk on IBM heavy-hex: noisy-simulation plan (symmetric start)

Fake backends are calibration snapshots, not live devices. 8192 shots, seeds fixed.

| backend | encoding | n | t | qubits | 2q gates | depth | TV to quantum | TV to classical | TV quantum vs classical (ideal) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| fake_fez | cycle | 2 | 1 | 3 | 15 | 54 | 0.030 | 0.030 | 0.000 | no position-marginal difference for this start |
| fake_fez | cycle | 3 | 1 | 4 | 52 | 191 | 0.109 | 0.109 | 0.000 | no position-marginal difference for this start |
| fake_fez | cycle | 3 | 2 | 4 | 103 | 386 | 0.136 | 0.136 | 0.000 | no position-marginal difference for this start |
| fake_fez | cycle | 3 | 3 | 4 | 154 | 581 | 0.159 | 0.159 | 0.000 | no position-marginal difference for this start |
| fake_fez | cycle | 4 | 3 | 5 | 573 | 1703 | 0.581 | 0.581 | 0.000 | no position-marginal difference for this start |
| fake_fez | cycle | 4 | 4 | 5 | 754 | 2256 | 0.588 | 0.588 | 0.250 | noise-dominated |
| fake_fez | cycle | 4 | 5 | 5 | 944 | 2820 | 0.623 | 0.623 | 0.375 | noise-dominated |
| fake_fez | cycle | 4 | 7 | 5 | 1328 | 3954 | 0.567 | 0.596 | 0.344 | noise-dominated |
| fake_fez | cycle | 5 | 8 | 6 | 3611 | 9042 | 0.774 | 0.775 | 0.469 | noise-dominated |
| fake_fez | steps | 2 | 3 | 3 | 26 | 86 | 0.020 | 0.020 | 0.000 | no position-marginal difference for this start |
| fake_fez | steps | 3 | 4 | 4 | 105 | 385 | 0.111 | 0.238 | 0.250 | informative |
| fake_fez | steps | 3 | 5 | 4 | 131 | 486 | 0.158 | 0.343 | 0.375 | informative |
| fake_fez | steps | 3 | 6 | 4 | 157 | 581 | 0.122 | 0.359 | 0.375 | informative |
| fake_fez | steps | 3 | 7 | 4 | 183 | 682 | 0.130 | 0.316 | 0.344 | informative |
| fake_fez | steps | 4 | 8 | 5 | 754 | 2248 | 0.392 | 0.481 | 0.469 | noise-dominated |
| fake_fez | steps | 4 | 10 | 5 | 944 | 2810 | 0.387 | 0.483 | 0.547 | noise-dominated |
| fake_fez | steps | 4 | 12 | 5 | 1138 | 3380 | 0.387 | 0.501 | 0.537 | noise-dominated |
| fake_fez | steps | 4 | 15 | 5 | 1426 | 4229 | 0.347 | 0.492 | 0.580 | noise-dominated |
| fake_torino | cycle | 2 | 1 | 3 | 15 | 54 | 0.044 | 0.044 | 0.000 | no position-marginal difference for this start |
| fake_torino | cycle | 3 | 1 | 4 | 59 | 219 | 0.180 | 0.180 | 0.000 | no position-marginal difference for this start |
| fake_torino | cycle | 3 | 2 | 4 | 118 | 442 | 0.205 | 0.205 | 0.000 | no position-marginal difference for this start |
| fake_torino | cycle | 3 | 3 | 4 | 177 | 669 | 0.212 | 0.212 | 0.000 | no position-marginal difference for this start |
| fake_torino | cycle | 4 | 3 | 5 | 573 | 1699 | 0.623 | 0.623 | 0.000 | no position-marginal difference for this start |
| fake_torino | cycle | 4 | 4 | 5 | 754 | 2247 | 0.627 | 0.627 | 0.250 | noise-dominated |
| fake_torino | cycle | 4 | 5 | 5 | 944 | 2810 | 0.643 | 0.643 | 0.375 | noise-dominated |
| fake_torino | cycle | 4 | 7 | 5 | 1328 | 3942 | 0.590 | 0.613 | 0.344 | noise-dominated |
| fake_torino | cycle | 5 | 8 | 6 | 3609 | 9016 | 0.775 | 0.777 | 0.469 | noise-dominated |
| fake_torino | steps | 2 | 3 | 3 | 26 | 86 | 0.032 | 0.032 | 0.000 | no position-marginal difference for this start |
| fake_torino | steps | 3 | 4 | 4 | 120 | 437 | 0.189 | 0.233 | 0.250 | noise-dominated |
| fake_torino | steps | 3 | 5 | 4 | 150 | 555 | 0.205 | 0.348 | 0.375 | noise-dominated |
| fake_torino | steps | 3 | 6 | 4 | 180 | 668 | 0.170 | 0.380 | 0.375 | informative |
| fake_torino | steps | 3 | 7 | 4 | 210 | 776 | 0.171 | 0.340 | 0.344 | noise-dominated |
| fake_torino | steps | 4 | 8 | 5 | 754 | 2235 | 0.450 | 0.524 | 0.469 | noise-dominated |
| fake_torino | steps | 4 | 10 | 5 | 944 | 2796 | 0.387 | 0.528 | 0.547 | noise-dominated |
| fake_torino | steps | 4 | 12 | 5 | 1138 | 3363 | 0.392 | 0.519 | 0.537 | noise-dominated |
| fake_torino | steps | 4 | 15 | 5 | 1426 | 4209 | 0.351 | 0.500 | 0.580 | noise-dominated |

Runtime 82 s.

## What this shows (Claude, 2026-12-12, about 00:30 ET)

1. **The circuit is right.** Both encodings reproduce the exact integer walk to 1e-10 in statevector simulation
   (tests/test_walk_circuit.py, 12 tests, in CI). The hardware run therefore tests the device, not our code.
2. **The textbook encoding is hopeless on today's devices.** A cycle of 2^n sites with controlled increment and
   decrement needs 573 two-qubit gates for n = 4, t = 3 and is noise-dominated at every size where the quantum
   and classical walks differ (t >= 4).
3. **A cheaper encoding works.** Storing y = number of right moves (x = 2y - t) needs one controlled increment per
   tick on ceil(log2(t+1)) qubits and no wrap: 105 to 183 two-qubit gates for t = 4 to 7 on 4 qubits. On the
   Fez (Heron r2) snapshot the noisy histogram is about twice as close to the quantum answer as to the classical
   one for t = 4 to 7 (TV 0.11 to 0.16 vs 0.24 to 0.36). Torino is borderline. t >= 8 needs a 4-qubit register
   (750+ gates) and is noise-dominated.
4. **Up to t = 3 the position marginal shows nothing.** (The state is already coherent; only the position histogram coincides, and only for this start: the |L⟩ start differs at t = 3.) From the symmetric start the quantum and classical distributions are
   identical for t <= 3 (TV 0), so the first informative hardware point is t = 4.
5. **Proposed pre-registration for the first hardware run** (fix before any hardware time): steps encoding,
   symmetric start, t = 4, 5, 6, 7; 8,192 shots each on a Heron r2 device; pass if TV(hardware, quantum) is below
   half of TV(hardware, classical) with a shot-noise bootstrap 95% interval for t = 4 and at least two of t = 5-7.
   Needs an IBM Quantum account (Chris's hands; open plan is 10 minutes per 28 days, which is ample here).

Caveats: fake backends are old calibration snapshots with a simple noise model (no crosstalk, no drift); a
real device can do better (newer calibration, dynamical decoupling, error mitigation) or worse.

## Fact-check and prior work (Gemini, RESEARCH_HardwareAndAudits_v0.1, Drive 04_Research_Notes; spot-checked by Claude)

- Confirmed: Open Plan = 10 QPU minutes per 28-day rolling window, billed as QPU lock time (not just gate time);
  a March 2026 promotion offers eligible users 180 minutes over 12 months. ibm_fez is Heron r2, ibm_torino Heron r1.
  Fake backends are calibration snapshots with a Markovian noise model (no drift, crosstalk or leakage), so
  real devices may do worse than these numbers.
- **Not new:** counting right moves (x = 2y - t) is a textbook identity, and coin-controlled one-way increment
  is a known circuit saving. Our contribution is the measured comparison and the pass rule, not the encoding.
- Prior hardware walks: cycle walks on 3-5 IBM qubits (arXiv 2307.11027, Hellinger fidelity ~0.8 to 13 steps
  on a 4-node cycle); 24-40 qubit walks on Heron with one-hot encodings and postselection (arXiv 2602.24053).
