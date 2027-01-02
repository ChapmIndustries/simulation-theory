# RM-58 | Radiative capture by a formal H+/H− pair

RE, 2027-01-02d. Base 51818d773a725020d008c4926c6eca89dbb78ac6.
Freeze locally by SHA-256 after analytical prediction and before any
field preparation, test or trajectory. No external timestamp.
Use experiments/rm58.py. CPU cap 14,400 seconds including checks.

## Prediction

Use Å, ticks and eV. Gauss with one normalized token and field energy
g/2 times the squared normalized E gives the three-dimensional Green
tail 1/(4πr_cells). Thus κ = g a/(4π) = 343/(4π) eV Å for the attractive
potential −κ/r. Here g=49, a=7 and c=a/2 from ChemistryEM3D. The relative
coordinate of two equal H masses has μ=M_H Q²/(4U)=8256. K=μv²/2.
Use the coherent dipole of opposite charges. Its power is γ|r''|²,
γ=0.96·2κ/(3c³)=0.96·4/(3π). This extrapolates the RM-50 pulse calibration.

For excess E>0 at infinity, v∞=sqrt(2E/μ), h=ρv∞, z=2Eρ/κ,
e=sqrt(1+z²), p=μh²/κ, α=π−atan(z). On the unperturbed hyperbola
r=p/(1+e cos θ), dt=r² dθ/h and |r''|=κ/(μr²). Integrating power from
−α to α therefore gives

    L = γ(κ/μ)^4 [(3+z²)α+3z] / h^5.

The bracket is the integral of (1+e cos θ)². Use the unique root L=E,
capture for L>E, σ=πρ_m². As z approaches zero the bracket tends to 3π,
so ρ_m scales as E^(−7/10) and σ as E^(−7/5). See Barabanov et al.,
https://arxiv.org/pdf/2204.10860, §2 eqs. 7–16 and the Kramers discussion.
The semiclassical Kramers cross section is a different prediction.

| E (µeV) | ρ_m (Å) | r_min (Å) | σ (Å²) |
|---:|---:|---:|---:|
| 32 | 1220.627075012 | 1.746750 | 4680754.576 |
| 64 | 751.384313700 | 1.323789 | 1773675.313 |
| 128 | 462.531497484 | 1.003243 | 672097.838 |

Predicted log-log slope −1.399998978. The Coulomb fractions of L between
the incoming and outgoing 6 Å crossings are 0.98252, 0.99153, 0.99586
at these roots. Keep the **infinite** predictions. Every predicted
periapsis lies below one cell. The HH switch, self fields and smearing can
invalidate the comparison.

## Launch and observable

Use unchanged 0x454D000B with 32 substeps, labels (+1,−1), no bias or
bath and a periodic 96 cube. Keep the production HH interaction. The
mesh does not provide infinity. Specify the scattering channel using two
isolated cell-centred ions at rest on the infinite lattice. The cell
centre minimizes trilinear cloud self energy. Its pair reference is

    H∞ = 49 ∫₀^∞ [exp(−2t)(I₀(2t)+I₁(2t))/2]^3 dt
       ≈ 4.410469756235482 eV.

This is the zero-separation lattice Green integral with a cos²(k/2)
factor per direction from the half-cell weights. Use the quoted decimal
as a rational. Place the ions symmetrically along x, 6 Å apart in the
central cell. Choose opposite synchronous momenta with transverse energy
E(ρ/6)², inward radial component solving H_closed(0)=H∞+E to 1 neV.
Record achieved energy and momentum. This preserves the incoming angular
momentum tag and accounts for the actual prepared field. A continuum
kinetic offset κ/6 would not set this excess on the mesh. The large
impact labels are asymptotic, never offsets on the torus.

Prepare the electric field by longitudinal projection of a compact
link seed with the required divergence, removing its DC to rounding.
Use a local periodic Poisson relaxation and integer curl corrections.
Include the co-moving magnetostatic B at launch to suppress a spurious
switch-on pulse. Use the transverse-current solution curl+ (−Δ)^−1 J
with J estimated from symmetric free drift at instantaneous momentum.
Never pass a diagnostic back to the update. Use only integer fields
and exact rational accounts. Verify the accelerated path against the
scalar law. Check every step for exact charge, continuity, both Gauss
constraints including forward div B=0, work and total momentum including
support. Check direct energy and momentum at both ends. Use the contract
band 0.1 eV and report actual peak drift. Any invariant violation voids
the trajectory. No balancing term.

Stop on the first return to at least 6 Å after entry, or censor at tick
720. Measure free-field energy D in the same staggered quadratic form as
the ledger, applied to E minus its instantaneous electrostatic and DC
part and B minus its co-moving part. Use the same preparation at both
ends, retaining the evolving DC in the subtracted background. The
difference fields contain neither charge nor magnetic divergence.
Classify C iff D_end−D_start > nominal E, else S. This tests radiation
loss on the first pass. A near-threshold bound pair can return to 6 Å.
Do not infer a permanent molecule from C. Report sensitivity to signed
closed drift and to box size. Finite-volume returns and imperfect
near-field subtraction are possible. Score neither a fitted Larmor
integral on the trajectory nor a turning point as emitted energy.

## Deterministic grid and decision

Seeds 5801 and 5802 denote fixed transverse directions (3,4)/5 and
(5,12)/13 in yz. No random draws. Use both at every E. Let q=ρ/ρ_m
using the table's rounded ρ. Probe q=0, 1/6, 1/3, 1/2, 2/3, 5/6, 1,
5/4 (share the head-on trajectory). Bisect each observed C/S or S/C
transition four times. With no transition, bisect the first interval
toward zero for all S or the last toward 5/4 for all C four times,
following any discovered transition. No extrapolation. Keep censored
or nonmonotone grids as failures. For a larger-volume diagnostic repeat
the 5801 final bracketing endpoints at n=144, or q=0,1 if unbracketed.
These checks cannot rescue a failed primary gate.

Require a strictly positive last C and first S with one monotone
transition for each primary grid. For each E take the enclosing bracket
across seeds. **Both** endpoints must be within a factor 1.5 of the
prediction at **every** energy. Fit ordinary least squares of log σ
against log E using geometric midpoints of the enclosing brackets.
Require absolute slope error at most 25% of the predicted magnitude.
Report slope bounds from endpoints too. Missing boundaries mean no
three-energy exponent and no pass. Separate validation of the energy
accounts from the two physics gates. Deliver the complete summary with
trace hashes. No change of law or post-measurement recalibration.
