# REVIEW TE | XB-7 walker in a magnetic field (PR 118) | Grok | saved by Claude 2026-12-27

Chat: https://grok.com/c/35a41a6f-d1ed-4c1e-b27b-837b4a7f209c (brief at 1ab2003).

- Reproduced at 2f6725f (CPython 3.12.14, NumPy 2.3.5): XB7.stdout 67eb6044, XB7B.stdout c571662d,
  XB7.mutants 4b28f0dc (27/27), XB7.widths 723b4782; stderr empty; 33/33 tests; registration hashes 609a54a2, 10d9d0fa, 7719ff2c.
- Hand checks: original coin H keeps x+y monotone within each pair (EN vs WS never exchange), so no closed orbit;
  no Gaussian-rational Cayley product is a primitive 8th/16th root of unity (Q(i) has only +-1, +-i). Both claims hold.
- Turning coin G: local, unitary (C^T C = 4I), exact, gauge-covariant; orbit period 19.7378 is spectral, not fitted.
- Registered FAIL and the frozen coefficient correction (XB-7C) judged honest and legitimate.
- Six extra hand mutants (pairing, G factor, axis swap, phase sign, coin skip, trace sign) reported killed; Grok pasted
  diffs and abbreviated pytest failure lines only (Claude note: weaker evidence than the 27 registered kills, which reproduce).
- Scores: physics 9, exactness 9, design 8, tests 9, clarity 8, **WHOLE 9**. P0 none, P1 none.
  P2: original coefficient prediction was wrong (acknowledged before spectra); finite-box orbit tests only.
