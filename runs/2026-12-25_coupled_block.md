# UA-1 | Combined test 2 | 2026-12-25

**PASS on the first complete run.** All 12 predictions matched in both
gauges. Each of 24 histories contained four coupled blocks. Across 96
blocks the maximum absolute Gauss residual, both token-total errors and
the walk weight error were zero. Replay matched all 120 joint roots,
counting 24 genesis snapshots. The same EM grids occurred for all three
sources, all four charges and both gauges.

## Why timing matters

For source X with unit positive charge the following outcomes use the
same preparation and coin sequence. Only the transport changes.

| Transport at tick 3 readout | East probability | North probability |
|---|---:|---:|
| Fresh EM, either correct gauge | 1/2 | 1/2 |
| Frozen injection links | 0 | 1 |
| One-block-old links | 1 | 0 |
| Fresh transformed links, omitted scalar rotation | 1 | 0 |

At tick 2 the two arms meet at the same vertex. Position alone cannot
distinguish the correct state from the mutant. In the transformed gauge
the correct channels are −1 and i. The mutant gives −1 and −1. Both have
weight 2. At tick 3 the mixer converts the error to an observable difference.

The plasma moved 128, 64, 64 and 0 electrons across links in the four
successive blocks of each history. These are absolute grants, recovered
from the field increments. Equal incoming and outgoing flows leave each
site's count unchanged. The v0.2 shadow energy was 768M and net carrier
momentum was zero on both axes. At tick 4 all seven EM grids returned to
their initial values. The clocks and walker advanced.

## What was frozen

[Brief UA](https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/e7b4541/handoff/briefs/BRIEF_UA_DynamicCoupling_ChatGPT_2026-12-25.md)
specified base `93e00cb7e85c28c54c7e22994297c171cf6225e2`.
The [registration](2026-12-25_coupled_block_REGISTRATION.md) was written
and hashed at 09:13:07 UTC. Its SHA-256 was posted in the task conversation
before executing any coupled physics. The module-absent test ran at 09:14:03,
the scalar deletion at 09:14:38 and the first complete experiment at 09:15:45
UTC. These are local host clock readings. The evidence of order is the task
conversation. There was no external timestamp or pre-run repository commit.

The runner hashes the exact registration bytes before simulation. Preserve
UTF-8 and LF. It reads the detector targets from the table. The dynamics
receive the initial fields and walk, prescribed layers and temporal grid.
The [contract](../docs/contracts/CONTRACT_CoupledBlock_v0.1.md) gives the
local update and proof for arbitrary time-dependent Z4 basis changes.

## First complete run, verbatim

    $ PYTHONPATH=src python experiments/coupled_block_run.py
    UA-1 registration SHA-256 f8e2afda3d4c36a36aa92e0a53542ce36c4719a2ddade75ad0a3c9736fe419c9
    t=3 (east,north,D) | expected | temporal gauge | chi=-tx
    X +1 | (2, 2, 4) | (2, 2, 4) | (2, 2, 4)
    omit T at source | first covariance failure t=2 | got ((-1, 0), (-1, 0)) expected ((-1, 0), (0, 1))
    X +1 controls (east,north,D) | frozen (0, 4, 4) | late (4, 0, 4) | omit T (4, 0, 4)
    X -1 | (2, 2, 4) | (2, 2, 4) | (2, 2, 4)
    X +0 | (4, 0, 4) | (4, 0, 4) | (4, 0, 4)
    X +2 | (0, 4, 4) | (0, 4, 4) | (0, 4, 4)
    Y +1 | (0, 8, 8) | (0, 8, 8) | (0, 8, 8)
    Y -1 | (8, 0, 8) | (8, 0, 8) | (8, 0, 8)
    Y +0 | (4, 4, 8) | (4, 4, 8) | (4, 4, 8)
    Y +2 | (4, 4, 8) | (4, 4, 8) | (4, 4, 8)
    K +1 | (2, 10, 12) | (2, 10, 12) | (2, 10, 12)
    K -1 | (10, 2, 12) | (10, 2, 12) | (10, 2, 12)
    K +0 | (8, 4, 12) | (8, 4, 12) | (8, 4, 12)
    K +2 | (4, 8, 12) | (4, 8, 12) | (4, 8, 12)
    per history | absolute crossings [128, 64, 64, 0] | H=3298534883328 | tokens=(68719476736, 68719476736)
    SHA-256 of 120 joint roots in traversal order 997ca0fefe250bbf39b8a2e9f44ad818130e4ac1bf3c3cc43a82b471816841c8
    PASS 12/12 in both gauges | 96 blocks | Gauss, tokens, norm, fields, channels, covariance, replay

## Failure first and scalar deletion

Before implementation, `python -m pytest -q tests/test_coupled_block.py`
failed at collection. The relevant lines were

    tests/test_coupled_block.py:9: in <module>
        from simtheory.contracts.coupled_block import CoupledBlock
    E   ModuleNotFoundError: No module named 'simtheory.contracts.coupled_block'
    !!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
    1 warning, 1 error in 0.28s

