# Gemini newcomer read of WP v1.0.9 sections 1-4 + Appendix F (2026-12-18)
Saved by Claude from Drive doc 1BH-LgtVNr4fxtW-FxSOatdzVGMgfXIlxruOyH69ibec (condensed: quotes and asks kept verbatim, Gemini's suggested rewrites summarised).

Scores: clarity 7; honesty 9.5; wanting to keep reading 7.5; trust in the numbers 8.5; WHOLE white paper 8.

## Ten sentences that lost the reader (section where found)
1. "The quantum-block software has undergone multiple adversarial redesigns. Its current design deliberately prevents supplied measurement counts from determining the next physical state." (1, What has been built?) Suggested: say plainly that counts can verify a step, not decide the next state.
2. "Its fluid experiments include both successes and registered failures." (1) Suggested: say which kind passed and how many failed.
3. "Two finer predictions about how the simulated fluid's friction and its memory of past stirring should behave failed their registered tests; Section 4.1 explains both." (1) Suggested: name the two (viscosity vs wavelength; stress memory vs box size).
4. "A Merkle tree (a tree of fingerprints in which each fingerprint covers the two below it, so one top fingerprint covers everything) can also provide compact evidence about a selected part of a larger committed state." (2.1) Suggested: lead with what it lets you prove (one cell without the whole state).
5. "A lattice is a regular arrangement of cells. The model uses integer coordinates and discrete ticks. For its local update rule, the maximum influence propagates by one neighboring-cell step per tick." (3.1)
6. "The lattice has additional alternating conserved quantities. Three such quantities were tested against predictions." (4.1, Staggered momentum) Suggested: call them a grid artifact, checkerboard-like.
7. "The four-point factorisation of the retained modes agrees with its prediction, so the shortfall lies in another part of the stress projection, not yet identified." (App F Q2)
8. "Separately, a registered retest of how stress memory differs between box sizes measured 0.705 ± 0.285 and 0.570 ± 0.384 of the predicted differences, and replacing theoretical inputs with measured ones did not close the gap." (App F Q2) Suggested: "about 57% to 71% of the predicted effect".
9. "A strict registration layer (QRG6) is merged; it accepts only simulated measurements." (4.3.1)
10. "Counting authentication, bandwidth, storage, duplicate work and settlement in a small job, one modelled account came to 8,517 credits per verified region against 512 for a bare recomputation, 16.6 times, in synthetic credits rather than dollars or seconds." (App F Q5)

## Terms used before they are explained
CI (never spelled out); quantum-block chain (1, before 4.3.1); hardware-attested quantum block (1); Schwinger hardware experiment (1, before 4.3); floating-point rounding (1); bit for bit (1); Merkle tree (2.1); Galilean invariance and Reynolds numbers (4.1, viscosity introduced later); FHP and HPP (4.1, HPP never expanded); Boltzmann theory (4.1); staggered momentum (4.1 heading); stress projection and four-point factorisation (App F Q2); hardware admission profile (4.3.1, App F Q3); BLAKE2b (App F Q4); QRG6 (4.3.1); QPU time (App F Q3).

## Appendix F verdicts
Q1 answered (add why generating initial cells dominates CPU time). Q2 partly (jargon). Q3 answered (add one sentence on the payoff of a VERIFIED label now). Q4 answered (say BLAKE2b is a cryptographic hash). Q5 partly (no summary table; commitment cost unmeasured; both addressed in v1.0.10).

## What a 9 needs (Gemini)
1. Small glossary box before 4.1 (viscosity, stress memory, staggered momentum, BLAKE2b/hash, hardware admission profile; spell out CI, HPP, QRG6, QPU on first use).
2. Trim and deduplicate repeated caveats: one callout per major section.
3. Summary table in App F Q5 (done in v1.0.10).
4. Plain-English rewrite of the App F Q2 jargon sentence.
5. One sentence in 4.3.1 / App F Q3 on why a VERIFIED hardware label is worth pursuing today.
