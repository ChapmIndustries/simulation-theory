# XB-9d | Does a finite turning pulse escape after the current stops?

IB, 27 December 2026. Base 0d8b73636689591cdb4a0afcdff2a8f570508d6d.
Freeze these bytes by SHA-256 before any new pulse, control, test or mutant.
Check that pin at entry. Run the full experiment once, sequentially on one CPU.
No sampling, exclusions, window changes, retuning or best-of attempts.

## Question and prior knowledge

XB-9c stays FAIL. Its continuous source, including the first 39 crossings,
is known. The IB diagnostic found work dominated by the coherent overlap
of transverse E with the subtracted longitudinal current at the boundaries.
A locally quiet ring cannot switch off that overlap. Stop the physical
current everywhere. Its projection then vanishes identically, and static
charge still requires removing longitudinal E. Neither zero work nor
exact balance is the forecast. Test a previously unmeasured finite pulse,
its spectral concentration, amount transported by a deadline and flight
time. This does not repeat the steady-driving test or change its cap.

## Prescribed source, units and weak window

Use the XB-9c gauge A one-way Radiator (rule 0x52500008, phase order 16,
unit magnetic bias), integer packet(16,angles(1,16)), launch norm
1099510193681, pinned beta=-rho(0), zero excess fields. Compute exactly
N=39 transitions (nearest integer to two periods P=19.7378021).
Use a centred 128 square for the integer source. Require native audits,
frozen links, constant normalized K, exact support/work and ledger, zero
outer two layers and no wrap. At most 8+39=47 cells from the centre are
needed. Emit the SHA-256 of k,re,field,support,total at t=0..39 in that
order, one ASCII space-separated decimal coefficient vector plus LF per line.
Observe j_s=J_native(s)/4 by the contract's 112-bit embedding. Centre
on a 544 square for the response. Preserve every crossing. After s=39
clamp the charge where it is, J=0 everywhere, with no field reset.
This is an external drive, not a new integer contract. All floating point
quantities are observer calculations. No feedback into any ledger state.

Advance a separate zero-initialized binary64 receiver for each mobile
q in (1/128, 3/128, 4/128). Use J_s=q j_s and scale charge and beta
together. Use the excess fields only. On every slice including the drive
require max over the grid of |b| and of each |E_i|/2 <= 0.01, in units
of the bias. The factor 2 matches electric and magnetic energy weights.
Apply this ceiling also to both controls below. Out of range means FAIL,
with the exponent gate ineligible. Do not drop a charge. This tests weak
response amplitude with the bias fixed, not the small-bias continuum
limit. The one-way equations are exactly linear at every amplitude.

Evolution on the periodic receiver uses nearest neighbours only, with
C forward curl, C* its transpose and div backward divergence.

    b_s = b_(s-1) - C E_(s-1)/4
    E_s = E_(s-1) + C* b_s - J_s

Continue to T=256. The physical stencil has margin since 8+256+2 < 272.
Check the two outer physical layers. Global Fourier operations below
are readouts. Projected tails can extend to the seam.

## Prediction from current alone

Compute the full two-dimensional, unnormalized spatial FFT for the unit
source j. For k != 0 use lambda = 4 sum_i sin^2(k_i/2),
omega = acos(1-lambda/8), A = sum_(s=1..N) exp(-i omega s) FFT(C j_s).
Define h_* = sum |A|^2/(2 lambda L^2), L=544, omitting the zero mode.
Let h_band be the same sum restricted to |omega/(2 pi)-1/P| <= 1/N,
the rectangular drive's first-zero half-width. Pair both signs of k.
Use this source-only calculation before measuring the outgoing receiver.
Predict H_* = q^2 h_* at release. Never obtain one measured flux from
another. A second source-only sum uses j_bar = (sum j_s)/N for every
driven step. It has identical integrated current, final density and
static field, and the same rectangular switching times, with the turning
variation removed. It is a control on temporal structure, not a walker.

Derivation. Eliminating E gives B_(s+1) = (2-lambda/4) B_s - B_(s-1)
+ FFT(C J_s)/4 with B_0=B_1=0. Thus B_(s+1)-exp(-i omega) B_s obeys
a first-order recurrence with multiplier exp(i omega). At release,
C E_N=4(b_N-b_(N+1)). In the transverse energy, each paired mode gives
8/lambda times the squared recurrence amplitude with the Parseval factor.
Opposite k cancel the imaginary cross term. This proves the normalization
but does not determine band dominance, capture fraction or transit lag.

