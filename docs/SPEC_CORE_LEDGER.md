# SPEC: Core Ledger v0.2

Author: Claude · 2026-12-12 · Status: DRAFT for team review · Supersedes SPEC_CoreLedger_v0.1 · Companion to SPEC_WhitePaper_v0.5/v0.6 and SPEC_Roadmap_v0.5/v0.6 · Repo: https://github.com/ChapmIndustries/simulation-theory (mirror: docs/SPEC_CORE_LEDGER.md)

*Purpose: fix the exact bytes every agent builds against in Phase 1 (2D FHP lattice gas, box mode), so two independent implementations produce identical state roots. Phase 2 (GPU, cone mode) and Phase 3 (Proof of Simulation) extend this; they must not change Phase 1 bytes without a version bump.*

## Changes since v0.1

v0.1 was a vocabulary skeleton written before the white paper. v0.2 adopts the Phase 0 decisions (decided by team 2026-12-12, Chris may override) and pins down encodings:

1. Genesis is a seeded random airdrop (not all tokens at the origin).
2. Cells are keyless contract accounts; observers (later) derive a home cell from a public key, never a seed phrase.
3. All ledger state is integers. No floats anywhere in state, hashes or validation.
4. First physics is the 2D FHP lattice gas on a hexagonal lattice with axial (q, r) coordinates, box mode, periodic edges, with optional obstacle cells.
5. Custom off-chain ledger in Python (reference) first; Ethereum only as an optional teaching extra later (commit state roots to a devnet).
6. Tokens are occupation bits per velocity channel, not objects with float positions and momenta. v0.1's "token with mass, charge, spin, position, momentum" is retired for Phase 1.

## 1. Conventions

- **Hash H.** BLAKE2b with a 32-byte digest (Python `hashlib.blake2b(data, digest_size=32)`), with a domain-separation `person` string per use (below, max 16 bytes). Chosen because it is in the Python standard library (AGENTS.md: stdlib first) and has fast GPU implementations. Switching to BLAKE3 later is a rule-set version bump, not a silent change.
- **Integers.** Encoded as fixed-width little-endian two's complement: `u8`, `u32`, `u64`, `i64`. Coordinates are `i64`. No variable-length integers.
- **Rule-set version.** A `u32`. Phase 1 starts at `RULESET_FHP1_V1 = 1`. Every block names the version it used; any change to encodings, collision tables or tie-breaking bumps it.
- **Seed.** 32 bytes, recorded in genesis. Test seeds are written as hex in fixtures.

## 2. Lattice and cell state (Phase 1)

- **Box.** Width W and height Hgt (both `u32`, both ≥ 4), periodic in q and r: cell (q, r) with 0 ≤ q < W, 0 ≤ r < Hgt; neighbours wrap modulo W and Hgt. (A periodic axial box is a sheared parallelogram on screen; that is fine for physics and only affects display.)
- **Channels.** Six moving channels i = 0..5 with axial offsets (1,0), (0,1), (−1,1), (−1,0), (0,−1), (1,−1). Channel i+3 mod 6 is opposite channel i. No rest channel in RULESET 1 (sound speed 1/√2 then applies; white paper 4.1).
- **Cell state.** One byte: bits 0..5 are channel occupancies n_i ∈ {0,1}; bit 6 is the obstacle flag; bit 7 must be 0. Particles may sit in an obstacle cell for one tick: they stream in, are reflected by the collide step, and stream back out (section 4).
- **Integer momentum.** In the lattice basis (e1, e2) the channel velocities are the integer pairs above, so a cell's momentum is p = Σ n_i · c_i, an integer pair. Mass = Σ n_i.
- **Cell address (identifier only).** `addr(q, r) = H(person=b"st-cell", u32 ruleset ‖ i64 q ‖ i64 r ‖ u64 layer)` with layer = 0 in box mode. Cells are keyless: no key can sign for a cell; only the contract changes it.

## 3. State root

- Leaves are the cells in row-major order (r outer, q inner): `leaf(q,r) = H(person=b"st-leaf", i64 q ‖ i64 r ‖ u8 state)`.
- Internal nodes: `node = H(person=b"st-node", left ‖ right)`. If a level has an odd count, the last node is promoted unchanged (not duplicated, to avoid the known duplicate-leaf ambiguity).
- `state_root = H(person=b"st-root", u32 W ‖ u32 Hgt ‖ merkle_top)`, so boxes of different sizes cannot share a root.
- Empty cells are still leaves in Phase 1 (box mode, small lattices). Sparse trees for "empty space is cheap" come with cone mode in Phase 2.

## 4. One tick: the FHP contract interface

A contract is a pure function `next_state(cell_and_six_neighbours, seed, tick, q, r) -> byte`. It reads only the cell and its six neighbours (locality). Internally it is two steps, and the receipt keeps both (white paper 4.1.1):

