# XB-6 | Does turning the wave change its rhythm?

CA · 2026-12-26 · base 8f21374b8721f297a7c716db4b16cdb37585a63c

Freeze these UTF-8 LF bytes locally and record SHA-256 before any XB-6
trajectory, time-series fit, test or mutant. Check the hash on entry.
The design used the published XB-5 observations and analytic eigenvalues
of candidate modes only. No XB-6 time traces entered case selection.

## Physical experiment

Use the unmodified RationalPhaseWalk v0.3 Light.start and Light.step,
rule 0x52500003, identity frames, p=44, q=0, n=s²/64, g=355/904,
periodic mesh, carrier i^(x-y)(1,-i,1,-i), H and link angles initially
zero. Use exact integer states. Pulse and applied currents have zero
backward divergence by construction. The background is uniform -n.
Compare FULL, FEEDBACK_OFF and PHASE_OFF on identical inputs in every
case. The second suppresses the applied walk current only. The third
removes the phase kick, so the measured current must vanish identically.
Both must have identical E and H at every slice, including the packet,
and zero walk work. Each full history must differ from its controls.
Require magnetic response in every row and nonzero walk current at least
once in each of the first two modes. Require exact local Gauss and
continuity, norm, flux, phase constraints, both Yee steps, streaming
balance and signed energy on every transition under the production
checks. Twice the staggered field energy plus cumulative signed work
sum((E+E') dot (J_connected+S)) must equal initial sum(E²) exactly.
This includes the generator. The support can exchange momentum.

### Free 2D waves

Each starts from an integer plaquette pattern
P(x,y)=round_even(2^32 cos(kx x+ky y)). Set pulse=curl* P at the
link tails, i.e. (P-P_down,P_left-P), in units 2^-44. Use the entire
rectangular grid, no quotient, s=2, 64 steps, no external drive.
The pattern selects a transverse input. Allow the walk to create a
longitudinal field. Record the RMS longitudinal/transverse ratio at k.
k is in radians per Cartesian cell. Frequencies below are rad/tick.

| ID | W,H | k | full | either control | continuum |
|---|---|---|---:|---:|---:|
| X40 | 40,4 | (pi/20,0) | .111399019 | .078479234 | .136122426 |
| X4 | 4,4 | (pi/2,0) | .717128699 | .722734248 | .793228269 |
| NE | 8,16 | (pi/4,pi/8) | .461528003 | .432915316 | .452908957 |
| SE | 8,16 | (pi/4,-pi/8) | .471044731 | .432915316 | .452908957 |

NE and SE have the same |k| and vacuum frequency. The predicted split
SE minus NE is +.009516729 rad/tick, about 2.06% of NE. Require the
measured split within 5% of that difference. This isolates sensitivity
to reflection of the wave relative to the directional walk. The scalar
continuum comparison sqrt(wp²+|k|²/4), wp=acos((1+sqrt(1-gn))/2),
uses the responding uniform polarization and c=1/2. It is descriptive.
The two coin pairs distinguish (1,1) and (1,-1). Some untested modes,
e.g. s=2, k=(pi/6,0), have growing linear solutions. Select stable
injected poles prospectively. No all-grid stability claim.

### Exact discrete tangent and branch

Take the smooth phase limit before differentiation. At fixed resolution
the staircase has no useful derivative at zero. Divide both pairs by
their free carrier including their own temporal eigenphase. Write a+i b
for fractional channel deviations. Fourier transform the real and
imaginary fields separately, using exp(i k dot x) for synthesis.
In each pair define two coin outputs (components ordered x,y)

    p = ((ax+ay)-(bx-by), (ax+ay)+(bx-by))/2
    q = ((bx+by)+(ax-ay), (bx+by)-(ax-ay))/2.

These follow from the first fractional output having weights
(1+i,1-i)/2 and the second their conjugates. Put h=exp(i k)
componentwise, D=(1-1/hy,1/hx-1), K E=(hx-1)Ey-(hy-1)Ex.
In tail coordinates one full tick M acts on 13 components as

    theta' = theta - g E
    a+' = p+ / h             b+' = (q+ + theta') / h
    a-' = h p-               b-' = h q- - theta'
    J' = n (p+ - h p-) / 2
    H' = H - K E / 4         E' = E + D H' - J'.

The shift on reverse departures in J' is essential. The new kick
affects later interference. Use det(zI-M)=0 with z=exp(i w). Select
the unique unit-circle positive frequency within .0002 of each tabulated
full value. These are the strong transverse lines. Controls give
w=2 asin(sqrt(sin²(kx/2)+sin²(ky/2))/2). Score unrounded predictions.

Equivalent scalar evaluation for the full poles uses T(a,b)=
(-2sin(b/2),2sin(a/2)), C=cos((kx-ky)/2), sigma=+1,-1,
X_sigma=cos(w+sigma(kx+ky)/2), Q_sigma=4X_sigma²-4C X_sigma+2C²-2,
V_sigma=T(w+sigma kx,w+sigma ky). With link phases centered, eliminating
the two coin pairs and H gives

    det[-4 sin²(w/2) I + T(k) T(k)^T /4
        - (gn/4) sum_sigma V_sigma V_sigma^T / Q_sigma] = 0.

Use a sign bracket of half-width .0002 around each rounded full entry
and check against M. No Q singularity is part of these brackets.

### Spectral measurement and SX P1

For each free history, take the complex Fourier coefficient of the two
electric components at the injected k, project onto D by Hermitian
inner product, divide by the initial projection and use the real part.
For the x+y stripes below this reduces to the cosine projection of Ex.
Define the analytic reference L by the identical readout on M^t with
E0=D, all other components zero, or its equivalent real recurrence.
For controls use vacuum evolution with the same H0. Include every slice
0..N with no taper or smoothing. All modes of the linear initial-value
problem enter the analytic series, including any weak lines.

Use one blind matrix-pencil estimator F for both signals. With m=N/2
form H0[i,j]=y[i+j], H1[i,j]=y[i+j+1], i=0..m-1, j=0..m. Keep the
H0 singular values above .001 times the largest. With truncated SVD
U S V^T, take eigenvalues of U^T H1 V S^-1. Least-squares fit all
those powers z^t to y over the whole window. Select the largest
absolute fitted coefficient among positive angles in [.02,1.2],
ties to lower angle. Require modulus within .01 of unity, coefficient
at least .1, and relative reconstruction RMS <=.02 for both traces.
Reject empty, nonfinite or missing signals. No k or predicted frequency
enters F. Use float64 or better for offline diagnostics only.

Two gates apply to every free row including controls and both amplitudes.
Require both F(actual) and F(L) within .5% of the discrete pole.
In addition, require F(actual) inside the closed interval
[.9995 F(L),1.0005 F(L)]. Compute and record these finite-window
predictions before processing the contract runs. They are fixed by
the formula above, independently of measured values. All fractional
errors use the absolute prediction as denominator.

## Packet speed

Use the exact x+y stripe of v0.3 on 128 by 128, s=2, 64 ticks. In
r=x+y coordinates take X=r-24, k_j=2 pi j/128 for j=4..12, weights
binom(8,j-4)/256. Let C,S be the corresponding weighted sums of
cos(k_j X), sin(k_j X). The central k0=pi/8 has w=.301584813,
above wp=.111179189. Make three transverse additions to Ex with
opposite Ey, rounding each once to nearest even in pulse units.
At genesis use 2^30 C. At arrivals 5 and 10 use applied currents
-2^31 S and +2^30 C respectively, zero otherwise. Ampere subtracts
the applied currents. In positive spatial Fourier bins the three
electric increments have weights 1,-2i,-1. The reverse component
has a double zero at w*5=pi/2. Reuse the launch for the controls.

For kx=ky=k the transverse block reduces with u=2cos(w), c=cos(k) to

    P=(u-1-c)(u²-4+4c²)+gn c u=0.

Use the XB-5 slow light root at k0. Along the unit normal the speed
is -P_c sin(k0)/(2 sqrt(2) sin(w) P_u) = .468884843 cells/tick.
In vacuum it is sin(k0)/(2 sqrt(2) sin(w)) = .495126426.
On every slice 14..64 compute Z=sum_r Ex(r)² exp(2 pi i r/128)
divided by sum_r Ex(r)². Require |Z|>=.70 throughout. Unwrap its
phase by shortest increments, multiply by 128/(2 pi sqrt(2)), fit
position against tick by ordinary least squares with intercept.
Gate signed speed within 3% in each mode. Require positive speed and
a slower connected packet than the controls. Use all r, with no
frequency mask, group-delay subtraction or model-based tracking.

## SX P2 | Pulse size and link resolution

Repeat XB-5 (s,W,m)=(2,16,1),(3,24,1) with the exact stripe, no
drive, 80 ticks. Use Ex pulse A=round_even(2^32 cos(2 pi r/W))
and then 2 A, Ey opposite. Double the integers after rounding.
Full poles are .301584813 and .253150166, controls .276782025 and
.184854997. Score all modes as above. In the connected runs also
compute a smooth nonlinear counterpart S on the same initial integers,
changing only the link response to exp(i theta) in offline analysis.

For the EN pair let X=Re(A conj B), Y=Im(A conj B), Z=(|A|²-|B|²)/2
in physical coin amplitudes. For WS use negative X,Z and unchanged Y
at r+1. Initially (0,1,0). With T+ f(r)=f(r-1), T- f(r)=f(r+1),
d=-theta_x and physical Ex=e, H=b, the smooth recurrence is

    d'=d+g e
    X±'=T±(-Z± cos(2d') + Y± sin(2d'))
    Y±'=T±( Z± sin(2d') + Y± cos(2d'))
    Z±'=T± X±
    j'=n(X+ + X-)/4
    b'=b+(e(r+1)-e(r))/2
    e'=e+b'-b'(r-1)-j'.

Linearize with X±'=T±(-Z±+2d') and Y=1. For normalized projected
traces, report RMS(S-L), RMS(actual-S) and RMS(actual-L). Also
report the signed frequency differences F(S)-F(L), F(actual)-F(S).
They add to F(actual)-F(L). RMS magnitudes need not add.

Under reversal only Y is even in this stripe. Thus the leading smooth
waveform correction is cubic (8 times for double pulse), or quadratic
after normalization (4 times). Gate the normalized RMS(S-L) ratio in
[3.8,4.2] on both rows. A regular spectral estimate also has a leading
quadratic smooth shift unless the coefficient cancels. In contrast
the fixed absolute per-kick phase error is bounded by
3^-17 + (2/3) sum_{j=6..17} 3^(-3j). Its relative envelope halves
on doubling in linear response over a fixed window. The realized
rounding residual can cancel or correlate, so report its ratio without
a monotonicity gate. Include ternary angle curvature in actual-S.

## Decision and replay

All stated gates are conjunctive. Require the full 24 standing and
three packet histories, 1,920 exact ticks, both scaling checks, all
controls and the split. No reranking cases or retuning gates after
measurement. Report failures. Require passing focused tests, at least
16 actual behavioral mutation kills and byte-identical XB-3, XB-4
and XB-5 stdout. Record SHA-256 of the registration and stdout.
Use Python 3.11+, the repository fast extra (NumPy), pytest for tests,
PYTHONPATH=src and single-thread BLAS. Run experiments/walk_light6.py
and experiments/walk_light6_mutants.py from the root.
