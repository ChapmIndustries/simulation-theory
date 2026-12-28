# EA | Can a small transverse wave grow on the integer grid?

**PASS.** All three axis waves grew at the predicted rates. The
northeast control stayed below the growth limit. Breaking either
direction of the feedback loop removed the growth. The original smooth map
overstates how widespread the effect is. After removing repeated
neutral roots, the unstable shares of the 256-square grid are 9.40%,
17.73% and 25.64% for s=1, 2 and 3.

[Original four predictions](2026-12-27_xb6_linear_instability_map_REGISTRATION.md) ·
[EA protocol](2026-12-27_walk_instability_REGISTRATION.md) ·
[Runner](../experiments/walk_instability.py) ·
[Map check](../src/simtheory/walk_stability.py) ·
[Tests](../tests/test_walk_instability.py) ·
[Mutations](../experiments/walk_instability_mutants.py)

## What the integer field did

Rates are natural-log **amplitude** growth per tick. A positive rate
means multiplication by exp(gamma) each tick for that component.
All four decisions use the original targets. U1–U3 have a closed
±10% band. C1 has a strict upper bound of 0.005. Cut columns are
separate runs with the named interaction disabled.

| Mode | Side | Bin | s | Frozen | FULL | FEEDBACK_OFF | PHASE_OFF | Decision |
|---|---:|---|---:|---:|---:|---:|---:|---|
| U1 | 48 | (4,0) | 2 | 0.05391 | +0.05391448 | +0.00000000 | +0.00000000 | PASS |
| U2 | 32 | (2,0) | 2 | 0.04619 | +0.04619220 | +0.00000000 | +0.00000000 | PASS |
| U3 | 32 | (4,0) | 3 | 0.07133 | +0.07133223 | +0.00000000 | +0.00000000 | PASS |
| C1 | 32 | (4,2) | 2 | < 0.005 | +0.00000216 | +0.00000000 | +0.00000000 | PASS |

| FULL | Last tick | Fit ticks | Peak / seed in fit | Retained rank | Relative residual | Smooth fit over same ticks | Integer fit through at most 136 |
|---|---:|---|---:|---:|---:|---:|---:|
| U1 | 95 | 0–82 | 34.66485 | 10 | 3.180e-07 | +0.05391455 | +0.05391448 |
| U2 | 108 | 0–94 | 28.37424 | 10 | 4.962e-07 | +0.04619225 | +0.04619220 |
| U3 | 72 | 0–63 | 47.06353 | 10 | 5.805e-07 | +0.07133228 | +0.07133223 |
| C1 | 400 | 0–400 | 1.26682 | 10 | 2.539e-05 | +0.00000000 | +0.00000006 |

All three growing signals reached the phase guard. C1 and both
switch-off runs at each wavevector reached tick 400. The native
prefix gives the same four decisions. C1's small positive fitted rate
moves from 0.00000006 through tick 136 to 0.00000216 through tick 400.
It passes the stated bound but does not prove exact neutrality at
arbitrary times. Zero entries for the two cuts are rounded to eight
decimal places. All three growing modes fit inside the pilot horizon.

The field kicks the link phase. That phase changes interference
between arrivals, so later charge crossings change. Ampere's update
subtracts the resulting current. FEEDBACK_OFF still measures those
crossings but disconnects their contribution to E. PHASE_OFF keeps
the current term and leaves the prepared carrier with zero net link
current. In both cuts the exact E and H histories agreed at every tested
wavevector. The disconnected fields did no walk work. Each FULL
response departed from the corresponding vacuum field in the first
four steps. The cuts show that both parts of the feedback loop are
needed for the measured growth. The experiment measures their joint response and cannot
assign a fraction of the growth to either interaction.

### What the measurement means

The initial plaquette is a cosine of amplitude 2^30 in 2^-44 units.
Its backward dual curl has exactly zero divergence. This gives a
small finite launch at each registered wavevector. The fixed ternary
rounding law has a dead zone around zero. The observed finite-amplitude
growth does not imply a nonzero derivative of the staircase at zero.

