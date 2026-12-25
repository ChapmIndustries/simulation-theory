RESEARCH_LatticeEM_PriorWork_Gemini_2026-12-25
Prepared for: Chris / Simulation Theory project (relayed by Claude)
Target contract reviewed: CONTRACT_LatticeEM_v0.1_Claude_2026-12-25
Date: December 25, 2026
Executive Summary & Scores
* Physics correctness: 9/10. Every core mathematical claim in Sections 3 and 4 of CONTRACT_LatticeEM_v0.1 checks out identically: the discrete Gauss-law proof (G = divE - q), the modified Yee dispersion relation with Faraday coefficient 1/4 (c = 1/2 cell/tick), the short-wavelength anisotropy direction and magnitudes, and the exact unrounded shadow-energy invariant 4|bz(n+1/2)|^2 + E(n)·E(n+1). The main caveat is that R(curlE/4) round-half-to-even breaks exact time-reversibility in general (even though it drifts far more slowly than round-half-up).
|---|crisp, self-contained, and transparent about v0.1 limits (lack of carrier inertia, threshold-2 self-force avoidance, 2D scope, and lazy rendering light-cone radius of 2).
1. Prior Work
1.1 Exactly Charge-Conserving Discretisations & FDTD
The CONTRACT_LatticeEM_v0.1 staggered mesh (nodes hold charge q, links hold ex, ey, plaquettes hold bz) is a direct integer-ledger cousin of the Yee (1966) finite-difference time-domain (FDTD) grid, where electric and magnetic components are staggered in both space and time so that the discrete divergence of the discrete curl vanishes identically.


For coupling moving charges to a Yee grid without accumulating Gauss-law errors, the gold standard in particle-in-cell (PIC) plasma physics is exact charge-conserving current deposition:


   * Villasenor & Buneman (1992) introduced the first local current deposition method that enforces the discrete continuity equation Δq/Δt + ∇·J = 0 to machine precision at every cell on a Yee grid, eliminating the need for periodic elliptic Poisson divergence cleaning.
   * Esirkepov (2001) generalized this into a unified, dimension-independent charge-conserving deposition scheme for arbitrary particle form-factors (B-splines), which underpins modern large-scale electromagnetic PIC codes such as WarpX.
1.2 Discrete Exterior Calculus (DEC)
Discrete Exterior Calculus (Desbrun, Hirani, Leok & Marsden, 2005) recasts Maxwell's equations in terms of discrete differential forms on primal and dual cell complexes: charge density as a dual 0-form/2-form, electric field as a primal 1-form on links, and magnetic flux as a primal 2-form on plaquettes. The contract's A2 Gauss-law identity (div(curl B) ≡ 0) is simply the discrete Poincaré lemma (d² = 0).
1.3 Integer & Reversible Field Updates
Block cellular automata using the Margolus neighborhood (reviewed in standard reversible CA literature) achieve exact reversibility by applying bijective local permutations to alternating cell partitions. In CONTRACT_LatticeEM_v0.1, the unrounded leapfrog is strictly symplectic and time-reversible; the round-half-to-even Faraday update R(curlE/4) preserves the A2 conservation law because rounding sits outside Ampere's law, at the cost of a small non-reversible energy drift.
1.4 Lattice Gauge Theory & Quantum Walks with U(1) Link Phases
   * Wilson (1974) formulated lattice gauge theory with gauge fields placed on directed links as compact group elements U_μ(x) ∈ U(1) (or SU(N)) and curvature measured around elementary plaquettes, preserving exact local gauge invariance at finite lattice spacing.
   * In discrete-time quantum walks (DTQWs), Arnault & Debbasch (2015) derived Landau levels for 2D DTQWs in artificial magnetic fields, Yalçınkaya & Gedik (2015) introduced the Peierls substitution on a 2D square lattice showing flux-dependent localization/Aharonov-Bohm interference, and Di Molfetta & Debbasch (2016) studied DTQWs in random artificial U(1) gauge fields. These map naturally to the project's planned v0.2 combined test coupling CONTRACT_LatticeEM links to a quantum-walk contract.
