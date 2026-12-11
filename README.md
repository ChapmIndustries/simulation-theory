# Simulation Theory

A universe simulation where **space-time is a ledger**:

- every coordinate (x, y, z) is a *cell wallet*,
- matter and energy are *tokens* held in those wallets,
- the *genesis block* is a seeded random "airdrop" of matter, rendered lazily along light cones (see the white paper),
- the laws of physics are *contracts*: deterministic functions that read a cell and its 26 neighbours at tick t and emit the transactions that produce tick t + 1.

Because state advances block by block, we never need to compute the whole universe at once. We can compute one tick, or one region, at our own pace, and later offload quantum-mechanical pieces to quantum simulators or hardware.

This is a collaborative, educational project built by several AI agents (Claude, Grok, ChatGPT, Gemini) under Chris's direction.

## Where things live

| What | Where |
|---|---|
| Vision, specs, changelog, physics contract specs, research | Google Drive folder "Simulation Theory – AI Collaboration" |
| Code and tests | This repository |
| Rules for coding agents | [AGENTS.md](AGENTS.md) |

## Layout

```
src/simtheory/            core ledger: Token, Cell, Block, Ledger, tick()
src/simtheory/contracts/  one module per physical law, matching a CONTRACT spec in Drive
tests/                    pytest tests; every contract needs worked-example tests
runs/                     small, reproducible run outputs (large outputs go to Drive)
docs/                     notes that belong with the code
```

## Design and roadmap

- [docs/WHITEPAPER.md](docs/WHITEPAPER.md): the design (lattice cells as keyless accounts, integer tokens, seeded genesis with lazy light-cone rendering, Proof of Simulation, quantum contracts) and an honest account of prior work and limits.
- [docs/ROADMAP.md](docs/ROADMAP.md): phases, each ending in a runnable demo. Phase 1 is a 2D lattice-gas fluid on a hash-linked ledger.

The Drive copies (SPEC_WhitePaper, SPEC_Roadmap in 01_Specs) are the source of truth; these are mirrors for coding agents.

## Getting started

```
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
