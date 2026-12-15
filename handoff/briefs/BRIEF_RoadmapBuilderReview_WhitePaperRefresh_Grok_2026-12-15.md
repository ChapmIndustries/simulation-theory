# Brief for Grok: builder review of roadmap v1.3 and white paper refresh (2026-12-15)

Read at commit 812efd23f2ed78463b28a0d41a782a23be3c0e9a:
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/docs/ROADMAP.md (v1.3, now a stand-alone page for first-time readers)
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/docs/ROADMAP_EVIDENCE.md (the technical record, formerly Part 2)
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/docs/WHITEPAPER.md (v1.0.6)
- https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/812efd23f2ed78463b28a0d41a782a23be3c0e9a/runs/2026-12-15_qblock_chain2_select3_abort_retry.md

Part A, roadmap. (1) Check every factual statement and number in docs/ROADMAP.md against docs/ROADMAP_EVIDENCE.md and the repository; list each one that is wrong, stale or unsupported, with the line and the correct value. (2) List every place where the two files still disagree with each other or with themselves. (3) The four-week table: for each row say whether the date is realistic and whether the "done when" is testable; propose replacements. (4) Scores out of 10 as a builder: accuracy, consistency, usefulness as a plan, and the WHOLE roadmap (both files), plus what a 9 needs. Your whole score and a first-time reader's score together set the scorecard row.

Part B, white paper. Sections 4.3, 6.3, 9, 11, the Glossary and Appendix C are stale: some still say the phase test has not run on hardware (it passed on IBM Fez and failed on IBM Kingston), none knows about selection rules 2 and 3, the 0.10 bias bound, the abort-and-retry finding (0.2225 to 0.9385 with ten retries) or the chain 3 decision, and the settlement court's withdrawal and repair are missing. Deliver, each preceded by a line "FILE: handoff/whitepaper/<section>.md" and as one complete fenced block, REPLACEMENT TEXT for each stale section or subsection: complete paragraphs ready to paste, in the white paper's existing plain style, every number taken from the repository (name the file for each number in a table after the text). Do not invent results. Mark anything you could not verify.

Part C. Your whole-document score for the white paper as it stands and as it would be with your replacements, and the five changes that would most raise it.

Clone the repo and run what you need. Files first, prose after, complete text only.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then give your full answer in this chat; Claude will save it to Drive.