2. Fact-Check of Sections 3–5
2.1 Gauss-Law Proof (Section 3, Audit A2) — VERIFIED
In Step 4: ex(i,j) += (bz(i,j) - bz(i,j-1)) - jx(i,j) and ey(i,j) += -(bz(i,j) - bz(i-1,j)) - jy(i,j). Computing Δ(divE) at node (i,j) from the magnetic terms gives:


(bz(i,j) - bz(i,j-1)) - (bz(i-1,j) - bz(i-1,j-1)) - (bz(i,j) - bz(i-1,j)) + (bz(i,j-1) - bz(i-1,j-1)) = 0Every term cancels identically. The current terms change divE by -divJ, and Step 5 changes q = pos - neg by -divJ. Therefore G(i,j) = divE(i,j) - q(i,j) is strictly invariant at every node on every tick, and rounding inside Faraday (bz only) cannot violate A2.
2.2 Yee Dispersion Formula (Section 4) — VERIFIED
With unit lattice spacing and tick (Δx = Δy = Δt = 1), the unrounded updates are bz(n+1/2) - bz(n-1/2) = -(1/4) curlE(n) and E(n+1) - E(n) = curlB(n+1/2). Substituting a plane wave exp(i(k_x x + k_y y - ωt)) gives:


sin²(ω/2) = (sin²(k_x/2) + sin²(k_y/2)) / 4In the continuum limit k → 0, ω ≈ |k|/2, giving light speed c = 1/2 cell per tick. For the worked example in Section 6 (4 wavelengths on a 64-cell ring along x, so k_x = π/8, k_y = 0), ω = 2 arcsin(sin(π/16)/2) ≈ 0.195401 rad/tick, matching the contract exactly.
2.3 Anisotropy Direction & Magnitude (Section 4) — VERIFIED
Comparing an axis-aligned wave (k, 0) with a diagonal wave (k/√2, k/√2) at the same wavenumber k:


   * Axis: sin²(ω_axis/2) = (1/4) sin²(k/2) ≈ (k²/16)(1 - k²/12)
   * Diagonal: sin²(ω_diag/2) = (1/2) sin²(k/(2√2)) ≈ (k²/16)(1 - k²/24)


Because 1 - k²/24 > 1 - k²/12, diagonal waves propagate faster than axis waves at short wavelength. The leading fractional anisotropy is (v_diag - v_axis)/v_axis ≈ k²/48, which evaluates to ~0.02% at k = 0.1 and ~2.1%–2.2% at k = 1.0.
2.4 Shadow-Energy Invariant (Section 4) — VERIFIED
For the unrounded leapfrog, taking the inner product of E(n) with E(n+1) - E(n-1) = curl(bz(n+1/2) + bz(n-1/2)) and bz(n+1/2) + bz(n-1/2) with 4(bz(n+1/2) - bz(n-1/2)) = -curlE(n), and applying discrete summation by parts on the periodic lattice, yields:


[4|bz(n+1/2)|² + E(n)·E(n+1)] - [4|bz(n-1/2)|² + E(n-1)·E(n)] = 0Thus the shadow energy 4|bz(n+1/2)|² + E(n)·E(n+1) is an exact invariant of the unrounded update.
2.5 Known Limits (Section 5) — ACCURATE
   * Lack of carrier inertia (drift-only / overdamped motion) and the threshold-2 self-force avoidance rule are accurately diagnosed.
   * In 3D with unit cell and tick, the explicit Yee Courant stability limit is indeed cΔt/Δx ≤ 1/√3.
3. Giving Charge Carriers Inertia in v0.2 (Exact Charge Conservation)
To produce plasma oscillations in v0.2 while keeping A2 (G = divE - q) exact on an integer ledger, three standard approaches work well:


   1. Integer Boris / Leapfrog Momentum per Token (Recommended for classical v0.2): Give each mobile token (or cell-level species bin) an integer velocity/momentum register p = (px, py). Update p from the local electric field (and magnetic v × B cross product for a Boris-like rotation) via integer arithmetic, then move tokens along links according to p and deposit jx, jy identically to v0.1 (±1 per link crossing). Because A2 depends only on the exact match between tokens arriving and jx, jy subtracted in Ampere's law, any momentum rule preserves A2 exactly.
   2. Staggered Current/Fluid Momentum (Hydrodynamic Drude/Cold-Plasma Ledger): Instead of tracking individual token momenta, store integer momentum densities Px, Py on the same links as ex, ey. Accelerate P by q * E (integer rounded) and advance tokens along links proportionally to P.
   3. Quantum-Walk Coupling: Replace the classical drift rule with a discrete-time quantum walk whose coin/shift step imparts a U(1) Peierls phase exp(i q A_link) from the contract's link fields; dispersion near the band bottom naturally produces effective inertial mass m*.
