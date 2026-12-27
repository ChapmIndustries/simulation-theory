# DB | Why two mirror-image light waves oscillate at different rates

PASS. The walk pairs east with north and west with south. Mirroring a wave across a horizontal axis changes how the wave meets those pairs, so the two waves can oscillate at different rates. At both densities, the calculation predicted which wave would oscillate faster and which pairs would tie. When we switched off the plasma response, the mirror differences vanished to numerical precision.

[Plan](2026-12-26_walk_light_chiral_REGISTRATION.md) ·
[Experiment](../experiments/walk_light_chiral.py) ·
[Exact translation reduction](../src/simtheory/walk_light_cyclic.py) ·
[Tests](../tests/test_walk_light_chiral.py) ·
[Mutants](../experiments/walk_light_chiral_mutants.py)

## Connecting this test to XB-6

The (4,2) and (4,-2) bins on the 32-square reproduce the wavevectors
of NE and SE in [XB-6](2026-12-26_walk_light6.md), namely (pi/4,±pi/8).
With n=4/64, define the signed difference as SE minus NE. The analytic
normal-mode frequencies are 0.461528003 and 0.471044731 rad/tick.
Their difference, computed before rounding, is +0.009516729.
With the phase kick disabled, both frequencies reduce to 0.432915316.

A standing pulse excites several lines. A fit to just 65 samples can
merge some weak lines with a stronger one. This matters most for NE.
We applied both fits to the same field records. Only the singular-value
cutoff used to count resolvable components changed. All entries below
are in rad/tick.

| Relative cutoff | Fit to all modes of the linear model | Fit to integer history | Absolute difference |
|---|---:|---:|---:|
| 0.001, original XB-6 | +0.009424699 | +0.009424671 | 2.82e-08 |
| 0.0001, registered DB | +0.009516759 | +0.009516727 | 3.17e-08 |

The first row recovers the published 2.04% difference. Its linear
prediction accounts for nearly all the offset from the pole split.
The second fit retains more weak components. The two estimates answer
the same physical question with different resolution. Only the second
enters DB's decision. The SE longitudinal electric amplitude is about
27.3% of the transverse amplitude, versus 7.3% for NE. This difference
is already present in the tangent, where no ternary rounding occurs.

## What varied with angle and density

For each row compare (a,b) with (a,-b) in units of 2 pi/32. Positive
means the reflected wave oscillates faster. The three split columns
and the absolute error are in rad/tick. The error uses the pole split.
L/T is the longitudinal to transverse amplitude ratio. The wavelength
is fixed within a mirror pair and can change between rows.

| (a,b) | n | Pole split | Linear fit split | Measured split | Abs. error | L/T at +b | L/T at -b |
|---|---:|---:|---:|---:|---:|---:|---:|
| (8,0) | 1/64 | 0.000000000 | 0.000000000 | 0.000000000 | 0.00e+00 | 0.0180 | 0.0180 |
| (8,0) | 4/64 | 0.000000000 | 0.000000000 | 0.000000000 | 0.00e+00 | 0.0731 | 0.0731 |
| (8,3) | 1/64 | -0.000215853 | -0.000215854 | -0.000215857 | 4.35e-09 | 0.0104 | 0.0140 |
| (8,3) | 4/64 | +0.002062624 | +0.002062621 | +0.002062591 | 3.30e-08 | 0.0406 | 0.0531 |
| (4,2) | 1/64 | +0.005724884 | +0.005724899 | +0.005724852 | 3.28e-08 | 0.0151 | 0.0693 |
| (4,2) | 4/64 | +0.009516729 | +0.009516759 | +0.009516727 | 1.58e-09 | 0.0727 | 0.2728 |
| (5,3) | 1/64 | +0.001411491 | +0.001411506 | +0.001411496 | 5.46e-09 | 0.0055 | 0.0321 |
| (5,3) | 4/64 | -0.003473755 | -0.003473990 | -0.003474059 | 3.04e-07 | 0.0243 | 0.1250 |
| (4,3) | 1/64 | +0.001415086 | +0.001414985 | +0.001414997 | 8.83e-08 | 0.0028 | 0.0328 |
| (4,3) | 4/64 | +0.001864041 | +0.001864012 | +0.001864076 | 3.51e-08 | 0.0121 | 0.1228 |
| (4,4) | 1/64 | -0.001742883 | -0.001742883 | -0.001742775 | 1.08e-07 | 0.0000 | 0.0000 |
| (4,4) | 4/64 | -0.011478360 | -0.011478360 | -0.011478525 | 1.66e-07 | 0.0000 | 0.0000 |

