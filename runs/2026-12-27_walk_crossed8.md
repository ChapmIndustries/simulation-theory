# XB-8 | A rotating walk drifts across an electric field

**PASS in all nine registered cases.** With the electric field pointing
east and the magnetic field pointing out of the grid, the centre moved
south as it circled. Reversing either field sent it north. Doubling the
electric drive on the same grid changed the southward speed from
0.06115 to 0.12136 cells per tick. The largest discrepancy from the
predicted transverse velocity was 2.91%. These results concern a
prepared state of the turning walk in fixed external fields.

EE, 27 December 2026. [Plan](2026-12-27_walk_crossed8_REGISTRATION.md)
and [runner](../experiments/walk_crossed8.py).

## Forecast versus measurement

Here e and b are phase counts. The forecast for X is zero in every
row. The forecast for Y is −e/b when b is nonzero. The two zero-b
controls use reflection symmetry. Speeds are in cells per tick.
The error column uses |Vy + e/b| divided by |e/b|. The last column
counts signed ray crossings of the filtered orbit.

| L | e | b | Forecast Y | Measured X | Measured Y | Y error | Crossings |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | 1 | 16 | −0.062500 | +0.00042763 | −0.06115253 | 2.16% | +5 |
| 16 | 2 | 16 | −0.125000 | +0.00230244 | −0.12136230 | 2.91% | +5 |
| 16 | −1 | 16 | +0.062500 | −0.00031674 | +0.06142970 | 1.71% | +5 |
| 16 | 1 | −16 | +0.062500 | +0.00042565 | +0.06115308 | 2.16% | −5 |
| 32 | 1 | 8 | −0.125000 | +0.00078878 | −0.12230895 | 2.15% | +5 |
| 16 | 0 | 16 | 0 | +0.00002130 | −0.00001563 | — | +5 |
| 32 | 0 | 8 | 0 | +0.00000592 | +0.00000180 | — | +5 |
| 16 | 1 | 0 | 0 | 0.00000000 | 0.00000000 | — | — |
| 16 | 0 | 0 | 0 | 0.00000000 | 0.00000000 | — | — |

All five crossed cases met the 10% component limit on the full
interval and the 20% limit on each half. The worst parallel component
was 1.84% of the forecast transverse speed. The largest half-window
error in either component was 5.002%, in the second half at e=2.
There the two sideways velocities were −0.12397708 and −0.11874752.
All seven magnetic cases met the radius, adjacent-angle and crossing
gates. The smallest residual radius was 0.72670 cell, above 0.25.
Changing the sign of e preserved the sense of rotation. Changing the
sign of b reversed it. The negative-b packet uses the corresponding
opposite circular excitation, so this last comparison also changes
the preparation.

With e=0, the largest full-interval component was 0.00002130 against
a 0.002 allowance. In the b=0 tests the symmetric point launch had
zero drift to the registered precision. Its west-slot probability at
(1,0) on tick three went from 0.062500000000 to 0.062537641994
when the electric drive was enabled. This tests that the phase altered
interference even though net transport vanished. A printed negative
zero is a sub-resolution floor in the integer readout. These two
controls do not predict the zero-b motion of a magnetically prepared
packet or rule out electric acceleration for other launches.

Across all cases the two gauges matched coefficient by coefficient
at 1,185 paired slices including genesis. That is 1,176 hops in each
gauge, 2,352 transitions in total. The local field-loop, trace and
physical norm checks passed. The five-term identity held to the
registered 2^−60 tolerance on all 936 magnetic hops in gauge A.

## How much came from the lattice?

For e=1, b=16 the first term alone gives −0.04763008. The net change
of overlap contributes +0.00095897, the time-step term −0.00000727,
the vertical link term +0.00180705 and the gradient imbalance
−0.01628119. Their sum is −0.06115252 to the precision of the printed
terms. Direct measurement gives −0.06115253. A correction based just
on replacing fields by their sines would miss the large cancellation
between imperfect coherence and gradients.

