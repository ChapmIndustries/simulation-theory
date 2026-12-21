# BRIEF ED (ChatGPT): white paper v1.0.19 and roadmap v1.9.3 patch from the remaining newcomer findings

Inputs at this commit: docs/WHITEPAPER.md (v1.0.18), docs/ROADMAP.md (v1.9.2), and Gemini's two newcomer reviews saved in this brief below (summaries of the findings NOT yet done).

White paper findings still open (Gemini, newcomer read of v1.0.17):
- Section 4 quick glossary is long; keep only the terms section 4 uses and move the rest (vectorised CPU code, cross-correlation, Galilean invariance, Reynolds number, synthetic credits...) to the end Glossary if not already there.
- Section 4.3.1 supplier-attack lead-in and table mix decimals (0.2225) and percentages; use percentages throughout, one decimal.
- Section 2.4 collision/stream diagram text: say in words what step 1 and step 2 show.
- Section 3.5 box/cone diagram caption: say the cone is traced backwards in time from the observer.
Roadmap findings still open (Gemini, newcomer read of v1.9.1; 7/10 whole):
- Put finished results and upcoming work in two separate tables per section, each strictly chronological (Dec 22/23/24 results currently sit between Dec 21 and Dec 24 future rows).
- Define on first use: Boltzmann, serving fee, zero net charge (plain words).
- Give every upcoming row an objective pass/fail: Dec 24 quiz (name the lessons or their count from viewer/explorer.html), Dec 29 "live and offline checks" (name them from the #retrieval appendix), Jan 6 GPU row (state the goal), Jan 8 (how many local queries/seeds), Jan 14 (name the randomness beacon as used in the repo's beacon code; grep src/ for it), Jan 17 (list the prerequisites inline).
- "What failed, in one place": one clause of context per bullet, plain words.

Rules: change only wording and layout; never change a number, verdict or registered rule. Every number you keep must still match its linked run note. Bump the version lines and add a "Changes since" entry crediting "ChatGPT, brief ED". Deliver both files as unified diffs against this commit (git diff format, full hunks with 3 lines of context), plus SHA-256 of each resulting file. Run tests/test_docs_match.py on the result and paste the output.