The faster direction switches between these two densities for (8,3)
and (5,3). These are comparisons of the strongest transverse lines at
two densities. They do not track an individual branch through the
intervening densities or locate a crossing. The (4,4) and (4,-4)
waves have essentially no longitudinal component but different rates.
Consequently mixing with a longitudinal field is not required for a split.

Each density used 40 signed directions, or 20 distinct standing-wave
orientations because cosines repeat under k to -k. We simulated both
signs and both orderings separately, in full and phase-off modes.
For b=0 the displayed reflection is the input itself. In addition
the scorer compares the opposite axis directions and both axes.
All 160 histories and 10,240 exact transitions enter the result.

* All 152 nontrivial horizontal or vertical index reflections passed
  against both predictions, 76 per mode. The largest absolute errors
  were 3.04e-07 against poles and 1.66e-07 against linear fits. For nonzero
  connected splits the worst relative errors were 0.00876% and 0.006224%.
  The gate was 2%, with 0.0001 rad/tick allowed for tiny differences.
* All 360 required equalities passed at 1e-9 rad/tick. There were 112
  in the connected mode and 248 across the full square group with
  phase off. Maximum discrepancies for poles, linear fits and
  measurements were 2.89e-15, 6.11e-16 and 1.11e-15 rad/tick. In phase-off data
  alone the maximum was 3.33e-16. The reflection and equality sets
  overlap. These are deterministic checks, not independent trials.
* The largest single measured line error was 5.208e-05% against the
  pole and 1.39e-07 rad/tick against the linear fit. Maximum absolute
  error in the connected L/T predictions was 1.93e-06. The largest
  absolute quintic residual was below 1e-15 and the smallest absolute
  selected Q denominator exceeded 0.032.

## Why those mirrors differ

The [v0.3 walk](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.3.md)
couples a four-channel coin to electric fields on links and a magnetic
field on plaquettes. The coin is a local mixing rule. East mixes with
north, west with south. Reflect the vertical coordinate alone and those
blocks would instead mix east with south and west with north. A quarter
turn also exchanges the two choices of pairing. The vacuum grid has
the eight operations of the square (D4 or C4v). With feedback, the
physical response retains I, a half turn, and reflections across the
two diagonals. This is the four-element group C2v (planar D2, or mm2).
A physicist could call this reciprocal diagonal anisotropy with spatial
dispersion and longitudinal–transverse mixing. Two mirror lines remain,
so the word "chiral" in the filename can mislead. These are different
directions of travel. This comparison does not test circular birefringence
or a difference between forward and backward speeds.

Here is why those four operations really survive. Strip the free
carrier i^(x-y) lambda_sigma^t diag(1,-i) from the two pairs, where
lambda_+=-(1+i)/sqrt(2) and lambda_-=-lambda_+. In these variables the
initial spinors are all ones. Both coins become P+iR with P the
two-by-two all-ones matrix divided by two and R=I-P. Exchanging x and y
exchanges the entries and commutes with this matrix. The bare Hadamard
matrix alone would not commute with the exchange. A half turn interchanges
the pairs, swaps tail and head on a reversed link and negates its directed
field and potential. Nearest-even rounding is odd and the balanced digits
negate, conjugating the link exactly. Yee curls transform with H an axial
component. These symmetries apply to weights and fields with the carrier
phases included in transforming the wave function.

