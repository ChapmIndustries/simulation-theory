# XB-15 | A moving centre and a resolved response at both charges

[Plan](2026-12-28_free_recoil_REGISTRATION.md) ·
[Contract](../docs/contracts/CONTRACT_MassiveWalker_v0.2.md) ·
[Runner](../experiments/free_recoil.py) ·
[Independent prediction](../src/simtheory/recoil_forecast.py)

Registration SHA-256 f381731ce9b655239b7cbef1fd2d4a193029c20c33f0ad3cb04ec0fe89fcaead.
Ruleset XB15-CIC24-R4096-M16-DRIFT-1. PD, 2026-12-28.

**Registered PASS.** Both charges moved the emitting distribution by
step 3. The smaller charge Q=8 changed the rotation on step 5.
The signed short-pulse predictions held exactly and both long-window
observables met the 10% bound at each charge. No support supplied work
or took momentum. The registered [XB-14 failure](2026-12-28_near_far.md)
stands for its original rule.

## Decisions

| Gate | Q=4 | Q=8 | Decisive check |
|---|---|---|---|
| A | PASS | PASS | Zero exact residuals, solvent accounts, recoil opposite the emitted free field after closure |
| B | PASS | PASS | Both velocity components, kinetic energy and ballistic positions at the preregistered times |
| C | PASS | PASS | RMS speed and mean kinetic energy over 1–216, each within 10% of the fixed-source prediction |
| D | PASS | PASS | Earlier debit below 0.1064452839, changed ray, translation current and both controls |

Use q=1/(256 Q). Energies and **ordinary** momenta throughout
are in q². Multiply by 1/1048576 for Q=4 or 1/4194304 for Q=8 to
compare absolute values. Velocities are cells/tick, positions cells.
A pair lists x then y. Displays below are rounded. All conservation
and short-pulse decisions use integer or rational equality.

## Motion changed the current

| Quantity | Q=4 | Q=8 |
|---|---|---|
| Sampled X at 3 in 1/2²⁴ cells | (-12, -24) | (-3, -6) |
| Nonzero links at 3 | 8 | 8 |
| First changed step | 3 | 5 |
| First changed bin | 4095 | 4095 |
| Loss before that turn | 0.00347000442411 | 0.0084327793804 |
| Minimum bin used through 216 | 4069 | 4089 |
| Peak loss at 194 | 0.106233185501 | 0.106452554644 |

A stationary Born transfer has only two source links. Nonzero transfers
off those links at step 3 detect mechanical feedback separately from
rotation feedback. At Q=8 the original half-bin loss was 0.125.
Here a loss strictly greater than 0.0078125 changes the turn. Equality
still rounds up. The new map resolves the old small-charge excursion.
It remains discrete. The first changed normalized amplitude vector was
checked against the unloaded complex power (11+i)^t. The frozen runs
independently matched that ray throughout.

## Exact free-wave prediction

The first move costs 1/976 and produces no momentum. At step 2 all
charged rows gave A=−(660,1331)/3631696. At step 3 of the short pulse
the return current leaves C=(11,−11)/(16·122²). See the contract for
the independent curl calculation. The kinematic predictions were A/M
and A·A/(2M) at 2, then C/M and C·C/(2M) through 16, M=16Q².
All exact residuals were zero, including position
(A+(t−3)C)/M from 3 through 16.

| Q | Step | Velocity, predicted = measured | T, predicted = measured |
|---|---|---|---|
| 4 | 2 | (-7.09895596988e-07, -1.43162278726e-06) | 3.26847432144e-10 |
| 4 | 3–16 | (1.80431797568e-07, -1.80431797568e-07) | 8.33424219483e-12 |
| 8 | 2 | (-1.77473899247e-07, -3.57905696815e-07) | 8.1711858036e-11 |
| 8 | 3–16 | (4.5107949392e-08, -4.5107949392e-08) | 2.08356054871e-12 |

Both short waves retained H=0.00378202920285 after
release. The field has nonzero energy and momentum while the current
and local work vanish after the return stroke.

## A fixed-source forecast for 216 ticks

Before evolving the moving source we calculated a binary64 prediction
for an unloaded, stationary pivot with angular advance w=2 atan(1/11).
At step t use current sin(w/2)/2 times
(sin((t−1/2)w),−cos((t−1/2)w)). Each Fourier mode evolves with forward
differences exp(i k)−1. Parseval's identity gives the opposite field
momentum U directly, without the live receipt code. The 512-square
calculation has disjoint periodic images. On a 256-square torus
outgoing fields can overlap, but no image reaches the impulse stencil
during 216 steps. Its total field momentum therefore has the same
increments. The largest component difference was 6.93889e-18.
No observed frequency, separation or impulse entered this prediction.

