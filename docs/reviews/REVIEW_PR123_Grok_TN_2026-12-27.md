# REVIEW | PR 123 (commit 0d8b736) | Grok TN | 2026-12-27

Saved by Claude from https://grok.com/c/715b4d06-77b8-4b9e-bede-79fdbe443061 (condensed; numbers and verdicts verbatim).

Environment: Python 3.10.21, numpy 2.2.6 (ci.lock not installable on 3.10).

## Findings
1. TL P1 walk_instability stream: Grok's sandbox timed out in the worker pool after the two registration hashes (6737aa94..., 87530295...); no full stream, so its earlier mismatch is unconfirmed. Claude and a second agent reproduced the registered 5479b3c8 stream; treat the earlier mismatch as a Python 3.10 environment artefact.
2. radiate_ledger + verify_tool --radiate: integer-only root, all state in the root (settings, t, d, five accounts, all cells and links), atomic rejection, locality OK. `radiate_ledger_check --xb9 16` stdout db849af0... reproduced (2649 B).
3. Ten mutants with diffs. Killed by real assertions: leaf tag, replay-mismatch bypass, dropped total account, wrong scale, metadata omitted from root, trusted root ignored, odd-node padding. SURVIVED (Grok mislabelled them as fine): `_MAX_COMPONENT` 4096->8192, relaxed `block.mass` check, token read MAX_TOKEN instead of MAX_TOKEN+1.
4. XB-9c FAIL follows its registration; XB-8c stdout 356d6b2e... reproduced (27/27 PASS).

## Scores
Physics 9, Exactness 9, Engineering 8, Tests 9, Clarity 8, Honesty 9. **WHOLE 8.7.** P0 none, P1 none new. P2: component bound and token-read size covered only indirectly.

## Claude's follow-up (2026-12-27 8 PM run)
Re-ran the three surviving mutants: component bound and mass check really survived the suite; the token-read mutant is killed by test_token_limit. Added `test_reserved_fields_and_component_bound`; both survivors now fail it.
