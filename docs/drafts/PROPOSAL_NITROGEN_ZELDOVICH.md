# Nitrogen exchange on the ReactiveMD ledger

AB · RM-23 · 30 December 2026 · base d04067ec5874ba95161eaaa8f4c809d154cbdb26

**Question.** If a force law reproduces the stiffness and depth of isolated
N₂ and NO, will it also predict how often a collision rearranges the bonds?
A collision in law 15 can transfer an atom to a new partner. No reaction
list, target rate or random conversion is available to the force evaluator.
The two rate expressions enter only when we score the completed paths.

## Inputs and what they constrain

Use `simtheory.contracts.reactive_md.ZELDOVICH` from the nitrogen module.
The integer element codes are H=0, O=1, N=2, scoped to this frame.
The prepared argon system in law 12/13 uses another frame. An old
H/O state cannot silently acquire a nitrogen atom. The old sum-of-codes
pair index would alias NH and OO, so law 15 uses a symmetric lookup.

| Kind | Pair | Dₑ (eV) | rₑ (Å) | ωₑ (cm⁻¹) | a (Å⁻¹, display) | on / off (Å) |
|---:|:---|---:|---:|---:|---:|:---|
| 0 | HH | 4.7446 | 0.74144 | 4401.21 | 1.94504457 | 1.10 / 1.70 |
| 1 | OH | 4.621 | 0.96966 | 3737.76 | 2.29588084 | 1.30 / 1.80 |
| 2 | OO | 5.213 | 1.20752 | 1580.19 | 2.65434410 | 1.60 / 2.00 |
| 3 | NH | 3.598039 | 1.03621 | 3282.27 | 2.27520384 | 1.35 / 1.85 |
| 4 | NO | 6.624661 | 1.15077 | 1904.204 | 2.74139474 | 1.50 / 2.00 |
| 5 | NN | 9.905180 | 1.097685 | 2358.57 | 2.68886627 | 1.45 / 2.00 |

The first three rows and H/O inputs are the project baseline
[ReactiveMD v0.1](../contracts/CONTRACT_ReactiveMD_v0.1.md),
[erratum §1](../contracts/CONTRACT_ReactiveMD_v0.1.1.md) and
`reactive_bend.PARAM`. They retain those wells in this law. The
many-body interaction changes. This experiment does not inherit the
hydrogen rate validation of TRANSFER.

