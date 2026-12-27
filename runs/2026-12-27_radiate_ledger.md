# Radiating walker on the reference ledger (HD) | 27 December 2026

**PASS.** The two-way radiating walker (rule 0x52500008) now runs as a
ledger ruleset ([contract](../docs/contracts/CONTRACT_RadiatingWalkLedger_v0.1.md),
[registration](2026-12-27_radiate_ledger_REGISTRATION.md),
`src/simtheory/radiate_ledger.py`). `ledger.validate` and `verify_tool`
dispatch on it like the earlier EM and coupled laws, so a third two-way
coupled law can be produced, replayed from genesis and verified by root.

Written by ChatGPT (handoff HD, base 4ea780e); re-run by Claude on
2026-12-27 4 PM ET in a fresh container (Python 3.13, `requirements/ci.lock`):

| Command | stdout SHA-256 (matches HD) | stderr |
|---|---|---|
| `python -u -m experiments.radiate_ledger_check --xb9 16` | db849af0d39fc484e2e59ed01cf3f53e56241f35b7eb3b99cecd466caa015e77 | empty |
| `python -u -m experiments.radiate_ledger_check --xb9 32` | 5d229092943eca2a2b5c424e29d3ad66c701041a9da5b9626c3f3f34f5244e51 | empty |

Each replays 32 ticks of the 96x96 XB-9 feedback case from genesis
(33 roots, first link mismatch caught at the registered tick) and matches
the archived exact energy accounts. Focused suites (radiate ledger,
oracle and all existing ledger tests, 294 tests) pass; ruff and mypy pass.

Cost (HD's host, 16x16 seam case, median of 5): bare tick 23.8 ms;
producing roots adds 57.9 ms (3.43x bare), verifying adds 57.3 ms (3.40x).
Not re-timed here.

Limits: one-way verification of a fixed configuration, no external
timestamp on the registration. The XB-9 damping verdict remains FAIL.
