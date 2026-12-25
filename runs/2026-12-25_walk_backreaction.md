# WA-1 | The walk changed its own interference | 2026-12-25

**PASS on the first registered run.** Letting the walk source the field
swapped the east and north detector weights from (9,1) to (1,9) out of 50.
The same swap occurred in vacuum and full-density plasma, for both signs
of charge and in both gauges. A second test detected a field away from a
moving packet. All targets matched with zero tolerance. The combined
charge satisfied Gauss's law at every site on every stored slice.

[Contract](../docs/contracts/CONTRACT_CoupledBlock_v0.2.md) ·
[Registration](2026-12-25_walk_backreaction_REGISTRATION.md) ·
[Experiment](../experiments/walk_backreaction.py) ·
[Mutations](../experiments/backreaction_mutants.py)

## Why the detectors changed

The crossing strips travel west and south and then return across the
periodic seams. The first hop writes electric fields of 32q and 8q there.
The return paths acquire relative phase −1. Their two amplitudes at the
origin are now 2 and −1. The next sum and difference give 1 and 3.
Squaring gives the observed weights. With zero source charge the return
amplitudes are 2 and 1. The other 40 units of weight are elsewhere in the
box in both cases. The phase charge, schedule and initial plasma stay
fixed within each comparison.

| Both densities, both gauges | East probability | North probability | Origin B at tick 4 |
|---|---:|---:|---:|
| q=+1, K=+8 | 1/50 | 9/50 | −11 |
| q=−1, K=−8 | 1/50 | 9/50 | +11 |
| Either q, K=0 | 9/50 | 1/50 | 0 |

The two-way histories carry total mobile walk charge 25K balanced by the
fixed opposite density. The first mixer changes the per-unit charge from
K to K/2. At tick 3 the four links around the origin have curl 44q.
Thus the later magnetic signal depends on where the mixer sent the
charge. Full-density electrons respond on block 2 with flux −R as
registered. Their contribution to E at tick 2 is confined to the seams.
It leaves the four origin links used in this prediction unaffected.

## Field away from the packet

The packet moves east on y=6. The magnetic probe moves north, starting at
(4,6) on tick 2. The electric probe is one row ahead. Each entry below is
both the prescribed and measured value in the feedback case.

| Tick | Packet x | Electric probe y | Ex | Magnetic probe y | B | U/M |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 5 | 6 | −1024 | — | — | 1048576 |
| 2 | 6 | 7 | −256 | 6 | 256 | 2097152 |
| 3 | 7 | 8 | −64 | 7 | 64 | 3145728 |
| 4 | 8 | 9 | −16 | 8 | 16 | 4194304 |
| 5 | 9 | 10 | −4 | 9 | 4 | 5242880 |
| 6 | 10 | 11 | −1 | 10 | 1 | 6291456 |

One row farther north each checked field was still zero. All control
fields were zero. These are measurements along the outer lattice stencil.
They give neither a fixed-site decay rate nor a continuum wave speed.
The final Ex of −1 is valid stored data. A separate test requests a
seventh block, observes rejection before publication and checks that
the original state and root survive.

## Audit and replay

The [brief](../handoff/briefs/BRIEF_WA_Backreaction_ChatGPT_2026-12-25.md)
names 58210bbbba24b0642fa096569dd662855e5d57fe. The requested snapshot
6b8edc21069a8dce43251e01bc271424b273ec96 adds six briefs only. The
registration was written and hashed locally and its SHA-256 posted in
the task conversation before any WA physics ran. That ordering is recorded
in the conversation, with no external timestamp authority. The runner
rejects changed registration bytes before building a history.

- A1 passed. Counts stayed nonnegative, fixed ions were unchanged and
  both totals were exact. Each species had 107374182400 tokens in the
  full plasma and zero in vacuum. Weight and mobile charge errors were zero.
- A2 passed. Maximum absolute joint Gauss error was zero across 8,300
  site snapshots including genesis. Maximum continuity error was zero
  across 7,000 site transitions. The runner also scattered outgoing coin
  weights and checked every edge against the inferred grants. This catches
  divergence-free errors that a density comparison would miss.
- A3 passed. Fresh inputs reproduced all 108 snapshots, EM roots and
  joint roots for 20 histories with 88 transitions. Each of 54 one-way
  snapshots matched the original v0.1 implementation in all grids, links,
  channels and metadata. The v0.2 root has its own domain. Comparing the
  two gauges used the full transformation, with EM data identical.
- Every signed work residual was zero. In vacuum with the strips, U/M
  at ticks 0 through 3 was 0,5440,0,3488. In the moving case it rose by
  1048576 per block. The prescribed walk supplies signed work to the
  classical field. This leaves the mechanical energy and momentum of
  a closed field-plus-walker system unresolved. No hardware was used.

## Reproduction

Python 3.12.16, pytest 9.2.0 and NumPy 2.3.5 on the verification host.
Run at the repository root. The WA dynamics use only the standard library.

    sha256sum runs/2026-12-25_walk_backreaction_REGISTRATION.md
    PYTHONPATH=src python experiments/walk_backreaction.py
    PYTHONPATH=src python -O experiments/walk_backreaction.py
    python experiments/backreaction_mutants.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q -rs tests/test_lattice_em*.py tests/test_coupled_block*.py tests/test_coupled_cone.py tests/test_plasma_work.py tests/test_em_*.py tests/test_quantum_walk*.py tests/test_backreaction*.py
    ruff check src tests experiments
    mypy src

