# SPEC: Core Ledger v0.3

Author: Claude · 2026-12-12 · Status: team draft, ruleset 1 frozen; ruleset 3 (forced) draft in section 11 · Supersedes SPEC_CoreLedger_v0.2 · Companion to the white paper and roadmap v0.7 · Repo: https://github.com/ChapmIndustries/simulation-theory (mirror: docs/SPEC_CORE_LEDGER.md)

*Purpose: fix the exact bytes every agent builds against in Phase 1 (2D FHP lattice gas, box mode), so two independent implementations produce identical state roots. Phase 2 (GPU, cone mode) and Phase 3 (Proof of Simulation) extend this; they must not change Phase 1 bytes without a version bump.*

## Changes since v0.2

v0.3 changes **no bytes**: every golden hash from v0.2 still holds, and ruleset stays 1. It exists because the spec now has a second, independent implementation (`impl/c/stledger.c`, C99 with its own BLAKE2b from RFC 7693) that agrees with the Python reference on every header field, and writing it exposed places where v0.2's text allowed more than one reading. Each is now pinned down:

1. **Tick index (was wrong in v0.2).** v0.2 said "block n holds tick n → n+1". The reference has always done the opposite: block n (n ≥ 1) holds the transition from state n−1 to state n, and the tie bits use tick index t = n−1, the parent's height (section 5). An implementation that followed v0.2's sentence would diverge at block 1.
2. **Hash parameters.** BLAKE2b is unkeyed, no salt, fanout 1, depth 1, 32-byte digest; the personalisation string is ASCII, at most 16 bytes, zero-padded to 16 (section 1).
3. **Genesis obstacle cells** hold exactly the byte 0x40 (no particles); the airdrop runs only over fluid cells. The 8-byte draw is read little-endian (section 6).
4. **Obstacle list.** Duplicates are ignored; every obstacle must lie inside the box. v0.2 allowed out-of-box obstacles, which changed the genesis commitment without changing any state: two chains with different identities and identical physics. The Python reference, both cone engines and the C implementation now reject them (section 6).
5. **Header totals** count particles in obstacle cells too (they sit there for one tick between bounce and stream), and the cumulative obstacle impulse is the sum over ticks of p_before − p_after over obstacle cells (section 5).
6. **Coordinates in hashes** (leaf, tie bit, genesis) are the in-box coordinates 0 ≤ q < W, 0 ≤ r < Hgt, never unwrapped ones (sections 3 and 4).
7. **Box size cap.** 4 ≤ W, Hgt ≤ 65536, so W·Hgt ≤ 2^32 cells and mass ≤ 6·2^32 fits easily in u64 (section 2). v0.2 gave no upper bound.
8. **Bit 7.** A state byte with bit 7 set is invalid wherever a state byte is received (worker openings, halos, checkpoints). In box mode it cannot arise, because every state is genesis or recomputed (section 2).
9. **producer** is opaque 32 bytes in ruleset 1: validators hash it as given and attach no meaning; its key format is fixed when proof of authority is built, as a ruleset bump (section 5).
10. New section 10: **conformance**, i.e. what a further implementation must pass, and how the two current ones are cross-checked in CI.
11. Review: Gemini read v0.3 and the C code from Drive (REVIEW_CoreLedger_v0.3_Gemini_2026-12-12, 04_Research_Notes). Its byte-level findings (items 7 to 9, the stale comment it rated P0, strict input parsing, a verify mode, exhaustive and boundary vectors) are fixed in this version; see section 10. Its re-check (REVIEW_CoreLedger_v0.3.1_Gemini_2026-12-12) found no P0, scored the dimension 8.5, and its remaining small items (canonical decimals, a 32-bit size guard, personalisation tests) are fixed too. Still open: a third implementation by another agent.

Everything in v0.2's "Changes since v0.1" still stands: seeded airdrop genesis; keyless cells (observers later derive a home cell from a public key); integers only; 2D FHP lattice gas first, box mode, periodic, optional obstacles; custom off-chain ledger with Ethereum optional; occupation bits instead of token objects. (Decided by team 2026-12-12, Chris may override.)

