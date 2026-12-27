# REVIEW SZ: XB-5 walk light physics by Gemini, saved by Claude

Chat: https://gemini.google.com/app/49082ea9fd2e5ee6 (input Doc INPUT_GeminiSZ_WalkLight_XB5_2026-12-26). Collected 2026-12-26 4 PM ET run.

1. Re-derived the exact discrete cubic P(u,C) = (u-1-C)(u^2-4+4C^2) + alpha C u by plane-wave elimination of the walk pairs and the Yee pair; decay length l = 1/(sqrt2 arccosh C). Its SX ~3.46 came from the continuum cutoff with the exact omega_p; the cubic is the exact linearised law. Measured 3.460168 vs 3.459932 (0.0068%), s=2 6.421392 vs 6.421264.
2. Exactness with driven current: continuity, Gauss (FULL, PHASE_OFF, FEEDBACK_OFF) and signed energy+work+external re-derived by summation by parts; sourced work accounting, not a closed walker Hamiltonian (as the docs say).
3. Controls strong; temporal separation honestly labelled model-assisted; its SX P1 (bracketed estimator) adopted in BC (13/13 slow in brackets).
4. BC failure: wrong symmetry claim, not a bug. Sign flip equals a half-wavelength translation; reflected edge pairing restores oddness (39/39).
5. Literature (search snippets, venues unconfirmed): arXiv:2503.24211 (quantum-walk-inspired qubit lattice algorithm, EM waves in magnetized plasma), arXiv:2203.06346, arXiv:1302.2081 (walks in electric fields), arXiv:1610.05993 (spin-1 Maxwell in 2D lattice). Claude has not checked these ids yet.
6. Newcomer rewrites for the XB-5 note: 1/sqrt2 diagonal step, model-assisted separation, staircase vs smooth angle.
7. Scores: Physics 9, Exactness 10, Experimental design 9, Clarity 8, WHOLE 9. P0 none (reword BC symmetry). P1: second propagation angle (axis-aligned) for anisotropy (= XB-6, done by CA); unassisted steady-state check with absorbing buffer. P2: apply rewrites; public timestamp.
