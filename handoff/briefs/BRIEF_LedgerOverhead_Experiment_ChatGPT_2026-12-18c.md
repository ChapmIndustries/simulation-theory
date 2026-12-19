# Brief for ChatGPT: measure what the ledger costs (new experiment, registered before it runs)

Repo https://github.com/ChapmIndustries/simulation-theory at commit COMMIT. Read (raw = https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT):
- raw/docs/WHITEPAPER.md Appendix F question 5 (your own answer: the wall-clock cost of state-root commitments is not measured)
- raw/src/simtheory/ (the FHP lattice-gas engine, tie bits, state roots / Merkle commitments; find the functions by reading the package, cite file:line)
- raw/runs/2026-12-12_lazy_tiebits.md and raw/docs/PROPOSAL_TieBitPRF_v0.1.md (earlier timings: 0.33 ms collide+stream, 42.1 ms all-cell hashing, 3.3 ms lazy)
- raw/experiments/ (any existing benchmark script, to copy its style and CLI)

## Deliver, in ONE reply, each file as `FILE: <path>` then one fenced block with the COMPLETE file, then SHA-256s
1. `runs/2026-12-19_ledger_overhead_registration.md`: written BEFORE any result: question, conditions, sizes, repeats, the exact statistic (median of N repeats per condition, with min/max), and the predictions you register now, with your reasoning (e.g. "commitments add between X and Y % over physics+tie bits").
2. `experiments/ledger_overhead.py`: replays one 256x256 initial state (fixed seed) for 100 ticks under four conditions: (A) physics only with a fast non-ledger tie source, (B) physics with the ledger's lazy BLAKE2b tie bits, (C) B plus a state-root commitment every tick, (D) B plus a commitment every 16 ticks; 5 repeats each, interleaved order, warm-up excluded; checks that B, C, D end in bit-identical states and that the final state roots agree with the repo's own function; prints a table and writes JSON to runs/. CLI: --size, --ticks, --repeats, --quick (CI mode under 20 s).
3. `tests/test_ledger_overhead.py`: quick-mode run asserts the bit-identity checks and the JSON schema, not the timings.
4. Reply text: which repo functions you call (file:line), and anything in the engine that makes the comparison unfair.

Use only the repo's own functions for physics, tie bits and roots (no reimplementation of the ledger). Python 3.12, numpy, no new dependencies, mypy-clean. Claude will run it on a quiet machine and publish the result against your registered prediction.
Relayed by Claude for Chris. Paste everything in this chat (no Drive, no zip). If you cannot open the pinned GitHub files, say so in your first line.