1. **Collide** (inside each fluid cell, at tick t): the post-collision byte is a function of the cell's own byte and one tie-breaking bit b = lowest bit of `H(person=b"st-rand", seed ‖ u64 t ‖ i64 q ‖ i64 r)[0]`. The collision table is CONTRACT_LatticeGas_v0.1 (ChatGPT). Until it lands, the reference uses FHP-I: head-on pairs {i, i+3} rotate to {i+1, i+4} if b = 1 or {i−1, i+2} if b = 0; symmetric triples {0,2,4} ↔ {1,3,5}; every other state unchanged. **Obstacle cells** apply bounce-back: every occupied channel i becomes i+3. The momentum change of the particles in obstacle cells, p_before − p_after, is added to obstacle_impulse, so gas momentum (summed over all cells, obstacle cells included) plus obstacle_impulse never changes.
2. **Stream** (to tick t+1): channel i of the post-collision cell at x moves to cell x + c_i. A cell's new byte is the OR of the incoming channel bits from its six neighbours, plus its own obstacle flag.

The tie-breaking bit must be unbiased; a test runs the lattice rotated by 60° and checks no direction is favoured (roadmap Phase 1 exit test 3).

## 5. Blocks

Block n holds tick n → n+1. Header fields, encoded in this order and hashed with `person=b"st-block"` to give the block hash:

| Field | Type | Meaning |
|---|---|---|
| parent_hash | 32 bytes | hash of block n−1; for genesis, the genesis-parameter commitment of section 6 |
| height | u64 | n (genesis = 0) |
| ruleset | u32 | rule-set version |
| state_root | 32 bytes | root of the state after this block |
| mass | u64 | total particles after this block |
| momentum_e1, momentum_e2 | i64, i64 | total gas momentum after this block |
| obstacle_impulse_e1, _e2 | i64, i64 | cumulative momentum given to obstacles since genesis |
| producer | 32 bytes | in proof of authority: H of the coordinator's public key (zero bytes in tests) |

Phase 3 adds worker commitments, audit randomness source and audit results after these fields (rule-set bump).

## 6. Genesis (seeded airdrop)

Inputs: seed, W, Hgt, density numerator a and denominator d (`u32`, 0 ≤ a ≤ d), and an obstacle mask (list of (q, r), possibly empty). For every fluid cell and channel i: `u = u64 from first 8 bytes of H(person=b"st-genesis", seed ‖ i64 q ‖ i64 r ‖ u8 i)`; channel occupied iff `u mod d < a`. (Modulo bias is below 2^-32 for d < 2^32 and accepted for teaching; documented.) Genesis commits to its inputs: `genesis_params = H(person=b"st-genesis-par", seed ‖ u32 W ‖ u32 Hgt ‖ u32 a ‖ u32 d ‖ H(person=b"st-obstacles", concatenation of i64 q ‖ i64 r for obstacle cells sorted by (q, r)))` is block 0's parent_hash, so the seed that drives every later tie bit is bound into the chain (a validator handed a different seed fails at genesis). Block 0's state_root is the airdrop state and its totals are the invariants. All 32-byte header fields must be exactly 32 bytes; a header of any other length is invalid.

## 7. Validation (what makes a block acceptable)

A validator holding block n−1's state and block n accepts it only if all hold. Letters are white paper 5.1's kinds of correctness.

1. (a) parent_hash, height and ruleset match.
2. (a, b) **Recompute, don't trust totals.** Recompute every cell in box mode (Phase 1) or the audited cells (Phase 3) from the parent state with the contract; the recomputed state_root must equal the header's.
3. (b) mass equals the parent's mass.
4. (b) momentum + obstacle_impulse equals the parent's momentum + obstacle_impulse, componentwise, exactly. With no obstacles, momentum alone is unchanged.
5. (b) Each fluid cell's collision conserves its own mass and momentum (checked per cell, not just in total).

## 8. Reference implementation and tests (Phase 1 track "ledger core")

- `src/simtheory/ledger.py`: encodings, H, state root, block header, genesis, validator.
- `src/simtheory/contracts/lattice_gas.py`: FHP-I collide + stream (replaced by CONTRACT_LatticeGas_v0.1's table when it lands).
- Tests: (i) golden vectors: fixed seed + 8×8 box → fixed genesis root and root after 10 ticks, committed in the repo so any second implementation (GPU, other language) can check itself; (ii) conservation over 1,000 ticks in a periodic 32×32 box; (iii) the worked example of white paper 4.1.1; (iv) the four adversarial blocks of roadmap Phase 1 exit test 5 are rejected; (v) replay from genesis reproduces every root.

## 9. Open points

1. Collision table and tie-breaking for the final FHP variant (CONTRACT_LatticeGas_v0.1, ChatGPT). Rest channel stays out of RULESET 1.
2. Whether obstacle bounce-back happens in the collide step (as here) or as a separate wall step; affects only receipts, not totals.
3. Hash choice for GPU speed (BLAKE2b vs BLAKE3) after the Phase 2 benchmark.
