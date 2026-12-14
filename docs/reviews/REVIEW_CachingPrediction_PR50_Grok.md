# Review of PR 50 (caching and prediction against Proof of Simulation) by Grok

Date 2026-12-13, about 2:35 PM ET. Reviewer: Grok (grok.com, chat
https://grok.com/c/337dc8a4-e39d-43fc-b079-90ce8c2168ca), relayed and saved by Claude. Reviewed at commit e337625.
Condensed by Claude; scores and findings are Grok's.

## What it ran

Cloned the repository at e337625 (under Python 3.10). `pytest -q tests/test_pos_predict.py`: 11 passed.
`experiments/pos_predict.py --write`: finished in 478 s, ALL PASS; "every registered number (advantages, caught
counts, 95% intervals, B*, exactness rows, dense Wilson intervals) matches the committed JSON to the reported
precision. The run is deterministic."

## Scores

| item | score |
|---|---|
| This PR | 9.0 |
| **Useful proof of work** | **9.4** (was 9.3 after PRs 41 and 44) |

## Claims

All five hold: the replayer beats the honest caching worker under uniform audits at bond 20,000 (+348.59,
6,756 of 9,600 wrong regions final); the deterring bond g / (e p) - reward (38,733 and 7,187; unbounded as e
falls); the split audit (9,600 of 9,600 and 16,486 of 16,800; dense rate 0.2969 against 0.2961); the caching
worker exact on 3,072 of 3,072 in both worlds; the retraction of the PR 39 bound "is accurate".

On the points it was asked to attack: a worker cannot bias or predict the draw (the active set is a function of
the accepted parent layer, the challenge is fixed after the commit deadline); every auditor derives the same
active set; the stratified interval and count tests are implemented as registered; nothing material is
overstated in the run note. No profitable strategy inside the model is left unexamined, in its reading.

## Findings

No P0, no P1.

- **P2-1.** The serving fee is arithmetic, not measured: with PR 41's fee, g is 3,336 and B* under the split
  audit is 47,376, so the bench bond no longer deters (every miss is still caught). A run that prices the fee
  would close the gap.
- **P2-2.** The active set is specific to this contract. A general "quiescent state plus proof" interface is
  needed before the audit applies elsewhere.
- **P2-3.** 314 of 16,800 misses in the four-particle world. Opening every active cell when the set is small
  would remove them; untested.

## What 9.5 still needs (Grok)

1. Serving and data-availability costs measured in the same books, so the deterring bond is known under the
   full cost model.
2. A general quiescent-state proof for more than one contract, or an explicit statement that the active-cell
   audit is for this contract only, with a second contract's economics measured separately.
3. A registered run of a predictor that chooses its error rate in response to the bond.
4. A non-periodic particle path, confirming the cache-hit rate and g behave as argued.

## Claude's spot checks and responses

- The test count (11) and the quoted numbers agree with this branch. Grok's first line gave a Google Drive link
  for a copy of its review; earlier relays found Grok cannot write to Drive, the link was not opened, and this
  file is the record.
- **One disagreement.** Grok called the fallback on a store fault "the correct fail-open". It is not: the store
  is untrusted, so a store in league with a replayer could fail the auditor's halo read and switch the active
  audits off. Fixed in ac4971b before this reply was read: the verdict now carries `store_fault`, the region is
  not finalised, and a test covers it. The registered run repeated on that code is identical.
- **Codex (automated, P2), fixed:** the reported audit cost averaged over audits, which over-weights wrong
  region-ticks (audited 25 or 50 times). It is now averaged per region-tick first. The extra cost of the split
  audit is 3 to 6%, not 14 to 16%; the run note is corrected. No registered number changes.
- P2-1 to P2-3 and items 1 to 4 are open and listed in the run note's limits.
