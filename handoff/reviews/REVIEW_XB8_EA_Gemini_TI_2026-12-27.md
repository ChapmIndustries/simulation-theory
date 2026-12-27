# REVIEW TI | Gemini | XB-8 physics + EA instability | 2026-12-27

Saved by Claude (condensed from https://gemini.google.com/app/39f4482e2736d2a4). Gemini read the Drive input doc only; it did not run code.

## XB-8 (crossed-field drift)
- Derivation right in the smooth isolated-band limit: v_y = -e/b; e/b = Ex/(4 Bz) consistent with LatticeEM calibration. Gauge pair and torus seam (bL = 0 mod 256) clean; covariant-translation identity sound.
- Lattice artefacts: sin(eps)/sin(beta) factor, electric time-step term, vertical link-phase term; telescoping term is an estimator artefact; Re C' < 1 and the N-S gradient imbalance H are mixed finite-width/dispersion effects.
- Caveat (already flagged in note): at (16,1,16) the 2.16% agreement relies on cancellation between Re C' < 1 (first term -0.0476) and H (-0.0163).
- No overclaims. Scores: physics 9, novelty 7, honesty 9.5, WHOLE 8.5.
- P1: only two (L,b) points at fixed e/b = 1/8; box, packet and window vary together, so convergence order not established. P2: b=0 control uses a symmetric launch; add an asymmetric b=0 launch to show electric acceleration directly.

## EA (integer instability)
- Characteristic polynomial and P(2) = 4q(q+4a)(q-a) < 0 proof right; gamma ~ (a/2)^(1/4) sqrt|kx| matches the 90-digit table. Float overcount from split neutral roots convincing.
- Name: oblique counterstreaming / current-filamentation instability (Bret, Gremillet & Dieckmann classification); not Buneman (one species), not a pure lattice/Floquet artefact (survives k -> 0 along rays).
- Growth at arbitrarily long wavelengths with gamma -> 0: physically plausible for a cold beam (no thermal cutoff); box sets lowest k.
- Scores: physics 9, novelty 8, honesty 9.5, WHOLE 9. P1: saturation regime untested (window ends at phase headroom). P2: classification uses 64/100-digit Sturm agreement, not interval enclosures.

## Literature named (arXiv:1508.00038 checked by Claude on arxiv.org: title, authors, PRA 93 052301, abstract names crossed E and B, E x B drift and Bloch oscillations)
- Arnault & Debbasch, Quantum walks and discrete gauge theories, PRA 93 (2016), arXiv:1508.00038: 2D DTQW with discrete U(1) gauge invariance, crossed E and B, E x B drift in weak-field limit. **Prior art for XB-8's headline: XB-8's novelty is the exact-integer ledger version, not the drift itself.**
- Yalcinkaya & Gedik, PRA (2015), arXiv:1508.03083. Arnault & Debbasch, Physica A (2015), arXiv:1412.4337 (Landau levels).
- Regensburger et al. 2011, arXiv:1104.0105. D'Errico et al. 2020, arXiv:2011.05893.
- Bret, Gremillet & Dieckmann, Phys. Plasmas 17, 120501 (2010), DOI 10.1063/1.3514586.
