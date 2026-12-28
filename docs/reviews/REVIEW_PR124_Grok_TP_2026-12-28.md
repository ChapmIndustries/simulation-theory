# TP | Grok review of PR 124 at dcdc5b8 | saved by Claude (condensed)

Chat: https://grok.com/c/d1a2e0e9-04f0-45ba-a5bc-b3f99516aa2e (relayed 2026-12-27 8 PM ET, collected 2026-12-28 12 AM ET).
Condensed by Claude from the chat; the full text with diffs and pytest output stays in the chat.

**Scores:** physics 9, exactness 8, engineering 9, tests 9, clarity 7, honesty 9. **WHOLE 8.5/10.** P0 none.

## Findings
1. **Replica runner** (experiments/replica_runner.py): framing, header, delta and atomic-commit checks are sound; a replica never advances on a bad block. 8 behavioural mutants, all KILLED with pasted diffs and failing pytest output: no size bound in `receive`, short reads accepted in `read_exact`, no header magic/length check, advance on delta mismatch, skip `ledger.validate`, lax zlib eof/unused check, ignore claimed delta size, skip height/parent checks. None killed only by a source pin.
2. **P1, contract erratum:** the erratum defines wire `total = field + D*k + support`, but the IC clean-room reference (impl/radiate_ledger_ref.py, now retired, see docs/ARCHIVE.md) still says "Total excludes the support account", so a third implementer reading both sees two conventions. **Addressed 2026-12-28 by Claude:** the contract now says the IC reference predates the erratum and is kept as history, and JB's second clean-room reference (`impl/radiate_ledger_ref2.py`) follows the erratum and matches every root.
3. XB-9b helper move: wrappers only, no behaviour change.
4. `test_reserved_fields_and_component_bound` kills the earlier TN survivors (reserved header fields; 4096-byte coefficient bound).
5. XB-9d: INVALID is the correct registered outcome (control kept ~30.3% of band energy vs 10% allowed; guard reached).
