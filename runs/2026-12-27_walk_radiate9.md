# XB-9 | A wave leaves the walker, but the predicted energy loss fails

**FAIL at both orbit sizes.** Four probes saw outward energy flow.
The field changed the walker's next interference pattern, and that
change altered the field again. Yet the walker's signed energy measure
ended **higher** with feedback at both sizes. The support account
supplied enough energy for the field to grow as well. These runs
show two-way coupling. They do not establish radiative damping.

FA · 27 December 2026 · local rule 0x52500008 · 124 hops per run

## Decisions

| Test | 1/16 one-way | 1/16 ON | 1/32 one-way | 1/32 ON |
|---|---|---|---|---|
| Exact constraints, gauge agreement and energy | PASS | PASS | PASS | PASS |
| Orbit | PASS | FAIL | PASS | FAIL |
| Outer field peak near XB-7 | PASS | PASS | PASS | PASS |
| Absolute arrivals and delay | PASS | PASS | FAIL | FAIL |
| Four outward signs and small local current | PASS | PASS | PASS | PASS |
| Both opposing pairs anticorrelated below -0.5 | PASS | FAIL | PASS | PASS |
| All radiation gates | PASS | FAIL | FAIL | FAIL |

Neither two-way case passed all the registered radiation checks.
Both passed the test for a return signal. Both failed the damping
test. Each table entry combines two independently evolved gauges.
The exact comparison covered 500 pairs of slices including genesis,
or 992 transitions across eight trajectories. These deterministic
gauge copies are consistency checks, not statistical replicates.

### Does the light have the predicted frequency?

All frequencies below are cycles per tick. The target uses the
**measured** XB-7 period, held fixed even if the new orbit changes.

| Flux | Mode | Target | Field peak | Absolute error | Centre fit | Mean radius | Net turns |
|---|---|---:|---:|---:|---:|---:|---:|
| 1/16 | One-way | 0.050664202 | 0.050659180 | 0.010% | 0.050664318 | 1.22638 | 6.2824 |
| 1/16 | ON | 0.050664202 | 0.052368164 | 3.363% | 0.036618337 | 0.89500 | 5.6054 |
| 1/32 | One-way | 0.036187829 | 0.036132812 | 0.152% | 0.036187830 | 1.72692 | 4.4873 |
| 1/32 | ON | 0.036187829 | 0.035034180 | 3.188% | 0.031135591 | 1.52696 | 4.5292 |

Both controls stayed near the XB-7 orbits. With feedback the fitted
rotation frequency fell 27.72% and 13.96% below target, exceeding
the 8% tolerance. At 1/16 the radius fell 27.00% below its XB-7
reference, also outside 25%. Both maintained enough net turns, with
maximum step angle under pi/2 and cut mass under 1%. Counting net
turns and fitting one constant angular increment need not agree for
a distorted path.

It would be misleading to infer locking to the changed orbit from the
field peak. The ON peaks were about 43% and 12.5% above their respective
whole-record centre fits. The field at a distance records earlier
motion. The 68 late samples contain only about 3.6 and 2.4 cycles at
the ON peaks. Interpolation to 8,192 FFT points helps locate a broad
maximum but cannot distinguish close lines in a short record. No
post-hoc choice of a different orbit or window changes the verdict.

### Which way did it go, and when?

In E,N,W,S order the four expected mean products are +Ey b, -Ex b,
-Ey b, +Ex b when expressed as outward flux. The table shows the
**raw** Ey b, Ex b, Ey b, Ex b products in units of 10^-4, before
those directional signs. Each uses time-centred E and excess b.

| Flux and mode | East | North | West | South | Corr E,W | Corr N,S |
|---|---:|---:|---:|---:|---:|---:|
| 1/16 one-way | +2.2523 | -2.5753 | -2.1960 | +2.2095 | -0.9543 | -0.9589 |
| 1/16 ON | +1.8211 | -2.2432 | -1.5330 | +1.7310 | **-0.4848** | -0.6842 |
| 1/32 one-way | +1.5938 | -1.7975 | -1.3420 | +1.4368 | -0.9203 | -0.9275 |
| 1/32 ON | +1.6888 | -1.5740 | -1.4136 | +1.0694 | -0.6794 | -0.8628 |

