# LB | Clean-room GroverSlab v0.1 differential | 28 December 2026

**PASS for the seven registered trajectories.** The two implementations
agreed on every integer at genesis and after every tick. One unscored
input exposed an ambiguity about who enforces empty boundary columns.
It does not affect the registered trajectories. The comparison covers
the exact dynamical law. It does not repeat the optical fits or establish
general agreement on arbitrary launches.

## Evidence and coverage

Base d80a725f70b677b88fd145154842c205e461af36. The [LB plan](2026-12-28_grover_slab_cleanroom_REGISTRATION.md)
was hashed before implementation, API calls, tests and simulation.
SHA-256 `4b8d212a6b507d8ad7a50ed52c66b817ff2faa9ed6431a0d49d27a3117c164df`.
The [reference](../impl/grover_slab_ref.py) was separately frozen before
the first black-box import, SHA-256
`30723ca1dcea1aa9d440270125061b1a91c86ed78f2f2517ce0522512052614f`.
These are local order records without an independent timestamp.
The earlier PASS and seven state digest prefixes were public in the
[XB-10b note](2026-12-28_grover_slab.md) before LB.

The [runner](../experiments/grover_slab_cleanroom.py) takes the fixed
23-row LAUNCH from the hash-checked XB-10b registration. It gives each
implementation a separate copy. Each job uses its own two trajectories.
The initial nonzero ports for the pinned control are N=1, S=-1 at x=0.
All jobs use n=1120, q=16, gauge zero, feedback on and slab start +23.

| Comparison | Per pair | Pairs | Differences |
|---|---:|---:|---:|
| State including t, d, D | 100,815 | 3,591 | 0 |
| Six energy accounts and their sum | 28 | 3,591 | 0 |
| Work and switch increments | 8 | 3,584 | 0 |
| Settings, bias and Boolean link mask | 4,485 | 3,591 | 0 |

There are 7 × 512 = 3,584 transitions and 7 × 513 = 3,591 snapshots.
The state comprises 90 integers per column, three four-component
vectors (k, support, total) and three scalar integers. This gives
362,026,665 state comparisons including 32,175,360 local heat
coefficients. The direct balance checks cover 100,548 coefficients,
the increments 28,672. These overlap the state and are reported separately.
The grid checks cover 16,105,635 entries including masks. The runner
checks the public state schema to prevent silent omissions. The reference
also computes the real overlap. It has no counterpart in the public
GroverSlab state and is checked in the full-square vacuum test.

## Final SHA-256 results

Each row gives the common full state digest. Both digests and both link
history digests per job are in the raw run. All published prefixes match.

| Job | L | m | Common final state SHA-256 |
|---|---:|---:|---|
| vacuum | 0 | 0 | `e91f646da3ac1820bbc5629c09a88a335ce8559aa2385c46d54c8f93533a833d` |
| cold3 | 3 | 0 | `27e364fbfe522274378b0af94fffbea7de6ad6c39b7adf3b4e103a4f9a802396` |
| cold5 | 5 | 0 | `ef04fb8672f63caa61e8a4db47cc219f8d3158c97543da73436277156b7195b8` |
| pinned | 5 | 256 | `405540766b656b30d3d0355cef6b1743aa84e24b8a44c110094b224622333b1b` |
| hot256 | 5 | 256 | `41ffdd8f1b992280f9414ed2a186f127e0c91fdfdbc7b75208afe13e0ca1090b` |
| hot512 | 5 | 512 | `2c9b0586cabf46cd8483e0108302fa36787c0043cc58c080b7502086f3c949cc` |
| hot1024 | 5 | 1024 | `14dd4f35b0c1412cb9114811689421083838b5e8b761c75d5c7034cc8791d0fe` |

In each job both implementations had zero departures from the bias.
The shared link-history digest for 1,146,880 signed zero bytes is
`be06485f107d2e136240428bad947270f9540d16d548fb49ece3c8218b1bad6e`. The first sample follows the first step. This fixed
path and the identical illuminated launch imply the same illuminated
walk by induction. The pinned physical packet stayed fixed. Its
spinor numerators doubled each step. Its currents, dynamic fields, plasma
response, heat, K and support stayed zero. The vacuum plasma response
and cold heat vanished. Every illuminated slab responded, and all three
illuminated relaxing slabs ended with strictly positive heat. Both
implementations passed the two-layer checks at every scored snapshot.

## How the comparison works

The reference implements the coin and signed phase transport, lag
weights, real-subring multiplication and quantization without importing
the production contract or walker. It bounds the three radicals using
integer square roots, refines ambiguous intervals and handles rational
ties by parity. The field and matter maps use only the local column and
its neighbours. Their global sums enter checks and extensive accounts.
The row represents n identical rows. Port order is E, N, W, S.

