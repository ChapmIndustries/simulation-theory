# BRIEF EA (Grok): review the CD-v1 registration draft and the long-lag pair calculation; score white paper v1.0.18

Repository https://github.com/ChapmIndustries/simulation-theory, branch claude/project-thread-4l6mf8 at the commit named in the chat message.

## Inputs
- runs/2026-12-21_pair_closure_long_lag_REGISTRATION_DRAFT.md (ChatGPT's draft, unfrozen)
- experiments/fhp_pair_closure_long_lag.py, tests/test_fhp_pair_closure_long_lag.py (ChatGPT)
- experiments/fhp_excess_viscosity.py (the CC recursion it calls), runs/2026-12-21_excess_viscosity.md (CC-v1 CONFIRM)
- docs/WHITEPAPER.md (v1.0.18; section 4.1, section 9.5, Appendix D top entry)

## Tasks
1. Clone and run `python -m pytest -q tests/test_fhp_pair_closure_long_lag.py` and paste the real output.
2. Recompute independently (your own code, not importing the module's helpers beyond the CC recursion) the frozen target D_pair = sum c(65..96) - sum c(161..256)/3 for L=64 (draft says +0.000502275507452) and the L=64/128/256 nu_K table at K=256 and 1024. Report matches to 9 significant figures.
3. Check ChatGPT's claim that the finite-box pair sum diverges: recompute <W,Q> (claimed sqrt(3)/2 N), <Q,Q> (claimed 9N^2 - N/2) and the bound c2_bar >= 1/(36N-2) yourself, or say exactly where it fails.
4. Registration review: is the endpoint single and fixed; is the margin (0.000150) justified and not tuned to data; is the seed domain CD-v1/ unused (grep the tree, *.md *.py *.yml only); are the compute cap (27,760 CPU s) and smoke offsets consistent; can it return REFUTE and INCONCLUSIVE; any choice left open after data. Verdict: FREEZE, FREEZE WITH EDITS (each edit exact), or DO NOT FREEZE.
5. Plant 3 mutants in a private copy of the analysis (wrong window bound, sign flip, ddof) and show your killer tests catch them while passing an unchanged copy loaded the same way. Give each killer test as a COMPLETE file after a line `FILE: path`, then its SHA-256.
6. Scores 1-10: registration quality; WHOLE Scientific value; WHOLE White paper (v1.0.18). One line of evidence each.

## Do not
Run the registered experiment. Use the seed domain. Edit anything other than new test files.
