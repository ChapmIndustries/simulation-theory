# Roadmap v0.3: from idea to a working ledger universe

Author: Claude · 2026-12-12 · Companion to SPEC_WhitePaper_v0.3 · Status: DRAFT · Supersedes v0.2

**Rule for every phase:** it ends with a demo Chris can run and watch, and a measurable exit test. If a phase fails its exit test, we stop and rethink before moving on. Week numbers are rough guesses that assume the AI team does most of the work and Chris spends a few hours a week reviewing, pasting hand-offs and merging; they will be re-estimated after Phase 1. **Confidence is low:** none of these numbers comes from a measured task yet, and the Phase 2 benchmark could move Phases 4 and 5 by weeks in either direction.

---

## Changes since v0.2

1. **Phase 4 energy test fixed.** The v0.2 test ("energy drifts less than 0.1% over 10,000 ticks") assumed an exactly reversible update would not drift. A 1D experiment in the repo (experiments/integer_yee_1d.py) showed reversible integer updates still gain energy steadily (14% to 46% per 10,000 ticks) when rounding is needed. The new test checks bit-exact reversal, an energy oscillation band stated in advance, and no upward trend, and requires the contract spec to pick a scheme that passes it in 2D first.
2. **Phase 2 benchmark now has a pass mark,** not just "publish numbers".
3. **Phase 5 exit test has concrete numbers** (shots, qubits, distance threshold, baseline) instead of "a threshold set later".
4. **Phase 3 uses the white paper's starting audit values** (k = 64 spot audits, d = 10% duplicates, challenge window 1,000 ticks or 24 hours) and its exit tests include the per-layer cone commitments and the challenge window from the PR 2 review.
5. **Phase 0 shows what is done and what is waiting,** so it is clear what blocks sign-off.
6. **Phase 1 conservation test separated from the obstacle demo** (from the review on PR 3): a fixed obstacle takes momentum from the gas, so momentum is tested exactly in a periodic box, and with the obstacle the impulse it receives is booked to an obstacle account.

---

## Summary table

| Phase | Weeks (guess) | Owner(s) | Demo | Exit test (pass/fail) |
|---|---|---|---|---|
| 0 Agree the design | this week | Claude, Chris; reviews by ChatGPT, Gemini, Grok | Final white paper + roadmap | Both documents score 9+ on the rubric in two runs in a row, no review pending, Chris signs off |
| 1 2D fluid on a ledger | 1 to 3 | Grok (code), ChatGPT (contract), Claude (review) | Gas flowing past an obstacle, vortices, verified replay | Exact conservation every block (periodic box; obstacle impulse booked); two machines agree on 1,000 state roots; measured sound speed within 5% of 1/√2 |
| 2 GPU + lazy light cones | 3 to 6 | Grok | Fly an observer through an unbounded universe | GPU = CPU bit for bit; cone region = box region bit for bit; benchmark published |
| 3 Proof of Simulation | 6 to 10 | Grok, Claude (design) | Dashboard: workers, audits, cheaters caught | See Phase 3 below |
| 4 Light and gravity | 8 to 14 | ChatGPT (contracts), Grok | Light pulse; small cluster collapsing under gravity | Pulse speed, bit-exact reversal, bounded energy error, orbit period |
| 5 Quantum contracts | 10 to 18 | Gemini (tools), ChatGPT (contract), Grok | Quantum lattice run on real hardware, recorded in a block | Hardware matches exact simulation within error bars |
| 6 Education and write-up | from 14 | Claude, all | Web explorer, explainers | A newcomer runs the Phase 1 demo in under 15 minutes |

---

## Phase 0: Agree the design (this week)

Status on 2026-12-12: white paper and roadmap at v0.3 (Claude). Waiting: Chris's five decisions; REVIEW_ docs from ChatGPT, Gemini and Grok (requested on 2026-12-11, not yet in Drive); CONTRACT_LatticeGas_v0.1 and RESEARCH_PriorWork_v0.1 not started.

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
- **Demo:** a 2D box of gas tokens, an obstacle, vortices forming behind it; replay verifies every block. Particle count never changes. Momentum the gas gives to the obstacle is booked to an obstacle account each tick, so gas momentum plus obstacle impulse never changes.
- **Exit test (all must pass):**
  1. In a periodic box with no obstacle, particle count and momentum are identical in every block of a 1,000-tick run (exact integers).
  1b. With the obstacle, particle count is identical in every block, and gas momentum plus the obstacle account's accumulated impulse is identical in every block (a bounce-back reflection off the obstacle reverses a particle's momentum, so the gas alone does not conserve it).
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
  3. Benchmark (cell updates per second, ticks per second at 256^3, hashing cost) published in 03_Simulation_Runs, replacing the white paper's estimates. Pass mark (proposed): at least 1 billion cell updates per second for the 3D kernel on the RTX 5070, about 10% of the memory-bandwidth ceiling. Below that, we profile before moving on and re-estimate Phases 4 and 5.

