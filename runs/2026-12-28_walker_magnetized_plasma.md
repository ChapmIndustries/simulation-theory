# XB-11 | Frozen Grover walker inside a magnetized cold plasma

**FAIL as registered.** E PASS, S PASS, O FAIL, C PASS. The two
finite-source echoes missed their 1e-5 relative gate. All four harmonic
reflections passed. An unregistered numerical audit traced the misses
to inaccurate solutions of the observation equations on this host.
The original result stands.

LA, 28 December 2026, base d80a725f70b677b88fd145154842c205e461af36.
[Registration](2026-12-28_walker_magnetized_plasma_REGISTRATION.md)
SHA-256 1f9a5fc5f5d62d58330e907ecd778cf0d44cc81d540ad2332b55fe871eeab2d6.
This is local ordering evidence without an independent timestamp.
The [contract](../docs/contracts/CONTRACT_WalkerMagnetizedPlasma_v0.1.md)
proposes 0x5250000C. No change to the original XB-9 or LatticeEM rules.
The first complete invocation printed the forecasts before launching
the exact jobs and exited 1. Its full command stdout including initial
checks has SHA-256
7406a0f9bc01c73490204ab105e84235818d21cef965146f60e7196ef59df4ab
in handoff record 009. Stderr was empty. There was no second score.

## E | Exact accounts and actual overlap

Ten jobs, 2,592 transitions. Maximum absolute energy residual zero in
each integer coefficient. Maximum local magnetic work zero before
ring reduction. All clocks, charge, Gauss, potential, stock, norm and
guard checks passed. Each bright magnetized job had a nonzero turn and
a cell with paired material links, walker density and plasma momentum
simultaneously. Every site in the four uniform launches carried the
medium. Only cells in the tapered launch carried the initial walker.

Terminal extensive balances below are rounded. Hp includes the kinetic
stagger correction. See record 009 for the separate bare and stagger
terms, the controls and complete terminal digests.

| u | t | Job | Switches | K | Support | Field | Hp |
|---|---|---|---:|---:|---:|---:|---:|
| 1/8 | 1/8 | uniform | 0 | .48218353 | -.19242360 | .13806661 | .05435699 |
| 1/8 | 1/4 | uniform | 0 | .48218353 | -.28158235 | .22299548 | .05858686 |
| 1/4 | 1/8 | uniform | 0 | .48218353 | -.07829007 | .04577070 | .03251937 |
| 1/4 | 1/4 | uniform | 0 | .48218353 | -.56285737 | .42223936 | .14061801 |
| 1/4 | 1/4 | diagonal 0 | 69 | .09080296 | -1.45713261 | 1.44152789 | .04223610 |
| 1/4 | 1/4 | diagonal 1 | 35 | .02687685 | -3.16456645 | 3.06595252 | .13933043 |

The diagonal counts are individual link changes between consecutive
slices. They demonstrate that feedback was active in those runs.
For the uniform spectrum the same fixed-bias walk drove four different
responses. The support account paid the work. No claim of damping of
an isolated particle, self-consistent nonlinear guide evolution or
mechanical momentum closure follows.

## S | Driven spectrum

The frozen KA launch in the row-invariant sector of a 1120 square
provided the four emission tones. All 96 relative comparisons passed
against the separate launch-only complex prediction. This counts J,
E and p for each of 16 cases at the source and across the full row.
Worst error 1.168e-10, at the small source current at 0.965094,
against 1e-6. Minimum target norm 7.043e-10 exceeded 1e-12. The
largest E or p error was below 1.20e-14. The table gives predicted and
observed norms of the two-component complex momentum at x=0 to the
same displayed precision. Record 009 gives both complex components
and every relative error.

| u | t | .318332 | .435702 | .754034 | .965094 |
|---|---|---:|---:|---:|---:|
| 1/8 | 1/8 | .004280638 | .003967104 | .000946801 | .000373400 |
| 1/8 | 1/4 | .002202430 | .000636647 | .002133991 | .000519429 |
| 1/4 | 1/8 | .001997718 | .000792852 | .001138348 | .000380347 |
| 1/4 | 1/4 | .007816625 | .000404319 | .001309504 | .000599814 |

