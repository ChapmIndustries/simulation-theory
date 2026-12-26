# XB-3 | A dilute walk restores its own uniform electric field

ZA · 2026-12-26 · RationalPhaseWalk v0.1 · 4 by 4 periodic box

**PASS.** A small electric field set charge moving in the same direction
across the grid. As the charge kept moving, the field weakened, crossed
zero and built up in the opposite direction. More charge per cell made
each swing faster. At the original settings a full cycle took about
113, 57 and 37.5 simulation steps as the density rose. All nine runs
with feedback passed the 1% timing test, though each estimate fell just
outside the much narrower predicted range. Breaking either link between
the field and the moving charge left the field constant in all 18
controls.

[Prospective registration](2026-12-26_walk_plasma3_REGISTRATION.md) ·
[Contract](../docs/contracts/CONTRACT_RationalPhaseWalk_v0.1.md) ·
[Runner](../experiments/walk_plasma3.py) ·
[Mutation script](../experiments/walk_plasma3_mutants.py) ·
[XB-2 proposal and obstruction](2026-12-26_walk_plasma2.md)

## Measured periods

Density is mobile charge per site. Time is measured in ticks. The
predicted brackets enclose the slow period of the smooth tangent.
The pass band extends to 1% from **both** endpoints. The estimates
below average successive downward crossings. They are close to, but
outside, those narrow theoretical brackets. No parameters were fitted.

| n | Predicted ticks | Base | Twice Q | Half pulse | Crossings each |
|---|---:|---:|---:|---:|---:|
| 1/64 | 113.335 to 113.336 | 113.342318 | 113.342298 | 113.342260 | 9 |
| 4/64 | 56.514 to 56.515 | 56.510670 | 56.510666 | 56.510624 | 18 |
| 9/64 | 37.502 to 37.503 | 37.499560 | 37.499535 | 37.499466 | 28 |

The base angular frequencies, 2 pi divided by the measured periods,
are approximately 0.05543548, 0.11118582 and 0.16755357 radians per tick.
Across settings the largest relative period deviation from either end
of the prediction interval was below 0.0095%. The minimum required
crossing count was seven. The estimates use the exact crossing fraction
after bringing adjacent field numerators to the new denominator. The
printed stdout truncates periods to nine decimals.

## Why the controls matter

The initial polarization is uniform. A change in position probability
cannot reveal uniform drift. Instead the detector uses east minus west
arrivals divided by all four arrival weights. This is v, with x current
n v before the switch. Feedback-off still lets the prescribed field
rotate the walk. The probe moves, but its current cannot reduce the
field. Phase-off keeps the source connected and eliminates the kick.
Its current vanishes identically. Both controls had zero crossings.
Each of the 18 connected-versus-control velocity comparisons differed
on at least one sample. An imposed field or a free coin beat cannot
by itself meet these gates.

At the origin the field changes the phase on hop one while v is zero.
The next coin converts the phase to a positive v on hop two, making
the connected field decrease. The source can then affect subsequent
phases. At full coupling the smooth tangent predicts

    4 sin²(omega/2) cos(omega) = (355/904) n / 2.

The term cos(omega) comes from the delayed coin response. The trace
reference kept both branches, including the fast one. The whole-trace
criterion matters because a crossing average alone could hide other
oscillations. The costed successor changed the charge scale and link
group together. XB-1 still failed, and the XB-2 obstruction to a
smooth weak response under the older integer and quarter-turn rules
still applies. These three finite densities do not establish an
asymptotic square-root law. At finite Q there is a zero-bin region.
There is no nonuniform plasma, general gauge covariance, closed
mechanical recoil or experimental evidence about the physical universe
in this test.

## Error and cost accounting

The reference and all histories use integer arithmetic. The reference
has common denominator (904·128)^t in units of the initial pulse.
Readouts use certified upper bounds on squared error summed over all
1024 samples and divided by reference power. The registration gives
the outward bounds using integer floors. In stdout, ppt denotes parts
per trillion, rounded up, and the paired rows compare pulse-normalized
full traces. A displayed 1000000000001 for a silent velocity reflects
the conservative bound on an exact ratio of one.