Expect the two-turn beat to dominate despite a sudden start and stop.
Require h_* > 1e-4, h_band/h_* >= 0.50 and the mean-current control's
band energy <= 0.10 h_band. These are predictions. Also run the
mean-current receiver at q=4/128, requiring a match of its full release
H_T to q^2 times its own source sum, and matching endpoint charge,
longitudinal and harmonic fields to the largest turning load.

## Null and measurement

Run a nonempty, purely longitudinal null at q=4/128. Use
J_s = q grad(delta_origin)/(4N) for s=1..N, then zero. This brings
q/4 from each axial neighbour to the origin with opposite charges
pinned at the initial sites. Require final max |rho+beta| >= 0.99 q,
H_L >= 0.1 q^2, and |H_T| at release, peak absolute cumulative signed
flux at each radius and final |H_T| <= 1e-9 q^2 each. Also require
max |b| and |E_T,i| <= 1e-10 q throughout the free null.
Zeroing every channel cannot pass.

At release compute E_T=C* (C C*)^+ C E, E_L=grad phi with
-div grad phi=-div E and zero-mean phi, E_0=mean E separately.
Keep E_L and E_0 fixed through the coast, using E_T=E-E_L-E_0
and recheck the projection at T. Never include mixed electric energy,
bias or the static components in the flux. Use the following sum of
face energies, including half weights for edges shared across the cut.

    h_p = sum_edges E_T^2 / 4 + 2 b_p^2 - b_p (C E_T)_p / 2
    M = (E_T(s-1)+E_T(s))/2
    F_x(p) = M_y(p+x) [b_s(p)+b_s(p+x)]/2
    F_y(p) = -M_x(p+y) [b_s(p)+b_s(p+y)]/2

Use the XB-9c orientation and opposite signs on left and bottom. For
each centred square of faces [-R,R)^2, R=52,68, sum all 8R outward
edge contributions over s=40..256 inclusive. No clipping, offsets,
peak search or retiming. At release all physical fields lie inside
the inner cut. The static subtraction can leave exterior E_T there.

## Prospective transport gates

For all three turning loads and both radii require each cumulative side
total strictly positive and 0.90 <= I_R/H_* <= 1.01 at T. Require
|I52-I68| <= 0.05 H_* independently. Require the first discrete time
at which the signed cumulative flux reaches H_*/2 to exist on both
squares and the outer minus inner times to lie in [28,52] ticks.
Do not replace first passage by a maximum or the halfway point of
the observed total. Predict near-complete escape because the last
long-wave arrival at the far corner is about 39 + 2 sqrt(2) 68 = 231.
The beat group speed is near 0.48 cell/tick from the dispersion above.
The axial to diagonal transit estimates are roughly 33 to 47 ticks,
with several ticks allowed for finite bandwidth, angular weighting and
lattice sampling. Slow or trapped content, projected starting tails
and switch transients could defeat these budgets.

Only within the weak window require each measured I_R/q^2 to agree
with that of the highest q to 1e-9 relative and the unweighted
least-squares slope of ln I_R against ln q to differ from 2 by at
most 1e-8. This is a correlated implementation check on a common
source. Even a PASS would establish only finite-radius, finite-time
transport for this clamped drive. No deduction of steady far-field
power, spontaneous emission, damping, backreaction or universality.

## Audits and decision

On all receivers enforce finiteness, continuity against the prescribed
charge history, Gauss, physical guard, zero net b, and global field
energy plus accumulated midpoint work. Check E,b of all driven turning
slices against embedded native fields. Check the split at release and
end (reconstruction, div T, curl L, mean T and L, energy partition),
fixed static components, and every free step's square and annular
balance. Require global transverse energy to stay at its release value
on the coast. Absolute tolerance 1e-9 q for linear residuals, 1e-9 q^2
for all energy residuals including the source normalization. Any
nonfinite, guard, exact or numerical audit failure invalidates the run,
with no PASS and no replacement. Otherwise report the conjunction as
PASS or FAIL. Keep every component and both controls. No IBM services.

Record raw streams, pins, and run one-core environment. After the main
decision run deterministic tests and at least 12 individual mutations
against miniature or synthetic clean controls. Credit only explicitly
failed audits or changed decisions, never crashes. Include source,
projection, stagger, timing, scaling and null faults. These checks are
reported separately and cannot rescue a failed forecast.
