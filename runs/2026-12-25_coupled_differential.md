# VC | CoupledBlock v0.1 and LatticeEM v0.3 | 2026-12-25

**PASS on the final differential suite.** All 1,024 random cases and all UA
and UB trajectories agreed at every compared slice. Two interpretation
differences surfaced in initial API probes. Both are recorded below, including
what the first implementation did. Neither required changing the project
code, the numerical evolution laws or any registered target.

## Independence and scope

Base `ChapmIndustries/simulation-theory@e9f3389335d52cd0e3cafaf5909933750868ab3e`.
Brief at `3d81a3a`. Handoff only. The new module uses the standard library.
The tests require pytest and additionally compare the project's array path
when NumPy is installed. This run included that path.

I read AGENTS.md first in the pinned tree, checked the Drive spec and
changelog context, then used the named contract texts, the allowed earlier
EM material and the UA/UB registrations. I wrote the independent engine
before loading the project modules. I did not inspect the source or
disassembly of either restricted implementation. For execution, an
automated transfer checked each pinned blob ID, compiled its bytes and
removed the staging file. I used only public signatures, constructors,
operations and outputs. The two project blob IDs were

- `src/simtheory/contracts/coupled_block.py` — `41c90a40e2b0b041083adf0272f0ee35632cefa7`
- `src/simtheory/contracts/lattice_em.py` — `85009ccfafde7dd80467e74e9b829402343f06ac`

I consulted the two archived run records for transcript checks **after**
the first differential runs. Those digests are extra regression fixtures.
The reference engine contains no expected roots. No frozen registration,
legacy codec or hardware job was changed or submitted.

## Predictions frozen before execution

Local SHA-256 `6cf4f8736559032db19a7cb1a78b53cb3a18d2488afc6bd458d037cc76ca9612`.
The following block is the entire registration in UTF-8 with LF, including
a final LF. The UA and UB hashes identify the pinned registration files.
The freeze is local with no third-party timestamp.

~~~text
VC | local pre-execution predictions | 2026-12-25
Base e9f3389335d52cd0e3cafaf5909933750868ab3e
UA f8e2afda3d4c36a36aa92e0a53542ce36c4719a2ddade75ad0a3c9736fe419c9
UB 080f71f7a9c87c7fcbff66b20655bb854b86d6a304d124cb528dce85d3b6cd58
Before evolution or loading the two implementation modules. Local freeze only.
Predict exact agreement on every decoded grid, walk channel and header,
EM root and (where defined) joint root at genesis and every successor
within a gauge. Require zero differences. Across gauges compare by the
full phase and gradient identities, with identical EM. Check A1/A2.
Use Python Random seeded per case with 0x56430000 + i for i=0..1023.
Each independent case has both gauges, one or more exact joint ticks,
and separate free and nonzero sheet-driven plasma transitions. Include
all UA charges 1,-1,0,2, W=3, H=3, 3x3, seams, both coin settings,
mixed insulating and active links, limited stock and nonzero residuals.
Expect rejection of non-quarter electric fields for joint transport,
invalid sheets and unencodable successors, with no predecessor mutation.
Expect equality for None and zero sheet and acceptance after a source
cancels an otherwise overflowing final Ampere sum.
UA: 3 sources x 4 charges x 2 gauges x 4 ticks plus genesis and replay.
Predict the registered channels and detector table, H=768M, absolute
crossings 128,64,64,0 and wrong-control weights (0,4),(4,0),(4,0).
UB: 10 free histories x 512 and 2 driven x 4096, plus each genesis.
Expect exact trajectory agreement, no limiting and the integer energy
balance including source work. Test the specified histories, not a new
frequency fit. Keep original predictions and disclose discrepancies.
~~~

## Coverage

A slice includes the full state at one time, including tick zero. Counts
in the table exclude extra probes, worked examples and negative controls.
The two project EM paths compared against a single independent trajectory
count once. A transformed gauge and a replay do not count as new seeds.

| Check | Histories | Transitions | Slices |
|---|---:|---:|---:|
| Random joint, both gauges | 2,048 | 3,072 | 5,120 |
| Random standalone plasma, free and driven | 2,048 | 4,096 | 6,144 |
| UA, 12 source/charge rows in two gauges | 24 | 96 | 120 |
| UA, fresh replay of the same histories | 24 | 96 | 120 |
| UB, two densities and five free modes | 10 | 5,120 | 5,130 |
| UB, two densities at the same drive frequency | 2 | 8,192 | 8,194 |

