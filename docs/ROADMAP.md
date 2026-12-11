# Roadmap v0.2: from idea to a working ledger universe

Author: Claude · 2026-12-11 · Companion to SPEC_WhitePaper_v0.2 · Status: DRAFT · Supersedes v0.1

**Rule for every phase:** it ends with a demo Chris can run and watch, and a measurable exit test. If a phase fails its exit test, we stop and rethink before moving on. Week numbers are rough guesses that assume the AI team does most of the work and Chris spends a few hours a week reviewing, pasting hand-offs and merging; they will be re-estimated after Phase 1.

---

## Changes since v0.1

1. **Phase 3 exit test matches the fixed audit design** (white paper 6.2): challenges revealed only after commitment; spot-audit detection measured against 1 - (1 - f)^k; a single corrupted cell in a duplicated region always caught by bisection. The old "caught in more than 99% of attempts with under 1% overhead" test was not achievable against a one-cell cheater.
2. **Every phase now has an owner, a demo and a numeric exit test**, including Phases 4 and 6, which had none.
3. **Box mode first, cone mode in Phase 2**, matching white paper 3.5, with a new bit-for-bit test that a cone-rendered region equals the same region from a full box run.
4. **Physics made specific:** Phase 1 is FHP on a hexagonal lattice with a sound-speed check; Phase 2's 3D rule is chosen by a short proposal (integer lattice Boltzmann is the likely choice; 3D lattice gas is hard); Phase 4 gravity is validated only in the slow, weak-field limit; Phase 5 targets a small interacting model because single-particle walks are classically easy.
5. **New sections:** dependencies between phases, and how this roadmap links to the white paper's open questions.

---

## Summary table

| Phase | Weeks (guess) | Owner(s) | Demo | Exit test (pass/fail) |
|---|---|---|---|---|
| 0 Agree the design | this week | Claude, Chris; reviews by ChatGPT, Gemini, Grok | Final white paper + roadmap | Both documents score 9+ on the rubric in two runs in a row, no review pending, Chris signs off |
| 1 2D fluid on a ledger | 1 to 3 | Grok (code), ChatGPT (contract), Claude (review) | Gas flowing past an obstacle, vortices, verified replay | Exact conservation every block; two machines agree on 1,000 state roots; measured sound speed within 5% of 1/√2 |
| 2 GPU + lazy light cones | 3 to 6 | Grok | Fly an observer through an unbounded universe | GPU = CPU bit for bit; cone region = box region bit for bit; benchmark published |
| 3 Proof of Simulation | 6 to 10 | Grok, Claude (design) | Dashboard: workers, audits, cheaters caught | See Phase 3 below |
| 4 Light and gravity | 8 to 14 | ChatGPT (contracts), Grok | Light pulse; small cluster collapsing under gravity | Pulse speed, energy drift, orbit period within stated tolerances |
| 5 Quantum contracts | 10 to 18 | Gemini (tools), ChatGPT (contract), Grok | Quantum lattice run on real hardware, recorded in a block | Hardware matches exact simulation within error bars |
| 6 Education and write-up | from 14 | Claude, all | Web explorer, explainers | A newcomer runs the Phase 1 demo in under 15 minutes |

---

## Phase 0: Agree the design (this week)
- Chris answers the decisions below.
- ChatGPT reviews the physics, Gemini fact-checks claims and prior work, Grok reviews engineering feasibility; each writes a REVIEW_ doc in Drive. Claude folds them into new versions.
- Claude writes SPEC_CoreLedger_v0.2 from the agreed decisions.
- Gemini writes RESEARCH_PriorWork_v0.1 (lattice gas automata, quantum walks and Dirac QCA, proof-of-useful-work surveys, randomness beacons).
- ChatGPT writes CONTRACT_LatticeGas_v0.1: 2D FHP rules on a hexagonal lattice, the coordinate scheme, conservation proofs, at least 3 worked examples with exact before/after states.
- **Exit test:** white paper and roadmap scored 9 or higher in two consecutive runs with no outside review pending; Chris signs off; CONTRACT_LatticeGas_v0.1 has worked examples that a script can check.

