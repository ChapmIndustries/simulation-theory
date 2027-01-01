# REVIEW MF (Grok) of the LA/LC/LE collection, 2027-01-01

Saved by Claude from https://grok.com/c/d6382772-b380-4639-8d66-504f20a63a45 (grok.com chat; Grok cannot write Drive or GitHub). Base b6c2c1d vs 9fce655, Python 3.11.2, pytest 9.2.0.

Baseline targeted set (mixed_box, mixed_reference, mixed_sources, activated_oxidation_edge, chemistry_em_microdrift, rm42, rm39_capture, chemistry_em): 94 passed in 6.58s.

## Scores
- RM-36e (LA): correctness 6, exactness 9, engineering 8, tests 8, clarity 8, WHOLE 7.
- RM-42 (LC): 9, 9, 8, 9, 8, WHOLE 8.5.
- RM-43 (LE text patch): 5, 8, 7, 7, 8, WHOLE 6.

## Findings (no P0)
- P1 src/simtheory/mixed_reference.py:113: CO efficiency sum and air partners hard-coded to the 18 Å RM-36e initial census.
- P1 src/simtheory/mixed_reference.py:129: air = (8+24+16+8)*density frozen to initial spectators.
- P2 experiments/rm39_capture.py:1073: WIDTH=128 cap untested at the boundary (mutant 127 survived).
- P2 experiments/mixed_box.py:78: draw range(8) / holdout draw < 4 ad hoc.
- P2 src/simtheory/mixed_reference.py:250: panel width min(32, ...) survivor at 16: integration tolerance not tightly asserted.

## Mutants (13 run, 2 SURVIVORS)
1 mixed_reference 1.5->1.6 *22: 3 failed. 2 branching 3.43->3.44e-10: 3 failed. 3 air +9: 3 failed. 4 mu>=10->11: 3 failed.
5 SURVIVOR mixed_reference width min(32)->min(16): 94 passed.
6 mixed_box range(8)->range(7): 1 failed. 7 draw<4 -> <5: 1 failed. 8 total 2*(k2+k3) -> 1*: 6 failed.
9 SURVIVOR rm39_capture WIDTH 128->127: 94 passed.
10 lam denominator +1: 1 failed. 11 delay +1: 1 failed. 12 loss +1: 1 failed. 13 current /7 -> /8: 1 failed.