Each engine evolves independently after initialization. Tests compare
width, height, tick, ruleset, all seven named planes including their shape,
and the raw 32-byte EM root. Joint tests also compare both link grids, all
four Gaussian channels at every site (zero sites omitted in the sparse
mapping), q, walk clock, mixes, n0, weight and the raw joint root. No
numerical tolerance enters these comparisons. For each random gauge pair,
the second trajectory starts with a transformed state and receives
`T + chi_next - chi_now` modulo four. All 2,560 paired slices satisfy the
complete gauge transformation with identical EM.

The reference stores immutable flat planes. Each stage reads only incident
data. A donor spends old stock in E,N,W,S order. The same signed grants
enter Ampere and the electron balance. Complete successor validation occurs
after adding the source. A1 follows from unchanged ions, nonnegative
encoded counts and equal electron totals. A2 compares the full residual.
Audits, weights and hashes never choose a grant or hop. The joint clock is
shared by construction. The exact electric increment is checked on every
edge, including insulating edges. Only preparation may scan to lift B.

The three-step cases use full density, E divisible by 64 and B,p by 16.
This leaves two more admissible electric steps after the first. The other
768 cases force a cap and an insulating site. Standalone trials replace E
by unrestricted small integers before starting both branches, so rounding
is exercised outside the coupled sector. Each driven trial uses two nonzero
inputs. At the first successor only the prescribed column of Ey may differ.

Seed inventory from enumerating the test generator, with original gauges
counted once for permutation and coin coverage

~~~text
Python 3.12.16 pytest 9.2.0 NumPy 2.3.5 arrays True
charge [(-1, 256), (0, 256), (1, 256), (2, 256)] depth [(1, 768), (3, 256)]
dimensions [((3, 3), 128), ((3, 4), 128), ((3, 7), 128), ((4, 5), 128), ((5, 3), 128), ((5, 6), 128), ((6, 4), 128), ((7, 3), 128)]
random joint: histories 2048 transitions 3072 slices 5120 covariance pairs 2560
random standalone: histories 2048 transitions 4096 slices 6144
nonzero initial Gauss: joint 1024 standalone 1024 forced caps 768
base mix off/on 768 768 permutations 24 base nonzero T 768
sheet increments negative/positive 997 1051
~~~

UA checks the complete predicted orbit, recovered grants, 128/64/64/0
absolute crossings, zero net carrier momentum, H = 768 M, all 12 detector
rows and the three wrong timing/phase controls. For X,+1 the correct
weights are (2,2) over 4. Frozen links give (0,4), previous links (4,0)
and deleting the scalar phase (4,0). Deletion first breaks channel
covariance at tick two. Replaying all inputs recovers every within-gauge
root. The algebraic target states also reproduce the archived digest.
A separate traversal of the evolved states in X,Y,K / +1,−1,0,2 / plain,
transformed / tick order and an additional default-lift check gave

~~~text
UA evolved joint roots 120 ordered SHA-256 997ca0fefe250bbf39b8a2e9f44ad818130e4ac1bf3c3cc43a82b471816841c8
Omitted-link genesis on the same random inputs: 1024 matched
~~~

UB covers N = 2^28 and 2^30, m = 2, 4, 8, 16, 24 on 64×3 and both
48×3 driven runs. Every one of the 13,324 slices is compared to scalar
and array production states. The test checks the 12 archived SHA-256
digests of concatenated roots including genesis, from
`runs/2026-12-25_light_in_plasma.md`. Identical rows, unchanged counts,
zero Gauss residuals, correct kicks, rounding parity, no limiting, all
13,300 adjacent shadow differences including source work, and the 0.001
drift bounds are checked by integer arithmetic. VC tests replay of the
registered trajectories. It performs no new spectral or decay-length fit.

Additional tests cover the six-tick cycle in both orientations, the
17×3 front, weak alternating field, a 5×3 south seam hop, invalid flux,
donor exhaustion, both signed limits for delayed narrowing, zero and
malformed sources, a sheet on drift, signed charge endpoints, unsigned
weight and clock boundaries, invalid routes and T, and rejection without
mutation when the next electric step or amplitude is unencodable.

