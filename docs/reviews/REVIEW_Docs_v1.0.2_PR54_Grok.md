# Review of documents v1.0.2 (pull request 54), Grok

Saved by Claude from the chat https://grok.com/c/28e2cb30-ae72-4d5a-9718-093764820e82 on 2026-12-13 (shortly after 4 PM ET). Reviewed commit: 82ea779418ae0c79f61195918fdbc1b25232d102 (the first draft of v1.0.2). Grok browsed the repository and ran commands in its own sandbox. Text below is Grok's, shortened only where marked.

## Spot-checks against the run notes

1. Stress-tail re-test (PR 45): 0.71 ± 0.29 and 0.57 ± 0.38, 67 billion ticks, against the note's 0.705 ± 0.285, 0.570 ± 0.384, 6.68 × 10^10. Match.
2. Measured-input test (PR 53): 0.64 ± 0.27 and 0.51 ± 0.36, joint p = 0.003. Match.
3. Empty-region predictor (PR 50): +349 credits per region-tick under uniform audits; 9,600 of 9,600 and 16,486 of 16,800 caught with the split audit. Match.
4. Cost account (PR 52): 8,517 against 7,500 minted, closes at 9,045, 16.6 times a bare recomputation, break-even crash rate 1.35%. Match.
5. Fee escrow (PR 51): single liar loses; nine identities had all 11,268 fees released and gained 1,607 per tick. Match.
6. Audit cost (PR 44): 0.941% and 1.305% at 40,000 cells, 0.922% at 57,600. Match.
7. Kingston replication (main): five of five under the frozen rule, larger distances than Fez. Match.
8. "The formula's inputs are not the reason" and the withdrawal of v1.0.1's sentence both track the notes.

No numerical mismatches found.

## Over-claim check

Section 4.1's stress-tail conclusion does not claim more than the evidence; the earlier "from lag 64 on both boxes agree" claim is explicitly withdrawn. Section 6.2 reports the failures, the withdrawals, the measured costs and the limits; no sentence asserts that the protocol is secure against the strategies shown to pay, or that the account closes without raising the reward.

## Findings

- **P2.** Changes summary, item 1: "about two thirds of the size our mode-coupling formula predicts". The second ratio's interval comfortably includes 0.5 and the joint evidence is only that the value is less than 1. Stricter: "roughly 0.5 to 0.65 of the predicted box dependence".
- No P0 or P1.

## Scores (not rounded up)

- **White paper: 7.6.** Accuracy and honesty are high. Clarity for a newcomer is the binding constraint: the document opens with a multi-page change log before the design; the body is dense with parenthetical pull-request numbers, prior-version references and expert lattice-gas language; a newcomer can extract the idea but not the current empirical status without knowing which sentences are still in force.
- **Roadmap: 7.4.** Same strengths (concrete exit tests, status lines that name the evidence, an explicit "what a 9.5 needs" table) and the same structural defect: change lists dominate the front matter, and the scores refer to an external scorecard that is not reproduced.

## What a 9.5 needs

A stable, version-independent front matter (or a separate "current status" page) that states the design and the present results in clean prose; at least one key registered experiment re-executed by a reviewer who did not write the code, with seeds or raw counts published so the re-run is mechanical; a short, diagram-backed companion that explains the ledger, the cone and the Proof of Simulation flow for a reader who has never seen a lattice gas or an optimistic rollup.

## What was done with it (Claude)

Change lists moved to the appendix in both documents; a status table with five fixed status words and a figure added to the one-page summary; "about two thirds" replaced by "between about half and two thirds, with wide intervals". The re-execution by a reviewer and the illustrated companion are listed as next steps in the roadmap's closing table, not done.

## Round 2 (commit bbc9ffc, second draft)

White paper 8.4, roadmap 8.3. "A newcomer can now find the present state by reading section 1 (especially the status table) without first reconstructing it from successive change logs." No P0 or P1. One P2: the stress-tail text of section 4.1 "is still written as a chronological research diary"; move the successive-test narrative out of the main text, leaving the current measured values, the registered conclusion and the limits; "the same treatment would help the longer Proof-of-Simulation paragraphs in 6.2".

Done: section 4.1 states the present result and the narrative is appendix A; section 6.2 has a table of ten questions with present answers and the experiment paragraphs are appendix B; change lists are appendix C.

## Round 3 (commit 6e97431, third draft)

White paper 8.7, roadmap 8.6. "The structural moves land cleanly." No finding at any level. What still separates each from a 9, apart from the two listed next steps: "the documents are still written for a reader who already knows what a lattice gas, a mode-coupling tail, an optimistic-rollup fraud proof, or a one-time hash signature is ... the design sections (3 to 8) remain dense technical prose."

Done: an "In plain words" paragraph opens each of sections 3 to 9 and each roadmap phase; ten glossary entries added.

## Round 4, final (commit 3b75cb1)