All 16 signs point outward. The east-west correlation at 1/16 ON
missed the registered cutoff even though its sign was negative.
The largest local-current RMS divided by magnetic RMS was 0.000170,
well below 0.01. All outer magnetic RMS values exceeded 0.008.
This argues against a signal generated mainly by walker current
right at the probes. Four point samples are not a closed surface
integral of radiated power.

| Flux and mode | R=16, forecast 32±8 | R=24, forecast 48±8 | Delay, forecast 16±8 |
|---|---:|---:|---:|
| 1/16 one-way | 25 | 40 | 15 |
| 1/16 ON | 24 | 40 | 16 |
| 1/32 one-way | **21** | **37** | 16 |
| 1/32 ON | **21** | **37** | 16 |

The measured delay over eight cells corresponds to 0.53 or 0.50
cell per tick. The larger source reached both thresholds 11 ticks
before the central forecast, three ticks outside each window. The
correct delay cannot rescue that miss. The thresholds depend on
source extent, turn-on and the late amplitude. The source is already
spread over many cells on the first hop.

The first exact nonzero outer averages in E,N,W,S order came at
(18,18,17,17) and (10,10,9,9) for q=16 and 32. The half-open
launch square extends one node farther west and south. The stencil
allows a very small precursor to advance a cell per tick, even though
the long-wave speed is half that. For example, eliminating E in the
source-free updates gives a second difference in b equal to a quarter
of the five-point Laplacian. Its plane waves satisfy
sin²(omega/2)=[sin²(kx/2)+sin²(ky/2)]/4. The speed follows at small
wave number. No measured early crossing requires superluminal transport.

### What came back?

| Flux | First changed link | First density and E differences | Max density difference | Max E difference | ON minus one-way change in K |
|---|---:|---:|---:|---:|---:|
| 1/16 | 11 | 12 | 0.138423 | 0.319816 | **+0.05456182** |
| 1/32 | 16 | 17 | 0.060266 | 0.118810 | **+0.00880876** |

The first difference in each readout follows the first phase switch
by exactly one hop. A change of unit phase alone leaves that arrival's
weight unchanged. The next coin mixes paths, changing the charge and
then the field. The reported first detected differences use binary64
copies after integer projection. Earlier differences are excluded by
the same-link history and the unit-modulus argument. This is local
self-action, long before a wave could travel out to R=24 and back.

The registered endpoint condition was a difference below -1e-9.
At 1/16 K initially became more negative by tick 31. Picking that
earlier instant would reverse the sign. At tick 124 both differences
are positive. The nonnegative excitation measure also rose by
0.135043 and 0.025141 relative to control. A smaller geometric
radius did not imply a decrease in either energy measure.

| Flux and mode | Change in K | Excess field energy | Support change | Sum, exact |
|---|---:|---:|---:|---:|
| 1/16 one-way | 0 | 5.87468023 | -5.87468023 | 0 |
| 1/16 ON | +0.05456182 | 4.47107622 | -4.52563804 | 0 |
| 1/32 one-way | 0 | 4.55209325 | -4.55209325 | 0 |
| 1/32 ON | +0.00880876 | 4.24865559 | -4.25746435 | 0 |

Each equality was checked before decimal rounding, coefficient by
coefficient. A smaller field energy with feedback includes near fields
and longitudinal energy. It does not measure the loss of mechanical
energy by an isolated particle.

### What would change the conclusion?

The wave evidence would weaken if a larger box removed the outward
products, the peak failed to track several new independently predicted
periods or a local current explained the detector readings. A new test
could vary the detector radius and box independently, compare retarded
source and field spectra over many more cycles, and integrate the flux
along a complete contour. The present detector is only 2.43 or 1.74
long-wave wavelengths from the centre. The 96-cell period also permits
image effects. A central long-wave image would reach the outer detector
around tick 144, beyond the observation, but that estimate excludes
neither extended tails nor lattice precursors.

