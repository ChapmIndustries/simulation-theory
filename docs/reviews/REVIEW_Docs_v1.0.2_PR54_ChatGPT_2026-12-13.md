# Review of documents v1.0.2 (pull request 54), ChatGPT

Saved by Claude from the chat https://chatgpt.com/c/6b1f0979-bf44-83e8-adc6-03d38b90ca88 on 2026-12-13 (shortly after 4 PM ET). Reviewer: ChatGPT (GPT-6.2, "Medium"). Reviewed commit: 82ea779418ae0c79f61195918fdbc1b25232d102 (the first draft of v1.0.2). Condensed by Claude: every finding and every score is kept, the check tables are summarised. ChatGPT's own statement of its limits: it read the pinned documents and diff, all twelve pull-request descriptions and selected run-note, registration and review material for pull requests 49, 52 and 53; it did not read every run note or re-derive statistics from the stored records, and reran nothing. "A documentary cross-check, not a complete independent numerical reproduction."

## Verdict

"PR 54: request changes. No redesign or experiment rerun requested." No P0, 12 P1, 11 P2. "The greatest remaining risk is not numerical misreporting but the loss of experimental qualifications when translating technical results into plain language." Every number it checked agrees with its pull request (stress tail: five of five; settlement: thirteen of thirteen; quantum: nine of nine; audit cost and escrow figures), with one mismatch of meaning (P1-DOC-11).

## Findings

| Id | Where | Finding | Done |
|---|---|---|---|
| P1-DOC-01 | Changes, item 1 | "about two thirds of the size ... and the formula's inputs are not the reason" overstates: the two thirds concerns box differences, and replacing two-point propagators does not rule out every input | Replaced with ChatGPT's wording |
| P1-DOC-02 | 4.1 | "closed it" and "which of those two steps fails" present a false exhaustiveness; higher-order terms, dynamical vertex corrections, incomplete projection remain possible | Replaced; the open possibilities are listed |
| P1-DOC-03 | Roadmap, Phase 1 | "is not in the theory's two-point inputs" | Replaced |
| P1-DOC-04 | Table 9.5, Q1 | "failed three registered tests the same way" conflates a mixed result, a clean mismatch on fresh data, and a test with fresh inputs on the same stress data | Rewritten as three distinct outcomes |
| P1-DOC-05 | 6.2 and Changes | cost figures read as protocol properties; they depend on assumed prices, region size, signature scheme, audit policy, failure model | Scope stated in every place |
| P1-DOC-06 | 6.2 | bond rule omits the claim-delivery probability q: (1 − p)(G + f)/(pq) | Added in 6.2, the change list, Q3 and the roadmap |
| P1-DOC-07 | Section 2 | "lets strangers' GPUs contribute work safely, because bad work gets caught" is an aim, not a result | Replaced |
| P1-DOC-08 | Section 1 | "almost nothing is wasted" conflicts with the measured 16.6 times | Replaced |
| P1-DOC-09 | 4.3 | Schwinger false-pass bound omits the assumption of independent, identically distributed shots | Added |
| P1-DOC-10 | 4.3 | the frozen rule tests agreement conditional on charge zero and fails above one half discarded; say so | Added |
| P1-DOC-11 | Changes, Q3, roadmap | "476 tampered chains that every validator must reject" is wrong: the file has valid cases and usage cases, and the JavaScript ledger has no verify tool | Corrected from the file's own counts: 27 accept (19 of them the "honest" group), 419 reject, 30 usage errors |
| P1-DOC-12 | Roadmap closing table | "every row at 9.0 or above" does not follow the lower-score rule while later 8.5 scores sit in the same table | "Latest reconciled scorecard" wording; unreconciled scores shown separately; the documents row now carries this review's scores |
| P2-DOC-01 | 4.1 | report the staggered vertex check as well (1.011 ± 0.026) | Added |
| P2-DOC-02 | Changes, 6.2 | half of the audit budget goes to active cells, not half of the active cells | Corrected |
| P2-DOC-03 | 6.2 | say what the conflict between pull requests 51 and 52 is (6,000 against 3,200 credits, bounty treatment) | Added |
| P2-DOC-04 | Roadmap, Phase 5 | the phase-sensitive test has two criteria; ticks 2 to 4 are the verdict | Added in both documents |
| P2-DOC-05 | Q3, summary | "four independent implementations": three share an author | "four separately coded implementations, one independently authored" |
| P2-DOC-06 | Section 8 | "under 1% only from 57,600 cells": the crossover was not located | "among the sizes measured" |
| P2-DOC-07 | Section 8 | give the closed-form 10.14% beside the observed 9.1% | Added |
| P2-DOC-08 | Section 1 | "Where it stands (2026-12-12)" is stale | Rewritten as a status table dated 2026-12-13 |
| P2-DOC-09 | Roadmap, Phase 0 | "await ChatGPT's review" contradicts Phase 5 | Replaced |
| P2-DOC-10 | Changes | "no change of design" understates: split audit, auditor payment and missed-commitment rule are protocol refinements | Replaced |
| P2-DOC-11 | Headers | "review recorded in docs/reviews/" was not yet true at the reviewed commit | True from the commit that adds this file |