The mean L of |U|² was 3.722163561923138e-05. The forecasts are sqrt(L)/M
and L/(2M). These two summaries are algebraically linked for a fixed
mass. They test a single second moment with two stated tolerances.

| Q | Observable | Prediction | Measured | Relative error |
|---|---|---|---|---|
| 4 | RMS speed | 2.38318502529e-05 | 2.36774485424e-05 | -0.647880% |
| 4 | Mean kinetic | 7.26985070688e-08 | 7.17595608935e-08 | -1.291562% |
| 8 | RMS speed | 5.95796256322e-06 | 5.94842952156e-06 | -0.160005% |
| 8 | Mean kinetic | 1.81746267672e-08 | 1.81165126518e-08 | -0.319754% |

### Live state at 216

| Quantity | Q=4 | Q=8 |
|---|---|---|
| Position X | (-0.0001831370158, 7.92499583534e-05) | (-4.57778970054e-05, 1.54503083573e-05) |
| Recoil P | (-0.00222734378595, -0.00688606781717) | (-0.00241256315162, -0.00673896611227) |
| Velocity | (-8.70056166386e-06, -2.68987024108e-05) | (-2.35601870276e-06, -6.58102159401e-06) |
| Kinetic T | 1.02302715475e-07 | 2.50166627065e-08 |
| Field H | 0.0570178415977 | 0.0589868485876 |
| Net internal loss | 0.0570179439004 | 0.0589868736043 |
| Work on this step | -0.00320399887049 | -0.00333640333161 |

| Quantity | Q=4 | Q=8 |
|---|---|---|
| Inside momentum, R=8 | (0.00554469237298, 0.00349094427903) | (0.00576329377223, 0.00331868489) |
| Outside momentum, R=8 | (-0.00331734858704, 0.00339512353813) | (-0.0033507306206, 0.00342028122227) |

At 216 the momentum inside R=8 still contributed to the balance.
The residual in P+P_inside+P_outside was exactly zero. The cut assigns
each momentum product to its face anchor. There can be both bound and
travelling fields inside it. The internal loss includes H and T.

### Release at 217, then coast through 221

| Quantity | Q=4 | Q=8 |
|---|---|---|
| Position X | (-0.000191837577463, 5.23512559426e-05) | (-4.81339157082e-05, 8.86928676333e-06) |
| Recoil P | (0.00508874799103, -0.00508976978469) | (0.00528447145428, -0.00528476192468) |
| Velocity | (1.987792184e-05, -1.98819132215e-05) | (5.16061665457e-06, -5.16090031707e-06) |
| Kinetic T | 1.01174048003e-07 | 2.72726304451e-08 |
| Field H | 0.0785233481085 | 0.0830998803063 |
| Net internal loss | 0.0785234492826 | 0.0830999075789 |
| Work on this step | -0.0215055065108 | -0.0241130317186 |

The current that restores the launch distribution has a real cost and
changes the recoil direction. From 218 to 221 J and W were zero while
P, T, k and H were constant. At every height 217–221 charge vanished
sitewise and P was exactly minus the direct momentum of the remaining
source-free wave. Its momentum includes the final stroke. It would be
incorrect to apply that interpretation to the driven endpoint.

## Controls

The frozen read register stayed at Q² even while a separate finite
balance paid the signed costs. There was no external reservoir.

| Quantity | Q=4 | Q=8 |
|---|---|---|
| Position X | (-0.000182144908939, 5.34126071612e-05) | (-4.57410119211e-05, 1.3831440867e-05) |
| Recoil P | (-0.00244541198106, -0.00665375947292) | (-0.00244590222534, -0.00665711813392) |
| Velocity | (-9.55239055102e-06, -2.59912479411e-05) | (-2.38857639194e-06, -6.50109192766e-06) |
| Kinetic T | 9.81495212511e-08 | 2.45603806372e-08 |
| Field H | 0.059659035848 | 0.059665835939 |
| Net internal loss | 0.0596591339975 | 0.0596658604994 |
| Work on this step | -0.00338575012264 | -0.00338632910499 |

The two neutral runs kept k=Q² with zero deposited current, fields,
work, kinetic energy, momentum and displacement throughout 216 steps.
The rotation remained at 4096. Both controls used the same mass as
their live counterpart.

## Exactness, audit trail and limits