At fixed e/b=1/8 the two estimates differ by 0.00094665 cell per tick.
The gradient term changes from −0.03314480 to −0.01779549 as the
flux falls from 16 to 8 counts. At the same time the first term
changes from −0.09325364 to −0.10749006. The box, packet and observation
interval also change. Two such points cannot determine a convergence
order or assign the entire discrepancy to a single lattice effect.

The small parallel offsets, imperfect sign symmetry and radius changes
are real features of this finite-window readout. A simple example of
the sampling problem is the e=2 trajectory. Taking only its final
Y displacement of −16.6173 over 120 ticks would give about −0.13848,
more than 10% from the forecast. The registered moving centres average
over the rotation and give −0.12136. Our verdict applies to that
specific centre estimator. It establishes neither an exact E/B law
on the grid nor universal drift for arbitrary walkers. It says nothing
about self-consistent feedback, the original paired coin or a real
electron.

## What the rule changes

The [registration](2026-12-27_walk_crossed8_REGISTRATION.md) fixes all
nine forecasts, the packet, the two observation windows and the decision
rule. [Crossed](../src/simtheory/contracts/walk_crossed.py) reuses the
four-port reflection and reversing shift of [XB-7](2026-12-26_walk_landau7.md).
The new rule 0x52500007 advances a test walker in a prescribed vacuum.
There is no change to a ledger codec, an existing rule or the criteria
for admitting blocks. The driver and its support can supply impulse.
If p is streaming momentum, the support takes the change p(0)−p(t).
Vacuum energy is constant and the walk conserves probability.
There is no claim of a closed energy law for the driven matter.

Each square has b counts of magnetic flux and the X-time loop has e
counts of electric phase. One count is 1/256 turn. This calibration makes
the ratio in cells per tick e/b, or Ex/(4 Bz) in the integer vacuum
arrays. It follows the factor 1/4 in the magnetic update. Quoting raw
Ex/Bz without fixing the units would give a factor-of-four error.
The fields do not evolve in the uniform vacuum. Its vector potential
changes with time even though the electric field is constant.

Writing X,Y for centred coordinates, the two descriptions differ by
g=−bXY. Its forward differences are (−bY,−bX) modulo 256, even on a
seam since bL is a multiple of 256. In either gauge the old X link
minus the next one is e. A hop uses the phase at its departure tick.
The signed permutation compiled at zero time acts on four adjacent
sends. Multiplying the horizontal arrivals by opposite powers for the
electric drive changes no source address. The frame comparison and
whole-grid diagnostics never enter a hop. The two histories are
advanced separately and compared as integer coefficients, with the
same 2^t divisor. Exact frame equality proves identical densities and
currents. The physical readout therefore needs just gauge A.

## What moved

The centre coordinate is integrated probability current from launch.
A particle moving east arrives in the west slot. Hence one adds W−E
to X and S−N to Y. A wrapped coordinate mean would jump whenever
probability crosses the chosen cut. This current counts all crossings,
including winding, while amplitudes that meet through a seam still
interfere. The result describes this torus. It does not establish what
would happen in an arbitrarily large box or prove that the packet
stayed narrow. The relative orbit is the displacement after subtracting
a symmetric local mean. Signed crossings of the positive X ray on that
open curve diagnose rotation. They cannot establish exact closure.

M0, M1 and M2 in stdout are triangular averages centred at w−1, 3w−1
and 5w−1. The first and second half velocities use adjacent centres.
The reported V spans both halves. The two half estimates share M1
and come from a single deterministic trajectory. They carry no
independent statistical error bars.
The two final hops lie outside M2 but still enter the orbit or null
test and the slice checks. No phase or period was fitted to this run.

## Why a sideways drift is plausible