For the standing preparations the plaquette generator is also axial.
Under diagonal exchange it needs a minus sign. A translation with
a dx+b dy=16 mod 32 gives exactly that sign, since gcd(a,b,32) divides
16. A half turn about (1/2,1/2) takes lower-left plaquette indices to
their negatives. Shifts of the launch supply a common Fourier phase,
which cancels in the normalized projection. No assumption of odd response
to an arbitrary same-edge sign change is needed. Opposite bins are the
same real cosine preparation. Swaps of unequal components and especially
reflection of just one component give the nontrivial comparisons.

## From one local step to a scalar dispersion relation

The [registration](2026-12-26_walk_light_chiral_REGISTRATION.md) gives
the 13-component eigenproblem. This derivation builds on the
[XB-6 tangent](2026-12-26_walk_light6.md) and reduces its determinant
to a polynomial that exposes how the mirror acts. Take a smooth link
exp(i theta) **before** differentiating. A finite ternary bin has a
dead zone. Only the measured walks use the actual rounded integer links.

For a fractional perturbation a+i b, the coin gives p=P a-R b and
q=R a+P b. The kick adds the new angle to q on a forward hop and
subtracts it on a reverse hop. To first order a weight changes by twice
its real perturbation. Each channel carries n/4 at rest. Hence on the
two positive links the new current is n(p+ - h p-)/2. Here h_j=exp(i k_j)
multiplies componentwise and accounts for reverse departures at the heads.
The kick first affects a crossing weight through a later coin. Dropping
either the delay or the head shift changes the poles.

For readers checking the elimination, take z=exp(i w), x=h_x, y=h_y,
D0=diag(exp(i k_j/2)) and let theta now denote the centered link angle.
For the forward pair put Z=z diag(x,y), B=Z-P, l=(zy-1,1-zx)^T and
m=z(x+y)/2. The two equations are

    B a + R b = 0,          B b - R a = z D0 theta.
    det B = z²xy - m,       B^-1 (1,-1)^T = l / det B.

Since R is rank one, substitution gives

    p = Z a = -z Z l l^T D0 theta / (2 [(z²xy-m)²+(m-1)²]).

Write A=(kx+ky)/2, B0=(kx-ky)/2, U=cos A, C=cos B0, u=cos w,
X_sigma=cos(w+sigma A), Q_sigma=4X_sigma²-4C X_sigma+2C²-2.
Set T(k)=(-2 sin(ky/2),2 sin(kx/2)) and V_sigma=T(w+sigma kx,w+sigma ky).
The bracket is z²xy Q+ and D0 l=-i exp(i(w+kx+ky)/2) V+.
Thus D0^-1 p=z V+ V+^T theta/(2 Q+). The reverse pair replaces k
by -k and reverses the kick. Its sign cancels the subtraction in J.
Using (z-1)theta=-g E, the two staggered curls, and (z-1)²/z=2(u-1)
then gives a centered electric equation with matrix

    W = N - (r/4) sum_sigma V_sigma V_sigma^T / Q_sigma
    N = d I + T T^T/4,     d=2(u-1),    r=gn,    g=355/904.

For two real columns define v cross w = v_x w_y - v_y w_x. The
rank-one determinant expansion uses

    det N = d (2u-1-CU)
    V_sigma^T adj(N) V_sigma = d (3+C²-4 C X_sigma)
    (V+ cross V-)² = 16 (1-C²)(1-u²).

The second identity follows from |V|²=4(1-CX) and
(T cross V)²=16(1-C²)sin²(w/2). Hence det(W) Q+ Q- = d F(C,U), with

    L = Q+ Q-,   S = sum_sigma (3+C²-4C X_sigma) Q_{-sigma}
    F(C,U) = (2u-1-CU)L - r S/4 - r²(1+u)(1-C²)/2.

