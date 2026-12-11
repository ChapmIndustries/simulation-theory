# Simulation Theory

A universe simulation where **space-time is a ledger**:

- every coordinate (x, y, z) is a *cell wallet*,
- matter and energy are *tokens* held in those wallets,
- the Big Bang is the *genesis block*: all tokens in the wallet at (0, 0, 0) at t = 0,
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

## Roadmap

1. **Phase 1:** plain Python ledger (hash-linked blocks, conservation checks, free motion).
2. **Phase 2:** gravity and electromagnetism contracts; visualise runs.
3. **Phase 3:** port contracts to Solidity on a local test chain (Hardhat or Anvil). No mainnet.
4. **Phase 4:** quantum interactions prototyped on simulators (e.g. Qiskit or Cirq).

## Getting started

```
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