**Mass.** Use 1.00794, 15.9994 and 14.003074 u for H, O and N in the
widths. The [NIST nitrogen isotope table](https://physics.nist.gov/PhysRefData/Handbook/Tables/nitrogentable1.htm)
gives the mass of ¹⁴N. The inherited H and O masses are conventional
elemental values, so this is a mixed convention, with a small mismatch
to pure ¹⁶O and ¹H spectra. Round each times 1024 to nearest even,
giving 1032, 16383 and 14339. Dynamics, launch velocities and frequency
checks use those integer masses. No mass changes with bonding.

**Spectroscopy.** Read ground X rows from Huber and Herzberg via
the NIST Chemistry WebBook for
[¹⁴N₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7727379&Mask=1000),
[¹⁴N¹⁶O](https://webbook.nist.gov/cgi/cbook.cgi?ID=C10102439&Mask=1000)
(lower spin-orbit component, term origin zero) and
[¹⁴NH](https://webbook.nist.gov/cgi/cbook.cgi?ID=C13774920&Mask=1000).
Use rₑ and ωₑ in the table. For conversion from dissociation from the
vibrational ground level D₀ to classical depth Dₑ, approximate the
zero-point term by G(0)=ωₑ/2−ωₑxₑ/4+ωₑyₑ/8. The anharmonic constants
(ωₑxₑ, ωₑyₑ) in cm⁻¹ are (14.324, −0.00226), (14.075, 0), (78.35, 0)
in that order, dropping unlisted terms. This gives 1175.7037175,
948.58325 and 1621.5475 cm⁻¹. The WebBook centrifugal distortion
column has a similar symbol and is irrelevant to the well depth.

**Depth calibration.** Use the 0 K gas formation enthalpies in kJ/mol
from NIST-JANAF for [N](https://janaf.nist.gov/tables/N-002.html)
470.820, [O](https://janaf.nist.gov/tables/O-001.html) 246.790,
[N₂](https://janaf.nist.gov/tables/N-023.html) 0 and
[NO](https://janaf.nist.gov/tables/N-005.html) 89.775.
The atomic sums minus molecular values give 941.640 for NN and
627.835 for NO. For NH use the 327.76 ± 0.56 kJ/mol theoretical
dissociation input from Harding et al. (2008), reaction 1410.9 in
[ATcT 1.122o](https://atct.anl.gov/Thermochemical%20Data/version%201.122o/species/?species_number=95).
NH is included for completeness and is untested kinetically.

Convert each to eV per molecule by dividing by 96.48533212331, add
G(0) times 100 hc/e, then round to six decimal places. SI values h =
6.62607015×10⁻³⁴ J s, c = 299792458 m/s, e = 1.602176634×10⁻¹⁹ C
and N_A = 6.02214076×10²³ mol⁻¹ set the conversions
([NIST factors](https://physics.nist.gov/cuu/pdf/factors_2022.pdf)).
Additional digits define a reproducible calculation and do not imply
micro-eV experimental accuracy.

**Independent depth checks.** [Wang et al., JCP 160, 014304 (2024)](https://doi.org/10.1063/5.0187003)
measured N₂ D₀ = 78691.09 ± 0.15 cm⁻¹.
[Gong et al., JPCL 17, 3624 (2026)](https://doi.org/10.1021/acs.jpclett.6c00350)
measured NO D₀ = 52396.92 ± 0.20 cm⁻¹. Add the same estimated G(0)
to compare Dₑ, or subtract it from the simulated depth to give a D₀
proxy. The energy differences are larger than the experimental
uncertainties. Isotope conventions, older thermochemical inputs and
the truncated conversion limit interpretation. Classical trajectories
have no vibrational ground state.

## Local potential and ledger

Width a = 2π c ωₑ 10⁻¹⁰ sqrt(μ u / (2 Dₑ e)), c in cm/s, μ the
reduced mass in u. Use u = 1.66053906660×10⁻²⁷ kg and π =
3.14159265358979323846264338327950288 as in the baseline erratum.
For the [Morse potential](https://doi.org/10.1103/PhysRev.34.57)
set g = exp(−a(r−rₑ)), R = w Dₑ g², A = 2 w Dₑ g. With t clamped
to [0,1] between on and off, w = 1−10t³+15t⁴−6t⁵. The switch
and the three new cutoff pairs are modeling choices. They provide
smooth short-range support inside the existing 2 Å neighbour search,
beyond the respective minima. They have no spectroscopic authority.

The saturation hypothesis is new for this experiment. For edge i let
Cᵢ contain i and every edge touching either endpoint, once. Define
Sᵢ = sqrt(Σⱼ∈Cᵢ Aⱼ²). Then

    V = Σᵢ [ Rᵢ − Aᵢ² / Sᵢ ]
    Bᵢ = ∂(Σⱼ Aⱼ² / Sⱼ)/∂Aᵢ = 2 Aᵢ / Sᵢ − Σⱼ∈Cᵢ Aᵢ Aⱼ² / Sⱼ³
    dV/drᵢ = Rᵢ′ − Bᵢ Aᵢ′

Zero shares vanish. For a single bond the attraction is A. For a triad
all edges share the same norm, so the *total* attraction before rounding
is the Euclidean norm of the attractions and Bᵢ=Aᵢ/Sᵢ. Two comparable
competitors therefore cannot each take the entire binding energy.
The square power, unit coefficient, lack of angular or spin factors
and one-half threshold for instantaneous bond display are assumptions.
This model supplies no independent barrier data for NNO or NOO.
The same arithmetic handles forming and breaking NH, NO, N₂, OH,
H₂ and O₂. A bond label never controls the motion. In particular
an isolated conservative two-body approach has no efficient way to
dispose of binding energy. Exchange can transfer energy to a departing
third atom. No claim of stable two-body capture follows.

Build immutable R, R′/200, A, A′/200 knots at k/200 Å including both
ends with private decimal precision 70, ties to even, scale F=2⁴⁰.
Decimal exponentials initialize constants only. The transition uses
integer square roots of squared Q32 displacements and Q40 squared
attraction sums (square before summing), integer cubic Hermite
interpolation and its derivative, with floor at each Horner product.
Clamp any sub-unit negative interpolated R or A to zero. Normalize
with nearest-even division. In unequal environments use floor sqrt
times the original squared norm in the cubic denominator. Each owner
counts its lower-index energy shares once and shifts them left 19
for units of 2⁻⁵⁹ eV. Assign nearest-even −2²⁸ times the gradient
as J and its negative to the opposite endpoint. Coincident centers
give zero vector. Numerical gradients of the continuous interpolant
and quantized energy changes need not coincide exactly.

A kick can depend on three successive edges at most, through a neighbour
of a neighbour of the varied edge. Even with the search halo, 3(2 Å +
2⁻³² Å) < 7 Å. Minimum-image 7 Å or wider cells require only the home
cell and its 26 neighbours. Small periodic grids cover the whole domain
with these cells. Every owned site sees its whole stencil, and summing
local diagnostics never feeds a force. The triad accelerator rejects
paths outside the centered half of the 4096 Å cube, ensuring the direct
differences match minimum images. Tables come from the Python module.
Its signed 128-bit intermediates hold squared distances and Q40 products.
The largest knot is below 2⁵², the momenta are guarded at 2⁵² and
each drift is bounded by 1 Å.

Law 15, ruleset 0x434D000E. BLAKE2b-256 personalization
`st-chem-v14`. Serialize ruleset, law, box, tick and atom count as
little-endian uint64, then ordered one-byte species, positions and
staggered momenta as signed little-endian int64 triples. Box even,
7×2³² through 2⁶³−1, canonical positions in [0,box). Tick is uint64.
Use the RM-15 Nsub=8 clock, dt = sqrt(AMU/2¹⁴)/8 fs where AMU =
1.66053906660×10⁻¹⁷ / 1.602176634×10⁻¹⁹. Advance staggered
P′=P+2J, drift by nearest-even P′/(128 M) and wrap. Undo by reversing
drift then subtracting the recomputed kick. Cross-energy in eV is
V + Σ P·P′/(1024 M 2⁵⁹). A ledger block checks every frame against
an externally specified exact rational reference and inclusive band,
plus exact momentum. It returns no partial state on failure. The QCT
experiment is off ledger and checks endpoints without imposing a
selection band on its paths.

For a QCT sample use `ZELDOVICH.genesis(frame, band)` on the staggered
fine frame at tick zero. For a frame supplied in original coarse
momentum units use `start`, which forms 16P + 7J. The package interface
uses eight fine ticks per block and the existing [0, 0.1] eV exact band
policy. Its integer denominator is 1024 × 2⁵⁹ × lcm(1032,16383,14339).
The boundary commits to the reference numerator and reduced band.
The receipt commits to parent and child, full schedule and nine cross
energies. BLAKE2b-256 with the same personalization prefixes these
two encodings with ASCII state and receipt respectively. Signed
integers use the sign and length encoding of blocks._integer. Verify
by whole-block replay and undo by inverse steps followed by verification.
The module-level apply_block is the arbitrary-length reference check,
without a receipt. All use the same Frame.step and cross energy.
The native experiment returns an endpoint, never a block receipt.

## Erratum 2026-12-30

For law 15 (0x434D000E), use these integer operations for the continuous
expressions above. They specify the existing transition. The
[BE comparison](../../runs/2026-12-30_be.md) records how alternative
rounding orders changed the kicks. Let Q = 2³² and F = 2⁴⁰.
For signed n and positive m, take (q,u) = divmod(n,m) with 0 ≤ u < m.
N(n,m) is q+1 if 2u > m or if 2u = m and q is odd. Otherwise it is q.
This rounds to nearest with ties to even, including negative inputs.
Use exact integer products throughout.

1. **Candidate graph.** For every pair e = (i,j) with i < j in the
   local stencil, set dₖ = ((xᵢₖ − xⱼₖ + box/2) mod box) − box/2.
   Include e exactly when d·d ≤ (2Q+1)². Test this before taking
   r = isqrt(d·d). Keep coincident sites and pairs at or beyond their
   own switch-off in this graph. At or past switch-off all four radial
   entries are zero. Cₑ is the union of both endpoint stars, including
   e once. Use every candidate in forming these sets, even with zero
   attraction or an all-zero radial row. Put Zₑ = Σₕ∈Cₑ Aₕ² and
   Sₑ = isqrt(Zₑ). The energy share in Q40 is Rₑ − N(Aₑ²,Sₑ), with
   the quotient defined as zero for Sₑ = 0. A null edge contributes
   zero yet its Z can change the branch in rule 2. Bond display has
   no role in this test.

2. **Response.** If Aₑ = 0 set Bₑ = 0. Otherwise compute
   Tₑ = N(F Aₑ,Sₑ). Take the shortcut Bₑ = Tₑ exactly when Zₕ = Zₑ
   for all h in Cₑ (compare the exact squares). In every other
   positive-attraction case use

       Bₑ = 2 Tₑ − Σₕ∈Cₑ N(F Aₑ Aₕ², Sₕ Zₕ).

   Double the rounded Tₑ. Round each summand separately, using Sₕ Zₕ
   as the denominator. All these denominators are positive
   because each Cₕ contains e. Zero numerators are harmless.

3. **Radial slope and projection.** Multiply the two integer Hermite
   slopes per knot interval by 200 to obtain D_R and D_A in Q40 per Å.
   Compute Lₑ = D_R − N(Bₑ D_A,F) before projecting. Keep D_R even
   when Aₑ = 0. If r > 0, add N(−Lₑ dₖ,4096 r) to Jᵢₖ and subtract
   that same integer from Jⱼₖ, for each axis k. At r = 0 suppress
   only this pair's vector. Its energy and graph membership remain.
   The rounding in Lₑ and the rounding of each component are separate.

For a boundary check, put N,N,N,H on the x axis at
(0,4724464503,9878425258,−8589934593) modulo 16Q. The last site
contributes a null NH edge at the inclusive limit. J₀ₓ is −2831426207.
Move H one Q32 unit farther out and J₀ₓ is −2831426208. Adding one
Q32 unit in y instead also removes the edge, despite the unchanged
floor radius. All three configurations have the same potential.
The frozen BE oracle and its original results remain as published.

## Thermal measurement

The [registration](../../runs/2026-12-30_rm23_REGISTRATION.md)
fixes launch seeds, proposal temperatures, observation and the decision.
The new sampler in `simtheory.qct` follows RM-15 in relative coordinates.
Position sampling is uniform in a ball times the radial Boltzmann weight.
For equal-mass partners a Gaussian relative velocity with reduced mass
m/2 is equivalent to two independent Gaussian velocities projected to
zero translation. The flux energy has shape 2, the internal kinetic
energy shape 3/2. Thus changing the temperature from P to T gives an
exact kinetic density ratio (P/T)^(7/2) exp[−δ(E+K)], with
δ=(1/T−1/P)/kB and kB=8.617333262145×10⁻⁵ eV/K from RM-15.
The remaining radial factor exp[−δ(V+Dₑ+10⁻⁶ eV)] has an unknown
normalization, estimated by its sample mean. The slack ensures a valid
rejection envelope through interpolation. It cancels in the ratio.
Reweight latent energies before integer rounding. No high-energy
threshold discards low-energy draws. The finite-sample ratio can be
biased. Inspect weight concentration and the normalization diagnostic.
The reused samples correlate all three temperatures in a channel.

[Baulch et al. (2005), Table 4.1](https://doi.org/10.1063/1.1748524)
([PDF](https://academicweb.nd.edu/~powers/ame.60636/baulch2005.pdf))
give the following forward fits in cm³ molecule⁻¹ s⁻¹ with T in K.

| Channel | Reference | Range | Reported log₁₀ uncertainty |
|---|---|---|---|
| 6, O + N₂ → NO + N, p. 777 | 3.0×10⁻¹⁰ exp(−38400/T) | 1700–4000 K | ±0.15 |
| 7, N + O₂ → NO + O, p. 785 | 9.7×10⁻¹⁵ T^1.01 exp(−3120/T) | 280–5000 K | ±0.2 through 1500 K, rising to ±0.5 at 5000 K |

Here 6 and 7 are new launch cases. They are distinct from the old
hydrogen channel numbers. Both fits cover the target temperatures.
The slope uses all three ln k₆ against reciprocal temperature.
No partial credit changes the [run decision](../../runs/2026-12-30_rm23.md).
A rate comparison tests rearrangement on this classical surface.
It cannot validate a combustion mechanism, electronic state populations,
absolute NO yield in a flame, or a hypothesis about the universe.