A damping claim would require an independently motivated particle
energy, convergence as the feedback phase steps shrink, and a control
separating transverse self-fields from the pinned countercharge.
A reciprocal model would also need to account for support recoil.
Here a prescribed G coin and bias can exchange momentum with support.
There is no closed mechanical momentum prediction. The imposed bias,
phase staircase, selected two-level beat and two-dimensional periodic
grid limit the inference. Nothing here measures a continuum cyclotron
power law, a quantized photon or the behaviour of a real charge.

## What the rule does

[Plan](2026-12-27_walk_radiate9_REGISTRATION.md) ·
[Contract](../src/simtheory/contracts/walk_radiate.py) ·
[Measurements](../src/simtheory/radiate_metrics.py) ·
[Runner](../experiments/walk_radiate9.py) ·
[Tests](../tests/test_walk_radiate9.py) ·
[Independent scatter](../tests/test_walk_radiate9_oracle.py) ·
[Mutants](../experiments/walk_radiate9_mutants.py)

The same 96 by 96 cells carry a four-direction walker, two positive
electric links per cell, and one magnetic face per cell. The bias gives
one q-th of a flux quantum on every face. The walker creates a second,
varying field. In both runs every crossing contributes to this field.
In ON the integrated electric field also changes the next hop. In the
one-way control the walker sees only the bias. Switching off the source
instead would remove the very light we want to compare.

Rule 0x52500008 is a proposed experiment, outside block admission.
I used the vacuum Yee equations of LatticeEM and the current and work
conventions of CoupledBlock v0.2. I extended the scalar domain to hold
the walk's actual charges. Its old Gaussian and int64 codec cannot store
these histories. Neither that codec nor the old experiments changed.

The two prepared levels come from XB-7. Only the initial packet uses its
eigensolver. Embed the single rounded packet in a larger empty mesh to
give the field room to travel. A static countercharge at the launch
density permits zero starting E on this torus. It can also leave a
longitudinal field after the packet moves. The feedback reads the total
induced field, so a return signal alone cannot identify radiation reaction.

### Exact arithmetic

Write z=exp(2 pi i/q), h=q/4. Store spinors in the 2h powers below
z^(2h)=-1. The real basis is 1 followed by z^k+z^(-k), 1 <= k < h.
For a port with integer vector p the k-th weight coefficient is the dot
product with p shifted by k and negated at each wrap. This retains the
interference terms. Replacing the weight by the sum of coefficient
squares would lose information about the physical embedding. For the
product of real basis elements, use the sum and difference cosines,
double the constant at equal indices, discard index h and negate the
reflection past h. All reductions use arbitrary-size Python integers.

Let D=N 4^t for initial norm N. A port has amplitude p/sqrt(D).
Density and positive-link crossings have divisor D and multiplier 4.
Each link's positive current counts west-slot arrivals at its east head
less east-slot arrivals at its tail, or south at its north head less
north at its tail. The reversed slots matter. In new integer units,

    D' = 4 D
    a' = 4 a - E
    b' = 4 b - C E
    E' = 4 E + C* b' - J'

Here C is the forward curl and C* its periodic transpose. The last
line uses the newly arrived current. The uniform bias drops out of C*.
One old electric link and its stored potential suffice for the rounded
phase. Positive hops read at the tail and negative hops conjugate that
same link. The walk consumes no future field. Although written as
successive gathers, a crossing depends only on the two endpoint coins
and that link. The two curls together read the local square including
diagonals. Whole-grid reductions, comparisons and detectors never steer
the motion.

The unrounded potential obeys C a=b. The phase count is nearest integer
to a/D in the real embedding, ties to even. Bound cosines by repeated
half angles with outward integer square roots. Enclose the signed sum,
doubling precision if a nonrational link touches a decision boundary.
A nonzero higher coefficient excludes a rational tie by linear
independence. The solver uses no floating phase decisions. The rounded
loop can differ from the unrounded flux. Both gauges still have the
same compact loop because the frame change is an integer gradient.
The factor z^(-xy) is single valued around the box since q divides 96.

### What the energy equality means

