# RM-42 | Biased ion capture, matter clock, absorbing edges and planar radiation

LC, 2027-01-01. Base 2f767ae5e748753e37160d61c29568ce02d87796.
Freeze this file locally by SHA-256 before any test, preparation or trajectory.
Known prior results are those in [RM-40](2027-01-01_rm40.md) including the
coarse periodic control. No pilot or parameter search. Budget 14,400 CPU s
including checks. Report invalidations and repairs. No replacement cases.
An incomplete panel cannot pass.

## Prospective panel

Reuse the [RM-40](2027-01-01_rm40_REGISTRATION.md) m=1 low biased live pair,
7 Å grid, field tick 1, same charge, current, static reference, kick rounding,
HH potential, labels, initial separation 109/64 Å, saddle and detector (24).
For each n in 768, 1152, 1536 relax the static periodic field by 6n sweeps.
Keep the actual prepared k and nearest synchronous momentum at 0.350 meV
above that box's saddle. Switch on the absorber only for evolution.
Cross all three n with S in 16,32,64 equal molecular substeps per field
tick. Use integer p in units 1/(2S), Verlet half impulses as in SUBCYCLE32,
drift denominator 2 S² mass, cap floor(Q/S) per microstep. Retain both
passes and one committed field update. Do not modify production. Also rerun
the 768 periodic S=32 control and require its RM-40 trace hash.

Use an absorbing magnetic layer, width w=128 plaquettes per side. Hold B'=0
on the wrap cuts (last column and last row of plaquettes), insulating the
two edges, with the initial normal through-links fixed. For physical
plaquettes let d=min(i,j,n-2-i,n-2-j), λ=(max(0,w-d)/w)². For λ>0 take
B'=nearest_even(((4-λ)B-curl E)/(4+λ)). Else retain the exact inherited
B-round(curl E/4) update. Preserve Ampere, Gauss and continuity. This sponge
is dissipative, without any claim of perfect matching. Keep the measured
Faraday defect in local energy, exterior and support-momentum identities.
Separately integrate D=Σ λ(B'+B)² g/(2R²) from those local samples. The
cut does no work. Quote both raw drift and drift of K+V+Hfield+D, and
absorption at turn and end. Do not subtract detector flux from drift.

## Decision before measurement

- For every row require the RM-40 capture classification through tick 720
  (HH entry, inner turn then first outer, strict depth >0.175 meV,
  second inner, no return to saddle from first inner onward), preparation
  curl/R <1e-7, first outer in 87..720, positive signed perturbation
  fluence >0.350 meV there. Score the final tick before decrease if flat.
- Compare T and that first-turn fluence independently. Require strict
  max/min <1.05 across the nine cells and periodic control for each.
  Report ratios relative to absorbing 768/32 and spreads on both axes.
  Require peak absolute drift including the sink <0.0875 meV at every
  boundary, also for the periodic control where D=0. Show raw field-plus-
  matter changes separately. Retain sign, momentum including support,
  charge, kinetic work, field work, full and perturbation balance checks
  and the 0.1 eV live guard on the closed ledger. Require |pair loss − Phi|
  and |bare loss − full flux − inside change| <0.0875 meV at T and 720.
- Compare accelerated steps and sink to independent scalar small boxes
  at all three S. Require a positive sink on a small active layer and
  on at least the 768/32 run by tick 720. Use an additional source-free
  pulse with and without sponge to check energy removal. Do not infer
  robustness to late echoes from a window shorter than a round trip.
- All preceding checks required. Record trace hashes. Tests for the KF
  mutations are separate from the RM-42 decision. Run the specified globs
  before and after each isolated edit (nullglob for missing tests).
  Distinguish behaviourally equivalent changes from observable survivors.

## Independent power diagnostic, no fitted tolerance

Use the same 0..T emitted segment in each row. For each square-face
element sum the actual perturbation Poynting products over steps ending
at delay+1 through delay+T. Delay is nearest integer distance from the
source centre to that tangential electric sample divided by c=1/2.
Sum elements and divide by T. Also quote unshifted Phi(T)/T and field
excess/T. The aligned quantity approximates far-zone power, with residual
storage, grid dispersion and delay quantization. No timing optimization.

For the continuum dipole compare the mean over u in [0,T] of
P₂(u) = g/(8π c²) [integral_0^u J'(t) dt / sqrt(u-t)]².
Here g=49 eV, c=1/2 cell/tick, J is the integrated horizontal current,
minus the change of deposited separation in Å divided by 7 per tick.
Take J(0)=0 and J(k) the k-th committed interval current for k>=1.
Interpolate linearly. Integrate each slope with exact square-root
weights and use 16 midpoint samples per tick for the outer mean.
Repeat at 32 for sensitivity. Floating point only in offline diagnostics.
Report measured/predicted and signed error. Expect the same scale, no
numerical agreement gate specified. No 3D instantaneous Larmor formula.
Source for the retarded kernel is Boito et al., arXiv:1809.07368,
Eqs. 43–44. The transverse projection has angular integral π. This
normalization recovers g Ω J_peak²/(16 c²) for a long sinusoid as in
[RM-39b](2027-01-01_rm39b_REGISTRATION.md).