| Maximum squared error ratio | Field | Velocity | Allowed |
|---|---:|---:|---:|
| Full versus tangent | 0.000000018926 | 0.000001116951 | 0.0025 |
| Between full settings | 0.000000038501 | 0.000002020315 | 0.0001 |

These comparisons show stability at the registered tolerances.
Halving the pulse can widen the relative effect of bin rounding.
Individual errors need not decrease monotonically.

| Q | Observed bits added to L each tick | L bits at 1024 | Storage-limited ticks |
|---:|---:|---:|---:|
| 2^30 | 62 | 63489 | 1057 |
| 2^31 | 64 | 65537 | 1024 |

The contract bounds the product of the small extra factors in D.
The bit length starts at one and has the listed increment even for
zero phase. The 8193-byte limit was chosen before running and covers
only unsigned L. The tick cap follows from that budget and is not an
intrinsic duration of the oscillation. The run exercised 1024 ticks
in every history. The additional 33 base ticks are a bound, not data.
The largest bins were 3294199 of 4194304 at base and 6588398 of
8388608 at fine resolution, both in feedback-off. No guard fired.

There were 27648 advances and as many fresh replay advances. Each
represents 16 site updates, for 884736 logical site updates together.
The implementation uses one independent site per slice. Arithmetic
width still grows linearly with time. Neither the full 16-site test
nor the additional spin calculation is counted as a new experiment.

## Verification and provenance

The brief and AGENTS.md were read at 3f079e7e5806d9d57c9b3c904bb3a618223df0fe.
The source base is cc755983685a16f9915fa4a287f4bc52e915da79.
I worked on a local branch with Git blob IDs checked for the pinned
subset. The only edit to an existing file is a one-line draft
reservation in §9 of the core ledger spec. Integrators working from
a later revision should carry just that reservation forward.

I recorded the registration digest and committed it locally before
running any trajectory or tests, then announced the digest in the
conversation. Local freeze commit c7d0f5f8fa335574fb4a6103815544ddf1e7e763
belongs to the scratch subset. It is a local order record, with no
public timestamp. The original registration is unchanged. The runner
checks its bytes before launching workers. No existing registration
or transcript was altered. No hardware was used.

Read the file bodies as UTF-8 with LF including the last newline.
From the repository root on Linux run

    sha256sum runs/2026-12-26_walk_plasma3_REGISTRATION.md
    PYTHONPATH=src python experiments/walk_plasma3.py > XB3.stdout
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_rational_phase_walk.py tests/test_rational_phase_oracle.py tests/test_walk_plasma3.py
    python experiments/walk_plasma3_mutants.py > XB3.mutants
    PYTHONPATH=src:. python tests/test_walk_plasma3.py > XB3.bloch
    sha256sum XB3.stdout XB3.mutants XB3.bloch

The experiment uses the standard library. Tests and mutation checks
also use pytest. Exit zero means all gates passed. An invalid transition
or replay raises before the score. The digest of ordered roots hashes
one raw 32-byte root per matched pair, including genesis, in registration
order. The pool returns histories in input order.

| Object | Bytes | SHA-256 |
|---|---:|---|
| Registration | 6422 | 6dbd5f2d2b22584ad4a85b1e673eb07e3aecdfbf39bd3e11b3ee4daddc24b314 |
| XB3.stdout | 2590 | 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce |
| Ordered roots | 885600 | 33fa3da40e69aa841abe1448cbbf2699ba3688d71762e9f28afc389831f0610d |
| XB3.mutants | 1870 | a92f1e793a22f8e21d846b48252ea2875e0bf50e17f7803085774b4f6da750de |
| XB3.bloch | 42 | 47da99ba2def8f2bc53977a49025a4c48ed9d6fc8cf5669dcf809f7e49dc438a |

CPython 3.12.16 and 3.13.5 produced byte-identical experiment stdout.
All 35 new pytest cases passed. An explicit 16-site Fraction model
matched all four complex amplitudes and both edges at every site
through six ticks in five cases. It checked sender flux against arrivals,
local continuity, Gauss and signed work. The optional full-length
cross-check uses the exact nonlinear Bloch rotation with its own angle
rounding and denominator, without evolving any Gaussian amplitudes
in that reference. All 27648 comparisons of scale, field, angle and
current matched. This extra diagnostic was added after the registered
run and has no vote in its verdict.