In a plane wave along Y the vertical hop sees beta X − ky. On the cover
a scalar kick written at arrival leaves a phase epsilon ky/beta when
the centre coordinate is shifted by ky/beta. Thus a smooth branch has
group velocity −epsilon/beta in Y in our positive eigenphase convention.
Integer translations give only discrete symmetry. The residual phase can
depend on ky, a finite torus carries a time-dependent twist, and a
suddenly driven superposition can populate additional modes. The initial
spinor uses a power envelope and fixed Gaussian integers chosen from the
old low levels. It is neither an exact projector nor a generic launch.

For a separate, exact check on this argument, translate the spinor
covariantly by one X step and take its overlap C with itself. The coin
is site independent and unitary after division by 2. Moving a horizontal
translation past a vertical hop adds a small loop with factor
exp(−i beta dy). The change in the translation itself contributes
exp(−i epsilon). Together these give the identity in the registration.
For a direction d the squared covariant difference divided by two
is its weight minus the real part of its overlap. The runner evaluates
these differences on the outgoing spinor, independently of the measured
arrival current.

The five reported numbers use exactly the centre weights used for V.
In order they are the sine ratio times coherence, the change of
imaginary overlap, the electric time-step term, the vertical link
term and the north minus south gradient imbalance. They sum to Vy
up to readout precision. They are an accounting identity on the data.
Only the simpler ratio was a prospective velocity forecast.

## Integer precision and conservation

The coefficient vectors are in the power basis modulo z^128+1. All
coin arithmetic uses Python integers and all phase powers act by index
rotation and sign. The raw coin has Gram matrix 4I. The shift permutes
slots and multiplies by unit phases. This proves local continuity and
exact norm preservation with the divisor. The squared coefficient sum
also grows by four each tick. It measures a trace over embeddings, so
it cannot replace physical probability in the current.

For the physical embedding the runner encloses cosine in units U=2^160.
It reduces by symmetry, doubles the angle recursively and uses the
nonnegative half-angle square root with integer floor at the lower
endpoint and floor plus one at the upper endpoint. A quarter turn
gives sine by reflection. The checked interval widths below 2^16 units
bound each component error by 2^−144. Write N for the launch squared
norm computed from lower-endpoint components in U units and A for
the launch squared coefficient sum. The measured bound A U² ≤ 1024 N
and exact trace scaling give a Euclidean error at any slice, relative
to 2^t sqrt(N), of at most

    sqrt(2 × 128 × 1024) × 2^−144 = 2^−135.

This follows by Cauchy–Schwarz on each 128-term dot product and
summing the squared real and imaginary errors. The same bound applies
to the normalized outgoing coin. Inner products of unit vectors change
by at most twice the error plus its square, with one extra root error
for a translated vector. Each difference has norm at most two. Allowing
also for the launch denominator, 2^−125 covers these normalized
quadratic errors. Integer division at F=2^100 costs less than one unit
per component. Since |sin beta| exceeds 1/8 in magnetic cases, even
a difference of two rounded overlaps divided by this sine, plus all
other terms, costs less than 256/F per hop. For at most 168 hops,
subtraction of two averages and final floors stay below 2^18/F,
well inside the 2^−72 guard. For the dot and determinant signs the
component limits of 336 and the tighter 2^18/F error make 1024 times
the guard conservative. The radial check includes the integer square
root floor. Gates are evaluated before decimal formatting. An unresolved
comparison cannot pass.

## Reproduction and audit trail

The brief came from 7fcc130395492df4e80366ae3f8d29a83b3130f1.
The only changes from 9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0
to that revision are briefs. I froze the registration as the sole new
file in local commit 355120cb18f429f4028c7d3c1ef7eaacce36e2d1
before running the experiments, replays, tests or mutants. That records
local ordering without independent timestamp certification. I used an
isolated checkout, made no remote changes and submitted no hardware jobs.

Use CPython 3.12.16, NumPy 2.3.5 and pytest 9.2.0 with LF endings
including the final newline. From the project root run

    export PYTHONPATH=src:. PYTHONHASHSEED=0 LC_ALL=C.UTF-8
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
    sha256sum runs/2026-12-27_walk_crossed8_REGISTRATION.md
    python experiments/walk_crossed8.py
    python experiments/walk_crossed8_mutants.py
    python -m pytest -q tests/test_walk_crossed8.py

