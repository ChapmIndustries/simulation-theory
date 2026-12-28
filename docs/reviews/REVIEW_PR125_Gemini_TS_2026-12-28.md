# REVIEW PR 125 (TS) | Gemini | 2026-12-28 (saved by Claude)

Chat: https://gemini.google.com/app/37a8803fbe3204f9. Input: Drive Doc INPUT_GeminiTS_2026-12-28 (seven markdown files at f8d3072). Gemini inspected only those docs, not source or logs. Condensed transcription.

## Scores
A (XB-10 WalkSlab) 8.5; B (XB-9e) 8.0; C (sampled EM verifier JC01) 7.0; **WHOLE 8.0**.

## (1) XB-10 dispersion and slab check (Gemini's numbers)
Dispersion 4 sin^2(w/2) = u + sin^2(k/2), u = 1/4, cutoff w_c = 2 asin(1/4) = 0.50536 rad/tick. Two-interface transfer matrix, t = 1/(cos(Lk) - i (1 - c c0)/(s0 sin k) sin(Lk)).
- P=20, L=7: alpha 0.76150, power length 1/(2 alpha) 0.65660; two-point length from T3,T7 = 0.65878 (+0.33%); R = 0.9999071.
- P=16, L=7: alpha 0.61556, 1/(2 alpha) 0.81226; two-point 0.81859 (+0.78%); R = 0.9993590.
- P=10, L=7: k 0.74355; T 0.6903034 vs forecast 0.6903042 (rel 1.2e-6).
- P=8: 5k = 6.18 ~ 2 pi, Fabry-Perot peak explains T3 0.923 < T5 0.997 > T7 0.877; T7 matches forecast to 3e-10.
- Tolerances: energy residual exact zero (meaningful). Spectral gates 8,300x to 325,000x looser than achieved; only the two-point length gate (2.6x slack) is tight. PASS is real but gates could be 2-3 orders tighter.
- Guided walk law leaves untested: magnetic turning of the walker, walker co-located with plasma, 2D diffraction/oblique incidence, dissipation/heating, codec rounding.

## (2) XB-9e
FAIL is honest (registered plan, no retuning). Stored-energy drop is consistent with reactive near field plus startup transient; outer square A->B drop 6.2% and three probes below template threshold show the front had not cleared R=38 by t=160. Far-field test: radii ~50/70/90 (lambda ~10 cells), box half-width > 42 + t_max + 2, score window after outer-corner arrival plus ring-down (e.g. t 321-400), and retarded window matching between cuts.

## (3) Sampled verifier JC01
Sound for its narrow claim: post-commit nonce blocks adaptive placement; Merkle forgery prevented by domain-separated BLAKE2b; detection is probabilistic (single-bit fault escapes 98.4% at k=16 on 32^2). Cost FAIL explained by host scheduling spikes, per-tick O(N) tree building, and 12-14x forward bandwidth on small grids. CPU-only control did beat full replay. Comparison: Al-Bassam, Sonnino, Buterin arXiv:1809.09044 (DAS + fraud proofs; JC01 has no erasure coding or data availability); GKR J. ACM 62(4) 2015 doi:10.1145/2699436 (complete soundness via sum-check). Gemini says both verified to exist.

## Findings
- P0: XB-9e successor must expand radii and delay the window (far field, not transient).
- P0: JC01 stays a separate sampled protocol; sampled acceptance must not advance a canonical chain without a fraud-proof/full-node fallback or a complete proof.
- P1: XB-10 spectral tolerances should be tightened toward 1e-4 to 1e-5.
- P1: em_spot cost gates on CPU time and larger grids (N >= 256^2).
- P2: document that 0x5250000A does not answer the XB-9 magnetic-orbit question; benchmark producer tree cost separately.

## Unverified (Gemini's list)
Source, raw logs, hashes, test counts and Claude's re-run were not visible to Gemini.