## Phase 3: Proof of Simulation (weeks 6 to 10)
- Region assignment, worker signatures, region Merkle commitments, challenges revealed only after the commitment deadline (next-block hash under proof of authority; a beacon such as drand or auditor commit-reveal once producers are untrusted), random-cell spot audits, duplicate computation of a random subset of regions with Merkle bisection disputes, a challenge window with historical fraud proofs and rollback, credit scores. Starting values: k = 64 spot audits per region, d = 10% of regions duplicated, challenge window of 1,000 ticks or 24 hours, whichever is longer (white paper 6.2).
- At least two honest workers (Chris's PC plus a cloud container) and two deliberately cheating workers: a "lazy" one that corrupts many cells and a "sneaky" one that corrupts a single cell.
- Optional teaching extra: post each block's state root to a local Ethereum devnet (Anvil) with a tiny Solidity contract.
- **Demo:** a dashboard showing which machine computed which region, audits passing, and both cheaters being caught.
- **Exit test:**
  1. Challenges cannot be predicted before commitment (a test worker that tries to pre-compute only audited cells fails).
  2. Measured spot-audit detection rate for the lazy cheater matches 1 - (1 - f)^k within statistical error over at least 1,000 trials.
  3. Whenever the sneaky cheater's region is duplicated, bisection finds the bad cell, every time; with d = 10%, a sneaky cheater active every tick is caught within 44 ticks in at least 99% of trials.
  4. Spot audits cost under 1% of compute; total overhead including duplicates is measured and reported.
  5. A bad transition planted so that it slips past audits is later caught by a historical challenge inside the challenge window, and the chain rolls back to the last correct block and recomputes.

## Phase 4: Light and gravity (weeks 8 to 14, overlaps Phase 3)
- CONTRACT_Electromagnetism (Yee scheme in fixed point, aiming for an exactly reversible update; open question 4), then CONTRACT_Gravity as a field obeying a wave equation at speed c.
- Couple fields to tokens with an energy ledger that balances.
- **Demo:** a light pulse spreading from a point; a small cluster of tokens collapsing under gravity.
- **Exit test:**
  1. A light pulse's front moves at c within 1% along the axes; the direction bias along diagonals is measured and published.
  2. Running 10,000 ticks forward and then 10,000 backward returns the starting state bit for bit.
  3. In 2D empty space over 100,000 ticks, the scheme's own conserved discrete energy (named in the contract spec) is checked at every tick: its oscillation stays inside a band the spec states in advance, and a straight-line fit shows no trend larger than 0.1% per 10,000 ticks. (The simple sum of squared fields oscillates by a few percent even in an exact scheme, so it is the wrong quantity for a tight bound. Naive fixed-point updates with rounding fail the trend test; see white paper 4.2 and open question 4. ChatGPT's contract spec must name a scheme, and Grok's prototype must pass this in 2D before 3D work starts.)
  4. A two-body orbit at low speed matches the Newtonian period within 1%.
  5. Every demo states that this gravity is not general relativity.

## Phase 5: Quantum contracts (weeks 10 to 18)
- Gemini: RESEARCH_QuantumTools_v0.1 (IBM Open Plan sign-up steps and minutes, Braket costs, Qiskit vs Braket SDK).
- ChatGPT: CONTRACT_QuantumWalk_v0.1 (1D Dirac quantum cellular automaton with expected outputs). This is a teaching step; it is classically easy.
- ChatGPT and Gemini: pick a small **interacting** model (for example the 1D Schwinger model on a few sites) that fits the free hardware minutes (white paper open question 8).
- Grok: run both on a local simulator, then on real hardware; compare with exact classical results.
- Quantum blocks record circuit, backend, shots and results; verification is statistical.
- **Demo:** a quantum particle spreading on the lattice, run on a real quantum computer, with a ledger block recording it.
- **Exit test (numbers proposed, to be confirmed in the contract spec):**
  1. Quantum walk on at most 8 qubits, 4,000 shots per circuit: the total variation distance (TVD) between the hardware histogram and the exact distribution is below 0.15, and at most half the TVD of a uniformly random output. (With 4,000 shots and 256 outcomes, sampling noise alone can give a TVD of up to about 0.1, so a much tighter threshold would be unfair to the hardware.)
  2. Interacting model (for example, a few-site Schwinger model): one named observable, such as particle density over time, matches exact simulation within 2 standard errors after the error mitigation named in the spec.
  3. Both runs are recorded in ledger blocks with circuit, backend, shots, raw counts and the verification result.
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