## 1. Conventions

- **Hash H.** Unkeyed BLAKE2b (RFC 7693) with a 32-byte digest, no salt, fanout 1, depth 1 (Python `hashlib.blake2b(data, digest_size=32, person=...)`), with a domain-separation personalisation string per use: ASCII, at most 16 bytes, zero-padded to 16 in the parameter block. Chosen because it is in the Python standard library (AGENTS.md: stdlib first) and has fast GPU implementations. Switching to BLAKE3 later is a rule-set version bump, not a silent change.
- **Integers.** Encoded as fixed-width little-endian two's complement: `u8`, `u32`, `u64`, `i64`. Coordinates are `i64`. No variable-length integers.
- **Rule-set version.** A `u32`. Phase 1 starts at `RULESET_FHP1_V1 = 1`. Every block names the version it used; any change to encodings, collision tables or tie-breaking bumps it.
- **Seed.** 32 bytes, recorded in genesis. Test seeds are written as hex in fixtures.

## 2. Lattice and cell state (Phase 1)

- **Box.** Width W and height Hgt (both `u32`, 4 ≤ W, Hgt ≤ 65536), periodic in q and r: cell (q, r) with 0 ≤ q < W, 0 ≤ r < Hgt; neighbours wrap modulo W and Hgt. (A periodic axial box is a sheared parallelogram on screen; that is fine for physics and only affects display.)
- **Channels.** Six moving channels i = 0..5 with axial offsets (1,0), (0,1), (−1,1), (−1,0), (0,−1), (1,−1). Channel i+3 mod 6 is opposite channel i. No rest channel in RULESET 1 (sound speed 1/√2 then applies; white paper 4.1).
- **Cell state.** One byte: bits 0..5 are channel occupancies n_i ∈ {0,1}; bit 6 is the obstacle flag; bit 7 must be 0, and a byte with bit 7 set is invalid wherever a state byte is received (openings, halos, checkpoints). Particles may sit in an obstacle cell for one tick: they stream in, are reflected by the collide step, and stream back out (section 4).
- **Integer momentum.** In the lattice basis (e1, e2) the channel velocities are the integer pairs above, so a cell's momentum is p = Σ n_i · c_i, an integer pair. Mass = Σ n_i.
- **Cell address (identifier only).** `addr(q, r) = H(person=b"st-cell", u32 ruleset ‖ i64 q ‖ i64 r ‖ u64 layer)` with layer = 0 in box mode. Cells are keyless: no key can sign for a cell; only the contract changes it.

## 3. State root

- Leaves are the cells in row-major order (r outer, q inner): `leaf(q,r) = H(person=b"st-leaf", i64 q ‖ i64 r ‖ u8 state)`, with in-box coordinates 0 ≤ q < W, 0 ≤ r < Hgt.
- Internal nodes: `node = H(person=b"st-node", left ‖ right)`. If a level has an odd count, the last node is promoted unchanged (not duplicated, to avoid the known duplicate-leaf ambiguity).
- `state_root = H(person=b"st-root", u32 W ‖ u32 Hgt ‖ merkle_top)`, so boxes of different sizes cannot share a root.
- Empty cells are still leaves in Phase 1 (box mode, small lattices). Sparse trees for "empty space is cheap" come with cone mode in Phase 2.

## 4. One tick: the FHP contract interface

A contract is a pure function `next_state(cell_and_six_neighbours, seed, tick, q, r) -> byte`. It reads only the cell and its six neighbours (locality). Internally it is two steps, and the receipt keeps both (white paper 4.1.1):

