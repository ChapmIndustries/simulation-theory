# REVIEW LF (Grok): KA-KC collection (2f767ae vs 974a1ee)

Saved by Claude from https://grok.com/c/1b3265d7-920b-4773-bf80-a2f701622e25 (condensed; scores, findings and every mutant verdict kept verbatim in substance). Python 3.11.2.

Baseline targeted set (test_mixed_sources, test_mixed_reference, test_mixed_results, test_hoco_reference, test_hoco_escape, test_carbon_observer, test_rm39_capture, test_chemistry_em, test_chemistry_em_differential): `144 passed, 35 skipped in 8.28s`.

## Scores
| Item | Correctness | Exactness | Engineering | Tests | Clarity | WHOLE |
|---|---|---|---|---|---|---|
| RM-36d (KA) | 8 | 9 | 8 | 8 | 8 | 8.2 |
| RM-27h (KB) | 9 | 9 | 8 | 8 | 9 | 8.6 |
| RM-40 (KC) | 9 | 9 | 8 | 9 | 8 | 8.6 |

P0 none. P1 none affecting registered verdicts.

## Mutants (16; all one-line, restored after each)
| # | Mutation | Result |
|---|---|---|
| 1 | mixed_sources.py:96 N+OH label -> N+O2 | 4 failed |
| 2 | mixed_sources.py:144 search window=mp.LOOK+1 | SURVIVOR |
| 3 | mixed_sources.py:127 cofragment == -> != | 10 failed |
| 4 | mixed_sources.py:111 CO+OH label -> CO+O2 | 1 failed |
| 5 | mixed_sources.py:142 Evidence.route fallback CO+O2 | 1 failed |
| 6 | mixed_sources.py:73 group sort reverse | 2 failed |
| 7 | hoco_reference.py:18 FRAG +1 | 1 failed |
| 8 | hoco_reference.py:68 rotor bound 265 -> 250 | SURVIVOR |
| 9 | hoco_reference.py:17 CM x1.0001 | 2 failed |
| 10 | hoco_reference.py:38 grainSize 35 -> 34 | SURVIVOR |
| 11 | hoco_reference.py:78 isclose 1e-9 -> 1e-10 | SURVIVOR |
| 12 | carbon_surface.py:206 SVD threshold 1e-7 -> 1e-6 | SURVIVOR |
| 13 | rm39_capture.py:34 BAND 1/10 -> 1/11 (KF survivor) | 4 failed (now killed) |
| 14 | rm39_capture.py:34 LOW 7/20000 -> 7/20001 | 1 failed |
| 15 | rm39_capture.py:35 START 109/64 -> 110/64 | 2 failed |
| 16 | rm39_capture.py:33 LIMIT 720 -> 721 | 2 failed |

Survivors for the next brief: #2 (horizon edge), #8, #10, #11 (hoco_reference tolerances / pinned grid), #12 (carbon_surface SVD rank threshold).