This is a quintic in u. Indeed X+ + X- = 2uU and X+ X- = u²+U²-1.
Clearing denominators can introduce spurious candidates. Use the
positive simple pole of the full map with the largest transverse
residue in the registered band, check F and exclude Q zeros. Wavelength
and angle enter by (kx,ky)=|k|(cos phi,sin phi). At fixed density the
requested split is acos(u_reflected) minus acos(u_original) with those
branch choices. At arbitrary k there need not be a unique stable light
line. This is a prescription for the stated preparation and branch.

### The term that distinguishes the mirrors

A vertical-coordinate reversal exchanges C and U. Put Z0=C²+U², v=CU
and f=2u-1-v. Expanding the two polynomials at the **same** u gives

    F(U,C)-F(C,U) = sin(kx) sin(ky) [
        4f (3Z0-2-4u v) - r (6u²-2-Z0-2u v) - r²(1+u)/2 ].

This compares secular polynomials at a common frequency.
The factor C²-U²=sin(kx) sin(ky) vanishes on axes. At r=0 the
physical field factor f is common, even though the two uncoupled walk
denominators can differ. At nonzero r the two directions probe different
current responses. In the symmetric and antisymmetric diagonal basis
the off-diagonal entry of V_sigma V_sigma^T is
-2 sigma sin(B0) sin(w+sigma A). In general the combination in W need
not preserve the initial transverse polarization. The two diagonal
directions decouple into pure polarizations yet can still split.

For a simple vacuum pole w_v away from Q zeros, implicit differentiation
at u_v=(1+CU)/2 gives

    w = w_v - r S(u_v)/(8 L(u_v) sin w_v) + O(r²).

At the anchor the slopes in r are +1.08600 (NE) and +2.37416 (SE).
This explains the initial sign. Extrapolating just that derivative
to n=4/64 would give +0.03162, far too large. The registered prediction
uses the full eigenproblem. The tests check the determinant reduction
at the selected poles and both identities away from the poles.

## Could another coin remove it?

Yes, the pairing is a modeling choice. What counts as the "same
continuum limit" matters. In the smooth uniform response, k=0 gives

    W = -4 sin²(w/2) I + r P_minus/(2 cos w),
    P_minus = (1,-1)(1,-1)^T/2.

A common phase on the two channels is invisible to their relative
interference. Only the (1,-1) polarization feels a restoring current,
with 4 cos w (1-cos w)=r. The (1,1) polarization is dark. The broken
square symmetry is already present in this rank-one response. No
square-symmetric replacement can keep that whole tensor. The scalar
vacuum speed and the responding uniform gap alone do not fix the tensor.

For a concrete alternative in carrier-stripped four-channel variables
use C_star=P4+i(I-P4), P4 the all-ones matrix divided by four. It is
unitary, fixes the uniform rest vector and commutes with all direction
permutations. This is a new hypothetical rule. With the original spatial
carrier and channel phases, its physical coin can be written
diag(i,-i,-i,i) S0 C_star S0^-1, S0=diag(1,-i,1,-i). The first diagonal
cancels the spatial carrier ratio on transport. This restores D4 in
physical observables. For either uniform axis let a,b be real and
imaginary differences of the opposite fractional amplitudes. The step
gives a'=-b, b'=a+2 theta', J'=n a'/2. It reproduces the same scalar
gap for both polarizations while leaving the vacuum Yee speed 1/2
alone. The test checks this uniform algebra. No replacement-coin walk
was run. Equality of full continuum theories has not been established.

## How the measurements were made