Use normalized variables here. For U the current unitary, monitor
K=-Im <psi,U psi>. A positive-phase XB-7 eigenmode exp(i theta)
contributes -sin(theta). This estimates signed quasienergy on a chosen
branch. It can be negative, and has no globally monotone interpretation
across all walk bands. The second diagnostic 1-Re <U> is positive or
zero. It orders the positive-phase low modes differently.

The new K can be measured from adjacent states because
<psi',U' psi'>=<psi,U' psi> when psi'=U' psi. The independent switch
calculation scatters only across edges whose phase changed, applying
both directions to the old spinor. Their contribution L equals the
change in K. A constant unitary therefore keeps K exactly fixed.

The field shadow above the bias is Hx=sum(E²+4b²-b C E)/2.
The omitted constant is 18,432. Both cross terms vanish by periodicity
and zero net excess flux. Dot the Ampere change with E+E', move C*
to C in the sum, and insert 4(b'-b)=-C E. The curl terms cancel
the change of 4b²-b C E, leaving Hx'-Hx=-W for W=J·(E+E')/2.
Independently book W-L to support. This identifies the work of the
prescribed source and the cost of switching phases. Support is a
signed account with no separate equation of motion. It has no
positivity constraint. Exact closure alone supplies no evidence for
a self-powered orbit or radiative damping.

The code stores K and Re <U> in 4D units and all energy sums in
4D² units. The field, switch and joint identities are checked at
each step. For each printed ledger digest, at t=0..124 append five
rows in order, k, re, field, support, total. Each row is the decimal
coefficient vector in ascending order with one space between integers
and a final LF. The total excludes only the uniform constant. The
digest covers only the exact energy records.

### Worked check

At the last x column, place (-1,1,1,1) at y=0 in gauge A.
The raw G mix sends (4,0,0,0). The first hop crosses the seam,
arriving in the west slot with charge 4. Ex on the crossed link is
-4, b is zero and the excess field energy is 8, balanced by -8 on
support. At the next step the faces just north and south of the link
have b=+1 and -1, respectively. ON adds one count to its phase.
A separate adjacent-site launch checks interference after that kick.

## Replication

Base 2688319f0f1e4514d2fa229800e6a20cd03a5aea. I wrote and hashed
the registration before any XB-9 execution and committed it locally
as f008dce0f78fcb5a49c3a711cae9ff9ed32c6472. This is local ordering
evidence, without an independent timestamp. The runner checks the
SHA-256 digest below at entry and inside each case.

    71bc666030de62f0afbf45a6c866a1917f9bd0aa47a9e4f65d7cdac8b17a381d

Python 3.12.16, NumPy 2.3.5 and pytest 9.2.0. From the repository root

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    python -u experiments/walk_radiate9.py
    python experiments/walk_radiate9_mutants.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_radiate9*.py

An optional existing directory named by XB9_PROGRESS receives just the
latest tick per case. The first setup attempt stopped before the first
hop because array padding supplied non-Python integers. I allocated a
Python-integer zero array and copied in the unchanged rounded packet.
I widened the initial overlap scale to admit odd coefficients. The
plan, packet, law, forecasts and gates were unchanged. The only runner
change during computation was a type comment, checked by comparing
parsed syntax trees and verifying identical compiled code objects.

The independent oracle counts sends, scatters face boundaries and
bounds nested radicals on a 16-square grid for seven hops in A one-way
and B ON. Other tests cross-check the unperturbed walk against XB-7,
the ledger against physical complex arithmetic on instantaneous
slices, and near-boundary rounding against integer inequalities.
The mutant suite changes one source expression at a time in memory.
Its tag is the first 16 SHA-256 hex digits of the probe name, old
expression and replacement, each followed by LF. A kill requires a
changed observation or a named invariant failure on the history probe.
Syntax errors and other exceptions abort the suite.

The focused suite passed 23 tests and detected all 35 mutations.
Ruff 0.17.8 check and format --check and mypy 2.5.0 passed on the
six new Python files. The full experiment took 46 min 13.5 s on the
shared host. It exited zero on completing the measurements. Read the
printed conjunction for the scientific result. The successful runner,
mutation, test and static-check commands all had empty stderr.
The time shown by pytest can change.

