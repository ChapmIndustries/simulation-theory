# Brief for ChatGPT: write ROADMAP v1.4 (one complete file)

Project: Simulation Theory, a verifiable physics simulator (lattice cells are ledger accounts, matter is integer tokens, each block is a time tick, physics laws are local contracts). Repo: https://github.com/ChapmIndustries/simulation-theory. All URLs below are pinned to one commit, written as COMMIT in this file; the message that sent you here gives the sha.

## Read first (all of each)
1. Current roadmap v1.3.1: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/docs/ROADMAP.md
2. Evidence table: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/docs/ROADMAP_EVIDENCE.md
3. A first-time reader's review of v1.3.1 (Gemini; score 8.5; contains a worked example, a "Why this matters" paragraph, an SVG picture, quiz questions): https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/handoff/raw/RAW_Roadmap_v1.3.1_NewcomerRead_Gemini_2026-12-15.md
4. A builder's review (Grok; score 8; search for "Chris-gated" and "What a 9 needs"): https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/handoff/raw/RAW_RoadmapBuilderReview_WhitePaperRefresh_Grok_2026-12-15.md
5. What happened to the quantum block on 15 December: https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/COMMIT/runs/2026-12-15_qblock_chain3_backdate.md
6. Status on 16 December (below).

## Status on 16 December 2026 (use these facts; add no others)
- Quantum chain 3 is merged. It closes abort-and-retry (a FAIL applies the same forced successor as a REVEAL). It has an open hole found by us: a commit that is backdated to a pulse that is already public can be ground: the wanted outcome goes from 0.2475 to 0.66 with 4 candidate digests, 0.99 with 16, 1.0 with 64.
- Chain 4 (signed witness receipts on every commit, a window of pulses the witness has seen, strictly increasing commit pulses, an arrival pulse and a reveal window, late reveal = FAIL) is being built by Grok. As of this file only its Ed25519 signature module has landed in the repo (pure Python, passes the three RFC 8032 section 7.1 vectors, agrees with the `cryptography` library on 60 random keys and messages). Grok reports for the rest: 98 tests pass, honest witness rejects 80 of 80 backdated commits, one colluding witness with a 1-of-1 rule restores the attack (share 0.99), a 2-of-3 rule rejects it. THOSE NUMBERS ARE GROK'S OWN REPORT AND HAVE NOT BEEN RERUN BY US: the roadmap must say "reported, not yet rerun".
- Your own review of the chain 4 design (15 December) found a further attack that chain 4 does not stop: get honest receipts for several different commits BEFORE the selecting pulse, then present only the favourable one (predicted 0.68 with 4, 0.90 with 8). This is analytical, not measured. The planned fix: a witness signs at most one commit per parent block, and two signed commits for one parent are proof of cheating.
- No quantum-block hardware time is spent until chain 4, that fix and contract v0.4 are reviewed. The Schwinger run (about 80 s of about 450 s free IBM time left) still waits for Chris's typed approval.
- Reader scores: roadmap 8.0 (lower of Grok 8, Gemini 8.5). White paper v1.0.7: Grok 8, first-time reader 6; a plain-language rewrite of its sections 1 to 4 is under way.
- Settlement court (the module that pays and fines workers): still outside the running system; eight rounds with one outside agent did not produce a complete runnable set of files; Claude will finish it from the round 5 files. Say so plainly under "What failed".

## Deliverable
ONE complete file, `docs/ROADMAP.md` version 1.4, dated 2026-12-16, ready to commit unchanged.
- Put the WHOLE file inside ONE fenced code block that opens and closes with four tildes (~~~~) so it can be copied with the block's own copy button. Do not put any triple-backtick or tilde fence inside it (indent any code by four spaces instead). Nothing of the file outside that block.
- Keep the structure and plain voice of v1.3.1 (a reader with no physics, quantum or blockchain background must follow every paragraph; explain each term where it first appears). Keep every number and every file path that v1.3.1 has unless the status above changes it. Do not invent results, dates, people or numbers. Where you are unsure, keep v1.3.1's wording.
- Changes required: (a) Phase 5 and "Where we are today" updated to the status above; (b) a "Chris-gated" flag on every row of the four-week plan that waits on Chris, as Grok asks; (c) a one-line-per-item exit-test status table (item, exit test, status: passed / failed / not run, evidence file); (d) fold in Gemini's worked example and "Why this matters" where they fit, shortened; no SVG; (e) "What failed, in one place" gains the backdating hole, the unrun chain 4 claims and the settlement-court rounds; (f) the "How good is this roadmap?" section states the scores above and what a 9 needs; (g) length within 25% of v1.3.1.
- After the block, outside it: a list "Changes since v1.3.1" (max 12 bullets) and a list of any sentence in v1.3.1 you believe is wrong or stale and did not know how to fix.

## Do not
Do not run code, do not create Google Drive files, do not write a summary instead of the file, do not shorten the file to an outline.

First line of your reply must be the exact title line of the current roadmap file (proof you read it).
Relayed by Claude for Chris. If you cannot open the URLs, say so in your first line.