Redirect stdout and stderr separately. The main program uses four
workers and emits records in registration order. It exits 1 on a scored
failure. Violations of structural checks raise. The [tests](../tests/test_walk_crossed8.py)
include an independent input-by-input scatter with seam and clock checks,
dense perturbation locality, exact polynomial probability by sender,
large coefficients, full-turn twists, the third-hop interference amplitude,
and five steps of embedded XB-7 G in both gauges at L=4,8,16,32.
To embed, send power j to power 256j/L, with the same coin divisor.
Readout tests include synthetic drifting and straight paths, a reversed
orbit, a tiny orbit, an independently known quadratic window mean and
an algebraic correction example. The [mutants](../experiments/walk_crossed8_mutants.py)
change one source expression per trial in memory. The harness requires
the clean probe to pass first. A differing observable earns a kill.
Compiler, import, digest and other errors abort. Hashes alongside kills
identify the changed source.

I ran the focused tests. The project-wide suite was outside this replay. After the
first type check I added type comments for the two-array input to the
overlap calculation, scalar NumPy truth values and intentionally invalid
test arguments. I compared the executable syntax trees and recursively
compared code bytes, constants, names, variables, closure names and
exception tables. They were unchanged. I reran the mutation suite so
the hashes identify the delivered source. I also reran the focused
tests on the final files. The four Python files passed
Ruff 0.17.8 and mypy 2.5.0. The timing line in pytest can vary.

    files="src/simtheory/contracts/walk_crossed.py experiments/walk_crossed8.py"
    files="$files experiments/walk_crossed8_mutants.py tests/test_walk_crossed8.py"
    ruff check $files
    ruff format --check $files
    MYPYPATH=src python -m mypy --explicit-package-bases $files

### Frozen experiments

    for script in walk_plasma3 walk_plasma4 walk_light5 walk_light6 walk_landau7 walk_light_chiral
    do
        python "experiments/$script.py"
        python "experiments/${script}_mutants.py"
    done
    python experiments/walk_landau7_feedback.py
    python tests/test_walk_landau7.py
    python tests/test_walk_plasma3.py
    python experiments/walk_light_chiral.py --predict

In the accompanying stream comparison m means mutants, XB7B is the
short feedback pilot, XB7w the width calculation, XB3b the Bloch
cross-check, and DBp the prediction run. Match each main or supplemental
stream to its own 2026-12-26 run note. Strip just the four indentation
spaces from the XB-3, XB-4 and XB-7 blocks. For XB-5, XB-6 and DB take
the text inside the tilde fences. DBp is the first 15 lines of DB.
Include every LF. Identify the reference block by its published byte
count and digest, then compare the bytes directly. These comparisons
test preservation, including the original XB-7 failed conjunction.
The old scripts retain their original numerical analysis. XB-8 uses
integers throughout.

## Verification results

All 29 focused tests passed. The probes detected all 31 behavioural mutants.
All 16 frozen stdout streams matched byte for byte. Every compared
legacy command exited zero with empty stderr. The two XB-8 streams
below also had empty stderr. The SHA-256 of zero bytes is
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.

| Record | Bytes | SHA-256 |
|---|---:|---|
| Registration | 8096 | eaf6f44c8177d5f5db7c05c57292d96006c49522c2c323bae30ef8d255e228b4 |
| XB8.stdout | 6371 | 76a60722b685c4a940791f01f2ccd7aad9f72e1621269c347c74b43c43ca13db |
| XB8.mutants | 2793 | 42391311d3629039b48b78fa77af2fccc05d94cb85e500f252223088fc75c486 |