## Preserving the earlier experiments

All 1,427 paths in the base tree were compared with their Git blobs,
including the older code, registrations and transcripts. The file
manifest SHA-256 is
a0d8bd977e41f40e51f7a8f26bc7192924f4ae459fd0aa78673af7f235d78a77.
In base git ls-tree -r --name-only -z order, append each literal path
and its NUL followed by the raw 32-byte SHA-256 of the file.
The old runners import none of the new modules.

The replay labels in the handoff use the following Python commands.
Set the same environment as above, PYTHONHASHSEED=0 and LC_ALL=C.UTF-8.
For the eight families other than XB7B, suffix m means insert
_mutants immediately before .py in the corresponding main command.

| Label | Python script and arguments |
|---|---|
| XB3 | experiments/walk_plasma3.py |
| XB3b | tests/test_walk_plasma3.py |
| XB4 | experiments/walk_plasma4.py |
| XB5 | experiments/walk_light5.py |
| XB6 | experiments/walk_light6.py |
| XB7 | experiments/walk_landau7.py |
| XB7B | experiments/walk_landau7_feedback.py |
| XB7w | tests/test_walk_landau7.py |
| XB8 | experiments/walk_crossed8.py |
| DB | experiments/walk_light_chiral.py |
| DBp | experiments/walk_light_chiral.py --predict |
| EA | experiments/walk_instability.py |

Compare the reference run-note blocks byte for byte, including
final LF. Remove the four Markdown indentation spaces from XB3,
XB4, XB7 and XB8 where present. DBp is the prediction prefix of DB.
EA and EAm use the raw streams from EA-handoff_ChatGPT_2026-12-27a.txt
because the EA note gives the earlier runs' digests. The reference
sizes and hashes for EA and EAm are 6,847 bytes,
5479b3c8c2b6d256279329eb6d3396fedc720f9391d631721767bbb17ede75b2
and 2,462 bytes,
49dd52ed466dfd1265753d25fec11419d07bfbc5c5ad5959a9877d480d6e231e.
The prior focused suite passed 223 tests.

    python -m pytest -q tests/test_walk_plasma3.py tests/test_walk_plasma4.py \
        tests/test_walk_light.py tests/test_walk_light6.py tests/test_walk_landau7.py \
        tests/test_walk_crossed8.py tests/test_walk_light_chiral.py \
        tests/test_walk_instability.py tests/test_walk_waves.py \
        tests/test_walk_light_oracle.py tests/test_rational_phase_walk.py

The handoff includes all 20 replay streams. Each matched the original
bytes, exited zero and had empty stderr. This includes the original
XB-7 failed conjunction. The unchanged source tree was replayed in a
separate checkout of the pinned base. On the shared machine, the
launchers restricted processor affinity and capped worker pools at
two for XB5, XB6, DB, XB8 and EA there. The other streams kept their
original worker counts. DB and XB8 also reproduced on the candidate
checkout with the default pools. The worker cap affected scheduling
only. No existing script or reference block was edited.

## XB-9 stdout

4888 bytes, SHA-256 e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b.

