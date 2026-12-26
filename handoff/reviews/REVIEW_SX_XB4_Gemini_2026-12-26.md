# REVIEW SX | XB-4 walk waves | Gemini | 2026-12-26 (saved by Claude)

Chat: https://gemini.google.com/app/0ee07c9bc2e6aa78. Input Doc INPUT_GeminiSX_WalkWaves_XB4_2026-12-26.

1. Re-derived the linear k-mode map by hand: characteristic equation (z-C)^2 + (1/z-C)^2 + A = 0,
   cos w = (C +- sqrt(2 - C^2 - A))/2 with A = g n cos^2(k/2). All four XB-4 brackets match.
   Why P1 > P0: the link-centred kick makes the coupling A(k) = g n cos^2(k/2) drop at O(k^2), while
   the cold coherent walk's own curvature enters only at O(k^4); at m=1 the softening wins
   (d w/dk ~ -0.00175), from m=2 the k^4 term takes over. Physics of the discrete walk, not an artifact.
2. Gauss and continuity remain exact integer identities with nonzero divergence (norm of each ternary
   factor is exactly D^2; div of dual(mag) vanishes; update order b then e). Not exact: rounded
   plaquette holonomy; no closed walker+field energy/momentum (stated in contract).
3. Missing: bracket the finite-window estimator applied to the analytic trace (only m=3 sat inside the
   bare-pole bracket); an amplitude/precision sweep (eps -> 2 eps); axis-aligned modes and packet group velocity.
4. Citations (Claude checked arXiv listings exist with these titles): Di Molfetta, Brachet, Debbasch,
   "Quantum walks in artificial electric and gravitational fields", Physica A 397 (2014), arXiv:1309.4923;
   Cedzich, Geib, Werner, Werner, "Quantum walks in external gauge fields", arXiv:1808.10850;
   Yepez, "Quantum lattice gas algorithmic representation of gauge field theory", arXiv:1609.02225.
5. XB-5 design: Yee vacuum sin(w/2) = (1/2) sin(k/2); plasma sin^2(w/2) = sin^2(w_p/2) + (1/4) sin^2(k/2);
   evanescent sinh(kappa/2) = 2 sqrt(sin^2(w_p/2) - sin^2(w/2)). Example s=3, w = w_p/2: decay length ~3.46 cells.
   (Independent check: BA's registered XB-5 predicted 3.459932 and measured 3.460168 for this case.)
6. Three newcomer rewrites for the XB-4 run note (opening, bracket sentence, controls).

Scores: physics 9, exactness 10, experimental design 9, clarity 8. WHOLE 9.
P0 run XB-5 (done by BA, PASS). P1 bracket the estimator output. P2 rewrites + eps -> 2 eps check.