The walk and both Yee curls use the same local grid. Each run is on
the 32 by 32 torus, using an exact translation reduction. With
d0=gcd(a,b,32), j=(a x+b y)/d0 modulo M=32/d0 labels the classes of
sites. An east step advances by a/d0 and a north step by b/d0.
These are images of adjacent cells, including at the seam. The pulse
depends only on j. After dividing out i^(x-y), so does the spinor.
The phase links of the reduced representation gain the tail-to-head
carrier ratios -i and +i. The reverse hops take their conjugates.
Coin, phase kick, hops, measured flux and curls therefore preserve
the representation by induction. There is no truncation to a sinusoid.
All harmonics on these classes remain in the dynamics.

Each j has 1024/M preimages. That factor restores full work and energy.
It cancels in normalized Fourier averages. The initial integer plaquette
cosines use certified half-angle bounds from integer square roots.
Both endpoints must round to the same integer. The helper reuses the
production phase, transport, flux and Yee stencils. In phase-off the
stripped spinor is uniform, so it has a further one-site reduction.
The electric and magnetic fields still evolve on all M classes. The
phase-off energy calculation divides out and restores a proven common
integer factor. No readout steers a local update.

The [tests](../tests/test_walk_light_chiral.py) lift the reduced walk
to the unreduced production Light state in both modes at n=4/64.
They compare every site, spinor, electric field, magnetic field, link
potential, current and charge, as well as the scale and extensive
work and energy. This covers slices 0–4 on the 32-square at (5,-3)
and slices 0–7 on the 8 by 16 repeats of both XB-6 inputs. Separate
integer tests through slice 8 check a diagonal swap and half turn on
(4,2) and (5,-3), including the orientation of each edge. The complete
64-step sweep uses the quotient. No claim of 160 unreduced runs is made.

The exact audits include local continuity, Gauss, global mobile charge,
zero net magnetic flux, circulation of the unrounded link coordinate
when active, both curl updates, streaming sums and the staggered field
energy plus signed work. The support can exchange momentum with the
walk. No closed matter energy was assumed. Float64 and complex128
enter only the analytic calculation and readout. Projection uses the
two link-tail Fourier coefficients and the Hermitian transverse direction
D from the registration. The longitudinal direction is (hx-1,hy-1),
orthogonal and of equal length. L/T is their RMS amplitude ratio over
65 samples at the injected k. It is descriptive, not a power fraction.

The [mutation runner](../experiments/walk_light_chiral_mutants.py)
checks six clean probes. It makes one unique in-memory source edit at
a time. A changed field response, scalar determinant, fitted observable
or gate decision counts. A missing edit, duplicate or exception aborts
the run. The digest is never the reason for a kill.

## Reproduction and provenance

Base d8746ace1a3065a5291d0021350246760a7f8993. I verified the 39 input
blobs used here against the pinned Git tree. All six paths in the handoff
are additions. I edited no existing repository files. No frozen
registration, contract, prior transcript or hardware job was changed.

I used analytic eigenvalues and residues only for bin selection. The
[registration](2026-12-26_walk_light_chiral_REGISTRATION.md) was hashed,
made read-only and recorded in local commit
c4d1d2c804c5891d09199973981aab78cc3208ee before new time records or
fits. This establishes local ordering without an independent timestamp.
I also saved the prediction stream before measuring. After an interruption
I retained the completed XB-3 output, verified the original registration
and predictions again and restarted the interrupted DB and XB-4 runs
from the beginning. Partial runs do not count. I fixed type annotations
and added direct symmetry tests without changing the case selection,
estimator, contract, thresholds or predictions.

From the repository root, with the fast extra and pytest installed,
use UTF-8 LF. These commands regenerate the streams.

    export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    python experiments/walk_light_chiral.py --predict > DB.pred
    python experiments/walk_light_chiral.py > DB.stdout
    python experiments/walk_light_chiral_mutants.py > DB_mutants.stdout
    python experiments/walk_plasma3.py > XB3.stdout
    python experiments/walk_plasma4.py > XB4.stdout
    python experiments/walk_light5.py > XB5.stdout
    python experiments/walk_light6.py > XB6.stdout
    head -n 15 DB.stdout | cmp - DB.pred
    sha256sum runs/2026-12-26_walk_light_chiral_REGISTRATION.md DB.pred DB.stdout DB_mutants.stdout XB[3456].stdout
    python -m pytest -q tests/test_walk_light_chiral.py
    python -m pytest -q tests/test_{experiments_import,rational_phase_oracle,rational_phase_walk,walk_light,walk_light6,walk_light_chiral,walk_light_oracle,walk_plasma3,walk_plasma4,walk_waves}.py

