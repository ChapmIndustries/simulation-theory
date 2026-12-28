# REVIEW | XB-9c and XB-8c physics | Gemini TO | 2026-12-27

Saved by Claude from https://gemini.google.com/app/f7bb25accb76e8fa (condensed; numbers and verdicts verbatim). Input: Drive doc INPUT_GeminiTO_XB9c_XB8c_2026-12-27 (base 0d8b736).

## Verdicts
- **XB-9c FAIL is correct.** The discrete staggered Poynting identity is exact for the Yee scheme (annulus residual < 9e-16). The 15.06% work excess comes from the nonlocal Helmholtz-Hodge projection J_T = J - J_L - J_0: the -J_L term is -0.0403115 (98.78% of W_A), the mean term 1.22%, physical current < 0.001%. Near-field storage, window endpoints and torus wrap are ruled out. Global orthogonality <E_T,J_L>=0 on the torus does not hold on an annulus. (Agrees independently with ChatGPT IB's diagnosis.)
- **XB-8c is a genuine prospective test, PASS deserved.** Registration committed 12:34:06, forecast stdout 12:35:12, trajectories after; six new launches, zero fitted parameters; 27/27 within 0.005. Scope: finite box, finite window, spectral truncation of the known rule.

## Next radiation test (P0 for the next registration)
Use unprojected physical E, b and J in the source-free annulus; three radii (e.g. 22, 30, 38) inside the light-cone guard; remove the static field locally (subtract the pinned charge's exact static field or each edge's window mean over 4P ticks) instead of a global projection; add a stationary-charge null; keep q^2 as a sanity gate only.

## Scores
XB-9c registration physics 7, XB-9c honesty 10, XB-8c physics 8, XB-8c honesty 9.5, value XB-9c 8.5, value XB-8c 8.5. **WHOLE 8.5.**
P0: do not use nonlocal projection to test weak local work in an annulus. P1: XB-8c absolute tolerance 0.005 allows 47% relative error on small delta (L=16,b=16,w=24); add a relative flag. P2: git timestamps are local only.

## Literature (Gemini says checked)
Yee 1966 doi:10.1109/TAP.1966.1138693; Di Molfetta & Debbasch arXiv:1409.2122; arXiv:1808.04488 (EM lattice gauge invariance in 2D DTQW); arXiv:2511.02343. Unverified: no discrete Larmor law for a 2D DTQW ledger found.
