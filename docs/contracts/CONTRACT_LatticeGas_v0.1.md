# CONTRACT_LatticeGas_v0.1

Author: ChatGPT (model GPT-5.6, used because the top model had hit its usage limit) · 2026-12-12 · Saved by Claude from the ChatGPT chat (ChatGPT was asked not to write Drive) · Status: proposed Phase 1 physics contract; checked by Claude (all worked vectors, the table, rotation and reflection relations reproduced by the reference code; formulas checked against Frisch et al. 1987) · Target: RULESET_FHP1_V1 = 1 · Depends on: SPEC_CoreLedger_v0.2 (docs/SPEC_CORE_LEDGER.md) · Conformance tests: tests/test_lattice_gas_contract.py

## 0. Decision
RULESET 1 uses **FHP-I**: six moving Boolean channels, no rest channel. Reasons: it matches the byte layout of SPEC_CoreLedger_v0.2 exactly (bits 0 to 5 channels, bit 6 obstacle, bit 7 zero); sound speed c_s = 1/√2; mass and both lattice-basis momentum components are exact local invariants; it is the simplest hexagonal gas with the isotropy needed for hydrodynamics at long wavelengths. FHP-II/III (rest particle, lower viscosity) are candidates for a later ruleset; they change state semantics, genesis and sound speed, so they need a ruleset bump and must never be substituted silently.

## 1. State and tick
- Cell byte: bit 7 = 0, bit 6 = obstacle O, bits 0 to 5 = n_0..n_5. Offsets (dq, dr): 0 (+1,0), 1 (0,+1), 2 (−1,+1), 3 (−1,0), 4 (0,−1), 5 (+1,−1); channel i+3 mod 6 is opposite. Mass m = Σ n_i; momentum p = Σ n_i c_i (integer pair). For measurements the six links have unit length at 60° separation.
- Box: periodic W × H; no boundary operation except obstacle bounce-back.
- Order: COLLIDE at tick t, then STREAM to t+1. Stream-then-collide is non-conforming.
- Tie bit for fluid cell (q, r) at tick t: b = BLAKE2b-256(person "st-rand", seed ‖ u64_le t ‖ i64_le q ‖ i64_le r)[0] & 1; seed is 32 bytes; never from mutable PRNG state.

## 2. Collision rule
With R the +60° rotation (n_i → n_(i+1)): each head-on pair P_i = {i, i+3} (i = 0, 1, 2) goes to R⁻¹P_i if b = 0 and RP_i if b = 1. The alternating triples 0x15 = {0,2,4} and 0x2A = {1,3,5} interchange. Every other fluid state is unchanged.

## 3. Full table (input -> output for b = 0, b = 1; low six bits; obstacles separate)
```
0x00 -> 0x00, 0x00
0x01 -> 0x01, 0x01
0x02 -> 0x02, 0x02
0x03 -> 0x03, 0x03
0x04 -> 0x04, 0x04
0x05 -> 0x05, 0x05
0x06 -> 0x06, 0x06
0x07 -> 0x07, 0x07
0x08 -> 0x08, 0x08
0x09 -> 0x24, 0x12
0x0A -> 0x0A, 0x0A
0x0B -> 0x0B, 0x0B
0x0C -> 0x0C, 0x0C
0x0D -> 0x0D, 0x0D
0x0E -> 0x0E, 0x0E
0x0F -> 0x0F, 0x0F
0x10 -> 0x10, 0x10
0x11 -> 0x11, 0x11
0x12 -> 0x09, 0x24
0x13 -> 0x13, 0x13
0x14 -> 0x14, 0x14
0x15 -> 0x2A, 0x2A
0x16 -> 0x16, 0x16
0x17 -> 0x17, 0x17
0x18 -> 0x18, 0x18
0x19 -> 0x19, 0x19
0x1A -> 0x1A, 0x1A
0x1B -> 0x1B, 0x1B
0x1C -> 0x1C, 0x1C
0x1D -> 0x1D, 0x1D
0x1E -> 0x1E, 0x1E
0x1F -> 0x1F, 0x1F
0x20 -> 0x20, 0x20
0x21 -> 0x21, 0x21
0x22 -> 0x22, 0x22
0x23 -> 0x23, 0x23
0x24 -> 0x12, 0x09
0x25 -> 0x25, 0x25
0x26 -> 0x26, 0x26
0x27 -> 0x27, 0x27
0x28 -> 0x28, 0x28
0x29 -> 0x29, 0x29
0x2A -> 0x15, 0x15
0x2B -> 0x2B, 0x2B
0x2C -> 0x2C, 0x2C
0x2D -> 0x2D, 0x2D
0x2E -> 0x2E, 0x2E
0x2F -> 0x2F, 0x2F
0x30 -> 0x30, 0x30
0x31 -> 0x31, 0x31
0x32 -> 0x32, 0x32
0x33 -> 0x33, 0x33
0x34 -> 0x34, 0x34
0x35 -> 0x35, 0x35
0x36 -> 0x36, 0x36
0x37 -> 0x37, 0x37
0x38 -> 0x38, 0x38
0x39 -> 0x39, 0x39
0x3A -> 0x3A, 0x3A
0x3B -> 0x3B, 0x3B
0x3C -> 0x3C, 0x3C
0x3D -> 0x3D, 0x3D
0x3E -> 0x3E, 0x3E
0x3F -> 0x3F, 0x3F
```
**Conservation.** Unchanged entries trivially; head-on pairs have c_i + c_(i+3) = 0 and both outputs are opposite pairs (mass 2, momentum 0); c_0+c_2+c_4 = c_1+c_3+c_5 = 0 (mass 3, momentum 0). Tests verify all 128 (state, b) entries exhaustively.
**Symmetry.** C_b(Rs) = R C_b(s) for every s and fixed b (exact sixfold covariance). For a mirror M (channel i → −i mod 6), C_b(Ms) = M C_(1−b)(s) on the three head-on states and C_b(Ms) = M C_b(s) elsewhere: a fixed b is not mirror-symmetric, but with an unbiased tie bit the collision kernel is. The hashed universe need not equal its mirror bit for bit; RULESET 1 requires an unbiased tie generator and no measured direction bias across seeds.