~~~text
XB-9 rule=0x52500008 registration_sha256=71bc666030de62f0afbf45a6c866a1917f9bd0aa47a9e4f65d7cdac8b17a381d L=96 ticks=124 gauges=A,B bias_energy=18432
q=16 T_XB7=19.7378021 target_f=0.050664202 N=1099510193681
 one-way paired_slices=125 exact=PASS first_link=-1 ledger_sha256=de2bba1a5c08fea7c8627e6009b244bc8ff649f6f5266e927e381511eb755355
  orbit_f=0.050664318 radius=1.2263767 turns=6.282376 max_step=0.318525 seam=2.4407e-08
  literal16=[10, 10, 9, 9] literal24=[18, 18, 17, 17] arrival16=25 arrival24=40 delay=15
  EyB_E=+2.252278e-04 ExB_N=-2.575253e-04 EyB_W=-2.195973e-04 ExB_S=+2.209451e-04
  corr_EW=-0.954325 corr_NS=-0.958902 rms_b=1.059510e-02 rms_j=1.453395e-08
  bin=415 field_f=0.050659180 rel=0.000099
  orbit=PASS timing=PASS outward=PASS opposite=PASS clean=PASS frequency=PASS radiation=PASS
  t=  0 K=-0.55320705110 1-Re=0.18238580519 H_excess=+0.00000000000 support=+0.00000000000
  t= 31 K=-0.55320705110 1-Re=0.18238580519 H_excess=+2.72606360757 support=-2.72606360757
  t= 62 K=-0.55320705110 1-Re=0.18238580519 H_excess=+3.40098121940 support=-3.40098121940
  t= 93 K=-0.55320705110 1-Re=0.18238580519 H_excess=+4.76350446455 support=-4.76350446455
  t=124 K=-0.55320705110 1-Re=0.18238580519 H_excess=+5.87468023249 support=-5.87468023249
 ON paired_slices=125 exact=PASS first_link=11 ledger_sha256=9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90
  orbit_f=0.036618337 radius=0.8950001 turns=5.605433 max_step=1.168968 seam=1.2829e-07
  literal16=[10, 10, 9, 9] literal24=[18, 18, 17, 17] arrival16=24 arrival24=40 delay=16
  EyB_E=+1.821102e-04 ExB_N=-2.243196e-04 EyB_W=-1.533033e-04 ExB_S=+1.731028e-04
  corr_EW=-0.484755 corr_NS=-0.684174 rms_b=9.365532e-03 rms_j=1.590903e-06
  bin=429 field_f=0.052368164 rel=0.033632
  orbit=FAIL timing=PASS outward=PASS opposite=FAIL clean=PASS frequency=PASS radiation=FAIL
  t=  0 K=-0.55320705110 1-Re=0.18238580519 H_excess=+0.00000000000 support=+0.00000000000
  t= 31 K=-0.56908685466 1-Re=0.21918924718 H_excess=+2.72549481684 support=-2.70961501328
  t= 62 K=-0.54065390133 1-Re=0.23649416113 H_excess=+3.11100370622 support=-3.12355685599
  t= 93 K=-0.52360787623 1-Re=0.27287150572 H_excess=+4.08423010107 support=-4.11382927593
  t=124 K=-0.49864523143 1-Re=0.31742854556 H_excess=+4.47107622382 support=-4.52563804350
 first_rho=12 max_delta_rho=1.38422692e-01
 first_E=12 max_delta_E=3.19815674e-01
 delta_K=+5.45618196718e-02 delta_excitation=+1.35042740370e-01 return=PASS damping=FAIL case=FAIL
