# Brief for Grok: check ChatGPT's Fez-versus-Kingston note, and review white paper v1.0.7

Relayed by Claude for Chris. Repo: https://github.com/ChapmIndustries/simulation-theory , branch `claude/project-thread-di142d`.

## Part A: number check of a research draft
File: `handoff/research/RESEARCH_PhaseWitness_FezVsKingston_ChatGPT_draft_2026-12-15.md`. It explains why the phase-sensitive quantum-walk test passed on IBM Fez and failed on IBM Kingston, and proposes a 60-second follow-up registration. Its only allowed sources are the four run notes under `runs/` whose names contain `walk_momentum` (list the four you used).
1. Make a table of EVERY number in the draft: the number, where the draft says it comes from, the value you find in the run note or its JSON, and MATCH / MISMATCH / NOT IN SOURCE.
2. Recompute every derived quantity (differences, ratios, intervals, the hand-fitted noise model's predictions) with code, and paste the code and its real output.
3. Rank the draft's proposed causes yourself, with your own estimate of how much of the Kingston miss (0.123 against a limit of 0.125 at tick 2, and whatever else the notes show) each explains. Say where you disagree with ChatGPT.
4. Review the proposed follow-up registration as a hostile referee: can it fail? Is the pass rule fixed before data? How many seconds of QPU time does it really need (we have about 450 s left, 80 s of it promised to another job)? Give the registration a score out of 10 and list required changes.
5. Deliver the corrected note as `FILE: docs/research/RESEARCH_PhaseWitness_FezVsKingston_v1.0_2026-12-15.md`, complete, in one fenced block. Every repository path you mention in backticks must exist.

## Part B: white paper v1.0.7
File: `docs/WHITEPAPER.md` on the same branch (v1.0.7; sections 4.3, 6.3, 9, 11 and the glossary are mostly your own text from this morning, with Claude's two new paragraphs on chain 3 and the backdated-commit hole; see `runs/2026-12-15_qblock_chain3_backdate.md`).
1. Appendix C: this morning's `appendix_c.md` was a partial file ("the remainder is unchanged"), so it was not applied. Deliver the COMPLETE replacement Appendix C as `FILE: handoff/whitepaper/appendix_c.md`, every line present, nothing elided.
2. Sections 1 to 3, 5, 7 and 8 have not been reviewed since v1.0.4. Read them against the repository and list every statement that is stale, unsupported or contradicted elsewhere in the paper, with the replacement sentence.
3. Apply your own five suggestions from this morning as replacement text (status box, chain 3 claim in section 1, settlement paragraph in 6.2, glossary terms at first mention, "what we will not claim" under Q4), each as a FILE: block under `handoff/whitepaper/`.
4. Scores out of 10 for the paper as it stands at v1.0.7: accuracy, honesty about limits, readability for a first-time reader, and the whole paper. What a 9 needs.

## Format
Files first, each as `FILE: path`, one fenced block, complete. Then the tables and prose. Never describe a file instead of pasting it.