The targeted regression run passed 266 cases including those 35 on
CPython 3.12.16, pytest 9.2.0 and NumPy 2.3.5. This covered the following
modules. The full repository suite was outside this subset.

    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_backreaction.py tests/test_closed_system.py tests/test_coupled_block.py tests/test_lattice_em.py tests/test_quantum_walk.py tests/test_quantum_walk_gauge.py tests/test_rational_phase_oracle.py tests/test_rational_phase_walk.py tests/test_recoiling_walker.py tests/test_walk_plasma.py tests/test_walk_plasma2.py tests/test_walk_plasma3.py
    python -m ruff check src/simtheory/contracts/rational_phase_walk.py experiments/walk_plasma3*.py tests/test_rational_phase*.py tests/test_walk_plasma3.py
    MYPYPATH=src python -m mypy --explicit-package-bases src/simtheory/contracts/rational_phase_walk.py experiments/walk_plasma3*.py tests/test_rational_phase*.py tests/test_walk_plasma3.py

Ruff 0.17.8 and mypy 2.5.0 passed. During development, reversing both
crossing signs survived an accounting test whose expectations used the
same currents. I added a direction check from the four actual amplitudes
and repeated the entire mutation set. All eight named clean witnesses
passed. All 18 distinct edited contract bodies compiled and each failed
its named test in a fresh tree. The harness requires pytest exit 1,
exactly that failure, no skips and no setup errors. No root snapshot
or stdout comparison serves as a kill. The lines below identify the
edited source by its SHA-256 and the test by its name.

## Captured stdout

Remove four spaces from each output line and retain its final LF.

    XB-3 registration_sha256=6dbd5f2d2b22584ad4a85b1e673eb07e3aecdfbf39bd3e11b3ee4daddc24b314
    setting s mode crossings mean_ticks e_error_ppt v_error_ppt max_abs_a L_bits restored gate
    base 1 full 9 113.342317561 239 115768 58152 63489 1 PASS
    base 1 feedback-off 0 - 2969821674310 2142402235965125 3294199 63489 0 PASS
    base 1 phase-off 0 - 2969821674310 1000000000001 0 63489 0 PASS
    base 2 full 18 56.510670160 1449 28621 29197 63489 1 PASS
    base 2 feedback-off 0 - 2939815098629 8338682552066562 3294199 63489 0 PASS
    base 2 phase-off 0 - 2939815098629 1000000000001 0 63489 0 PASS
    base 3 full 28 37.499559854 6010 212078 19612 63489 1 PASS
    base 3 feedback-off 0 - 2919529852232 17842959291033999 3294199 63489 0 PASS
    base 3 phase-off 0 - 2919529852232 1000000000001 0 63489 0 PASS
    fine 1 full 9 113.342297867 35 18697 116304 65537 1 PASS
    fine 1 feedback-off 0 - 2969821674310 2142402259707004 6588398 65537 0 PASS
    fine 1 phase-off 0 - 2969821674310 1000000000001 0 65537 0 PASS
    fine 2 full 18 56.510665507 424 36098 58390 65537 1 PASS
    fine 2 feedback-off 0 - 2939815098629 8338682581602253 6588398 65537 0 PASS
    fine 2 phase-off 0 - 2939815098629 1000000000001 0 65537 0 PASS
    fine 3 full 28 37.499535433 3264 206273 39226 65537 1 PASS
    fine 3 feedback-off 0 - 2919529852232 17842959411014346 6588398 65537 0 PASS
    fine 3 phase-off 0 - 2919529852232 1000000000001 0 65537 0 PASS
    half 1 full 9 113.342259844 760 440872 29076 63489 1 PASS
    half 1 feedback-off 0 - 2969821674310 2142415921251139 1647099 63489 0 PASS
    half 1 phase-off 0 - 2969821674310 1000000000001 0 63489 0 PASS
    half 2 full 18 56.510624427 9810 1116951 14598 63489 1 PASS
    half 2 feedback-off 0 - 2939815098629 8338735786311643 1647099 63489 0 PASS
    half 2 phase-off 0 - 2939815098629 1000000000001 0 63489 0 PASS
    half 3 full 28 37.499465742 18926 1035148 9807 63489 1 PASS
    half 3 feedback-off 0 - 2919529852232 17843073210895935 1647099 63489 0 PASS
    half 3 phase-off 0 - 2919529852232 1000000000001 0 63489 0 PASS
    base L_bits_per_tick=62 cap=1057 order_and_cost=PASS
    fine L_bits_per_tick=64 cap=1024 order_and_cost=PASS
    half L_bits_per_tick=62 cap=1057 order_and_cost=PASS
    normalized_pair s e_error_ppt v_error_ppt gate
    base/fine 1 158 57808 PASS
    base/fine 2 2918 94233 PASS
    base/fine 3 7849 391994 PASS
    base/half 1 1069 651483 PASS
    base/half 2 6741 993765 PASS
    base/half 3 38501 2020315 PASS
    fine/half 1 703 415109 PASS
    fine/half 2 11288 1122861 PASS
    fine/half 3 22325 1248167 PASS
    histories=27 ticks_each=1024 replay_pairs=27675 integrity=PASS
    roots_sha256=33fa3da40e69aa841abe1448cbbf2699ba3688d71762e9f28afc389831f0610d
    XB-3=PASS

