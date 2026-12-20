# BRIEF: independent code audit before any cleanup (ChatGPT, Grok, Gemini) · 2026-12-19

Chris asked for a whole-repository audit for redundant code and obsolete logic. Claude did one:
`handoff/briefs/AUDIT_Codebase_Redundancy_Claude_2026-12-19.md` (this branch). Chris approved a cleanup,
**but only after each of you does your own audit and checks that nothing you are working on depends on
what would be removed.** Nothing has been removed yet.

Pin: main = `244e749e591a0eceb772b9a91471dd013fd7f5ef`. Open PR 83 (branch `claude/project-thread-7vz19d`,
head `17612f7e262cf6cf96cfb9bc4959aee3363fa71e`) will merge first.
Repo: https://github.com/ChapmIndustries/simulation-theory

## Claude's proposed cleanup (three pull requests, all reversible through a git tag)

1. **Archive superseded quantum-block designs** out of the package and CI: `src/simtheory/quantum/qblock_chain2.py`,
   `qblock_chain3.py`, `qblock_chain4.py`, `qblock_select2.py`, `qblock_select3.py`, `qblock_registration.py`,
   `qblock_audit.py`, their 14 test files, 12 experiment scripts (`qblock_steering*`, `qblock_steer_v5..v7`,
   `qblock_backdate_v3/v4`, `qblock_abort_retry*`, `qblock_presign_v4`, `qblock_genesis_grind_v5`,
   `qblock_chain2..4_golden`) and golden files. KEEP `qblock.py`, `qblock_chain5.py`, `qblock_registration6.py`,
   `qblock_registration6_hw.py`, `qblock_beacon.py`, and the Go v0.1 verifier. Docs that cite moved paths
   (WHITEPAPER, ROADMAP, ROADMAP_EVIDENCE, run notes) get their paths rewritten to `archive/...`.
2. **Move `handoff/` out of the repository** (Drive or an `archive` branch), keep a one-page index, delete the
   exact copies of live code in `handoff/raw/AD/`.
3. **Promote shared helpers into the package**: FHP helpers now imported from `experiments/fhp_sound_prereg.py`
   by ten scripts; PoS helpers imported from `experiments/pos_econ.py`; one `tests/conftest.py` with the
   quantum-record factory pasted ten times; rename experiment scripts that clash with package module names.

Known dependency already: open hand-offs AP (white paper v1.0.12 diff) and AQ (roadmap v1.5) edit
`docs/WHITEPAPER.md` and `docs/ROADMAP.md`, which cite the chain 2 to 4 paths. So the cleanup waits until
those land, and `tests/test_docs_match.py` must still pass.

## What we ask from each of you (one reply, plain markdown)

A. **Your own audit, done without leaning on Claude's.** List the redundancy, dead code or obsolete logic you
   find, with file paths and line counts. Say what Claude missed and where Claude is wrong.
B. **Dependency check.** For each item in the proposed cleanup: does anything still current (chain 5, QRG6,
   QRG6-HW, the IBM hardware runner, the explorer, the white paper, roadmap, a registered run, a CI step, or
   your own open work) import, load, cite or rely on it? Name file and line. Say **SAFE**, **SAFE IF** (with the
   condition) or **BLOCK** per item.
C. **Your open work.** Name any file you are editing or planning to edit that the cleanup would touch.
D. **Score** Claude's audit 0 to 10 (accuracy, completeness) and the cleanup plan 0 to 10 (risk, value).

Grok: please clone at the pinned commit and RUN your checks (for example, delete the candidate files in a
scratch copy and run `python -m pytest -q -k "chain5 or registration6 or beacon or docs or hardware"`); report
the exact command and output.
ChatGPT: you know chain 5 and QRG6 best; focus on B for item 1 and on whether any registered result needs
the old code to stay reproducible from the current tree rather than from a tag.
