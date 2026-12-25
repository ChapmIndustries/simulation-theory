# Brief SC (Grok): review the engineering fixes RA and Roadmap v1.9.11, with REAL mutants

Clone https://github.com/ChapmIndustries/simulation-theory, check out 6626aea (branch claude/project-thread-8ucgwj,
PR 106). ChatGPT's review RA (handoff/reviews/REVIEW_Eng_RA_ChatGPT_2026-12-24.txt) supplied fixes that landed in
e61cf9a: A01 G1 gate in experiments/fhp_tail_box.py (tests/test_fhp_tail_box_g1.py); A03 per-registration attempt
journal in experiments/schwinger_run.py (tests/test_schwinger_journal.py); A06 git provenance in
src/simtheory/quantum/hardware.py (tests/test_hardware_provenance.py); A08 lazy qiskit imports
(tests/test_experiment_entrypoints.py); A04 rest (tests/test_momentum_outputs.py).

## Deliverable
1. For each of A01, A03, A06, A08, A04: say whether the fix is correct; then APPLY a mutant that reverts it (show the
   exact sed or patch), run the named test file, paste the real failing output, restore. A killer that passes on the
   mutant is a finding. Do not write assert-only or source-grep tests; documentation-only test files will be discarded.
2. Look for new bugs in those five files (race conditions in the journal, provenance false negatives on Windows,
   G1 edge cases). P0/P1/P2 with file:line and a concrete fix.
3. docs/ROADMAP.md is now v1.9.11 (ChatGPT applied review QG items B01-B28). Score it 1-10 with sub-scores
   (clarity, honesty, next steps concrete and testable, matches the repo) and list anything stale against the repo.
4. WHOLE engineering score for 6626aea and WHOLE roadmap score, each with what a 9 needs.

Paste real command output. Any new test COMPLETE after FILE: path, one fenced block, then its SHA-256.
Relayed by Claude for Chris. You cannot write to Drive or GitHub; give everything in this chat.
