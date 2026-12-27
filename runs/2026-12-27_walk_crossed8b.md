# XB-8b | Finer fields reduce the error, but the rate depends on how it is measured

**Registered FAIL.** On the four progressively larger grids the transverse
error fell from 73.50% to 2.14%. The fitted exponent of 1.926 passed its
own test. Holding the grid at 32 by 32 changed that exponent to 2.078,
outside the registered interval [1,2]. Eight of eleven matched rows
missed a component or net bound. The asymmetric electric control passed.
Both signs of the drive gave a 256-tick period inferred from the current.

**One-core reproduction.** The final Python reference took 654.745 s
elapsed and the optional accelerated replay took 221.249 s, including
compilation. Both finished within 30 minutes on one logical CPU apiece.
Under heavier contention the original Python run took 73 min 42 s elapsed.
All four runs produced identical output. See the timing table below.

GD, 27 December 2026. [Plan](2026-12-27_walk_crossed8b_REGISTRATION.md)
and [runner](../experiments/walk_crossed8b.py). These are finite, imposed
backgrounds for the XB-8 integer walk. Arnault and Debbasch already
reported weak-field crossed-field drift and Bloch oscillations in a
two-dimensional discrete-time quantum walk (Phys. Rev. A 93, 052301,
2016, [arXiv:1508.00038](https://arxiv.org/abs/1508.00038)). The test
here concerns quantitative accuracy for this integer rule and launch.

## What the raw velocities show

Positive b points out of the grid. At e/b = Ex/(4 Bz) = 1/8 the forecast
is south at 0.125 cell per tick. A positive signed error delta = 1+8 Vy
means a shortfall. Above 100% it means motion north. Each row uses the
registered width s=1 and matched centre window w. The percentage limit
is the tighter of the summed term allowances and the two net caps.

| L | b | e | w | Vx | Vy | delta (%) | net limit (%) | Missed gates |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 64 | 8 | 10 | -0.00649585 | -0.03312919 | 73.497 | 33.333 | A,net |
| 8 | 64 | 8 | 10 | -0.00070380 | +0.02201873 | 117.615 | 33.333 | A,net |
| 16 | 64 | 8 | 10 | -0.00450340 | +0.01352115 | 110.817 | 33.333 | A,net |
| 32 | 64 | 8 | 10 | -0.00249410 | +0.01519863 | 112.159 | 33.333 | A,net |
| 8 | 32 | 4 | 14 | -0.01682095 | -0.06815924 | 45.473 | 33.333 | A,net |
| 16 | 32 | 4 | 14 | -0.00632320 | -0.07547983 | 39.616 | 33.333 | A,net |
| 32 | 32 | 4 | 14 | -0.00082922 | -0.07951340 | 36.389 | 33.333 | A,net |
| 32 | 24 | 3 | 16 | +0.00277580 | -0.11455339 | 8.357 | 22.605 | A |
| 16 | 16 | 2 | 20 | +0.00229878 | -0.12135421 | 2.917 | 12.304 | PASS |
| 32 | 16 | 2 | 20 | +0.00227395 | -0.12139646 | 2.883 | 12.304 | PASS |
| 32 | 8 | 1 | 28 | +0.00078041 | -0.12231907 | 2.145 | 4.350 | PASS |

Index the field by q=256/b. The diagonal uses L=q. The L=32 series
holds the box fixed while the field, preparation and matched timing
change with q. The
b=24 row checks an intermediate field and has no weight in the exponent.
The finest point is common to both series. The windows on each history
also share data. The comparisons have no sampling error bars.

| Series | Window | Raw p | Local p for 4→8, 8→16, 16→32 | p after removing D |
|---|---|---:|---|---:|
| Diagonal | Matched | 1.925902 | 0.693, 3.963, 0.443 | 2.552677 |
| Diagonal | 28 | 2.277589 | 0.020, 7.402, -2.298 | 2.708455 |
| L=32 | Matched | 2.078374 | 1.624, 3.658, 0.427 | 2.713863 |
| L=32 | 28 | 2.320247 | 1.425, 6.142, -1.881 | 2.771754 |

The registered prediction was p=1.5 for the magnitude of the raw
error, with 1 to 2 accepted only under strict decrease at every
doubling. Both matched error sequences decrease. The fixed-box slope fails on the
high side. The successive slopes vary enough that a single power is a
poor description. The steep middle interval drives much of the fitted
rate. At common w=28 the error actually increases in the last interval
for both series. The full set therefore does not establish an asymptotic order. Q=256 allows no further positive step down at this
ratio with integer e. On the diagonal the box width in magnetic
lengths grows as sqrt(L).

## Where the forecast breaks

All entries below are signed contributions in units of the target speed.
S measures the sine ratio alone. A adds coherence loss and the north
minus south gradient term H/r. D is the weighted change of imaginary
overlap, T the electric time step and B the vertical link phase.
Kp in B is a **sum** of two complex translation overlaps. Small mean
Im Kp is a separate hypothesis from a small N−S probability difference.

| L | b | S | Loss | H/r | A | D | T | B |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 64 | -0.56072 | +1.34414 | -0.18021 | +1.16393 | +0.01027 | -0.00368 | +0.12517 |
| 8 | 64 | -0.56072 | +1.36068 | +0.27822 | +1.63890 | -0.00011 | -0.00214 | +0.10022 |
| 16 | 64 | -0.56072 | +1.38694 | +0.18420 | +1.57113 | -0.00681 | -0.00252 | +0.10709 |
| 32 | 64 | -0.56072 | +1.38267 | +0.20594 | +1.58861 | -0.00251 | -0.00225 | +0.09846 |
| 8 | 32 | -0.10894 | +0.62686 | -0.17391 | +0.45295 | -0.00871 | -0.00277 | +0.12219 |
| 16 | 32 | -0.10894 | +0.59881 | -0.17363 | +0.42518 | -0.01574 | -0.00181 | +0.09747 |
| 32 | 32 | -0.10894 | +0.58390 | -0.17834 | +0.40556 | -0.01529 | -0.00132 | +0.08389 |
| 32 | 24 | -0.05930 | +0.41434 | -0.31105 | +0.10330 | -0.01074 | -0.00068 | +0.05100 |
| 16 | 16 | -0.02576 | +0.27970 | -0.26504 | +0.01466 | +0.01521 | -0.00037 | +0.02543 |
| 32 | 16 | -0.02576 | +0.27971 | -0.26492 | +0.01479 | +0.01488 | -0.00037 | +0.02528 |
| 32 | 8 | -0.00635 | +0.14608 | -0.14198 | +0.00411 | +0.01505 | -0.00014 | +0.00878 |

At b=64 the mean covariant overlap carries little of the expected
coherence. On widening from L=4 to L=8 even the gradient contribution
changes sign. A exceeds its beta²/4 allowance for every matched b=64,
32 and 24 row. At b=24 the net error is within its cap, so testing
individual terms catches a miss hidden by the sum. D, T and B meet
their separate limits throughout. At the weakest field D contributes
about 1.51 percentage points of the 2.14% shortfall. Removing D leaves
about 0.64%. This is a diagnostic on the same data. It cannot replace
the measured velocity in the rate test.

## Changing one input at a time

* **Box.** At b=64, e=8 and w=10 the signed Y velocity goes from
  −0.03313 to +0.02202, +0.01352 and +0.01520 as L doubles. The same
  open disk defines all four scalar seeds. The shifted spinor can wrap
  at preparation on the smallest box. At b=32 the change from L=8
  to 32 is about −0.01135 cell/tick. At b=16, e=2 and w=20 doubling
  L from 16 to 32 changes Vy by only −0.00004226 cell/tick.
* **Packet.** At L=b=16, e=2, w=20, the errors for widths 0.8, 1 and
  1.25 times the nominal magnetic length are 3.95%, 2.92% and 5.18%.
  Only the envelope changes. Actual scalar RMS radii appear in stdout.
  Those radii are for the input to the spinor construction.
* **Window.** At the same field and box with s=1, signed errors at
  w=16,20,24,28 are −1.062%, +2.917%, +0.512% and +0.436%. The
  shortest window crosses the target. The windows change both filter
  width and centre separation. None is selected after the fact.

At the fine end the window and width effects can exceed the change
from increasing the box. Even on the matched diagonal beta, the
envelope, its cutoff and the observation time all scale. The controls
identify sensitivities, without separating every interaction or proving
a continuum law. The s=1 records use the same preparation formula across
fields. They are new launches, so the old XB-8 numbers need not recur.

## A moving electric control

At b=0 the mode has kx=pi/4, ky=pi/2 and initial current near
−1/sqrt(7). The fixed-k sector spanned by V f and S V f obeys
U V f=S V f and U S V f=2 cos(omega) S V f−V f. A positive-phase
mode V f−exp(i omega) S V f gives the forecast velocity in the plan.
The time-dependent link shifts kinetic k by 2 pi e/256 per hop.
The overlap checks this phase winding. The blind lag search uses
arrival probabilities alone, with no field or momentum argument.

| e | First phase returns | Jx(33)−Jx(1) | Current lag | Max lag-256 defect | Max curve error |
|---:|---|---:|---:|---:|---:|
| +1 | 256, 512 | -0.12001250 | 256 | 0.02162410 | 0.010953191 |
| -1 | 256, 512 | +0.38517484 | 256 | 0.02162410 | 0.010953191 |
| 0 | Fixed throughout | < 0.00000001 in magnitude | — | — | 0.000000000000 (rounded) |

Each driven trace spans two cycles. Reversing e reverses the early
change. With e=0 the launch already carries current, which stays
constant within the static tolerance. A small nonzero lag defect in
the driven cases is consistent with a superposition of bands. Neither
a state recurrence nor exact single-band transport follows from this
timing result. The fields do not react to the walker.

## Integrity and provenance

The physics base is f86e8c2043e01327e27598da114368f10250e0ab.
The linked brief revision ffa969f0813420e5dbb36b7487c84938d9ddb449
changes only briefs. The registration was the sole change in local
commit 62ad2e53815716f003519955b01d9cefdc2a5f5a, before any GD
preparation or execution. This records local order without independent
timestamp certification. The runner checks the GD and XB-8 registrations.
Crossed and the XB-8 readout were used in place, without edits.

There are 11 ordinary and two changed-width magnetic histories. They
give 2,088 hops per gauge and 2,101 paired states including launch.
The three b=0 histories add 1,536 hops in A. Total production transitions
are 5,712. The two gauges coincide when b=0. Links, exact frame equality
where paired, trace, norm and the 2,088 per-hop translation budgets passed.
There are 25 magnetic window readouts and eight descriptive or gated slopes.

The spinors, step arithmetic and comparisons use unbounded integers.
Decimal at precision 60 defines launch constants and the beta input to
fixed-point caps. Root bounds use the XB-8 integer half-angle recursion.
Its width check and conditioning test give a relative embedding error
at most 2^−135 by Cauchy–Schwarz. The launch trace bound is preserved
because both trace and squared divisor multiply by four each step.
Inner products use the launch physical norm scaled by 4^t. With sin beta
above 1/8, 256/F per magnetic hop covers the fixed-point divisions and
the root errors as in XB-8. Even charging 168 hops twice and a factor
eight for relative errors costs less than 2^20/F. F=2^100 and the
inward guard is 2^−70. The electric current has no small divisor.
For the lag cost a per-current error of 2^−70 changes each squared
difference by at most 8 times that plus its quadratic remainder. Even
192 such charges fit below 2^−57. Rate gates compare products with
inward margins before the displayed logarithms are evaluated.

The independent test command recomputes the packet by integer scatter,
then propagates complex binary64 amplitudes with explicit rolls. It
measures departures, obtains H from J−Re Km and convolves the hop
weights directly. It compares the printed velocities and all five
terms, rates, electric samples and driven lags. This check has no vote
in the integer verdict. The mutant harness requires a passing unmutated
probe and a changed observable. Uncaught exceptions stop the harness.

### Timings and replication

| Implementation | Logical CPU | CPU seconds | Elapsed seconds | Elapsed under 1,800 s |
|---|---:|---:|---:|---|
| Python, first run | 7 | 978.437 | 4422.182 | No |
| Python, final files | 4 | 645.807 | 654.745 | Yes |
| GMP replay, first run | 4 | 240.869 | 1483.419 | Yes |
| GMP replay, final files | 5 | 220.581 | 221.249 | Yes |

Each command was pinned to one logical CPU. Times are from the shell,
separate from process output, with user and system time added for CPU
cost. The comparisons ran on a shared host with changing load. The
implementations sometimes overlapped on separate CPUs. These measurements
describe these runs and give no universal speedup factor. The first run
missed the elapsed target despite using less than 1,800 CPU seconds.
A four-hop timing probe was separate from the scored data.

I reran both on the delivered files after load dropped. The only Python
runner and replay driver edits between first and final runs were same-line
type-checker comments. In each case the marshalled code compiled under
the same filename matched. The complete 9,251-byte stdout and empty
stderr matched across all four runs. All results including the first
failure stand. No preparation, band or score was adjusted.

### Optional accelerated check

This additional implementation was written after the plan was frozen.
Its timing includes compilation. The scientific verdict uses the
full Crossed.step run with the registered gates.

The optional driver calls the unchanged Crossed rule to compile the
two signed gathers and frame map, launches the same spinors and checks
a full production hop in each frame. If g=gcd(32,e,b/2), all occupied
powers are multiples of g at launch and all subsequent twists preserve
that subspace. It verifies zeros off that subspace and checks the
retained launch values fit signed 64-bit transport. The C++17 helper
performs every coin, signed gather, twist, frame and trace comparison
and root dot product with unbounded GMP integers. It returns physical
integer numerators to the Python readout. No coefficient is evolved
in floating point. The compacted index and fixed-width driver protocol
are private to the local child process. The driver substitutes only the
trajectory generator in a private copy of the scoring module. It makes
no change to any imported production law.

With the optional toolchain enabled, the test suite compared every
returned current, overlap and term on 117 slices of five small histories
against the ordinary runner. These include both signs of e and a static
case. The full byte comparison covers the printed records, without
claiming a cross-implementation coefficient comparison at every tick.

All 36 focused tests passed and all 31 mutants were killed. The first
34 tests also passed alongside the 29 original XB-8 tests before adding
the independent full-budget test and transcript check. Ruff check and
format and mypy passed on the four new Python files. No full repository
suite or hardware run was performed.

For preservation, all 1,483 baseline files matched their Git blobs
byte for byte. The manifest appends each path in git ls-tree -r -z
order with a NUL then its raw SHA-256. Its SHA-256 is
e5b154a1e97894cbe443f5112456262872a2756802803a2608b778ede4300ba2.
The archived 22 main, mutant and supplemental streams for XB-3 through
XB-9, DB and EA also matched byte for byte. I extracted the raw fenced
stdout and stderr from FA-handoff_ChatGPT_2026-12-27b.txt, checked their
declared hashes and compared each stdout to the matching pinned run-note
block after undoing Markdown indentation or fences. DBp is the 15-line
prediction prefix. For EA and EAm the records are the raw bytes from
EA-handoff_ChatGPT_2026-12-27a.txt at the lengths and hashes printed in
the XB-9 note. The archive check is separate from a fresh replay.

Fresh legacy comparisons completed here (21 streams) were
XB3, XB3m, XB4, XB4m, XB5, XB5m, XB6, XB6m, XB7, XB7m, XB8, XB8m, XB9m, DB, DBm, EA, EAm, XB3b, XB7B, XB7w, DBp.
All 21 commands exited zero with empty stderr and stdout identical to
the reference bytes. I verified the XB-9 main archive and all inputs,
without repeating that one simulation. Its published elapsed time alone
was over 46 minutes. Its scientific FAIL stands. No frozen entry point imports GD.

## Reproduce

From the pinned root with the supplied files and LF endings, use
CPython 3.12.16, NumPy 2.3.5, pytest 9.2.0, Ruff 0.17.8 and mypy 2.5.0.
Use a single available CPU index in each command. Here the final standard
run used CPU 4 and the final supplemental run used CPU 5.
The optional replay needs an LP64 host with a C++17 compiler (GCC 14.2.0
here), GMP and its C++ headers and libraries. Omit the replay and the
GD_TEST_GMP environment assignment for the Python-only workflow.

    export PYTHONPATH=src:. PYTHONHASHSEED=0 LC_ALL=C.UTF-8
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
    sha256sum runs/2026-12-27_walk_crossed8b_REGISTRATION.md
    time taskset -c 4 python experiments/walk_crossed8b.py > GD.stdout 2> GD.stderr
    taskset -c 7 python experiments/walk_crossed8b_mutants.py
    time taskset -c 5 python experiments/walk_crossed8b_replay.py > fast.stdout 2> fast.stderr
    cmp GD.stdout fast.stdout
    cmp GD.stderr fast.stderr
    GD_TEST_GMP=1 taskset -c 7 python -m pytest -q tests/test_walk_crossed8b.py
    taskset -c 4 python tests/test_walk_crossed8b.py GD.stdout
    files="experiments/walk_crossed8b.py experiments/walk_crossed8b_mutants.py experiments/walk_crossed8b_replay.py tests/test_walk_crossed8b.py"
    ruff check $files
    ruff format --check $files
    MYPYPATH=src python -m mypy --explicit-package-bases $files

The completed experiment exits zero even for scientific FAIL. Check
the printed conjunction. The handoff includes separate stdout and
stderr blocks. The pytest time varies.

| Record | Bytes | SHA-256 |
|---|---:|---|
| Registration | 9591 | bc77b8d900ab18b6f66877c96f4c81a57ec3fb1cace8e3760280d815e7703b34 |
| GD stdout | 9251 | 069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5 |
| GMP replay stdout | 9251 | 069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5 |
| Mutants stdout | 2730 | 6003920aaf4a5838cd7c44660196077fd66f81f3c773af2c852eee5b838f9d11 |
| Focused pytest stdout | 111 | 9d9fdd7cc48e4a4b3d01d411cdb8b6f998b4c21062b739546caa9230fb52a1ed |
| Independent check stdout | 79 | c42365750cca6222f3e155ae2c5be71afe6b96d9d79cb59fdbbbd7a5eabeb0c0 |
| Preservation stdout | 2233 | b315598417aadc460389875004a4957cad0fa8d4095e3426709447c4c2553a4d |
| Each stderr | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
