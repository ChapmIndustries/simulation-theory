# Run: FHP-I sound-speed pilot (2026-12-12)

Not the preregistered Phase 1 test (CONTRACT_LatticeGas_v0.1 section 6); a pipeline check.
Kind of correctness: (d) physical fidelity. Engine: `simtheory.fast` (bit-identical to the reference
ledger, tests/test_fast.py). Script: `experiments/fhp_sound_pilot.py`. Density d = 1/4, standing
density wave along axial q, mode m = 2, amplitude A = 0.1, damped-cosine fit.

| Box | Seeds | Ticks | c_s measured (mean ± 2 SE) | Theory 1/√2 | Deviation |
|---|---|---|---|---|---|
| 64 × 64 | 1 | 120 | 0.7185 | 0.7071 | +1.6% |
| 128 × 128 | 6 | 240 | 0.7145 ± 0.0074 | 0.7071 | +1.0% |
| 256 × 256 | 4 | 400 | 0.7070 ± 0.0026 | 0.7071 | −0.0% |

Reading: the measured sound speed approaches the FHP-I prediction as the box grows (finite-k
dispersion makes small boxes read slightly fast), consistent with the contract's dispersion fit
ω = c_0 k + α k³. Only one direction was measured; the full protocol needs three directions, two box
sizes, 8 seeds, A = 1/64 and the preregistered estimators. Seeds here drive a NumPy RNG for the
initial state (not the ledger genesis rule), so these runs are not ledger-replayable; the full test will use ledger genesis.