The first experiment printed the following lines. The SHA-256 of stdout,
with LF and a final newline, was
`117391df6d7d301df9d8e5dc0f54161ed186ee7020aa5307660d13d71f28cda5`.

    WA-1 registration SHA-256 1c29edbe6b4f3bab5376d28d41c71df98df625e36fbaee0270c542f01838802f
    Case(size=5, density=0, q=1, k=8) east,north / 50 = 1,9 B4=-11
    Case(size=5, density=0, q=1, k=0) east,north / 50 = 9,1 B4=0
    Case(size=5, density=0, q=-1, k=-8) east,north / 50 = 1,9 B4=11
    Case(size=5, density=0, q=-1, k=0) east,north / 50 = 9,1 B4=0
    Case(size=5, density=4294967296, q=1, k=8) east,north / 50 = 1,9 B4=-11
    Case(size=5, density=4294967296, q=1, k=0) east,north / 50 = 9,1 B4=0
    Case(size=5, density=4294967296, q=-1, k=-8) east,north / 50 = 1,9 B4=11
    Case(size=5, density=4294967296, q=-1, k=0) east,north / 50 = 9,1 B4=0
    Case(size=15, density=0, q=1, k=1024) B front=[256, 64, 16, 4, 1] U6/M=6291456
    Case(size=15, density=0, q=1, k=0) B front=[0, 0, 0, 0, 0] U6/M=0
    SHA-256 of 108 joint roots cc9e68ee9979e60fb83c37b1dfb9bd2ea6b9d861924ca90a78c04149d1b0d1f0
    PASS 20 histories | 88 blocks | 7000 site transitions | 54 v0.1 snapshots

The root transcript hashes raw joint roots in the printed case order,
base gauge before transformed gauge, increasing tick including genesis.
Replay and extra v0.1 snapshots do not enter it. The transcript digest
is a post-run regression fixture. The physical predictions were frozen
before execution. No target or schedule changed and no registered attempt
failed. After the first pass we added an explicit carrier impulse check,
a unique-case guard, supplementary tests and formatting. Normal and
optimized execution of the final files reproduced the initial stdout
byte for byte on a fresh extraction of the pinned snapshot.

## Independent tests and mutations

The [edge and codec tests](../tests/test_backreaction_oracle.py) include
64 seeded rectangular trials with insulation, donor caps, current in both
directions, changed gauges and independently assembled root bytes. A
second comparison starts each registered history anew using the separate
[flat reference](../impl/coupled_block_ref.py). The test adds source
currents from outgoing intensities and the mix interference term. It
never resets to a production successor. All 108 decoded states and inner
roots agreed. This reference can form an unsourced intermediate safely
on these bounded cases. The [boundary tests](../tests/test_backreaction.py)
also exercise cancellation of an overflowing unsourced sum and genuine
final overflow, where only the complete wide sum is appropriate.

The mutation script made a fresh temporary source tree for each edit,
ran clean witnesses first, and counted only exit code 1 with the named
pytest failure. No collection failure or runtime patch counted. In
particular the two circulating-current mutants leave net charge motion
zero. The exact link values expose both. The following transcript includes
the SHA-256 of each modified Python file.

    PASS 7 distinct clean witnesses
    KILL x sign | 269fbfd0182036211048272fb5c47728ffb6364742a97bac28dbddde57dcf229 | tests/test_backreaction.py::test_circulating_currents_need_an_edge_check
    KILL drop y | ef7ae3a679869605b42e52c1943c0ceccd4ffd257a3f0b51887fca23b7372f83 | tests/test_backreaction.py::test_circulating_currents_need_an_edge_check
    KILL wrong reverse | c12504ce182040b2d7797d560ee8088ef15fd308749a5298ee594d122b16772c | tests/test_backreaction.py::test_post_mix_weights_and_reversed_y_seam
    KILL pre-mix scale | 947730f97f60c1c68b610b3d4c9722d935ee40fb5bc72d2a89e775d0eef753b3 | tests/test_backreaction.py::test_post_mix_weights_and_reversed_y_seam
    KILL link sign | 2177dc989ecc5e11aebe2240c7cfdaedb614ddb889ea97b0138172b59168834f | tests/test_backreaction.py::test_signed_phase_on_return_and_time_dependent_gauge
    KILL no scalar | 26bea411adc118d2fe0616c4a14123614bd8afe7cd84dd90db9aa0ffa34c1af1 | tests/test_backreaction.py::test_signed_phase_on_return_and_time_dependent_gauge
    KILL lose grant | eedb959f8ea679ef6c80c7f42305ffed26cee0ee0c76bc5cff8a3790b7e6fde5 | tests/test_backreaction_oracle.py::test_random_flux_and_root[0]
    KILL wrong curl | 0eea5e5775aa73a4d97f4e575a3bc68b5a2dacc0131a8377ae4adec2070bcde5 | tests/test_backreaction.py::test_moving_packet_front_and_terminal_sector
    KILL global Gauss | 0148be1b4e9f4cce45a2bf035217cf87c9df652f4f6c29f08e37591a122409d4 | tests/test_backreaction.py::test_countercharge_and_local_gauss
    KILL unbound K | 105de9707aef0046297b4944ac8385b4ed91f0dce5b65185069d1f74034d4324 | tests/test_backreaction_oracle.py::test_random_flux_and_root[0]
    KILL overflow clip | 160cdc2dea1e350e4d705c82db98a6da7580fbeb93f564ce7a436f2618153cd0 | tests/test_backreaction.py::test_complete_wide_sum_and_true_overflow
    PASS 11 source mutants killed

On a fresh snapshot with the delivered code, the listed pytest selection
passed 1,499 tests in 89.51 s, with no failures or skips. This includes
1,413 existing tests and 86 WA tests. The existing selection also passed
separately. Coverage.py 7.18.0 reported 157 of 157 statements executed in
the new contract module by the WA tests. Ruff 0.16.9 passed for src,
tests and experiments. Mypy 2.4.1 passed for all 58 source files.
These counts cover the named suites. No claim is made about unrelated CI jobs.
