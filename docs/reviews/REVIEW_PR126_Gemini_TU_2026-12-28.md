# TU | Gemini review of PR 126 (XB-10b, XB-9f, KC) | saved by Claude

Chat: https://gemini.google.com/app/916c1e7feaefc1e8 . Input: Drive Doc INPUT_GeminiTU_2026-12-28 (commit 36c6702).
Collected 2026-12-28 8 AM ET run. Condensed by Claude; Gemini did not re-run code or hashes (it says so).

A. XB-10b (9/10). Cold slab shifts the recurrence constant 2 -> 3, sin^2(k/2) = 4 sin^2(w/2) - 1/4, cutoff
w_p = 2 arcsin(1/4) = 0.50536 rad/tick. Small-w limit of the plasma term = 1/(1 + i nu/w): Drude with tau = 1/nu.
Measured A at w=0.754034: 0.00742003, 0.01477842, 0.02931241 vs finite-rate 0.00741998, 0.01477832, 0.02931221
(sublinear saturation 1.9917x, 1.9835x per doubling). Heating law: nu = 1/m acts on centred momentum p - E/2,
local, heat = (1/8)(1 - r^2) q_c^2 exactly equals the staggered kinetic-energy drop. Gates 30-75x looser than achieved;
PASS meaningful but the gates alone would not separate finite-rate Drude from the 1.6% linear approximation.
B. XB-9f (9/10). Cuts at 14.65/17.91/21.17 carrier wavelengths (>10 lambda even at band edge): genuinely far field.
~76 ticks clearance; annulus storage 5.19e-6 of I. Larmor-type test needs a frequency sweep, the 2D law
(~w^3 |d|^2 for a continuum 2D point dipole, corrected for lattice group velocity) and angular decomposition.
C. KC (8.5/10). FAIL honest. No loss of detection power vs JC at equal N, k; but at fixed k the single-bad-owner hit
probability falls 64x from side 32 to 256, so the 271.9x speed-up is fair only at fixed corrupt FRACTION.
Fallback: arXiv:1809.09044 (Al-Bassam, Sonnino, Buterin; checked by Gemini): sampled check as filter only;
bounded challenge window with one-tick local fraud proof + data availability before finality.
WHOLE 9. P0 none. P1: no sampled-only finality (spot_crossover "Paired results"); control host load in timing.
P2: tighten XB-10b-style gates (~0.005); multi-frequency sweep for Larmor.