The measured series is the complex electric Fourier coefficient at the
injected bin projected on the transverse link direction, divided by its
genesis projection. A standing electric wave crosses zero. Fitting a
straight line to the log of each sample would mix these zeros, neutral
waves and any growing component. Instead the frozen matrix pencil fits
a sum of exponentials. Its reported gamma is the largest log modulus
among fitted components contributing at least 2% of the series L2 norm.
The estimator never sees a target or a wavevector. The smooth comparison
uses the same readout of M^t starting with only the transverse E seed.
The residual measures reconstruction error in these deterministic
trajectories. It supplies no statistical confidence interval.

At each tick the runner checks the next unrounded link angle before
taking the step. The fit ends just before the first magnitude of
0.002 rad or greater on any link. Recording stops before 0.0035 rad
or after 400 ticks. Thus “range” means the experiment ran out of
registered phase headroom. It does not show physical saturation.
No samples were clipped or reselected.

### Exact execution and the pilot horizon

Each launch uses production Light.start on the specified periodic
N-square. Light.step on the full N-square validates the first four
transitions. Independent ordinary Light tiles of 12×4, 16×4, 8×4
and 8×16 reproduce the entire respective boxes by translations.
Their side lengths preserve both the cosine and i^(x−y). Each tile
is compared through the last arrival or the production limit of 136.

For all ticks we also store one representative of each class
r=(mx x + my y) mod N divided by d=gcd(N,mx,my). There are N/d classes.
Translation shifts r by mx/d or my/d. Divide each local spinor by
i^(x−y). Incoming positive x and y hops then acquire factors −i and
+i, respectively, with conjugates on reverse hops. The linear coin
commutes with this representation change. Squared arrivals, fields,
potentials and currents lift unchanged. The equality of lifted spinors,
E, H, v, J, density and extensive work is checked at every comparison
slice, including seams. This generalizes the [DB reduction](../src/simtheory/walk_light_cyclic.py).

Past tick 136 only the exact translation recurrence runs. This is a
longer experiment with the v0.3 equations, outside the published pilot
horizon. It reuses the production ternary phase, transport, integer
orbits, crossing flux, Yee stencils and transition audit. A worker
temporarily raises only the orbit storage bound for each later step
and restores it afterwards. The production CAP stays 136. No extended
state is submitted to a ledger. The controls' energy check cancels an
exact common factor after verifying a zero remainder. No floating
point quantity controls a state update or the end of a window.

Every slice checks local Gauss with the feedback-off compensator,
total mobile charge N²s²/64 and separate east–north and west–south
weights 2N² each in physical units. It also checks magnetic flux,
link circulation or the disabled phase, and signed energy plus work.
Every step checks continuity, streaming balance, the kick and both Yee
updates. The 12 histories contained 3,875 integer transitions and 3,887 audited
slices including genesis. The cross-checks covered 1,499 tile transitions
and 48 full-box transitions. Field digests in stdout hash the consecutive signed
integer triples (e_x,e_y,b) in representative order with the v0.1
length-delimited encoding, starting at tick zero. The digests cover the fields.
The two control walks can differ internally.

## The smooth map has fewer unstable points than the raw count suggests

The original 64-square fractions reproduce to three decimal places.
They count a double-precision spectral radius above exp(1e-9). At a
repeated neutral eigenvalue, floating-point perturbations can split a
unit root. For example the direct calculation at the stable C1 gives
9.773483974e-09 per tick here. Treating every such excess as physical growth
changes the picture across much of the zone.

| Grid | s | Raw above 1e-9 | Resolved unstable | Raw flags on stable bins | Largest raw gamma on stable bins | Smallest raw gamma on unstable bins | Max gamma | Peak bin |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 64² | 1 | 3,427 (83.67%) | 366 (8.94%) | 3061 | 2.464e-05 | 4.922e-04 | 0.067138314 | (-2,2) |
| 64² | 2 | 3,464 (84.57%) | 690 (16.85%) | 2774 | 1.032e-05 | 1.491e-03 | 0.124346801 | (-3,3) |
| 64² | 3 | 3,546 (86.57%) | 1,006 (24.56%) | 2540 | 3.956e-05 | 2.842e-03 | 0.175670936 | (-4,4) |
| 256² | 1 | 54,555 (83.24%) | 6,160 (9.40%) | 48395 | 2.464e-05 | 1.126e-04 | 0.067138314 | (-8,8) |
| 256² | 2 | 55,575 (84.80%) | 11,620 (17.73%) | 43955 | 1.032e-05 | 2.262e-04 | 0.124346801 | (-12,12) |
| 256² | 3 | 56,766 (86.62%) | 16,806 (25.64%) | 39960 | 3.956e-05 | 3.381e-04 | 0.175843296 | (-15,15) |