For a behavioral failure, a temporary copy of the module substituted
`ready = replace(ready, links=ready.links.gauge(temporal))` for
`ready = ready.gauge(temporal)`. This preserves the new spatial gradient
and omits only the time-dependent source rotation. The same assertion
failed in the first mutation run and again against the final module.
With third-party pytest plugins disabled, the final failure excerpt was

    $ python -m pytest -q -o 'pythonpath=evidence/check-mutant .' tests/test_coupled_block.py::test_time_dependent_gauge_including_interference
    >           assert changed.walk == plain.walk.gauge(chi)
    E               cells: mappingproxy({(1, 1): ((-1, 0), (-1, 0), (0, 0), (0, 0))}) != mappingproxy({(1, 1): ((-1, 0), (0, 1), (0, 0), (0, 0))})...
    FAILED tests/test_coupled_block.py::test_time_dependent_gauge_including_interference
    1 failed in 0.06s

The normal module passed the identical check.

    $ python -m pytest -q tests/test_coupled_block.py::test_time_dependent_gauge_including_interference
    .                                                                        [100%]
    1 passed in 0.02s

The delivered tests also construct the mutant directly from the fresh
gauged links and check both its first discrepancy and the wrong detectors.
The runner uses explicit comparisons that remain active under optimized Python.

## Replay and independent byte check

A separate scratch calculation used the predicted row triples and optical
paths, with no simulator imports. It constructed the EM and joint preimages
directly. Comparing it with every simulated snapshot gave the output below.
Each X+1 row gives t, the T=0 root and the chi=−tx root. The gauges coincide
at t=0 and t=4. The roots differ at intermediate ticks because the gauge
representative is committed.

    analytical byte-codec cross-check: 120/120 identical joint roots
    ordered SHA-256 997ca0fefe250bbf39b8a2e9f44ad818130e4ac1bf3c3cc43a82b471816841c8
    X+1 0 f9dd9c43f188fe114b52a8975336a1b1ceeb89b50818daeb9021c2d3c1b5662e f9dd9c43f188fe114b52a8975336a1b1ceeb89b50818daeb9021c2d3c1b5662e
    X+1 1 e53a689170b5aa78aa9b50b6e5f2f4d88246d9d9aa640ca09c2582e309254cbb 2d77fb6cc0745cbe9d8ad683ae14bbc9dc3d75b2e321e049a207b376f33acb44
    X+1 2 631dd45153b56bdb5e43811507e3177204fc96167f11eec4370226cff3bab944 9d2f193f2a487f26e4975e35ee3eaa9010696b3c8f363265a263bb1b6f334908
    X+1 3 de4ff4dacefa8624a8e071b565910ab4e8b0aaaa09fa44b70c7a511bb6f56352 b27379a8ec9ea30849630da78d54207c42b1b610876249d2c36525902b2f7645
    X+1 4 40a7008da05b4ef30c7ddc27e62368ff409262414477b906efa85d5f39e48b2b 40a7008da05b4ef30c7ddc27e62368ff409262414477b906efa85d5f39e48b2b

The digest covers the concatenated raw roots in X,Y,K order, charges
+1,−1,0,2, first T=0 then the transformed gauge, then ticks 0 through 4.
The [test file](../tests/test_coupled_block.py) includes a reproducible
byte construction from the closed forms in the runner, using integer byte
conversion independently of the production codecs.

**Post-run checks.** The numerical root fixture supplements the registered
replay test. The original registration did not predict a particular hash.
Review found that a counter alone could accept duplicate charge cases. The
final runner traverses the verified table directly and checks its exact
case order, mass, schedule and analytical root fixture. The module also
uses the successor Ampere equation on insulating edges and excludes the
one asymmetric signed amplitude endpoint to keep rotations encodable.
All registered edges conduct. No prediction changed. The final runner's
stdout and the optimized replay both compared byte-for-byte equal to the
first complete run.

## Reproduction and scope

Python 3.12.16, pytest 9.2.0 and NumPy 2.3.5. The new runner and contract
use only the standard library and existing project modules. The selected
tests include the existing EM differential suite. The 17 new tests are
included in the 110 total. Only these five suites were run. The base files
for these checks came from the specified commit.

    $ export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    $ python -m pytest -q tests/test_coupled_block.py
    .................                                                        [100%]
    17 passed in 0.45s
    $ python -m pytest -q tests/test_coupled_block.py tests/test_lattice_em.py tests/test_quantum_walk_gauge.py tests/test_quantum_walk.py tests/test_lattice_em_differential.py
    ........................................................................ [ 65%]
    ......................................                                   [100%]
    110 passed in 12.27s
    $ python -m ruff check src/simtheory/contracts/coupled_block.py tests/test_coupled_block.py experiments/coupled_block_run.py
    All checks passed!
    $ MYPYPATH=src python -m mypy --explicit-package-bases src/simtheory/contracts/coupled_block.py tests/test_coupled_block.py experiments/coupled_block_run.py
    Success: no issues found in 3 source files

This is a one-way probe in an evolving classical field on an exact
four-tick mode. The walker does not source EM current. The energy check
applies to the plasma and its field. Arbitrary electric links outside
the exact division-by-four sector and a closed walker plus field energy
and momentum budget remain open. No hardware jobs were submitted.
No existing registration or physics module was changed.
