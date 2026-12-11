# Roadmap v0.1: from idea to a working ledger universe

Author: Claude · 2026-12-11 · Companion to SPEC_WhitePaper_v0.1 · Status: DRAFT

**Rule for every phase:** it ends with a demo Chris can run and watch. If a phase fails its exit test, we stop and rethink before moving on. Time estimates assume the AI team does most of the work and Chris spends a few hours a week reviewing, pasting handoffs and merging.

---

## Phase 0: Agree the design (this week)
- Chris reads the white paper and answers the decision list (section 10).
- Claude writes SPEC_CoreLedger_v0.2 folding in the decisions.
- Gemini writes RESEARCH_PriorWork_v0.1 (now also: lattice gas automata, quantum walks / Dirac QCA, proof-of-useful-work surveys) and fact-checks the white paper.
- ChatGPT writes CONTRACT_LatticeGas_v0.1 (2D FHP rules, conservation proofs, 3+ worked examples).
- **Exit test:** v0.2 spec and the lattice gas contract spec agreed.

## Phase 1: A 2D fluid on a ledger (weeks 1 to 3)
- Grok builds in the repo: Cell, Block, Ledger, Merkle state root, seeded Airdrop genesis, tick() running the lattice gas contract, conservation check that rejects bad blocks.
- Replay tool: re-run the chain from genesis and confirm every state root matches.
- Simple viewer: render density and flow as an image or GIF per N ticks.
- **Demo:** a 2D box of gas tokens, a moving obstacle, vortices forming behind it; replay verifies every block; total tokens and momentum never change.
- **Exit test:** two different machines (Chris's PC and a cloud container) replay 1,000 ticks and get identical state roots.

## Phase 2: GPU speed and lazy light cones (weeks 3 to 6)
- Port the tick kernel to the RTX 5070 (CuPy, Numba-CUDA or Taichi; Grok picks and justifies in a PROPOSAL). The Python version stays as the reference that the GPU version must match bit for bit.
- Move to 3D lattice gas (or a lattice-Boltzmann-style integer variant if 3D gas is too noisy).
- Light-cone renderer: ask for "region R at tick t" and compute only the cone from genesis.
- Observer accounts: generate a keypair, derive a home cell from the public key, render around it.
- **Demo:** "fly" an observer through an effectively unbounded universe, rendering as you go.
- **Exit test:** GPU and CPU results identical; benchmark published in 03_Simulation_Runs.

## Phase 3: Proof of Simulation (weeks 6 to 10)
- Region assignment, worker signatures, region Merkle commitments, random-cell audits, credit scores.
- Run at least two workers (Chris's PC plus a cloud container), with one deliberately cheating worker that must be caught.
- Optional teaching extra: post each block's state root to a local Ethereum devnet (Anvil) with a tiny Solidity contract.
- **Demo:** a dashboard showing which machine computed which region, audits passing, and the cheater being caught.
- **Exit test:** the cheater is caught in more than 99% of attempts with audit overhead under 1%.

## Phase 4: Light and gravity (weeks 8 to 14, overlaps Phase 3)
- CONTRACT_Electromagnetism (Yee FDTD, fixed-point), then CONTRACT_Gravity as a field propagating at c.
- Couple fields to tokens with an energy ledger that balances.
- Validate: light pulses travel at c and do not lose energy; orbits match Newtonian results at low speed; measure lattice anisotropy.
- **Demo:** a light pulse spreading in a cube-shaped light cone; a small "galaxy" of tokens collapsing under gravity.

## Phase 5: Quantum contracts (weeks 10 to 18)
- Gemini: RESEARCH_QuantumTools_v0.1 (IBM Open Plan sign-up steps, Braket costs, Qiskit vs Braket SDK).
- ChatGPT: CONTRACT_QuantumWalk_v0.1 (1D Dirac quantum cellular automaton, with expected outputs).
- Grok: run it on a local simulator, then on real hardware within the free tier; compare with exact classical results.
- Stretch: a tiny lattice gauge model (1D Schwinger model) on hardware.
- Quantum blocks: record circuit, backend, shots and results; verify statistically.
- **Demo:** a quantum particle spreading on the lattice, run on a real quantum computer, with a ledger block recording it.
- **Exit test:** hardware results agree with exact simulation within stated error bars.
- Chris action when we get here: create a free IBM Quantum account (the team will give step-by-step instructions).

## Phase 6: Education and write-up (from week 14)
- Web explorer: replay chains, follow a tracer particle, compare rule sets.
- A plain-language explainer series built from the white paper.
- Optional: a short paper or preprint describing the design and lattice-artifact measurements.

---

## Decisions needed from Chris (Phase 0)
1. Accept "start mid-chaos with a seeded airdrop" instead of a singularity? (Recommended: yes. We can still run a singularity experiment as a curiosity.)
2. Accept "locations from public keys, never seed phrases" for observers, with cells as keyless accounts? (Recommended: yes.)
3. Accept lattice gas as the first physics instead of free motion plus Newtonian gravity? (Recommended: yes.)
4. Keep the chain custom and off-chain, with Ethereum only as an optional teaching extra? (Recommended: yes.)
5. Repo visibility: it was created public. Keep public (good for an educational project) or make private?

## Success measures
- Every block in every published run replays identically on a second machine.
- Every contract has a spec, tests with worked examples, and a fact-check note.
- At least one real quantum-hardware run recorded on the ledger by Phase 5.
- A newcomer can run the Phase 1 demo from the README in under 15 minutes.
