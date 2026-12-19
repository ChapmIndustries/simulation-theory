# Brief AQ (ChatGPT): roadmap v1.5 | 2026-12-19c

Goal: the roadmap is the project's lowest-scoring dimension (7.0). Gemini's newcomer read of
v1.4.4 gave clarity 7.5, honesty 9.5, would keep reading 7.0, convincing plan 7.5. Produce v1.5
that a first-time reader would score 9: short, current, with a dated plan whose every step has
an owner and a pass/fail exit test.

Inputs at COMMIT: docs/ROADMAP.md (v1.4.5), docs/ROADMAP_EVIDENCE.md,
handoff/briefs/REVIEW_Roadmap_v1.4.4_NewcomerRead_Gemini_2026-12-18_copy.md (its section 6 lists
the three changes that would most raise the lowest score; its fault-count mismatch 10/11/12
must be resolved from the evidence file), and this week's run notes:
runs/2026-12-18_*.md, runs/2026-12-19_*.md (ledger overhead, fast state root, incremental
state root, IBM read-only rehearsal).

Required changes:
1. "Where we are today, in one minute": at most 8 plain lines, one per phase, no internal names.
2. Phase 5: move the chain-by-chain history (Chain 2 to 6, QRG6-HW rounds) to
   ROADMAP_EVIDENCE.md; leave a 10-line plain summary: what is proven in simulation, what ran
   on IBM hardware, what is blocked and on what (a live two-identity retrieval on Chris's PC,
   then one registered hardware block).
3. "The plan for the next four weeks": replace with dated milestones from 2026-12-20 to
   2027-01-17, each with owner (Claude, ChatGPT, Grok, Gemini, Chris), the exact exit test, and
   what happens if it fails. Include: residual-stress cross-correlation pilot (App F Q2 of the
   white paper), tie-bit correlation map (Q4), explorer quiz, contract-reported dirty sets for
   the incremental root, live IBM read-only rehearsal, first registered hardware block, GPU and
   3D cone crossover. Use realistic dates; a six-hourly work loop does most of the work.
4. Add the new results to the exit-test table with their run notes.
5. Header v1.5 (2026-12-19), "Changes between versions" entry; keep "Words used on this page"
   and define every term at first use.

Deliverable: COMPLETE new files, each after a `FILE: path` line in its own fenced block with
SHA-256: docs/ROADMAP.md and the changed docs/ROADMAP_EVIDENCE.md (or a unified diff for the
evidence file if smaller, `FILE: handoff/patches/ROADMAP_EVIDENCE_v1.5.diff`).
Acceptance: python -m pytest -q tests/test_docs_match.py passes at COMMIT with your files;
every number matches its run note; nothing that failed is dropped from "What failed, in one
place". Do not save to Drive. Give self-scores (marked as such) for the four Gemini criteria.