The final test command uses Bash brace expansion. Import coverage here
is limited to the experiment subset materialized for this job. The
focused run includes 32 DB tests. The full repository suite was outside
this task. The new Python files passed Ruff lint and the type check
with the project's Python 3.11 target.

The electric digest concatenates the per-history binary SHA-256 values
in CASES order and takes SHA-256 again. Within a history hash encode(Ex)
then encode(Ey) for increasing j, inside t=0..64, using the original
signed integer encoding. These are the stored numerators. This is a
replay checksum of the electric field, not a full state commitment.
Within each registered row order FULL before PHASE_OFF, then (a,b)
before (b,a), applying signs (++,+-,-+,--) to each ordering. Keep the
first occurrence of each tuple. Every prior output was compared byte for
byte with its own published stdout and against the hashes in XB-6.

The reference DB sweep ran as a script under CPython 3.12.16 with
NumPy 2.3.5. I also ran all cases under CPython 3.13.5 with NumPy
2.2.4, collecting per-case records from measure and calling score in
order. The two stdout streams matched byte for byte. I checked the
individual records again outside the scorer for the unrounded error
bounds above. The prediction and mutation streams also matched.
The handoff uses Ruff formatting. I checked that formatting left
both experiment syntax trees unchanged.

| Stream | Bytes | SHA-256 |
|---|---:|---|
| Registration | 7164 | e7cdac7e7f7cfe4b76dede41e256a216a7a3acd308bb57ed0945e0c760205373 |
| DB.pred | 1487 | 86922324a470c14a617eb05d3c5f625047a64b0e364db5e9f269e62d212886f8 |
| DB.stdout | 2976 | 3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7 |
| DB_mutants.stdout | 889 | e9ede38c1fae70e7c85e6c4f4ae9b26a9f9404dc6084613c00a9d3093a325c47 |
| XB3.stdout | 2590 | 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce |
| XB4.stdout | 1089 | e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057 |
| XB5.stdout | 2575 | ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c |
| XB6.stdout | 5177 | 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64 |

## Complete DB stdout

