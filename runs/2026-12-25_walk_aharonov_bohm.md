# TC-AB-1 | Aharonov–Bohm walk | 2026-12-25

**PASS on the first run.** All 12 pairs of integer weights and their denominators
matched at tick 9. The primary source K gave four different probabilities at a
single position. Each row below includes every output, with no discarded weight.

| Enclosed quarter-turns | D+ predicted | D+ observed | D− predicted | D− observed |
|---:|---:|---:|---:|---:|
| 0 | 8/12 | 8/12 | 4/12 | 4/12 |
| 1 | 10/12 | 10/12 | 2/12 | 2/12 |
| 2 | 4/12 | 4/12 | 8/12 | 8/12 |
| 3 | 2/12 | 2/12 | 10/12 | 10/12 |

The two amplitudes occupy different channels at tick 8. The final mixer and hop
turn their relative phase into a position signal. A balanced real input X has a
tie between one and three quarter-turns. The Y control breaks that tie in opposite
directions. K combines sensitivity to both quadratures in a single preparation.

## What was fixed, and when

Brief TC at `5d4ead605b59757f9e5eed15f58d53f4ec2d726e` specified repository base
`5eb2f00191454c29583a7e6c5cc93e04e7107a13`. The [registration](2026-12-25_walk_aharonov_bohm_REGISTRATION.md)
was written and hashed locally at 05:18:30 UTC. Its predictions and SHA-256 were
posted in the task conversation before executing any walker. The first command
below began at 05:20:17 UTC. These are host clock readings. The ordering is
recorded in the conversation, without an independent timestamp or a pre-run Git commit.

The runner verifies the registration digest with LF line endings, reads the
literal targets, and compares them to the output of a separate function receiving
only the EM state and input coin. The walk is deterministic. No seed, fit,
statistical tolerance, hardware service or experimental sampling was involved.

## First execution, verbatim

    $ PYTHONPATH=src python experiments/walk_aharonov_bohm.py
    TC-AB-1  t=9  registration SHA-256 c62e0539fb24e6a6914356eda1c543a3b5f23e4b535f1da38a4b906baad2d841
    f input   predicted (+,-)/D   observed (+,-)/D   result
    0   K        ( 8, 4)/12          ( 8, 4)/12       PASS
    0   X        ( 4, 0)/ 4          ( 4, 0)/ 4       PASS
    0   Y        ( 4, 4)/ 8          ( 4, 4)/ 8       PASS
    1   K        (10, 2)/12          (10, 2)/12       PASS
    1   X        ( 2, 2)/ 4          ( 2, 2)/ 4       PASS
    1   Y        ( 8, 0)/ 8          ( 8, 0)/ 8       PASS
    2   K        ( 4, 8)/12          ( 4, 8)/12       PASS
    2   X        ( 0, 4)/ 4          ( 0, 4)/ 4       PASS
    2   Y        ( 4, 4)/ 8          ( 4, 4)/ 8       PASS
    3   K        ( 2,10)/12          ( 2,10)/12       PASS
    3   X        ( 2, 2)/ 4          ( 2, 2)/ 4       PASS
    3   Y        ( 0, 8)/ 8          ( 0, 8)/ 8       PASS
    PASS 12/12 | curl, loop, raw path fields, EM root, support, norm and gauge checks passed

**No failed case or changed target.** After this run I tightened input checks for
site coordinates and malformed coins, and renamed four temporary variables.
The first walk module had SHA-256
`65a2613bc0f7ae20ccdbd4c805b065b0102e508bc63b3b076b8496f705d2c2fd`.
The delivered walk module has SHA-256
`62dea25b4e927be7f5c2f70207cd1056ffb856ea38ae31b60ee9f74e279860ff`.
The runner and registration stayed identical. Both a normal replay and a replay
with `python -O` on the delivered module produced byte-identical standard output.

## Field and gauge checks

The 12 × 10 EM snapshot has zero electric fields and zero tokens everywhere.
The only possible nonzero faces are (4,4) and (8,4), with opposite fluxes.
At all 16 perimeter vertices and both output vertices, the four incident
electric links and four touching magnetic faces were exactly zero before
reduction modulo four. Both arms and detectors remained within this audited set.
The walker crossed a phased link at tick 7 in the chosen gauge. Where the phase
appears depends on the gauge, while the closed loop exponent equals f in both.

The run checked the full periodic curl and followed the 16 oriented edges.
It checked each state from ticks 0 through 9 in two gauges, including every
channel weight, the transformed amplitudes, support, common denominator and
norm. The EM root was the same before and after each observation. The four
LatticeEM state roots at EM tick zero, by f, were

    0 f2324d10b74eb6200f5d84c7004adac6e0765d1fb4fc4a8d0cdafb2a58d4c79e
    1 47a3367fbbe22eacfcd946b13cc12f2493784215fe6f0ab54a8e844aa0626ee6
    2 c4acb6523917c783deb8b2e08c54341655f2ecfc84db16620cb706ef9dc431c0
    3 ea889f16fe1e0e44925fb1c40fdcefe2fa6c21f22bd728192ae836ba6c0da514

## Reproduction and tests

Use Python 3.11+ with the repository's dev and fast extras for these tests.
The walk and runner themselves use the standard library and the pinned contracts.
This run used CPython 3.12.16, NumPy 2.3.5, pytest 9.2.0, Ruff 0.17.8 and
mypy 2.5.0. The checkout here contained the relevant files fetched at the base
commit. The combined count includes the new tests. It covers the three named
suites only. Third-party pytest plugin autoload was disabled for the final
commands after an unrelated AnyIO deprecation warning in the first test pass.

    $ export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    $ python -m pytest -q tests/test_quantum_walk_gauge.py
    ..............................                                           [100%]
    30 passed in 1.28s

    $ python -m pytest -q tests/test_quantum_walk_gauge.py tests/test_quantum_walk.py tests/test_lattice_em.py
    ........................................................                 [100%]
    56 passed in 4.10s

    $ files='src/simtheory/contracts/quantum_walk_gauge.py experiments/walk_aharonov_bohm.py tests/test_quantum_walk_gauge.py'
    $ ruff check $files
    All checks passed!

    $ MYPYPATH=src mypy --explicit-package-bases --follow-imports=silent $files
    Success: no issues found in 3 source files

The tests compare all 36 × 36 one-step inner products on a 3 × 3 box for each
layer type. They also check 120 forward and inverse ticks with four probe charges,
seam transport, invalid flux, and a deliberate path contamination of four units
that would be invisible after modular reduction. Changing just the links preserves
a point source's probabilities. The coherent two-source test shows why the gauge
rule also transforms the input in general.

Additional controls put both fluxes outside the ring, moved the internal patch,
added a full turn, reversed the charge, set it to zero and used just one arm.
The exterior and neutral controls gave the zero-flux K result. With one arm
the two detectors split equally for every f.

## Interpretation

This is an exact check of the [prescribed-field walk](../docs/contracts/CONTRACT_QuantumWalk_v0.2.md).
The snapshot is held fixed. The result does not test Maxwell evolution with
a moving quantum source, energy exchange, an IBM device or a physical solenoid.
The [circuit plan](2026-12-25_walk_aharonov_bohm_IBM_PLAN.md) is prospective.
