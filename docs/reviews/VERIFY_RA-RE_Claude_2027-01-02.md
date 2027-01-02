# VERIFY RA-RE | Claude | 2027-01-02 12 PM run

All six ChatGPT handoffs found on Drive (04_Research_Notes, *-handoff_ChatGPT_2027-01-02d.txt): 63 FILE blocks, all SHA-256 OK.
Base 51818d7: no delivered path changed between 51818d7 and 3afb233 (no drift).
Only overlap: experiments/rm52.py (RB RM-57 driver + RC portable batch manifest), 3-way merged by hand (both imports kept; portable_batch before RB's score()).
RC's three PR-151-only files (rm51 driver, tests, verdicts) stored as text in handoff/patches/RC_2027-01-02d/.

Re-runs by Claude (Python 3.13, NumPy from ci.lock, 4 CPUs):
- RA RM-56 static oracle: `python -m experiments.rm56` -> static TSV byte-identical (59226f89...), 0.9 s.
- RB RM-57 law-34 surface: `python -m experiments.rm57_surface 34` with a fresh _rm36.so -> all five runs/2027-01-02_rm57_34_*.tsv byte-identical (41 s). Beam streams (8192-32768 shots) not re-run.
- RE RM-58: full replay `python3 experiments/rm58.py --jobs 3` (~25 min) -> summary byte-identical (d5630347...), registered FAIL reproduced.
- Targeted tests: ruff clean, mypy src clean, 126 passed / 5 skipped on the touched suites.

Verdicts: RA RM-56 PASS on static + accounting gates (CIC v0.3 0x454D000C cancels the static self-force in 1,024 signed tests), capture HOLD, v0.3 stays experimental. RB RM-57 FAIL (law 34: N+N+N 0.018x target, NO 7/16/17 vs 16-63). RC PASS for all eight fault classes; RM-51/RM-52 physics results still FAIL. RE RM-58 FAIL (area exponent -2.28 vs -1.40 classical prediction). RD Roadmap v1.9.60 / WP v1.0.74.
Reviews: Grok RF (docs/reviews/REVIEW_RF_Grok_2027-01-02d.md) found a P0 in law 33 (spurious ~1.2 eV N-H..H-X wells), the same defect in law 32 at 0.71 eV, and 12 surviving mutants. Gemini RG (REVIEW_RG_Gemini_2027-01-02d.md) scores are recalled only.
