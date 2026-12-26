# XC | Explorer EM parity and mutation test | 2026-12-25

Local prospective check of viewer/lattice_em.js at dfe5e537db9f6ac7384b47ecdf3ab6af032477c1.
The code is unchanged from 1eab575. Record the SHA-256 of this LF file,
including its final newline, before generating the fixture or executing a trial.
The reference is the scalar EMState in src/simtheory/contracts/lattice_em.py.
The question is whether the browser module implements that discrete law.

## Inputs and predictions

Use 72 starts per mode in the order drift, free plasma, driven plasma.
For index i = 0..71 and mode m = 0..2 use a fresh Python Random with
seed 0x584320261225 + 3*i + m. Cycle through (3,3), (3,4), (4,3), (4,5),
(5,4), (5,3) by i mod 6. In successive groups of six cycle initial ticks
0, 2^53+1, L-6, with L = 2^63 for drift and 2^64 for plasma.

Draw uniform integers in row-major order, one plane at a time. Draw ex
and ey in [-4,4], bz in [-9,9]. At i mod 4 = 0 replace the last bz by
(-1)^(i//4) times (2^53+1). Drift counts are in [0,4]. For plasma draw
pos from [0,1,M/4,M/2,M/2+1,M-1,M], M = 2^32, and neg in [0,8].
Draw px then py in [-13,13] only for active links, zero otherwise.
Each driven trajectory uses sheets (0,a), (width-1,-b), none, (c,0),
(c,d) with a,b drawn in [1,17], c uniform over columns and d = (-1)^i
times (2^53+1). Other modes are free. No filtering or retries.

For five successive steps predict exact agreement with the following law.
R rounds to nearest with even ties. B' = B - R(curl(E)/4). Drift sends
one token of each available sign if the largest signed outward field is
at least 2. Break ties in +x,+y,-x,-y order. Plasma kicks p' = p-E on
each active link and requests R(min(pos endpoints)*p'/M). Each donor
grants from old stock in that same order. Use granted conventional
current J for charge and E' = E + curl^T(B') - J + S, where S adds the
prescribed increment to all y links of its column. All stages use local
periodic neighbours. Tick increases by one. Compare BLAKE2b-256 with
personalization st-em-root over little-endian u64 ruleset, width, height,
tick and row-major i64 ex, ey, bz, pos, neg, then px, py only in plasma.

## Pass gates

1. Exactly 216 distinct random initial roots. Regeneration must match the
   checked-in JSON byte for byte. Python must preserve both token totals
   and every initial value of div(E) - (pos-neg), including nonzero values.
2. Start JS only from each initial frame. Chain 1,080 transitions. Require
   equality of every header, integer and root at all 1,296 frames including
   genesis. The plane count is 6 * 12 * (9+12+12+20+20+15) * (5+7+7) =
   120,384 integers. No tolerance, skips, resynchronization or input writes.
3. Plain node --test must pass. Include signed half ties, seam transport,
   drift threshold and ties, contention and no re-spending, wide products,
   the v0.2 six-tick cycle, sheet cancellation of intermediate overflow,
   rejection of bad states and drives, and both tick limits.
4. In isolated copies change one rule at a time. Predict 16/16 kills for
   reversed Faraday sign, half-up rounding, broken right wrap, strict
   drift threshold, last drift tie, spending arrivals, pre-kick request,
   reversed grant priority, wrong reverse current, old B in Ampere,
   single-site sheet, big-endian plane words, narrowed request product,
   missing x inactivity check, missing successor validation and omitted
   tick value in the root. Require a passing pristine control, one exact
   edit per mutant and an assertion failure in a named Node test for each.
   Syntax/load errors, timeouts and unrelated nonzero exits do not count.
   Report any survivor, discrepancy or repair. No post-run threshold changes.