The driven-record fits returned the following angular frequencies.
Predictions and fits agree to all digits shown. The last column
bounds the largest relative error among the four in the row.

| u | t | Cyclotron | Lower cutoff | Upper hybrid | Upper cutoff | Max rel. |
|---|---|---:|---:|---:|---:|---:|
| 1/8 | 1/8 | .2487099891 | .2513190967 | .4330446625 | .5000290858 | 4.00e-15 |
| 1/8 | 1/4 | .4899573263 | .1837172944 | .6031914056 | .6736746207 | 8.89e-15 |
| 1/4 | 1/8 | .2487099891 | .3947911197 | .5620698030 | .6435011088 | 2.56e-15 |
| 1/4 | 1/4 | .4899573263 | .3119649009 | .7002115555 | .8019222272 | 7.78e-16 |

All fits had ranks 4 and 3. Conditions stayed below 78 and maximum
cutoff modulus deviation was 1.67e-15 or less. The frequency gate was
1e-6 relative. The upper-hybrid number is a pole inferred from the
longitudinal recurrence with transverse forcing. The cutoffs are
eigenphases at zero spatial wave number. The finite-window source
amplitudes include transients and spatial structure. For example,
in the last row the largest momentum occurs at the tone near the
lower cutoff. A peak in a four-point scan cannot locate the pole.

## O | Oblique harmonic scattering passed, transient echo failed

The two Cartesian 128 squares evolved for 48 ticks each. On the
diagonal ion layers 0,1,2, only layers 0,1 own active pairs. For
each signed tangential phase, combine the measured transitions to
match a harmonic solution with unit left incidence and zero incident
wave from the right. The 25 constraints include cancellation of the
current on all four layers used for matching. The estimator uses
the exterior vacuum modes and observed states. It receives no
material mobility or predicted reflection. Every matrix had rank
25, condition below 740 and unscaled residual below 1.50e-14.

| θ | ω | Predicted r | Measured power | Relative r error | Relative power error |
|---|---:|---:|---:|---:|---:|
| +π/4 | .754034 | -.72460524 + .53729272i | .8137362111 | 2.59e-15 | 3.11e-15 |
| +π/4 | .965094 | -.38065678 - .21757932i | .1922403437 | 8.03e-15 | 2.66e-15 |
| -π/4 | .754034 | .98008700 - .19793874i | .9997502701 | 8.84e-15 | 9.33e-15 |
| -π/4 | .965094 | -.28790643 - .02283343i | .0834114776 | 1.16e-14 | 1.11e-15 |

Predicted powers and measured complex amplitudes agree to the shown
precision. The gate was 1e-5 relative for each. The lattice velocity
depends separately on sin kx and sin ky. Pairing the two outgoing
links also retains a relative phase in the Hall response. Reversing
θ at fixed guide changes the predicted power substantially. These
numbers apply to the specified stencil and interface.

The second test used only the first illumination. It retained the
actual distributed source, including currents originating inside the
slab. After separating the incident and local-source contributions,
the reflected waveform missed both gates.

| θ | Predicted tapered norm | Relative L2 error | Gate | Verdict |
|---|---:|---:|---:|---|
| +π/4 | .2502286445 | .009173786508 | .00001 | FAIL |
| -π/4 | .2502255995 | .011012754450 | .00001 | FAIL |

## C | Controls

Three zero-guide, cold 512-tick jobs reproduce the published XB-10b
finite-window cold values. The largest relative error against the
printed targets was 3.704e-7 or less, on width-five low-tone
transmission. Both vacuum cuts were positive at every tone with
maximum relative deviation below 1.60e-8. The registered relative
gate was 1e-5. The old cold control includes its original taper and
finite-window bias. No comparison to rounded steady-state targets
or collisional heating is used in this score.

| ω | Vacuum left × 1e8 | Vacuum right × 1e8 | R3 | T3 | R5 | T5 |
|---:|---:|---:|---:|---:|---:|---:|
| .318332 | 3.84665808 | 3.84551247 | .95783526 | .04191328 | .99765188 | .00208489 |
| .435702 | 5.41034479 | 5.41162493 | .87243709 | .12776445 | .98222670 | .01798596 |
| .754034 | 11.3639532 | 11.3640550 | .02342727 | .97657341 | .08211205 | .91788801 |
| .965094 | 2.10838233 | 2.11003132 | .25183011 | .74848532 | .09349931 | .90601932 |

