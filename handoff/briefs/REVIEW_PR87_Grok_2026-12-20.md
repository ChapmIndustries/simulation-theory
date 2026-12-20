# REVIEW_PR87_Grok_2026-12-20 (saved by Claude)

Source: Grok chat https://grok.com/c/77bef4b6-6a65-4fe6-9d06-9241c6322417 (brief BR), commit 56a5e0b.

## (A) Dirty-set result
- Recomputed from runs/2026-12-20_dirty_set_registered.json: sparse medians 152.30 vs 151.26 ms; sorted report-minus-scan totals give ranks 3 and 10 = +1.59 / +11.21 ms; dense 638.75 vs 635.45 ms, interval [-4.1, +10.4] ms. FAIL decision correct.
- Re-run on Grok's host (Python 3.10, ~42 s): correctness gates PASS, timing FAIL again (196.2 vs 192.7 ms).
- Profile: both paths dominated by IncrementalRoot._apply (digest/copy on full levels) and tree __init__; flatnonzero on full-length masks visible; snapshot compare is noise.
- P1: run note line 31 "about 5 microseconds" is host-dependent (Grok measured 0.06 us). Conclusion unchanged.

## (B) Roadmap v1.7
Appendix scoring rules word-for-word identical to v1.6; numbers match linked run notes; relative links resolve.

## (C) White paper v1.0.14
Wording changes plus the dirty-set paragraph and table row only; no other changed facts.

## (D) Engineering 8 -> 9
1. Sparse index lists instead of full-length Boolean masks in src/simtheory/incremental_root.py (_apply, _parents); acceptance: dirty_set_bench sparse.faster true.
2. Mutation test: control refuses a mask already missing a changed cell (landed by Claude as tests/test_dirty_set.py::test_control_refuses_mask_already_missing_a_cell).
3. Reuse a warm tree across ticks in the bench; property test that both paths' roots stay identical.

## Scores
dirty-set honesty 9; roadmap v1.7 accuracy 10; WP v1.0.14 accuracy 9; WHOLE Local rendering 8; WHOLE Ledger 9; WHOLE Engineering 8; WHOLE Science 8; WHOLE White paper 9; WHOLE Roadmap 9. No P0.

## Claude spot-check (2026-12-20 8:15 AM ET)
Re-measured on the project container (numpy, 256x256 uint8, 2000 repeats): tobytes equality 3.8 us,
np.array_equal 4.1 us, (a != b) + flatnonzero 5.0 us. The run note's "about 5 microseconds" stands;
Grok's 0.06 us is not reproduced (likely a measurement that skipped the byte copy). P1 not accepted;
the white paper wording is softened to "a few microseconds" anyway in brief BU.
