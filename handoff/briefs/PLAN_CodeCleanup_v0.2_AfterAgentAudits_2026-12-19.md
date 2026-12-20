---
title: "Code cleanup plan v0.2, after three independent audits"
subtitle: "simulation-theory · Claude (Opus 5.5) · 2026-12-19 · supersedes the plan section of AUDIT_Codebase_Redundancy_Claude_2026-12-19"
---

## Where this stands

Chris approved the cleanup on the condition that ChatGPT, Grok and Gemini each audited the code independently first and confirmed nothing they are working on depends on what would go. All three did, and **all three approve with conditions**. Nobody blocked the cleanup as a whole. Their conditions change the plan, mostly by keeping more than Claude proposed.

| Reviewer | Method | Audit score | Plan score |
|---|---|---|---|
| ChatGPT ([chat](https://chatgpt.com/c/6b26a173-e868-83e9-8294-885a41f9dc20)) | Rebuilt the pinned trees, removed the code in a scratch copy, regenerated the chain 5 and QRG6 golden files (byte for byte), reproduced the old registration result from the old code | 8.3 | 7.9 as proposed, 9.4 with its corrections |
| Grok ([chat](https://grok.com/c/deb22014-a70f-4dbc-b6ee-6f4f609c5a9c)) | Deleted the candidates in a scratch copy and searched for imports (none left); its test run failed on Python 3.10, so it ran no tests | 8 | 8 |
| Gemini (Drive: REVIEW_CodeCleanup_v0.1_Gemini_2026-12-19) | Checked its quiz and researched archiving practice (The Turing Way, FAIR4RS, Zenodo) | — | 8.5 |

**Claude re-checked the key claim.** In a copy of PR 83 with the old modules, 17 tests and 12 experiments removed, ruff and mypy pass and 565 quantum, beacon, QRG6, hardware, IBM and Go tests pass. The only failure is the documentation test: 65 links in the docs and run notes point at removed files.

## What the reviews changed

1. **Two published results were measured with the old registration code** (schedule grinding, steering v7; ChatGPT P1-01). They stay attributed to that code and stay reproducible from a git tag. They are not quietly re-pointed at the new registration layer.
2. **Not all steering experiments are old** (P1-02). `qblock_steering.py`, `qblock_steer_v5.py` and `qblock_steer_v6.py` run against the current chain 5, so they **stay**, together with `tests/test_qblock_steering.py` and `tests/test_qblock_steer_v6.py` (P1-03).
3. **`experiments/golden/nist_beacon_chain2_pulses_2066072_2066091.json` stays.** "chain2" there is a NIST beacon chain, not the old quantum chain, and four current files use it (P1-04).
4. **The documentation test would give false confidence** (P1-05). It does not check `archive/` paths, so rewriting links to an archive folder would pass without proving anything. Links to removed files will point to the tag instead, and the test is extended to check that each tagged file really exists at that tag.
5. **The hand-off copies are not all identical** (P1-06). The hardware runner copy already differs from the live file. So the whole `handoff/` folder is preserved by the tag and indexed; nothing in it is deleted selectively. Git, not Drive alone, is the archive, because Drive needs a sign-in.
6. **Moved code cannot run from an archive folder** (Gemini, ChatGPT). Reproduction is by checking out the tag (`git worktree add`), and the index says so. No dead copy of the code stays on main.
7. **Shared test helpers go in `tests/conftest.py`, but experiment scripts must not import the test folder.** Merging the three record engines, the three Go BLAKE2b copies and the two C kernels is **deferred** to separate proposals (ChatGPT B8).
8. **Stop the pile regrowing** (Gemini): add a rule to `AGENTS.md`: a new version replaces the old module in the same pull request; history lives in git tags and the archive index.

## Revised plan

Order (ChatGPT's merge order, which Claude accepts):

1. PR 83 merges (waiting on Chris).
2. ChatGPT's open white paper v1.0.12 and roadmap v1.5 edits land (they edit the files with most of the links).
3. Annotated tag `archive/pre-cleanup-2026-12-19` on that main; its full SHA is recorded.
4. **Cleanup PR 1, old quantum designs.** Remove 7 modules (1,955 lines), 17 tests, 12 experiments and 3 golden files. Rewrite the 65 to 70 doc links to tag permalinks; extend `tests/test_docs_match.py` to verify them; add `docs/ARCHIVE.md` (what each design was, why it failed, which run note reports it, how to reproduce it from the tag). No published number changes.
5. **Cleanup PR 2, hand-off folder.** Remove `handoff/` from main (kept whole at the tag); `docs/ARCHIVE.md` lists it; update the about 20 docs that cite it.
6. **Cleanup PR 3, shared helpers.** Move the FHP helpers from `experiments/fhp_sound_prereg.py` into the package without making NumPy a required install; extract PoS experiment helpers, then rename the five experiment scripts that clash with package modules; add an experiment-import smoke test grouped by optional dependency; add the `AGENTS.md` rule.

Optional later, Chris's call: a Zenodo snapshot with a DOI at a milestone release (Gemini's suggestion). It needs Chris to link Zenodo to GitHub.

## Merge checklist for cleanup PR 1 (from ChatGPT, adopted)

- PR 83, white paper v1.0.12 and roadmap v1.5 have landed; the tag exists and its SHA is recorded.
- A checkout of the tag regenerates the three old golden files and the old registration result.
- The NIST pulse file, the chain 5 golden, the QRG6 NIST golden and the v0.1 quantum golden stay; both Go verifiers pass.
- Historical claims still name the implementation that was measured.
- Full CI green: pytest (coverage 90% or more), mutation matrix, lint, types, Go, C, JavaScript, browser.