On these six meshes the raw flags missed no unstable bin in the
independent check. Every structurally stable bin had a smaller direct
rate than the smallest resolved instability on its mesh. The reported
stable boundaries use the polynomial classification. The raw count is
kept for comparison and can vary with LAPACK or coordinate rounding.
Peak bins are signed indices in units of 2 pi divided by the grid side.
The maximum is the direct tangent result at a grid point.
A symmetry partner can tie. These fractions weight grid points equally.
They do not count integer experiments or measure a continuum area exactly.

### How to reproduce the classification

Use z for the time multiplier, u=z+1/z, a=(kx+ky)/2, b=(kx−ky)/2,
U=cos a, C=cos b and alpha=(355/904)s²/256. Write z=exp(i w),
X±=cos(w±a), Q±=4X±²−4 C X±+2C²−2 and R±=3+C²−4 C X±.
Clearing the two walk denominators of the [DB determinant](2026-12-26_walk_light_chiral.md)
gives the following characteristic polynomial.

    det(z I − M) = (z−1)^3 z^5 P(u)
    P = (u−1−CU) Q+ Q− − alpha (R+ Q− + R− Q+)
        − 4 alpha² (u+2) (1−C²)

The sum X+ + X− = U u and product X+ X− = u²/4 + U² − 1 make P a
real monic quintic. No evaluation divides by Q±. The tests compare the
polynomial to the full 13-by-13 determinant at complex z. Every root
u must be real and in [−2,2] for all multipliers to have unit modulus.
A non-real or out-of-range root gives a reciprocal pair with one member
outside. Here “stable” only rules out exponential growth. Repeated roots
may still permit polynomial growth.

The independent check uses a Sturm remainder chain to test real-rootedness,
then the signs of the coefficients of P(2+t) and −P(−2−t) to exclude
roots beyond either endpoint. For a real-rooted monic polynomial whose
roots are in the interval the shifted factors have nonnegative coefficients.
Conversely nonnegative coefficients preclude a positive real root in
either shifted variable. Grid cosines come from half angles. The code
requires 64- and 100-decimal-digit classifications to agree everywhere,
with a rounding guard at half the working digits. Agreement at both precisions is a numerical
cross-check. It falls short of a rigorous enclosure of every root.

### Stable boundary samples

Use signed integer bins in units of 2 pi / 256 radians per cell on
[−128,127]. Each cell gives all stable y bins at the indicated x.
An interval includes both endpoints. An isolated integer is a single
sample. A transition lies between an endpoint and the neighboring
unstable bin, unless the same interval wraps around the zone seam.
These slices sample curves, without interpolating through small gaps.
Simultaneous reversal and coordinate exchange supply reflected cuts.
Changing the sign of only y need not preserve them.