## Discrepancy log and proposed wording

There were two initial disagreements. The following output replays those
probes with the preserved pre-probe file and the final one. Here d uses
E,N,W,S = 0,1,2,3. Rejection includes a constructor refusing the input.

~~~text
before public-API probes 79fbdfd8306980bb44250efa0941a11e2deef78f90d7bdfffe436db4c4b88cad
first route (1, 2, 0, 3) occupied (x,y,d) [(0, 1, 1)]
final route (1, 2, 0, 3) occupied (x,y,d) [(2, 0, 2)]
project route (1, 2, 0, 3) occupied (x,y,d) [(2, 0, 2)]
start 9223372036854775807 next (first,final,project) ('reject', 9223372036854775808, 9223372036854775808)
start 9223372036854775808 next (first,final,project) ('reject', 9223372036854775809, 9223372036854775809)
start 18446744073709551615 next (first,final,project) ('reject', 'reject', 'reject')
~~~

### 1. Permutation direction | observed | CoupledBlock §2, lines 61–62

> Mix each pair if requested, route by the local permutation, then hop one edge using A'.

Read in isolation, the tuple could give the destination for each input
or the input for each destination. The registered swap is its own inverse.
On a zero-field 3×3 torus with E = 1 at (0,0) and no mixer, the first
reading of (1,2,0,3) sends E north. The project sends it west. I corrected
the interpretation at the routing boundary. No coin or phase changed.
This is an omission in the named coupled text considered alone. It makes
no claim that the linked static-walk specification is inconsistent.

**Proposed replacement**

> Number E,N,W,S as 0,1,2,3. When mix is true, map (a,b) to (a+b,a−b)
> independently on pairs (E,N) and (W,S). Otherwise keep both pairs.
> At each site let P be a permutation of 0,1,2,3, identity if omitted.
> Outgoing direction d takes post-coin channel P[d], hops in direction d
> with the directed phase of A' and arrives in channel d. Validate routes
> even at empty sites. Reject out-of-box route keys.

### 2. Clock range | observed | EM v0.1 §1 versus plasma v0.2 §3 and v0.3 §2

> All stored values are signed 64-bit integers (header words ruleset, W, H, tick are nonnegative and below 2^63; token counts are nonnegative).

> Concatenate ruleset, W, H and n as four unsigned little-endian 64-bit integers.

Unsigned encoding alone need not imply acceptance of every encoded value.
I initially carried the older signed ceiling over to plasma. The plasma
and joint APIs accept a step through 2^63. Both reject a successor at
2^64. I used the unsigned plasma domain in the final implementation.
This is a clarification of inheritance across versions, restricted to
plasma. No change to drift or existing root bytes is proposed.

**Proposed insertion in EM v0.2 §1, inherited by v0.3**

> For ruleset 0x454D0002, require 3 ≤ W,H < 2^64 and 0 ≤ tick < 2^64.
> The four header words use unsigned 64-bit encoding. All seven grid
> planes use signed int64. Reject an advance from tick 2^64−1 before
> publishing either successor. A coupled walk uses this same tick.

### Additional clarifications with no observed mismatch

These points describe what two implementers working just from the named
texts need to agree on. None was counted as a failed trajectory.

**Default link representative, CoupledBlock §1, lines 34–36**

> Omitting links invokes the static walk's neighbour scans once at preparation, with zero base windings.

Curl and loop sums alone leave gauge freedom and hence different possible
roots. The following specifies the tested representative directly.

**Proposed addition**

> Work modulo four. Set Ay(0,y)=0. For x=0 through W−2 set Ax(x,y)=0
> and Ay(x+1,y)=Ay(x,y)+B(x,y). Set Ax(W−1,0)=0. Carry
> Ax(W−1,y+1)=Ax(W−1,y)−Ay(W−1,y)−B(W−1,y) along the seam.
> Require the final value at y=H to equal the value at y=0. This requires
> total B equal to zero modulo four. Never repeat the lift during a step.

**Drive scope, CoupledBlock §2 line 49 and EM v0.3 §1, lines 25–29**

> Compute one complete `new = old.step()` using the unchanged plasma law.