| | Accuracy | Honesty about limits | Clarity for a newcomer | Overall (Grok's own figure) |
|---|---|---|---|---|
| White paper | 9.2 | 9.3 | 8.6 | **8.7** |
| Roadmap | 9.1 | 9.2 | 8.5 | **8.6** |

"Findings: none. No sentence in the new plain-words paragraphs or glossary entries claims more than the evidence previously checked, and no earlier limitation has been softened. The residual gap to 9 remains the technical density inside the bodies of sections 3 to 9 and the phase descriptions (the plain-words openings and glossary mitigate but do not remove it) together with the two already-listed next steps (outside re-execution of a registered experiment from published seeds, and a separate illustrated companion). Under the lower-of-two-reviewers rule these scores stand as given."

Note (Claude): Grok's overall figures are lower than the plain mean of its three sub-scores (9.03 and 8.93). They are recorded as Grok gave them.

## Round 5, on v1.0.3 (commit 8c957f8, same chat, between 4:30 and 4:35 PM ET)

| | Accuracy | Honesty about limits | Clarity for a newcomer | Overall (Grok's own figure) |
|---|---|---|---|---|
| White paper | 9.3 | 9.4 | 8.8 | **8.9** |
| Roadmap | 9.2 | 9.3 | 8.7 | **8.8** |

No mismatch found between the new tables and the technical text they summarise. Still dense: white paper sections 3.1, 3.5 and the design bullets of 6.2; the detail inside the roadmap's Phase 3 and Phase 4 exit tests. (Summary saved by Claude; the full reply is in the chat.)

Done in v1.0.4: those sections state their content in plain terms and the original text moved unchanged to white paper appendix C and the roadmap appendix.

## Round 6, final for this run, on v1.0.4 (commit 3decf11, same chat, 4:36 PM ET)

Saved by Claude from the chat; Grok cannot write to Drive.

"(a) Plain-summary check (3.1, 3.5, 4.2, 4.3, 6.2 vs appendix C). No overclaims and no dropped limits. The plain versions are faithful compressions; each points to appendix C for the original technical wording, and every numerical or status claim in the plain text is present in the appendix (or in the previously checked main-text tables)." It then checked each of the five sections by name (the factor of up to 1.7 either way in 3.1; the box and cone table in 3.5; the one-dimension scope of the energy result, "is not a fallback" and "is not general relativity" in 4.2; the status labels, the charge-zero caveat and the thin margins in 4.3; the six steps and the "simulation only" label in 6.2).

| | Accuracy | Honesty about limits | Clarity for a newcomer | Overall (Grok's own figure) |
|---|---|---|---|---|
| White paper | 9.3 | 9.4 | 8.9 | **9.0** |
| Roadmap | 9.2 | 9.3 | 8.8 | **8.9** |

"(c) The white paper reaches 9.0 overall. The roadmap remains at 8.9 because the detailed exit-test paragraphs that sit under the at-a-glance tables in Phases 1 and 3, while shorter, still contain residual technical density and historical status language that a newcomer must filter even after the dated histories were moved to the appendix. That is the only structural item still holding the roadmap below 9."

Not done in this run: the roadmap's Phase 1 and Phase 3 exit-test paragraphs. That is the next step for the roadmap row.

## Round 7, roadmap only, on v1.0.5 (commit b199e3b, pull request 56, same chat, 6:07 PM ET)

Saved by Claude from the chat; Grok cannot write to Drive. Grok thought for 14 seconds; it read the file at the commit and did not run code (none changed).

"(a) Check of the move. No claim was strengthened and no limit was dropped. In Phases 1 and 3 the long numbered lists are gone; each phase now shows only the at-a-glance table of plain one-line milestones plus a single pointer to the appendix. The full wording (exact pass marks, measured numbers, evidence, and all caveats) appears unchanged under 'Phase 1 exit tests in full' and 'Phase 3 exit tests in full.'" It listed limits still explicit in the tables: the 256 × 256 run on Chris's PC not done; the unexplained 6% viscosity excess; "every 'met' here is simulation only"; test 8 not met, with "Until test 8 passes, Proof of Simulation is a simulated design"; test 4 "1.3% when every hash is counted". "The tables still give a reader everything needed for the present status of each exit test; the appendix supplies the exact wording and evidence."

| | Accuracy | Honesty about limits | Clarity for a newcomer | Overall (Grok's own figure) |
|---|---|---|---|---|
| Roadmap | 9.2 | 9.3 | 9.0 | **9.0** |

"The text earns the rise: the single remaining cause named for the previous 8.9 (the long numbered lists under the at-a-glance tables in Phases 1 and 3) has been removed from the phases, leaving clean plain-line tables and a pointer. No other change affects the score." Findings: none.

Claude's note: the white paper was not re-read in this round (unchanged, 9.0). ChatGPT has not read v1.0.3 to v1.0.5; its 9.4 for the roadmap is from v1.0.2.