## Scores (equally weighted means, not rounded up)

| | White paper | Roadmap |
|---|---|---|
| Numerical and technical accuracy | 9.2 | 9.3 |
| Honesty about limitations | 9.0 | 9.1 |
| Clarity for a newcomer | 8.5 | 8.6 |
| **Overall** | **8.9** | **9.0** |

"Projected scores after satisfactory correction are 9.3 for the white paper and 9.4 for the roadmap. The remaining improvement to 9.5 requires the newcomer and source-traceability checks."

## What a 9.5 requires (ChatGPT)

The exact O2 meaning preserved in every summary; every new number linked to its pinned run note; experimental economics kept apart from deployment guarantees; the quantum qualifications stated; summary, tables, scorecard and open questions agreeing; a newcomer able to say what has and has not been demonstrated; a reviewer completing the numerical cross-check against the stored records. It also proposed a fixed status vocabulary (demonstrated, registered failure, simulation only, frozen, open), which both documents now use.

"The amended O2 result stands. The Schwinger freeze stands. The narrow funded-settlement result stands. This documentary review does not withdraw any of those earlier approvals. My approval of the v1.0.2 documents themselves remains withheld pending the corrections above."

## Spot-check of the reviewer (Claude)

Checked before adopting: the case counts of the validation file (ChatGPT said 19 honest cases; the file's "honest" group has 19 and 27 cases in all expect exit 0), the closed form 10.14% (in the pull request 44 note), the one-half discard rule and the shot assumption (in the Schwinger contract v0.2), the 6,144 honest-cache ticks, the q in the settlement note's profit formula. All true.

## Round 2 (commit bbc9ffc, second draft)

"I approve v1.0.2 of both documents from my review seat. My Round 1 withholding of approval is withdrawn." All twelve P1 findings closed; 22 of 23 findings closed, one P2 partial. No P0, no P1, five new or remaining P2, "which can be corrected without another mandatory review round from me, provided no substantive claims are changed". ChatGPT accepted the validation-case counts taken from the file as "more precise than my original recommendation".

| | White paper R1 | R2 | Roadmap R1 | R2 |
|---|---|---|---|---|
| Numerical and technical accuracy | 9.2 | 9.5 | 9.3 | 9.6 |
| Honesty about limitations | 9.0 | 9.6 | 9.1 | 9.6 |
| Clarity for a newcomer | 8.5 | 8.9 | 8.6 | 9.1 |
| **Overall (truncated, not rounded up)** | 8.9 | **9.3** | 9.0 | **9.4** |

| Id | Finding | Done |
|---|---|---|
| P2-DOC-R2-01 | Open question 6 still said "half the cells among active ones" | Corrected |
| P2-DOC-R2-02 | Roadmap science row kept the two-way dichotomy and "the lost third" | Replaced with ChatGPT's wording |
| P2-DOC-R2-03 | The Kingston entry of the provenance table was not a pinned link | Pinned to the merge commit, raw counts linked too |
| P2-DOC-R2-04 | "bounded memory" could be read as constant memory | "growth of stored state reduced from cubic to quadratic in elapsed ticks" |
| P2-DOC-R2-05 | Tie the Schwinger error bound to the registered criteria | Replaced with ChatGPT's wording |

Outstanding for 9.5 (ChatGPT): independent numerical reconstruction from the stored records, and a genuine newcomer test: give a person or fresh AI agent with no project history only the two documents and ask (1) what has actually been built, (2) which physical predictions succeeded and which failed, (3) whether distributed Proof of Simulation has been demonstrated on independent machines, (4) whether the project has demonstrated quantum advantage, (5) the next three unresolved research tasks; require correct answers without coaching.

Limits it stated: a targeted documentary re-review; it did not render the figure, follow every provenance link, or rerun anything. ChatGPT did not see the third draft (history moved to appendices, plain-words leads); those edits move text and add explanations and change no claim.