q=32 T_XB7=27.6335999 target_f=0.036187829 N=1099511862742
 one-way paired_slices=125 exact=PASS first_link=-1 ledger_sha256=860093e44658390c2ccf565f21f24deee4d1e66b4101cdf01c42fd6e25ac2482
  orbit_f=0.036187830 radius=1.7269183 turns=4.487291 max_step=0.227375 seam=6.9826e-13
  literal16=[2, 2, 2, 2] literal24=[10, 10, 9, 9] arrival16=21 arrival24=37 delay=16
  EyB_E=+1.593762e-04 ExB_N=-1.797454e-04 EyB_W=-1.341973e-04 ExB_S=+1.436816e-04
  corr_EW=-0.920311 corr_NS=-0.927532 rms_b=8.810808e-03 rms_j=3.263895e-13
  bin=296 field_f=0.036132812 rel=0.001520
  orbit=PASS timing=FAIL outward=PASS opposite=PASS clean=PASS frequency=PASS radiation=FAIL
  t=  0 K=-0.40913921785 1-Re=0.09460735084 H_excess=+0.00000000000 support=+0.00000000000
  t= 31 K=-0.40913921785 1-Re=0.09460735084 H_excess=+1.98389280160 support=-1.98389280160
  t= 62 K=-0.40913921785 1-Re=0.09460735084 H_excess=+2.83412059091 support=-2.83412059091
  t= 93 K=-0.40913921785 1-Re=0.09460735084 H_excess=+3.74238395793 support=-3.74238395793
  t=124 K=-0.40913921785 1-Re=0.09460735084 H_excess=+4.55209325417 support=-4.55209325417
 ON paired_slices=125 exact=PASS first_link=16 ledger_sha256=659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8
  orbit_f=0.031135591 radius=1.5269552 turns=4.529180 max_step=0.471047 seam=1.6917e-08
  literal16=[2, 2, 2, 2] literal24=[10, 10, 9, 9] arrival16=21 arrival24=37 delay=16
  EyB_E=+1.688823e-04 ExB_N=-1.573997e-04 EyB_W=-1.413623e-04 ExB_S=+1.069417e-04
  corr_EW=-0.679377 corr_NS=-0.862820 rms_b=8.483615e-03 rms_j=1.222111e-06
  bin=287 field_f=0.035034180 rel=0.031879
  orbit=FAIL timing=FAIL outward=PASS opposite=PASS clean=PASS frequency=PASS radiation=FAIL
  t=  0 K=-0.40913921785 1-Re=0.09460735084 H_excess=+0.00000000000 support=+0.00000000000
  t= 31 K=-0.40634945960 1-Re=0.09535566497 H_excess=+1.98033852870 support=-1.98312828694
  t= 62 K=-0.40907486203 1-Re=0.10408909276 H_excess=+2.68502286189 support=-2.68508721771
  t= 93 K=-0.40914716110 1-Re=0.11303760001 H_excess=+3.69584585764 support=-3.69583791439
  t=124 K=-0.40033045755 1-Re=0.11974816592 H_excess=+4.24865559339 support=-4.25746435369
 first_rho=17 max_delta_rho=6.02659525e-02
 first_E=17 max_delta_E=1.18809774e-01
 delta_K=+8.80876029471e-03 delta_excitation=+2.51408150817e-02 return=PASS damping=FAIL case=FAIL
XB-9 conjunction=FAIL cases=0/2 transitions=992
~~~

## XB-9 mutants stdout

1463 bytes, SHA-256 47de5f31347394edae6b62fe553a93e2d4abbfa133148797607bc6b130cab556.

~~~text
KILL periodic-power hop 86e1284eed1089d7
KILL reverse-frame frame bff3fefa40cedc31
KILL G-bypass hop 8fff0effc17bc4fb
KILL same-slot hop 710f2a46ce67214d
KILL swap-axes hop 1d067ec5e912b128
KILL no-conjugate hop 5d68d60aeeb6e0eb
KILL east-head-link hop d186e4df0da00516
KILL north-head-link hop 3a3388e943beabbc
KILL cyclic-product weight 64c0b07122771d16
KILL wrong-harmonic weight 1806b68bb0633fea
KILL ignore-x-head current 1535d76bd2c1892f
KILL ignore-y-head current 0c59dd671c0dd57a
KILL add-counterflow current 77ba0d67d7112c05
KILL wrong-charge current bb7e9fc4ffd9585b
KILL half-up round a77670dcdae43a0a
KILL wrong-cosine round 36eb83ca4c334046
KILL backward-curl curl 95e89f06b555c0d3
KILL dual-sign dual 8a54d3541757c76f
KILL no-stagger energy fe752abbb0314898
KILL bad-real-fold energy 450f63699697bfb0
KILL lose-switch switch 9565e04cf1daea52
KILL switch-reverse switch 7154fbeebcef4e97
KILL open-loop history 12adaf628192caba
KILL old-B Ampere 59d1899603415133
KILL plus-current Ampere 04af53f29f156209
KILL missing-kick kick 7a0ba5fa281fa612
KILL double-faraday Faraday 8baf8e647aad697a
KILL wrong-support joint-energy 0fa1858340c5b753
KILL no-work field-work 443d0bc2a28fa17a
KILL one-sample-front arrival24 32d50c2a352a061b
KILL radial-field eyb_e 3f2ab886cc092231
KILL late-E eyb_e 3e78e6d4f1f889aa
KILL wrong-pad field_f 167ce9677c33ee2e
KILL like-sign opposite e302ef4139849156
KILL zero-delay delay 54b47d4dbd3dce2b
XB-9 mutants killed=35/35
~~~