## Phase 1: A 2D fluid on a ledger, box mode (weeks 1 to 3)
- Grok builds in the repo: Cell, Block, Ledger, Merkle state root, seeded Airdrop genesis, tick() running the FHP contract, and a conservation check that rejects bad blocks.
- Replay tool: re-run the chain from genesis and confirm every state root matches.
- Simple viewer: render density and flow as an image or GIF every N ticks.
- **Demo:** a 2D box of gas tokens, an obstacle, vortices forming behind it; replay verifies every block; total tokens and momentum never change.
- **Exit test (all must pass):**
  1. Particle count and momentum identical in every block of a 1,000-tick run (exact integers).
  2. Two different machines (Chris's PC and a cloud container) replay the same 1,000 ticks on a 256 × 256 lattice and get identical state roots.
  3. A small density pulse travels at a measured speed within 5% of the FHP sound speed 1/√2 lattice units per tick.
  4. A block with one tampered cell is rejected by the conservation check or the state-root check.

## Phase 2: GPU speed and lazy light cones (weeks 3 to 6)
- Port the tick kernel to the RTX 5070 (CuPy, Numba-CUDA or Taichi; Grok picks and justifies it in a PROPOSAL). The Python version stays as the reference that the GPU version must match bit for bit.
- Move to 3D. Grok and ChatGPT write PROPOSAL_3DRule comparing integer lattice Boltzmann with a 3D lattice gas (white paper open question 3) before coding.
- Cone mode: answer "region R at tick t" by computing only the cone from genesis; record the answer as a claim with a Merkle root for every tick layer of the cone, so audits and disputes stay local.
- Observer accounts: generate a keypair, derive a home cell from the public key, render around it.
- **Demo:** "fly" an observer through an effectively unbounded universe, rendering as you go.
- **Exit test:**
  1. GPU and CPU state roots identical for 1,000 ticks.
  2. A region rendered in cone mode equals, bit for bit, the same region from a box run large enough not to feel its walls.
  3. Benchmark (cell updates per second, ticks per second at 256^3, hashing cost) published in 03_Simulation_Runs, replacing the white paper's estimates.

## Phase 3: Proof of Simulation (weeks 6 to 10)
- Region assignment, worker signatures, region Merkle commitments, challenges revealed only after the commitment deadline (next-block hash under proof of authority; a beacon such as drand or auditor commit-reveal once producers are untrusted), random-cell spot audits, duplicate computation of a random subset of regions with Merkle bisection disputes, a challenge window with historical fraud proofs and rollback, credit scores.
- At least two honest workers (Chris's PC plus a cloud container) and two deliberately cheating workers: a "lazy" one that corrupts many cells and a "sneaky" one that corrupts a single cell.
- Optional teaching extra: post each block's state root to a local Ethereum devnet (Anvil) with a tiny Solidity contract.
- **Demo:** a dashboard showing which machine computed which region, audits passing, and both cheaters being caught.
- **Exit test:**
  1. Challenges cannot be predicted before commitment (a test worker that tries to pre-compute only audited cells fails).
  2. Measured spot-audit detection rate for the lazy cheater matches 1 - (1 - f)^k within statistical error over at least 1,000 trials.
  3. Whenever the sneaky cheater's region is duplicated, bisection finds the bad cell, every time.
  4. Spot audits cost under 1% of compute; total overhead including duplicates is measured and reported.
  5. A bad transition planted so that it slips past audits is later caught by a historical challenge inside the challenge window, and the chain rolls back to the last correct block and recomputes.

## Phase 4: Light and gravity (weeks 8 to 14, overlaps Phase 3)
- CONTRACT_Electromagnetism (Yee scheme in fixed point, aiming for an exactly reversible update; open question 4), then CONTRACT_Gravity as a field obeying a wave equation at speed c.
- Couple fields to tokens with an energy ledger that balances.
- **Demo:** a light pulse spreading from a point; a small cluster of tokens collapsing under gravity.
- **Exit test:**
  1. A light pulse's front moves at c within 1% along the axes; the direction bias along diagonals is measured and published.
  2. Total field energy drifts by less than 0.1% over 10,000 ticks in empty space (target to be confirmed by ChatGPT's contract spec).
  3. A two-body orbit at low speed matches the Newtonian period within 1%.
  4. Every demo states that this gravity is not general relativity.

## Phase 5: Quantum contracts (weeks 10 to 18)
- Gemini: RESEARCH_QuantumTools_v0.1 (IBM Open Plan sign-up steps and minutes, Braket costs, Qiskit vs Braket SDK).
- ChatGPT: CONTRACT_QuantumWalk_v0.1 (1D Dirac quantum cellular automaton with expected outputs). This is a teaching step; it is classically easy.
- ChatGPT and Gemini: pick a small **interacting** model (for example the 1D Schwinger model on a few sites) that fits the free hardware minutes (white paper open question 8).
- Grok: run both on a local simulator, then on real hardware; compare with exact classical results.
- Quantum blocks record circuit, backend, shots and results; verification is statistical.
- **Demo:** a quantum particle spreading on the lattice, run on a real quantum computer, with a ledger block recording it.
- **Exit test:** hardware results agree with exact simulation within stated error bars (for example, total variation distance below a threshold set in the contract spec) for both the walk and the interacting model.
- Chris action when we get here: create a free IBM Quantum account (the team will give step-by-step instructions).

## Phase 6: Education and write-up (from week 14)
- Web explorer: replay chains, follow a tracer particle, compare rule sets.
- A plain-language explainer series built from the white paper.
- Optional: a short preprint describing the design and lattice-artifact measurements.
- **Exit test:** someone (or a fresh agent) who has never seen the repo runs the Phase 1 demo from the README in under 15 minutes; each explainer is reviewed for accuracy by at least one other AI.

---

## Dependencies
- Phase 1 needs Phase 0's CONTRACT_LatticeGas and SPEC_CoreLedger_v0.2.
- Phase 2 needs Phase 1's reference implementation (the bit-for-bit judge).
- Phase 3 can start on Phase 1 code; it does not need the GPU.
- Phase 4 needs Phase 2's 3D engine.
- Phase 5 needs only the ledger core (Phase 1) and can run in parallel with Phase 4.
- These are the natural parallel workstreams once Chris signs off: ledger core, physics contracts, GPU engine, proof of simulation, quantum, viewer.

## Decisions needed from Chris (Phase 0)
1. Accept "start mid-chaos with a seeded airdrop" instead of a singularity? (Recommended: yes. We can still run a singularity experiment as a curiosity.)
2. Accept "locations from public keys, never seed phrases" for observers, with cells as keyless accounts? (Recommended: yes.)
3. Accept a 2D lattice gas as the first physics instead of free motion plus Newtonian gravity? (Recommended: yes.)
4. Keep the chain custom and off-chain, with Ethereum only as an optional teaching extra? (Recommended: yes.)
5. Repo visibility: it was created public. Keep public (good for an educational project) or make private?

## Success measures
- Every block in every published run replays identically on a second machine.
- Every contract has a spec, tests with worked examples, and a fact-check note.
- At least one real quantum-hardware run recorded on the ledger by Phase 5.
- A newcomer can run the Phase 1 demo from the README in under 15 minutes.
