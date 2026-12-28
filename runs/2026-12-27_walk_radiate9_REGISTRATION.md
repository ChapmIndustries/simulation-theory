# XB-9 | Light from a turning walk and a return force

FA, 27 December 2026. Local research rule 0x52500008.
Base 2688319f0f1e4514d2fa229800e6a20cd03a5aea. Freeze these bytes by
SHA-256 before any new launch, trajectory, test, mutant or predicted
measurement. Require that digest at runner entry. No selection of windows,
gains, directions or cases after looking. Report the conjunction even
when a component fails. A broken exact invariant invalidates the run.

## What goes in

One 96 by 96 periodic square grid for both laws. Do all 124 hops, in
each gauge independently, in both modes at both fluxes. Use the rounded
XB-7 G packet exactly (packet(q,angles(1,q)) of the pinned Landau runner,
its 2^-20 rounding and ambiguity check), centred with coordinates
-q/2 through q/2-1 and zero outside. No tiling. Use this preparation
only before dynamics. Carry no measured wave or target period into the
transition. Here and below f is cycles per tick.

| Flux | XB-7 measured period T | XB-7 measured radius | Predicted dominant radiated f |
|---|---:|---:|---:|
| 1/16 | 19.7378021 | 1.226071 | 1/19.7378021 |
| 1/32 | 27.6335999 | 1.726918 | 1/27.6335999 |

Source of both forecasts is the G table and stdout in the 26 December
XB-7 note. Gauge A uses (0,x), gauge B uses (-y,0), in q-th turns,
with spinor transform z^(-xy), z=exp(2 pi i/q). The static bias is one
B count per face. Check both Wilson loops and the exact frame at every
slice, including seams. No plasma. Inject total mobile charge +4 and
fixed negative of the initial profile. Set electric E, magnetic excess b
and residual link potential a to zero. B=1+b. One-way has full current
and field evolution, but the walk reads only the bias. ON also reads a.
Neither has an external wave drive.

## Law and exact checks

Use arbitrary integer coefficients modulo z^(q/2)+1. Do not feed rounded
probabilities, coefficient norms, trace averages or floating point back
to the law. Let N be total launch squared modulus (a rational integer
for this launch), D=N 4^t. The spinor divisor is sqrt(D). Each local
density or crossing is 4 times its exact squared modulus divided by D.
All formulas below use normalized quantities unless specified.

1. a' = a - E/4 and b' = b - curl E/4, using OLD E. Keep a unrounded.
   ON adds nearest integer a' to each bias link, ties to even. Compare
   real algebraic values by rigorous integer intervals, resolving ties
   exactly. This staircase is part of the law, with a dead zone of half
   a phase count, not a smooth vector potential. Check curl a'=b'.
2. Apply XB-7 G, raw sum of the four slots minus twice the slot, then
   the link shift with conjugate reverse and opposite arrival slot.
   Increase D by factor four. For each positive edge take the arriving
   W at its east head minus the arriving E at its tail in charge units,
   similarly S at the north head minus N at tail. This is J.
3. E'=E+curl* b'-J. Use CoupledBlock signs, positive edges at tails,
   plaquettes at lower left. Require exact norm, continuity, joint Gauss,
   zero net excess flux, Faraday, potential and Ampere pointwise where
   applicable. Both gauges must agree on all matter and field measurements
   and the ledger coefficient by coefficient. Only local or neighbour
   data steer the law. Totals check and observe it.

## Energy test and prediction

No Hamiltonian for this walk was supplied. Register the signed Floquet
proxy K = -Im <psi,U psi>, where U uses the links on the current slice
and psi is normalized. An eigenvalue exp(-i epsilon) contributes
sin(epsilon), monotone on the low band around zero. XB-7 prepared
positive phases, so this signed energy can be negative. Also report
1-Re <psi,U psi> as a nonnegative spectral excitation diagnostic.
Neither is a particle kinetic energy. Compare ON minus one-way change
in K at tick 124. Predict NEGATIVE at each flux (loss through emission),
strictly below -1e-9. This is falsifiable independently of the ledger.
Require the exact one-way K to stay fixed. Require an ON link change,
then a difference in charge density and in E relative to one-way, each
with peak absolute difference above 1e-9. Report first differences.

