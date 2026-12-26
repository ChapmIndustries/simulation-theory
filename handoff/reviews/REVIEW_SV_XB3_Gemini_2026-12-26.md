# REVIEW SV | RationalPhaseWalk v0.1 + XB-3 physics fact-check (Gemini, saved by Claude)

Chat: https://gemini.google.com/app/a585eeaecafcd9fc . Input: Drive Doc INPUT_GeminiSV_WalkPlasma_XB3_2026-12-26 (commit fb12df0). Condensed faithfully by Claude.

## 1. Period derivation
Bloch reduction of the EN pair gives Z' = X, X' ~ -Z + 2 delta', with v = Z/2 and e' = e - (n/2) Z', delta' = delta + g e. Discrete dispersion 4 sin^2(w/2) cos w = g n / 2, cos w = (1 +- sqrt(1 - g n))/2. Dilute slow branch w ~ sqrt(g n / 2), effective mass 2 (dv/d delta = 1/2). Predicted P = 113.3359 / 56.5149 / 37.5025, all inside the registered narrow brackets.
Measured periods miss the narrow brackets by 0.003-0.006 ticks: attributed to the zero-crossing estimator mixing in the fast coin-beat branch (~4 ticks), not amplitude (half pulse shifts 6e-5) or Q rounding (2e-5). PASS is honest: 1% band pre-registered, deviation >100x inside it, whole-trace error ratios 1.9e-8 (field) and 1.1e-6 (velocity).

## 2. Exactness
Gauss and continuity are identities in the uniform sector, but trivially so (div = 0); only the 16-site oracle test exercises spatial indexing. |R(a)| = 1 exactly. Angle bound correct. Bit growth 1 + 62 t exact for t <= 1057 (Q = 2^30); 1024 for Q = 2^31.

## 3. Controls
Feedback-off and phase-off are the right minimal pair. Missing: a sign-flip control (e0 -> -e0 flips v(t)), and a spectral (DFT/Prony) frequency estimator.

## 4. Literature (Gemini's citations; to be verified before use in docs)
Di Molfetta, Brachet, Debbasch (quantum walks in artificial electric and gravitational fields, ~2014); Cedzich et al. 2018 (discrete U(1) gauge fields for walks); Yepez 2016 arXiv:1609.02225 (quantum lattice gas Dirac-Maxwell). Known: walks coupled to U(1) phases mimic Dirac fermions and can give plasma-like oscillations. New here: exact rational unit-circle carrier, nearest-even quantisation, state roots and zero-tolerance replay.

## 5. Next test
k != 0 Langmuir-like wave on a 16 x 4 torus, m = 1, 2, 3, dispersion w^2 ~ g n / 2 + k^2 / 2 (better: exact linearised k-mode), DFT estimator, 0.5% gate at 3 k and 2 densities, nontrivial Gauss law, feedback-off and phase-off controls. (AA's XB-4 covers this; see runs/2026-12-26_walk_plasma4.md.)

## 6. Clarity
Rewrites offered for the XB-3 opening and the period paragraph (state the fast-branch crossing offset under the table).

## Scores
Physics 8, Exactness 10, Experimental design 9, Clarity 7, WHOLE 8.5.
P0: a k != 0 test with nontrivial Gauss law before claiming spatial plasma physics. P1: spectral estimator. P2: sign-flip control; clarity rewrites.