## Captured mutation stdout

    PASS clean=8
    KILL round-ties-odd 2d96e01d324a42e2fe2bc530b0f5512b8f6791ce0e241e04b7866398fdab2792 test_rounding
    KILL drop-negative-bound 38ea5ad0943535d0471f6085a8a6da3a69f01a600500a8a3f37c018ee145b3d3 test_angle_guard
    KILL halve-link-sine 8c97c3478ddf1e4ed00c68021db8d5cbceeeb55533ea7d81ad808ad6401edce3 test_unit_circle
    KILL kick-sign 6be139414c598c2a526936c3384d5b452a015a217d3cb2cf48031f92c1c89753 test_first_kicks
    KILL old-link 523bea664570394babb09b00bdc92965182c512511217eb8df699324c68203bc test_first_kicks
    KILL wrong-neighbor 32174391416ce1008c6f5b4a71b5b0c9e921915cc9dc2a1f567b2ae2dcc1df8a test_first_kicks
    KILL no-west-conjugate e587fc6ed43a815fb4d5494ce873df44e489aa19d56f04fe7cf4f5bc21f45211 test_first_kicks
    KILL north-sum 4ecde87faedfbf0ce1160261150394a6f006f96164344d2eff52fa9538bfd110 test_first_kicks
    KILL forget-denominator e78307efe90596048dfc029e7b9814248d8e833ac4278d0090d32e21b531037e test_first_kicks
    KILL flip-divergence fc515160d5843c35cca88a1a5c04cc64a6703d631120e146d607553d6bb4fd2b test_balance_signs
    KILL charge-linear 0b50be21ca37069d5db836635325408c9c518497a3e5d0a910d29f39eadcc2d7 test_charge_and_work
    KILL wrong-crossing 0ab23e70575da191b2b14ec5e8876cc2bd802792f41f9be2044f6f9e5a42807a test_charge_and_work
    KILL ampere-sign 279448733b70c80f5220e854635be697ff32a0b1767e3be8e2e58dd29b54c516 test_charge_and_work
    KILL old-field-work 6ee36b48be07da4396614e8f8308a095e27c428853e33156401b58ea5c5bdf22 test_charge_and_work
    KILL drop-impulse 4b33982175de9f32dc4826ee907252020a3e40934ff30f868a5203ee05d1eac4 test_charge_and_work
    KILL connect-probe bbae4614e793a89bcd0986315f6d0cb131a7b12c0a6a42e014b7a5c0776268fd test_controls
    KILL connect-phase d54eeddeabb74eec90ae933edfe6417ad5e471381176200670f91a67a7742f91 test_controls
    KILL skip-reflection 8b9ba3da681fe57999174730e14156ca21052aca99c39b3963025009290bf874 test_checkpoints
    PASS kills=18/18

## Captured nonlinear cross-check stdout

    Bloch histories=27 comparisons=27648 PASS
