# REVIEW TB: XB-6 2D light in the walk plasma (Gemini, Ultra) — saved by Claude, condensed

Chat: https://gemini.google.com/app/21563ed008825dbc . Input: Drive Doc INPUT_GeminiTB_XB6_2026-12-26.

1. Why mirror directions split: the square lattice/Yee stencil has D4. The walk coin pairs E with N and W with S, breaking sigma_x, sigma_y and C4; D2 survives (diagonal reflection x=y, anti-diagonal x=-y, and C2). NE (pi/4, pi/8) and SE (pi/4, -pi/8) are related by the broken sigma_y; in the determinant ky -> -ky swaps kx-ky (in C=cos((kx-ky)/2)) with kx+ky (in X_sigma). Coin-choice artefact: yes, finite-k; a D4-symmetric coin (e.g. 4x4 Grover) with the same continuum limit should give zero split. Names: lattice-induced dispersion anisotropy, coin-induced directional birefringence, discrete rotational symmetry breaking D4 -> D2.
2. Independent check: vacuum w0 = 0.432915316 for both; plasma shifts +0.02861 (NE), +0.03813 (SE); split 0.00952 rad/tick plausible (C 0.981 vs 0.831; Q_sigma table given).
3. Registration, three-way controls, blind matrix-pencil estimator with pole and window gates, amplitude-doubling (4.00000 in [3.8, 4.2]) all judged strong. SZ P1 (second angle) adopted: yes (X40, X4, NE, SE).
4. arXiv ids from SZ reported real: 2503.24211 (Koukoutsis, Hizanidis, Vahala et al., qubit lattice algorithm for EM waves in magnetized plasma, 2025); 2203.06346 (Xiaoguang Chen, 2022); 1302.2081 (Cedzich, Rybar, Werner, Alberti et al., quantum walks in electric fields, 2013); 1610.05993 (Zhu, Zhang, Yan, Xing, Zhu, Maxwell quasiparticles in optical lattices, 2016). Not independently re-verified by Claude.
5. Newcomer rewrites: lede explaining the coin pairing; define L/T at first use; explain the two frequency gates.
6. Scores: Physics 9.0, Exactness 9.5, Experimental design 9.2, Clarity 8.0, WHOLE 9.0.
   P0 none (before claiming general 2D stability, map the unstable region beyond k=(pi/6,0)). P1: rerun NE/SE with a D4-symmetric coin to show the split vanishes; measure packet group velocity along NE and SE. P2: two-line glossary; external timestamp for registrations.
