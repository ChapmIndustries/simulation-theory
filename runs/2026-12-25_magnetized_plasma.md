# VA | LatticeEM v0.4 magnetized plasma | 2026-12-25

**PASS** on the registered domain. The signed cyclotron rotation, the
electrostatic upper-hybrid oscillation and both free-box circular modes
met their tolerances. The magnetic contribution to kinetic work was
exactly zero at each pair. The same 16 cases passed all 3,597 block
audits, including fixed ions, both token totals, nonnegative counts, Gauss,
the signed force, granted crossings, shadow balance and replay.

The source base is ChapmIndustries/simulation-theory at
`e9f3389335d52cd0e3cafaf5909933750868ab3e`. The brief came from
`3d81a3a`. The six additions leave the legacy implementation and
registrations alone. No hardware submission. Tests ran on a local
snapshot of the pinned files needed by the lattice EM suite. The tests
directory at the pin contained three matching test files. This run
includes all three plus the new VA tests. It makes no claim about the
rest of the repository.

## Protocol and result

The local registration was written and hashed before running any v0.4
evolution. The runner checks that hash before launch. This records the
sequence of work here without an independent timestamp. No row, tolerance,
measurement window or formula changed after the freeze.

    sha256sum runs/2026-12-25_magnetized_plasma_REGISTRATION.md src/simtheory/contracts/lattice_em.py

    c60179eab047fe434b095cdb10d3919d34d4507a1b3f4d4c62d56e8ac6942755  runs/2026-12-25_magnetized_plasma_REGISTRATION.md
    645779b1a2010eab7728a46823d470638be3a4753a2848a5940fa871f3a6d942  src/simtheory/contracts/lattice_em.py

| Check | Observed maximum | Gate |
|---|---:|---:|
| Signed cyclotron error, radians/tick | 1.110e-16 | 2e-13 |
| Electrostatic upper-hybrid error, radians/tick | 2.866e-09 | 5e-7 |
| Free signed mode error, radians/tick | 1.035e-09 | 5e-7 |
| Free root distance from unit modulus | 7.224e-10 | 5e-7 |
| Uniform raw relative shadow drift | 3.377e-07 | 5e-5 |
| Magnetic work, local integer check | 0 | 0 |
| Exact shadow balance discrepancy | 0 | 0 |

The positive- and negative-guide tests U3 and U4 had the same longitudinal
frequency. The cyclotron tests C2 and C3 reversed handedness. C4 used
only the dynamic plane. In D1 with no imposed guide, Faraday changed that
plane on all 12 ticks and all 240 site-tick pairs had a magnetic impulse.
C5 returned its planes in four ticks, U7 in six. U7 and every C run had
exactly constant H. No uniform row involved a capped grant or circuit work.

The electrostatic U rows use a divergence-free transverse return so Ey
stays zero. This is the geometry that isolates the upper-hybrid law.
For the same u=1/4 and t=1/4, U3 gave 0.700211556 radians/tick and the
unrestricted F1 box gave -0.311964902 and +0.801922228. A single
upper-hybrid frequency would be the wrong prediction for that free box.

D2 deliberately exhausted a donor. Outward grants were 2,2,1,0. The
two limited requests reduced H by 1/16 of its initial value. The initial
nonzero Gauss grid was preserved exactly. This is why the raw drift limit
applies only to the uniform runs. The limiter contribution appears in the
grant error term, with zero magnetic work. D2 has no magnetic field.

The largest scale took 1,542 bits by tick 256. D1 reached 812 bits in
only 12 steps. The new scalar codec uses a 65,536-bit magnitude ceiling
per momentum integer. It rejects overflow instead of approximating the
rotation. Long histories, large boxes and production storage costs
remain untested. The paired-link geometry and prescribed supports also
limit interpretation as a nonlinear plasma. No total matter momentum
claim is made with fixed ions and external apparatus.

## Reproduction and recorded stdout