Use the staggered field energy H = sum(E^2 + 4 B^2 - B curl E)/2.
The uniform term is 2 times the area, the cross terms sum to zero.
Use W = sum J dot (E+E')/2 for work returned by the field. For each
step form the support exchange from two independent local terms,
W minus L, where L = -Im <psi,(U'-U) psi> using the OLD spinor and
the changed transport links only. Accumulate from zero. Check exactly

    H' - H = -W
    K' - K = L
    K' + H' + support' = K_initial + H_initial

on every tick. Recompute field energy from the slice and walker energy
from the hop overlap (U' commutes with itself). No support from a measured
total drift. This is an open model with explicitly priced phase switches
and current supply. It would take further evidence to attribute emitted
energy to loss of orbital motion. Record final accounts separately.

## Where and when to look

Observe B excess at the four cardinal nodes at radius R=24 in E,N,W,S
order. Average the four touching faces. Average the two incident links
per component for node E and J. E_t is at integer time, b_t a half tick
earlier. For flux use (E_t+E_(t-1))/2 and b_t. The late window is
ticks 57 through 124 inclusive. No subtraction of a control waveform.

* Long waves at 1/2 cell per tick predict first detectable arrival at
  2R=48. Define amplitude as RMS of the four b probes at tick t.
  Take the FIRST of two consecutive ticks reaching at least 1/4 of
  the RMS amplitude of the late window. Allow 40..56 for source
  extent, staggering and dispersion. Also measure R=16 the same way
  with the same late window, predict 32 within 8 ticks and require the
  outer delay in 8..24. Report the first literal nonzero separately.
  A radius-one stencil has precursors. From the square initial support,
  b_1=0 and b_2=curl J_1/4, no touching face at R may be nonzero
  before R-q/2+1 (or tick 2 if later). Check this exact zero bound.
* Expect outward energy flow, with mean Ey b positive east, negative
  west, mean Ex b negative north, positive south. Require all four
  strict signs. Expect opposite magnetic signs across the source.
  Require mean-removed Pearson correlation below -0.5 for both opposite
  pairs over the late window. Require late RMS b > 1e-7, and RMS of
  both components of local J pooled over those nodes (sum components'
  squares before averaging nodes and time) below 1% of RMS b. These
  reject a silent or locally driven probe. R is a finite propagation
  test about two wavelengths away. No asymptotic far-zone claim.
* For frequency, subtract each late probe mean, apply a symmetric Hann,
  sum squared DFT moduli over all four b records on the 8192-point
  zero-padded real FFT grid. Search ALL bins 1..4096 including Nyquist,
  first maximum wins. Require |f T - 1| <= 0.08 in each mode. Padding
  interpolates a short record and adds no independent cycles.
* Check the source also turns. Use all 125 ordinary charge centroids
  on coordinates -48..47, fit c_(t+1)=u c_t+v by complex least squares,
  radius = mean |c-v/(1-u)|, frequency = |arg u|/(2 pi).
  Require |f T-1| <= 0.08, mean radius within 25% of XB-7, at least
  three net turns in absolute value from summed principal angular
  increments, no individual increment reaching pi/2 in magnitude,
  and maximum mass on x=-48 or y=-48 below 1%. Report both modes.

Use ordinary floating point only in preparation and diagnostics. Require
finite observations. The full prediction passes only if every stated
requirement holds in both sizes, modes and gauges. Separately report
radiation, return path and damping. A failure is retained even if a
plausible lattice explanation exists. Include worked small examples,
negative tests, a local independent calculation and >=16 changed
behaviours tested against observations. Preserve the old experiments.
