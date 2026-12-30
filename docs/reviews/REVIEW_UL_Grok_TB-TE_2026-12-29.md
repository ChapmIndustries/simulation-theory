# UL | Grok review of the TB-TE collection (f3c79cc)

Saved by Claude from https://grok.com/c/cd9500df-3df2-437a-a1db-b97ca69ebd46 on 2026-12-29 (8 PM ET run). Summary; full text in the chat.

Grok could not build `_rm9` (no libgmp-dev in its sandbox), so native-gated tests were skipped and long RM runs were not executed.

| Part | correctness | exactness | engineering | tests | clarity | subtotal |
|---|---|---|---|---|---|---|
| A. TD consolidation | 9 | 9 | 9 | 8 | 9 | 9 |
| B. TB RM-12 + barrier | 8 | 8 | 8 | 7 | 9 | 8 |
| C. TC QuantumH2 v0.2 | 9 | 8 | 9 | 9 | 9 | 9 |

WHOLE 8.5. P0 none. P1: native extension not buildable in Grok's sandbox (environment, not a repo defect). P2: weak assertions on some constants.

Mutants (20 reported, single-file pytest lines). Killed: 14. Grok-labelled survivors (single test file only):

1. `bath_forecast.py` `range(cut)` -> `range(cut + 1)` (29 passed)
2. `bath_forecast.py` `-0.5 * fsum(...)` -> `-0.6 * fsum(...)` (29 passed)
3. `h2_curve.py` BOHR_A last digit (42 passed; 1e-12 relative, below the curve's precision; not a defect)
4. `h2_curve.py` EH_EV last digit (same)
5. `reactive_md/blocks.py` `N = 8` -> `9` (15 passed in test_reactive_md.py only)
6. `reactive_md/blocks.py` `BOUNDARY_RULESET` +1 (15 passed in test_reactive_md.py only)

Survivors 1, 2, 5, 6 are handed to ChatGPT (WA brief, 2026-12-29 8 PM run) to check against the full suite and kill with tests.