At denominator 8D² the K numerator is (2D²/d)k. The six signed terms are
K, support, field, bare momentum, stagger and heat. They come from
direct reference evaluation and the base API's balances. The sum must
equal the scaled genesis checksum on each side. In new units the
reference computes midpoint work as 4n(D'/d') sum J·(fE+E') using
numerators. It prices L from changed links alone, then checks the k
difference. The other side's increments are inferred from its reported
k and support changes. This extra comparison is algebraically dependent
on those balances. No measured residual prices support.

The reference checks the thermal increment separately on each active
link using 4(h'-f²h) = [f(2P-U)]² - [2P'+fU]². U is the old electric
numerator. Each square is taken in the real subring. Other checks
include norm, continuity, Gauss, flux, curl of the potential, the
small-signal bounds, inactive links and exact total energy. The signed
stagger and thermal balances are compared separately. The state digest
uses the published ordered integer framing, omitting scalar settings,
tick and scales. Direct comparisons include them.

## Contract erratum LB-1 | Where to enforce the x guards

[GroverSlab](../docs/contracts/CONTRACT_GroverSlab_v0.1.md) lines 25–33
specify a torus and say the x guards apply from genesis. Lines 94–100
qualify verification as a transition check on prepared parents.
[XB-10b registration](2026-12-28_grover_slab_REGISTRATION.md) lines
77–82 impose two empty outer layers at genesis and after each update.
The documents leave enforcement by the preparation API versus the
experiment ambiguous.

The unscored probes start from n=32, start=0, L=3, m=4 with
(1,-1,1,1) at x=0. The guard probe adds a real unit east amplitude at
x=-16. The reference rejects it at preparation. The base accepts it.
The following table separates exception class from acceptance.

| One change | Reference | Base |
|---|---|---|
| n=24 | grid ValueError | grid ValueError |
| L=-1 | grid ValueError | grid ValueError |
| start=15, L=3 | grid ValueError | grid ValueError |
| m=-1 | grid ValueError | grid ValueError |
| m=3/2 | grid TypeError | grid ValueError |
| m=True | grid TypeError | grid ValueError |
| Zero row | start ValueError | start ValueError |
| Add power 1 | start ValueError | start ValueError |
| Coefficient 1.0 | start TypeError | start ValueError |
| Coefficient True | start TypeError | start ValueError |
| Row one column short | start ValueError | start ValueError |
| Occupy x=-16 | start ValueError | accept |

Eleven shared rejections, one acceptance disagreement. Lines 25–28,
35–44 and 55–57 describe admissibility. They prescribe no Python
exception class. Four differences in exception type therefore change
no acceptance decision.

An unscored follow-up varied the added east amplitude's x coordinate.
The base start, audit and one step all succeeded at -16, -15, -14, 13,
14 and 15. Reference preparation rejected -16, -15, 14 and 15, and
accepted the two interior controls -14 and 13. This says nothing about
what checks the excluded original experiment performs.

**Proposed clarification for line 33.** For XB-10b the experiment must
reject a run if either of the two outermost columns at either end has
a matter, field, current, thermal or potential departure at genesis or
after any tick. Standalone periodic evolution may accept these states.
State explicitly if preparation itself must also enforce the restriction.

LB preserves this disagreement. Its reference checks the launch strip
and its scoring harness checks both trajectories throughout. No change
to either law, previous registration or historical result is proposed.

## Reproduction and checks

From the pinned root with the five files installed, Python 3.12.16,
NumPy 2.3.5, pytest 9.2.0 and Ruff 0.17.8 were used. No new runtime
dependency is required. Use the existing fast and dev extras.

    sha256sum runs/2026-12-28_grover_slab_cleanroom_REGISTRATION.md impl/grover_slab_ref.py
    OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:. python -u -m experiments.grover_slab_cleanroom
    OPENBLAS_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src:. python -m pytest -q tests/test_grover_slab_cleanroom.py

Command 15 was the single scored invocation. Its raw stdout SHA-256 is
`7e8f9707428681b6ef85cb8bef29b08e15054bb9e662bd2efc7812340224dce4`. Parallel completion order can change that stream's
hash. Compare sorted job records for reproduction. The full suite passed
41 tests. Ruff formatting and lint checks passed. The [tests](../tests/test_grover_slab_cleanroom.py)
cover both worked examples, the link endpoint rule, half-even ties and
near-boundary irrational values, an independent eight-power product,
local energy transport over the seam and deliberate state, account and
increment faults. Moving one heat unit to the next link was detected
twice despite leaving the total unchanged. The additional full-square
frozen XB-9 vacuum check covered genesis and 20 steps including nonzero
switching work on a small periodic grid. Such unguarded small-torus
checks are separate from the seven scored jobs.