Across 1338 transitions, every proposal checked the normalized ray,
continuity, Gauss, zero net magnetic flux, signed field work, solvency,
joint energy and joint momentum. The launch support is absent, its
work receipt identically zero. The independent field observer used
face and link products for momentum and the R=4 boundary plus inner
shadow for energy. Additionally 60 direct whole-grid shadow and
momentum reconstructions passed. They covered 2, 3 and 216 for the
ordinary controls, those heights and 217–221 for live, and every height
1–16 for the short pulses. Per-step work and impulse are obtained by
nearest-neighbour receipt passes, never from a whole-grid correction.

The scalar and current transcript hashes encode one LF-terminated
line per transition with space-separated Python hex integers. Order
is t, h, D, F, four amplitude numerators, numerator/denominator pairs
for X, P, T, k, H, W, exterior shadow, field momentum and support work,
then (axis,x,y,value) by increasing nonzero link key. They exclude
individual mesh entries. Raw JSON and command streams are in the handoff.

| History | SHA-256 |
|---|---|
| pulse4 | 0e165f0e40a308c883a733ce67b45aaf912f69597a3a118c939d8f3b3bd1f617 |
| pulse8 | 52294efd528e678f7baf5356da6c02fe65639faac79d66299b5499bdd4993c54 |
| neutral4 | 388a417ede560bff5d19f7077d9935a5f3f859bb012e4446263ab1bbafce1ec0 |
| neutral8 | 5c554d8ab72ee1b778646789d81806679f3287c49fb63109d08b3cb2ed78890a |
| live4 | 7e1508db414442bc3f9533a876e7c0353047bd74f71fd2cdbda76f8de2f54fb6 |
| live8 | e9295e2a5e876b57e23eb465e6f49f6ebfdcc71668de841be235cf14670d40e6 |
| frozen4 | 9760b2ba25c313f181b0ba100010df435f5de861b4d010906fcc456806550c34 |
| frozen8 | 36abf332eab699725c859f6235b8b29505b93ea4361580d20acda5905988eafa |

This is a neutral composite with an internal orbit and a finite chart
|X_i|<=1. Position stays exact. The deposit uses a sample rounded
to 2^-24 cells. Internal momentum balance, inertia and angle dependence
are specified by the law. The
model does not derive a free charged elementary particle, continuous
rotational symmetry, quantum emission or a relativistic self-force.
The finite return stroke is a controlled way to isolate a free wave.
No convergence or far-zone result follows from the small excursions.

## Verification and reproduction

Base 3ebfda1ffbbb368444404d12f92e9cf671355626. A clone failed
certificate verification. The TLS-verified archive carried this exact
ZIP comment and SHA-256
c2aa86ff77cb0b99995a64f13aa75d860b8f9ce619383cbbb2adac7d28a1ded9.
The registration was hashed locally and posted in chat before any
XB-15 prediction, test or evolution. This records ordering without
a third-party timestamp. The first standalone forecast and the one
recomputed by the runner matched. The full runner used 513.785 CPU
seconds (0.14272 CPU-hours) including its forecast. A single
uninterrupted scoring invocation covered all eight histories.

Python 3.12.16, NumPy 2.3.5, pytest 9.2.0, ruff 0.17.8 and mypy 2.5.0.
From the repository root with the existing dev and fast dependencies
and the lint tools installed, run

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    sha256sum runs/2026-12-28_free_recoil_REGISTRATION.md
    python3 -m simtheory.recoil_forecast
    python3 -u experiments/free_recoil.py pulse neutral live frozen
    files="src/simtheory/contracts/free_recoil.py src/simtheory/recoil_forecast.py experiments/free_recoil.py tests/test_free_recoil.py tests/free_recoil_mutants.py"
    ruff check $files
    mypy $files
    python3 -m pytest -q --tb=short tests/test_free_recoil.py tests/test_massive_walker.py tests/test_near_far.py tests/test_dipole_recoil.py tests/test_near_far_green.py
    python3 -u tests/free_recoil_mutants.py

All five Python files passed ruff and mypy. All 13 focused and 61
selected prior tests passed. No claim is made about unrelated suites.
All 20 isolated behavioural mutations produced call-phase failures
with the full focused suite in fresh interpreters. These include
energy, charge transport, drift, momentum, induction and control errors.

The first independent test used NumPy padding that introduced fixed-width
zero values and overflowed twice when forming a Fraction on the coast.
It now fills a Python-integer object halo and checks the same expressions.
A lint finding and a combined mypy error in the temporary module binding
were fixed in the mutation harness. The final rerun again killed 20/20.
Neither change touched the law, the forecast, the gates or recorded data.