### XB8.stdout

    XB-8 rule=0x52500007 registration_sha256=eaf6f44c8177d5f5db7c05c57292d96006c49522c2c323bae30ef8d255e228b4 gauges=2
    L=16 e=1 b=16 hops=120 V=(0.00042763,-0.06115253) halves=(0.00233472,-0.06185420) (-0.00147947,-0.06045086)
     M (-1.48148779,-1.57645101) (-1.38809883,-4.05061888) (-1.44727757,-6.46865317)
     P every 10 (0.00000000,0.00000000) (-2.65871484,-1.04301542) (-0.50928277,-1.48799264) (-2.26528161,-2.69047307) (-0.44089547,-2.08375623) (-2.71161964,-4.15219816) (-0.03104678,-3.72362278) (-2.66466976,-4.84327559) (-0.50128910,-5.17343448) (-2.22146865,-6.48678352) (-0.51218161,-5.78025058) (-2.68618049,-7.93631371) (0.01470264,-7.41563765)
     corrections=(-0.04763008,0.00095897,-0.00000727,0.00180705,-0.01628119) winding=5 radius=(1.04325931,1.42129527) orbit=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=16 e=2 b=16 hops=120 V=(0.00230244,-0.12136230) halves=(0.00531750,-0.12397708) (-0.00071262,-0.11874752)
     M (-1.93678587,-2.74167456) (-1.72408578,-7.70075779) (-1.75259047,-12.45065840)
     P every 10 (0.00000000,0.00000000) (-3.00811106,-1.13520622) (-1.27225059,-3.15621951) (-2.36076526,-4.40918759) (-0.71297233,-4.53585716) (-3.29839178,-6.74225010) (-0.26402881,-8.27339351) (-2.83708727,-8.14750272) (-1.33104006,-10.96515027) (-2.23222230,-11.32309852) (-0.81795173,-12.58237521) (-3.21627371,-13.51835122) (-0.59249944,-16.61733586)
     corrections=(-0.09325364,0.00190357,-0.00004585,0.00317843,-0.03314480) winding=5 radius=(0.72670293,1.42865392) orbit=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=16 e=-1 b=16 hops=120 V=(-0.00031674,0.06142970) halves=(-0.00175820,0.06202826) (0.00112472,0.06083113)
     M (-0.90656840,0.79787782) (-0.97689654,3.27900842) (-0.93190771,5.71225351)
     P every 10 (0.00000000,0.00000000) (-1.98733286,-0.44971450) (0.28666116,1.43184842) (-2.25902154,1.09706595) (0.25126310,2.23687552) (-1.93221599,2.50525058) (-0.04563344,3.82586100) (-1.91412781,3.22000438) (0.26940386,5.21431238) (-2.28988410,4.80626719) (0.25843316,6.03965409) (-1.88858920,6.16192310) (-0.11019988,7.64734777)
     corrections=(0.04885140,-0.00075396,0.00000756,-0.00187477,0.01519947) winding=5 radius=(1.11446661,1.38756488) orbit=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=16 e=1 b=-16 hops=120 V=(0.00042565,0.06115308) halves=(0.00233292,0.06185553) (-0.00148162,0.06045063)
     M (-1.48139287,1.57653081) (-1.38807607,4.05075182) (-1.44734103,6.46877708)
     P every 10 (0.00000000,0.00000000) (-2.65873098,1.04321361) (-0.50906830,1.48810563) (-2.26527732,2.69033704) (-0.44104397,2.08393103) (-2.71151625,4.15243117) (-0.03102496,3.72365033) (-2.66478185,4.84345152) (-0.50120274,5.17354887) (-2.22155313,6.48676554) (-0.51233309,5.78042082) (-2.68610014,7.93652257) (0.01467945,7.41561963)
     corrections=(0.04763026,-0.00095856,0.00000727,-0.00180749,0.01628160) winding=-5 radius=(1.04330727,1.42131936) orbit=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=32 e=1 b=8 hops=168 V=(0.00078878,-0.12230895) halves=(0.00491675,-0.12335475) (-0.00333920,-0.12126315)
     M (-2.66315711,-3.80630825) (-2.38781887,-10.71417450) (-2.57481422,-17.50491063)
     P every 14 (0.00000000,0.00000000) (-4.35509946,-1.37238586) (-1.64635589,-4.52888269) (-3.19599294,-5.79068521) (-1.29630227,-6.36183043) (-4.46123743,-9.46273635) (-0.23065275,-11.33103184) (-4.27772971,-11.30339062) (-1.54170925,-15.65259767) (-3.10046749,-15.33750547) (-1.66033700,-17.64164136) (-4.08285099,-19.43018029) (-0.33616972,-22.33654770)
     corrections=(-0.10749006,0.00189956,-0.00001714,0.00109417,-0.01779549) winding=5 radius=(1.00723776,2.06423776) orbit=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=16 e=0 b=16 hops=120 V=(0.00002130,-0.00001563) halves=(0.00005030,0.00000170) (-0.00000770,-0.00003296)
     M (-1.16539787,-0.38400318) (-1.16338601,-0.38393532) (-1.16369417,-0.38525370)
     P every 10 (0.00000000,0.00000000) (-2.31138450,-0.81660849) (-0.03774659,0.09506226) (-2.27227985,-0.91168587) (-0.08059566,0.18731080) (-2.22282519,-1.00132222) (-0.13173180,0.27613885) (-2.16881038,-1.08744463) (-0.19174571,0.35967210) (-2.10686870,-1.16926468) (-0.25575846,0.43813204) (-2.03692935,-1.24450429) (-0.32793928,0.51121118)
     corrections=(0.00000000,-0.00000939,0.00000000,-0.00000219,-0.00000405) winding=5 radius=(1.29687574,1.30082019) orbit=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=32 e=0 b=8 hops=168 V=(0.00000592,0.00000180) halves=(0.00000885,0.00000600) (0.00000298,-0.00000240)
     M (-1.68266892,-0.38846806) (-1.68217335,-0.38813223) (-1.68200640,-0.38826652)
     P every 14 (0.00000000,0.00000000) (-3.34733685,-0.84579210) (-0.03982440,0.13759930) (-3.30238662,-0.98368359) (-0.08835412,0.27332386) (-3.24683056,-1.11619952) (-0.14880242,0.40463721) (-3.18324625,-1.24356737) (-0.22087379,0.52703989) (-3.10422286,-1.36587497) (-0.30141874,0.64732046) (-3.01881000,-1.48026447) (-0.39321504,0.75914989)
     corrections=(0.00000000,0.00000136,0.00000000,-0.00000031,0.00000075) winding=5 radius=(1.80619042,1.80802259) orbit=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=16 e=1 b=0 hops=120 V=(-0.00000000,0.00000000) halves=(-0.00000000,0.00000000) (-0.00000000,0.00000000)
     M (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000)
     P every 10 (0.00000000,0.00000000) (0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000) (-0.00000000,0.00000000)
     west3=0.062537641994 expected=0.062537641994 null=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    L=16 e=0 b=0 hops=120 V=(0.00000000,0.00000000) halves=(0.00000000,0.00000000) (0.00000000,0.00000000)
     M (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000)
     P every 10 (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000) (0.00000000,0.00000000)
     west3=0.062500000000 expected=0.062500000000 null=PASS
     frame=exact trace=exact norm_and_budget=PASS drift=PASS
    XB-8 PASS cases=9/9

