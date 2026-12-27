# DE | XB-4 shared helpers, prospective regression checks

2026-12-26. Base d8746ace1a3065a5291d0021350246760a7f8993.
Record the SHA-256 of this UTF-8 LF file locally before execution.
This is a software equivalence prediction using published results.
It makes no new physics prediction and changes no original gate.

## Predictions

For each row let S be all stdout bytes, including the final LF, and R
the captured transcript in the matching run note under runs/2026-12-26_
(walk_plasma3, walk_plasma4, walk_light5, walk_light6 or spectral_xb34).
Remove only the Markdown indentation or fences from R. Predict
S = R, length(S) = n, SHA-256(S) = h and process exit = rc.
Require the full conjunction for every row. No timing or numeric tolerance.

    row  rc     n  h
    XB3   0  2590  946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce
    XB4   0  1089  e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057
    XB5   0  2575  ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c
    XB6   0  5177  52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64
    BC    1  3560  c9e8521f1fffd5b2b6978f289ca47f1be79b6a87b1f85f3a31b16ae445318878

BC must finish with integrity and P1 passing, same_edge = 33/39,
modal = reflected = 39/39, P2 and BC_strict failing. An exception or
a different nonzero exit fails the regression. Compare both changed
runners with the unmodified checkout as well. From the repository root
set PYTHONPATH=src and use python experiments/<stem>.py for the four XB
rows and python -m experiments.spectral_xb34 for BC. Check BC by direct
script invocation too. Limit BLAS and OpenMP to one thread each.

## Source and verification gates

Keep the exact integer pulse (w[r], -w[r-1]), the two-pole reference
and the 16th-order binomial timing filter. For fixed m, c = COS_K[m]/2^50
and a = 355*9*(1+c)/(904*128), the reference obeys
f[n] = 2*c*(f[n-1]+f[n-3]) - (2*c*c+a)*f[n-2] - f[n-4] + 2*(1-c)^2.
Keep the original seeds, floor after spatial scaling and exact crossing
fractions. Require identical definitions for launch, pattern, reference
and timing, shared by the two runners via simtheory.walk_plasma_xb4.
Neither runner may import its sibling. Keep the XB-4 registration check
and existing test and fixture entry points. Change no contract, prior
registration or recorded transcript.

Before running BB, record the old and new runner pins and the new helper
pin in runs/2026-12-26_bb_pin_addendum.md. Verify every retained pin,
the two source files and the addendum. Require rejection on one-byte
drift of each pinned file. BB reports its pins, so compare every byte
from first_seed= through the last LF with the original BB transcript.
Require exit 0, 1,789 such bytes with SHA-256
90ca7075b13d55c99b254950fa3ebcad0c5932099c9e0ef55877c92afa65d755,
297 histories, 3,528 transitions, 3,825 slices and zero differences.

Require ruff check src tests experiments, mypy src and focused pytest
checks on XB-3/4, spectral fits and signs, walk waves and BB, rational
phase, walk light and helper sharing to succeed. Check the lesson 12
fixture with --check. Report the tree-wide import inventory separately.
Any unmet gate fails DE. Preserve failures without changing the targets.