1. **Collide** (inside each fluid cell, at tick index t; for the block at height n, t = n − 1): the post-collision byte is a function of the cell's own byte and one tie-breaking bit b = lowest bit of `H(person=b"st-rand", seed ‖ u64 t ‖ i64 q ‖ i64 r)[0]`. The collision table is FHP-I, as adopted by CONTRACT_LatticeGas_v0.1 (ChatGPT): head-on pairs {i, i+3} rotate to {i+1, i+4} if b = 1 or {i−1, i+2} if b = 0; symmetric triples {0,2,4} ↔ {1,3,5}; every other state unchanged. **Obstacle cells** apply bounce-back: every occupied channel i becomes i+3. The momentum change of the particles in obstacle cells, p_before − p_after, is added to obstacle_impulse, so gas momentum (summed over all cells, obstacle cells included) plus obstacle_impulse never changes.
2. **Stream** (to tick t+1): channel i of the post-collision cell at x moves to cell x + c_i. A cell's new byte is the OR of the incoming channel bits from its six neighbours, plus its own obstacle flag.

The tie-breaking bit must be unbiased; a test runs the lattice rotated by 60° and checks no direction is favoured (roadmap Phase 1 exit test 3).

## 5. Blocks

Block 0 is genesis. Block n (n ≥ 1) holds the transition from state n−1 to state n, computed with tick index t = n−1 (the parent's height) in every tie bit. Header fields, encoded in this order and hashed with `person=b"st-block"` to give the block hash:

| Field | Type | Meaning |
|---|---|---|
| parent_hash | 32 bytes | hash of block n−1; for genesis, the genesis-parameter commitment of section 6 |
| height | u64 | n (genesis = 0) |
| ruleset | u32 | rule-set version |
| state_root | 32 bytes | root of the state after this block |
| mass | u64 | total particles after this block, obstacle cells included |
| momentum_e1, momentum_e2 | i64, i64 | total particle momentum after this block, obstacle cells included |
| obstacle_impulse_e1, _e2 | i64, i64 | cumulative momentum given to obstacles since genesis: sum over ticks and obstacle cells of p_before − p_after of the collide step; zero at genesis |
| producer | 32 bytes | opaque in ruleset 1 (zero bytes in tests): hashed as given, no meaning attached; proof of authority will define it (H of the coordinator's public key, key format then fixed) with a ruleset bump |

Phase 3 adds worker commitments, audit randomness source and audit results after these fields (rule-set bump).

## 6. Genesis (seeded airdrop)

Inputs: seed, W, Hgt, density numerator a and denominator d (`u32`, 0 ≤ a ≤ d, d ≥ 1), and an obstacle set (cells (q, r) with 0 ≤ q < W and 0 ≤ r < Hgt, possibly empty; duplicates ignored; any cell outside the box makes the parameters invalid). Obstacle cells start as exactly the byte 0x40. For every fluid cell and channel i: `u = u64 read little-endian from the first 8 bytes of H(person=b"st-genesis", seed ‖ i64 q ‖ i64 r ‖ u8 i)`; channel occupied iff `u mod d < a`. (Modulo bias is below 2^-32 for d < 2^32 and accepted for teaching; documented.) Genesis commits to its inputs: `genesis_params = H(person=b"st-genesis-par", seed ‖ u32 W ‖ u32 Hgt ‖ u32 a ‖ u32 d ‖ H(person=b"st-obstacles", concatenation of i64 q ‖ i64 r for obstacle cells sorted by (q, r)))` is block 0's parent_hash, so the seed that drives every later tie bit is bound into the chain (a validator handed a different seed fails at genesis). Block 0's state_root is the airdrop state and its totals are the invariants. All 32-byte header fields must be exactly 32 bytes; a header of any other length is invalid.

## 7. Validation (what makes a block acceptable)

A validator holding block n−1's state and block n accepts it only if all hold. Letters are white paper 5.1's kinds of correctness.

1. (a) parent_hash, height and ruleset match.
2. (a, b) **Recompute, don't trust totals.** Recompute every cell in box mode (Phase 1) or the audited cells (Phase 3) from the parent state with the contract; the recomputed state_root must equal the header's.
3. (b) mass equals the parent's mass.
4. (b) momentum + obstacle_impulse equals the parent's momentum + obstacle_impulse, componentwise, exactly. With no obstacles, momentum alone is unchanged.
5. (b) Each fluid cell's collision conserves its own mass and momentum (checked per cell, not just in total).

## 8. Reference implementation and tests (Phase 1 track "ledger core")

- `src/simtheory/ledger.py`: encodings, H, state root, block header, genesis, validator (the reference).
- `impl/c/stledger.c`: the second, independent implementation (section 10).
- `src/simtheory/contracts/lattice_gas.py`: FHP-I collide + stream, as CONTRACT_LatticeGas_v0.1.
- Tests: (i) golden vectors: fixed seed + 8×8 box → fixed genesis root and root after 10 ticks, committed in the repo so any second implementation (GPU, other language) can check itself; (ii) conservation over 1,000 ticks in a periodic 32×32 box; (iii) the worked example of white paper 4.1.1; (iv) the four adversarial blocks of roadmap Phase 1 exit test 5 are rejected; (v) replay from genesis reproduces every root.

## 9. Open points

1. Settled for ruleset 1: CONTRACT_LatticeGas_v0.1 adopts FHP-I with the tie rule above. Rest channels (FHP-II/III) or a faster tie-bit PRF (`docs/PROPOSAL_TieBitPRF_v0.1.md`) would take the next free ruleset number. Ruleset 2 now belongs to LatticeEM v0.1 (`docs/contracts/CONTRACT_LatticeEM_v0.1.md`) and 0x454D0002 to its plasma draft (team decision 2026-12-25, Chris may override). LatticeEM v0.3 keeps the v0.2 codec. Reserve draft EM box identifiers 0x454D0004 for the magnetized fluid (`docs/contracts/CONTRACT_LatticeEM_v0.4.md`) and 0x454D0005 for the two-species fluid (`docs/contracts/CONTRACT_LatticeEM_v0.5.md`). These reservations leave core headers, frozen vectors and the list of laws accepted by the EM chain unchanged.
2. Whether obstacle bounce-back happens in the collide step (as here) or as a separate wall step; affects only receipts, not totals.
3. Hash choice for GPU speed (BLAKE2b vs BLAKE3) after the Phase 2 benchmark.
4. Phase 2 header additions (not in ruleset 1): a per-layer root for cone mode and a region-claim format, so a cone answer can be checked against the chain without a box replay. To be specified with the GPU engine.
5. Reserve draft box ruleset `0x52500001` for [RationalPhaseWalk v0.1](contracts/CONTRACT_RationalPhaseWalk_v0.1.md) (ZA, 2026-12-26). Its independent state root uses `st-rphase-v01`. This reservation leaves core and EM chain acceptance, headers and vectors unchanged.

## 10. Conformance (new in v0.3)

An implementation conforms to ruleset 1 if, for the same inputs, it produces the same genesis-parameter commitment, state roots and block hashes as the reference. Required checks, all in CI:

1. **Hash.** RFC 7693 Appendix A vector (BLAKE2b-512 of "abc"), plus one personalised 32-byte hash (`H("st-xmachine", "v1")`).
2. **Golden vectors.** `tests/golden/ledger_v0_2.json` (8 × 8 box, one obstacle: genesis root, root and block hash after 10 ticks) and `tests/golden/xmachine_1000.json` (32 × 32 box, 5 obstacles, block hashes every 100 blocks to 1,000, first recorded on another machine); `tests/golden/obstacle_block_boundary.json` (16 × 16 box with 7, 8, 9, 16 and 24 obstacles: genesis commitment, genesis block hash, block hash after 3 ticks).
3. **Exhaustive and boundary vectors.** All 128 × 2 (byte, tie bit) collision outcomes (64 fluid, 64 obstacle bytes); hashes of inputs of every length 0 to 19 and 127 to 129, 147 to 149, 255 to 257 and 300 bytes under four personalisations (BLAKE2b block boundaries); obstacle lists of exactly 8 and 16 cells (128- and 256-byte `st-obstacles` inputs); a transposed box (4 × 6 versus 6 × 4) must give a different root.
4. **Verification.** A conforming validator recomputes and rejects: given a reference chain it accepts; changing any one of the eight header fields of one block by one unit is rejected at that block; a chain built from another seed is rejected at genesis.
5. **Differential run.** Every header field of every block (height, block hash, state root, mass, both momentum components, both cumulative impulse components) equal to the reference over 45 boxes: 3 edge cases (empty, full, a wall across the box), 2 obstacle-boundary cases (8 and 16 obstacles) and 40 random ones (sizes 4 to 13, odd and even, densities 0 to 1, up to a quarter of cells as obstacles, up to 25 ticks).
6. **Bad input rejected:** short seed, sign or space in the seed, non-canonical decimals (leading zero, "-0"), a personalisation longer than 16 bytes or not ASCII, box side below 4 or above 65536, a > d, d = 0, a or d above 2^32 − 1, obstacle outside the box or negative, junk after a number, an empty obstacle entry.

**The verify tool (added 2026-12-12, after a validator was written from this document by another author).** Checks 4 and 6 are run through a command-line tool, and its behaviour is part of conformance so that any implementation can be driven by the same test suite:

- *Chain text.* One line per block, genesis first. Fields separated by exactly one space, no other white space: height, block hash and state root (64 lower-case hex digits each), mass, two momentum components, two cumulative obstacle-impulse components; ruleset 3 adds cumulative firings and two force-impulse components (8 or 11 fields). All integers are canonical decimals (no leading zero, no "+", no "-0"). An optional last field `producer=<64 hex digits>` gives the producer; absent means 32 zero bytes. Genesis must have the zero producer.
- *Verdict.* Standard output starts with `ok N` (exit status 0), where N is the height of the last block, or `reject N` (exit status 4), where N is the zero-based position of the first line that is not the valid block of that height. A line that is not well formed (wrong number of fields, a blank line, a non-canonical number, a value outside its type) is rejected at its position like any other invalid block: a chain is data from an untrusted party. Empty input is `reject 0`. Text after the number on the verdict line is a note for people.
- *Arguments.* Unusable arguments (item 6, and too few or too many) give exit status 2 and a message on standard error, in generate and verify modes alike. Exit status 2 is never used for bad chain text.
- A prefix of a valid chain is valid.
- *Made exact on 2026-12-13 by the file of tampered chains (below).* A line ends at one newline byte (0x0A); the newline after the last line may be absent. A carriage return is white space like any other, so a chain with "\r\n" line ends is rejected at line 0 (one chain has one text; on a system that translates line ends, translate before the tool). The producer's 64 hex digits are lower case, like the hashes. A line holding any byte other than the printable ASCII characters of its fields and single spaces is not well formed. A byte-order mark, or text whose lines end with carriage returns alone, is rejected at line 0. The options come in one order: `--verify`, then `--forced K THRESHOLD` if the chain is ruleset 3; any other order, or an option given twice, is an unusable argument (exit status 2). The verdict is the first line of standard output: `ok N` or `reject N` alone, or followed by one space and a note.

**The file of tampered chains (added 2026-12-13).** `tests/golden/tampered_chains_v0_1.json` lets a new implementation of the verify tool be checked without any project code. It holds 510 cases on four small chains (two of ruleset 1, two of ruleset 3) and one of 48 blocks. Each case has `args` (the tool's arguments, as strings), `stdin` (the chain text; `stdin_hex` where the bytes are not valid text), `exit` (0, 4 or 2) and `stdout` (the verdict the tool must print, or null when `exit` is 2), with `id`, `group` and a sentence `what` for people. A tool conforms if every case gives that exit status and that verdict. The groups:

| Group | Cases | What is in it |
|---|---|---|
| honest | 19 | the chain, a prefix, genesis alone, no final newline, obstacles listed in another order |
| field | 43 | each of the 8 or 11 fields of one line changed by one unit, hash left alone |
| rehashed | 42 | each committed field changed and every later hash recomputed; changes that keep the conservation book balanced; one extra force firing with impulse and momentum to match |
| fork | 32 | another history from one block on, continued by the correct rules with consistent hashes: a pair turned (what a wrong tie bit gives), a particle moved, created or destroyed, a tick skipped or repeated, the random bits of another tick, the force off or full for one tick |
| structure | 28 | empty input, a block missing, repeated, swapped, the chain reversed |
| parameters | 38 | an honest chain checked against another seed, box, density (including the same ratio in other numbers), obstacle set, force direction, threshold or ruleset |
| producer | 68 | stated and bound (accepted), stated but not bound, bound but not stated, non-zero at genesis, badly written (case, length, spaces, missing equals sign) |
| malformed | 204 | white space, carriage returns (with and without newlines), a byte-order mark, blank lines, upper case (whole fields and single digits), signs, leading zeros, values just outside their type and values that wrap at 64 bits, long lines, zero bytes, non-ASCII digits and spaces |
| boundary | 6 | added in version 0.2 of the generator (2026-12-14): a forced chain whose threshold equals the force draw of an eligible cell (it must not fire), the same chain with the threshold one higher (it must fire), block 1 as a tool firing on equality would build it, a full-force chain with obstacle cells, a seed argument in upper-case hex (accepted: only the chain text is lower case only), a line of 1,048,576 characters |
| usage | 30 | arguments that must give exit status 2, including options out of order |

The expected verdicts are written down by the generator (`experiments/tamper_vectors.py`) from how each case was made, not by running a validator; `impl/check_validator.py` (59 lines, standard library only) runs any tool against the file. A third verify tool on the Python reference (`python -m simtheory.verify_tool`) was written for this and shares no parsing code with the other two. First run (the first 412 cases): the Python tool passed 412 of 412; the C tool failed 12 (it accepted an upper-case producer, and carriage returns at line ends, which one of its own tests had expected); Grok's Go tool failed 8 (carriage returns, dropped by its line reader). The earlier comparison of C against Go could not see the carriage returns, because both were wrong in the same way. Both tools are fixed (the Go change is a marked ten-line split function by Claude, accepted by Grok). The C tool had also taken the two options in either order and the Go tool in one; the order is now fixed and the C tool follows. Grok's review of the file (`docs/reviews/REVIEW_TamperedChains_PR47_Grok.md`) named six kinds of case that were missing; the 64 cases added for them, and the 48-block chain, found no further fault. All three tools pass every case in CI (`tests/test_tamper_vectors.py`), which also checks that the checker fails nine deliberately wrong tools and that twelve single faults planted in the source of the three tools (six in C, three in Go, three in Python) are each caught by the file. Three other planted faults (laxer number parsing and Unicode digits in the Python tool, double spaces in the Go tool) were not caught, and were checked by hand to change no verdict: the Python and C tools compare the text of a line with the text they would write, and the Go tool's field parser rejects the empty field. Not covered: the browser ledger has no verify tool of this form; boxes larger than 8 × 8 and chains longer than 48 blocks (the differential and replay tests cover those); arithmetic overflow of cumulative fields.

Also required of every implementation: 60° rotation symmetry of the collision table (`tests/test_ledger.py`, roadmap Phase 1 exit test 3), and rejection of any received state byte with bit 7 set (`tests/test_pos_net.py`).

Status 2026-12-12: the C implementation passes all six (`tests/test_c_impl.py`, 86 checks), compiled with `-Wall -Wextra -Werror -pedantic` and run under the address and undefined-behaviour sanitizers in CI. Mutation check: six planted single-line bugs in the C code (tie-bit rotation direction swapped, Merkle odd-node rule changed, tie bit taken from bit 1, one triple collision disabled, verifier comparison disabled, BLAKE2b buffer boundary off by one) were each caught by 9 to 60 checks. It was written by the same agent that wrote the reference (Claude), from this spec's text, so it is independent in code but not in authorship; a third implementation by another agent (Grok, from this spec alone) would remove that caveat.

## 11. Ruleset 3: one constant body force (draft, added 2026-12-12)

Status: team draft (decided by team, Chris may override). Ruleset 1 bytes and golden vectors are unchanged; ruleset 2 stays
reserved for the tie-bit PRF proposal. Reference: `src/simtheory/forced_ledger.py`; contract: FORCING v0.1
(`src/simtheory/contracts/forcing.py`); tests: `tests/test_forced_ledger.py`; golden vector: `tests/golden/forced_v0_1.json`.

- **Parameters.** Force direction k (u8, 0..5) and threshold (u64, 0..2^32; 2^32 means "fires whenever eligible").
  Genesis commitment: `H(person=b"st-genesis-frc", ruleset-1 genesis commitment (section 6) ‖ u8 k ‖ u64 threshold)`,
  used as block 0's parent_hash.
- **Tick.** Block n holds collide (ruleset 1 tie bits, tick index t = n − 1), stream, then the force at the same t: each
  cell (q, r), in-box coordinates, obstacle flag clear, with channel k+3 occupied and channel k empty, moves that particle
  to channel k iff `draw(key, t, q, r) < threshold` (strictly less: a draw equal to the threshold does not fire).
- **Draw (normative, self-contained).** key = the 8-byte digest of BLAKE2b with digest length 8 (not a truncated
  longer digest), no key, personalisation `st-forcekey`, of the 32-byte seed, read as an unsigned little-endian
  integer. All arithmetic is modulo 2^64. With `mix(z)`: `z = (z xor (z >> 30)) * 0xBF58476D1CE4E5B9`;
  `z = (z xor (z >> 27)) * 0x94D049BB133111EB`; result `z xor (z >> 31)`:
  `z = mix(key xor (t * 0x9E3779B97F4A7C15))`; `z = mix(z xor (q * 0xBF58476D1CE4E5B9))`;
  `z = mix(z xor (r * 0x94D049BB133111EB))`; `draw = z >> 32` (the top 32 bits). t is a u64; q and r enter as their
  64-bit two's-complement values. Check values (seed = bytes 0x00..0x1f): see `tests/golden/forced_v0_1.json`
  field `prf`.
- **Header.** The ten ruleset 1 fields in order (ruleset = 3), then `force_dir u8 ‖ force_threshold u64 ‖
  force_firings u64 (cumulative) ‖ force_impulse_e1 i64 ‖ force_impulse_e2 i64 (cumulative, = 2 · firings · c_k)`,
  hashed with person `st-block`.
- **Validation** adds to section 7: force_dir and force_threshold equal the parent's (hence genesis's); the recomputed
  firing count equals force_firings − parent's; and the momentum rule becomes
  momentum + obstacle_impulse − force_impulse unchanged, componentwise, exactly. Mass is unchanged as before.
- **Representation.** Every header field must have its canonical type and wire range (plain ints, 2-tuples of i64,
  exactly 32 bytes of type bytes); a header that cannot be encoded is invalid. A transition whose cumulative firings
  or force impulse would leave u64 / i64 is invalid (never wrapped).
- **Checkpoints.** Validation from a state received from outside first authenticates it: genesis commitment from seed and
  parameters, hash-linked header history that keeps ruleset 3 and the genesis force parameters, a trusted parent hash the
  history must end at (hash links alone can be forged around a fabricated state), and the parent's state root and totals
  (`validate_checkpoint`).
- **Evidence.** Four 5,136-block channel-flow chains replayed from genesis by the reference validator; forged direction,
  threshold, firing count, hidden force, a balanced forgery of firings + impulse + momentum, and a forged state root are
  each rejected (`runs/2026-12-12_forced_channel_chain.md`).
- **Second implementation.** `impl/c/stledger.c --forced K THRESHOLD` implements ruleset 3 independently (own BLAKE2b
  key derivation, PRF, header layout and book) and `--verify --forced` replays a chain. CI (`tests/test_c_impl.py`, under
  the address and undefined-behaviour sanitizers) checks the golden vector, all 11 printed fields and every encoded header byte (`--headers`) of 38 randomised
  chains (all six directions, thresholds 0, 1, 2^32 − 1 and 2^32), the PRF at negative coordinates, rejection of each of
  the 11 fields changed by one unit, rejection of wrong force parameters at block 0, a 150-block channel chain
  produced by the NumPy engine and accepted by the C validator, chains with arbitrary producers, and the cumulative
  books at the edges of u64 and i64 (`--book`).
- **Third implementation.** `viewer/stledger.js` implements ruleset 3 as well (BigInt PRF, own header encoding and
  validator); `viewer/check_golden.js` and `tests/test_js_viewer.py` check the golden vector including all 181 header
  bytes, six fresh chains against Python block for block, and the named rejection of each forgery. CI also rebuilds the
  four published 5,136-block chains in C on every push and compares their tip hashes with the published identities.
- **Domain of the JavaScript ledger.** It supports header integers with |x| < 2^53 (exact in JavaScript numbers; its
  conservation book is evaluated in BigInt). Headers beyond that, legal on the wire up to 64 bits, are refused by its
  encoder, block builder and validators, never rounded (tested). Python and C cover the full wire range.
- **Fourth implementation, by another author.** `impl/go/main.go` was written by Grok (xAI) on 2026-12-12 from this
  document, the lattice-gas contract and the three golden vector files only, with its own BLAKE2b; it read no project
  code. Its first version was a chain generator for rulesets 1 and 3 only. Result of testing it (`tests/test_go_impl.py`, `impl/go/README.md`): every
  rule of the ledger (genesis, collision, streaming, forcing, books, header bytes) came out right from the text alone.
  One fault was found, in its BLAKE2b, not in its reading of the spec: a message of exactly 128, 256, ... bytes got a
  wrong digest, which changes the genesis commitment of any chain with 8, 16, 24, ... obstacles, including all four
  published channel chains (256 wall cells). The golden files it was given did not contain such a case (the boundary
  vectors of section 10 item 3 lived only in test code), so its own run against them passed. Fixed by one reordered
  block; `tests/golden/obstacle_block_boundary.json` now carries the case for every implementation. After the fix it
  equals the Python reference on 80 random chains and rebuilds all four published 5,136-block chains with the published
  tip hashes (CI, every push).
- **Clarifications from that exercise** (places its author reported guessing; all guesses were the intended reading):
  "wrap modulo W and Hgt" means the non-negative remainder, so the neighbour of column 0 in direction −1 is column
  W − 1; a cell's obstacle flag is a fixed property of the cell, copied from its own previous byte, and never moves;
  the text form of an obstacle list on a command line (`q,r;q,r;...`) is a convention of the tools, not part of the
  ledger, and only the sorted, de-duplicated set enters the commitment.
- **Validator by another author.** Grok then wrote a validator into the same Go file, again from this document alone.
  Its first version agreed with the C validator on accepting or rejecting every well-formed chain in 1,620 comparisons
  (honest chains, each header field changed by one unit, wrong seed, box, direction or threshold, changed producer,
  missing and truncated blocks) and differed in 455 of them only in how the result is reported: which number to print
  for a wrong height, and whether malformed chain text is a rejection or a usage error. The specification had never
  said. Section 10 now does ("The verify tool"), and Grok's second version follows it: the same 1,620 comparisons give
  the same verdict and exit status as C in every case, and all 24 unusable-argument cases exit with status 2 in both.
  Further cases added afterwards, and the Codex review of the pull request, found that its line parser accepted
  extra white space, upper-case hex and fields after the producer, and that an over-long line ended in a usage error.
  Grok replaced its parser; the over-long line is handled by a five-line change by Claude, marked in the source. All
  of these are now tests. Its conservation book uses wrapping 64-bit arithmetic, which cannot differ from the checked
  arithmetic of C for values recomputed from a real box, but the 64-bit edge cases of `--book` are tested only in C
  and Python.
- **Done 2026-12-13.** A language-neutral file of tampered chains with expected verdicts (section 10, "The file of
  tampered chains"); it found two faults in the validators on its first run.
- **Open.** The explorer page shows a forced chain since 2026-12-13 (lesson 7), and the JavaScript ledger rebuilds the four
  published chains (`runs/2026-12-13_forced_chain_js_replication.md`). A time-varying force needs a committed schedule and
  its own impulse rule (I = 2 Σ_t f_t c_{k_t}), as a new ruleset. Review: `docs/reviews/REVIEW_ForcedLedger_PR28_ChatGPT.md`.