| x | s=1 | s=2 | s=3 |
|---:|---|---|---|
| 0 | -128…-97, -85…-34, -4, 0, 4, 34…85, 97…127 | -128…-104, -80…-45, -9…-7, 0, 7…9, 45…80, 104…127 | -128…-116, -76…-63, -61…-53, -14…-10, 0, 10…14, 53…61, 63…76, 116…127 |
| 4 | -128…-106, -92…-22, 0, 4, 47…78, 89…127 | -128…-115, -87…-34, -13, 1…5, 58, 60…73, 96…127 | -83…-42, -19…-16, 2…10, 64…70, 110…125 |
| 8 | -128…-118, -102…-14, 5…28, 63…71, 82…127 | -96…-18, 0…1, 8…9, 68, 94…124 | -90…-72, -70…-21, 1…5, 8 |
| 12 | -113…-20, -7, 6…49, 91…117 | -105…-23, -3, 9…28 | -99…-76, -74…-27, -1…2, 12…14 |
| 16 | -128…-28, -20…-17, -10…-7, 7…58, 68…75 | -117…-31, -7…-6, 10…46 | -109…-80, -78…-34, -4…-2, 13…28 |
| 24 | -128…-55, -51…-17, -14…-4, 8…49, 57…127 | -128…-56, -46…-23, -12…-8, 12…44, 61…127 | -128…-88, -86…-58, -10…-7, 15…40, 64…84, 86…127 |
| 32 | -128…-97, -95…-20, -17…-1, 9…40, 48…127 | -128…-97, -92…-22, -16…-5, 13…36, 51…127 | -128…-98, -87…-27, -15…-7, 17…32, 55…127 |
| 48 | -128…-24, -22…4, 12…24, 32…89, 91…127 | -128…-25, -22…1, 17…21, 35…89, 92…127 | -128…-100, -98…-27, -21…-2, 38…75, 77…89, 94…127 |
| 64 | -128…8, 19…127 | -128…-28, -25…6, 22…127 | -128…-103, -101…-29, -25…-3, -1…4, 24…64, 67…127 |
| 80 | -128…2, 10, 17…127 | -128…0, 20…52, 54…127 | -128…-31, -28…-18, -16…-3, 22…38, 40…52, 55…127 |
| 96 | -128…-33, -31…-6, 1…12, 19…127 | -128…-111, -109…-33, -31…-8, 4…8, 21…45, 47…127 | -128…-111, -109…-34, -30…-11, 24…45, 48…127 |
| 112 | -128…-103, -101…-12, -6…12, 18…127 | -128…-103, -101…-36, -34…-15, -3…9, 21…127 | -128…-103, -100…-36, -34…-17, 2…4, 24…41, 43…127 |
| -128 | -128…-16, -10…10, 16…127 | -128…-39, -37…-19, -7…7, 19…37, 39…127 | -128…-39, -37…-21, -3…3, 21…37, 39…127 |

The runner prints two extra cuts and the SHA-256 of each full Boolean
stability mask, C-order with x as the first index and 1 for stable.
Use `--part map --all-cuts` to list every row. At x=32, y=16, s=2
the mask includes the registered NE control. A second map run with
all cuts printed matched the six censuses. Expanding its 768 interval
lists back into Boolean arrays reproduced all three 256-square mask
hashes.

## What happens at long wavelengths?

**The growth rate tends to zero along every direction.** A mode may
nevertheless grow at every sufficiently small nonzero wave number on
a given ray. The original two finite x-axis examples at s=2 are consistent
with both statements.

At the origin U=C=1. The characteristic polynomial becomes

    (z−1)^7 (z²+1) [(z−1)² (z²+1) + 4 alpha z²].

For the quartic, u=1±sqrt(1−4 alpha) lies inside [−2,2] at all three
densities. The other factors are also neutral. The matrix entries and
the spectral radius are continuous in k even at a multiple eigenvalue.
Consequently ln rho(M) tends to zero on *any* path to the origin.
A direct double-precision eigensolve need not return zero at that point.

Along x put q=sin²(kx/2). Then P(2)=4 q (q+4 alpha)(q−alpha).
For 0<q<alpha that is negative. The monic P therefore has a real
root above 2. This proves instability arbitrarily close to the origin.
Expanding about u=2+p gives 8 alpha p²−4 alpha² kx² at leading
order for p of order |kx|, so the positive branch has
gamma ~ (alpha/2)^(1/4) sqrt(|kx|). On the parallel diagonal kx=ky,
P=(u−2U)²[(u−1−U)(u²−4+4U²)+4 alpha U u].
The cubic has three simple interior roots at the origin. They remain
inside the interval for sufficiently small diagonal k.

| kx, ky=0, s=2 | Real growing branch, 90-digit arithmetic | Direct 13-component result |
|---:|---:|---:|
| 0.05 | 4.425412531e-02 | 4.425412531e-02 |
| 0.01 | 2.285478030e-02 | 2.285478030e-02 |
| 0.001 | 7.421307451e-03 | 7.421307451e-03 |
| 1e-5 | 7.442180714e-04 | 7.442185878e-04 |
| 1e-7 | 7.442388990e-05 | 7.581399592e-05 |
| 1e-9 | 7.442391073e-06 | 1.403924920e-05 |
| 0 | 0.000000000e+00 | 1.032166185e-05 |

