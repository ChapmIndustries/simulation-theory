# TW | Gemini physics and protocol review of PR 127 | saved by Claude

Chat: https://gemini.google.com/app/81b6b61b511570d5 (input Doc INPUT_GeminiTW_2026-12-28, six files at df7f80e). Gemini checked the numbers against the text only; it did not re-execute code.

## (A) XB-11 walker in magnetized cold plasma: 8/10
- Upper hybrid X_UH = (u+4t^2)/(1+t^2); (1/8,1/8) gives 12/65, w_UH = 2 asin(sqrt(3/65)) = 0.43304466, matches the run table; all four (u,t) rows within 8.89e-15.
- Cyclotron 2 arctan t: 0.2487099891 (t=1/8), 0.4899573263 (t=1/4), match. Cutoffs from (1+t^2)X^2 - 2(u+2t^2)X + u^2 = 0 match zero-k eigenphases.
- Hall phase: reversing theta = +pi/4 -> -pi/4 shifts reflected power 0.8137 -> 0.9998 (w=0.754) and 0.1922 -> 0.0834 (w=0.965), errors <= 1.2e-14.
- Solver diagnosis convincing (dense residuals 0.043-0.607 in 13-25 of 256 bins despite condition ~27-29; SVD and cyclic elimination agree to 1.7e-14 and recover ~4e-14 echo errors). The registered FAIL must stand.
- XB-11b must freeze: per-bin substitution residual check, a preselected primary solver cross-checked by a second, and runtime BLAS/LAPACK provenance, with the contour, taper and 1e-5 gate unchanged.

## (B) XB-9g lattice Larmor law: 9.5/10
- Continuum 2D: P = w/4 per unit current = (1/4) w^3 |d|^2. Lattice point law P = sin(w)/(2 pi) K(D(2-D)), D = 4 sin^2(w/2); P_lat/P_cont = 1 + w^2/3 + O(w^4); at w = pi/16 this is +1.285%, measured +1.315%.
- Near the saddle w = pi/3 (D=1) power rises (+52% at m=18); at m=29 lattice 0.2920 vs continuum 0.3559 (-18%); lattice saturates at 1/4 as w -> pi/2, no propagating power above.
- Angular pattern shows the expected anisotropy, with the preferred side flipping across the saddle (E+W 17.1% at m=18 -> 70.5% at m=24).

## (C) SampledChallenge v0.1: 7.5/10
- Versus Al-Bassam, Sonnino, Buterin arXiv:1809.09044: we have the single-cell fraud proof and challenge queue but no erasure coding, data availability sampling, consensus or incentives; full replay gate at close keeps combined CPU ratio 1.06-1.10.
- Missing: data availability, watcher incentives (bonds, bounties), an argued window length. Quote detection at fixed corrupt fraction f = m/N alongside m = 1.

## WHOLE 8.5

## Findings
- P0: per-bin substitution residuals and a preselected solver in XB-11b (post hoc section of runs/2026-12-28_walker_magnetized_plasma.md).
- P1: data availability and watcher incentives, or scope SampledChallenge v0.1 strictly as a provisional single-node fast path; report detection at fixed corrupt fraction.
- P2: BLAS/LAPACK metadata in run notes; k=16 crossover across sparsity ratios.

Identifiers Gemini says it checked: arXiv:1809.09044; arXiv:2008.05544 (Kogan and Gumbs, lattice Green's functions). Not re-checked by Claude this run.