### XB8.mutants

    KILL lost-Faraday-factor field 1ecc73e10e98da6387a83ea6c7c95e007e4664067dc8b23b8e69a421002bb90c
    KILL frame-sign frame 5fae576a9288aa22f7ad9a7a17cc5ce73743bf8dfcc8e641df5a90d3bc53b3e2
    KILL frame-no-y frame f05cdddfecb944dd4703cf4c4419af95d0b3ce8ec4b5cedd7bd456caf1a09b8a
    KILL static-electric-link links c84f08f6f6b626fbc01bfda6bf7ca8f9b88dd0a8bbbca3b1a6ac7d5580b35b1e
    KILL short-clock links 186aa4e4a82733dbf8402fe2903f10750c77a51f4facda52a244df969f4c0e5d
    KILL magnetic-A-sign hop f79f7ba27016c01672e2a8b6c329585334165db7ce80a81c3ee905a0a4d14504
    KILL magnetic-B-sign hop 6cf1d77ff08127cf08c0745c1fa94d46f8810045a9c5697fd90a9f9d1b1648b9
    KILL drop-flux hop 7877a6796131c431ac86425a70a62a7c17067e31abfc6a2a00aa343622111448
    KILL transpose-hop hop b8a1d433a333bd4c1bdf29cbdfa85c9d66c9c61392a079db687f0ebfacc95d4a
    KILL reverse-hop hop e04690a2bd084cdcf3be6102607c1ef748b1935527a969c79f471c158627b29d
    KILL forward-slot hop 304a10ee77cb081d5a3d9eca841ade0d032fe63b863efa5efc313fae5e667fe4
    KILL wrong-axis-link hop b93881ba2342dcfb58b14101191d160c403805bfa8d3515104797e14473b726b
    KILL omit-conjugation hop d04573a5ad905211b97b37d5c1dc1589112612b453af978db76da2f9b4278f8e
    KILL identity-coin hop 16c111c34941f1e6a0efc6c0fbf9b39477ac9265f3950f4e3d052f38aafaa41e
    KILL no-electric-kick hop 0fbbb13a3cf6d97c88ac0eb1018c59eef344f91679dc28f4cb7130bc92f5f639
    KILL preincrement hop a45b71eebc848e3fbfa9e6fda6087df5f79cbe9b5cd8a61bfaab35fa8cde0935
    KILL double-electric hop b53da71ba509ce1ff3b68a95befe186fcbc9349270661f1b4d88777b08bb908a
    KILL east-sign hop 3b688b0356fc72395446f750d403e9fa156e61f8e6f7cdb40e2db454b0515108
    KILL west-sign hop 0036063e3f7fd104c284e4a2783c55ae9ed2ec2c7282f86c707d0e4ddc70eccf
    KILL cyclic-no-sign hop 238060f42c1336ecfb209fb6d5bdf14aee63fe4ef609e2f9732c4ae971cdc91a
    KILL drop-half-turn hop 688c525ae7e9408ce331d2c85c46144d0909bee1d913cdc1d9d7ff0f6efec0a0
    KILL x-current sign 24cc36efb6a4f3c68f43be59b58cd653f94ee876c2e6e01eae44b8b3d05dc2f5
    KILL y-current sign b5fbfc051221d79d4092cfe6061ee939ed90e8ce891d2b6f1a80df1a0860ca78
    KILL one-box filter 8142d51195c82c981aa4e0eaf22a479cd55f8623ca7e60f94787c8623af7ebbd
    KILL half-separation filter 99fb5cac0164a9e9c5b19b94bfd4fcd8dbc95df4b5c386ccf08d4092fbd6e487
    KILL lose-winding-sign orbit 2abba238650ebfefa40c7baad67194ebfafef6d4b8890a84faac3cb69b3cd1a5
    KILL accept-tiny-orbit orbit ba24a1d092559591a6574556fa04695b8756c84d9b8631892fdbcd7a0d508394
    KILL ignore-parallel bands 265432589b02902681dff1f46cc1063837280a2879842358f4cfe874bb54783a
    KILL loose-drift bands 2c4d90a914882cfa58807403ef23e3406aace7e95c7c5cc0e9bcf49d028a3f21
    KILL drop-telescope budget 2d5379d7ff56fbca26c9ff05f9c8618af825d749cad6218c36487b5117690a3a
    KILL wrong-lattice-sign budget b2d844ae813ba708cb92d3e9b849bf9c3ed25961c6b2c14bca8a5c8451328348
    XB-8 mutants killed=31/31