The first two rows recover the finite values that motivated the test.
The last rows illustrate the loss of resolution in the direct spectrum.
The zero entry for the real branch follows from the factorization.

## What kind of instability?

The east–north and west–south pairs carry opposite directed streams
along ±(1,1). The three x-axis probes make 45 degrees with the stream
axis. Their growing components oscillate. The closest physical description
is an **oblique counterstreaming instability** in this walk. The strongest
smooth points lie on the perpendicular diagonal. On kx=−ky the transverse
electric field points along the streams in centered link coordinates,
the geometry of current filamentation. In fact U=1 and Q=u²−2Cu+2C²−2.
The transverse and longitudinal factors of P are

    [(u−1−C) Q − 2 alpha (u+2)(1−C)] [Q + 2 alpha (1+C)].

The first factor at u=2 is 2(1−C)[(1−C)²−4 alpha], negative at
sufficiently small nonzero perpendicular k. This identifies a growing
transverse branch. The conventional parallel two-stream, perpendicular
filamentation and oblique labels refer to beam geometry. No continuum
particle distribution, kinetic dispersion match or thermal anisotropy
has been established for this lattice coin. A unique identification
with a Vlasov instability, including thermal Weibel, would go too far.

The classification follows A. Bret, L. Gremillet and M. E. Dieckmann,
[Multidimensional electron beam-plasma instabilities in the relativistic
regime](https://doi.org/10.1063/1.3514586), *Physics of Plasmas* **17**,
120501 (2010), especially the introduction and section III.F.

## Reproduction and integrity

Start at commit 9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0 with the
EA files installed. Local protocol commit
2923cd9d753039a7e6e05454f7f8e8a6816bcb26 preceded the runs.
This is local ordering evidence without an external timestamp.
SHA-256 of the EA protocol is
`6737aa944db4ca5c14549ac34605e5dec72fbd195bc79babb60197ff033db00b`.
The original map stays at
`87530295e8249f2e7f3edea84dfb3340e15266b440ef147763b48473a5c0a3fc`.

One command from the repository root reproduces the science tables
and checks. Use CPython 3.12.16, NumPy 2.3.5 and pytest 9.2.0 to match
this run. The runner alone prints all physics results. The remaining
commands exercise the tests, actual mutations and older replays.

    bash -eu -o pipefail <<'EA'
    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export PYTHONHASHSEED=0 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    python experiments/walk_instability.py
    python experiments/walk_instability_mutants.py
    python -m pytest -q tests/test_walk_instability.py tests/test_walk_light.py tests/test_walk_light6.py tests/test_walk_light_chiral.py tests/test_walk_light_oracle.py tests/test_walk_waves.py
    for p in walk_plasma3 walk_plasma4 walk_light5 walk_light6 walk_landau7 walk_landau7_feedback walk_light_chiral
    do
        echo "$p"
        python "experiments/$p.py" | sha256sum
    done
    EA

The collection here ran the measurement workers, raw map workers
and reporting stages separately, with temporary lossless binary64
records between stages. The command above uses the same functions
in memory. The run used no saved input histories. Every old stream
was compared byte for byte to the original run note, removing only
Markdown indentation and retaining final LF. The original XB-7
conjunction still reads FAIL. Its reproduction passes.

| Output | Bytes | SHA-256 |
|---|---:|---|
| XB3 | 2590 | `946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce` |
| XB4 | 1089 | `e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057` |
| XB5 | 2575 | `ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c` |
| XB6 | 5177 | `52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64` |
| XB7 | 7447 | `67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2` |
| XB7B | 202 | `c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac` |
| DB | 2976 | `3d5e7f1334224e04f4a9fa2282356788deabe9d2fd33a0582b30290b7891aec7` |

111 passed in the focused suite. The first mutation pass caught
20 of 21. An x-carrier sign error survived a field-only probe.
An added first-arrival spinor comparison caught it. The final run
rejected all 21 changes, each against a test that passed on the original.
The handoff includes the individual failing observations and separate
stdout and stderr hashes. No production module, frozen registration
or historical transcript was changed.
