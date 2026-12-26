# RESEARCH Backreaction: walk-sourced Maxwell on an integer Yee grid | Gemini (SN) | 2026-12-25 | saved by Claude

Source: gemini.google.com chat 73e4b27ecfa0213e. Gemini said it saved a Doc to Drive; earlier runs found its Drive saves empty, so Claude saved this condensed copy. Citations listed as Gemini gave them; Claude did not verify each one. Speculation is marked as Gemini marked it.

## Findings
1. **Gauss is exact by induction iff discrete continuity holds.** Taking the lattice divergence of Ampere removes the curl-B term identically, so div E(t+1) - div E(t) = -div J. Any nonzero integer residual is a defect in link-flux assignment or wrapping, never drift.
2. **Charge-conserving deposition.** Villasenor and Buneman (1992) split a straight-line move at cell crossings; Esirkepov (2001) writes the density change of any symmetric shape as a divergence of axis-aligned fluxes (move <= 1 cell/tick); Umeda et al. (2003) zigzag through one relay point; Steiniger et al. (2023, "EZ") combine zigzag splitting with Esirkepov per sub-segment.
3. **Our case is the simplest limit.** A coined four-direction walk moves amplitude only along single links, so the shift flux per link (outgoing weight minus incoming weight on that link, after the coin) satisfies node continuity exactly; the coin conserves per-node norm, so J_coin = 0. This is the definition CoupledBlock v0.2 (WA) uses (`_current`: arrived E at head minus W at tail).
4. **Literature on gauge-coupled walks.** Marquez-Martin, Arnault, Di Molfetta and Perez (2018, PRA 98, 032333, arXiv:1808.04488): exact lattice U(1) gauge invariance and a conserved current over two steps for a 2D walk. Arnault, Perez, Arrighi and Farrelly (2019, PRA 99, 032110): walks as fermions of lattice gauge theory. Arnault and Cedzich (2022, NJP 24, 123031, arXiv:2208.14997): real-time lattice gauge action giving lattice Maxwell equations. Fredon et al. (2022, Entropy 24, 1778): electric-potential 2D walks.
5. **Novelty (as far as Gemini found).** No publication found of an exact-integer walk coupled self-consistently to a 2D Yee Maxwell solver with exact continuity and Z4 links. Gemini also mentioned unspecified "late-2026 preprints" on finite-subgroup links; it marked this as speculation and gave no citation, so treat it as unverified.

## Predictions Gemini suggests pre-registering
- P1 joint Gauss residual exactly 0 every node and tick (already an A-check in WA).
- P2 radiation when a packet reverses at a wall or coin defect; 2D far field ~ r^-1/2, at the lattice light speed (ours is 1/2 cell/tick). Formula Gemini gave is a continuum estimate, not a lattice prediction.
- P3 energy exchange between walker and field, with possible Z4 staircase steps (marked speculation).
- P4 plasma-like oscillation of walk charge against a neutralizing background, frequency scaling as sqrt(n0) over at least three densities.

## Pitfalls and their audit signatures
Self-force (momentum drift of a symmetric packet: check x->-x, y->-y symmetry); grid dispersion and checkerboard modes (Nyquist power while Gauss residual stays 0: use smooth packets, width >= 4); Courant limit (2D Yee needs c dt/dx <= 1/sqrt2; we run 1/2); Z4 quantization of link phase (jumps of pi/2: audit plaquette flux next to the Gauss residual).

## References (as given by Gemini)
Arnault & Cedzich 2022 NJP 24:123031; Arnault, Perez, Arrighi & Farrelly 2019 PRA 99:032110; Esirkepov 2001 CPC 135:144; Fredon, Zylberman, Arnault & Debbasch 2022 Entropy 24:1778; Marquez-Martin, Arnault, Di Molfetta & Perez 2018 PRA 98:032333; Steiniger et al. 2023 CPC 291:108849 (arXiv:2309.09873); Umeda, Omura, Tominaga & Matsumoto 2003 CPC 156:73; Villasenor & Buneman 1992 CPC 69:306.