The immersed pin remained physically fixed for 192 ticks. Every
current, field, momentum, charge perturbation, support and energy
account stayed zero. All row cases had zero switches. Including
the extra comparison margin, 27+512+2=541<558. The two-dimensional
bound was 8+48=56<62, also sufficient on each coordinate. Every
dynamic guard was checked at genesis and after each transition.

## Post hoc numerical investigation | outside the score

Record 025 replays only illumination 0, with the identical terminal
SHA-256 848eec5347dfeae3384071b4e396aa809e166cb976588efd03ae1e4325bb12c6.
It retains the projected observations for [the audit](../tests/walker_plasma_echo_audit.py).
Records 026 and 027 isolate an inaccurate dense solve even with a
single synthetic source. Record 030 uses the replay and keeps the
same contour, dimensions, cutoff between sources, fixed r(z), time
interval, taper and norm. The only changed computation is the
128-layer forced linear solution. Direct substitution tests the
three-diagonal stencil including both corners independently of
dense matrix multiplication.

| θ | Source part | Max condition | Max dense relative residual | Bins above 1e-9 of 256 |
|---|---|---:|---:|---:|
| +π/4 | left, vacuum | 27.45 | .0434294 | 25 |
| +π/4 | remaining, slab | 29.25 | .396114 | 13 |
| -π/4 | left, vacuum | 27.45 | .0394484 | 25 |
| -π/4 | remaining, slab | 29.25 | .607240 | 13 |

All matrices had full rank. The largest relative residuals for the
SVD least-squares and scalar cyclic elimination solutions were below
2.78e-14 and 1.32e-15, respectively. Their solution vectors differed
by less than 1.74e-14 relative. The original dense calculation
repeated both misses on the exact same projected observations.

| θ | Registered dense error | Diagnostic SVD error | Diagnostic cyclic error |
|---|---:|---:|---:|
| +π/4 | .009173786508 | 4.2751e-14 | 4.2970e-14 |
| -π/4 | .011012754450 | 3.7323e-14 | 3.4808e-14 |

This localizes the discrepancy to the numerical observer on this
installation. It does not identify a specific library or hardware
defect. Other installations may return accurate dense solutions.
For a new registration, require a substitution residual for every
frequency solve and preselect a solver with an independent check.
The diagnostic cannot retroactively pass O. Keep the original
observer intact when replaying this record.

## Reproduction and engineering evidence

Use Python 3.12.16, NumPy 2.3.5, pytest 9.2.0. Ruff 0.17.8 was
used for style. No new dependency. Place the ten delivered files at
their paths over the pinned archive. From the root run

    export OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    sha256sum runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md
    python -u -m experiments.walker_magnetized_plasma
    python -m pytest -q --tb=short tests/test_walker_magnetized_plasma.py
    python tests/walker_magnetized_plasma_mutants.py
    python -m pytest -q --tb=short tests/test_grover_slab.py tests/test_walk_radiate9.py tests/test_walk_slab.py tests/test_lattice_em_magnetized.py tests/test_magnetized_differential.py
    python tests/walker_plasma_echo_audit.py

Terminal digests traverse State in declaration order, scalars
included, using the XB-10b signed little-endian length-prefixed
integer encoding. Grid and launch are prescribed by job. Digests
are replay checks, with no claim of a canonical ledger codec.

The 19 new tests passed, including the unreduced frozen vacuum
comparison through switches, the existing v0.4 kick applied separately
to each coefficient, direct 15-variable interface matching, and
an independent eight-power energy check with magnetic turning and
feedback. The 118 related tests passed. All 18 isolated changes
produced named pytest failures. They affect charge, curls, crossing,
turn, time centering, current, switch and support pricing, feedback,
kinetic stagger, geometry, local cancellation, taper, normalization
and optical matching. Record 023 repeats the tests and mutations
after clean extraction of the original eight files from fenced blocks.
The numerical audit and this note were added after the score.
The full repository suite, live hardware, and production admission
are outside the evidence.