## 4. Streaming
Destination channel i of cell x comes from channel i of post-collision cell x − c_i; the obstacle bit never streams. In a periodic box streaming is a bijection on (cell, channel), so it conserves global mass and momentum exactly.

## 5. Density and predictions
- **Phase 1 density d = 1/4 per channel** (genesis a = 1, d = 4), mean 1.5 particles per cell. Chosen over the Reynolds-optimal ≈ 0.19 because Phase 1 is a correctness baseline with frequent collisions.
- Sound speed c_s = 1/√2 ≈ 0.70711 link/tick (Frisch et al. 1987).
- Galilean factor g(d) = ½ (1 − 2d)/(1 − d) = 1/3 at d = 1/4 (equivalently (3 − ρ)/(6 − ρ) with ρ = 6d). It multiplies the nonlinear advection term, so RULESET 1 claims no exact Galilean invariance; the tests below use linear sound and zero-mean shear so it does not bias them.
- Kinematic shear viscosity (Boltzmann prediction) ν = 1/(12 d (1 − d)³) − 1/8 = **0.665123** link²/tick at d = 1/4. A prediction, not an exact invariant: 2D correlations and finite wavenumber effects can shift it.

## 6. Sound-speed acceptance (preregistered; code, seeds, windows and tolerances committed before looking at data)
- Seeds: j = 0..7 as 32-byte little-endian integers; the seed is the unit of replication.
- Boxes 256 × 256 and 512 × 512, d = 1/4, three directions (q, r, q+r) in the 60° embedding.
- Pulse: zero-net-momentum density excess, peak fractional amplitude 1/64, width ≥ 16 links, identical after rotation; deterministic hash selection; residual mean momentum subtracted before fitting.
- Peak estimator: transverse average, subtract mean, track both lobes' first moments in a preregistered window, least-squares fit of position vs tick before a lobe comes within two widths of its periodic image, average |left| and |right| slopes.
- Dispersion estimator: weak modes m = 2..5, k = 2πm/L; fit unwrapped phase; fit ω(k) = c_0 k + α k³ (no intercept); ĉ_s = c_0.
- **Pass:** pooled estimate within 5% of 1/√2; each direction within 5%; direction spread ≤ 3%; peak and dispersion estimates agree within 3%; 95% half-width ≤ 2.5%.
- Uncertainty: one estimate per seed (averaged over boxes and directions); Student-t interval with 7 degrees of freedom; boxes and directions also reported separately; cells or ticks never treated as independent samples.