~~~text
DB registration_sha256=e7cdac7e7f7cfe4b76dede41e256a216a7a3acd308bb57ed0945e0c760205373
s a b vacuum pole+ pole- split linear+ linear- split_L LT+ LT-
1 8 0 0.722734248 0.721222185 0.721222185 +0.000000000 0.721222167 0.721222167 +0.000000000 0.017970 0.017970
1 8 3 0.784321902 0.781252213 0.781036360 -0.000215853 0.781252213 0.781036359 -0.000215854 0.010373 0.013993
1 4 2 0.432915316 0.439666680 0.445391564 +0.005724884 0.439666680 0.445391579 +0.005724899 0.015126 0.069300
1 5 3 0.560931467 0.569027291 0.570438782 +0.001411491 0.569027292 0.570438798 +0.001411506 0.005479 0.032081
1 4 3 0.485066170 0.491142483 0.492557569 +0.001415086 0.491142581 0.492557566 +0.001414985 0.002752 0.032849
1 4 4 0.548028408 0.555961638 0.554218755 -0.001742883 0.555961638 0.554218755 -0.001742883 0.000000 0.000000
2 8 0 0.722734248 0.717128699 0.717128699 +0.000000000 0.717128699 0.717128699 +0.000000000 0.073110 0.073110
2 8 3 0.784321902 0.770336478 0.772399101 +0.002062624 0.770336478 0.772399099 +0.002062621 0.040601 0.053133
2 4 2 0.432915316 0.461528003 0.471044731 +0.009516729 0.461528003 0.471044762 +0.009516759 0.072732 0.272808
2 5 3 0.560931467 0.596039395 0.592565641 -0.003473755 0.596039660 0.592565671 -0.003473990 0.024252 0.125042
2 4 3 0.485066170 0.509806170 0.511670211 +0.001864041 0.509806184 0.511670195 +0.001864012 0.012070 0.122758
2 4 4 0.548028408 0.582277126 0.570798766 -0.011478360 0.582277126 0.570798766 -0.011478360 0.000000 0.000000
predictions=160
s a b actual+ actual- split err_pole err_linear LT+ LT- vacuum gate
1 8 0 0.721222150 0.721222150 +0.000000000 0.00e+00 0.00e+00 0.017970 0.017970 0.722734248 PASS
1 8 3 0.781252225 0.781036367 -0.000215857 4.35e-09 3.28e-09 0.010373 0.013992 0.784321902 PASS
1 4 2 0.439666716 0.445391567 +0.005724852 3.28e-08 4.74e-08 0.015126 0.069300 0.432915316 PASS
1 5 3 0.569027293 0.570438789 +0.001411496 5.46e-09 9.53e-09 0.005479 0.032081 0.560931467 PASS
1 4 3 0.491142562 0.492557559 +0.001414997 8.83e-08 1.21e-08 0.002752 0.032849 0.485066170 PASS
1 4 4 0.555961569 0.554218794 -0.001742775 1.08e-07 1.08e-07 0.000000 0.000000 0.548028408 PASS
2 8 0 0.717128741 0.717128741 +0.000000000 0.00e+00 0.00e+00 0.073109 0.073109 0.722734248 PASS
2 8 3 0.770336454 0.772399045 +0.002062591 3.30e-08 3.01e-08 0.040601 0.053134 0.784321902 PASS
2 4 2 0.461527967 0.471044695 +0.009516727 1.58e-09 3.17e-08 0.072731 0.272806 0.432915316 PASS
2 5 3 0.596039706 0.592565647 -0.003474059 3.04e-07 6.91e-08 0.024253 0.125042 0.560931467 PASS
2 4 3 0.509806122 0.511670199 +0.001864076 3.51e-08 6.44e-08 0.012070 0.122757 0.485066170 PASS
2 4 4 0.582277153 0.570798627 -0.011478525 1.66e-07 1.66e-07 0.000000 0.000000 0.548028408 PASS
XB6_cutoff linear=0.009424699 measured=0.009424671
reflections=152 max_abs_pole=3.04e-07 max_abs_linear=1.66e-07
degeneracies=360 all_within_1e-9=1
histories=160 ticks=10240 electric_sha256=786e03f71bee51b50e536d977a7ae05654259b112a5a49cc00ecc75904483883
DB_sweep=PASS
~~~

## Complete behavioral mutation stdout

~~~text
KILL wrong density | field
KILL reflected ky | field
KILL omit quadrature | field
KILL kick sign | field
KILL wrong reverse angle | field
KILL stale magnetism | field
KILL reverse departure | field
KILL reverse hop | field
KILL wrong speed | field
KILL missing mixed term | scalar
KILL bare denominator | scalar
KILL wrong diagonal | scalar
KILL single pair | scalar
KILL weak line | fit
KILL poor resolution | window
KILL leak as power | window
KILL loose relative | gate
KILL loose absolute | gate
KILL miss tiny split | gate
KILL allow sign change | gate
KILL drop linear gate | gate
KILL loose equality | gate
KILL false square symmetry | gate
KILL skip x reflection | gate
KILL skip y reflection | gate
KILL loose window | quality
KILL loose pole | quality
KILL allow weak | quality
KILL ignore damping | quality
KILL allow noise | quality
PASS 30/30 behavioral kills, 6 clean probes
~~~