Run from the repository root with the optional test and NumPy dependencies.
The runner itself uses the standard library. I ran it with these versions.

    Python 3.12.16 pytest 9.2.0 NumPy 2.3.5
    ruff 0.17.8
    mypy 2.5.0 (compiled: yes)

    PYTHONPATH=src python experiments/lattice_em_magnetized.py

    registration SHA-256 c60179eab047fe434b095cdb10d3919d34d4507a1b3f4d4c62d56e8ac6942755
    id predicted          measured           abs_error max_|r|-err max_dH/H0 bits
    C1  0.248709989093523  0.248709989093523 2.776e-17 0.000e+00 0.000e+00 1542
    C2  0.489957326253728  0.489957326253728 5.551e-17 0.000e+00 0.000e+00 1047
    C3 -0.489957326253728 -0.489957326253728 5.551e-17 0.000e+00 0.000e+00 1047
    C4  0.927295218001612  0.927295218001612 1.110e-16 0.000e+00 0.000e+00  595
    C5  1.570796326794897  1.570796326794897 0.000e+00 0.000e+00 0.000e+00    1
    U1  0.505360510284157  0.505360510097498 1.867e-10 0.000e+00 1.299e-07    1
    U2  0.352647677631504  0.352647680497465 2.866e-09 0.000e+00 2.459e-07 1542
    U3  0.700211555534291  0.700211555854144 3.199e-10 0.000e+00 3.377e-07 1047
    U4  0.700211555534291  0.700211555854144 3.199e-10 0.000e+00 3.377e-07 1047
    U5  0.867075818711673  0.867075818824347 1.127e-10 0.000e+00 1.687e-07 1047
    U6  1.369438406004566  1.369438405874271 1.303e-10 0.000e+00 9.151e-08  595
    U7  1.047197551196598  1.047197551196598 0.000e+00 0.000e+00 0.000e+00    1
    F1 -0.311964900939799 -0.311964901974389 1.035e-09 7.224e-10 2.129e-07 1047
    F1  0.801922227193527  0.801922227551605 3.581e-10 7.224e-10 2.129e-07 1047
    F2 -1.299129482979034 -1.299129482788926 1.901e-10 6.971e-11 1.431e-07  595
    F2  0.371834264977422  0.371834265249686 2.723e-10 6.971e-11 1.431e-07  595
    D1 steps=12 B_changed_steps=12 bent_pairs=240 capped=0 max_dH/H0=1.489e-08 bits=812
    D2 steps=1 B_changed_steps=0 bent_pairs=0 capped=2 max_dH/H0=6.250e-02 bits=1
    root transcript SHA-256 7cfeee22dfba84fdf87f5e2d0201b1c238f02fad72588b922b010676d8e15ca2
    PASS 16 rows, 3597 blocks: tokens, Gauss, Lorentz, no magnetic work, shadow balance and replay exact

The bits column gives the maximum bit length of any scale in that row. The modulus
column applies to F only and prints zero as a placeholder elsewhere.
The transcript is SHA-256 over consecutive raw 32-byte state roots
including every genesis. Use C1..C5, U1..U7, F1..F2, D1, D2 in that
order. Two identical runner outputs were obtained before and after
hardening input container validation.

The test vector for that transcript is a post-run regression. As a
further check, a second transition implementation solves the midpoint
equations with Fraction, sorts donor requests and packs roots separately.
It shares scenario setup and container copying. It calls neither the
production update nor the production root function. It reproduces the
aggregate digest of all 3,613 states. This is a code cross-check within
the same handoff, with no claim of independent external replication.

    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q --tb=short -s tests/test_lattice_em_magnetized.py::test_reference_transcript_from_same_geneses

    reference transcript SHA-256 7cfeee22dfba84fdf87f5e2d0201b1c238f02fad72588b922b010676d8e15ca2
    .
    1 passed in 4.49s

## Failing-first checks

The new test file was run on the base before the new module existed.
The initial collection failure was expected. The excerpt omits the local path.

    E   ImportError: cannot import name 'lattice_em_magnetized' from 'simtheory.contracts'
    ERROR tests/test_lattice_em_magnetized.py
    1 error in 0.44s

