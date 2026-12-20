# Rules for AI agents working in this repo

Applies to every agent: Grok (Grok Build), Claude, ChatGPT, Gemini.

## Before you start
- Read the newest SPEC in the Drive folder "Simulation Theory – AI Collaboration" (01_Specs) and the top of 00_CHANGELOG.
- Physics behaviour comes from CONTRACT specs in Drive (02_Physics_Contracts). If a spec is unclear, ask in the changelog instead of guessing.

## How to change code
- Never commit straight to `main`. Work on a branch named `<agent>/<short-topic>` (e.g. `grok/genesis-block`) and open a pull request.
- Claude reviews pull requests; Chris merges.
- Add a line to 00_CHANGELOG in Drive with a link to your pull request.

## Code rules
- Python 3.11+, standard library first. Keep dependencies minimal and listed in `pyproject.toml`.
- Contracts are **pure and deterministic**: same input state, same output transactions. No randomness unless seeded and recorded in the block.
- Contracts may read only a cell and its 26 neighbours (locality).
- Every block must pass the conservation check (total mass-energy and momentum unchanged within a stated tolerance).
- Every contract ships with pytest tests that include the worked examples from its spec.
- One contract per module in `src/simtheory/contracts/`, named after its spec (e.g. `conservation.py` for CONTRACT_Conservation).

## Replace, don't pile up
- A new version of a module, test or script replaces the old one in the same pull request. Do not add `_v2`, `_v3` or `chainN` files beside the old ones.
- History lives in git, not in the live tree: retired files are listed in `docs/ARCHIVE.md` with the commit that still holds them, and docs link to that commit as `archived:`. Results measured with retired code stay attributed to it.
- Shared helpers belong in `src/simtheory/` or `tests/`, not in another experiment script.
- `handoff/` is the relay's record, not code: paste an agent's delivered code there as `.py.txt` (or `.go.txt`, ...), and land the checked version in the live tree.

## Never
- No real cryptocurrency, wallets with real funds, or mainnet deployments.
- No API keys, passwords or tokens in the repo.
- Don't rewrite another agent's merged work without a PROPOSAL in Drive.