Expected Plasma Frequency Formula in Lattice Units
In the continuum limit with charge q, mobile carrier density n (tokens per cell), effective mass m (where Δp = qE implies m = 1 in natural units of the leapfrog update), and the contract's Ampere equation ΔE = -j (ε_0 = 1 in these units), linearizing ∂E/∂t = -j, ∂j/∂t = (n q²/m) E gives the plasma frequency:


ω_p = √(n q² / m) (radians per tick)


In the discrete leapfrog with Δt = 1, the exact discrete oscillation frequency satisfies:


2 sin(ω_p,lat / 2) = √(n q² / m)For stability (no exponential blow-up), v0.2 requires n q² / m < 4 (ideally ≪ 1 to resolve the oscillation cleanly over multiple ticks).
4. Three Falsifiable Scientific Questions This Contract Can Answer
   1. Quantized rounding drift vs. field amplitude scaling: For a localized EM wave packet of peak amplitude A under round-half-to-even R(curlE/4), does the long-time fractional shadow-energy drift ΔE/E scale as a universal power law A^(-α) (and is the sign of drift zero-mean across random initial phases), or does the deterministic lattice geometry introduce a systematic heating/cooling bias at small integer amplitudes?
   2. Threshold-2 nonlinear screening & critical breakdown: In the drift-only v0.1 contract with hopping threshold |E| ≥ 2, does a random neutral plasma exhibit a sharp percolation-like transition between an insulating "frozen" phase and a conducting "avalanche" phase as a function of initial field variance and carrier density?
   3. Exact integer Gauss-law coupling with non-zero magnetic flux: When coupled to an inertial v0.2 carrier rule (or a U(1) quantum walk), does the integer discretization reproduce the theoretical discrete plasma frequency 2 sin(ω_p,lat / 2) = √(n q² / m) and cyclotron/Landau quantization across multiple lattice sizes without secular charge-conservation drift over 10⁵+ ticks?
References
   1. Yee, K. S. (1966). Numerical solution of initial boundary value problems involving Maxwell's equations in isotropic media. IEEE Transactions on Antennas and Propagation, 14(3), 302–307. DOI: 10.1109/TAP.1966.1138693
   2. Villasenor, J., & Buneman, O. (1992). Rigorous charge conservation for local electromagnetic field solvers. Computer Physics Communications, 69(2–3), 306–316. DOI: 10.1016/0010-4655(92)90169-Y (Note: OSTI record lists 10.1016/0021-9991(92)90311-L for a related citation; exact CPC DOI should be double-checked against publisher page.)
   3. Esirkepov, T. Zh. (2001). Exact charge conservation scheme for Particle-in-Cell simulation with an arbitrary form-factor. Computer Physics Communications, 135(2), 144–153. DOI: 10.1016/S0010-4655(00)00228-9 | arXiv: physics/9901047
   4. Desbrun, M., Hirani, A. N., Leok, M., & Marsden, J. E. (2005). Discrete exterior calculus. arXiv preprint. arXiv: math/0508341
   5. Wilson, K. G. (1974). Confinement of quarks. Physical Review D, 10(8), 2445–2459. DOI: 10.1103/PhysRevD.10.2445
   6. Arnault, P., & Debbasch, F. (2015). Landau levels for discrete-time quantum walks in artificial magnetic fields. Physica A: Statistical Mechanics and its Applications, 443, 179–191. DOI: 10.1016/j.physa.2015.08.011 | arXiv: 1412.4337
   7. Yalçınkaya, İ., & Gedik, Z. (2015). Two-dimensional quantum walk under artificial magnetic field. Physical Review A, 92, 042324. arXiv: 1508.03083
   8. Di Molfetta, G., & Debbasch, F. (2016). Discrete-time quantum walks in random artificial gauge fields. Quantum Studies: Mathematics and Foundations, 3, 293–311. arXiv: 1409.2122