A later input-purity probe found that a writable buffer row could alias
the old state when sliced. Its regression initially failed.

    E   Failed: DID NOT RAISE TypeError
    FAILED tests/test_lattice_em_magnetized.py::test_reject_buffer_rows_before_copying
    1 failed, 2 passed, 30 deselected in 0.32s

The final validator requires plain list planes and list rows. Copies
materialize distinct rows. A separate test verifies that reaching the
scale cap cannot mutate the input. A contention witness shows why
local renderers must allow four Manhattan links in a complete tick.

Both deliberately broken pushes below preserve the initial kinetic
norm, token totals and Gauss in the signed witness. Each fails both
the signed-turn expectation and the Lorentz component audit. The
following shell loop runs the unchanged witness in separate processes.
The two exit codes of 1 are the expected failures. The unmodified
suite includes the same mutations as passing rejection tests.

    set -eu
    for factor in -1 0; do
      echo "factor=$factor"
      if PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src python - "$factor" <<'PY'
    import sys, pytest
    from simtheory.contracts import lattice_em_magnetized as mag
    factor = int(sys.argv[1])
    old = mag.push
    mag.push = lambda p, ex, ey, nx, ny, b8: old(p, ex, ey, nx, ny, factor * b8)
    sys.exit(pytest.main(["-q", "--tb=short", "tests/test_lattice_em_magnetized.py::test_electron_handedness"]))
    PY
      then echo "mutant survived"; exit 1
      else code=$?; echo "exit=$code"; test "$code" = 1
      fi
    done

    factor=-1
    F                                                                        [100%]
    =================================== FAILURES ===================================
    ___________________________ test_electron_handedness ___________________________
    tests/test_lattice_em_magnetized.py:32: in test_electron_handedness
        assert (t.px[0][0], t.py[0][0], t.scale[0][0]) == (12, 16, 1), "electron turn"
    E   AssertionError: electron turn
    E   assert (12, -16, 1) == (12, 16, 1)
    E
    E     At index 1 diff: -16 != 16
    E     Use -v to get more diff
    =========================== short test summary info ============================
    FAILED tests/test_lattice_em_magnetized.py::test_electron_handedness - Assert...
    1 failed in 0.06s
    exit=1
    factor=0
    F                                                                        [100%]
    =================================== FAILURES ===================================
    ___________________________ test_electron_handedness ___________________________
    tests/test_lattice_em_magnetized.py:32: in test_electron_handedness
        assert (t.px[0][0], t.py[0][0], t.scale[0][0]) == (12, 16, 1), "electron turn"
    E   AssertionError: electron turn
    E   assert (20, 0, 1) == (12, 16, 1)
    E
    E     At index 0 diff: 20 != 12
    E     Use -v to get more diff
    =========================== short test summary info ============================
    FAILED tests/test_lattice_em_magnetized.py::test_electron_handedness - Assert...
    1 failed in 0.04s
    exit=1

## Compatibility and final suite

The pinned tests check v0.1 genesis and tick 19, v0.2 genesis and tick 6,
as well as the v0.3 transverse cases. I reran the legacy checks separately.

    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q -s tests/test_lattice_em.py::test_legacy_codec_and_drift_regression tests/test_lattice_em.py::test_six_tick_cold_slab_and_codec tests/test_lattice_em_differential.py

    ..scalar: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
    .arrays: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
    ................
    19 passed in 6.24s

The final unmutated run includes the registered experiment and the
second transcript calculation. Third-party pytest plugin autoload
was disabled for isolation.

    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_lattice_em*.py

    ........................................................................ [ 60%]
    ...............................................                          [100%]
    119 passed in 37.11s

    P='src/simtheory/contracts/lattice_em_magnetized.py experiments/lattice_em_magnetized.py tests/test_lattice_em_magnetized.py'
    python -m ruff check $P
    python -m ruff format --check $P
    MYPYPATH=src python -m mypy --explicit-package-bases $P

    All checks passed!
    3 files already formatted
    Success: no issues found in 3 source files

All registered cases passed on the first registered run. Development
checks also caught argument unpacking in the typed constructors, a
test lint issue and duplicate import paths in a combined type-check
invocation. The final code uses explicit constructor arguments and the
package-base option shown above.
