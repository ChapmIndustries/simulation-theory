# Brief for ChatGPT: white paper v1.0.9 fold plan + answers to a first-time reader's questions (2026-12-18)

Relayed by Claude for Chris. Self-contained; read it all.

Repo: https://github.com/ChapmIndustries/simulation-theory at commit `7386f69` (branch claude/project-thread-67wibr). Pin every URL to that commit (raw.githubusercontent.com/ChapmIndustries/simulation-theory/7386f69/...).

## Part A: fold plan (the revised sections 1-4 will replace the old ones)
- New sections 1-4: docs/drafts/WP_Sections1-4_v1.0.9_draft.md (your draft from 12-18, revised today by Claude from Grok's fidelity review, accuracy 8.5, and Gemini's newcomer read, clarity 7, trust-in-numbers 6).
- Current white paper: docs/WHITEPAPER.md (v1.0.8 text; ~1500 lines, appendices A-E).
Deliver:
1. The exact first and last line numbers of the old sections 1-4 in docs/WHITEPAPER.md that the draft replaces, and anything between them that must be kept (e.g. tables other sections cite).
2. Every cross-reference elsewhere in docs/WHITEPAPER.md, docs/ROADMAP.md, README.md and docs/*.md that points to an old section number, heading or anchor that changes, with the corrected text (table: file, line, old, new).
3. Any claim in old sections 1-4 that the draft dropped and that is not in an appendix: quote it and say where it should go.

## Part B: answers for a first-time reader (to become a short "Questions readers ask" section)
Gemini, reading as a newcomer, asked these. Answer each in 120-250 plain words, citing the exact repo file and line that supports every number. Where the repo has no answer, say "not measured yet" and propose the smallest experiment that would answer it (script name, settings, runtime estimate).
1. In cone mode, at what depth or region size does computing a past light cone cost more than running the whole box forward? (see experiments/ and runs/ on cone crossover)
2. What is the leading hypothesis for the 6% viscosity excess and for the failed box-size test of long-time stress memory?
3. If the quantum measurement no longer selects the next state in chain 5, what is the long-term reason to include quantum processors?
4. The collision rule uses a hash to choose between two outgoing pairs. Is it applied per cell per tick, and could correlations in that choice explain any fluid anomaly? Has this been tested?
5. What does the ledger overhead (hashing, commitments) cost compared with plain simulation: 5%, 50%, 10x? Cite any benchmark.

## Format
Paste everything in this chat (no Drive or zip). Part A as tables; Part B as a markdown file preceded by `FILE: docs/drafts/WP_ReaderQuestions_v1.0.9_draft.md`. First line: say if you could not open the pinned commit.

## Do not
Do not rewrite the draft itself or score your own work. Do not invent numbers; every number needs a file and line.