> For a plasma transition only, both `s.step(sheet=...)` and `step_arrays(arrays, sheet=...)` accept one optional `SheetDrive(column, increment)`.

A sheet on an insulating y edge would make the specified recovery yield
−Ey_old−S instead of −Ey_old. The joint API has no sheet parameter.
Each random case therefore tests both sheet settings on standalone EM
and both gauges on the joint system.

**Proposed addition**

> A CoupledBlock v0.1 transition uses the free v0.2 plasma step with S=0.
> SheetDrive is an external input to standalone plasma evolution only.
> T is a walk phase and does not source the electric field.

**Scalar domains, CoupledBlock §§1 and 4 and EM v0.3 §1**

> Each block receives a fixed walk layer and an optional grid T of integers 0 through 3, default zero.

> Little-endian `<qQQQ` giving charge (signed 64), walk tick, m and n0 (unsigned 64 each)

> Require actual Python integers, 0 <= column < W and signed int64 increment.

**Proposed addition**

> For the scalar Python API use plain integers, excluding bool, for
> exponents, route indices, charge, sheet column and increment. Require
> Ax, Ay and T in {0,1,2,3} on input. Accept the full signed int64 range
> of q and commit q as supplied. Only exponents in the phase action are
> reduced modulo four. A zero increment still requires a valid plasma
> layout and column.

The two probes above account for every disagreement encountered. I found
no remaining numerical or serialization mismatch and no demonstrated
project-code defect in this scope. The sample does not prove equivalence
for all inputs or establish physics beyond the stated discrete models.

## Reproduction and captured output

Place the two Python files at the indicated paths on the pinned tree.
Run from the repository root with pytest and NumPy for the measured
coverage. The independent engine itself needs neither. The environment
variable below disables third-party pytest plugins. The earlier partial
runs with automatic plugins emitted an unrelated anyio deprecation warning.

~~~text
$ PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_coupled_block_differential.py --tb=short --durations=3
........................................................................ [  6%]
........................................................................ [ 13%]
........................................................................ [ 20%]
........................................................................ [ 26%]
........................................................................ [ 33%]
........................................................................ [ 40%]
........................................................................ [ 46%]
........................................................................ [ 53%]
........................................................................ [ 60%]
........................................................................ [ 67%]
........................................................................ [ 73%]
........................................................................ [ 80%]
........................................................................ [ 87%]
........................................................................ [ 93%]
.................................................................        [100%]
============================= slowest 3 durations ==============================
22.16s call     tests/test_coupled_block_differential.py::test_ub_registered[None-268435456]
19.30s call     tests/test_coupled_block_differential.py::test_ub_registered[None-1073741824]
3.51s call     tests/test_coupled_block_differential.py::test_ub_registered[24-1073741824]
1073 passed in 89.88s (0:01:29)
~~~

The 1,073 items comprise 1,024 randomized trials, 24 UA rows, one UA
digest check, 12 UB rows, three UB example items covering four examples
and nine other boundary or contention items. This is the VC test file
alone. A separate Python `-S` smoke check of the independent module on
the X,+1 history and the six-tick pulse printed

~~~text
X+1 T=0 0 f9dd9c43f188fe114b52a8975336a1b1ceeb89b50818daeb9021c2d3c1b5662e
X+1 T=0 1 e53a689170b5aa78aa9b50b6e5f2f4d88246d9d9aa640ca09c2582e309254cbb
X+1 T=0 2 631dd45153b56bdb5e43811507e3177204fc96167f11eec4370226cff3bab944
X+1 T=0 3 de4ff4dacefa8624a8e071b565910ab4e8b0aaaa09fa44b70c7a511bb6f56352
X+1 T=0 4 40a7008da05b4ef30c7ddc27e62368ff409262414477b906efa85d5f39e48b2b
pulse leading values [4096, 1024, 256, 64, 16, 4]
numpy or simtheory imported: False
~~~

Checks of the submitted Python files in the isolated workspace

~~~text
$ python -m ruff check impl/coupled_block_ref.py tests/test_coupled_block_differential.py
All checks passed!
$ python -m ruff format --check impl/coupled_block_ref.py tests/test_coupled_block_differential.py
2 files already formatted
$ python -m mypy --explicit-package-bases impl/coupled_block_ref.py tests/test_coupled_block_differential.py
Success: no issues found in 2 source files
~~~