## 7. Shear-viscosity acceptance
- Same density, boxes, seeds, directions. Initial transverse shear u⊥ = U_0 sin(kx), U_0 = 0.02, modes m = 2, 3, 4; mass conserved exactly; any integer residual in momentum paired with an opposite perturbation so total momentum equals the genesis value.
- Estimator: transverse-momentum Fourier amplitude A(t); fit ln|A| = a − λt from tick 20 until A falls below 20% of its start; ν(k) = λ/k²; per seed and direction regress ν(k) = ν_0 + βk² over the six (box, m) points; ν_0 is the long-wave estimate.
- **Pass:** pooled ν̂ within 15% of 0.665123 (looser than sound because the prediction is Boltzmann-level); each direction within 20%; direction spread ≤ 10%; 95% half-width ≤ 10%; decay slope positive for every seed and direction. Failure is a physics failure to investigate: exact conservation can pass while viscosity fails.

## 8. Worked 7-cell examples (normative golden vectors)
seed = 32 zero bytes; centre C = (3,3); N_i = C − c_i: N0 (2,3), N1 (3,2), N2 (4,2), N3 (4,3), N4 (3,4), N5 (2,4). Bytes listed [C, N0..N5].
1. t = 0. Input [0x09, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20]; tie bits [1,0,1,0,0,0,0]; after collision [0x12, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20]; centre after stream **0x3F** (its own 0x12 leaves).
2. t = 1. Input [0x15, 0x09, 0x12, 0x24, 0x15, 0x2A, 0x00]; tie bits [1,1,1,1,1,1,0]; after collision [0x2A, 0x12, 0x24, 0x09, 0x2A, 0x15, 0x00]; centre after stream **0x18**.
3. t = 2. Input [0x2A, 0x24, 0x09, 0x12, 0x01, 0x20, 0x04]; tie bits [1,1,1,0,1,1,0]; after collision [0x15, 0x09, 0x12, 0x09, 0x01, 0x20, 0x04]; centre after stream **0x03**.

## 9. Obstacles and impulse
- Obstacle cells skip FHP collision; every occupied channel i → i+3 (state_after = 0x40 | R³(channels)); tie bit irrelevant; obstacle bit stays. Particles may sit in an obstacle cell for one tick.
- Book p_before − p_after to cumulative obstacle_impulse (momentum given to the obstacle by the gas), so P_gas + I_obstacle is invariant.
- **Wall example:** centre byte 0x41 (obstacle + channel 0): p_before (1,0); collide → 0x48; p_after (−1,0); impulse **(2,0)**; the particle streams to (3,3) + c_3 = (2,3); centre after stream 0x40.

## 10. Conformance tests (a conforming implementation automates at least these)
Encoding: reject bit 7; exact offsets; opposite channels; tie-bit preimage encoding, digest size and person string. Table: all 128 outputs vs section 3; mass and momentum per entry; triple interchange; only 0x09, 0x12, 0x24 depend on b; rotation covariance; reflection relation; tie-bit balance 0.5 ± 0.01 over ≥ 10^6 bits. Obstacles: all 64 masks bounce back, independent of b; booked impulse = p_before − p_after; gas momentum + impulse exact over a multi-tick run. Streaming: each channel moves by c_i; wrap-around at all edges; obstacle bit never streams; streaming permutes occupation bits. Worked vectors: examples 1 to 3 and the wall example byte for byte. Global: 32 × 32, 1,000 ticks exact mass and momentum; obstacle run exact mass and momentum + impulse; two implementations agree on 256 × 256 × 1,000-tick roots. Genesis: mean occupancy → 1/4 for a = 1, d = 4; obstacle cells not treated as fluid. Physics: run sections 6 and 7 and assert every pass condition; publish raw seed-level estimates, fit intervals and residuals.

## 11. Exit condition
Satisfied only when RULESET 1 implements this table and byte layout, all conservation tests pass exactly, the worked vectors pass byte for byte, independent machines agree on replay roots, sound speed passes section 6, viscosity passes section 7, and raw data plus analysis code are committed. Conservation alone does not show the right macroscopic physics; passing sound and viscosity does not claim Galilean invariance.

## 12. References
- U. Frisch, D. d'Humières, B. Hasslacher, P. Lallemand, Y. Pomeau, J.-P. Rivet, "Lattice gas hydrodynamics in two and three dimensions", Complex Systems 1, 649–707 (1987).
- M. Hénon, "Viscosity of a lattice gas", Complex Systems 1, 763–789 (1987).
- SPEC_CoreLedger_v0.2 (docs/SPEC_CORE_LEDGER.md); src/simtheory/contracts/lattice_gas.py; roadmap Phase 1 exit tests.
